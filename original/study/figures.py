from geometry import *
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.cm import ScalarMappable
import matplotlib.tri as tri
os.chdir(Path(__file__).resolve().parent)
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.top':False,'axes.labelcolor':'#22424c','pdf.fonttype':42})
ink='#193e49';green='#007567';gold='#be591f'
def save(fig,name):
    fig.savefig('../paper/'+name+'.pdf',bbox_inches='tight',pad_inches=.05)
    plt.close(fig)
regions=json.load(open('results/regions.json'))
fig,(a,b)=plt.subplots(1,2,figsize=(8,3.38),gridspec_kw={'width_ratios':[1.05,1]},layout='constrained')
xy=lambda v: (float(v[1]+v[2]/2),float(v[2])*.8660254)
cmap=LinearSegmentedColormap.from_list('regret',['#e4f1ef','#75c7b9','#157d79','#114157','#d06428'])
norm=Normalize(0,.185)
ts=np.linspace(0,.1818,255)
curve=np.zeros_like(ts)
for r in regions:
    V=[tuple(map(F,v)) for v in r['poly']]
    g=tuple(map(F,r['regret']))
    coords=np.array([xy(v) for v in V])
    x,y=coords.T
    z=[float(dot(v,g)) for v in V]
    # Avoid degenerate triangulation for tiny tolerance slivers.
    if float(area(V))>1e-8:
        T=[[0,i,i+1] for i in range(1,len(V)-1)]
        a.tricontourf(tri.Triangulation(x,y,T),z,levels=np.linspace(-.00001,.185,75),cmap=cmap,norm=norm)
    for i,t in enumerate(ts):
        if max(z)>t:
            curve[i]+=float(area(clip(V,sub(scale(UNIT,F(str(t))),g))))
a.plot([0,1,.5,0],[0,0,.866,0],lw=.85,color=ink)
for x,y,s in [(.5,.91,'Interface'),(.02,-.05,'Fibre'),(.98,-.05,'Weave')]:a.text(x,y,s,ha='center',color=ink)
q=xy((.25,.3,.45))
a.scatter(*q,s=25,ec=ink,fc='white',zorder=8)
a.annotate('Audit prior',q,(.62,.24),arrowprops=dict(arrowstyle='-',color=ink),color=ink,fontsize=8)
a.set_aspect('equal');a.axis('off')
fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=a,orientation='horizontal',fraction=.05,pad=.07,aspect=35,ticks=[0,.05,.10,.15],label='Excess objective')
b.plot(ts,curve*100,color=green,lw=2);b.set_yscale('log');b.set_ylim(.0001,30);b.set_xlim(0,.185)
b.set_xlabel('Threshold t');b.set_ylabel('Simplex area above t (%)')
b.grid(axis='y',color='#d9e3e1')
for x,y in [(0.05,2.783984),(.10,1.035459),(.15,.1592845)]:
    b.scatter(x,y,c=gold,s=16,zorder=6)
    b.annotate(f'{y:.2f}%',(x,y),(-12,-17),textcoords='offset points',color=ink,fontsize=8)
save(fig,'prior')
fig,(a,b)=plt.subplots(1,2,figsize=(8.1,2.7),layout='constrained')
x=np.linspace(0,.135,501)
a.plot(x,np.minimum(.55,.15478+3.318*x),color=green,lw=2.2,label='Optimal')
a.plot(x,np.minimum(.55,.1605+3.318*x),color=ink,ls=':',label='Minimax')
for i,(l,h) in enumerate([(0,.0105),(.0105,.1065),(.1065,.135)]):
    z=np.array([l,h]);v=[.3265+3*z,.15478+3.318*z,.55+0*z][i]
    a.plot(z,v,color=gold,ls='--',lw=1.6,label='Greedy' if i==0 else None)
    a.scatter([l],[v[0]],s=14,c=gold,zorder=6)
    if i<2:a.scatter([h],[v[-1]],s=16,ec=gold,fc='white',zorder=7)
a.set(xlabel='Price per credit',ylabel='Objective',xlim=(-.003,.136))
a.legend(fontsize=8,frameon=False,loc='lower right')
D=list(csv.DictReader(open('results/geometry.csv')))
D=sorted([r for r in D if r['price']=='0.01' and r['epsilon']=='1e-10'],key=lambda x:int(x['B']))
b.bar(range(9),[float(r['supremum']) for r in D],color='#9accbf',label='Essential supremum')
b.plot(range(9),[float(r['mean'])*10 for r in D],color=ink,marker='o',ms=3,label='Mean × 10')
b.set(xlabel='Budget at price 0.01',ylabel='Excess objective',xticks=range(9),ylim=(0,.235))
b.legend(frameon=False,fontsize=8,loc='upper left',ncol=2,columnspacing=.8,handlelength=1.2)
save(fig,'price')
