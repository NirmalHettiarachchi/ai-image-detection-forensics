"""Pilot utilities. The default command generates fixtures only."""
import csv,hashlib,io,json,math,time
from itertools import combinations
from pathlib import Path
from statistics import NormalDist
import numpy as np
from PIL import Image, ImageOps

schema={
"manifest":"id parent_id scene capture session photographer uploader source source_url evidence_uri evidence_sha256 origin_date acquired_utc license terms_url terms_date research_allowed redistribution consent camera device firmware exposure_id mode label view family model checkpoint request_id prompt prompt_revision settings seed split path sha256 dhash status exclusion",
"requests":"scene family model checkpoint prompt settings requested_utc response_id status refusal output_index billable_units cost currency seconds bytes",
"scores":"id condition detector checkpoint_sha256 score threshold prediction error elapsed_seconds",
"provenance":"id checker version supported status signer validation_time evidence",
"pairs":"scene capture session photographer camera raw_id native_id exif_match log_match geometry_ok single_exposure reviewer decision reason minutes",
"deviations":"utc stage decision reason data_seen impact"}
def templates():
    Path("pilot").mkdir(exist_ok=True)
    for name,cols in schema.items():
        p=Path("pilot",name+".csv")
        if not p.exists():
            with p.open("x",newline="",encoding="utf8") as f:
                csv.writer(f).writerow(cols.split())

