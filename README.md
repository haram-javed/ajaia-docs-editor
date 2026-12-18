# Ajaia Docs

A lightweight collaborative document editor built for the Ajaia Full Stack Product Engineer assessment.

## Features
- Create, rename, edit, save and reopen documents.
- Rich text: bold, italic, underline, headings, bulleted and numbered lists.
- Import UTF-8 `.txt` and `.md` files (maximum 1 MB).
- Demo users, owner/shared document views, and viewer/editor permissions.
- SQLite persistence and server-side access checks.
- Basic HTML sanitization and automated sharing/access tests.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

## Demo accounts
The user selector switches between seeded demo accounts:
- Haram Javed — haram@example.com (owner/default)
- Alex Morgan — alex@example.com
- Sam Lee — sam@example.com

Create a document as Haram, share it with Alex or Sam, then switch users to verify shared access. Viewers cannot edit.

## Tests
```bash
pytest -q
```

## Deployment
Deploy the repository to a Python-compatible host (for example Render). Use:
`python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Set a persistent disk and `DB_PATH` to a file on that disk if the platform's filesystem is ephemeral. The demo identity selector is intentionally mocked and is not production authentication.

## Known limitations
- No simultaneous real-time editing or conflict resolution.
- Demo user switching is not secure authentication; it exists only to demonstrate ownership and sharing logic.
- Markdown imports as plain text content; DOCX and PDF imports are not supported.
- Rich-text editor is intentionally minimal and does not provide comments, version history, or granular audit logs.
