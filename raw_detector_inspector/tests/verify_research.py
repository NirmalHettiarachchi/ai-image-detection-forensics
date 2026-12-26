"""Real inference through the running UI server, compared with the archived study.
  python tests/verify_research.py --port 8765 --raw-dir DIR --out FILE [--only NAME ...]
DIR holds the study RAW files, which are not redistributed. See README."""
import argparse
import csv
import hashlib
import http.client
import json
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("--port", type=int, default=8765)
p.add_argument("--raw-dir", type=Path, required=True)
p.add_argument("--out", type=Path, required=True)
p.add_argument("--only", nargs="*")
p.add_argument("--shift", action="store_true")
a = p.parse_args()


def read(name):
    with open(HERE / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


scores, logits = read("archived_scores.csv"), read("archived_logits.csv")
renders = {r["file"]: r for r in read("archived_renders.csv")}
shifts = {(r["file"], r["detector"]): r for r in read("archived_shift.csv")} if (HERE / "archived_shift.csv").exists() else {}
report = []
for row in scores:
    name = row["file"]
    if a.only and not any(name.startswith(o) for o in a.only):
        continue
    path = a.raw_dir / name
    if not path.is_file():
        report.append(dict(file=name, status="blocked", reason="RAW file not available"))
        continue
    data = path.read_bytes()
    start = time.perf_counter()
    c = http.client.HTTPConnection("127.0.0.1", a.port, timeout=300)
    c.request("POST", "/api/analyze?" + urllib.parse.urlencode(dict(name=name, mode="raw", shift=int(a.shift))), data, {"X-RDI": "1"})
    response = c.getresponse()
    body = json.loads(response.read())
    c.close()
    if response.status != 200:
        report.append(dict(file=name, status="failed", first_difference="request: " + body["error"]))
        continue
    r = body["record"]
    checks = [("file", hashlib.sha256(data).hexdigest(), row["sha256"]), ("file", r["input"]["sha256"], row["sha256"])]
    for arm in ("AHD", "VNG"):
        checks.append((f"{arm} render", r["rendering"]["render_sha256"][arm], renders[name][arm]))
        checks.append((f"{arm} crop", r["crop"]["sha256"][arm], row[arm + "_crop"]))
    for key in ("UFD", "CNN"):
        z = next(x for x in logits if x["detector"] == key and x["file"] == name)
        for arm in ("AHD", "VNG"):
            s = r["detectors"][key]["scores"][arm]
            checks.append((f"{key} {arm} logit", s["logit"], float(z[arm + "_z"])))
            checks.append((f"{key} {arm} sigmoid", s["sigmoid"], float(row[f"{key}_{arm}"])))
        if a.shift and (name, key) in shifts:
            checks.append((f"{key} shift logit", r["detectors"][key]["scores"]["AHD_shift"]["logit"], float(shifts[name, key]["logit"])))
    bad = [dict(stage=n, app=x, archived=y) for n, x, y in checks if x != y]
    report.append(dict(file=name, status="failed" if bad else "passed", checks=len(checks), differences=bad,
                       first_difference=bad[0]["stage"] if bad else None, category=r["joint_comparison"]["category"],
                       seconds=round(time.perf_counter() - start, 1)))
    print(report[-1], flush=True)
summary = {s: sum(r["status"] == s for r in report) for s in ("passed", "failed", "blocked")}
summary["checks"] = sum(r.get("checks", 0) for r in report)
a.out.write_text(json.dumps(dict(summary=summary, comparison="exact equality", files=report), indent=2))
print(summary)
raise SystemExit(bool(summary["failed"]))
