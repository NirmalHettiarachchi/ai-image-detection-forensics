"""One-time creation. Never update the lock on replay."""
from analyze import D,read,write
from pathlib import Path
import hashlib,datetime
assert not (D/'lock.sha256').exists()
rows=read('tmp/f2/screen.csv')
pilot=read('raw_feasibility_manifest.csv')
def tokens(r):
    return {r[k] for k in ('dng50735','maker_serial','artist315','dc_creator')}-{'unknown'}
known=set().union(*map(tokens,pilot),{'0ac796d732814399','8a685fe2612cf0be'})
scenes=['portrait by tree','red flowers','panda','squirrel','sunflower','lawn','harbour','wildflowers','fruit and blocks','birds','pasture','yellow flowers','window','fountain','stairs']
for r,scene in zip(rows,scenes,strict=True):
    assert r['qc']=='pass' and int(r['distance'])>6
    reason='pilot token match' if tokens(r)&known else 'unresolved pilot model' if r['Model'] in {p['Model'] for p in pilot} else ''
    r.update(scene=scene,physical_device='unknown',session='unknown',photographer='unknown',scene_id='unknown',
             linkage='shared RAISE serial' if r['source']=='RAISE' else 'unknown',decision='exclude' if reason else 'include',reason=reason or 'passed technical and visual checks')
write(D/'manifest.csv',rows)
write(D/'exclusions.csv',[r for r in rows if r['decision']=='exclude'])
(D/'date.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat())
files=[D/p for p in ['manifest.csv','exclusions.csv','protocol.md','date.txt','intake.py','screen.py','freeze.py','score.py','analyze.py','models.py','verification.json']]+[Path(p) for p in ['raw_smoke.py','raw_sensitivity.py','raw_intake.py','raw_links.py','verify_ufd.py','raw_prior_keys.csv','raw_feasibility_manifest.csv','requirements.txt']]
(D/'lock.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix()+'\n' for p in files))
print(sum(r['decision']=='include' for r in rows))
