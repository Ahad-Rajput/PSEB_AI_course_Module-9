# Module 9 – MLOps Sentiment Service

A small FastAPI service with a mock keyword sentiment model (no API keys, synthetic data).

| Version | Meaning |
|---|---|
| 1.0.0 | baseline (simple keyword lists) |
| 1.1.0 | candidate (more words + negation: "not good") |
| 1.2.0 | deliberately broken release (always "positive") – used to show the gate and rollback |

## Setup
```
pip install -r requirements.txt
```

## Run the service
```
uvicorn app.main:app --reload
```
- `GET /health` – status and active version
- `POST /predict` with `{"text": "I love it"}` – returns request_id, version, label. Empty text gives 400, missing field gives 422.
- Version is chosen by env `MODEL_VERSION` or the file `current_version.txt`.

## Steps (reproduce everything)
1. Tests: `pytest -q` (output in `reports/pytest_output.txt`)
2. Evaluation + gate: `python release_gate.py 1.1.0` (golden data: `data/golden.csv`, 24 cases; metrics accuracy and macro F1; thresholds accuracy>=0.65, macro F1>=0.65). Report: `reports/evaluation_report.txt`
3. MLflow: `python track_mlflow.py` logs one run per version (params: model version, dataset hash, git commit; metrics; artifacts: dataset and model code) and prints a comparison (`reports/mlflow_comparison.txt`). View UI: `mlflow ui --backend-store-uri sqlite:///mlflow.db`
4. Monitoring: `python simulate_traffic.py` (55 requests, 5 invalid, last 15 drifted to long texts) then `python monitor.py`. Logs go to `logs/requests.jsonl` (request id, version, status, latency). Report: `reports/monitoring_report.txt` – error rate alert and input drift alert fire.
5. Release / rollback: `python release.py 1.1.0` (passes, released) then `python release.py 1.2.0` (gate fails, blocked, rollback to known-good 1.1.0, health check OK). Output: `reports/release_demo.txt`

## CI
`.github/workflows/ci.yml` runs pytest and the release gate. It can also be run locally with the commands above.

## Versioning
Git tags use semantic versioning (v1.0.0, v1.1.0). See `RELEASE_NOTES.md`.

## Evidence
Text outputs of each step are in `reports/` (used instead of screenshots; add terminal screenshots there if required).
