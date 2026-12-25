from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def test_health_check():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ask_valid_question(monkeypatch):
    monkeypatch.setattr(main, "ask_documind", lambda q: "The COO approves it.")
    r = client.post("/ask", json={"question": "Who approves remote work?"})
    assert r.status_code == 200
    assert r.json()["answer"] == "The COO approves it."


def test_ask_blank_question():
    assert client.post("/ask", json={"question": "   "}).status_code == 400


def test_ask_missing_field():
    assert client.post("/ask", json={}).status_code == 422


def test_ask_wrong_type():
    assert client.post("/ask", json={"question": 123}).status_code == 422


def test_ask_error_does_not_leak_details(monkeypatch):
    def boom(q):
        raise RuntimeError("secret-key-123")

    monkeypatch.setattr(main, "ask_documind", boom)
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 500
    assert "secret-key-123" not in r.text


def test_ingest_without_pdfs(monkeypatch):
    monkeypatch.setattr(main, "load_pdfs", lambda d: [])
    assert client.post("/ingest").status_code == 404


def test_ingest_success(monkeypatch):
    monkeypatch.setattr(main, "load_pdfs", lambda d: ["p1", "p2"])
    monkeypatch.setattr(main, "split_docs", lambda d: ["c1", "c2", "c3"])
    monkeypatch.setattr(main, "build_vector_db", lambda c: None)
    r = client.post("/ingest")
    assert r.json() == {"status": "success", "pages_loaded": 2, "chunks_created": 3}
