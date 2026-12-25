from pathlib import Path
from statistics import median
import csv
D=Path('followup')
detectors=['UFD','CNN']
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows):
    with open(p,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def direction(d):return int(d>1e-6)-int(d< -1e-6)
def summary(name,rows):
    out=dict(subset=name,n=len(rows))
    signs=[]
    for model in detectors:
        values=[float(r[model+'_delta']) for r in rows]
        signs.append([direction(d) for d in values])
        out.update({model+'_median':median(values),model+'_abs':median(map(abs,values))})
    pairs=list(zip(*signs))
    up=pairs.count((1,1))
    down=pairs.count((-1,-1))
    opposite=sum(a*b<0 for a,b in pairs)
    return dict(out,both_up=up,both_down=down,opposite=opposite,tie=len(rows)-up-down-opposite,agree=(up+down)/len(rows))
def summarize(rows):
    return [summary('all',rows)]+[summary(('omit ' if omit else '')+s,[r for r in rows if (r['source']==s)!=omit]) for omit in [False,True] for s in ['FiveK','pixls','RAISE']]
if __name__=='__main__':
    rows=read(D/'scores.csv')
    assert [r['sha256'] for r in rows]==[r['sha256'] for r in read(D/'manifest.csv') if r['decision']=='include']
    for r in rows:
        for model in detectors:
            a,v=[float(r[model+'_'+k]) for k in ('AHD','VNG')]
            assert v-a==float(r[model+'_delta']) and abs(v-a)==float(r[model+'_abs'])
            assert all(r[model+'_'+k]==r[model+'_'+k+'_repeat'] for k in ('AHD','VNG'))
    write(D/'summary.csv',summarize(rows))
