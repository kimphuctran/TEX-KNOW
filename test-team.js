'use strict';
const assert = require('node:assert/strict');
global.window={};
require('./team-data.js');
for(const [tree,first,errors] of [[window.TEX_TEAM,1,430],[window.TEX_REPAIRED,2,403]]) {
  const {nodes,audit,summary}=tree;
  assert.equal(nodes[0].action,first);
  assert.equal(summary.errors,errors);
  const seen=new Set();
  for(let n=0;n<81;n++) {
    const row=Array.from({length:4},(_,j)=>Math.floor(n/3**j)%3);
    const s=[-1,-1,-1,-1];
    let i=0;
    for(let depth=0;depth<=4;depth++) {
      const t=nodes[i];
      seen.add(i);
      assert.deepEqual(t.s,s);
      assert.equal(t.priority,depth%2);
      const x=t.proposals[t.priority],y=t.proposals[1-t.priority];
      assert.equal(t.action,x<0?y:x);
      assert.equal(t.label,t.posterior.indexOf(Math.max(...t.posterior)));
      const scores=t.scores.filter((v,j)=>v!==null&&j!==t.action+1);
      if(scores.length)assert(Math.abs(t.margin-Math.min(...scores)+t.scores[t.action+1])<1e-10);
      if(t.action<0)break;
      assert(depth<4);
      assert.equal(s[t.action],-1);
      s[t.action]=row[t.action];
      i=t.children[s[t.action]];
    }
  }
  assert.equal(seen.size,nodes.length);
  for(const a of audit){
    assert.equal(a.eligible,a.upper_gap<0&&a.upper_harm/a.n<=.02);
    assert(Math.abs(a.gap-summary.J+summary.ref_J)<1e-10);
  }
  console.log(nodes.length,'nodes checked for all 81 possible tuples');
}
