# Release notes

## v1.1.0
- Candidate model: bigger word lists and negation handling.
- Golden set: accuracy 0.667 -> 1.0, macro F1 0.666 -> 1.0. Gate passed, released.

## v1.2.0 (never released)
- Broken build, always predicts "positive". Accuracy 0.375, F1 0.182.
- Gate FAILED, release blocked, rolled back to known-good 1.1.0, health check OK.

## v1.0.0
- Baseline service: /health, /predict, request logging, tests, gate, CI.
