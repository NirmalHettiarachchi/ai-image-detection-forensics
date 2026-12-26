"""Compare one bundled study photograph with its archived values, stage by stage."""
import json
import sys
from pathlib import Path

from . import analysis, assets
from .detectors import Detectors
from .imaging import InputError

FIXTURE = Path(__file__).resolve().parent.parent / "fixture"
CLOSE = 1e-3  # logit units, a reporting convenience for other processors


def compare(record, expected):
    """Return ('EXACT' | 'CLOSE' | 'DIFFERENT', rows of (stage, found, archived, equal)) in pipeline order."""
    rows = [("file SHA-256", record["input"]["sha256"], expected["sha256"])]
    for stage, found in (("render", record.get("rendering", {}).get("render_sha256", {})), ("crop", record["crop"]["sha256"])):
        rows += [(f"{stage} {arm} SHA-256", found.get(arm), value) for arm, value in expected[stage + "_sha256"].items()]
    digests = len(rows)
    for kind in ("logit", "sigmoid"):
        for key, arms in expected[kind].items():
            scores = record["detectors"][key].get("scores", {})
            rows += [(f"{key} {arm} {kind}", scores.get(arm, {}).get(kind), value) for arm, value in arms.items()]
    rows.append(("tie category", record["joint_comparison"]["category"], expected["category"]))
    rows = [(*r, r[1] == r[2]) for r in rows]
    if all(r[3] for r in rows):
        return "EXACT", rows
    numeric = rows[digests:-1]
    near = all(r[3] for r in rows[:digests]) and rows[-1][3] and all(r[1] is not None and abs(r[1] - r[2]) <= CLOSE for r in numeric)
    return ("CLOSE" if near else "DIFFERENT"), rows


def run(asset_dir):
    expected = json.loads((FIXTURE / "expected.json").read_text(encoding="utf-8"))
    print(f"Running both detectors on {expected['file']} ...", flush=True)
    detectors = Detectors(asset_dir)
    detectors.load()
    try:
        record, _ = analysis.analyze((FIXTURE / expected["file"]).read_bytes(), expected["file"], "raw", detectors, shift=True)
    except (InputError, assets.AssetError, OSError) as e:
        print(f"Check could not run: {e}", file=sys.stderr)
        return 1
    for key, message in detectors.errors.items():
        print(f"{key} is unavailable. {message}", file=sys.stderr)
    verdict, rows = compare(record, expected)
    for stage, found, archived, equal in rows:
        print(f"  {'same' if equal else 'DIFF':4}  {stage}" + ("" if equal else f": found {found}, archived {archived}"))
    first = next((r[0] for r in rows if not r[3]), None)
    print({"EXACT": f"EXACT: all {len(rows)} values match the archived study.",
           "CLOSE": f"CLOSE: renders and crops match, logits agree within {CLOSE:g}. First difference: {first}.",
           "DIFFERENT": f"DIFFERENT: first difference at {first}."}[verdict])
    return 0 if verdict != "DIFFERENT" else 1
