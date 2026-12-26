"""Build result records. Comparison rules live here and nowhere else."""
import csv
import datetime
import io
import math
import platform

from . import __version__, assets, imaging as im
from .detectors import INFO, THREADS

TIE = 1e-6
DOCUMENTED_CUTOFF = 0.5
MEANING = "A higher score means the detector leans toward the synthetic class. Scores are not calibrated probabilities."


def joint_category(delta_a, delta_b):
    """Original study rule on sigmoid changes. Either change within 1e-6 is a numerical tie."""
    if min(abs(delta_a), abs(delta_b)) <= TIE:
        return "numerical tie"
    return "agreement" if delta_a * delta_b > 0 else "opposition"


def cutoff_view(record, cutoff):
    """Optional view. Strictly above the cutoff counts as leaning synthetic, as in both upstream repositories."""
    if not math.isfinite(cutoff) or not 0 < cutoff < 1:
        raise ValueError("The cutoff must lie strictly between 0 and 1.")
    source = ("Both upstream repositories use this value to compute benchmark accuracy. It is illustrative here."
              if cutoff == DOCUMENTED_CUTOFF else "User-selected. No upstream source.")
    view = dict(cutoff=cutoff, direction="sigmoid > cutoff is above", source=source,
                user_selected=cutoff != DOCUMENTED_CUTOFF, calibrated=False, detectors={})
    for key, d in record["detectors"].items():
        if d.get("error"):
            continue
        above = {name: s["sigmoid"] > cutoff for name, s in d["scores"].items()}
        entry = dict(above=above)
        if {"AHD", "VNG"} <= above.keys():
            entry["crossed_AHD_to_VNG"] = above["AHD"] != above["VNG"]
        if "AHD_shift" in above:
            entry["crossed_AHD_to_shift"] = above["AHD"] != above["AHD_shift"]
        view["detectors"][key] = entry
    return view


def _versions():
    from importlib.metadata import version
    names = ["torch", "torchvision", "numpy", "pillow", "rawpy"]
    out = {n: version(n) for n in names}
    out.update(app=__version__, python=platform.python_version(), platform=platform.platform(), torch_threads=THREADS)
    try:
        import rawpy
        out["libraw"] = ".".join(map(str, rawpy.libraw_version))
    except ImportError:
        out["libraw"] = None
    return out


def analyze(data, name, mode, detectors, shift=False):
    """Return (record, images). The record has no image bytes."""
    if not data:
        raise im.InputError("The file is empty.")
    if mode not in ("standard", "raw"):
        raise im.InputError("Mode must be 'standard' or 'raw'.")
    if not detectors.models:
        raise assets.AssetError("No detector is available. " + " ".join(sorted(set(detectors.errors.values()))))
    record = dict(tool="RAW Detector Inspector", created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  input=dict(file_name=name, sha256=im.sha(data), bytes=len(data), mode=mode),
                  score_meaning=MEANING, notes=[])
    if mode == "standard":
        rgb, info, notes = im.decode_standard(data)
        frames = {"image": rgb}
        record["notes"] += notes
        record["input"].update(info)
    else:
        frames, info = im.develop(data)
        record["input"].update(info)
        record["rendering"] = dict(settings={k: list(v) if isinstance(v, tuple) else v for k, v in im.RAW_SETTINGS.items()},
                                   arms={k: dict(demosaic_algorithm=k, libraw_code=v) for k, v in im.ARMS.items()},
                                   render_sha256={k: im.sha(v.tobytes()) for k, v in frames.items()})
    first = next(iter(frames.values()))
    height, width, _ = first.shape
    x, y = im.crop_origin(width, height)
    crops = {k: im.take_crop(v, x, y) for k, v in frames.items()}
    windows = {k: dict(x=x, y=y) for k in crops}
    if mode == "raw" and shift:
        sx, sy = x + im.SHIFT[0], y + im.SHIFT[1]
        crops["AHD_shift"] = im.take_crop(frames["AHD"], sx, sy)
        windows["AHD_shift"] = dict(x=sx, y=sy)
    record["input"].update(width=width, height=height)
    record["crop"] = dict(size=im.SIZE, rule="centre crop, half-integers round to even", resize="none",
                          windows=windows, sha256={k: im.sha(v.tobytes()) for k, v in crops.items()},
                          pixels_used_fraction=im.SIZE ** 2 / (width * height))
    record["detectors"] = {}
    for key, info in INFO.items():
        entry = dict(name=info["name"], architecture=info["architecture"], upstream_commit=info["commit"],
                     normalization=dict(mean=info["mean"], std=info["std"]),
                     asset_sha256={n: assets.ASSETS[n]["sha256"] for n in info["files"]})
        record["detectors"][key] = entry
        if key not in detectors.models:
            entry["error"] = detectors.errors.get(key, "Not loaded.")
            continue
        try:
            entry["scores"] = {k: detectors.score(key, c) for k, c in crops.items()}
        except Exception as e:
            entry.pop("scores", None)
            entry["error"] = f"Inference failed: {type(e).__name__}: {e}"
            continue
        if mode == "raw":
            s = entry["scores"]
            entry["VNG_minus_AHD"] = {k: s["VNG"][k] - s["AHD"][k] for k in ("logit", "sigmoid")}
            if shift:
                entry["shift_minus_AHD"] = {k: s["AHD_shift"][k] - s["AHD"][k] for k in ("logit", "sigmoid")}
    if mode == "raw":
        record["pixel_difference"] = dict(AHD_to_VNG=im.pixel_difference(crops["AHD"], crops["VNG"]))
        if shift:
            record["pixel_difference"]["AHD_to_shift"] = im.pixel_difference(crops["AHD"], crops["AHD_shift"])
            record["shift_control"] = dict(dx=im.SHIFT[0], dy=im.SHIFT[1], arm="AHD", boundary="cut from the full render, no padding",
                                           note="A reference perturbation, not an equivalent of changing the demosaicing.")
        deltas = [d["VNG_minus_AHD"]["sigmoid"] for d in record["detectors"].values() if "VNG_minus_AHD" in d]
        record["joint_comparison"] = dict(
            rule=f"tie if either |sigmoid change| <= {TIE:g}, otherwise compare signs", tolerance=TIE,
            category=joint_category(*deltas) if len(deltas) == 2 else None)
        if len(deltas) != 2:
            record["joint_comparison"]["reason"] = "Needs successful scores from both detectors."
    record["versions"] = _versions()
    images = dict(preview=im.preview(first), **{k: im.png(c) for k, c in crops.items()})
    if mode == "raw":
        import numpy as np
        diff = np.abs(crops["AHD"].astype(np.int16) - crops["VNG"])
        images["difference"] = im.png(np.minimum(diff * 8, 255).astype(np.uint8))
    return record, images


