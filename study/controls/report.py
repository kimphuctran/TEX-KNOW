"""Plot the fixed-pair controls and exact frontier using aggregate results only."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from matplotlib.lines import Line2D

root=Path(__file__).resolve().parent
key=['X','P','Q16','Q8','Q4','Q2','H']
labels={'X':'$X$','P':'$P$','H':'$D$','X_plus_P':'$(X,P)$','P_plain':r'$P$ scores only',
        **{'Q'+str(L):'$Q_{'+str(L)+'}$' for L in (16,8,4,2)}}

def plot(fitted,info,pts,raw,dest):
    ink='#183141'; teal='#00756C'; orange='#B74B1D'; grid='#D7E1E6'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.2,'axes.spines.top':False,
        'axes.spines.right':False,'axes.labelcolor':ink,'text.color':ink,'axes.edgecolor':ink,
        'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42,'axes.linewidth':.65,
        'mathtext.fontset':'dejavusans','xtick.labelsize':7.6,'ytick.labelsize':7.5})
    fig,(a,b)=plt.subplots(1,2,figsize=(7.1,3.18),gridspec_kw={'width_ratios':[1.10,1]})
    fig.subplots_adjust(left=.085,right=.979,top=.827,bottom=.195,wspace=.31)
    for ax in (a,b):
        ax.grid(axis='y',color=grid,linewidth=.55);ax.set_axisbelow(True)
        ax.tick_params(length=2.5)
    x=np.arange(len(key))
    E=fitted.loc[key,'errors'].to_numpy()
    O=info.loc[key,'oracle_errors'].to_numpy()
    a.set_title('(a) Fixed construction and yarn',loc='left',pad=11,fontsize=9.0)
    a.set_ylim(90,556);a.set_xlim(-.48,6.52)
    a.set_xticks(x,[labels[k] for k in key]);a.set_ylabel('August errors')
    a.set_xlabel('Message, from finer to coarser',labelpad=5)
    a.vlines(x,O,E,color='#C0CED6',linewidth=2.6)
    a.plot(x,O,'s--',markersize=3.7,color=orange,lw=1.05,label='File minimum',zorder=3)
    a.plot(x,E,'o-',markersize=4.2,color=teal,lw=1.35,label='July forest',zorder=4)
    for i,(e,o) in enumerate(zip(E,O)):
        a.annotate(str(e),(i,e),xytext=((-7 if i==2 else 0), (9 if i==1 else 5)),textcoords='offset points',ha='center',color=teal,fontsize=7.6)
    a.legend(frameon=True,framealpha=1,facecolor='white',edgecolor='none',loc='upper left',ncol=1,fontsize=7.3,borderaxespad=.25,handlelength=1.8)
    b.set_title(r'(b) Four bins per coordinate, $Q_4$',loc='left',pad=11,fontsize=9.0)
    q=pts.query("cohort=='August' and channel=='Q4'").sort_values('h')
    floor=info.loc['Q4']
    left,limit,right=(int(floor.min_h),int(floor.cap_h),int(floor.h_at_min_errors))
    improve=int(floor.min_h_improve)
    minimum=int(floor.oracle_errors)
    constrained=int(floor.constrained_errors)
    scores=[int(q[q.h<=v].errors.min()) for v in (improve,limit,right)]
    assert scores[0]<raw and scores[1:]==[constrained,minimum]
    xmin,xmax=left-4,right+9
    b.set(xlim=(xmin,xmax),ylim=(minimum-5,q.errors.max()+5),xlabel='Allowed losses of correct answers',ylabel='Minimum errors')
    b.xaxis.set_major_locator(MultipleLocator(5));b.yaxis.set_major_locator(MultipleLocator(10))
    b.axvspan(xmin,left,facecolor='#e4eaee')
    b.axhline(raw,color='#666D75',linestyle=(0,(4,2.5)),lw=.9)
    b.axvline(limit,color=orange,lw=1.05,ls=(0,(3,1.8)))
    b.step(np.r_[q.h,xmax],np.r_[q.errors,q.errors.iloc[-1]],where='post',color=ink,lw=1.45)
    b.scatter([improve,limit,right],scores,color=[teal,orange,teal],s=15,zorder=4)
    b.text(xmax-1,raw+1.6,f'June raw model ({raw})',fontsize=7.3,color='#545D65',ha='right',bbox=dict(facecolor='white',edgecolor='none',pad=.3))
    b.text(limit+1,q.errors.max(),f'Limit {limit}',ha='left',color=orange,fontsize=7.5)
    b.text(left-2,q.errors.max()-10,'Infeasible',rotation=90,ha='center',va='center',fontsize=7.2,color=ink)
    b.annotate(str(constrained),(limit,constrained),xytext=(-9,13),ha='center',textcoords='offset points',fontsize=7.5,
               arrowprops=dict(arrowstyle='-',lw=.6,color=orange),color=orange)
    b.annotate(str(minimum),(right,minimum),xytext=(13,-8),textcoords='offset points',fontsize=7.5,
               arrowprops=dict(arrowstyle='-',lw=.6,color=teal),color=teal)
    fig.savefig(dest/'resolution.pdf',metadata={'CreationDate':None})
    fig.savefig(dest/'resolution.png',dpi=220)
    plt.close(fig)

def export(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    rd=lambda f:pd.read_csv(src/(f+'.csv'))
    et=rd('fitted').query("cohort=='August' and decoder=='ET'").set_index('channel')
    info=rd('floors').query("cohort=='August'").set_index('channel')
    raw=rd('fitted').query("cohort=='August' and decoder=='historical'").errors.item()
    plot(et,info,rd('pareto'),raw,dest)
    print('Generated resolution figure in',str(dest))

if __name__=='__main__':export(root/'results',root.parent.parent/'paper')
