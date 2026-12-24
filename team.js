'use strict';

(() => {
  const el = id => document.getElementById(id);
  const graph = window.TEX_ONTOLOGY;
  const panels = graph?.panels || [];
  const escape = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  const [lo,hi] = graph?.cuts || [140,200];
  const limit = graph?.tau ?? .02;
  const alpha = graph?.alpha ?? .05;
  const labels = ['≤ '+lo, '> '+lo+' to '+hi, '> '+hi];
  const actors = ['A', 'B'];
  const name = i => i < 0 ? 'Stop' : escape(panels[i].label);
  const pct = (x, places = 1) => (100*x).toFixed(places)+'%';
  const signed = x => (x < 0 ? '−' : x > 0 ? '+' : '') + Math.abs(x).toFixed(6);
  const count = v => v.toLocaleString('en-US');
  const base = [window.TEX_TEAM, window.TEX_REPAIRED];
  const ordered = [graph?.scenarios?.ordered?.team, graph?.scenarios?.ordered?.repair];
  let policies = base;
  const policyNames = ['Trained team','Repair'];
  let selected = 0, path = [0], plan = 0, review = '';
  const active = () => policies[selected];
  const current = () => active().nodes[path[path.length-1]];
  const audit = () => active().audit[plan];

  const spent = n => panels.reduce((sum,p,j) => sum + (n.s[j] < 0 ? 0 : p.cost), 0);
  function veto(n,j,restricted) {
    if (n.s[j] >= 0) return 'already open';
    const pending = restricted ? panels[j].requires.filter(i => n.s[i] < 0) : [];
    if (pending.length) return 'requires '+pending.map(name).join(' and ');
    return spent(n) + panels[j].cost > graph.cap + 1e-12 ? 'over budget' : '';
  }

  function validate(data,restricted) {
    if (!data || !Array.isArray(data.nodes) || !data.nodes.length || !data.audit.length) {
      throw new Error('The saved policy is unavailable.');
    }
    const fail = () => { throw new Error('The saved policy failed an internal consistency check.'); };
    for (const [index,n] of data.nodes.entries()) {
      if (!index && n.s.some(x => x !== -1)) fail();
      if (n.s.length !== panels.length || n.scores.length !== panels.length+1 || spent(n) > graph.cap+1e-12) fail();
      panels.forEach((p,j) => {
        if (veto(n,j,restricted) ? n.scores[j+1] !== null : !Number.isFinite(n.scores[j+1])) fail();
      });
      n.proposals.forEach((j,g) => {
        if (j >= 0 && (panels[j].owner !== actors[g] || veto(n,j,restricted))) fail();
      });
      const p = n.proposals[n.priority];
      const winner = p >= 0 ? p : n.proposals[1-n.priority];
      if (winner !== n.action || !Number.isFinite(n.scores[n.action+1])) fail();
      if (n.label !== n.posterior.indexOf(Math.max(...n.posterior))) fail();
      if (n.children.length !== (n.action < 0 ? 0 : 3)) fail();
      if (n.action >= 0 && n.s[n.action] >= 0) fail();
      n.children.forEach((child,k) => {
        if (data.nodes[child].s.some((v,i) => v !== (i === n.action ? k : n.s[i]))) fail();
      });
    }
    for (const a of data.audit) {
      if (a.n !== data.summary.n || a.eligible !== (a.upper_gap < 0 && a.upper_harm / a.n <= limit)) fail();
      if (Math.abs(a.gap-data.summary.J+data.summary.ref_J) > 1e-9) fail();
    }
  }

  function showKnowledge(n) {
    const restricted = policies === ordered;
    el('knowledge').innerHTML = panels.map((p,j) => {
      const observed = n.s[j] >= 0;
      const blocked = !observed && veto(n,j,restricted);
      const status = observed ? labels[n.s[j]]+' g/m²' : blocked ? 'Blocked · '+blocked :
        n.action === j ? 'Requested' : 'Available';
      const cell = (heading,content) => '<td data-heading="'+heading+'">'+content+'</td>';
      return '<tr class="'+(n.action === j ? 'current' : '')+'">'+
        '<th scope="row">Agent '+escape(p.owner)+'</th>'+
        cell('Panel',name(j))+cell('Concept',escape(p.concept))+
        cell('Inputs','<span>'+p.fields.map(f => '<code>'+escape(f)+'</code>').join(' ')+'</span>')+
        cell('Access or prediction','<span class="'+(blocked ? 'warn' : '')+'">'+status+'</span>')+'</tr>';
    }).join('');
    el('dependency').textContent = restricted ?
      'Any construction prediction unlocks yarn. This hypothetical rule reduces feasible histories from '+
      graph.checks.base.histories+' to '+graph.checks.ordered.histories+'. It implies no causal link between panels.' :
      'The base model has no prerequisites. A panel must be unopened, affordable and requested by its owner. Stopping is always allowed.';
  }

  function showActors(n) {
    el('actors').innerHTML = actors.map((a,i) => {
      const first = i === n.priority;
      const bid = n.proposals[i];
      const owned = panels.flatMap((p,j) => p.owner === a ? [j] : []);
      const reasons = owned.flatMap(j => {
        const reason = veto(n,j,policies === ordered);
        return reason ? [name(j)+' · '+reason] : [];
      });
      const note = reasons.length ? reasons.join('<br>') : 'Controls '+owned.map(name).join(' and ');
      return '<div class="actor '+(first ? 'first' : '')+'"><h3>Agent '+a+
        '<span>'+(first ? 'Priority' : 'Second')+'</span></h3><p>'+
        (bid < 0 ? '<b>Pass</b>' : 'Proposes <b>'+name(bid)+'</b>')+
        '</p><div class="small">'+note+'</div></div>';
    }).join('');
  }

  function showScores(n) {
    const alternatives = n.scores.map((value,i) => ({action:i-1, value}))
      .filter(x => x.action !== n.action && x.value !== null)
      .sort((a,b) => a.value-b.value || a.action-b.action);
    const chosen = n.scores[n.action+1];
    const max = Math.max(1e-12,...n.scores.filter(x => x !== null));
    el('scores').innerHTML = n.scores.map((value,i) => {
      const action = i-1;
      const chosen = action === n.action;
      if (value === null) return '<div class="score veto"><span>'+name(action)+
        '</span><span>Veto · '+veto(n,action,policies === ordered)+'</span></div>';
      return '<div class="score '+(chosen ? 'selected' : '')+'"><span class="name">'+name(action)+
        (chosen ? '<span class="badge">Chosen</span>' : '')+
        '</span><span class="track" aria-hidden="true"><i class="fill" style="width:'+
        (100*value/max)+'%"></i></span><span class="amount">'+value.toFixed(6)+'</span></div>';
    }).join('');
    const excluded = el('excluded');
    excluded.hidden = policies !== ordered || path.length !== 1;
    if (!excluded.hidden) {
      const unconstrained = base[selected].nodes[0];
      excluded.innerHTML = panels.flatMap((p,j) => p.requires.length ?
        [name(j)+' would cost '+unconstrained.scores[j+1].toFixed(6)+
          ' in expected loss under the base policy. The prerequisite rules it out here.'] : []).join(' ');
    }
    const margin = el('margin');
    margin.className = 'note';
    if (!alternatives.length) {
      margin.textContent = 'Only stopping is feasible. All four panels are open.';
      return;
    }
    const best = alternatives[0], gap = best.value-chosen;
    const indicator = gap < 0 ? 'The alternative has lower expected loss.' :
      gap > 0 ? 'The chosen action has lower expected loss.' : 'The two choices tie.';
    if (gap < 0) margin.classList.add('warn');
    margin.innerHTML = 'Best alternative − chosen <strong>'+signed(gap)+'</strong><br>'+
      name(best.action)+' versus '+name(n.action)+'. '+indicator;
  }

  function showPath() {
    const n = current(), used = n.s.filter(z => z >= 0).length;
    el('budget').textContent = (graph.cap-spent(n)).toFixed(2)+' of '+graph.cap.toFixed(2)+' left';
    el('meter').innerHTML = panels.map((_,i) => '<i class="'+(i < used ? 'used' : '')+'"></i>').join('');
    el('back').disabled = el('reset').disabled = path.length === 1;
    el('trail').innerHTML = path.slice(0,-1).map(index => {
      const j = active().nodes[index].action;
      return '<li>'+name(j)+'<b>'+labels[n.s[j]]+' g/m²</b></li>';
    }).join('');
    showActors(n);
    const stopped = n.action < 0;
    const first = n.priority;
    const reason = stopped ? 'Both agents pass. The most probable band becomes the prediction.' :
      n.proposals[first] < 0 ? 'Agent '+actors[first]+' passes. Agent '+actors[1-first]+' nominates the panel.' :
      n.proposals[1-first] < 0 ? 'Agent '+actors[first]+' nominates the panel. The other agent passes.' :
      'Both agents nominate a panel. Agent '+actors[first]+' has priority.';
    const title = stopped ? 'Predict '+labels[n.label]+' g/m²' : 'Open '+name(n.action);
    el('decision').innerHTML = '<div class="tag">'+(stopped ? 'Stop' : 'Panel '+(used+1)+' · cost '+panels[n.action].cost.toFixed(2))+
      '</div><h3>'+title+'</h3><p>'+reason+'</p>';
    el('outcomes').innerHTML = stopped ? '' : '<h3>Choose the panel’s prediction</h3>'+
      labels.map((label,j) => '<button type="button" data-outcome="'+j+'">'+label+'<span>g/m²</span></button>').join('');
    el('tip').textContent = stopped ? 'Use Back to try another prediction or Reset to return to the start.' :
      'Each symbol is a model prediction. Select one to reveal the next decision.';
    showScores(n);
    showKnowledge(n);
    el('posterior').innerHTML = n.posterior.map((p,i) =>
      '<div class="prob '+(p === Math.max(...n.posterior) ? 'lead' : '')+
      '"><span>'+labels[i]+' g/m²</span><b>'+pct(p)+'</b></div>').join('');
    el('support').textContent = n.support ?
      count(n.support)+' matching July records. Probabilities include 1% uniform smoothing in the joint model.' :
      'No July records match this path. These probabilities come entirely from the uniform smoothing model.';
  }

  function showPlan() {
    const a = audit();
    const rate = a.upper_harm / a.n;
    const row = (label,rule,value,ok) => '<div class="criterion"><span>'+label+'<small>'+rule+
      '</small></span><strong class="'+(ok ? 'success' : 'warn')+'">'+value+'<small>'+(ok ? 'Pass' : 'Fail')+
      '</small></strong></div>';
    el('sample').textContent = 'Reviewed '+count(a.q)+' of '+count(a.m)+' disagreements. Observed '+
      a.sample_harm+' harms and '+a.sample_benefit+' benefits. The batch bounds allow at most '+
      a.upper_harm+' harms and at least '+a.lower_benefit+' benefits.';
    el('checks').innerHTML = '<h3>'+policyNames[selected]+' · '+pct(a.frac,0)+' plan</h3>'+
      row('Upper loss gap vs greedy','Must be below zero',signed(a.upper_gap),a.upper_gap < 0)+
      row('Upper harm rate','At most '+pct(limit,0)+' of all August cases',pct(rate,3),rate <= limit)+
      '<p class="'+(a.eligible ? 'success' : 'warn')+'"><b>'+
      (a.eligible ? 'Eligible for human review' : 'Blocked · keep the greedy policy')+'</b></p>';
    el('approve').disabled = !a.eligible || !!review;
    el('hold').disabled = !!review;
    el('clear').hidden = !review;
    el('receipt').textContent = review || (a.eligible ? 'A human reviewer must still decide.' :
      'Approval is unavailable because at least one check failed.');
  }

  function showPolicy() {
    path = [0];
    review = '';
    el('learned').setAttribute('aria-pressed',String(!selected));
    el('repair').setAttribute('aria-pressed',String(!!selected));
    el('provenance').textContent = selected ?
      'One coordinated update uses July loss estimates to revise the team’s proposals. Scores use the revised policy.' :
      'Each agent learns which panel to request or when to pass. Try the one-step repair to compare their joint decision.';
    el('scenario').textContent = policies === ordered ?
      'Hypothetical rule on. We recomputed all three policies on the same records. Changing the rule resets the path and review.' :
      'Base case. Any unopened panel is available. Try the hypothetical rule to compare policies.';
    const comparison = graph.checks.comparison;
    el('review-rule').textContent = policies === ordered ?
      'With construction required before yarn, greedy errors rise from '+count(base[0].summary.ref_errors)+' to '+
      count(ordered[0].summary.ref_errors)+'. The repaired policy keeps the same predictions but opens one extra panel on '+
      count(comparison.extra_panel)+' records.' : 'All three policies use the base access rules.';
    showPath();
    const summary = active().summary;
    const row = (label,errors,spend,J,chosen) => '<tr class="'+(chosen ? 'current' : '')+
      '"><th scope="row">'+label+'</th><td>'+count(errors)+'</td><td>'+spend.toFixed(4)+'</td><td>'+
      J.toFixed(6)+'</td></tr>';
    el('cases').textContent = count(summary.n);
    el('results').innerHTML = row('Greedy',summary.ref_errors,summary.ref_spend,summary.ref_J,false)+
      policies.map((data,i) => row(policyNames[i],data.summary.errors,data.summary.spend,data.summary.J,selected===i)).join('');
    el('delta').textContent = policyNames[selected]+' minus greedy · '+signed(summary.J-summary.ref_J)+
      '. Loss J is the error rate plus '+graph.price.toFixed(2)+' times mean spend.';
    el('plans').innerHTML = active().audit.map((a,i) => '<label><input type="radio" name="plan" value="'+i+'"'+
      (i===plan ? ' checked' : '')+'><span>'+pct(a.frac,0)+'</span></label>').join('');
    showPlan();
  }

  try {
    if (panels.length !== 4 || !(graph.cap > 0) || graph.target !== 'GSM' || graph.reviewer !== 'HumanReviewer' || graph.checks.comparison.label_changes !== 0) throw new Error('The knitting ontology is unavailable.');
    for (const pair of [base,ordered]) {
      pair.forEach(data => validate(data,pair === ordered));
      for (const key of ['n','ref_J','ref_errors','ref_spend']) {
        if (pair[0].summary[key] !== pair[1].summary[key]) throw new Error('The greedy references differ.');
      }
    }
    el('version').textContent = graph.version;
    el('limits').textContent = 'The exact hypergeometric bounds allocate '+(alpha/2).toFixed(3)+
      ' to each tail. Joint coverage is at least '+pct(1-alpha,0)+
      ' for each fixed design separately, conditional on this batch. The upper loss gap combines both bounds and the observed spending difference.';
    el('cost-rule').textContent = 'The score adds the expected classification error to '+
      graph.price.toFixed(2)+' times expected additional spend. Each new panel costs '+
      panels[0].cost.toFixed(2)+' budget units, adding '+(panels[0].cost*graph.price).toFixed(3)+
      ' to the score. Previous spending is excluded.';
    el('ordered').checked = false;
    el('ordered').onchange = e => { policies = e.target.checked ? ordered : base; showPolicy(); };
    el('back').onclick = () => { if (path.length > 1) path.pop(); showPath(); };
    el('reset').onclick = () => { path = [0]; showPath(); };
    el('learned').onclick = () => { if (selected) { selected = 0; showPolicy(); } };
    el('repair').onclick = () => { if (!selected) { selected = 1; showPolicy(); } };
    el('outcomes').onclick = e => {
      const button = e.target.closest('button[data-outcome]');
      if (!button) return;
      const index = +button.dataset.outcome;
      const keyboard = e.detail === 0;
      path.push(current().children[index]);
      showPath();
      if (keyboard) (el('outcomes').querySelector('button') || el('back')).focus();
    };
    el('plans').onchange = e => { plan = +e.target.value; review = ''; showPlan(); };
    el('approve').onclick = () => { if (audit().eligible) review = 'Demo decision · Approved by reviewer.'; showPlan(); };
    el('hold').onclick = () => { review = 'Demo decision · Held for further review.'; showPlan(); };
    el('clear').onclick = () => { review = ''; showPlan(); };
    showPolicy();
    el('app').hidden = false;
  } catch (error) {
    el('issue').textContent = 'The replay could not load. Check that the matching team-data.js and ontology-data.js are present. '+error.message;
    el('issue').hidden = false;
    console.error(error);
  }
})();
