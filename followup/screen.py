from intake import B,D
import raw_sensitivity as rs
from raw_links import links
from PIL import Image
import numpy as np
import sys, warnings
rs.cache=B
def process(row,prior):
    p=B/row['file']
    assert rs.digest(p)==row['sha256']
    assert not any(x['sha256']==row['sha256'] for x in prior)
    row.update(links(p))
    with p.open('rb') as f:tags=rs.exifread.process_file(f,details=False)
    for k in ('Model','DateTimeOriginal','Software','FNumber','ExposureTime'):
        row[k]=str(tags.get('EXIF '+k,tags.get('Image '+k,'unknown'))).strip()
    with rs.rawpy.imread(str(p)) as raw:
        assert raw.num_colors==3 and raw.raw_pattern.shape==(2,2)
        cfa=''.join(chr(raw.color_desc[i]) for i in raw.raw_pattern.flat)
        assert sorted(cfa)==list('BGGR') and min(raw.camera_whitebalance[:3])>0
        row.update(cfa=cfa,flip=raw.sizes.flip,wb=str(raw.camera_whitebalance))
    for arm in ('AHD','VNG'):
        rgb=rs.render(p,arm)
        h,w,_=rgb.shape
        image=Image.fromarray(rgb)
        if arm=='AHD':
            row['shape']=str(rgb.shape)
            g=np.array(image.convert('L').resize((9,8),Image.Resampling.LANCZOS))
            row['dhash']=np.packbits(g[:,1:]>g[:,:-1]).tobytes().hex()
            dist,who=min(((int(row['dhash'],16)^int(x['dhash'],16)).bit_count(),x.get('id') or x['file']) for x in prior if x.get('dhash'))
            row.update(nearest=who,distance=dist)
        assert str(rgb.shape)==row['shape']
        row[arm]=rs.hashed(rgb.tobytes())
        x,y=round((w-224)/2),round((h-224)/2)
        crop=image.crop((x,y,x+224,y+224))
        dst=B/(p.stem+arm+'.png')
        crop.save(dst)
        assert Image.open(dst).tobytes()==crop.tobytes()
        row[arm+'_crop']=rs.hashed(crop.tobytes())
        image.thumbnail((128,96))
        image.save(B/(p.stem+arm+'thumb.png'))
    row['qc']='pass'
if __name__=='__main__':
    assert rs.rawpy.libraw_version==(0,21,4) and rs.rawpy.__version__=='0.25.1'
    prior=rs.read('raw_prior_keys.csv')+rs.read('raw_feasibility_manifest.csv')
    rows=rs.read(B/'attempts.csv')
    for r in rows:
        with warnings.catch_warnings(record=True) as events:
            warnings.simplefilter('always')
            try:process(r,prior)
            except Exception as e:r['qc']=repr(e)
            r['warnings']=' | '.join(str(w.message) for w in events) or 'none'
        print(r['file'],r['qc'],flush=True)
        prior.append(r)
        rs.save(B/'screen.csv',rows)
