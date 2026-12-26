"""python build.py. Needs Python with matplotlib, and pdfLaTeX and BibTeX with IEEEtran."""
from pathlib import Path
import re, shutil, subprocess, sys, tempfile
H = Path(__file__).resolve().parent
for s in ('analyze.py', 'figures.py'):
    subprocess.run([sys.executable, H/s], cwd=H, check=True, stdout=subprocess.DEVNULL)
with tempfile.TemporaryDirectory() as t:
    for n in ('letter.tex', 'letter.bib', 'author_details.tex', 'table.tex', 'settings.pdf', 'shift.pdf', 'samples.pdf'): shutil.copyfile(H/n, Path(t, n))
    tex = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'letter.tex']
    for c in (tex, ['bibtex', 'letter'], tex, tex):
        p = subprocess.run(c, cwd=t, capture_output=True)
        if p.returncode: sys.exit(p.stdout.decode(errors='replace')[-1500:])
        if c[0] == 'bibtex' and b'Warning' in p.stdout: print(p.stdout.decode(errors='replace'))
    log = Path(t, 'letter.log').read_text(errors='replace')
    print('\n'.join(l for l in log.splitlines() if re.search('Warning|Overfull|Underfull|Output written', l)))
    assert 'undefined' not in log and 'multiply defined' not in log
    shutil.copyfile(Path(t, 'letter.pdf'), H/'letter.pdf')
