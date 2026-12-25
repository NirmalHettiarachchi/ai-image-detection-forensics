"""Read only short public response prefixes. Never run a detector."""
import json,requests,csv,hashlib,concurrent.futures as cf
from pathlib import Path
repo='zr-zhang/MLLM-Generated-Image-Detection-Dataset'
rev='651a325f0ece2744c21d6c68280d2aaac227177b'
hf=requests.get('https://huggingface.co/api/datasets/'+repo+'/revision/'+rev,timeout=60).json()
urls=['https://zenodo.org/records/10066460/files/synthbuster.zip','https://drive.google.com/drive/folders/1jGt10bwTbhEZuGXLyvrCuxOI0cBqQ1FS?usp=sharing']
for label in ['GPT Image 2','Nano Banana 2','Real']:
    file=next(r['rfilename'] for r in hf['siblings'] if r['rfilename'].startswith('images/'+label+'/') and r['rfilename'].lower().endswith(('.png','.jpg','.jpeg')))
    urls.append('https://huggingface.co/datasets/'+repo+'/resolve/'+rev+'/'+file)
def probe(url):
    try:
        with requests.get(url,headers={'Range':'bytes=0-1023'},stream=True,timeout=35) as r:
            b=next(r.iter_content(1024))
            return url,r.status_code,r.headers.get('content-type'),len(b),b[:8].hex(),hashlib.sha256(b).hexdigest()
    except Exception as e:return url,type(e).__name__,'','','',''
with cf.ThreadPoolExecutor(5) as pool,open('followup/access.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['url','status','type','prefix_bytes','magic','prefix_sha256'])
    w.writerows(pool.map(probe,urls))
