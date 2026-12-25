from analyze import D,read,write,detectors
import hashlib,sys
from pathlib import Path
for line in (D/'lock.sha256').read_text().splitlines():
    h,p=line.split('  ')
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
from models import torch,tv,cnn,prep,u,B,Image
assert torch.__version__.split('+')[0]=='2.9.0' and tv.__version__.split('+')[0]=='0.24.0'
rows=[]
for r in read(D/'manifest.csv'):
    if r['decision']=='include':
        rows.append({k:r[k] for k in ['source','file','sha256','AHD_crop','VNG_crop']})
for m in detectors:
    if m=='CNN':
        model=cnn()[0]
        transform=prep
    else:
        model=torch.nn.Sequential(*u.load()).eval()
        transform=u.prep
    for r in rows:
        for arm in ('AHD','VNG'):
            path=B/(Path(r['file']).stem+arm+'.png')
            image=Image.open(path)
            assert image.size==(224,224) and image.mode=='RGB'
            assert hashlib.sha256(image.tobytes()).hexdigest()==r[arm+'_crop']
            x=transform(image)[None]
            key=m+'_'+arm
            r[key+'_tensor']=hashlib.sha256(x.numpy().tobytes()).hexdigest()
            with torch.inference_mode():
                a,b=[model(x).sigmoid().item() for _ in range(2)]
            assert 0<=a<=1 and a==b
            r[key],r[key+'_repeat']=a,b
        r[m+'_delta']=r[m+'_VNG']-r[m+'_AHD']
        r[m+'_abs']=abs(r[m+'_delta'])
        print(m,r['file'],flush=True)
    del model
write(Path(sys.argv[1]) if len(sys.argv)>1 else B/'replay.csv',rows)
