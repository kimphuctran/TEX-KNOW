const assert=require('node:assert/strict')
const {prior,trials,plan,best,predict,update,replay,risk}=require('./model')
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-10)
near(predict(prior,0),.42)
near(update(prior,0,true)[0],.372/.42)
near(replay([{i:0,signal:true}]).brier,.58**2)
assert.equal(best(plan(prior,6,.03)).i,0)
assert.equal(best(plan(prior,0,0)),undefined)
assert.equal(best(plan(prior,6,1)),undefined)
assert.throws(()=>replay([{i:0,signal:true},{i:0,signal:false}]))
let count=0
function visit(history){
  count++
  const {p,used,spent}=replay(history)
  near(p.reduce((a,b)=>a+b),1)
  const rows=plan(p,6-spent,.03,used)
  for(const r of rows){
    assert.ok(r.gain>=-1e-10&&r.gain<=risk(p)+1e-10)
    if(r.reason==='Eligible')assert.ok(!used.includes(r.i)&&spent+r.cost<=6&&r.net>0)
    if(!used.includes(r.i)) for(const signal of [true,false])visit([...history,{i:r.i,signal}])
  }
}
visit([])
console.log(count,'distinct histories checked')
const {engine,models}=require('./model')
let count2=0
for(const m of models){
  const e=engine(m,m.prior)
  for(const B of [0,1,2,3,4,5,6,7,8])for(const l of [0,.01,.03,.05,.1]){
    let v=e.solve(m.prior,B,l).root,g=e.solve(m.prior,B,l,[],'greedy').root
    assert.ok(v.J<=g.J+1e-12 && g.J<=risk(m.prior)+1e-12)
    function check(t,h=[]){
      const s=e.replay(h,B)
      if(t.i===-1){near(t.J,risk(s.p));return}
      near(e.predict(s.p,t.i),t.q)
      near(t.J,t.q*t.yes.J+(1-t.q)*t.no.J+l*m.cost[t.i])
      for(const signal of [true,false]) check(signal?t.yes:t.no,[...h,{i:t.i,signal}])
    }
    check(v); check(g); count2++
  }
}
let ex=engine(models[0],models[0].prior)
near(ex.solve(models[0].prior,4,.01).root.J,.18796)
near(ex.solve(models[0].prior,4,.01,[],'greedy').root.J,.3565)
near(ex.solve(prior,6,.03).root.J,.23382)
assert.throws(()=>ex.replay([{i:0,signal:true}],1))
console.log(count2,'policy pairs checked')
