"""Exploratory crop-shift and demosaic comparison. Run from project root with the pinned environment.
  python letter_revision/perturb.py prepare SHARD NSHARDS   render, verify hashes, save crops
  python letter_revision/perturb.py score UFD|CNN           run inference over saved crops
"""
import sys, csv, hashlib, json, math, datetime
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = ['followup', '.']
import numpy as np
from PIL import Image
HERE = Path('letter_revision'); WORK = Path('tmp/perturb'); WORK.mkdir(parents=True, exist_ok=True)
SIZE = 224
UNIT = [(1, 0), (-1, 0), (0, 1), (0, -1)]
EXTRA = ['LINEAR', 'PPG', 'DCB', 'DHT', 'AAHD']
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
    with open(p, encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def write(p, rows):
    with open(p, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
def included(): return [r for r in read('followup/manifest.csv') if r['decision'] == 'include']
def variants(arm):
    if arm == 'AHD': return [(0, 0)] + UNIT + [(2, 0)]
    if arm == 'VNG': return [(0, 0)] + UNIT
    return [(0, 0)]
def prepare(shard, n):
    import rawpy
    from raw_sensitivity import fixed
    assert rawpy.__version__ == '0.25.1' and rawpy.libraw_version == (0, 21, 4)
    rows = []
    for r in included()[shard::n]:
        path = Path('tmp/f2') / r['file']
        assert sha(path.read_bytes()) == r['sha256']
        base = {}
        for arm in ['AHD', 'VNG'] + EXTRA:
            row0 = dict(file=r['file'], source=r['source'], sha256=r['sha256'], arm=arm)
            try:
                with rawpy.imread(str(path)) as raw:
                    rgb = raw.postprocess(demosaic_algorithm=rawpy.DemosaicAlgorithm[arm], **fixed)
                assert rgb.dtype == np.uint8 and str(rgb.shape) == r['shape'], 'shape'
                if arm in ('AHD', 'VNG'): assert sha(rgb.tobytes()) == r[arm], 'render hash'
                h, w, _ = rgb.shape
                x0, y0 = round((w-SIZE)/2), round((h-SIZE)/2)
                for dx, dy in variants(arm):
                    x, y = x0+dx, y0+dy
                    assert 0 <= x <= w-SIZE and 0 <= y <= h-SIZE, 'window leaves frame'
                    crop = np.ascontiguousarray(rgb[y:y+SIZE, x:x+SIZE])
                    digest = sha(crop.tobytes())
                    if (dx, dy) == (0, 0):
                        base[arm] = crop
                        if arm in ('AHD', 'VNG'): assert digest == r[arm+'_crop'], 'crop hash'
                    ref = base[arm] if (dx, dy) != (0, 0) else base['AHD']
                    rmse = math.sqrt(np.mean((crop.astype(np.float64)-ref)**2))
                    np.save(WORK/(digest+'.npy'), crop)
                    rows.append(dict(row0, dx=dx, dy=dy, x=x, y=y, width=w, height=h, render_sha256=sha(rgb.tobytes()), crop_sha256=digest,
                        reference=(arm if (dx, dy) != (0, 0) else 'AHD')+' unshifted', rmse=rmse,
                        psnr=20*math.log10(255/rmse) if rmse else '', status='ok'))
            except Exception as e:
                rows.append(dict(row0, dx='', dy='', x='', y='', width='', height='', render_sha256='', crop_sha256='', reference='', rmse='', psnr='', status='failure: '+repr(e)))
            print(r['file'], arm, rows[-1]['status'], flush=True)
    write(WORK/f'inputs_{shard}.csv', rows)
def score(m):
    from models import torch, cnn, prep, u
    assert torch.__version__.startswith('2.9.0') and torch.get_num_threads() == 2
    model, transform = (cnn()[0], prep) if m == 'CNN' else (torch.nn.Sequential(*u.load()).eval(), u.prep)
    inputs = [r for p in sorted(WORK.glob('inputs_*.csv')) for r in read(p)]
    locked = {(r['file'], a): float(r[a+'_z']) for r in read(HERE/'pairs.csv') if r['detector'] == m for a in ('AHD', 'VNG')}
    inputs.sort(key=lambda r: (r['dx'], r['dy']) != ('0', '0') or r['arm'] not in ('AHD', 'VNG'))
    out = []
    for r in inputs:
        row = dict(detector=m, **{k: r[k] for k in ['file', 'source', 'arm', 'dx', 'dy', 'crop_sha256']})
        if r['status'] != 'ok':
            out.append(dict(row, logit='', sigmoid='', status=r['status'])); continue
        crop = np.load(WORK/(r['crop_sha256']+'.npy'))
        assert sha(crop.tobytes()) == r['crop_sha256']
        with torch.inference_mode():
            z = model(transform(Image.fromarray(crop))[None]); s = z.sigmoid().item(); z = z.item()
        if (r['dx'], r['dy']) == ('0', '0') and (r['file'], r['arm']) in locked:
            assert z == locked[r['file'], r['arm']], ('archived logit mismatch', r['file'], r['arm'], z)
        out.append(dict(row, logit=z, sigmoid=s, status='ok'))
        print(m, r['file'], r['arm'], r['dx'], r['dy'], z, flush=True)
    write(WORK/f'scores_{m}.csv', out)
if __name__ == '__main__':
    prepare(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == 'prepare' else score(sys.argv[2])
