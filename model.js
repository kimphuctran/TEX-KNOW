/* TEX-KNOW. Synthetic likelihoods. No external dependencies. */
'use strict'
const TK=(()=>{
const models=[
{"id":"textile","prior":[0.25,0.30,0.45],"cost":[2,2,3,1],"L":[[0.93,0.08,0.08],[0.08,0.89,0.12],[0.12,0.18,0.95],[0.62,0.58,0.55]]},
{"id":"battery","prior":[0.33,0.44,0.23],"cost":[2,3,2,1],"L":[[0.86,0.15,0.08],[0.12,0.96,0.20],[0.20,0.09,0.81],[0.51,0.45,0.35]]},
{"id":"factory","prior":[0.42,0.36,0.22],"cost":[3,1,2,2],"L":[[0.95,0.07,0.12],[0.25,0.81,0.18],[0.18,0.15,0.87],[0.72,0.12,0.34]]},
{"id":"education","prior":[0.48,0.27,0.25],"cost":[1,2,2,3],"L":[[0.70,0.28,0.19],[0.20,0.85,0.13],[0.06,0.25,0.91],[0.93,0.14,0.15]]},
{"id":"water","prior":[0.27,0.32,0.41],"cost":[2,2,3,1],"L":[[0.87,0.12,0.18],[0.13,0.92,0.07],[0.06,0.12,0.94],[0.67,0.58,0.39]]}
]
const sum=a=>a.reduce((x,y)=>x+y,0)
const risk=p=>1-Math.max(...p)
const prior=[.4,.35,.25]
const trials=['Yarn strength','Weave imaging','Conditioned coupon','Dry coupon'].map((s,i)=>[s,models[0].cost[i],models[0].L[i]])
function engine(m=models[0],initial=prior){
 const predict=(p,i)=>sum(p.map((x,j)=>x*m.L[i][j]))
 function update(p,i,signal){
   const w=p.map((x,j)=>x*(signal?m.L[i][j]:1-m.L[i][j]))
   return w.map(x=>x/sum(w))
 }
 function plan(p,b,price,used=[]){
   return m.cost.map((cost,i)=>{
     const q=predict(p,i)
     const gain=risk(p)-q*risk(update(p,i,true))-(1-q)*risk(update(p,i,false))
     const net=gain-price*cost
     const reason=used.includes(i)?'Already used':cost>b?'Over budget':net<=1e-10?'No net gain':'Eligible'
     return {i,name:m===models[0]?trials[i][0]:m.id+' '+(i+1),cost,q,gain,net,reason}
   }).sort((a,b)=>Math.abs(a.net-b.net)<1e-13?a.i-b.i:b.net-a.net)
 }
 function replay(history,budget=Infinity){
   let p=initial,spent=0,brier=0
   const used=[]
   for(const {i,signal} of history){
     if(!Number.isInteger(i)||used.includes(i)||!m.cost[i]||typeof signal!=='boolean'||spent+m.cost[i]>budget)throw Error('Invalid trial')
     brier+=(predict(p,i)-Number(signal))**2
     p=update(p,i,signal);spent+=m.cost[i];used.push(i)
   }
   return {p,spent,used,brier:used.length?brier/used.length:null}
 }
 function solve(p,b,price,used=[],mode='dp'){
   const memo=new Map()
   let actions=[]
   function visit(p,b,key){
     if(memo.has(key))return memo.get(key)
     const leaf={i:-1,label:p.indexOf(Math.max(...p)),error:risk(p),cost:0,J:risk(p)}
     const rows=plan(p,b,price,[...key].map((x,i)=>x==='.'?-1:i))
     let win=leaf, candidates=[]
     for(const r of rows.sort((a,b)=>a.i-b.i)){
       const {i,q,cost}=r
       if(cost>b||key[i]!=='.')continue
       const [yes,no]=[true,false].map(t=>visit(update(p,i,t),b-cost,key.slice(0,i)+(t?'+':'-')+key.slice(i+1)))
       const c=cost+q*yes.cost+(1-q)*no.cost
       const e=q*yes.error+(1-q)*no.error
       const a={i,q,yes,no,cost:c,error:e,J:e+c*price,net:r.net}
       candidates.push(a)
       if(mode==='dp'?a.J<win.J-1e-13:r.net>1e-10&&(win.i<0||r.net>win.net+1e-13))win=a
     }
     memo.set(key,win)
     if(key===k) actions=candidates
     return win
   }
   const k=m.cost.map((_,i)=>used.includes(i)?'x':'.').join('')
   const root=visit(p,b,k)
   return {root,actions}
 }
 return {predict,update,replay,plan,solve}
}
return {engine,models,prior,risk,trials,best:rows=>rows.find(r=>r.reason==='Eligible'),...engine()}
})()
if(typeof module!=='undefined')module.exports=TK
