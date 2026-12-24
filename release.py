"""Release a version: run the gate, health check, rollback if it fails.

usage: python release.py <version>
current_version.txt = active version, known_good.txt = last good version.
"""
import sys

from fastapi.testclient import TestClient

from app.main import app
from release_gate import check


def read(name, default):
    try:
        return open(name).read().strip()
    except FileNotFoundError:
        return default


def health_ok():
    client = TestClient(app)
    ok = client.get("/health").status_code == 200
    ok = ok and client.post("/predict", json={"text": "this is great"}).status_code == 200
    return ok


candidate = sys.argv[1]
known_good = read("known_good.txt", "1.0.0")
passed, result = check(candidate)
print("evaluation:", result)

if passed:
    open("current_version.txt", "w").write(candidate)
    if health_ok():
        open("known_good.txt", "w").write(candidate)
        print(f"RELEASED {candidate}; health checks OK")
    else:
        open("current_version.txt", "w").write(known_good)
        print("health check failed -> rolled back to", known_good)
        sys.exit(1)
else:
    print(f"GATE FAILED for {candidate}: release blocked")
    open("current_version.txt", "w").write(known_good)
    print(f"ROLLBACK to known-good {known_good}")
    print("recovery check:", "OK" if health_ok() else "FAILED")
    sys.exit(1)
