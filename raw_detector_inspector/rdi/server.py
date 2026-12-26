"""Localhost-only web UI on the Python standard library. No outbound requests."""
import base64
import collections
import json
import threading
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__, analysis
from .assets import AssetError
from .detectors import INFO, Detectors
from .imaging import InputError

HOST = "127.0.0.1"
MAX_BYTES = 200 * 1024 * 1024
STATIC = Path(__file__).resolve().parent / "static"
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}
CSP = "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; form-action 'none'; base-uri 'none'"


class App:
    """Owns the detectors and one worker thread, so every inference uses the same torch settings."""

    def __init__(self, asset_dir):
        self.detectors = Detectors(asset_dir)
        self.worker = ThreadPoolExecutor(1)
        self.loading = self.worker.submit(self.detectors.load)
        self.results = collections.OrderedDict()
        self.lock = threading.Lock()
        self.count = 0

    def status(self):
        ready = self.loading.done()
        return dict(version=__version__, loading=not ready,
                    detectors={k: dict(name=v["name"], ready=k in self.detectors.models,
                                       error=self.detectors.errors.get(k)) for k, v in INFO.items()})

    def analyze(self, data, name, mode, shift):
        record, images = self.worker.submit(analysis.analyze, data, name, mode, self.detectors, shift).result()
        with self.lock:
            self.count += 1
            key = str(self.count)
            self.results[key] = record
            while len(self.results) > 20:
                self.results.popitem(last=False)
        return dict(id=key, record=record, images={k: base64.b64encode(v).decode() for k, v in images.items()})

    def result(self, key, cutoff):
        with self.lock:
            record = self.results.get(key)
        if record is None:
            raise InputError("That result is no longer in memory. Analyse the file again.")
        if cutoff is not None:
            record = dict(record, cutoff_view=analysis.cutoff_view(record, cutoff))
        return record


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "RDI"

    def log_message(self, *args):
        pass

    def reply(self, code, body, kind="application/json", extra=()):
        if not isinstance(body, bytes):
            body = json.dumps(body, allow_nan=False).encode()
        self.send_response(code)
        for k, v in [("Content-Type", kind + "; charset=utf-8"), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
                     ("X-Content-Type-Options", "nosniff"), ("Content-Security-Policy", CSP), *extra]:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def refuse(self, code, message):
        self.close_connection = True  # an unread upload may remain on the socket
        self.reply(code, dict(error=message), extra=[("Connection", "close")])

    def local(self):
        """Reject other host names, which blocks DNS rebinding from a web page."""
        port = self.server.server_port
        if self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return True
        self.refuse(403, "This server only answers to localhost.")
        return False

    def do_GET(self):
        if not self.local():
            return
        url = urllib.parse.urlsplit(self.path)
        query = dict(urllib.parse.parse_qsl(url.query))
        app = self.server.app
        if url.path in FILES:
            name, kind = FILES[url.path]
            return self.reply(200, (STATIC / name).read_bytes(), kind)
        if url.path == "/api/status":
            return self.reply(200, app.status())
        if url.path in ("/api/cutoff", "/api/export"):
            try:
                cutoff = float(query["cutoff"]) if query.get("cutoff") else None
                record = app.result(query.get("id"), cutoff)
            except (InputError, ValueError) as e:
                return self.reply(400, dict(error=str(e)))
            if url.path == "/api/cutoff":
                return self.reply(200, record.get("cutoff_view"))
            kind = query.get("format", "json")
            if kind not in ("json", "csv"):
                return self.reply(400, dict(error="Format must be json or csv."))
            body = analysis.to_csv(record) if kind == "csv" else json.dumps(record, indent=2, allow_nan=False)
            name = f"rdi_{record['input']['sha256'][:12]}_{record['input']['mode']}.{kind}"
            return self.reply(200, body.encode(), "text/csv" if kind == "csv" else "application/json",
                              [("Content-Disposition", f'attachment; filename="{name}"')])
        self.reply(404, dict(error="Not found."))

    def do_POST(self):
        if not self.local():
            return
        if self.headers.get("X-RDI") != "1":  # a cross-site page cannot send this header without a refused preflight
            return self.refuse(403, "Missing application header.")
        url = urllib.parse.urlsplit(self.path)
        if url.path != "/api/analyze":
            return self.refuse(404, "Not found.")
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.refuse(411, "Content-Length is required.")
        if not 0 <= length <= MAX_BYTES:
            return self.refuse(413, f"Files over {MAX_BYTES >> 20} MB are not accepted.")
        query = dict(urllib.parse.parse_qsl(url.query))
        data = self.rfile.read(length)
        if len(data) != length:
            return self.refuse(400, "The upload was incomplete.")
        try:
            self.reply(200, self.server.app.analyze(data, query.get("name", "unnamed")[:255], query.get("mode"), query.get("shift") == "1"))
        except InputError as e:
            self.reply(422, dict(error=str(e)))
        except AssetError as e:
            self.reply(503, dict(error=str(e)))
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            self.reply(500, dict(error=f"Unexpected error: {type(e).__name__}: {e}"))


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def __init__(self, port, asset_dir):
        super().__init__((HOST, port), Handler)
        self.app = App(asset_dir)
