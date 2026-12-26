"""Rebuild every number in the revised letter from archived and new scores. No inference. Run in this folder."""
import csv, hashlib, json
from pathlib import Path
from statistics import median
HERE = Path(__file__).resolve().parent
def read(n):
    with open(HERE/n, encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def write(n, rows):
    with open(HERE/n, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
for n, h in [('scores.csv', '3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492'), ('pairs.csv', 'afdab310d53dab8a59fd152d56dc4f6d973c48376d28fd69dc90d453be303818')]:
    assert hashlib.sha256((HERE/n).read_bytes()).hexdigest() == h, n
locked, pairs, new, inputs = read('scores.csv'), read('pairs.csv'), read('perturbation_scores.csv'), read('perturbation_inputs.csv')
assert len(locked) == 11 and len(new) == 352 and len(inputs) == 176
assert all(r['status'] == 'ok' for r in new + inputs)
files = [r['file'] for r in locked]
S = {(r['detector'], r['file'], r['arm'], int(r['dx']), int(r['dy'])): (float(r['logit']), float(r['sigmoid'])) for r in new}
P = {(r['file'], r['arm'], int(r['dx']), int(r['dy'])): r for r in inputs}
UNIT = [(1, 0), (-1, 0), (0, 1), (0, -1)]; ARMS = ['LINEAR', 'VNG', 'PPG', 'AHD', 'DCB', 'DHT', 'AAHD']
def ranks(v):
    return [sum(y < x for y in v) + (sum(y == x for y in v) + 1)/2 for x in v]
def spearman(a, b):
    a, b = ranks(a), ranks(b); ma, mb = sum(a)/len(a), sum(b)/len(b)
    return sum((x-ma)*(y-mb) for x, y in zip(a, b))/(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5
# 1. Locked comparison and cutoff, from archived scores alone.
cat = {}
for r in locked:
    d = [float(r[m+'_VNG'])-float(r[m+'_AHD']) for m in ('UFD', 'CNN')]
    cat[r['file']] = 'tie' if min(map(abs, d)) <= 1e-6 else 'agree' if d[0]*d[1] > 0 else 'oppose'
out = dict(locked={c: list(cat.values()).count(c) for c in ('agree', 'oppose', 'tie')})
assert out['locked'] == dict(agree=1, oppose=3, tie=7)
thr = []
for m in ('UFD', 'CNN'):
    for r in locked:
        a, v = float(r[m+'_AHD']), float(r[m+'_VNG'])
        thr.append(dict(detector=m, file=r['file'], cutoff=.5, rule='sigmoid > 0.5 is above', AHD=repr(a), VNG=repr(v), AHD_above=a > .5, VNG_above=v > .5,
                        crossed=(a > .5) != (v > .5), direction='down' if a > .5 >= v else 'up' if v > .5 >= a else 'none'))
write('threshold_crossings.csv', thr)
out['cutoff_0.5'] = {m: dict(crossed=sum(t['crossed'] for t in thr if t['detector'] == m), of=11, files=[t['file'] for t in thr if t['detector'] == m and t['crossed']],
    above_AHD=sum(t['AHD_above'] for t in thr if t['detector'] == m), above_VNG=sum(t['VNG_above'] for t in thr if t['detector'] == m)) for m in ('UFD', 'CNN')}
# 2. Rendering against the crop shift.
rows = []
for m in ('UFD', 'CNN'):
    for f in files:
        z = lambda arm, dx=0, dy=0: S[m, f, arm, dx, dy][0]
        s = lambda arm, dx=0, dy=0: S[m, f, arm, dx, dy][1]
        old = next(r for r in pairs if r['detector'] == m and r['file'] == f)
        assert z('AHD') == float(old['AHD_z']) and z('VNG') == float(old['VNG_z'])
        dev = [z(a) for a in ARMS]
        rows.append(dict(detector=m, file=f, category=cat[f],
            rmse_render=float(P[f, 'VNG', 0, 0]['rmse']), psnr_render=float(P[f, 'VNG', 0, 0]['psnr']),
            rmse_shift=float(P[f, 'AHD', 1, 0]['rmse']), psnr_shift=float(P[f, 'AHD', 1, 0]['psnr']),
            dz_render=z('VNG')-z('AHD'), dz_shift=z('AHD', 1)-z('AHD'), dz_shift_VNG=z('VNG', 1)-z('VNG'),
            max_abs_unit_shift_AHD=max(abs(z('AHD', *u)-z('AHD')) for u in UNIT), median_abs_unit_shift_AHD=median(abs(z('AHD', *u)-z('AHD')) for u in UNIT),
            range_five_positions=max(z('AHD', *u) for u in UNIT+[(0, 0)])-min(z('AHD', *u) for u in UNIT+[(0, 0)]),
            max_abs_unit_shift_VNG=max(abs(z('VNG', *u)-z('VNG')) for u in UNIT), dz_two_pixel_shift=z('AHD', 2)-z('AHD'),
            render_exceeds_shift=abs(z('VNG')-z('AHD')) > abs(z('AHD', 1)-z('AHD')),
            render_exceeds_largest_unit_shift=abs(z('VNG')-z('AHD')) > max(abs(z('AHD', *u)-z('AHD')) for u in UNIT),
            range_seven_settings=max(dev)-min(dev), lowest_setting=ARMS[dev.index(min(dev))], highest_setting=ARMS[dev.index(max(dev))],
            shift_crosses_half=(s('AHD') > .5) != (s('AHD', 1) > .5), any_unit_shift_AHD_crosses=len({s('AHD', *u) > .5 for u in UNIT+[(0, 0)]}) > 1,
            any_setting_crosses=len({s(a) > .5 for a in ARMS}) > 1, settings_above_half=sum(s(a) > .5 for a in ARMS)))
write('perturbation_results.csv', rows)
for m in ('UFD', 'CNN'):
    q = [r for r in rows if r['detector'] == m]
    med = lambda k: median(abs(r[k]) for r in q)
    out[m] = dict(median_abs_dz_render=med('dz_render'), max_abs_dz_render=max(abs(r['dz_render']) for r in q), median_abs_dz_shift=med('dz_shift'), max_abs_dz_shift=max(abs(r['dz_shift']) for r in q),
        median_abs_dz_shift_VNG=med('dz_shift_VNG'), median_max_unit_shift_AHD=med('max_abs_unit_shift_AHD'), median_abs_dz_two_pixel=med('dz_two_pixel_shift'),
        median_range_seven=med('range_seven_settings'), median_range_five_positions=med('range_five_positions'), min_range_seven=min(r['range_seven_settings'] for r in q), max_range_seven=max(r['range_seven_settings'] for r in q),
        render_exceeds_shift=sum(r['render_exceeds_shift'] for r in q), render_exceeds_largest_unit_shift=sum(r['render_exceeds_largest_unit_shift'] for r in q),
        spearman_rmse_dz=spearman([r['rmse_render'] for r in q], [abs(r['dz_render']) for r in q]),
        shift_crossings=[r['file'] for r in q if r['shift_crosses_half']], unit_shift_crossings=[r['file'] for r in q if r['any_unit_shift_AHD_crosses']],
        setting_crossings={r['file']: r['settings_above_half'] for r in q if r['any_setting_crosses']},
        median_abs_dz_vs_AHD={a: median(abs(S[m, f, a, 0, 0][0]-S[m, f, 'AHD', 0, 0][0]) for f in files) for a in ARMS if a != 'AHD'})
q = [r for r in rows if r['detector'] == 'UFD']
out['pixels'] = {k: dict(median=median(r[k] for r in q), min=min(r[k] for r in q), max=max(r[k] for r in q)) for k in ('rmse_render', 'psnr_render', 'rmse_shift', 'psnr_shift')}
out['pixels']['shift_rmse_larger'] = sum(r['rmse_shift'] > r['rmse_render'] for r in q)
(HERE/'summary.json').write_text(json.dumps(out, indent=2))
if __name__ == '__main__': print(json.dumps(out, indent=1))
