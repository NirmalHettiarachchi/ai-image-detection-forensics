"""Check digests, then check the letter's numbers against the data. Standard library only."""
import csv, hashlib, json, re
from pathlib import Path
H = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if (H/'SHA256SUMS').exists():
    for line in (H/'SHA256SUMS').read_text().splitlines():
        d, n = line.split('  ', 1); assert sha(H/n) == d, 'changed: '+n
for line in (H/'perturbation_lock.txt').read_text().splitlines()[:2]:
    d, n = line.split(); assert sha(H/n) == d, 'changed since scoring: '+n
stored = {n: (H/n).read_bytes() for n in ('summary.json', 'threshold_crossings.csv', 'perturbation_results.csv')}
import analyze
for n, b in stored.items(): assert (H/n).read_bytes() == b, 'not reproduced: '+n
s, tex = json.loads(stored['summary.json']), re.sub(r'\s+', ' ', (H/'letter.tex').read_text(encoding='utf8'))
U, C, P = s['UFD'], s['CNN'], s['pixels']
a0600 = next(r for r in csv.DictReader(open(H/'threshold_crossings.csv')) if r['detector'] == 'UFD' and r['file'].startswith('a0600'))
assert (round(float(a0600['AHD']), 7), round(float(a0600['VNG']), 7)) == (.5299386, .2093945)
score = lambda arm: next(float(r['sigmoid']) for r in csv.DictReader(open(H/'perturbation_scores.csv')) if (r['detector'], r['arm'], r['dx'], r['dy']) == ('UFD', arm, '0', '0') and r['file'].startswith('pix1341'))
claims = [f"was {U['median_abs_dz_render']:.2f} for UFD and {C['median_abs_dz_render']:.2f} for CNNDetection, with maxima of {U['max_abs_dz_render']:.2f} and {C['max_abs_dz_render']:.2f}",
    f"median RMSE of {P['rmse_render']['median']:.2f} code values (PSNR {P['psnr_render']['median']:.1f}~dB)", f"median RMSE {P['rmse_shift']['median']:.2f} against {P['rmse_render']['median']:.2f}",
    f"was ${U['spearman_rmse_dz']:.2f}$ for UFD and ${C['spearman_rmse_dz']:.2f}$", f"was {U['median_abs_dz_shift']:.2f} for UFD and {C['median_abs_dz_shift']:.2f} for CNNDetection",
    f"was {U['median_range_seven']:.2f} logits for UFD and {C['median_range_seven']:.2f}", f"greater on {U['render_exceeds_largest_unit_shift']} photographs for UFD and {C['render_exceeds_largest_unit_shift']} for",
    f"on {s['cutoff_0.5']['UFD']['crossed']} of 11 photographs and CNNDetection on {s['cutoff_0.5']['CNN']['crossed']} of 11", f"sides of 0.5 on {len(U['setting_crossings'])} of 11 photographs and CNNDetection on none",
    f"median range was {U['median_range_five_positions']:.2f} logits for UFD and {C['median_range_five_positions']:.2f} for CNNDetection, against {U['median_range_seven']:.2f} and {C['median_range_seven']:.2f}",
    f"on {len(U['unit_shift_crossings'])} of 11 photographs across the crop positions and CNNDetection on {len(C['unit_shift_crossings'])}",
    f"was {score('AHD'):.3f} with AHD and {score('DCB'):.3f} with DCB"]
for c in claims: assert c in tex, c
assert U['render_exceeds_shift'] == C['render_exceeds_shift'] == 6 and P['shift_rmse_larger'] == 11 and not C['setting_crossings'] and len(U['shift_crossings']) == 2 and not C['shift_crossings']
assert s['locked'] == dict(agree=1, oppose=3, tie=7)
print(f'Verified: digests, {len(claims)} quoted statements, locked counts 1/3/7, crossings 1/11 and 0/11.')
