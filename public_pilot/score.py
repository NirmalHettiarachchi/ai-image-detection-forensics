"""Score independent technical controls, never threshold public files."""
from inspect_files import *
import verify_ufd as ufd
import torch,torchvision
from PIL import __version__ as pillow
import csv,platform
def main():
 torch.set_num_threads(2)
 torch.manual_seed(407)
 start=time.perf_counter()
 visual,head=ufd.load()
 config=dict(load_seconds=time.perf_counter()-start,torch=torch.__version__,threads=torch.get_num_threads(),torchvision=torchvision.__version__,pillow=pillow,python=platform.python_version(),platform=platform.platform(),rawpy=rawpy.__version__,libraw=rawpy.libraw_version,numpy=np.__version__,weights=ufd.assets,device='cpu float32')
 print('loaded',config['load_seconds'],flush=True)
 rows=[]
 for l in sorted(O.glob('*.json')):
  d=json.loads(l.read_bytes())
  k=d['id']
  if 'sha256' not in d or k.startswith('px'):continue
  inspect(l)
  m=json.loads((C/(k+'.json')).read_bytes())
  if 'error' in m:continue
  assert k.startswith(('vl','fl','pix'))
  if k.startswith('pix'):
   assert d['expected']==d['sha256']
  else:
   assert d['url'] in (D/'sources'/k[:2]).read_text().splitlines()
   assert '/images/nat/' in d['url'] or '/Nat/jpeg' in d['url']
  p=O/d['file']
  row=dict(id=k,original_sha256=d['sha256'],pixels_sha256=m['pixel_hash'],condition='developed_RAW_decoder_only' if k.startswith('pix') else 'native_JPEG_intake_only',detector='P09_UFD_ViT-L14',head_sha256=ufd.assets['head.pth'][1],clip_sha256=ufd.sha,threshold='NA',prediction='NA',score='',error='',decode_s='',preprocess_s='',inference_s='',total_s='')
  try:
   a=time.perf_counter()
   if k.startswith('pix'): im=Image.fromarray(develop(str(p)))
   else:
    with Image.open(p) as f: im=ImageOps.exif_transpose(f).convert('RGB')
   b=time.perf_counter()
   assert hashlib.sha256(im.tobytes()).hexdigest()==m['pixel_hash']
   c=time.perf_counter()
   x=ufd.prep(im)[None]
   e=time.perf_counter()
   with torch.no_grad(): value=head(visual(x)).sigmoid().item()
   g=time.perf_counter()
   assert 0<=value<=1
   row.update(score=value,decode_s=b-a,preprocess_s=e-c,inference_s=g-e,total_s=(b-a)+(g-c))
   print(k,round(value,5),flush=True)
  except Exception as err: row['error']=repr(err)
  rows.append(row)
 with (D/'detector_scores.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 (D/'runtime.json').write_text(json.dumps(config,indent=2))
if __name__=='__main__':main()
