'use strict';
// Run with Node from the directory containing the browser assets.
const assert = require('node:assert/strict');
global.window = {};
require('./team-data.js');
require('./ontology-data.js');
const {panels,cap,price,scenarios,tau,checks} = window.TEX_ONTOLOGY;
const close = (x,y) => assert.ok(Math.abs(x-y)<1e-10);
assert.deepEqual(panels.map(p => p.owner),['A','A','B','B']);
assert.deepEqual(panels.map(p => p.requires),[[],[],[1],[]]);
assert.deepEqual(panels.flatMap(p => p.fields),['brand','machine','construction','yarn','composition','stitch']);
assert.ok(panels.every(p => p.cost === .25 && p.label && p.concept));
const base = [window.TEX_TEAM,window.TEX_REPAIRED];
const ordered = [scenarios.ordered.team,scenarios.ordered.repair];
const labels = new Map();
for (const pair of [base,ordered]) {
  const restricted = pair === ordered;
  for (const {nodes,summary,audit} of pair) {
    close(summary.J,summary.errors/summary.n+price*summary.spend);
    close(summary.ref_J,summary.ref_errors/summary.n+price*summary.ref_spend);
    close(summary.ref_J,pair[0].summary.ref_J);
    const visited = new Set();
    const predictions = [];
    for (let x=0;x<81;x++) {
      const row = panels.map((_,j) => Math.floor(x/3**j)%3);
      let i=0, spend=0;
      const s=panels.map(() => -1);
      while (true) {
        const node=nodes[i];
        visited.add(i);
        assert.deepEqual(s,node.s);
        panels.forEach((p,j) => {
          const feasible = s[j]<0 && spend+p.cost<=cap &&
            (!restricted || p.requires.every(h => s[h]>=0));
          assert.equal(feasible,Number.isFinite(node.scores[j+1]));
          if (!feasible) assert.equal(node.scores[j+1],null);
        });
        node.proposals.forEach((j,g) => {
          if (j>=0) assert.equal(panels[j].owner,['A','B'][g]);
          assert.ok(Number.isFinite(node.scores[j+1]));
        });
        const first=node.proposals[node.priority], other=node.proposals[1-node.priority];
        const a=node.action;
        assert.equal(a,first<0 ? other : first);
        const alt=node.scores.filter((v,j) => v!==null && j!==a+1);
        if (alt.length) close(node.margin,Math.min(...alt)-node.scores[a+1]);
        if (a<0) { predictions.push(node.label); break; }
        assert.equal(s[a],-1);
        s[a]=row[a];
        spend+=panels[a].cost;
        assert.ok(spend<=cap);
        i=node.children[row[a]];
      }
    }
    assert.equal(visited.size,nodes.length);
    if (pair[1].nodes === nodes) labels.set(pair,predictions);
    for (const a of audit) {
      close(a.gap,summary.J-summary.ref_J);
      assert.equal(a.eligible,a.upper_gap<0 && a.upper_harm/a.n<=tau);
    }
    console.log(restricted ? 'Ordered' : 'Base', nodes.length, 'nodes, 81 tuples and',audit.length,'audit plans checked');
  }
}

assert.deepEqual(labels.get(base),labels.get(ordered));
assert.equal(checks.comparison.label_changes,0);
const before=base[1].summary, after=ordered[1].summary;
close((after.spend-before.spend)*before.n/panels[0].cost,checks.comparison.extra_panel);
close(after.J-before.J,checks.comparison.delta_J);
