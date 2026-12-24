/* Teaching model. All probabilities and costs are synthetic. */
const hypotheses = ['Fibre damage', 'Weave distortion', 'Weak interface']
const trials = [
  ['Yarn strength', 2, [.93,.08,.08]],
  ['Weave imaging', 2, [.08,.89,.12]],
  ['Conditioned coupon', 3, [.12,.18,.95]],
  ['Dry coupon', 1, [.62,.58,.55]]
]
const prior = [.4,.35,.25]
const sum = a => a.reduce((x,y)=>x+y,0)
const risk = p => 1-Math.max(...p)
function predict(p,i){
  return sum(p.map((x,j)=>x*trials[i][2][j]))
}
function update(p,i,signal){
  const w=p.map((x,j)=>x*(signal?trials[i][2][j]:1-trials[i][2][j]))
  return w.map(x=>x/sum(w))
}
function plan(p,budget,penalty,used=[]){
  return trials.map(([name,cost],i)=>{
    const q=predict(p,i)
    const gain=risk(p)-q*risk(update(p,i,true))-(1-q)*risk(update(p,i,false))
    const net=gain-penalty*cost
    const reason=used.includes(i)?'Already used':cost>budget?'Over budget':net<=1e-10?'No net gain':'Eligible'
    return {i,name,cost,q,gain,net,reason}
  }).sort((a,b)=>b.net-a.net)
}
function best(rows){return rows.find(r=>r.reason==='Eligible')}
function replay(history){
  let p=prior,spent=0,brier=0
  const used=[]
  for(const {i,signal} of history){
    if(used.includes(i)||!trials[i]||typeof signal!=='boolean') throw Error('Invalid trial')
    brier+=(predict(p,i)-Number(signal))**2
    p=update(p,i,signal)
    spent+=trials[i][1]
    used.push(i)
  }
  return {p,spent,used,brier:used.length?brier/used.length:null}
}
if(typeof module!=='undefined') module.exports={prior,trials,plan,best,predict,update,replay,risk}
