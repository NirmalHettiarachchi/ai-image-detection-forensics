"""Rebuild study-facing registers from the retained public-only snapshot."""
from pathlib import Path
import csv,hashlib,itertools,json,statistics as st
from bs4 import BeautifulSoup
D=Path(__file__).resolve().parent
S=D/'sources'
O=D/'originals'
C=D/'checks'
def read(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(file,rows):
 with (D/file).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def src(k):return read(S/(k+'.json'))['source']
def select(k):return [u for u in (S/k).read_text().splitlines() if ('/Nat/jpeg' if k=='fl' else '/images/nat/') in u and u.lower().endswith('.jpg')]
def run():
 for l in S.glob('*.json'):
  d=read(l)
  if 'sha256' in d:assert sha(l.with_suffix(''))==d['sha256']
 links=BeautifulSoup((S/'pentax').read_bytes(),'html.parser').select('a[href]')
 raws=[a['href'] for a in links if a.text.strip()=='RAW']
 jpgs=[a['href'] for a in links if a.text.strip().startswith('Original')]
 assert len(raws)==len(jpgs)==21
 scores={r['id']:r for r in csv.DictReader((D/'detector_scores.csv').open())}
 rows=[];pairs=[];logs=[]
 for l in sorted([*O.glob('*.json'),*O.glob('*.previous')]):
  d=read(l);logs.append(dict(**d,record=l.name))
  if 'sha256' not in d or l.suffix!='.json':continue
  k=d['id'];p=O/d['file'];m=read(C/(k+'.json'))
  assert m['sha256']==d['sha256']==sha(p)
  key=k[:2];pair=key=='px';nat=key in ['fl','vl'];jpg=p.suffix=='.jpg'
  source,ev,rights={'fl':('FloreView','fl','fr'),'vl':('VISION','vl','vr'),'px':('PentaxForums','pentax','pentax'),'pi':('raw.pixls.us','rawlist','rawlist')}[key]
  u=d['url']
  if nat:assert u in select(key)
  if key=='pi':assert d['expected']==d['sha256'] and d['sha256'] in (S/ev).read_text()
  dev=u.split('/')[5] if nat else 'unknown'
  scene=('fl_'+u.split('/')[-1][4:].split('C')[0] if key=='fl' else k[:6] if pair else k)
  cluster='CSP_Florence' if nat else 'PentaxForums' if pair else 'pixls_unknown'
  desc='JPEG intake only' if nat else 'excluded from pairing' if pair else 'RAW decoder control'
  reason='publisher natural camera path, decoded, contributor independence unverified' if nat else 'no explicit same-shutter evidence or cleared research license' if pair else 'CC0 checksum match, no companion'
  if m['Orientation'] in ('0','unknown'):reason+='; orientation nonstandard or missing, retained as stored'
  if jpg and m['ColorSpace']!='sRGB':reason+='; no EXIF sRGB confirmation, technical only'
  if key=='fl' and dev.startswith('D03'):reason+='; verify P8Lite folder versus PRA-LX1 variant'
  if not pair:assert k in scores and not scores[k]['error'] and scores[k]['threshold']=='NA'
  else:assert k not in scores
  r=dict(id=k,source=source,source_url=u,acquired_utc=d['utc'],local_original='originals/'+d['file'],bytes=d['bytes'],download_s=d['seconds'],sha256=d['sha256'],evidence_url=src(ev),evidence_sha256=sha(S/ev),terms_url=src(rights),terms_sha256=sha(S/rights),terms_date=read(S/(rights+'.json'))['utc'][:10],license='CC BY-SA 4.0' if nat else 'unknown' if pair else 'CC0 1.0',research_use='unknown, download offered for viewing' if pair else 'yes',redistribution='unknown, withhold' if pair else 'attribution and share-alike on adaptations' if nat else 'CC0',attribution='CSP Lab, University of Florence '+('2023' if key=='fl' else '2017') if nat else source,photographer='unknown',uploader_group=cluster,device_id=source+'/'+dev if nat else 'unknown',scene_id=scene,scene_evidence='publisher L/S' if key=='fl' else 'file proxy only' if not pair else 'candidate stem and visual match',session_proxy=cluster+'_'+m['DateTimeOriginal'][:10],split='public_feasibility_only',formal_calibration='excluded',view='native JPEG candidate' if jpg else 'Bayer mosaic',parent_id='none supplied',processed_view='oriented RGB' if jpg else 'LibRaw AHD camera WB sRGB',processed_parent=k,processed_view_id=k+'_pixels',derivative_file='checks/'+k+'.png',derivative_type='local thumbnail of processed view',thumbnail_sha256=sha(C/(k+'.png')),decision=desc,reason=reason)
  r['split_block']=cluster
  r['coarse_location_block']='fl_'+scene.split('_')[-1].split('S')[0] if key=='fl' else ('px_desert_review' if pair else ('vl_possible_campus' if k in ('vlD03','vlD04','vlD05','vlD07','vlD09','vlD19','vlD23','vlD25','vlD27') else 'unknown'))
  r.update(m);rows.append(r)
 by={r['id']:r for r in rows}
 assert len(by)==len(rows) and set(scores)=={k for k in by if not k.startswith('px')}
 for raw,jpg in zip(raws,jpgs):
  stem='px'+Path(raw).stem[-4:]
  assert Path(raw).stem==Path(jpg).stem
  a,b=by.get(stem+'dng'),by.get(stem+'jpg')
  row=dict(candidate=stem,source='PentaxForums',raw_url=raw,jpeg_url=jpg,source_page=src('pentax'),same_shutter='unknown',evidence='Sample Photos labels RAW and Original JPG/JPEG, no explicit simultaneous exposure statement',decision='exclude',reason='missing source confirmation and research-use clearance',downloaded='no',visual_check='not inspected',metadata='not inspected')
  if a and b:
   fields='Make Model Software DateTimeOriginal ExposureTime FNumber ISOSpeedRatings FocalLength WhiteBalance Orientation ExposureBiasValue ExposureMode'.split()
   assert all(a[f]==b[f] and a[f]!='unknown' for f in fields)
   assert a['source_url']==raw.replace('http:','https:') and b['source_url']==jpg.replace('http:','https:')
   row.update(downloaded='both',raw_id=a['id'],jpeg_id=b['id'],metadata='match '+', '.join(fields),missing='capture log, shutter declaration, subsecond, standard EXIF body serial and unique image ID',visual_check='manual thumbnail inspection: scene and major landmarks correspond; JPEG brighter and more saturated',orientation=a['Orientation'],framing=f"{a['width']}x{a['height']} vs {b['width']}x{b['height']}, small border difference possible",raw_cfa=a['pattern'],raw_wb=a['camera_wb'],jpeg_wb=b['WhiteBalance'],jpeg_color=b['ColorSpace'],icc=b['icc'],raw_color='developed sRGB',raw_mean=a['rgb_mean'],jpeg_mean=b['rgb_mean'],decode_failures=0,bytes=a['bytes']+b['bytes'],download_s=a['download_s']+b['download_s'],decode_s=a['decode_s']+b['decode_s'])
  pairs.append(row)
 pairs.append(dict(candidate='DP-converter-section',source='DPReview',source_page=src('dp'),same_shutter='yes at comparison level',evidence='RAW converters compared, introductory sentence',decision='exclude',reason='no retrievable original NEF and matching out-of-camera JPEG identified; crops and software renders unsuitable',downloaded='no',visual_check='not inspected',metadata='not inspected'))
 alerts=[]
 for a,b in itertools.combinations(rows,2):
  dist=(int(a['dhash'],16)^int(b['dhash'],16)).bit_count()
  if dist<=6 or a['sha256']==b['sha256']:
   alerts.append(dict(a=a['id'],b=b['id'],bits=dist,exact=a['sha256']==b['sha256'],same_candidate=a['scene_id']==b['scene_id']))
 save('intake_manifest.csv',rows);save('pair_adjudication.csv',pairs);save('download_log.csv',logs);save('duplicate_review.csv',alerts)
 combos=[r for r in pairs if r['downloaded']=='both']
 native=[r for r in rows if r['id'].startswith(('vl','fl'))]
 print('files',len(rows),'bytes',sum(r['bytes'] for r in rows),'pairs',len(combos),'near',alerts)
 for k in ['fl','vl','pix','px']:
  group=[r for r in rows if r['id'].startswith(k)]
  print(k,len(group),'attempted',len(set(l['id'] for l in logs if l['id'].startswith(k))),sum(r['bytes'] for r in group))
 for f in ['bytes','download_s','decode_s']:print(f,st.median(r[f] for r in combos))
 for group in [native,[r for r in rows if r['id'].startswith('pix')]]:
  for f in ['inference_s','total_s','score']:
   x=[float(scores[r['id']][f]) for r in group];print(f,min(x),st.median(x),max(x))
 print('median native bytes',st.median(r['bytes'] for r in native))
if __name__=='__main__':run()
