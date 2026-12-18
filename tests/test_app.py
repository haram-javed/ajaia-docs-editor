import os, tempfile
from fastapi.testclient import TestClient

fd, path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.environ["DB_PATH"] = path
from app.main import app, init_db
init_db()
client = TestClient(app)

def test_create_and_share_document():
    created = client.post("/api/docs", headers={"X-User-Id":"1"},
                          json={"title":"Test plan","content":"<p>Hello</p>"})
    assert created.status_code == 200
    doc_id = created.json()["id"]
    shared = client.post(f"/api/docs/{doc_id}/share", headers={"X-User-Id":"1"},
                         json={"email":"alex@example.com","permission":"viewer"})
    assert shared.status_code == 200
    opened = client.get(f"/api/docs/{doc_id}", headers={"X-User-Id":"2"})
    assert opened.status_code == 200
    assert opened.json()["permission"] == "viewer"

def test_private_document_is_not_accessible():
    created = client.post("/api/docs", headers={"X-User-Id":"1"},
                          json={"title":"Private","content":""})
    doc_id = created.json()["id"]
    response = client.get(f"/api/docs/{doc_id}", headers={"X-User-Id":"3"})
    assert response.status_code == 403
