"""No project photographs. Hash-checked upstream vision model and head."""
import hashlib, json, runpy, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from torchvision import transforms

root="https://raw.githubusercontent.com/WisconsinAIVision/UniversalFakeDetect/030495aea3300a8b54c0ec37ec7fe1dd7e63c619/"
sha="b8cca3fd41ae0c99ba7e8951adf17d267cdb84cd88be6f7c2e0eca1737a03836"
assets={
 "clip.pt":("https://openaipublic.azureedge.net/clip/models/"+sha+"/ViT-L-14.pt",sha),
 "head.pth":(root+"pretrained_weights/fc_weights.pth","477100745713bcc957beb2b40859536859b6483fd6301b3b9293151b194c7847"),
 "model.py":(root+"models/clip/model.py","c071d011e92226f1ca0a6f7c5098d8d7d08eadc7d6db125a81b52fc234b1ec59")}
def load():
    Path("tmp").mkdir(exist_ok=True)
    for name,(url,digest) in assets.items():
        path=Path("tmp",name)
        if not path.exists():
            urllib.request.urlretrieve(url,path)
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
                raise ValueError("checksum mismatch "+name)
    Vision=runpy.run_path("tmp/model.py")["VisionTransformer"]
    state=torch.jit.load("tmp/clip.pt",map_location="cpu").state_dict()
    visual=Vision(224,14,1024,24,16,768)
    visual.load_state_dict({k[7:]:v for k,v in state.items() if k.startswith("visual.")})
    head=torch.nn.Linear(768,1)
    head.load_state_dict(torch.load("tmp/head.pth",weights_only=True,map_location="cpu"))
    return visual.eval(),head.eval()
mean=[.48145466,.4578275,.40821073]
std=[.26862954,.26130258,.27577711]
prep=transforms.Compose([transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize(mean,std)])
if __name__=="__main__":
    torch.set_num_threads(2)
    torch.manual_seed(407)
    model,head=load()
    data=np.random.default_rng(407).integers(0,256,(256,320,3),dtype=np.uint8)
    x=prep(Image.fromarray(data))
    crop=torch.tensor(data[16:240,48:272]).float()/255
    y=((crop-torch.tensor(mean))/torch.tensor(std)).permute(2,0,1)
    torch.testing.assert_close(x,y)
    start=time.perf_counter()
    with torch.no_grad():
        a=head(model(x[None])).sigmoid().item()
        b=torch.sigmoid((model(y[None])*head.weight).sum()+head.bias).item()
    assert abs(a-b)<2e-6 and 0<a<1
    report=dict(fixture="PCG64 seed 407 RGB noise, no research label",torch=torch.__version__,assets=assets,reference_path=a,manual_path=b,seconds_two_cpu_passes=time.perf_counter()-start)
    Path("verification.json").write_text(json.dumps(report,indent=2))
    print(a,b)
