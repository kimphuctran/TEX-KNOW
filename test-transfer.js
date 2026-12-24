'use strict';
// Run with node test-transfer.js. No network calls.
const assert = require('node:assert/strict');
global.window={};
require('./transfer-data.js');
require('./team-data.js');
require('./ontology-data.js');
const near=(x,y)=>assert.ok(Math.abs(x-y)<1e-7,x+' versus '+y);
const rows=window.TEX_TRANSFER;
for (const name of ['August','new_lots']) {
  assert.equal(rows[name].length,6);
  assert.equal(new Set(rows[name].map(r=>r.id)).size,6);
  for (const r of rows[name]) {
    near(r.J,r.error+.1*r.spend);
    near(r.worst,Math.max(r.G1,r.L0,r.P0));
    assert.ok(r.spend>=0&&r.spend<=1);
  }
}
const get=(sample,key)=>rows[sample].find(r=>r.id===key);
near(get('August','pair_00_p05_f000').worst,.02899182);
near(get('new_lots','pair_00_p00_f000').J,.1568104);
near(get('August','penalty_0').J,window.TEX_ONTOLOGY.scenarios.ordered.repair.summary.J);
assert.equal(window.TEX_REPAIRED.nodes[0].action,2);
assert.equal(window.TEX_ONTOLOGY.scenarios.ordered.repair.nodes[0].action,1);
console.log('Verified six textile policies on both August samples and both preview actions.');
