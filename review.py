"""Rebuild the evidence inventory from local PDFs and manually coded rows."""
import csv, hashlib, re
from pathlib import Path
import fitz

root=Path("AI_Image_Detection_Research_Papers_2021-2026")
sources={r[1]:r for r in list(csv.reader((root/"sources.csv").read_text(encoding="utf-8-sig").splitlines()))[1:]}
papers=sorted(root.rglob("*.pdf"))
for aid,n in zip(['2509.21864','2601.22778','2604.10102'],[12,15,6]):
    p=Path('supplemental',aid+'.pdf')
    papers.append(p)
    sources[p.as_posix()]=['2026',p.as_posix(),str(n),'https://arxiv.org/pdf/'+aid]
studies=[s.split("|") for s in Path("studies.txt").read_text(encoding="utf-8-sig").splitlines()]
rows=list(csv.DictReader(Path("evidence.psv").read_text(encoding="utf-8-sig").splitlines(),delimiter="|"))
assert len(papers)==len(studies)==len(sources)==len(rows)==31
venues={7:"NeurIPS Datasets and Benchmarks 2023",10:"ICML 2024, PMLR 235",13:"IEEE Open Journal of Signal Processing 5",14:"ICLR 2025",15:"NeurIPS Datasets and Benchmarks 2025",18:"NeurIPS 2025",19:"Forensic Science International: Digital Investigation 56",23:"Forensic Science International: Synergy"}
seen=set()
out=[]
bib=[]
normalize=lambda s:re.sub("[^a-z0-9]","",s.lower())
for i,(pdf,(title,authors),record) in enumerate(zip(papers,studies,rows)):
    rel=pdf.relative_to(root).as_posix() if i<28 else pdf.as_posix()
    year,_,pages,url=sources[rel]
    with fitz.open(pdf) as f:
        assert len(f)==int(pages)
        text=[p.get_text() for p in f]
    first=text[0]
    assert normalize(title) in normalize(first),(i,title,first[:130])
    sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
    key=f"P{i:02}"
    version=venues.get(i)
    fields={}
    if not version:
        aid=url.split("/")[-1]
        match=re.search(re.escape(aid)+r"v\d+.*?(\d{4})",first)
        if match:
            aid=match[0].split()[0]
            year=match[1]
        else:
            assert i==2
        version="arXiv "+aid
        fields.update(eprint=aid,archivePrefix="arXiv")
    if i in (13,19,23):
        fields["doi"]=re.search(r"10\.(?:1109|1016)/[\w.]+",first)[0]
        url="https://doi.org/"+fields["doi"]
    for unique in [sha,normalize(title),url]:
        assert unique not in seen
        seen.add(unique)
    assert None not in record and all(record.values())
    hits=lambda pat:", ".join(str(j) for j,t in enumerate(text,1) if re.search(pat,t,re.I)) or "none"
    out.append(dict(key=key,title=title,version=version,year=year,local_pdf=rel,sha256=sha,url=url,**record,same_shutter_detector_test="NA" if i==23 else "not located",raw_term_pages=hits(r"\bRAW\b|HEIC|demosaic|same.exposure|same.shutter|sensor.raw"),uncertainty_term_pages=hits(r"confidence\s*interval|bootstrapp?|\bCI\b")))
    fields=dict(title="{"+title.replace("&",r"\&")+"}",author=authors.replace(","," and "),year=year,howpublished=version,url=url,**fields)
    bib.append("@misc{"+key+",\n"+",\n".join("  "+k+" = {"+v+"}" for k,v in fields.items())+"\n}")
with open("literature_matrix.csv","w",encoding="utf-8-sig",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=out[0])
    writer.writeheader()
    writer.writerows(out)
Path("references.bib").write_text("\n\n".join(bib)+"\n",encoding="utf8")
print(len(out),"unique records verified against local titles and page counts")
