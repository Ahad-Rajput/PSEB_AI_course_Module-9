"""Send 40 requests (some invalid), then 15 drifted ones, using the FastAPI test client."""
import os
import random

os.environ["LOG_FILE"] = "logs/requests.jsonl"
from fastapi.testclient import TestClient

from app.main import app

random.seed(1)
client = TestClient(app)
normal = [r.split(",")[0] for r in open("data/golden.csv").read().splitlines()[1:]]

# 40 normal requests, 5 invalid (empty text)
for i in range(40):
    text = "" if i % 8 == 7 else random.choice(normal)
    client.post("/predict", json={"text": text})

# drifted inputs: much longer texts than the golden data
for i in range(15):
    text = " ".join(random.choice(normal) for _ in range(6))
    client.post("/predict", json={"text": text})
print("done")
