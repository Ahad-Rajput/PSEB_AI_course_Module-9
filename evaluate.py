"""Evaluate a model version on the golden dataset."""
import csv
import json
import sys

from app.model import predict

LABELS = ["positive", "negative", "neutral"]


def load_golden(path="data/golden.csv"):
    with open(path) as f:
        return list(csv.DictReader(f))


def evaluate(version, path="data/golden.csv"):
    rows = load_golden(path)
    preds = [predict(r["text"], version) for r in rows]
    truth = [r["label"] for r in rows]

    correct = sum(1 for p, t in zip(preds, truth) if p == t)
    accuracy = correct / len(rows)

    # quality metric: macro F1
    f1s = []
    for label in LABELS:
        tp = sum(1 for p, t in zip(preds, truth) if p == label and t == label)
        fp = sum(1 for p, t in zip(preds, truth) if p == label and t != label)
        fn = sum(1 for p, t in zip(preds, truth) if p != label and t == label)
        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
        f1s.append(f1)
    macro_f1 = sum(f1s) / len(f1s)
    return {"version": version, "cases": len(rows),
            "accuracy": round(accuracy, 3), "macro_f1": round(macro_f1, 3)}


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "1.0.0"
    print(json.dumps(evaluate(version)))
