"""Pinned public weights and upstream model code. Every file is checked by SHA-256 before use."""
import hashlib
import os
import shutil
import urllib.request
from pathlib import Path

UFD_COMMIT = "030495aea3300a8b54c0ec37ec7fe1dd7e63c619"
CNN_COMMIT = "ea0b5622365e3a9cd31d1b54b6b5971131a839ab"
CLIP_SHA = "b8cca3fd41ae0c99ba7e8951adf17d267cdb84cd88be6f7c2e0eca1737a03836"
_UFD = f"https://raw.githubusercontent.com/WisconsinAIVision/UniversalFakeDetect/{UFD_COMMIT}/"

ASSETS = {
    "clip.pt": dict(
        url=f"https://openaipublic.azureedge.net/clip/models/{CLIP_SHA}/ViT-L-14.pt",
        sha256=CLIP_SHA, bytes=932768134, detector="UFD", what="OpenAI CLIP ViT-L/14 weights",
        terms="MIT, https://github.com/openai/CLIP/blob/main/LICENSE"),
    "head.pth": dict(
        url=_UFD + "pretrained_weights/fc_weights.pth",
        sha256="477100745713bcc957beb2b40859536859b6483fd6301b3b9293151b194c7847", bytes=4083,
        detector="UFD", what="UniversalFakeDetect linear head",
        terms="MIT, https://github.com/WisconsinAIVision/UniversalFakeDetect/blob/main/LICENSE"),
    "model.py": dict(
        url=_UFD + "models/clip/model.py",
        sha256="c071d011e92226f1ca0a6f7c5098d8d7d08eadc7d6db125a81b52fc234b1ec59", bytes=17845,
        detector="UFD", what="UniversalFakeDetect CLIP model definition (executed after the digest check)",
        terms="MIT, same repository"),
    "cnn.pth": dict(
        url="https://dl.dropboxusercontent.com/s/2g2jagq2jn1fd0i/blur_jpg_prob0.5.pth",
        sha256="3533f3e58a3b82215f21197f2faf4e99b911ec42a4a6e2d7823e04d5f3fd245a", bytes=282442597,
        detector="CNN", what="CNNDetection Blur+JPEG(0.5) checkpoint",
        terms="CC BY-NC-SA 4.0 (noncommercial), https://github.com/PeterWang512/CNNDetection/blob/master/LICENSE.txt"),
}


class AssetError(Exception):
    pass


def default_dir():
    return Path(os.environ.get("RDI_ASSETS") or Path(__file__).resolve().parent.parent / "assets")


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(name, directory):
    """Return the verified path or raise AssetError with a remedy."""
    path = Path(directory) / name
    if not path.is_file():
        raise AssetError(f"Missing {name} in {directory}. Run: python -m rdi setup --accept-terms")
    actual = file_sha256(path)
    if actual != ASSETS[name]["sha256"]:
        raise AssetError(f"{name} does not match its documented SHA-256 (found {actual}). "
                         "Delete it and run setup again.")
    return path


def _download(url, target):
    part = target.with_name(target.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, open(part, "wb") as out:
            total = int(response.headers.get("Content-Length") or 0)
            done = shown = 0
            while chunk := response.read(1 << 20):
                out.write(chunk)
                done += len(chunk)
                if done - shown >= 50 << 20:
                    shown = done
                    print(f"    {done >> 20} MB" + (f" of {total >> 20} MB" if total else ""), flush=True)
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)


def setup(directory, accept_terms=False, from_dir=None):
    """Fetch or copy each asset, verify it, and return True if all are ready."""
    directory = Path(directory)
    print("These files are third-party and are not part of this package:\n")
    for name, a in ASSETS.items():
        print(f"  {name:9} {a['bytes'] / 1e6:8.1f} MB  {a['what']}\n            terms: {a['terms']}")
    if not accept_terms:
        print("\nReview the terms, then rerun with --accept-terms.")
        return False
    directory.mkdir(parents=True, exist_ok=True)
    ok = True
    for name, a in ASSETS.items():
        target = directory / name
        try:
            if not target.exists():
                source = Path(from_dir) / name if from_dir else None
                if source and source.is_file():
                    print(f"\n{name}: copying from {source}", flush=True)
                    shutil.copyfile(source, target)
                else:
                    print(f"\n{name}: downloading {a['url']}", flush=True)
                    _download(a["url"], target)
            check(name, directory)
            print(f"{name}: SHA-256 verified", flush=True)
        except (AssetError, OSError) as e:
            ok = False
            print(f"{name}: FAILED. {e}", flush=True)
    print("\nSetup complete." if ok else "\nSetup incomplete. See the messages above.")
    return ok
