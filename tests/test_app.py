import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
import fitz
from fastapi.testclient import TestClient
import main

def test_upload_isolation_delete():
    c, a, b = TestClient(main.app), {"X-Token": "a"*32}, {"X-Token": "b"*32}
    pdf = fitz.open(); pdf.new_page().insert_text((72, 72), "The capital fact is here.")
    r = c.post("/api/docs", headers=a, files={"file": ("x.pdf", pdf.tobytes())})
    did = r.json()["id"]
    assert c.get(f"/api/docs/{did}/file", headers=b).status_code == 404
    assert c.post("/api/chat", headers=b, json={"ids": [did], "question": "q"}).status_code == 404
    assert c.post("/api/docs", headers=a, files={"file": ("x.pdf", b"nope")}).status_code == 415
    c.delete(f"/api/docs/{did}", headers=a)
    assert c.get("/api/docs", headers=a).json() == []

def test_pages():
    c = TestClient(main.app)
    for path in ("/", "/app", "/dashboard", "/static/style.css"):
        assert c.get(path).status_code == 200
