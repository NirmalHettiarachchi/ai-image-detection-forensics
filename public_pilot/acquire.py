from pathlib import Path
import re,requests,time,json,datetime,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup as B
D=Path(__file__).parent
S=D/'sources'
O=D/'originals'
O.mkdir(exist_ok=True)
def linkset():
 used=set()
 for name,pattern in [('fl','/Nat/jpeg'),('vl','/images/nat/')]:
  if not (S/name).exists():continue
  devs={}
  for u in (S/name).read_text().splitlines():
   if pattern in u and u.lower().endswith('.jpg'):
    u=u.replace('http://','https://')
    devs.setdefault(u.split('/')[5],[]).append(u)
  for j,(dev,urls) in enumerate(sorted(devs.items())):
   for u in sorted(urls)[j%len(urls):]+sorted(urls):
    sc=u.split('/')[-1][4:].split('C')[0] if name=='fl' else dev
    if sc not in used:break
   used.add(sc)
   yield name+dev[:3],u,''
 for r in json.loads((S/'rawlist').read_bytes())['data']:
  u=B(r[7],'html.parser').a['href']
  if u.split('/')[4] in ('758','2262','3618') and 'zero' in r[5]:
   yield 'pix'+u.split('/')[4],u,re.search('[a-f0-9]{64}',r[7])[0]
 for a in B((S/'pentax').read_bytes(),'html.parser').select('a[href]'):
  u=a['href'].replace('http://','https://')
  if 'reviewsamples' in u and (a.text.strip()=='RAW' or a.text.startswith('Original')):
   yield 'px'+u.split('IMGP')[-1][:4]+u[-3:],u,''
def download(t):
 k,u,expected=t
 path=O/(k+'.'+u.split('.')[-1].lower())
 log=O/(k+'.json')
 if log.exists() and path.exists():return
 d=dict(id=k,url=u,expected=expected,start=datetime.datetime.now(datetime.timezone.utc).isoformat(),file=path.name)
 if log.exists(): (O/(k+'.previous')).write_bytes(log.read_bytes())
 start=time.perf_counter()
 try:
  with requests.get(u,timeout=(12,55),stream=True) as r:
   d.update(status=r.status_code,final=r.url,content_type=r.headers.get('Content-Type'))
   r.raise_for_status()
   if 'text/' in (d['content_type'] or ''):raise ValueError('not image')
   data=r.content
   h=hashlib.sha256(data).hexdigest()
   if expected and h!=expected:raise ValueError('hash mismatch')
   if path.suffix=='.jpg' and not data.startswith(b'\xff\xd8'):raise ValueError('not JPEG')
   path.write_bytes(data)
   d.update(sha256=h,bytes=len(data))
 except Exception as e: d.update(error=str(e))
 d.update(seconds=time.perf_counter()-start,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 log.write_text(json.dumps(d,indent=2))
 print(k,d.get('bytes',d.get('error','')),round(d['seconds'],1),flush=True)
if __name__=='__main__':
 candidates=list(linkset())
 with ThreadPoolExecutor(1) as pool:
  list(pool.map(download,[t for t in candidates if any(t[0].startswith(k) for k in sys.argv[1:])]))
