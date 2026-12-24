'use strict';
// Run with node test-reference.js after regenerating the four browser data files.
const assert = require('node:assert/strict');
global.window={};
require('./team-data.js');
require('./ontology-data.js');
require('./reference-data.js');
const {summary:s, paired, simultaneous, overlap} = window.TEX_REFERENCE;
const {tau,price,scenarios} = window.TEX_ONTOLOGY;
const close = (x,y) => assert.ok(Math.abs(x-y)<1e-10);
const get = (a,r) => paired.find(x=>x.candidate===a && x.reference===r);
const u=get('A0','G0'),v=get('A1','G1');
const total = fn => overlap.reduce((n,r)=>n+(fn(r)?r.count:0),0);
assert.equal(total(()=>true),s.records);
assert.equal(total(r=>!r.A_correct),u.errors_A);
assert.equal(s.candidate_change,0);
assert.equal(total(r=>!r.A_correct && r.G0_correct && r.G1_correct),s.in_both);
assert.equal(total(r=>!r.A_correct && !r.G0_correct && r.G1_correct),s.G1_only);
assert.equal(total(r=>!r.A_correct && r.G0_correct && !r.G1_correct),s.G0_only);
assert.equal(total(r=>!r.A_correct && !r.G0_correct && !r.G1_correct),s.in_neither);
assert.equal(total(r=>!r.A_correct && (r.G0_correct||r.G1_correct)),s.reference_union);
assert.equal(v.harm-u.harm,s.G1_only-s.G0_only);
assert.equal(v.harm-u.harm,169);
assert.equal((v.upper_harm-v.harm)-(u.upper_harm-u.harm),37);
for (const [row,trace] of [[u,window.TEX_REPAIRED],[v,scenarios.ordered.repair]]) {
  const audit=trace.audit.find(a=>a.frac===.25);
  for (const k of ['m','q','harm','benefit','sample_harm','sample_benefit','upper_harm','eligible']) {
    assert.equal(row[k],audit[k]);
  }
  close(row.upper_gap,audit.upper_gap);
  assert.equal(row.errors_A,trace.summary.errors);
  assert.equal(row.errors_R,trace.summary.ref_errors);
}
for (const r of [...paired,...simultaneous]) {
  assert.equal(r.n,s.records);
  assert.equal(r.q,Math.ceil(r.m/4));
  assert.equal(r.eligible,r.upper_gap<0 && r.upper_harm/r.n<=tau);
  close(r.upper_gap,(r.upper_harm-r.lower_benefit)/r.n+r.cost_term);
  close(r.gap,(r.harm-r.benefit)/r.n+r.cost_term);
}
for (const key of ['G0','G1']) {
  const a=get('A0',key),b=get('A1',key);
  for (const k of ['harm','m','q','sample_harm','sample_benefit','upper_harm','lower_benefit']) assert.equal(a[k],b[k]);
  close(b.upper_gap-a.upper_gap,price*(b.cost_A-a.cost_A));
}
for (const r of simultaneous) {
  const source=get('A1',r.reference);
  for (const k of ['harm','m','q','sample_harm','sample_benefit']) assert.equal(r[k],source[k]);
  assert.ok(r.upper_harm>=source.upper_harm && r.upper_gap>=source.upper_gap);
}
assert.deepEqual(['G1','L0','P0'].map(k=>get('A1',k).eligible),[false,true,true]);
assert.deepEqual(['G1','L0','P0'].map(k=>simultaneous.find(r=>r.reference===k).eligible),[false,true,false]);
console.log('Reference checks passed across 4,300 rows, 6 paired audits and 3 simultaneous comparisons.');

require('./frontier-data.js');
const {caps,floors,pure,widths,robust} = window.TEX_FRONTIER;
assert.deepEqual(caps,[.25,.5,.75,1]);
assert.deepEqual(widths,[0,.01,.02,.05]);
for (const law of ['plan','August','new_lots']) {
  const values = floors[law];
  assert.equal(values.length,caps.length);
  assert.ok(values.every((x,i)=>x>=0 && x<=1 && (!i || x<=values[i-1])));
  assert.ok(values.at(-1)<=pure[law]);
}
assert.equal(robust.length,widths.length);
assert.ok(robust.every((x,i)=>x<=1 && x>=(i?robust[i-1]:floors.plan.at(-1))));
close(pure.August,79/4300);
close(pure.new_lots,34/1168);
close(floors.plan.at(-1),.02386484919609);
close(robust[0],.06062009016873);
close(robust.at(-1),.09822139416853);
assert.ok(floors.plan.at(-1)>tau && floors.new_lots.at(-1)>tau);
assert.ok(floors.August.at(-2)>tau && floors.August.at(-1)<tau);
console.log('Feasibility checks passed for 3 distributions, 4 budgets and 4 marginal bands.');
