"""Draw the process, evidence and access paths from the knitting ontology."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from ontology import read_graph, TK

g=read_graph()
plt.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans'})
paper=Path(__file__).resolve().parents[1]/'paper'
paper.mkdir(exist_ok=True)
fig=plt.figure(figsize=(7.1,2.25))
ax=fig.add_axes((0,0,1,1))
ax.set(xlim=(0,510),ylim=(0,162))
ax.axis('off')
x=[49,186,324,461]
ink='#153948'; blue='#345876'; teal='#06675F'; red='#8A461C'
def box(i,y,text,style):
    c,b={'d':(ink,'#EAF1F5'),'f':(blue,'#EEF0FA'),'p':(teal,'#E3F3F0'),'r':(red,'#FCF0E4')}[style]
    ax.add_patch(FancyBboxPatch((x[i]-44,y-14),88,28,boxstyle='round,pad=0.1,rounding_size=3',lw=.8,edgecolor=c,facecolor=b))
    ax.text(x[i],y,text,ha='center',va='center',fontsize=8.7,color=c,weight='medium',linespacing=1.05)
def link(left,right,pred,i,j,y,label,color=ink):
    assert (left,pred,right) in g
    dx=1 if i<j else -1
    arrow((x[i]+44*dx,y-4),(x[j]-44*dx,y-4),color)
    ax.text((x[i]+x[j])/2,y+5,label,color=color,va='center',ha='center',fontsize=7.65)
def arrow(a,b,c):
    ax.add_patch(FancyArrowPatch(a,b,color=c,lw=.85,mutation_scale=9,arrowstyle='-|>',shrinkA=1,shrinkB=1))
def down(i,l,r,pred,text):
    assert (l,pred,r) in g
    arrow((x[i],126),(x[i],97),ink)
    ax.text(x[i]+6,111,text,va='center',fontsize=7.9,color=ink)
for z,row in [(140,[('Knitting','d'),('Yarn\nspecification','d'),('Yarn count,\ncomposition','f'),('Yarn panel','p')]),(82,[('Knitted fabric','d'),('Mass per\nunit area','d'),('Recorded GSM','f'),('Predicted\nGSM band','p')]),(21,[('Construction\npanel','p'),('Access rule','r'),('Yarn panel','p'),('Agent B','d')])]:
    for i,(name,typ) in enumerate(row):box(i,z,name,typ)
link(TK.Knitting,TK.Material,TK.usesMaterial,0,1,140,'uses')
link(TK.field_yarn,TK.Material,TK.describes,2,1,140,'describes')
link(TK.Yarn,TK.field_yarn,TK.usesField,3,2,140,'uses')
assert (TK.field_composition,TK.describes,TK.Material) in g and (TK.Yarn,TK.usesField,TK.field_composition) in g
down(0,TK.Knitting,TK.Fabric,TK.produces,'produces')
down(3,TK.Yarn,TK.GSMEstimate,TK.emits,'emits')
link(TK.Fabric,TK.ArealWeight,TK.hasSpecification,0,1,82,'specifies')
link(TK.GSM,TK.ArealWeight,TK.describes,2,1,82,'describes')
link(TK.GSMEstimate,TK.GSM,TK.estimates,3,2,82,'estimates')
ax.plot([4,506],[51,51],lw=.72,color='#BFCFD3',dashes=[3,3])
link(TK.C_before_Y,TK.Construction,TK.beforePanel,1,0,21,'before',red)
link(TK.C_before_Y,TK.Yarn,TK.afterPanel,1,2,21,'after',red)
link(TK.Yarn,TK.B,TK.ownedBy,2,3,21,'owner')
fig.savefig(paper/'ontology.pdf',metadata={'CreationDate':None})
