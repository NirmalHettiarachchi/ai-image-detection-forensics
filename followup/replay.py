"""Run inside a clean venv from project root. Isolate from the pilot's optional dependencies."""
import os,sys,subprocess,shutil,json,hashlib
from pathlib import Path
from analyze import read,write,D
root=Path.cwd()
work=root/'tmp/f2/isolated'
work.mkdir(exist_ok=True)
assert sys.prefix!=sys.base_prefix
def link(p):
    target=work/p
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():os.link(root/p,target)
for line in (D/'lock.sha256').read_text().splitlines():
    digest,name=line.split('  ')
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    link(name)
link('followup/lock.sha256')
for p in ['tmp/clip.pt','tmp/head.pth','tmp/model.py','tmp/f2/cnn.pth','tmp/f2/demo.py','tmp/f2/resnet.py','tmp/f2/LicenseAdobe.txt','tmp/f2/LicenseAdobeMIT.txt']:
    link(p)
rows=read(D/'manifest.csv')
for r in rows:
    p=Path('tmp/f2')/r['file']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    link(p)
write(work/'tmp/f2/attempts.csv',[{k:r[k] for k in ['file','sha256']} for r in rows])
def run(*cmd):
    subprocess.run([sys.executable,*cmd],cwd=work,check=True)
run('followup/models.py')
run('followup/screen.py')
for r,t in zip(rows,read(work/'tmp/f2/screen.csv'),strict=True):
    for k in ['file','sha256','AHD','VNG','AHD_crop','VNG_crop','distance','dhash','qc','Model','maker_serial','dng50735','artist315','dc_creator']:
        assert r[k]==t[k],(r['file'],k)
run('followup/score.py')
print('replayed',flush=True)
