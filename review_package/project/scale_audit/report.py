"""Validate saved predictions against original scores, derive scale diagnostics and TeX."""
from pathlib import Path
import sys,math,hashlib,json,struct
from statistics import median
sys.path.insert(0,'followup')
from analyze import read,write,summarize,detectors
A=Path('scale_audit')
out=Path(sys.argv[1]) if len(sys.argv)>1 else A
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def tail(v):return v<=.001 or v>=.999
def sci(v):
    a,b=f'{v:.2e}'.split('e')
    return '$'+a+r'\times 10^{'+str(int(b))+'}$'
def fmt(v):return '$'+f'{v:+.4f}'+'$'
def label(s):return Path(s).stem.split('-')[0]
locked=read('followup/scores.csv')
assert sha('followup/scores.csv')=='3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492'
assert read('followup/summary.csv')==[{k:str(v) for k,v in r.items()} for r in summarize(locked)]
assert sha(out/'pairs.csv')==json.loads((out/'runtime.json').read_text())['pairs_sha256']
pairs=read(out/'pairs.csv')
assert len(pairs)==22
derived=[]
stats=[]
table=[[label(r['file'])] for r in locked]
for m in detectors:
    group=[r for r in pairs if r['detector']==m]
    for row,r,t in zip(locked,group,table,strict=True):
        assert all(row[k]==r[k] for k in ['file','source','sha256'])
        f=lambda k:float(r[k])
        for a in ('AHD','VNG'):
            z,s=f(a+'_z'),f(a+'_s')
            assert s==float(row[m+'_'+a])==f(a+'_original')==f(a+'_s_repeat')
            assert z==f(a+'_z_repeat') and f(a+'_error')==0
            assert f(a+'_s64')==1/(1+math.exp(-z))
        dz,ds=f('delta_z'),f('delta_s')
        assert dz==f('VNG_z')-f('AHD_z') and ds==f('VNG_s')-f('AHD_s')==float(row[m+'_delta'])
        assert f('repeat_s')==f('repeat_z')==0 and dz*ds>0
        ds64=f('delta_s64')
        assert ds64==f('VNG_s64')-f('AHD_s64') and ds64*ds>0
        a,v=f('AHD_s'),f('VNG_s')
        derived.append(dict(detector=m,file=r['file'],AHD_tail=tail(a),VNG_tail=tail(v),
            both_tail=tail(a) and tail(v),within_tolerance=abs(ds)<=1e-6,delta_z=dz,delta_s=ds,
            delta_s64=ds64,abs_delta_rounding=abs(ds-ds64),relative_delta_rounding=abs(ds-ds64)/abs(ds64),
            float32_steps=abs(bits(a)-bits(v)),secant_slope=ds/dz))
        t.extend([fmt(dz),sci(ds)])
        if m=='CNN':t.append('yes' if tail(a) and tail(v) else 'no')
    for subset in ['all','within','above']:
        d=[r for r in derived if r['detector']==m and (subset=='all' or r['within_tolerance']==(subset=='within'))]
        z=[r['delta_z'] for r in d]
        s=[r['delta_s'] for r in d]
        stats.append(dict(detector=m,subset=subset,n=len(d),both_tail=sum(r['both_tail'] for r in d),
            median_z=median(z),median_abs_z=median(map(abs,z)),median_s=median(s),median_abs_s=median(map(abs,s)),
            min_abs_z=min(map(abs,z)),max_abs_z=max(map(abs,z)),
            max_relative_delta_rounding=max(r['relative_delta_rounding'] for r in d),
            min_float32_steps=min(r['float32_steps'] for r in d)))
write(out/'diagnostics.csv',derived)
write(out/'summary.csv',stats)
(out/'table.tex').write_text(''.join(' & '.join(t)+r' \\'+'\n' for t in table))
for r in stats:print(*r.values())
trace=read(out/'dispatch.csv')
assert len(trace)==24
manifest={r['file']:r for r in read('followup/manifest.csv') if r['decision']=='include'}
assert {(t['file'],t['arm']) for t in trace}=={(f,a) for f in ['fixture.dng',*manifest] for a in ['AHD','VNG']}
for t in trace:
    assert t['calls']=='?'+t['arm'].lower()+'_interpolate@LibRaw@@IEAAXXZ'
    assert t['observed']==t['reference']
    if t['file'] in manifest:assert t['observed']==manifest[t['file']][t['arm']]
    elif t['arm']=='AHD':assert t['observed']==json.loads(Path('raw_check.json').read_text())['sha256']
print('Verified 44 predictions, both repeat scales and all 24 instrumented renders.')
