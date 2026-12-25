import sys, hashlib, json, runpy, urllib.request
from pathlib import Path
sys.path.insert(0,'.')
import verify_ufd as u
import torch, torchvision as tv
from PIL import Image
import numpy as np
B=Path('tmp/f2')
root='https://raw.githubusercontent.com/PeterWang512/CNNDetection/ea0b5622365e3a9cd31d1b54b6b5971131a839ab/'
assets={'cnn.pth':('https://dl.dropboxusercontent.com/s/2g2jagq2jn1fd0i/blur_jpg_prob0.5.pth','3533f3e58a3b82215f21197f2faf4e99b911ec42a4a6e2d7823e04d5f3fd245a'),
'resnet.py':(root+'networks/resnet.py','987a2ea7f70f80bd60fbf46d5e610fb89df91cbaa35fc887e65243e205eb8e58'),
'demo.py':(root+'demo.py','ae5aa6d4e6eb5490a31d9f2f50d5211c9be1f13392b264dc9189636b7565a1b4')}
torch.set_num_threads(2)
def cnn():
    for name,(url,h) in assets.items():
        p=B/name
        if not p.exists():urllib.request.urlretrieve(url,p)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    weights=torch.load(B/'cnn.pth',map_location='cpu',weights_only=True)['model']
    m=tv.models.resnet50(weights=None,num_classes=1)
    m.load_state_dict(weights,strict=True)
    return m.eval(),weights
T=tv.transforms
prep=T.Compose([T.CenterCrop(224),T.ToTensor(),T.Normalize([.485,.456,.406],[.229,.224,.225])])
if __name__=='__main__':
    m,w=cnn()
    ref=runpy.run_path(str(B/'resnet.py'))['resnet50'](num_classes=1)
    ref.load_state_dict(w)
    ref.eval()
    im=np.random.default_rng(121).integers(0,256,(280,320,3),dtype=np.uint8)
    x=prep(Image.fromarray(im))[None]
    y=((torch.tensor(im[28:252,48:272]).float()/255-torch.tensor([.485,.456,.406]))/torch.tensor([.229,.224,.225])).permute(2,0,1)[None]
    assert torch.equal(x,y)
    with torch.inference_mode():
        a=m(x).sigmoid().item()
        b=ref(y.contiguous()).sigmoid().item()
    assert abs(a-b)<1e-6 and 0<a<1
    print(json.dumps(dict(torch=torch.__version__,torchvision=tv.__version__,fixture='seed121',torchvision_score=a,upstream=b,cnn=assets,ufd=u.assets),indent=2))
