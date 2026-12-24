"""Release gate: exit code 1 if the candidate is below the thresholds."""
import sys

from evaluate import evaluate

MIN_ACCURACY = 0.65
MIN_F1 = 0.65


def check(version):
    result = evaluate(version)
    passed = result["accuracy"] >= MIN_ACCURACY and result["macro_f1"] >= MIN_F1
    return passed, result


if __name__ == "__main__":
    version = sys.argv[1]
    passed, result = check(version)
    print(result)
    print("GATE PASSED" if passed else
          f"GATE FAILED (need accuracy>={MIN_ACCURACY}, macro_f1>={MIN_F1})")
    sys.exit(0 if passed else 1)
