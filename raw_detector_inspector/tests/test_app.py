"""Fast tests with stub detectors. No weights needed: python -m unittest discover tests"""
import csv
import http.client
import io
import json
import sys
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
from PIL import Image

from rdi import analysis, assets, imaging as im
from rdi.server import MAX_BYTES, Server

DNG = (ROOT / "tests" / "constructed_bayer.dng").read_bytes()  # random mosaic, not a photograph


class Stub:
    """Scores depend on the pixels, so arms differ."""
    def __init__(self, fail=()):
        self.models = {"UFD": 1, "CNN": 1}
        self.errors = {}
        self.fail = fail

    def load(self):
        pass

    def score(self, key, crop):
        if key in self.fail:
            raise RuntimeError("stub failure")
        z = float(crop.mean() / 100 - (1 if key == "UFD" else 5))
        return dict(logit=z, sigmoid=float(1 / (1 + np.exp(-z))))


def encode(array, fmt="PNG", **kw):
    out = io.BytesIO()
    Image.fromarray(array).save(out, fmt, **kw)
    return out.getvalue()


NOISE = np.random.default_rng(1).integers(0, 256, (301, 260, 3), dtype=np.uint8)


class Rules(unittest.TestCase):
    def test_tie_rule_boundary(self):
        self.assertEqual(analysis.joint_category(1e-6, .5), "numerical tie")
        self.assertEqual(analysis.joint_category(1.1e-6, .5), "agreement")
        self.assertEqual(analysis.joint_category(-1.1e-6, .5), "opposition")
        self.assertEqual(analysis.joint_category(-.1, -.1), "agreement")

    def test_archived_counts(self):
        with open(ROOT / "tests" / "archived_scores.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        got = [analysis.joint_category(float(r["UFD_delta"]), float(r["CNN_delta"])) for r in rows]
        self.assertEqual([got.count(c) for c in ("agreement", "opposition", "numerical tie")], [1, 3, 7])
        for key, expected in (("UFD", 1), ("CNN", 0)):
            crossed = 0
            for r in rows:
                rec = dict(detectors={key: dict(scores={a: dict(sigmoid=float(r[f"{key}_{a}"])) for a in ("AHD", "VNG")})})
                crossed += analysis.cutoff_view(rec, .5)["detectors"][key]["crossed_AHD_to_VNG"]
            self.assertEqual((crossed, len(rows)), (expected, 11))

    def test_cutoff_is_strict_and_labelled(self):
        rec = dict(detectors=dict(UFD=dict(scores=dict(image=dict(sigmoid=.5)))))
        view = analysis.cutoff_view(rec, .5)
        self.assertFalse(view["detectors"]["UFD"]["above"]["image"])
        self.assertFalse(view["user_selected"])
        self.assertTrue(analysis.cutoff_view(rec, .4)["user_selected"])
        for bad in (0, 1, float("nan"), float("inf")):
            self.assertRaises(ValueError, analysis.cutoff_view, rec, bad)

    def test_crop_matches_torchvision(self):
        from torchvision.transforms import CenterCrop
        for h, w in [(224, 224), (225, 227), (301, 260), (226, 229)]:
            a = np.random.default_rng(h).integers(0, 256, (h, w, 3), dtype=np.uint8)
            self.assertTrue(np.array_equal(im.take_crop(a, *im.crop_origin(w, h)), np.asarray(CenterCrop(224)(Image.fromarray(a)))))

    def test_known_rmse(self):
        a = np.zeros((224, 224, 3), np.uint8)
        d = im.pixel_difference(a, a + 5)
        self.assertAlmostEqual(d["rmse"], 5)
        self.assertAlmostEqual(d["psnr_db"], 34.1514, 3)
        self.assertIsNone(im.pixel_difference(a, a)["psnr_db"])


class Check(unittest.TestCase):
    def test_verdicts(self):
        import copy
        from rdi.check import FIXTURE, compare
        e = json.loads((FIXTURE / "expected.json").read_text())
        self.assertEqual(im.sha((FIXTURE / e["file"]).read_bytes()), e["sha256"])
        scores = {k: {a: dict(logit=z, sigmoid=e["sigmoid"][k].get(a)) for a, z in v.items()} for k, v in e["logit"].items()}
        good = dict(input=dict(sha256=e["sha256"]), rendering=dict(render_sha256=e["render_sha256"]), crop=dict(sha256=e["crop_sha256"]),
                    detectors={k: dict(scores=v) for k, v in scores.items()}, joint_comparison=dict(category=e["category"]))
        self.assertEqual(compare(good, e)[0], "EXACT")
        for change, verdict in ((1e-4, "CLOSE"), (.01, "DIFFERENT")):
            r = copy.deepcopy(good)
            r["detectors"]["CNN"]["scores"]["VNG"]["logit"] += change
            self.assertEqual(compare(r, e)[0], verdict)
        r = copy.deepcopy(good)
        r["crop"]["sha256"] = dict(r["crop"]["sha256"], VNG="0")
        self.assertEqual(compare(r, e)[0], "DIFFERENT")
        r = copy.deepcopy(good)
        r["detectors"]["CNN"] = dict(error="missing")
        self.assertEqual(compare(r, e)[0], "DIFFERENT")


class Assets(unittest.TestCase):
    def test_missing_and_corrupt(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertRaisesRegex(assets.AssetError, "setup", assets.check, "cnn.pth", d)
            Path(d, "cnn.pth").write_bytes(b"wrong")
            self.assertRaisesRegex(assets.AssetError, "does not match", assets.check, "cnn.pth", d)
            from rdi.detectors import Detectors
            detectors = Detectors(d)
            detectors.load()
            self.assertEqual(set(detectors.errors), {"UFD", "CNN"})
            self.assertRaises(assets.AssetError, analysis.analyze, encode(NOISE), "x", "standard", detectors)


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server(0, "unused")
        cls.server.app.loading.result()
        cls.server.app.detectors = Stub()
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=60)
        c.request(method, path, body, headers or {})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, data, r.headers

    def analyze(self, data, mode, name="x.bin", shift=0):
        q = urllib.parse.urlencode(dict(name=name, mode=mode, shift=shift))
        code, body, _ = self.request("POST", "/api/analyze?" + q, data, {"X-RDI": "1"})
        return code, json.loads(body)

    def test_bound_to_loopback(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_static_files(self):
        for p in ("/", "/app.js", "/style.css"):
            self.assertEqual(self.request("GET", p)[0], 200)
        self.assertEqual(self.request("GET", "/../assets.py")[0], 404)

    def test_foreign_host_and_missing_header_refused(self):
        self.assertEqual(self.request("GET", "/api/status", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.request("POST", "/api/analyze?mode=standard", b"x")[0], 403)

    def test_oversize_refused_before_reading(self):
        self.assertEqual(self.request("POST", "/api/analyze?mode=standard", headers={"X-RDI": "1", "Content-Length": str(MAX_BYTES + 1)})[0], 413)

    def test_standard_png_and_jpeg(self):
        code, r = self.analyze(encode(NOISE), "standard")
        self.assertEqual(code, 200)
        self.assertEqual(r["record"]["crop"]["windows"]["image"], dict(x=18, y=38))
        self.assertEqual(r["record"]["crop"]["sha256"]["image"], im.sha(NOISE[38:262, 18:242].tobytes()))
        self.assertNotIn("joint_comparison", r["record"])
        self.assertEqual(self.analyze(encode(NOISE, "JPEG"), "standard")[0], 200)

    def test_standard_errors(self):
        whole = encode(NOISE)
        cases = [(b"", "empty"), (b"not an image", "Not a readable"), (whole[:len(whole) // 2], "damaged"),
                 (encode(NOISE[:100]), "at least 224"), (encode(NOISE, "BMP"), "Not a readable"), (DNG, "Not a readable"),
                 (encode(np.zeros((300, 300), np.uint16)), "high-bit-depth")]
        for data, text in cases:
            code, r = self.analyze(data, "standard")
            self.assertEqual(code, 422, text)
            self.assertIn(text, r["error"])

    def test_alpha_and_orientation_disclosed(self):
        rgba = np.dstack([NOISE, np.full(NOISE.shape[:2], 9, np.uint8)])
        self.assertIn("Transparency", self.analyze(encode(rgba), "standard")[1]["record"]["notes"][0])
        exif = Image.Exif()
        exif[274] = 6
        self.assertIn("orientation 6", self.analyze(encode(NOISE, "JPEG", exif=exif), "standard")[1]["record"]["notes"][0])

    def test_raw_mode_and_exports(self):
        code, r = self.analyze(DNG, "raw", "=cmd.dng", 1)
        self.assertEqual(code, 200)
        rec = r["record"]
        # Digest recorded for this constructed mosaic by the study's own LibRaw check.
        self.assertEqual(rec["rendering"]["render_sha256"]["AHD"], "8b08fa919bb89884d9c3a59d41f8a6040b612e04fa54acdd0633d13367e3b328")
        self.assertEqual(rec["crop"]["windows"]["AHD_shift"], dict(x=81, y=48))
        self.assertIn(rec["joint_comparison"]["category"], ("agreement", "opposition", "numerical tie"))
        code, body, head = self.request("GET", f"/api/export?id={r['id']}&format=json&cutoff=0.3")
        out = json.loads(body)
        self.assertTrue(out["cutoff_view"]["user_selected"])
        self.assertNotIn(r["images"]["AHD"][:60], body.decode())
        self.assertIn("attachment", head["Content-Disposition"])
        rows = list(csv.DictReader(io.StringIO(self.request("GET", f"/api/export?id={r['id']}&format=csv")[1].decode())))
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]["file_name"], "'=cmd.dng")
        self.assertEqual(rows[0]["cutoff"], "")
        self.assertEqual(float(rows[0]["logit"]), rec["detectors"]["UFD"]["scores"]["AHD"]["logit"])

    def test_raw_errors(self):
        for data in (b"not raw", encode(NOISE), DNG[:5000]):
            code, r = self.analyze(data, "raw")
            self.assertEqual(code, 422, r)

    def test_one_detector_failing_gives_no_joint_result(self):
        old, self.server.app.detectors = self.server.app.detectors, Stub(fail=("CNN",))
        try:
            rec = self.analyze(DNG, "raw")[1]["record"]
        finally:
            self.server.app.detectors = old
        self.assertIn("error", rec["detectors"]["CNN"])
        self.assertIsNone(rec["joint_comparison"]["category"])

    def test_bad_cutoff_and_expired_result(self):
        r = self.analyze(encode(NOISE), "standard")[1]
        self.assertEqual(self.request("GET", f"/api/cutoff?id={r['id']}&cutoff=2")[0], 400)
        self.assertEqual(self.request("GET", "/api/export?id=999")[0], 400)


if __name__ == "__main__":
    unittest.main()
