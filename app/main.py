import json
import os
import time
import uuid

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.model import VERSIONS, predict

LOG_FILE = os.environ.get("LOG_FILE", "logs/requests.jsonl")


def get_version():
    """Active version: env var, else the file written by release.py."""
    if os.environ.get("MODEL_VERSION"):
        return os.environ["MODEL_VERSION"]
    if os.path.exists("current_version.txt"):
        return open("current_version.txt").read().strip()
    return "1.0.0"


app = FastAPI(title="Sentiment Service")


class Request(BaseModel):
    text: str


def write_log(request_id, version, status, latency_ms, text_len):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    row = {"request_id": request_id, "version": version, "status": status,
           "latency_ms": round(latency_ms, 3), "text_len": text_len}
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(row) + "\n")


@app.get("/health")
def health():
    return {"status": "ok", "version": get_version()}


@app.post("/predict")
def predict_endpoint(req: Request):
    start = time.time()
    request_id = str(uuid.uuid4())
    version = get_version()

    if version not in VERSIONS:
        write_log(request_id, version, 500, (time.time() - start) * 1000, len(req.text))
        return JSONResponse(status_code=500, content={"error": "unknown model version"})

    if req.text.strip() == "":
        write_log(request_id, version, 400, (time.time() - start) * 1000, 0)
        return JSONResponse(status_code=400, content={"error": "text must not be empty"})

    label = predict(req.text, version)
    latency = (time.time() - start) * 1000
    write_log(request_id, version, 200, latency, len(req.text))
    return {"request_id": request_id, "version": version, "label": label}
