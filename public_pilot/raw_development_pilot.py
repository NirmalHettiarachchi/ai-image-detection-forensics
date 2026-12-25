# Paired RAW development feasibility only; all inputs are excluded from final tests.
import sys, json, csv, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inspect_files import O, develop, rawpy
import verify_ufd as ufd
import torch
from PIL import Image
torch.set_num_threads(2)
visual, head = ufd.load()
rows = []
logs = sorted(O.glob('pix*.json'))
assert len(logs) == 3
for log in logs:
    d = json.loads(log.read_text())
    p = O / d['file']
    assert hashlib.file_digest(p.open('rb'), 'sha256').hexdigest() == d['sha256'] == d['expected']
    variants = [('AHD', develop(str(p)))]
    with rawpy.imread(str(p)) as r:
        variants.append(('VNG', r.postprocess(demosaic_algorithm=rawpy.DemosaicAlgorithm.VNG, use_camera_wb=True, use_auto_wb=False, no_auto_bright=True, output_bps=8, output_color=rawpy.ColorSpace.sRGB, gamma=(2.4,12.92), highlight_mode=rawpy.HighlightMode.Clip, median_filter_passes=0, half_size=False, bright=1.0, user_flip=None)))
    for name, a in variants:
        with torch.no_grad(): value = head(visual(ufd.prep(Image.fromarray(a))[None])).sigmoid().item()
        rows.append(dict(id=d['id'], source_url=d['url'], original_sha256=d['sha256'], pipeline=name, pixel_sha256=hashlib.sha256(a.tobytes()).hexdigest(), shape=str(a.shape), libraw=str(rawpy.libraw_version), score=value))
        print(d['id'], name, value, flush=True)
out = Path(__file__).with_name('raw_development_scores.csv')
with out.open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
