'use strict'
const {plan,best,update,risk,prior}=require('./origin/model')
const assert=require('node:assert/strict')
function evaluate(p,b,l,greedy,u=[]){
 const rows=plan(p,b,l,u),one=best(rows)
 const feasible=rows.filter(r=>!u.includes(r.i)&&r.cost<=b)
 const tests=greedy?(one?[one]:[]):feasible
 const scores=[{tree:'stop',J:risk(p),error:risk(p),cost:0}]
 for(const {i,q,cost,name} of tests){
   const [y,n]=[true,false].map(t=>evaluate(update(p,i,t),b-cost,l,greedy,[...u,i]))
   const expense=cost+q*y.cost+(1-q)*n.cost
   const error=q*y.error+(1-q)*n.error
   scores.push({tree:name+'('+y.tree+','+n.tree+')',cost:expense,error,J:error+l*expense})
 }
 if(!u.length) console.log({p,b,l,greedy,scores})
 return greedy?scores.at(-1):scores.sort((a,b)=>a.J-b.J)[0]
}
for(const [p,b,l,g,d] of [[[.25,.3,.45],4,.01,.35650,.18796],[prior,6,.03,.23382,.23382]]){
 assert.ok(Math.abs(evaluate(p,b,l,true).J-g)<1e-12)
 assert.ok(Math.abs(evaluate(p,b,l,false).J-d)<1e-12)
}
