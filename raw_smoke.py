"""Exercise LibRaw with a constructed mosaic, never a camera observation."""
import sys,io,json,hashlib
from pathlib import Path
if Path("tmp/optional").exists():
    sys.path.insert(0,"tmp/optional")
import numpy as np
import rawpy,tifffile
from PIL import Image

def develop(source):
    with rawpy.imread(source) as r:
        if r.raw_pattern is None or r.raw_pattern.shape!=(2,2) or not r.camera_whitebalance[0]:
            raise ValueError("require Bayer and as-shot WB")
        return r.postprocess(demosaic_algorithm=rawpy.DemosaicAlgorithm.AHD,
            use_camera_wb=True,use_auto_wb=False,no_auto_bright=True,output_bps=8,
            output_color=rawpy.ColorSpace.sRGB,gamma=(2.4,12.92),highlight_mode=rawpy.HighlightMode.Clip,
            median_filter_passes=0,half_size=False,bright=1.0,user_flip=None)

if __name__=="__main__":
    mosaic=np.random.default_rng(41).integers(0,4096,(320,384),dtype=np.uint16)
    dng=io.BytesIO()
    matrix=tuple(v for x in [100,0,0,0,100,0,0,0,100] for v in [x,100])
    tifffile.imwrite(dng,mosaic,photometric=32803,metadata=None,extratags=[
        (271,"s",0,"Fixture",False),(272,"s",0,"Mock",False),
        (50706,"B",4,(1,4,0,0),False),(50708,"s",0,"Fixture Mock",False),
        (33421,"H",2,(2,2),False),(33422,"B",4,(0,1,1,2),False),
        (50717,"I",1,4095,False),(50721,"2i",9,matrix,False),
        (50728,"2I",3,(1,2,1,1,1,2),False),(50778,"H",1,21,False)])
    a=develop(io.BytesIO(dng.getvalue()))
    assert a.ndim==3 and a.shape[2]==3 and np.array_equal(a,develop(io.BytesIO(dng.getvalue())))
    buf=io.BytesIO()
    Image.fromarray(a).save(buf,format="JPEG",quality=90,subsampling=2)
    assert Image.open(buf).size==a.shape[1::-1]
    report=dict(fixture="constructed mosaic only",libraw=rawpy.libraw_version,shape=a.shape,sha256=hashlib.sha256(a.tobytes()).hexdigest())
    Path("raw_check.json").write_text(json.dumps(report,indent=2))
    print(report)
