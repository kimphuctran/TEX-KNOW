"""Fixed-sample operating characteristics from the aggregate audit cutoffs.

Run python study/operating.py after audit_joint.py. All probabilities use
integer counts of subsets without replacement. The CSV retains the exact
numerator and denominator. In the replication tree, save the PDF under paper/.
In a standalone directory, place the PDF next to this script.
"""
from csv import DictReader, DictWriter
from fractions import Fraction
from math import ceil, comb, isclose
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
PAPER = HERE.parent / 'paper' if HERE.name == 'study' else HERE
FRACTIONS = (Fraction(1,10),Fraction(1,4),Fraction(1,2))
REFS = ('L0','P0')


def passing_subsets(h, b, w, q, a, t):
    """Count subsets with X_h <= a and X_h - X_b <= t.

    Here z counts neutral records (both rules wrong). Conditional on z,
    the signed statistic is 2*x + z - q, with x sampled harms.
    """
    total = 0
    for z in range(max(0,q-h-b),min(q,w)+1):
        lo = max(0,q-z-b)
        hi = min(h,q-z,a,(q+t-z)//2)
        total += comb(w,z)*sum(comb(h,x)*comb(b,q-z-x) for x in range(lo,hi+1))
    return total


def calculate():
    with (RESULTS/'audit_joint_fixed.csv').open(newline='',encoding='utf-8') as f:
        source = list(DictReader(f))
    rows = []
    for ref in REFS:
        plans = sorted((r for r in source if r['reference']==ref),key=lambda r:int(r['q']))
        assert len(plans) == len(FRACTIONS)
        for frac,plan in zip(FRACTIONS,plans):
            n,M,q,K,c,h0,b0,a,t = (int(plan[k]) for k in (
                'N','M','q','harm_null_min','gap_null_min','true_h','true_b',
                'critical_harm','critical_score'))
            w = M-h0-b0
            assert w == {'L0':10,'P0':5}[ref] and n==4300 and q==ceil(frac*M)
            alpha = Fraction(plan['alpha'])
            # Full-log requirements are h<K and 2h-(M-w)<c.
            price_limit = (M-w+c+1)//2
            limit = min(K,price_limit)
            den = comb(M,q)
            previous = den
            for h in range(M-w+1):
                b = M-w-h
                num = passing_subsets(h,b,w,q,a,t)
                p = Fraction(num,den)
                assert 0<=num<=previous
                previous = num
                compliant = h<K and h-b<c
                assert compliant == (h<limit)
                if not compliant:
                    assert p<=alpha
                if h==h0:
                    assert isclose(float(p),float(plan['prob_joint']),rel_tol=0,abs_tol=1e-14)
                rows.append(dict(reference=ref,N=n,M=M,nominal_percent=int(frac*100),
                                 q=q,critical_harm=a,critical_score=t,observed_h=h0,
                                 h=h,b=b,both_wrong=w,first_harm_violation=K,
                                 first_loss_violation=price_limit,first_violation=limit,
                                 compliant=compliant,subsets_passing=num,
                                 subsets_total=den,pass_probability=float(p)))
    return rows


def draw(rows):
    plt.rcParams.update({'font.size':8.3, 'font.family':'DejaVu Sans',
                         'font.weight':'normal','axes.labelweight':'normal',
                         'axes.titleweight':'normal','pdf.fonttype':42,
                         'axes.spines.top':False, 'axes.spines.right':False,
                         'axes.linewidth':.6,'xtick.major.size':2.8,
                         'ytick.major.size':2.8,'xtick.major.width':.6,
                         'ytick.major.width':.6,'xtick.labelsize':7.8,
                         'ytick.labelsize':7.8, 'axes.edgecolor':'#536772',
                         'axes.labelcolor':'#163342','text.color':'#163342',
                         'xtick.color':'#314b57','ytick.color':'#314b57'})
    styles = [(10,'#b44b12','-'),(25,'#007669',(0,(4,2))),
              (50,'#2d4d8c',(0,(1.8,1.4)))]
    shade = '#f6e8df'
    grey = '#586771'
    fig,axes = plt.subplots(1,2,figsize=(7,3.16),sharey=True)
    fig.subplots_adjust(left=.101,right=.982,top=.886,bottom=.29,wspace=.115)
    titles = ('A   Replay $L_0$','B   All acquired messages $P_0$')
    for ax,ref,title in zip(axes,REFS,titles):
        subset = [r for r in rows if r['reference']==ref]
        M = subset[0]['M']
        w = subset[0]['both_wrong']
        h0 = subset[0]['observed_h']
        limit = subset[0]['first_violation']
        # Show the transition and the start of the right tail. CSV covers all h.
        end = min(M-w,120 if ref=='L0' else 70)
        ax.set_title(title,loc='left',pad=6,fontsize=9)
        ax.set_title(f'$M={M}$',loc='right',pad=6,fontsize=8.5,color=grey)
        ax.axvspan(limit,end,color=shade,lw=0,zorder=0)
        ax.axvline(limit,color='#b67349',lw=.72,zorder=2)
        ax.axvline(h0,color=grey,ls=(0,(3,2)),lw=.78,zorder=2)
        ax.set_xticks(range(0,end+1,20 if ref=='L0' else 10))
        ax.set(xlim=(0,end),ylim=(-.02,1.045),yticks=[0,.2,.4,.6,.8,1.0])
        ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        ax.grid(axis='y',color='#c7d3d8',lw=.45,zorder=1)
        for pct,color,dash in styles:
            points = [r for r in subset if r['nominal_percent']==pct]
            ax.plot([r['h'] for r in points],[r['pass_probability'] for r in points],
                    lw=1.5,color=color,ls=dash,zorder=3)
        ax.annotate(f'$h={h0}$',(h0,.12),xytext=(-4,0),textcoords='offset points',
                    ha='right',va='center',color=grey,fontsize=7.8)
        ax.annotate(fr'$h\geq {limit}$',(limit,.88),xytext=(5,0),textcoords='offset points',
                    ha='left',va='center',color='#8e4725',fontsize=8.1)
    axes[0].set_ylabel('Probability of clearance')
    fig.text(.543,.157,'Lost correct decisions in the full log, $h$',ha='center',fontsize=8.7)
    handles = [Line2D([],[],color=color,ls=dash,lw=1.5,label=f'{pct}%')
               for pct,color,dash in styles]
    handles += [Line2D([],[],color=grey,lw=.8,ls=(0,(3,2)),label='Observed count'),
                Patch(facecolor=shade,edgecolor='#b67349',linewidth=.6,label='Fails at census')]
    fig.legend(handles=handles,ncol=5,loc='lower center',bbox_to_anchor=(.515,.004),
               frameon=False,handlelength=2.3,columnspacing=1.8,fontsize=8.3)
    PAPER.mkdir(exist_ok=True)
    fig.savefig(PAPER/'operating.pdf',metadata={'CreationDate':None})
    plt.close(fig)


if __name__ == '__main__':
    data = calculate()
    with (RESULTS/'operating.csv').open('w',newline='',encoding='utf-8') as f:
        writer=DictWriter(f, fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    draw(data)
