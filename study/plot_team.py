"""Replot conditional action costs and audit power for fixed August plans."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

root=Path(__file__).resolve().parent
out=root.parent/'paper'
out.mkdir(exist_ok=True)
data=root/'results'
x=json.loads((data/'team_trace.json').read_text())
d=pd.read_csv(data/'audit_power_knit.csv')
ink='#19384a';teal='#007765';ochre='#b65316'
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,
 'axes.labelcolor':ink,'text.color':ink,'axes.edgecolor':ink,'xtick.color':ink,'ytick.color':ink,
 'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':10,'pdf.fonttype':42})
fig,(a,b)=plt.subplots(1,2,figsize=(8.45,3.05),layout='constrained',gridspec_kw={'width_ratios':[1.1,1]})
s=np.array(x['nodes'][0]['scores'])
order=[3,4,2,1]
v=s[order]-s[3]
for j,w in enumerate(v):
    c=teal if j==0 else ochre if j==2 else ink
    a.plot([0,w],[j,j],lw=2,c=c)
    a.scatter([w],[j],color=c,s=35,zorder=3)
    a.text(w+.0007,j,f'{s[order[j]]:.5f}',va='center',color=c)
a.set(yticks=np.arange(4),yticklabels=['Yarn (B)','Stitch','Construction (A)','Machine'],ylim=(3.6,-.6),
      xlim=(-.0008,.0217),xticks=[0,.005,.01,.015,.02],xlabel='Extra loss relative to yarn')
a.tick_params(axis='y',length=0);a.grid(axis='x',alpha=.15)
a.set_title('A   First purchase under the learned continuation',pad=23)
for pol,lab,c,shape in [('team','Learned team',ochre,'s'),('repair','Improved team',teal,'o')]:
    p=d[(d.actor==pol)&(d.environment=='August')]
    b.plot(np.arange(4),p.pass_probability,marker=shape,color=c,label=lab,lw=1.6)
b.set(xticks=range(4),xticklabels=['10%','25%','50%','100%'],ylim=(-.05,1.08),
      xlabel='Fraction of disagreements audited',yticks=np.arange(0,1.1,.25))
b.yaxis.set_major_formatter(PercentFormatter(1))
b.grid(axis='y',alpha=.15)
b.legend(loc='lower center',fontsize=8,frameon=False,bbox_to_anchor=(.5,1.005),ncol=2,handlelength=1.2,borderaxespad=.2)
b.set_title('B   Probability of meeting both criteria',pad=23)
fig.savefig(out/'team.pdf',bbox_inches='tight',pad_inches=.05)
