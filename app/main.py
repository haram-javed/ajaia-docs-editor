import os, sqlite3, html
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import bleach

ROOT = Path(__file__).resolve().parent
DB_PATH = os.getenv("DB_PATH", str(ROOT.parent / "ajaia_docs.db"))
ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {
    "p", "br", "h1", "h2", "h3", "div", "span", "ul", "ol", "li",
    "strong", "b", "em", "i", "u", "blockquote"
}
ALLOWED_ATTRS = {"span": ["style"], "p": ["style"], "div": ["style"]}

app = FastAPI(title="Ajaia Docs API", version="1.0.0")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS documents(
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            content TEXT NOT NULL DEFAULT '', owner_id INTEGER NOT NULL,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS shares(
            document_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            permission TEXT NOT NULL DEFAULT 'editor',
            PRIMARY KEY(document_id,user_id)
        );
        """)
        c.executemany("INSERT OR IGNORE INTO users(id,name,email) VALUES(?,?,?)", [
            (1, "Haram Javed", "haram@example.com"),
            (2, "Alex Morgan", "alex@example.com"),
            (3, "Sam Lee", "sam@example.com")
        ])

init_db()

class DocCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    content: str = ""

class DocUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    content: str = ""

class ShareCreate(BaseModel):
    email: str
    permission: str = "editor"

def current_user(x_user_id: int = Header(default=1)):
    with db() as c:
        user = c.execute("SELECT * FROM users WHERE id=?", (x_user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "Unknown demo user")
    return user

def doc_access(c, doc_id, user_id):
    doc = c.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
    if not doc:
        raise HTTPException(404, "Document not found")
    shared = c.execute("SELECT permission FROM shares WHERE document_id=? AND user_id=?",
                       (doc_id, user_id)).fetchone()
    if doc["owner_id"] != user_id and not shared:
        raise HTTPException(403, "You do not have access to this document")
    return doc, shared

def safe_content(value):
    return bleach.clean(value or "", tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS,
                        protocols=[], strip=True)

@app.get("/api/users")
def users():
    with db() as c:
        return [dict(r) for r in c.execute("SELECT id,name,email FROM users ORDER BY id")]

@app.get("/api/docs")
def list_docs(user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    with db() as c:
        own = c.execute("""SELECT d.*, 'owner' AS access, u.name AS owner_name
            FROM documents d JOIN users u ON u.id=d.owner_id
            WHERE d.owner_id=? ORDER BY d.updated_at DESC""", (uid,)).fetchall()
        shared = c.execute("""SELECT d.*, 'shared' AS access, u.name AS owner_name
            FROM documents d JOIN users u ON u.id=d.owner_id
            JOIN shares s ON s.document_id=d.id WHERE s.user_id=?
            ORDER BY d.updated_at DESC""", (uid,)).fetchall()
    return [dict(r) for r in own] + [dict(r) for r in shared]

@app.post("/api/docs")
def create_doc(payload: DocCreate, user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    title = payload.title.strip()
    if not title:
        raise HTTPException(400, "Title is required")
    with db() as c:
        cur = c.execute("INSERT INTO documents(title,content,owner_id) VALUES(?,?,?)",
                        (title, safe_content(payload.content), uid))
        doc_id = cur.lastrowid
    return {"id": doc_id, "message": "Document created"}

@app.get("/api/docs/{doc_id}")
def get_doc(doc_id: int, user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    with db() as c:
        doc, shared = doc_access(c, doc_id, uid)
        result = dict(doc)
        result["access"] = "owner" if doc["owner_id"] == uid else "shared"
        result["permission"] = "owner" if doc["owner_id"] == uid else shared["permission"]
        result["owner_name"] = c.execute("SELECT name FROM users WHERE id=?", (doc["owner_id"],)).fetchone()["name"]
    return result

@app.put("/api/docs/{doc_id}")
def update_doc(doc_id: int, payload: DocUpdate, user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    title = payload.title.strip()
    if not title:
        raise HTTPException(400, "Title is required")
    with db() as c:
        doc, shared = doc_access(c, doc_id, uid)
        if doc["owner_id"] != uid and shared["permission"] != "editor":
            raise HTTPException(403, "Read-only access")
        c.execute("UPDATE documents SET title=?,content=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                  (title, safe_content(payload.content), doc_id))
    return {"message": "Saved"}

@app.post("/api/docs/{doc_id}/share")
def share_doc(doc_id: int, payload: ShareCreate, user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    if payload.permission not in ("viewer", "editor"):
        raise HTTPException(400, "Permission must be viewer or editor")
    with db() as c:
        doc = c.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
        if not doc:
            raise HTTPException(404, "Document not found")
        if doc["owner_id"] != uid:
            raise HTTPException(403, "Only the owner can manage sharing")
        target = c.execute("SELECT * FROM users WHERE lower(email)=lower(?)", (payload.email.strip(),)).fetchone()
        if not target:
            raise HTTPException(404, "No demo user found with that email")
        if target["id"] == uid:
            raise HTTPException(400, "You already own this document")
        c.execute("INSERT OR REPLACE INTO shares(document_id,user_id,permission) VALUES(?,?,?)",
                  (doc_id, target["id"], payload.permission))
    return {"message": f"Shared with {target['name']}"}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...), user=Header(default=1, alias="X-User-Id")):
    uid = int(user)
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in (".txt", ".md"):
        raise HTTPException(400, "Only .txt and .md files are supported")
    raw = await file.read()
    if len(raw) > 1_000_000:
        raise HTTPException(413, "File must be smaller than 1 MB")
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "Please upload a UTF-8 text file")
    title = Path(file.filename).stem[:120] or "Imported document"
    safe = "<p>" + html.escape(content).replace("\n", "<br>") + "</p>"
    with db() as c:
        cur = c.execute("INSERT INTO documents(title,content,owner_id) VALUES(?,?,?)",
                        (title, safe, uid))
    return {"id": cur.lastrowid, "message": "File imported"}

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
