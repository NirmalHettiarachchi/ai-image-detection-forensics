"""From root. Select by public identifiers only, never by detector response."""
import sys, json, re, shutil
from pathlib import Path
sys.path.insert(0,'.')
import raw_intake as ri
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
D=Path('followup')
B=ri.cache=Path('tmp/f2')
B.mkdir(exist_ok=True,parents=True)
def collect():
    rows=[]
    for code,lic in [('fa','ad'),('fm','mit')]:
        for k in (code,lic):
            p=Path('tmp',k)
            if not p.exists():
                res=ri.requests.get(ri.docs[k],timeout=90)
                res.raise_for_status()
                p.write_bytes(res.content)
        shutil.copyfile(Path('tmp',lic),B/ri.docs[lic].split('/')[-1])
        for i,n in enumerate(Path('tmp',code).read_text().splitlines(),1):
            if re.match('a0[1-8]00-',n) and not re.search('jmac|NKIM',n):
                rows.append(dict(source='FiveK',file=n+'.dng',url=ri.base+'img/dng/'+n+'.dng',
                    mapping=ri.docs[code]+' line '+str(i),terms=ri.docs[lic],research='own noncommercial research',redistribution='conditional notices and restrictions'))
    reg='https://raw.pixls.us/json/getrepository.php?set=all'
    p=Path('public_pilot/sources/rawlist')
    data=p.read_bytes() if p.exists() else ri.requests.get(reg,timeout=90).content
    for r in json.loads(data)['data']:
        k=re.search('php/([0-9]+)/',r[7])
        if not k or int(k[1]) not in [804,824,924,1341,2161,2996]:continue
        assert 'zero/1.0' in r[5]
        rows.append(dict(source='pixls',file='pix'+k[1]+'.nef',url=BeautifulSoup(r[7],'html.parser').a['href'],
            mapping=reg,terms='https://creativecommons.org/publicdomain/zero/1.0/',research='yes',redistribution='CC0',expected=re.search('[a-f0-9]{64}',r[7])[0]))
    for stem in ['r001d260dt','r002fc3e2t','r00444b95t']:
        rows.append(dict(source='RAISE',file=stem+'.NEF',url='https://loki.disi.unitn.it/RAISE/NEF/'+stem+'.NEF',
            mapping=ri.docs['guide']+' Q2 D7000',terms=ri.docs['raisehome'],research='noncommercial research cite',redistribution='unknown'))
    assert len(rows)==15
    with ThreadPoolExecutor(4) as pool:list(pool.map(ri.acquire,rows))
    ri.save(B/'attempts.csv',rows)
if __name__=='__main__':collect()
