"""Check numerical statements against the two historical studies and this audit."""
from pathlib import Path
import sys,statistics as st,hashlib
sys.path.insert(0,'followup')
from analyze import read,summarize
def verify(out):
    manifest=read('followup/manifest.csv')
    assert len(manifest)==15 and all(r['qc']=='pass' and int(r['distance'])>6 for r in manifest)
    assert sum(r['reason']=='pilot token match' for r in manifest)==3
    assert sum(r['reason']=='unresolved pilot model' for r in manifest)==1
    assert len({r['maker_serial'] for r in manifest if r['source']=='RAISE'})==1
    pilot=[float(r['delta']) for r in read('raw_paired_scores.csv')]
    assert len(pilot)==10 and sum(x>0 for x in pilot)==6 and sum(x<0 for x in pilot)==4
    assert round(st.median(pilot),6)==.044078 and round(st.median(map(abs,pilot)),6)==.154007
    assert float(read('raw_summary.csv')[6]['median'])<0
    old=read('followup/scores.csv')
    assert len(old)==11 and summarize(old)[5]['UFD_median']>0
    for eps,counts in [(0,[7,4,0]),(1e-6,[1,3,7]),(1e-4,[0,2,9])]:
        observed=[0,0,0]
        for r in old:
            a,b=float(r['UFD_delta']),float(r['CNN_delta'])
            observed[2 if min(abs(a),abs(b))<=eps else int(a*b<0)]+=1
        assert observed==counts
    assert [r['file'] for r in old if max(float(r[k+'_delta']) for k in ['UFD','CNN'])< -1e-6]==['pix824.nef']
    assert [round(float(r['CNN_delta']),5) for r in old if r['source']=='RAISE' and abs(float(r['CNN_delta']))>1e-6]==[-.41562,.02729]
    data=read(out/'pairs.csv')
    cnn=[r for r in data if r['detector']=='CNN']
    c=[r for r in cnn if float(r['abs_s'])<=1e-6]
    assert len(c)==7 and all(max(float(r[k+'_s']) for k in ['AHD','VNG'])<=.001 for r in c)
    assert sum(max(float(r[k+'_s']) for k in ['AHD','VNG'])<=.001 for r in cnn)==9
    assert sum(float(r['abs_s'])<=1e-6 for r in data if r['detector']=='UFD')==1
    assert all((float(r['abs_s'])<=1e-6)==(abs(float(r['delta_s64']))<=1e-6) for r in data)
    assert max(abs(float(r['delta_s'])/float(r['delta_s64'])-1) for r in cnn)<1.1e-6
    ordered=sorted(cnn,key=lambda r:float(r['abs_z']))
    assert ordered[-1]['file']=='pix1341.nef' and ordered[0]['file']=='pix2996.nef'
    assert [round(float(ordered[-1][k+'_z']),3) for k in ['AHD','VNG']]==[-21.604,-24.172]
    assert [round(st.median(float(r['abs_z']) for r in cnn if (r in c)==flag),3) for flag in [True,False]]==[.516,.846]
    assert all(r['source']=='RAISE' for r in sorted(cnn,key=lambda r:float(r['abs_s']))[-2:])
    print('Pilot, locked counts, saturation, precision and exploratory checks passed.')
if __name__=='__main__':verify(Path('scale_audit'))
