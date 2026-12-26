"""Audit an actual run independently, including a primary table from NEW scores."""
from pathlib import Path
import csv,hashlib,json,sys,subprocess,shutil
root=Path(sys.argv[1]).resolve()
run=Path(sys.argv[2]).resolve()
dest=Path(sys.argv[3]).resolve()
dest.mkdir(parents=True,exist_ok=True)
assert __debug__ and root!=dest
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(p,rows):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
F=root/'followup'
A=root/'scale_audit'
B=root/'tmp/f2'
C=[]
def compare(stage,ident,expected,observed):
    C.append(dict(stage=stage,item=ident,expected=expected,observed=observed,match=expected==observed))
def check():
    save(dest/'comparisons.csv',C)
    fail=next((r for r in C if not r['match']),None)
    assert not fail,fail
def asset(stage,p,h):
    compare(stage,p.name,h,digest(p) if p.exists() else 'missing')
manifest=read(F/'manifest.csv')
for r in manifest:asset('parent',B/r['file'],r['sha256'])
check()
from PIL import Image
screens={r['file']:r for r in read(B/'screen.csv')}
for arm in ('AHD','VNG'):
    for r in manifest:
        name=r['file']
        k=name+' '+arm
        t=screens[name]
        compare('RGB',k,r[arm],t[arm])
        with Image.open(B/(Path(name).stem+arm+'.png')) as im:
            assert im.mode=='RGB' and im.size==(224,224)
            compare('crop',k,r[arm+'_crop'],hashlib.sha256(im.tobytes()).hexdigest())
check()
import numpy as np
# Independent float32 RGB-to-normalized-tensor check, including channel order.
for r in read(F/'scores.csv'):
    for arm in ('AHD','VNG'):
        with Image.open(B/(Path(r['file']).stem+arm+'.png')) as im:
            rgb=np.asarray(im,dtype=np.float32)/np.float32(255)
        for m,mu,sigma in [('CNN',[.485,.456,.406],[.229,.224,.225]),
                           ('UFD',[.48145466,.4578275,.40821073],[.26862954,.26130258,.27577711])]:
            x=(rgb-np.float32(mu))/np.float32(sigma)
            compare('tensor',r['file']+' '+m+' '+arm,r[m+'_'+arm+'_tensor'],
                    hashlib.sha256(x.transpose(2,0,1)[None].tobytes()).hexdigest())
check()
if '--inputs-only' in sys.argv:
    print('Parent, render, crop and model inputs verified',len(C))
    sys.exit(0)
for k,path in [('cnn',B),('ufd',root/'tmp')]:
    for name,(url,h) in json.loads((F/'verification.json').read_text())[k].items():
        asset('model assets',path/name,h)
check()
sys.path.insert(0,str(F))
from analyze import detectors,direction
def category(row):
    a,b=[direction(float(row[m+'_delta'])) for m in detectors]
    if a*b==0:return 'tie'
    return 'opposite' if a!=b else ('both_down' if a<0 else 'both_up')
rows=read(run/'pairs.csv')
assert len(rows)==22
ref={(r['file'],r['detector']):r for r in read(A/'pairs.csv')}
new={(r['file'],r['detector']):r for r in rows}
assert set(ref)==set(new)
stats={}
for m in detectors:
    for key in ['z','s']:
        stats[m+'_'+key+'_max_abs_error']=max(abs(float(r[a+'_'+key])-float(ref[i][a+'_'+key])) for i,r in new.items() if i[1]==m for a in ('AHD','VNG'))
rebuilt=[]
categories=[]
for old in read(F/'scores.csv'):
    name=old['file']
    rec={k:old[k] for k in ['source','file','sha256']}
    for m in detectors:
        r=new[name,m]
        assert r['sha256']==old['sha256']
        for arm in ('AHD','VNG'):
            for suffix in ['','_repeat']:
                for key in ['z','s']:
                    col=arm+'_'+key+suffix
                    compare('prediction '+key,name+' '+m+' '+col,ref[name,m][col],r[col])
                rec[m+'_'+arm+suffix]=float(r[arm+'_s'+suffix])
        delta=rec[m+'_VNG']-rec[m+'_AHD']
        rec[m+'_delta']=delta
        rec[m+'_abs']=abs(delta)
    rebuilt.append(rec)
    categories.append(dict(file=name,original=category(old),fresh=category(rec)))
save(dest/'categories.csv',categories)
stats['changed_categories']=sum(r['fresh']!=r['original'] for r in categories)
for c in ['both_up','both_down','opposite','tie']:
    stats[c]=sum(r['fresh']==c for r in categories)
(dest/'metrics.json').write_text(json.dumps(stats,indent=2))
check()
for a,b in zip(read(A/'dispatch.csv'),read(run/'dispatch.csv'),strict=True):
    assert a['file']==b['file'] and a['arm']==b['arm']
    for key in ['calls','observed','dll']:
        compare('trace '+key,a['file']+' '+a['arm'],a[key],b[key])
check()
fresh=dest/'regenerated/followup'
fresh.mkdir(parents=True,exist_ok=True)
save(fresh/'scores.csv',rebuilt)
for name in ['analyze.py','figures.py','manifest.csv']:shutil.copyfile(F/name,fresh/name)
for script in ['analyze.py','figures.py']:
    subprocess.run([sys.executable,'followup/'+script],cwd=fresh.parent,check=True)
for name in ['summary.csv','table.tex','exploratory.csv']:
    asset('new score analysis',fresh/name,digest(F/name))
for name in ['pairs.csv','summary.csv','diagnostics.csv','table.tex','dispatch.csv']:
    asset('audit',run/name,digest(A/name))
check()
print(stats,len(C),'checks passed')
