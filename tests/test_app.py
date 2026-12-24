import os

os.environ["LOG_FILE"] = "logs/test_requests.jsonl"
os.environ["MODEL_VERSION"] = "1.1.0"

from fastapi.testclient import TestClient

from app.main import app
from app.model import predict
from evaluate import evaluate, load_golden
from release_gate import check

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_predict_valid():
    r = client.post("/predict", json={"text": "I love this"})
    assert r.status_code == 200
    assert r.json()["label"] == "positive"
    assert "request_id" in r.json()


def test_predict_empty_text():
    assert client.post("/predict", json={"text": "  "}).status_code == 400


def test_predict_missing_field():
    assert client.post("/predict", json={}).status_code == 422


def test_negation_candidate_only():
    assert predict("this is not good", "1.0.0") != "negative"
    assert predict("this is not good", "1.1.0") == "negative"


def test_golden_size():
    assert len(load_golden()) >= 20


def test_gate_passes_candidate():
    assert check("1.1.0")[0] is True


def test_gate_blocks_bad_release():
    assert check("1.2.0")[0] is False


def test_metrics_in_range():
    r = evaluate("1.0.0")
    assert 0 <= r["accuracy"] <= 1 and 0 <= r["macro_f1"] <= 1
