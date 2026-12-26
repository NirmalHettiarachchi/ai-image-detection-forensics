"""Build the revised local manuscript from archived analysis in private scratch space."""
from pathlib import Path
import subprocess,sys,os,shutil,tempfile,hashlib
base=Path(__file__).resolve().parent
os.chdir(base)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
subprocess.run([sys.executable,'claims.py'],check=True,env=env)
with tempfile.TemporaryDirectory(prefix='review_',dir=base) as tmp:
    work=Path(tmp)
    shutil.copytree('project',work/'project')
    p=work/'project'
    for s in ['followup/analyze.py','followup/figures.py','scale_audit/report.py']:
        subprocess.run([sys.executable,s],cwd=p,check=True,env=env)
    for n in ['followup/summary.csv','followup/table.tex','scale_audit/table.tex','scale_audit/summary.csv','scale_audit/diagnostics.csv']:
        assert (p/n).read_bytes()==(base/'project'/n).read_bytes(),n
    subprocess.run([sys.executable,str(base/'score_figures.py')],cwd=work,check=True,env=env)
    shutil.copyfile('manuscript.tex',work/'manuscript.tex')
    tex=['pdflatex','-interaction=nonstopmode','-halt-on-error','manuscript.tex']
    for cmd in [tex,['bibtex','manuscript'],tex,tex]:
        subprocess.run(cmd,cwd=work,check=True)
    log=(work/'manuscript.log').read_text(errors='replace')
    assert not any(s in log for s in ['Overfull','LaTeX Warning:','undefined references','undefined citations'])
    shutil.copyfile(work/'manuscript.pdf','manuscript.pdf')
    print('Review PDF SHA-256',hashlib.sha256(Path('manuscript.pdf').read_bytes()).hexdigest())
