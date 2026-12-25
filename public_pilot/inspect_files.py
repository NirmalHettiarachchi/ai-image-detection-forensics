"""Create local-only audit thumbnails and cached pixel/EXIF measurements."""
import sys,hashlib,io,json,time,os
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'deps'),str(D.parent)]
os.environ['OMP_NUM_THREADS']='4'
from raw_smoke import rawpy,develop
import exifread, numpy as np
from PIL import Image,ImageOps,ImageCms
import PIL
from pilot import pixel
O=D/'originals'
C=D/'checks'
C.mkdir(exist_ok=True)
def inspect(log):
 d=json.loads(log.read_bytes())
 p=O/d['file']
 k=d['id']
 if 'sha256' not in d:return
 assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==d['sha256']
 cache=C/(k+'.json')
 if cache.exists():
  assert json.loads(cache.read_bytes())['sha256']==d['sha256']
  return
 with p.open('rb') as f:t=exifread.process_file(f,details=False)
 meta={a:str(t.get('EXIF '+a,t.get('Image '+a,'unknown'))).strip() for a in 'Make Model Software Orientation DateTimeOriginal SubSecTimeOriginal ExposureTime FNumber ISOSpeedRatings FocalLength WhiteBalance ColorSpace ImageUniqueID BodySerialNumber ExposureMode ExposureBiasValue'.split()}
 meta.update(sha256=d['sha256'],pillow=PIL.__version__,exifread=exifread.__version__,libraw=str(rawpy.libraw_version))
 try:
  if p.suffix=='.jpg':
   start=time.perf_counter()
   with Image.open(p) as src:
    icc=src.info.get('icc_profile')
    meta['icc']=ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip() if icc else 'absent'
    meta['stored_size']=str(src.size)
    im=ImageOps.exif_transpose(src).convert('RGB')
   meta['decode_s']=time.perf_counter()-start
  else:
   with rawpy.imread(str(p)) as r:
    meta.update(stored_size=str((r.sizes.width,r.sizes.height)),pattern=str(r.raw_pattern.tolist()),cfa=r.color_desc.decode(),camera_wb=str(r.camera_whitebalance),flip=r.sizes.flip,icc='developed sRGB parameters')
   start=time.perf_counter()
   im=Image.fromarray(develop(str(p)))
   meta['decode_s']=time.perf_counter()-start
  meta.update(width=im.width,height=im.height,pixel_hash=hashlib.sha256(im.tobytes()).hexdigest(),pixel_control=pixel(im))
  thumb=im.copy();thumb.thumbnail((300,195));thumb.save(C/(k+'.png'))
  g=np.asarray(im.convert('L').resize((9,8),Image.Resampling.LANCZOS))
  meta['dhash']=np.packbits(g[:,1:]>g[:,:-1]).tobytes().hex()
  meta['rgb_mean']=np.asarray(thumb).mean((0,1)).round(2).tolist()
  print(k,meta['Model'],meta['ColorSpace'],im.size,round(meta['decode_s'],3),flush=True)
 except Exception as e:
  meta['error']=repr(e);print(k,e)
 cache.write_text(json.dumps(meta,indent=2))
if __name__=='__main__':
 for l in sorted(O.glob('*.json')):inspect(l)
