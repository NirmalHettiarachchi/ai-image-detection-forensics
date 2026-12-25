"""Numerical audit and integrity inventory for a finished public snapshot."""
from register import *
import collections
def table(name):
 with (D/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def desc(xs):
 return dict(n=len(xs),minimum=min(xs),median=st.median(xs),maximum=max(xs),sum=sum(xs))
def sizes(rs,fields):return {f:desc([float(r[f]) for r in rs]) for f in fields}
def audit():
 orig=table('intake_manifest.csv')
 pair=[r for r in table('pair_adjudication.csv') if r['downloaded']=='both']
 assert len(pair)==5 and all(r['decision']=='exclude' for r in table('pair_adjudication.csv'))
 scores=table('detector_scores.csv')
 assert all(0<=float(r['score'])<=1 and r['prediction']==r['threshold']=='NA' for r in scores)
 assert len(set(r['sha256'] for r in orig))==len(orig)
 assert all(r['split']=='public_feasibility_only' and r['formal_calibration']=='excluded' for r in orig)
 assert len(set(r['id'] for r in scores))==len(scores)
 report={'pair_proxies':sizes(pair,['bytes','download_s','decode_s']),'admitted_pairs':0,'calibration_shortfall':1999,'bytes_originals':sum(int(r['bytes']) for r in orig)}
 prior=table('initial_scores.csv')
 current={r['id']:r for r in scores}
 for r in prior:
  assert all(current[r['id']][k]==r[k] for k in ('original_sha256','pixels_sha256','head_sha256','clip_sha256'))
 report['repeat_abs_score_difference']=desc([abs(float(current[r['id']]['score'])-float(r['score'])) for r in prior])
 assert report['repeat_abs_score_difference']['maximum']<2e-6
 for label,prefix in [('FloreView','fl'),('VISION','vl'),('native',('fl','vl')),('decoder','pix')]:
  group=[r for r in orig if r['id'].startswith(prefix)]
  score=[r for r in scores if r['id'].startswith(prefix)]
  assert len(score)==len(group)
  stats=sizes(group,['bytes','download_s'])
  stats.update(sizes(score,['score','decode_s','inference_s','total_s']))
  cols=['Model','DateTimeOriginal','ExposureTime','FNumber','ISOSpeedRatings','WhiteBalance','Orientation','ColorSpace']
  stats.update(unique_device_labels=len({r['device_id'] for r in group if not r['device_id'].endswith('/unknown')}),date_proxies=len(set(r['session_proxy'] for r in group)),model_strings=len(set(r['Model'] for r in group)),missing={k:[r['id'] for r in group if r[k]=='unknown'] for k in cols},orientation=dict(collections.Counter(r['Orientation'] for r in group)),icc=dict(collections.Counter(r['icc'] for r in group)),color=dict(collections.Counter(r['ColorSpace'] for r in group)))
  report[label]=stats
  if label=='native':
   assert len(group)==stats['unique_device_labels']
   stats['files_with_no_confirmed_photographer_id']=len([r for r in group if r['photographer']=='unknown'])
 report['technical_proxy_seconds']=report['pair_proxies']['decode_s']['median']+2*report['native']['inference_s']['median']
 report['disk_per_100_proxy_MB']=report['pair_proxies']['bytes']['median']/1e4
 for key in ['fl','vl']:
  group=[r for r in orig if r['id'].startswith(key)]
  devices={r['device_id'].split('/')[-1] for r in group}
  scenes={r['scene_id'][3:] for r in group}
  available=[u for u in select(key) if u.split('/')[5] not in devices and (key=='vl' or u.split('/')[-1][4:].split('C')[0] not in scenes)]
  ndev=len(set(u.split('/')[5] for u in available))
  report[key+'_remaining_optimistic_ceiling']=min(ndev,len(set(u.split('/')[-1][4:].split('C')[0] for u in available))) if key=='fl' else ndev
 report['download_response_counts']=dict(collections.Counter(l['status'] for l in table('download_log.csv')))
 (D/'summary.json').write_text(json.dumps(report,indent=2))
 pinned=(D.parent/'milestone.sha256').read_text()
 for f in ['raw_smoke.py','protocol.md','pilot.py','verify_ufd.py','README.md']:
  assert sha(D.parent/f)+'  '+f in pinned
 files=sorted(p for p in D.rglob('*') if p.is_file() and not {'deps','__pycache__'}.intersection(p.parts) and p.name!='snapshot.sha256')
 (D/'snapshot.sha256').write_text(''.join(sha(p)+'  '+p.relative_to(D).as_posix()+'\n' for p in files))
 print('Audited',len(orig),'originals and',len(scores),'continuous scores')
if __name__=='__main__':audit()
