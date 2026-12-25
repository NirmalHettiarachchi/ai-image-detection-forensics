"""Development only. Run from the repository root."""
import csv, hashlib, json, os, sys, warnings
from pathlib import Path
os.environ['OMP_NUM_THREADS']='4'
sys.path.extend(['tmp/optional','public_pilot/deps'])
from raw_smoke import rawpy, develop
import exifread, numpy as np, PIL
from PIL import Image
from raw_intake import cache, save, digest

def read(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def hashed(data):
    return hashlib.sha256(data).hexdigest()

fixed=dict(use_camera_wb=True,use_auto_wb=False,no_auto_bright=True,
           output_bps=8,output_color=rawpy.ColorSpace.sRGB,gamma=(2.4,12.92),
           highlight_mode=rawpy.HighlightMode.Clip,median_filter_passes=0,
           half_size=False,bright=1.0,user_flip=None)
def render(path,arm):
    alg=rawpy.DemosaicAlgorithm[arm]
    assert alg.isSupported and alg.value=={'AHD':3,'VNG':1}[arm]
    with rawpy.imread(str(path)) as raw:
        result=raw.postprocess(demosaic_algorithm=alg,**fixed)
    assert result.dtype==np.uint8 and result.shape[2]==3 and min(result.shape[:2])>=224
    return result

def audit(row,earlier):
    path=cache/row['file']
    if row.get('failure'):raise ValueError(row['failure'])
    assert digest(path)==row['sha256']
    if row['sha256'] in {r['sha256'] for r in earlier}:raise ValueError('prior file')
    with path.open('rb') as f:tags=exifread.process_file(f,details=False)
    for key in ('Model','Make','DateTimeOriginal','Software','ExposureTime','FNumber','ISOSpeedRatings'):
        row[key]=str(tags.get('EXIF '+key,tags.get('Image '+key,'unknown'))).strip()
    for key in ('Artist','CameraOwnerName','BodySerialNumber','CameraSerialNumber'):
        value=str(tags.get('EXIF '+key,tags.get('Image '+key,''))).strip()
        row[key+'_token']=hashed(value.encode())[:16] if value else 'unknown'
    with rawpy.imread(str(path)) as raw:
        row.update(colors=raw.num_colors,flip=raw.sizes.flip,wb=str(raw.camera_whitebalance))
        pattern=raw.raw_pattern
        if pattern is None or pattern.shape!=(2,2) or raw.num_colors!=3:
            raise ValueError('unsupported mosaic')
        row['cfa']=''.join(chr(raw.color_desc[i]) for i in pattern.flat)
        if sorted(row['cfa'])!=list('BGGR') or min(raw.camera_whitebalance[:3])<=0:
            raise ValueError('invalid CFA or WB')
    a=render(path,'AHD')
    v=render(path,'VNG')
    assert a.shape==v.shape and np.array_equal(a,develop(str(path)))
    row.update(shape=str(a.shape),different_channels=int(np.count_nonzero(a!=v)))
    for arm,array in [('AHD',a),('VNG',v)]:
        row[arm+'_hash']=hashed(array.tobytes())
        assert np.array_equal(render(path,arm),array)
        Image.fromarray(array).resize((150,100)).save(cache/(path.stem+arm+'.png'))
    image=Image.fromarray(a)
    g=np.array(image.convert('L').resize((9,8),Image.Resampling.LANCZOS))
    row['dhash']=np.packbits(g[:,1:]>g[:,:-1]).tobytes().hex()
    row['similar']=','.join(r.get('id',r.get('file')) for r in earlier if r.get('dhash') and
                            (int(row['dhash'],16)^int(r['dhash'],16)).bit_count()<=6) or 'none'
    row['status']='review' if row['different_channels'] else 'identical'
def inspect():
    assert rawpy.libraw_version==(0,21,4) and rawpy.__version__=='0.25.1'
    rows=read('raw_downloads.csv')
    earlier=read('raw_prior_keys.csv')
    for row in rows:
        row.update(physical_device='unknown',contributor='unknown',session='unknown',scene='unknown',block='unresolved',split='development excluded from final')
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:audit(row,earlier)
            except Exception as exc:row.update(status='excluded',reason=repr(exc))
            row['warnings']=' | '.join(str(w.message) for w in caught) or 'none observed'
        print(row['file'],row['status'],row.get('reason',''),flush=True)
        earlier.append(row)
    save('raw_checks.csv',rows)
def score():
    import verify_ufd as ufd
    import torch,torchvision
    torch.set_num_threads(2)
    model,head=ufd.load()
    results=[]
    for row in read('raw_feasibility_manifest.csv'):
        if row['status']!='eligible development':continue
        path=cache/row['file']
        assert digest(path)==row['sha256']
        record=dict(file=path.name,sha256=row['sha256'])
        for arm in ('AHD','VNG'):
            pixels=render(path,arm)
            assert hashed(pixels.tobytes())==row[arm+'_hash']
            x=ufd.prep(Image.fromarray(pixels))[None]
            record[arm+'_input']=hashed(x.numpy().tobytes())
            with torch.no_grad():
                values=[head(model(x)).sigmoid().item() for _ in range(2)]
            assert 0<=values[0]<=1 and values[0]==values[1]
            record[arm],record[arm+'_repeat']=values
        record['delta']=record['VNG']-record['AHD']
        results.append(record)
        print(path.name,record['delta'],flush=True)
    save('raw_paired_scores.csv',results)
    config=dict(rawpy=rawpy.__version__,libraw=rawpy.libraw_version,flags=rawpy.flags,settings=fixed,torch=torch.__version__,torchvision=torchvision.__version__,numpy=np.__version__,pillow=PIL.__version__,assets=ufd.assets,python=sys.version,hashes={str(p):digest(Path(p)) for p in ['raw_sensitivity.py','raw_smoke.py','verify_ufd.py','raw_feasibility_manifest.csv','raw_paired_scores.csv',*Path(rawpy.__file__).parent.glob('*.dll'),*Path(rawpy.__file__).parent.glob('*.pyd')]})
    Path('raw_runtime.json').write_text(json.dumps(config,default=str,indent=2))
if __name__=='__main__':
    {'inspect':inspect,'score':score}[sys.argv[1]]()
