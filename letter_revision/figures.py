"""Draw both figures from the result tables. No inference."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
def read(n):
    with open(H/n, encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
scores, results = read('perturbation_scores.csv'), read('perturbation_results.csv')
files = [r['file'] for r in read('scores.csv')]
short = [f.split('-')[0].split('.')[0] for f in files]
S = {(r['detector'], r['file'], r['arm'], int(r['dx']), int(r['dy'])): float(r['logit']) for r in scores}
BLUE, RED, GRAY, INK = '#2a78d6', '#c8501e', '#9aa3a8', '#30383c'
plt.rcParams.update({'font.size': 7.5, 'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': GRAY, 'xtick.color': INK, 'ytick.color': INK, 'text.color': INK, 'axes.labelcolor': INK})
def frame(height):
    fig, axes = plt.subplots(1, 2, figsize=(3.5, height), sharey=True)
    for ax, t in zip(axes, ('UniversalFakeDetect', 'CNNDetection')):
        ax.set_title(t, fontsize=7.5)
        ax.set_yticks(range(11), short); ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
        for y in (1.5, 7.5): ax.axhline(y, lw=.5, color='.82')
    axes[0].invert_yaxis()
    return fig, axes
# Fig. 1: all seven settings on the logit scale.
fig, axes = frame(2.75)
for ax, m in zip(axes, ('UFD', 'CNN')):
    ax.axvline(0, color=INK, lw=.8, ls='--')
    for y, f in enumerate(files):
        v = {a: S[m, f, a, 0, 0] for a in ('LINEAR', 'VNG', 'PPG', 'AHD', 'DCB', 'DHT', 'AAHD')}
        ax.plot([min(v.values()), max(v.values())], [y, y], color='#cdd3d6', lw=1.2, zorder=1)
        ax.scatter([v[a] for a in v if a not in ('AHD', 'VNG')], [y]*5, marker='|', s=22, color=GRAY, lw=.9, zorder=2, label='Other five' if not y else None)
        ax.scatter(v['AHD'], y, s=24, facecolors='white', edgecolors=BLUE, lw=1.3, zorder=3, label='AHD' if not y else None)
        ax.scatter(v['VNG'], y, s=15, color=RED, marker='D', lw=0, zorder=4, label='VNG' if not y else None)
axes[0].set_xlim(-12.5, 6); axes[0].set_xticks([-10, -5, 0, 5]); axes[1].set_xlim(-34, 3); axes[1].set_xticks([-30, -20, -10, 0])
fig.supxlabel('Logit (dashed line: sigmoid 0.5)', fontsize=7.5, y=.085)
fig.subplots_adjust(left=.2, right=.985, top=.93, bottom=.215, wspace=.09)
fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False, bbox_to_anchor=(.55, -.025), handletextpad=.3)
fig.savefig(H/'settings.pdf', metadata={'CreationDate': None})
# Fig. 2: rendering change against the crop-shift reference.
fig, axes = frame(2.6)
for ax, m in zip(axes, ('UFD', 'CNN')):
    for y, f in enumerate(files):
        r = next(r for r in results if r['detector'] == m and r['file'] == f)
        u = [abs(S[m, f, 'AHD', *d]-S[m, f, 'AHD', 0, 0]) for d in [(1, 0), (-1, 0), (0, 1), (0, -1)]]
        ax.plot([min(u), max(u)], [y, y], color='#cdd3d6', lw=4.5, solid_capstyle='butt', zorder=1, label='Four one-pixel shifts' if not y else None)
        ax.scatter(u[0], y, marker='|', s=42, color=INK, lw=1.2, zorder=2, label='Primary shift' if not y else None)
        ax.scatter(abs(float(r['dz_render'])), y, s=15, color=RED, marker='D', lw=0, zorder=3, label='AHD to VNG' if not y else None)
    ax.set_xlim(-.12, 4.15); ax.set_xticks(range(5))
fig.supxlabel('Absolute logit change', fontsize=7.5, y=.09)
fig.subplots_adjust(left=.2, right=.985, top=.925, bottom=.225, wspace=.09)
fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False, bbox_to_anchor=(.53, -.025), handletextpad=.4, columnspacing=1)
fig.savefig(H/'shift.pdf', metadata={'CreationDate': None})
# Fig. 3: two CC0 crops, checked against the archived digests.
import hashlib
import numpy as np
source = {r['file']: r for r in read('source_manifest.csv')}
fig, axes = plt.subplots(2, 3, figsize=(3.5, 2.95))
for row, name in zip(axes, ('pix924.nef', 'pix1341.nef')):
    crop = {}
    for arm in ('AHD', 'VNG'):
        crop[arm] = np.rint(plt.imread(H/'crops'/(name.split('.')[0]+arm+'.png'))*255).astype(np.uint8)
        assert hashlib.sha256(crop[arm].tobytes()).hexdigest() == source[name][arm+'_crop']
    u = next(r for r in results if r['detector'] == 'UFD' and r['file'] == name)
    diff = np.abs(crop['AHD'].astype(int)-crop['VNG'])
    assert abs(np.sqrt((diff.astype(float)**2).mean())-float(u['rmse_render'])) < 1e-9
    for ax, im, t in zip(row, (crop['AHD'], crop['VNG'], np.minimum(diff*8, 255).astype(np.uint8)), ('AHD', 'VNG', r'Difference $\times$ 8')):
        ax.imshow(im, interpolation='nearest'); ax.set_xticks([]); ax.set_yticks([]); ax.spines[:].set_visible(False)
        if name == 'pix924.nef': ax.set_title(t, fontsize=7.5, pad=3)
    dz = f"{float(u['dz_render']):+.2f}".replace('-', '\u2212')
    row[0].text(0, -.05, f"{name.split('.')[0]}: RMSE {float(u['rmse_render']):.2f}, UFD logit change {dz}", transform=row[0].transAxes, va='top', fontsize=7.5)
fig.subplots_adjust(left=.005, right=.995, top=.935, bottom=.065, wspace=.03, hspace=.15)
fig.savefig(H/'samples.pdf', dpi=300, metadata={'CreationDate': None})
# Table I body.
tex = []
R = {(r['detector'], r['file']): r for r in results}; L = {r['file']: r for r in read('scores.csv')}
def score(v):
    v = float(v)
    if v >= .001: return f'{v:.3f}'
    m, e = f'{v:.1e}'.split('e'); return rf'${m}\times10^{{{int(e)}}}$'
sg = lambda v: f'${float(v):+.3f}$'
for i, f in enumerate(files):
    u, c, l = R['UFD', f], R['CNN', f], L[f]
    if i in (2, 8): tex.append(r'\addlinespace')
    tex.append(' & '.join([short[i], f"{float(u['rmse_render']):.2f}", f"{float(u['psnr_render']):.1f}", f"{float(u['rmse_shift']):.2f}", score(l['UFD_AHD']), score(l['UFD_VNG']), sg(u['dz_render']), sg(u['dz_shift']),
        score(l['CNN_AHD']), score(l['CNN_VNG']), sg(c['dz_render']), sg(c['dz_shift']), {'agree': 'Agree', 'oppose': 'Oppose', 'tie': 'Tie'}[u['category']]])+r'\\')
(H/'table.tex').write_text('\n'.join(tex)+'\n')