def to_csv(record):
    """One row per detector and input, with the shared fields repeated."""
    rows = []
    cutoff = record.get("cutoff_view")
    pixel = record.get("pixel_difference", {})
    for key, d in record["detectors"].items():
        for name in d.get("scores", {"": {}}):
            s = d.get("scores", {}).get(name, {})
            row = dict(file_name=record["input"]["file_name"], file_sha256=record["input"]["sha256"], mode=record["input"]["mode"],
                       created_utc=record["created_utc"], detector=d["name"], input=name, logit=s.get("logit", ""), sigmoid=s.get("sigmoid", ""),
                       error=d.get("error", ""), crop_x=record["crop"]["windows"].get(name, {}).get("x", ""),
                       crop_y=record["crop"]["windows"].get(name, {}).get("y", ""), crop_size=record["crop"]["size"],
                       crop_sha256=record["crop"]["sha256"].get(name, ""),
                       render_sha256=record.get("rendering", {}).get("render_sha256", {}).get(name.replace("_shift", ""), ""),
                       render_settings=str(record.get("rendering", {}).get("settings", "")),
                       delta_logit_VNG_minus_AHD=d.get("VNG_minus_AHD", {}).get("logit", ""),
                       delta_sigmoid_VNG_minus_AHD=d.get("VNG_minus_AHD", {}).get("sigmoid", ""),
                       rmse_AHD_VNG=pixel.get("AHD_to_VNG", {}).get("rmse", ""), psnr_db_AHD_VNG=pixel.get("AHD_to_VNG", {}).get("psnr_db", ""),
                       joint_category=record.get("joint_comparison", {}).get("category", ""),
                       tie_tolerance=record.get("joint_comparison", {}).get("tolerance", ""),
                       cutoff=cutoff["cutoff"] if cutoff else "", cutoff_source=cutoff["source"] if cutoff else "",
                       above_cutoff=cutoff["detectors"].get(key, {}).get("above", {}).get(name, "") if cutoff else "",
                       checkpoint_sha256=" ".join(f"{n}:{h}" for n, h in d["asset_sha256"].items()),
                       versions=" ".join(f"{k}={v}" for k, v in record["versions"].items()))
            # Keep spreadsheet programs from reading a file name as a formula.
            if row["file_name"][:1] in "=+-@\t\r":
                row["file_name"] = "'" + row["file_name"]
            rows.append(row)
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
