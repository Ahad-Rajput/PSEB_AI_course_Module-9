"""Read the request log: error rate, P95 latency, alert and drift check."""
import json

ERROR_RATE_LIMIT = 0.05      # alert if more than 5% errors
P95_LIMIT_MS = 200           # alert if P95 latency above 200 ms
DRIFT_LIMIT = 0.5            # alert if mean text length changes by more than 50%

rows = [json.loads(line) for line in open("logs/requests.jsonl")]
first = rows[:40]            # reference period
last = rows[40:]             # current period

errors = [r for r in rows if r["status"] >= 400]
error_rate = len(errors) / len(rows)
lat = sorted(r["latency_ms"] for r in rows)
p95 = lat[int(0.95 * len(lat)) - 1]

ref_len = sum(r["text_len"] for r in first if r["status"] == 200) / len([r for r in first if r["status"] == 200])
new_len = sum(r["text_len"] for r in last) / len(last)
drift = abs(new_len - ref_len) / ref_len

lines = [f"requests: {len(rows)}",
         f"versions: {sorted(set(r['version'] for r in rows))}",
         f"error rate: {error_rate:.1%}",
         f"P95 latency: {p95} ms",
         f"mean text length reference: {ref_len:.1f}, current: {new_len:.1f}, change: {drift:.0%}"]
if error_rate > ERROR_RATE_LIMIT:
    lines.append(f"ALERT: error rate {error_rate:.1%} above {ERROR_RATE_LIMIT:.0%}")
if p95 > P95_LIMIT_MS:
    lines.append(f"ALERT: P95 latency {p95} ms above {P95_LIMIT_MS} ms")
if drift > DRIFT_LIMIT:
    lines.append("ALERT: input drift detected (text length changed a lot)")
report = "\n".join(lines)
print(report)
open("reports/monitoring_report.txt", "w").write(report + "\n")
