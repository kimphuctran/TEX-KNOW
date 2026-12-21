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
