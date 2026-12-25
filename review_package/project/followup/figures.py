from analyze import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
rows=read(D/'scores.csv')
stats=read(D/'summary.csv')
assert stats==[{k:str(v) for k,v in x.items()} for x in summarize(rows)]
def fmt(x):
    a,e=f'{float(x):.2e}'.split('e')
    return '$'+a+r'\times10^{'+str(int(e))+'}$'
lines=[]
for r in stats:
    lines.append(' & '.join([r['subset'],r['n'],*[fmt(r[k]) for k in ['UFD_median','UFD_abs','CNN_median','CNN_abs']],str(int(r['both_up'])+int(r['both_down'])),r['opposite'],r['tie']])+r' \\')
(D/'table.tex').write_text('\n'.join(lines)+'\n')
check=[]
for eps in [0,1e-8,1e-6,1e-4]:
    a,b=[np.array([float(r[m+'_delta']) for r in rows]) for m in detectors]
    ok=(abs(a)>eps)&(abs(b)>eps)
    check.append(dict(eps=eps,same=sum(ok&(a*b>0)),opposite=sum(ok&(a*b<0)),ties=sum(~ok),UFD_above=sum(abs(a)>eps),CNN_above=sum(abs(b)>eps)))
write(D/'exploratory.csv',check)
fig,axs=plt.subplots(1,2,figsize=(7,3.35),sharey=True)
for ax,m in zip(axs,detectors):
    y=np.arange(len(rows))
    a,v=[np.array([float(r[m+'_'+arm]) for r in rows]) for arm in ['AHD','VNG']]
    if m=='CNN':
        assert min(a.min(),v.min())>0
        ax.set_xscale('log')
        ax.set_xlim(1e-14,2)
        ax.set_xticks([1e-13,1e-9,1e-5,1e-1])
    else:ax.set_xlim(-.04,1.04)
    ax.hlines(y,a,v,color='#6d7d86',lw=1.4)
    ax.scatter(a,y,s=33,facecolors='none',edgecolors='#07657b',label='AHD')
    ax.scatter(v,y,s=15,c='#b34113',marker='D',label='VNG')
    ax.set_title('UniversalFakeDetect (linear)' if m=='UFD' else 'CNNDetection (log)',fontsize=10)
    ax.set_yticks(y,[r['file'].split('-')[0].split('.')[0] for r in rows])
    ax.tick_params(labelsize=8)
    ax.spines[['top','right','left']].set_visible(False)
    for n in [1.5,7.5]:ax.axhline(n,lw=.6,color='0.75')
axs[0].invert_yaxis()
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,fontsize=9)
fig.tight_layout(rect=[0,.08,1,1])
fig.savefig(D/'paired.pdf',metadata={'CreationDate':None})
