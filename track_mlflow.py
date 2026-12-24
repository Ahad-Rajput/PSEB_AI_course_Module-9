"""Log one MLflow run per model version and compare them."""
import hashlib
import subprocess

import mlflow

from evaluate import evaluate

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("sentiment-service")


def file_hash(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "no-git"


for version in ["1.0.0", "1.1.0"]:
    with mlflow.start_run(run_name="model-" + version):
        result = evaluate(version)
        mlflow.log_param("model_version", version)
        mlflow.log_param("dataset", "data/golden.csv")
        mlflow.log_param("dataset_hash", file_hash("data/golden.csv"))
        mlflow.log_param("code_commit", git_commit())
        mlflow.log_metric("accuracy", result["accuracy"])
        mlflow.log_metric("macro_f1", result["macro_f1"])
        mlflow.log_artifact("data/golden.csv")
        mlflow.log_artifact("app/model.py")
        print(result)

# compare the runs
runs = mlflow.search_runs(experiment_names=["sentiment-service"])
table = runs[["tags.mlflow.runName", "params.model_version", "metrics.accuracy", "metrics.macro_f1"]]
print(table.to_string())
with open("reports/mlflow_comparison.txt", "w") as f:
    f.write(table.to_string())
