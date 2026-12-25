"""Replay manual thumbnail review only for the reviewed bytes."""
from raw_sensitivity import read, save
scenes=['desert mesa','child indoors','urban street','duck on water','fountain sculpture',
        'beach toy','rocky shore','dog in field','trees on hill','blossoming branches']
rows=read('raw_checks.csv')
tokens={r.pop('file'):r for r in read('raw_links.csv')}
assert len(rows)==len(scenes)
for r,scene,key in zip(rows,scenes,read('raw_review_keys.csv'),strict=True):
    assert r['sha256']==key['sha256'] and r['AHD_hash']==key['AHD_hash'] and r['VNG_hash']==key['VNG_hash']
    assert r['status']=='review' and r['similar']=='none'
    name=r['file']
    r.update(tokens[name])
    r.update(source='FiveK' if name.startswith('a') else 'RAISE' if name.startswith('r') else 'raw.pixls.us',
             scene=scene,scene_id='unknown',scene_evidence='manual review of both thumbnails',
             device_evidence='serial token proxy only if populated',session_evidence='EXIF time only',
             contributor_evidence='artist and creator tags unverified',status='eligible development',
             reason='distinct paired Bayer renders and visual correspondence. unresolved links preclude final',
             candidate_link='shared serial' if name.startswith(('a0006','a0007')) else
             'possible D70 overlap' if 'NIKON D70'==r['Model'] else 'unknown')
save('raw_feasibility_manifest.csv',rows)
