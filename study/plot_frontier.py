"""Generate the knitting feasibility figure and compact offline data from aggregate CSV files."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator, PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'study' / 'results'
WEB = ROOT / 'web' if (ROOT / 'web' / 'team.html').exists() else ROOT
LAWS = ('plan', 'August', 'new_lots')
CAPS = (.25, .50, .75, 1.)
WIDTHS = (0., .01, .02, .05)


def read(name):
    with (OUT/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def payload():
    records = read('frontier_floors.csv')
    floors = {(r['law'], float(r['cap'])): float(r['minimum_worst_harm'])
              for r in records}
    marginal = {float(r['width']): float(r['harm_floor'])
                for r in read('robust_family_knit.csv')
                if r['law']=='July_smoothed' and r['mode']=='harm'
                and float(r['cap'])==1 and r['references']=='G1+L0+P0'}
    pure = {r['law']:float(r['full_pure_floor']) for r in records
            if r['law'] in LAWS and float(r['cap'])==1}
    full = {k:[floors[k,b] for b in CAPS] for k in LAWS}
    bands = [marginal[w] for w in WIDTHS]
    assert all(v==sorted(v, reverse=True) and v[-1]<=pure[k]+1e-8 for k,v in full.items())
    assert bands==sorted(bands) and bands[0]>=full['plan'][-1]-1e-8
    for v in [*full.values(),bands,list(pure.values())]:
        assert all(0<=z<=1 for z in v)
    return dict(caps=CAPS, floors=full, pure=pure, widths=WIDTHS, robust=bands)


def draw(data):
    ink,teal,ochre = '#19384a','#007765','#a44b12'
    plt.rcParams.update({'font.size':8.2, 'font.family':'DejaVu Sans',
        'axes.spines.right':False,'axes.spines.top':False, 'pdf.fonttype':42,
        'axes.edgecolor':ink, 'axes.labelcolor':ink, 'axes.linewidth':.65,
        'xtick.color':ink, 'ytick.color':ink, 'text.color':ink,
        'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':9})
    fig,(a,b)=plt.subplots(1,2,figsize=(6.35,2.7),gridspec_kw={'width_ratios':[1.10,1]})
    fig.subplots_adjust(left=.095, right=.985, bottom=.197, top=.770, wspace=.52)
    # The full-cap optima of two laws nearly coincide. An open square and
    # a smaller filled circle keep the markers distinguishable in print.
    for law,name,colour,marker,style,size in [
        ('plan','July fit',ink,'s','-',6.0),
        ('August','August',teal,'^','--',5.0),
        ('new_lots','New lots',ochre,'o','-.',3.3)]:
        a.plot(CAPS,data['floors'][law],label=name,color=colour,marker=marker,
               ms=size,mfc='white' if law=='plan' else colour,mew=.95,
               linestyle=style,lw=1.15,clip_on=False,zorder=3)
    a.set_yscale('log')
    a.set(xlim=(.217,1.035),ylim=(.015,.264),xticks=CAPS,xticklabels=['0.25','0.50','0.75','1.00'],
          xlabel='Candidate budget cap',ylabel='Minimum worst harm')
    a.yaxis.set_major_locator(FixedLocator([.02,.03,.05,.1,.15,.25]))
    a.yaxis.set_minor_locator(NullLocator())
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    a.grid(axis='y',color='#d9e2e3',lw=.5)
    a.axhline(.02,lw=1.2,color='#30393c',linestyle=(0,(1,1.9)))
    a.legend(loc='lower center',bbox_to_anchor=(.50,1.025),frameon=False,ncol=3,
             fontsize=7.15,handlelength=1.8,borderaxespad=.12,handletextpad=.4,columnspacing=.8)
    a.set_title('A   Known joint distribution',y=1.155,pad=3.5)
    vals=[data['floors']['plan'][-1],*data['robust']]
    ys=list(reversed(range(len(vals))))
    b.set(xlim=(0,.124),ylim=(-.53,4.55),xticks=[0,.02,.04,.06,.08,.10,.12],
          xlabel='Minimum worst harm',yticks=ys,
          yticklabels=['Joint fit','Exact','±1 pp','±2 pp','±5 pp'])
    b.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    b.grid(axis='x',color='#d9e2e3',lw=.5)
    b.set_axisbelow(True)
    for i,(y,v) in enumerate(zip(ys,vals)):
        colour=[ink,teal,ochre][min(i,2)]
        b.plot([0,v],[y,y],color=colour,lw=1.35)
        b.plot([v],[y],marker='s' if not i else 'o',ms=4.4,mew=.95,
               mfc='white' if i>1 or i==0 else colour,color=colour)
        b.annotate(f'{v:.2%}',(v,y),xytext=(5,0),textcoords='offset points',
                   va='center',ha='left',fontsize=7.8,color=ink)
    b.axvline(.02,lw=1.2,color='#30393c',linestyle=(0,(1,1.9)))
    b.set_title('B   July at full budget',y=1.155,pad=3.5)
    b.text(0,1.067,'Joint fit versus marginal bands',fontsize=7.7,transform=b.transAxes)
    for ax in (a,b):
        ax.tick_params(length=2.3,pad=3,labelsize=7.65)
    b.tick_params(axis='y',length=0)
    folder=ROOT/'paper'
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/'frontier.pdf',metadata={'CreationDate':None})
    plt.close(fig)


def main():
    data=payload()
    draw(data)
    text=json.dumps(data,allow_nan=False,separators=(',',':'))
    (WEB/'frontier-data.js').write_text('window.TEX_FRONTIER='+text+';\n',encoding='utf-8')


if __name__=='__main__':
    main()