def cutoff(scores):
    a=np.sort(np.asarray(scores,dtype=float))
    if a.ndim!=1 or len(a)<99 or not np.isfinite(a).all():
        raise ValueError("invalid calibration")
    return float(a[(99*(len(a)+1)+99)//100-1])

def describe(blob):
    with Image.open(io.BytesIO(blob)) as src:
        im=ImageOps.exif_transpose(src).convert("RGB")
        fmt=src.format
    g=np.asarray(im.convert("L").resize((9,8),Image.Resampling.LANCZOS))
    dh=np.packbits(g[:,1:]>g[:,:-1]).tobytes().hex()
    return im,dict(sha256=hashlib.sha256(blob).hexdigest(),dhash=dh,
        file_score=-len(blob)/(im.width*im.height),format=fmt,size=im.size)

def pixel(im):
    if min(im.size)<224:
        raise ValueError("undersized")
    x,y=[round((v-224)/2) for v in im.size]
    a=np.asarray(im.crop((x,y,x+224,y+224)).convert("L"),dtype=float)
    return -float(np.abs(np.diff(np.diff(a,axis=0),axis=1)).mean())

def encode(im,fmt):
    buf=io.BytesIO()
    im.save(buf,format=fmt,quality=90,subsampling=2,optimize=False,progressive=False)
    return buf.getvalue()

def leakage(rows):
    alerts=[]
    for a,b in combinations(rows,2):
        if a["split"]==b["split"]:
            continue
        reasons=[k for k in ("scene","capture","session","photographer","uploader","sha256")
                 if a.get(k) not in (None,"","NA","unknown") and a[k]==b.get(k)]
        if (int(a["dhash"],16)^int(b["dhash"],16)).bit_count()<=6:
            reasons.append("near")
        if reasons:
            alerts.append((a["id"],b["id"],reasons))
    return alerts

def paired(raw,native,cluster,t,B=20000):
    r,c=np.asarray(raw),np.asarray(native)
    if r.shape!=c.shape or r.ndim!=1 or len(cluster)!=len(r) or not (np.isfinite(r).all() and np.isfinite(c).all() and np.isfinite(t)):
        raise ValueError("incomplete pairs")
    _,idx=np.unique(cluster,return_inverse=True)
    a,b=(r>t).astype(int),(c>t).astype(int)
    z=np.column_stack([np.bincount(idx,weights=v) for v in [np.ones(len(r)),a,b,b-a]])
    if len(z)<2:
        raise ValueError("insufficient clusters")
    rng=np.random.default_rng(407)
    boot=[]
    for i in range(0,B,100):
        w=z[rng.integers(len(z),size=(min(B-i,100),len(z)))].sum(axis=1)
        boot.append(w[:,1:]/w[:,0,None])
    ci=np.quantile(np.vstack(boot),[.025,.975],axis=0)
    return dict(n=len(a),clusters=len(z),both=int(a@b),raw_only=int(a@(1-b)),
        native_only=int((1-a)@b),neither=int((1-a)@(1-b)),raw_fpr=a.mean(),
        native_fpr=b.mean(),delta=(b-a).mean(),discordance=np.abs(b-a).mean(),
        ci_raw_native_delta=ci.tolist(),degenerate=(ci[0]==ci[1]).tolist())

def estimate_sessions(raw,native,session,t):
    """Pilot only. Require balanced independent clusters."""
    raw,native=np.asarray(raw),np.asarray(native)
    if raw.shape!=native.shape or raw.ndim!=1 or len(session)!=len(raw) or not (np.isfinite(raw).all() and np.isfinite(native).all() and np.isfinite(t)):
        raise ValueError("invalid pairs")
    _,idx,n=np.unique(session,return_inverse=True,return_counts=True)
    if len(n)<2 or min(n)<2 or min(n)!=max(n):
        raise ValueError("require balanced independent sessions")
    d=(native>t).astype(float)-(raw>t).astype(float)
    means=np.bincount(idx,weights=d)/n
    m=int(n[0])
    between=m*means.var(ddof=1)
    within=((d-means[idx])**2).sum()/(len(n)*(m-1))
    den=between+(m-1)*within
    return dict(q=np.abs(d).mean(),rho=max(0.,(between-within)/den) if den else None,m=m)

def plan(q,rho,m,d=.01):
    if not (0<d<=q<=1 and 0<=rho<=1 and m>=1):
        raise ValueError("invalid design")
    z=NormalDist()
    independent=math.ceil((z.inv_cdf(.975)+z.inv_cdf(.8))**2*(q-d*d)/d**2)
    clusters=math.ceil(independent*(1+(m-1)*rho)/m)
    return dict(q=q,rho=rho,m=m,independent=independent,clusters=clusters,pairs=clusters*m)

if __name__=="__main__":
    start=time.perf_counter()
    templates()
    rng=np.random.default_rng(407)
    im=Image.fromarray(rng.integers(0,256,(256,320,3),dtype=np.uint8))
    p,j=[encode(im,f) for f in ("PNG","JPEG")]
    x,u=describe(p)
    y,v=describe(j)
    assert u["sha256"]!=v["sha256"] and pixel(x)!=pixel(y)
    rows=[dict(id=i,split=s,scene=k,**meta) for i,(s,k,meta) in enumerate(
         [("dev","a",u),("cal","b",u),("test","a",dict(v,dhash=u["dhash"]))])]
    alerts=leakage(rows)
    assert len(alerts)==3 and "sha256" in alerts[0][-1] and "scene" in alerts[1][-1]
    t=cutoff(range(999))
    assert t==989 and cutoff([1]*999)==1
    result=paired([990,991,1,0,1,1],[990,0,991,992,1,1],[1,1,2,2,3,3],t)
    assert result["raw_only"]==1 and result["native_only"]==2 and result["delta"]==1/6
    assert all(paired([0,0],[0,0],[1,2],t)["degenerate"])
    assert estimate_sessions([0]*4,[0,0,1,1],[1,1,2,2],.5)==dict(q=.5,rho=1.,m=2)
    assert estimate_sessions([0]*4,[0]*4,[1,1,2,2],.5)["rho"] is None
    assert plan(.04,.1,5)["pairs"]==4385
    report=dict(scope="constructed controls only, no empirical estimates",toy=result,alerts=alerts,
        baselines=[dict(u,pixel=pixel(x)),dict(v,pixel=pixel(y))],
        scenarios=[plan(q,r,5) for q in [.02,.04,.08] for r in [0,.1,.3]],
        seconds=time.perf_counter()-start)
    Path("smoke.json").write_text(json.dumps(report,indent=2))
    print("Pilot smoke passed")
