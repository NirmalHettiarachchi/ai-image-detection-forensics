"""python -m rdi setup | check | serve | analyze"""
import argparse
import json
import sys
import webbrowser
from pathlib import Path

from . import __version__, assets


def main():
    parser = argparse.ArgumentParser(prog="python -m rdi", description="RAW Detector Inspector, a local research tool.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--assets", type=Path, default=assets.default_dir(), help="weights folder (default: %(default)s)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("setup", help="download or copy the public weights and verify them")
    p.add_argument("--accept-terms", action="store_true", help="confirm you have reviewed the listed third-party terms")
    p.add_argument("--from-dir", type=Path, help="copy already downloaded files from this folder first")
    sub.add_parser("check", help="run the bundled CC0 RAW file and compare with the archived study values")
    p = sub.add_parser("serve", help="open the browser UI on 127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true")
    p = sub.add_parser("analyze", help="analyse one file without the UI")
    p.add_argument("file", type=Path)
    p.add_argument("--mode", choices=["standard", "raw"], required=True)
    p.add_argument("--shift", action="store_true", help="RAW mode: add the one-pixel crop shift")
    p.add_argument("--cutoff", type=float, help="add the optional cutoff view, e.g. 0.5")
    p.add_argument("--out", type=Path, help="write .json or .csv instead of printing JSON")
    a = parser.parse_args()
    if a.command == "setup":
        return 0 if assets.setup(a.assets, a.accept_terms, a.from_dir) else 1
    if a.command == "check":
        from .check import run
        return run(a.assets)
    if a.command == "serve":
        from .server import HOST, Server
        try:
            server = Server(a.port, a.assets)
        except OSError as e:
            print(f"Could not listen on {HOST}:{a.port} ({e.strerror}). Try --port with another number.", file=sys.stderr)
            return 1
        url = f"http://{HOST}:{server.server_port}/"
        print(f"RAW Detector Inspector is at {url}\nPress Ctrl+C to stop.", flush=True)
        if not a.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")
        return 0
    from . import analysis
    from .detectors import Detectors
    from .imaging import InputError
    try:
        data = a.file.read_bytes()
        detectors = Detectors(a.assets)
        detectors.load()
        record, _ = analysis.analyze(data, a.file.name, a.mode, detectors, a.shift)
        if a.cutoff is not None:
            record["cutoff_view"] = analysis.cutoff_view(record, a.cutoff)
    except (InputError, assets.AssetError, OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    text = analysis.to_csv(record) if a.out and a.out.suffix.lower() == ".csv" else json.dumps(record, indent=2, allow_nan=False)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f"Wrote {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
