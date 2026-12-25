"""Rebuild the small development intake from publisher records."""
import csv, json, re, hashlib, shutil, requests, datetime
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor

cache=Path('tmp/raw_audit')
cache.mkdir(parents=True,exist_ok=True)
base='https://data.csail.mit.edu/graphics/fivek/'
docs={'five':base,'parts':base+'parts/','ad':base+'legal/LicenseAdobe.txt','mit':base+'legal/LicenseAdobeMIT.txt','fa':base+'legal/filesAdobe.txt','fm':base+'legal/filesAdobeMIT.txt','guide':'https://loki.disi.unitn.it/RAISE/guide.html','raisehome':'https://loki.disi.unitn.it/RAISE/download.html','lib.cpp':'https://raw.githubusercontent.com/LibRaw/LibRaw/0.21.4/src/postprocessing/dcraw_process.cpp'}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,rows):
    with open(name,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
def acquire(row):
    path=cache/row['file']
    try:
        if not path.exists():
            with requests.get(row['url'],stream=True,timeout=45) as response:
                response.raise_for_status()
                data=bytearray()
                for chunk in response.iter_content(262144):
                    data.extend(chunk)
                    if len(data)>35000000:raise ValueError('size limit')
                if data[:2] not in (b'II',b'MM'):raise ValueError('unexpected format')
                path.write_bytes(data)
        row.update(sha256=digest(path),bytes=path.stat().st_size,utc=datetime.datetime.fromtimestamp(path.stat().st_mtime,datetime.timezone.utc).isoformat())
        if row.get('expected') and row['expected']!=row['sha256']:raise ValueError('digest mismatch')
    except Exception as e:row['failure']=str(e)
    print(row['file'],row.get('failure',row.get('bytes')),flush=True)
if __name__=='__main__':
    for key,url in docs.items():
        p=Path('tmp',key)
        if not p.exists():
            r=requests.get(url,timeout=90)
            if key!='parts':r.raise_for_status()
            p.write_bytes(r.content)
    names=re.findall(r'img/dng/(.*?)\.dng',Path('tmp/five').read_text(encoding='utf8'))
    rows=[]
    seen=set()
    for code,lic in [('fa','ad'),('fm','mit')]:
        entries=Path('tmp',code).read_text().splitlines()
        assert not seen.intersection(entries)
        seen.update(entries)
        shutil.copyfile(Path('tmp',lic),cache/docs[lic].split('/')[-1])
        group=set(entries)
        assert len(group)==len(entries)
        for name in [n for n in names if n in group][:3]:
            rows.append(dict(file=name+'.dng',url=base+'img/dng/'+name+'.dng',mapping=docs[code]+' line '+str(entries.index(name)+1),terms=docs[lic],research='own noncommercial research',redistribution='research only with notice and licence, observe applicable conditions'))
    assert seen==set(names) and len(names)==len(seen)==5000
    repo=Path('public_pilot/sources/rawlist')
    if not repo.exists():
        repo=cache/'rawlist'
        repo.write_bytes(requests.get('https://raw.pixls.us/json/getrepository.php?set=all',timeout=90).content)
    for r in json.loads(repo.read_bytes())['data']:
        if not any('/'+k+'/' in r[7] for k in ['1282','2060','2104']):continue
        assert 'zero/1.0' in r[5]
        url=BeautifulSoup(r[7],'html.parser').a['href']
        rows.append(dict(file='pix'+url.split('/')[4]+'.nef',url=url,mapping='https://raw.pixls.us/json/getrepository.php?set=all',terms='https://creativecommons.org/publicdomain/zero/1.0/',research='yes',redistribution='CC0',expected=re.search('[a-f0-9]{64}',r[7])[0]))
    rows.append(dict(file='r000da54ft.NEF',url='https://loki.disi.unitn.it/RAISE/NEF/r000da54ft.NEF',mapping=docs['guide']+' Q3 example filename on dataset host',terms=docs['raisehome'],research='noncommercial research and education, cite',redistribution='unknown'))
    save('raw_source_hashes.csv',[dict(url=url,sha256=digest(Path('tmp',k))) for k,url in docs.items()]+[dict(url='https://raw.pixls.us/json/getrepository.php?set=all',sha256=digest(repo))])
    with ThreadPoolExecutor(3) as pool:list(pool.map(acquire,rows))
    if Path('raw_downloads.csv').exists():
        with open('raw_downloads.csv',encoding='utf8') as f:
            old={r['file']:r for r in csv.DictReader(f)}
        assert len(rows)==len(old)
        for row in rows:
            assert not row.get('failure'),row
            assert all(row[k]==old[row['file']][k] for k in ('sha256','terms','mapping','url'))
    else:
        save('raw_downloads.csv',rows)
