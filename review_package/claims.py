"""Read-only numerical audit of the frozen paper inputs. Run from the package root."""
import hashlib,sys,json,statistics as st,os,subprocess,math
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).resolve().parent/'project')
sys.path[:0]=['scale_audit','followup']
from verify import verify
from analyze import read,summarize
A=Path('scale_audit')
F=Path('followup')
for line in (A/'audit.sha256').read_text().splitlines():
    h,p=line.split('  ',1)
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
subprocess.run([sys.executable,'followup/check.py'],check=True)
verify(A)
rows=read(F/'manifest.csv')
kept=[r for r in rows if r['decision']=='include']
for src,n,k in [('FiveK',6,2),('pixls',6,6),('RAISE',3,3)]:
    assert sum(r['source']==src for r in rows)==n
    assert sum(r['source']==src for r in kept)==k
assert all(r['maker_serial']!='unknown' for r in kept if r['source']=='RAISE')
s=read(F/'scores.csv')
assert read(F/'summary.csv')==[{k:str(v) for k,v in r.items()} for r in summarize(s)]
ref={r['file']:r for r in s}
pairs=read(A/'pairs.csv')
assert len(pairs)==22 and len({(p['file'],p['detector']) for p in pairs})==22
for p in pairs:
    for a in ['AHD','VNG']:
        z,y=float(p[a+'_z']),float(p[a+'_s'])
        assert z==float(p[a+'_z_repeat'])
        assert y==float(p[a+'_s_repeat'])==float(ref[p['file']][p['detector']+'_'+a])
        assert math.isclose(y,1/(1+math.exp(-z)),rel_tol=2e-7)
    assert float(p['VNG_z'])-float(p['AHD_z'])==float(p['delta_z'])
    assert float(p['VNG_s'])-float(p['AHD_s'])==float(p['delta_s'])
    assert float(p['delta_z'])*float(p['delta_s'])>0
assert all(abs(float(r['CNN_delta']))<=1e-6 for r in s if r['source']=='FiveK')
assert all(sum(abs(float(r[m+'_delta']))>1e-6 for r in s)==n for m,n in [('CNN',4),('UFD',10)])
assert {r['file'] for r in s if abs(float(r['CNN_delta']))<=1e-6}=={r['file'] for r in s if min(abs(float(r[m+'_delta'])) for m in ('UFD','CNN'))<=1e-6}
assert len([r for r in s if abs(float(r['CNN_delta']))>1e-6 and max(float(r['CNN_'+a]) for a in ['AHD','VNG'])<=.001])==2
d=read(A/'dispatch.csv')
assert len(d)==24 and len({(r['file'],r['arm']) for r in d})==24
for r in d:
    assert r['arm'] in ['AHD','VNG'] and r['calls']=='?'+r['arm'].lower()+'_interpolate@LibRaw@@IEAAXXZ'
    assert r['reference']==r['observed'] and r['equal']=='True'
    if r['file']!='fixture.dng':
        assert next(k for k in kept if k['file']==r['file'])[r['arm']]==r['observed']
    elif r['arm']=='AHD':assert r['observed']==json.loads(Path('raw_check.json').read_text())['sha256']
x=next(r for r in pairs if r['file']=='pix1341.nef' and r['detector']=='CNN')
assert f"{float(x['delta_s']):.2e}"=='-3.83e-10'
print('Archive: 15 candidates, 11 included, 44 predictions checked in both passes, 24 native render records.')
print('CNN pix1341',x['AHD_z'],x['VNG_z'],x['delta_z'],x['delta_s'])
print('Frozen directions',summarize(s)[0])
