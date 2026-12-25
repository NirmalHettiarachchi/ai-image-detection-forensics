"""Check saved scores and regenerate the descriptive report."""
import csv, statistics as st
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read(path):
    with open(path+'.csv',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
m=read('raw_feasibility_manifest')
s=read('raw_paired_scores')
assert len(m)==len(s)==len({r['sha256'] for r in m})==10
assert not {r['sha256'] for r in m}.intersection(r['sha256'] for r in read('raw_prior_keys'))
fig,ax=plt.subplots(figsize=(4,3.3))
ax.plot([0,1],[0,1],color='#aaaaaa',lw=1,ls='--')
table=[]
groups={}
for r,t in zip(m,s,strict=True):
    assert r['sha256']==t['sha256'] and r['file']==t['file']
    assert r['status']=='eligible development' and r['block']=='unresolved'
    assert r['AHD_hash']!=r['VNG_hash'] and t['AHD_input']!=t['VNG_input']
    a,v,d=[float(t[k]) for k in ('AHD','VNG','delta')]
    assert d==v-a and all(t[k]==t[k+'_repeat'] for k in ('AHD','VNG'))
    label=r['file'].split('-')[0].split('.')[0]
    groups.setdefault(r['source'],[]).append((a,v,d))
    table.append(f"{label} & {r['scene']} & {a:.6f} & {v:.6f} & "+'$'+f'{d:+.6f}'+r'$ \\')
for (src,data),color,marker in zip(groups.items(),['#00747a','#b2481d','#46318c'],['o','^','s'],strict=True):
    ax.scatter(*list(zip(*data))[:2],label=src,c=color,marker=marker,s=32,alpha=.78)
ax.set(xlim=(-.04,1.04),ylim=(-.04,1.04),xlabel='AHD score',ylabel='VNG score')
ax.legend(frameon=False,fontsize=8,loc='lower right')
fig.tight_layout()
fig.savefig('raw_scatter.pdf',metadata={'CreationDate':None})
Path('raw_table.tex').write_text('\n'.join(table)+'\n')
def summarize(ds):
    return [len(ds),sum(d>0 for d in ds),sum(d<0 for d in ds),min(ds),st.median(ds),max(ds),st.median(map(abs,ds))]
ds=[float(t['delta']) for t in s]
stats=summarize(ds)
with open('raw_summary.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('subset n up down min median max median_absolute'.split())
    w.writerow(['all',*stats])
    for src,data in groups.items():
        w.writerow([src,*summarize([d for a,v,d in data])])
    for drop in ['a0006','a0007','FiveK','raw.pixls.us','RAISE']:
        w.writerow(['omit '+drop,*summarize([d for d,r in zip(ds,m) if not r['file'].startswith(drop) and r['source']!=drop])])
Path('raw_stats.tex').write_text(''.join(
    '\\newcommand{\\'+k+'}{'+(str(v) if isinstance(v,int) else f'{v:.6f}')+'}\n'
    for k,v in zip('pairs increases decreases lowdelta meddelta highdelta absdelta'.split(),stats)))
print(*table,sep='\n')
print(Path('raw_summary.csv').read_text())
