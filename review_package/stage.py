"""Build an asset-free workspace. Run with python review_package/stage.py TARGET [--references]."""
from pathlib import Path
import hashlib,shutil,sys
pkg=Path(__file__).resolve().parent
src=pkg/'project'
dest=Path(sys.argv[1]).resolve()
refs='--references' in sys.argv
if not refs:dest.mkdir(parents=True,exist_ok=False)
assert not (dest/'tmp').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f in src.rglob('*'):
    if not f.is_file() or '__pycache__' in f.parts:continue
    rel=f.relative_to(src)
    if not refs and f.suffix.lower() not in ['.py','.bib','.sha256','.md','.txt'] and f.name not in ['manifest.csv','exclusions.csv','raw_prior_keys.csv','raw_feasibility_manifest.csv','verification.json']:continue
    t=dest/rel
    t.parent.mkdir(exist_ok=True,parents=True)
    if t.exists():assert sha(t)==sha(f),rel
    else:shutil.copyfile(f,t)
if refs:
    for idx in ['development.sha256','followup/lock.sha256','scale_audit/audit.sha256']:
        for line in (dest/idx).read_text().splitlines():
            h,name=line.split('  ',1)
            if idx=='development.sha256' and name in ('manuscript_draft.pdf','manuscript_draft.tex'):name='followup/pilot_archive/'+name
            assert sha(dest/name)==h,name
assert not any(p.suffix.lower() in ('.pt','.pth','.nef','.dng','.png','.dll','.pyd') for p in dest.rglob('*'))
print('Verified staging inputs',sum(p.is_file() for p in dest.rglob('*')),'reference phase',refs)
