from pathlib import Path
import requests,datetime,hashlib,json,concurrent.futures,sys
from bs4 import BeautifulSoup
D=Path(__file__).parent
def get(kv):
 k,url=kv
 p=D/'sources'/k
 p.parent.mkdir(exist_ok=True)
 try:
  r=requests.get(url,timeout=22)
  p.write_bytes(r.content)
  info=dict(source=url,final=r.url,status=r.status_code,bytes=len(r.content),sha256=hashlib.sha256(r.content).hexdigest(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  print(k,r.status_code,len(r.content),r.url)
 except Exception as e:
  info=dict(source=url,error=str(e));print(k,e)
 p.with_suffix('.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':
 urls=dict(zip("dp pentax flore vision fodb paper pix raise".split(),["https://www.dpreview.com/reviews/0489651410/nikond200/","https://www.pentaxforums.com/reviews/pentax-645z-review/sample-photos.html","https://lesc.dinfo.unifi.it/FloreView/","https://lesc.dinfo.unifi.it/VISION/","https://faui1-files.cs.fau.de/public/mmsec/datasets/fodb/","https://arxiv.org/abs/2011.02241","https://raw.pixls.us/","https://loki.disi.unitn.it/RAISE/download.html"]))
 if len(sys.argv)>1: urls=dict(zip(sys.argv[1::2],sys.argv[2::2]))
 with concurrent.futures.ThreadPoolExecutor(6) as pool: list(pool.map(get,urls.items()))
