"""Reproduce the two additional vector figures from the tabulated results."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
out=Path(__file__).resolve().parents[1]/'paper'
out.mkdir(exist_ok=True)
root=Path(__file__).resolve().parent/'results'
ink='#173B46'; teal='#007567'; ochre='#b5541c';grey='#d7e4e6'
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,'axes.labelcolor':ink,
 'text.color':ink,'axes.edgecolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.titleweight':'bold',
 'axes.titlelocation':'left','axes.titlesize':10,'pdf.fonttype':42})
def save(f,name):
    f.savefig(out/(name+'.pdf'),bbox_inches='tight',pad_inches=.05);plt.close(f)
x=np.linspace(0,.29,600); t=.19368+1.692*x;g=.3565+.75*x;opt=np.minimum(np.minimum(t,g),.55)
r=877/12450;a=8141/47100;b=.258
fig,(l,h)=plt.subplots(1,2,figsize=(8.1,2.7),layout='constrained',gridspec_kw={'width_ratios':[1.4,1]})
l.plot(x,t,ls='--',c=ochre,lw=1.5,label='Imaging tree')
l.plot(x,g,c=ink,ls=':',lw=1.8,label='Coupon tree')
l.plot(x,opt,c=teal,lw=2.6,label='Minimax')
l.set(xlim=(0,.29),ylim=(.15,.70),xlabel='Marginal half-width δ',ylabel='Worst-case objective')
for x1,y1 in [(a,.19368+1.692*a),(b,.55)]:
    l.vlines(x1,.15,y1,ls=':',color=ink,lw=.9);l.scatter([x1],[y1],s=22,fc='white',ec=teal,zorder=4)
l.text(a-.004,.195,'0.17285',ha='right',size=8);l.text(b-.003,.195,'0.258',ha='right',size=8)
l.legend(loc='upper left',fontsize=8,frameon=False)
l.set_title('A   Optimal policy under marginal bands')
x=np.linspace(0,a,250);u=-.16282+1.992*x+.45*np.minimum(.05,x)
h.axhline(0,color=ink,lw=.9);h.fill_between(x,0,u,where=u<=0,color='#b5e1d7',interpolate=True)
h.fill_between(x,0,u,where=u>=0,color='#f7d8c3',interpolate=True)
h.plot(x,u,color=ink,lw=1.9);h.scatter([r],[0],s=21,fc='white',ec=ink,zorder=4)
h.annotate('0.07044',(r,0),(.012,.083),fontsize=8,arrowprops=dict(arrowstyle='-',color=ink,lw=.7))
h.set(xlim=(0,.175),ylim=(-.185,.225),xlabel='Marginal half-width δ',ylabel='Worst paired difference')
h.set_title('B   Imaging minus coupon')
save(fig,'bands')
d=pd.read_csv(root/'policy_replay.csv')
d=d[(d.cap==1)&(d.price==.1)].pivot(index=['dataset','environment'],columns='method',values='J')
order=[('knit','August'),('knit','August_new'),('hyd','3'),('hyd','20'),('hyd','100'),('gas','8'),('gas','9'),('gas','10')]
d=d.loc[order]
labels=['Knit · August','Knit · new lots','Cooler 3','Cooler 20','Cooler 100','Gas 8','Gas 9','Gas 10']
fig,(l,h)=plt.subplots(1,2,figsize=(8.4,3.2),layout='constrained',gridspec_kw={'width_ratios':[1,1.12]})
for ax,base in [(l,'greedy'),(h,'fixed')]:
    y=np.arange(8);diff=(d.dp-d[base]).to_numpy();ax.axvline(0,color=ink,lw=.8)
    ax.axhline(1.5,color=grey,lw=.9);ax.axhline(4.5,color=grey,lw=.9)
    for i,v in enumerate(diff):
        c=ink if abs(v)<1e-10 else teal if v<0 else ochre
        ax.plot([0,v],[i,i],color=c,lw=2);ax.scatter([v],[i],s=26,color=c,zorder=4)
        ax.annotate(f'{v:+.4f}' if abs(v)>1e-10 else '0',(v,i),xytext=(6 if v>=0 else -6,0),
                     ha='left' if v>=0 else 'right',va='center',fontsize=8,textcoords='offset points')
    ax.set(yticks=y,yticklabels=labels if ax==l else [],ylim=(7.6,-.6),xlabel='Held-out difference in objective')
    ax.tick_params(axis='y',length=0)
l.set_xlim(-.043,.012);h.set_xlim(-.145,.40)
l.set_title('A   DP minus greedy');h.set_title('B   DP minus fixed')
save(fig,'heldout')
