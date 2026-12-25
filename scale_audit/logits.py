"""Exploratory instrumentation of followup/score.py. Run from project root."""
import hashlib,math,sys,platform,json
from pathlib import Path
sys.path[:0]=['followup','.']
from analyze import read,write,D,detectors
out=Path(sys.argv[1] if len(sys.argv)>1 else 'tmp/scale_replay')
out.mkdir(parents=True,exist_ok=True)
assert __debug__
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(D/'scores.csv')=='3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492'
for line in (D/'lock.sha256').read_text().splitlines():
    h,p=line.split('  ')
    assert sha(p)==h,p
from models import torch,tv,cnn,prep,u,B,Image
assert torch.__version__.split('+')[0]=='2.9.0' and tv.__version__.split('+')[0]=='0.24.0'
records=[]
for m in detectors:
    if m=='CNN':
        model=cnn()[0]
        transform=prep
    else:
        model=torch.nn.Sequential(*u.load()).eval()
        transform=u.prep
    for r in read(D/'scores.csv'):
        row=dict(detector=m,file=r['file'],source=r['source'],sha256=r['sha256'])
        for arm in ('AHD','VNG'):
            image=Image.open(B/(Path(r['file']).stem+arm+'.png'))
            assert image.size==(224,224) and image.mode=='RGB'
            assert hashlib.sha256(image.tobytes()).hexdigest()==r[arm+'_crop']
            x=transform(image)[None]
            key=m+'_'+arm
            assert hashlib.sha256(x.numpy().tobytes()).hexdigest()==r[key+'_tensor']
            with torch.inference_mode():
                for i in range(2):
                    z=model(x)
                    assert z.dtype==torch.float32 and z.numel()==1
                    logit=z.item()
                    s=z.sigmoid().item()
                    assert math.isfinite(logit)
                    suffix='_repeat' if i else ''
                    row[arm+'_z'+suffix]=logit
                    row[arm+'_s'+suffix]=s
            row[arm+'_original']=float(r[key])
            row[arm+'_s64']=1/(1+math.exp(-row[arm+'_z']))
            row[arm+'_error']=abs(row[arm+'_s']-float(r[key]))
            assert torch.tensor(row[arm+'_z'],dtype=torch.float32).sigmoid().item()==row[arm+'_s']
        for k in ['s','z','s64']:
            row['delta_'+k]=row['VNG_'+k]-row['AHD_'+k]
            if k!='s64':
                row['abs_'+k]=abs(row['delta_'+k])
                row['repeat_'+k]=max(abs(row[a+'_'+k]-row[a+'_'+k+'_repeat']) for a in ('AHD','VNG'))
        records.append(row)
        print(m,r['file'],flush=True)
    del model
write(out/'pairs.csv',records)
(out/'runtime.json').write_text(json.dumps(dict(python=sys.version,system=platform.platform(),torch=torch.__version__,torchvision=tv.__version__,threads=torch.get_num_threads(),score_sha256=sha(D/'scores.csv'),pairs_sha256=sha(out/'pairs.csv')),indent=2))
