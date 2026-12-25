"""Validate the local lock, historical pilot and clean replay from project root."""
from analyze import *
import hashlib,json,sys
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for index in ['development.sha256','followup/lock.sha256']:
    for line in Path(index).read_text().splitlines():
        digest,name=line.split('  ',1)
        if name in ['manuscript_draft.tex','manuscript_draft.pdf']:name=D/'pilot_archive'/name
        assert sha(name)==digest,name
scores=read(D/'scores.csv')
manifest=read(D/'manifest.csv')
assert len(manifest)==15 and len(scores)==11 and len(read(D/'exclusions.csv'))==4
assert len({r['sha256'] for r in manifest})==15
for r in scores:
    assert r['AHD_crop']!=r['VNG_crop']
    for model in detectors:
        for arm in ['AHD','VNG']:
            assert r[model+'_'+arm]==r[model+'_'+arm+'_repeat']
assert all(float(r[m+'_delta'])!=0 for r in scores for m in detectors)
stats=summarize(scores)
assert read(D/'summary.csv')==[{k:str(v) for k,v in r.items()} for r in stats]
assert [stats[0][k] for k in ['both_up','both_down','opposite','tie']]==[0,1,3,7]
assert all(r['source']=='RAISE' for r in sorted(scores,key=lambda r:float(r['CNN_abs']))[-2:])
if '--replay' in sys.argv:
    p=Path('tmp/f2/isolated/tmp/f2')
    assert sha(p/'replay.csv')==sha(D/'scores.csv')
    for r,t in zip(manifest,read(p/'screen.csv'),strict=True):
        for k in ['file','sha256','AHD','VNG','AHD_crop','VNG_crop','distance','dhash','qc','Model','maker_serial','dng50735','artist315','dc_creator']:
            assert r[k]==t[k],(r['file'],k)
    print('15 raw inputs and 30 render and crop hashes reproduced')
    print('identical score CSV',sha(p/'replay.csv'))
print('pilot archive, lock, paired scores and summaries verified')
