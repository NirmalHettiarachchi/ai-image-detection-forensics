"""Recompute P20 aggregates from authors' frozen confusion counts."""
from pathlib import Path
import csv,hashlib,io,json,statistics,urllib.request
base="https://raw.githubusercontent.com/graydove/FutureBench/733586befd5499c9f7f3aa9d195832b4056b0110/paper/v6.3.3/"
def fetch(name,digest):
    p=Path("tmp",name+".csv")
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        urllib.request.urlretrieve(base+p.name,p)
    raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    return list(csv.DictReader(io.StringIO(raw.decode())))
rows=fetch("eval","b755df3b67c603bca6439fc9a7e2cfe430c888ab7b009e0e0e50b4deb4d88124")
years=fetch("flickr-dda-fpr","735cf11d77163638123d48e783eb04b2c6b4f26ec05f99caa9d9f4881f7bf3b9")
assert len({(r["format"],r["detector"],r["generator"]) for r in rows})==len(rows)==180
for r in rows:
    tn,fp,fn,tp=[int(r[k]) for k in ("tn","fp","fn","tp")]
    assert tn+fp==fn+tp==5000 and float(r["threshold"])==.5
    assert abs((tn+tp)/10000-float(r["balanced_accuracy"]))<1e-6
def aggregate(records):
    return {fmt:{k:round(statistics.mean(int(r[v])/50 for r in records if r["format"]==fmt),2)
                 for k,v in [("real_recall_pct","tn"),("reconstruction_recall_pct","tp")]} for fmt in ("png","jpg")}
main=aggregate([r for r in rows if r["detector"]!="ForensicConcept (CLIP)"])
report=dict(source=base,scope="P20 published aggregates only",paper14=main,archive15=aggregate(rows),
            historical_fpr_pct={r["year"]:100*int(r["fp"])/int(r["n"]) for r in years})
print(report)
assert [list(v.values()) for v in main.values()]==[[86.92,48.06],[86.92,28.38]]
assert [report["historical_fpr_pct"][y] for y in ("2018","2025")]==[3.4,6.5]
Path("reference_check.json").write_text(json.dumps(report,indent=2))
