"""python build.py. Needs pdfLaTeX and BibTeX with IEEEtran and newtx. Writes the three PDFs to the parent folder."""
from pathlib import Path
import re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = Path(__file__).resolve().parent
def make(v):
    with tempfile.TemporaryDirectory() as t:
        for p in H.iterdir():
            if p.suffix in ('.tex', '.bib', '.sty', '.pdf'): shutil.copyfile(p, Path(t, p.name))
        tex = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-jobname=article', '\\def\\version{%s}\\input{article}' % v]
        for c in (tex, ['bibtex', 'article'], tex, tex, tex):
            p = subprocess.run(c, cwd=t, capture_output=True)
            if p.returncode: sys.exit(p.stdout.decode(errors='replace')[-1800:])
        log = Path(t, 'article.log').read_text(errors='replace')
        assert 'undefined' not in log.lower().replace('undefined on input line 0', ''), re.findall('.*ndefined.*', log)
        shutil.copyfile(Path(t, 'article.pdf'), H.parent/(('preprint' if v == 'preprint' else 'elcvia_'+v)+'.pdf'))
        return v, re.findall('Overfull.*|Output written.*', log)
versions = ("named", "blind", "preprint")
for r in ThreadPoolExecutor(3).map(make, versions): print(*r)
