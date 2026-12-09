import pytest
from fastapi.testclient import TestClient

from Week12.app.core.container import get_container
from Week12.app.main import app
from Week12.tests.conftest import GOOD, NOTES, FakeLLM

@pytest.fixture
def client(make_container):
    c = make_container(FakeLLM(GOOD))
    app.dependency_overrides[get_container] = lambda: c
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_health_reports_missing_configuration(make_container):
    c = make_container(FakeLLM(GOOD))
    c.llm.configured = False
    app.dependency_overrides[get_container] = lambda: c
    body = TestClient(app).get("/health").json()
    app.dependency_overrides.clear()
    assert body["llm_configured"] is False and body["setup"]


def test_upload_rejects_unsupported_and_empty(client):
    r = client.post("/documents", files={"file": ("x.exe", b"MZ")})
    assert r.status_code == 400 and "Unsupported" in r.json()["detail"]
    r = client.post("/documents", files={"file": ("e.txt", b"")})
    assert r.status_code == 400


def test_upload_chat_feedback_flow(client):
    up = client.post("/documents", files={"file": ("notes.md", NOTES)}).json()
    assert up["chunks"] >= 1 and up["status"] == "indexed"
    assert client.post("/documents", files={"file": ("notes.md", NOTES)}).json()["status"] == "already_indexed"

    r = client.post("/chat", json={"question": "What chunk size and overlap were chosen "
                                               "for splitting documents?"})
    assert r.status_code == 200
    body = r.json()
    assert {"answer", "citations", "confidence", "insufficient_evidence"} <= body.keys()
    assert client.post("/feedback", json={"run_id": body["run_id"], "helpful": False,
                                          "reason": "test"}).status_code == 200
    stats = client.get("/admin/stats").json()
    assert stats["queries"] == 1 and stats["feedback_not_helpful"] == 1
    assert client.get(f"/sessions/{body['session_id']}/messages").json()
    assert client.get("/feedback/review").json()


def test_delete_and_reset(client):
    up = client.post("/documents", files={"file": ("notes.md", NOTES)}).json()
    assert client.delete(f"/documents/{up['id']}").status_code == 200
    assert client.delete(f"/documents/{up['id']}").status_code == 404
    assert client.post("/documents/reset").status_code == 200


def test_evaluation_runs_on_samples(make_container, settings):
    s2 = settings.model_copy(update={"samples_dir": "data", "eval_dataset": "evals/dataset.json"})
    from Week12.app.core.container import Container
    from Week12.tests.conftest import FakeEmbedder
    
    c = Container(settings=s2, embedder=FakeEmbedder(), llm=FakeLLM(GOOD))
    app.dependency_overrides[get_container] = lambda: c
    t = TestClient(app)
    res = t.post("/evaluation/run", json={"use_llm": False}).json()
    summary = res[0]["summary"]
    assert summary["cases"] == 8 and summary["error_rate"] == 0
    report = t.get("/evaluation/export")
    app.dependency_overrides.clear()
    assert report.status_code == 200 and "Experiment report" in report.text