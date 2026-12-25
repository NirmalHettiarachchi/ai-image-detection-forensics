"""From project root, with assertions enabled. Never write to historical results."""
import argparse,sys,subprocess,shutil,json,tempfile,hashlib,platform
from pathlib import Path
from verify import verify,read
assert __debug__
A=Path('scale_audit')
B=Path('tmp/f2')
ap=argparse.ArgumentParser()
ap.add_argument('mode',choices=['saved','cached','public'])
ap.add_argument('--other-machine',action='store_true')
ap.add_argument('--paper',action='store_true')
args=ap.parse_args()
def run(*cmd,cwd='.'):
    subprocess.run([sys.executable,*cmd],cwd=cwd,check=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_cache():
    assets=json.loads(Path('followup/verification.json').read_text())
    for name,folder in [('cnn',B),('ufd',Path('tmp'))]:
        for k,(_,h) in assets[name].items():assert sha(folder/k)==h,k
    for r in read('followup/manifest.csv'):
        if r['decision']=='include':assert sha(B/r['file'])==r['sha256']
run('followup/check.py')
Path('tmp').mkdir(exist_ok=True)
out=Path(tempfile.mkdtemp(prefix='scale_',dir='tmp'))
print('Run folder',out,flush=True)
(out/'run.json').write_text(json.dumps(dict(mode=args.mode,other_machine=args.other_machine,platform=platform.platform())))
if args.mode=='saved':
    assert not args.other_machine
    for p in ('pairs.csv','runtime.json','dispatch.csv'):shutil.copyfile(A/p,out/p)
else:
    if args.mode=='public':
        # A separate, empty checkout is required to call this a fresh acquisition.
        for p in [B,Path('tmp/clip.pt'),Path('tmp/head.pth'),Path('tmp/model.py'),Path('public_pilot/sources/rawlist'),*[Path('tmp',k) for k in ('fa','fm','ad','mit')]]:
            assert not p.exists(),f'Use a clean project copy without {p}'
        run('followup/intake.py')
        for r in read('followup/manifest.csv'):assert sha(B/r['file'])==r['sha256']
        run('followup/screen.py')
        run('followup/models.py')
        run('-c','import verify_ufd as u; u.load()')
    check_cache()
    run(A/'logits.py',out)
    for m in ['UFD','CNN']:
        rows=[r for r in read(out/'pairs.csv') if r['detector']==m]
        saved=[r for r in read(A/'pairs.csv') if r['detector']==m]
        assert [r['file'] for r in rows]==[r['file'] for r in saved]
        for k in ['z','s']:
            error=max(abs(float(a[x+'_'+k])-float(b[x+'_'+k])) for a,b in zip(rows,saved) for x in ['AHD','VNG'])
            print(m,k,'maximum difference from archive',error,flush=True)
    run(A/'dispatch.py',out)
run(A/'report.py',out)
verify(out)
for p in ('pairs.csv','dispatch.csv','summary.csv','diagnostics.csv','table.tex'):
    assert sha(out/p)==sha(A/p),f'Archive mismatch at {p}. Review the run folder.'
if args.paper:
    # Regenerate the locked plot and primary table from saved CSVs in a staging folder.
    stage=out/'followup'
    stage.mkdir()
    for name in ['scores.csv','summary.csv','analyze.py','figures.py']:
        shutil.copyfile(Path('followup',name),stage/name)
    run('followup/figures.py',cwd=out)
    assert sha(stage/'table.tex')==sha('followup/table.tex')
    tex=(A/'manuscript.tex').read_text()
    for p in ['followup/paired.pdf','followup/table.tex','scale_audit/table.tex']:
        tex=tex.replace(p,(out/(p if p.startswith('followup/') else 'table.tex')).as_posix())
    (out/'manuscript.tex').write_text(tex)
    cmd=['pdflatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+out.as_posix(),(out/'manuscript.tex').as_posix()]
    subprocess.run(cmd,check=True)
    subprocess.run(['bibtex',(out/'manuscript').as_posix()],check=True)
    for _ in range(2):subprocess.run(cmd,check=True)
    log=(out/'manuscript.log').read_text(errors='replace')
    assert not any(x in log for x in ['Overfull','undefined references','undefined citations','LaTeX Warning: Citation'])
print('Archive checks passed',out)
