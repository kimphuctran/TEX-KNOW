'use strict';

(() => {
  const el = id => document.getElementById(id);
  const panels = ['Machine', 'Construction', 'Yarn & composition', 'Stitch'];
  const labels = ['≤ 140', '> 140 to 200', '> 200'];
  const actors = ['A', 'B'];
  const name = i => i < 0 ? 'Stop' : panels[i];
  const pct = (x, places = 1) => (100*x).toFixed(places)+'%';
  const signed = x => (x < 0 ? '−' : x > 0 ? '+' : '') + Math.abs(x).toFixed(6);
  const count = v => v.toLocaleString('en-US');
  const policies = [window.TEX_TEAM, window.TEX_REPAIRED];
  const policyNames = ['Trained team','Repair'];
  let selected = 0, path = [0], plan = 0, review = '';
  const active = () => policies[selected];
  const current = () => active().nodes[path[path.length-1]];
  const audit = () => active().audit[plan];

  function validate(data) {
    if (!data || !Array.isArray(data.nodes) || !data.nodes.length || !data.audit.length) {
      throw new Error('The saved policy is unavailable.');
    }
    const fail = () => { throw new Error('The saved policy failed an internal consistency check.'); };
    for (const [index,n] of data.nodes.entries()) {
      if (!index && n.s.some(x => x !== -1)) fail();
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
      if (a.n !== data.summary.n || a.eligible !== (a.upper_gap < 0 && a.upper_harm / a.n <= .02)) fail();
    }
  }

  function showActors(n) {
    el('actors').innerHTML = actors.map((a,i) => {
      const first = i === n.priority;
      const bid = n.proposals[i];
      const owned = [2*i,2*i+1];
      const vetoed = owned.filter(j => n.scores[j+1] === null);
      const note = vetoed.length
        ? 'Veto · '+vetoed.map(name).join(' & ')+' already open'
        : owned.map(name).join(' / ');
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
        '</span><span>Veto · '+(n.s[action] >= 0 ? 'already open' : 'over budget')+'</span></div>';
      return '<div class="score '+(chosen ? 'selected' : '')+'"><span class="name">'+name(action)+
        (chosen ? '<span class="badge">Chosen</span>' : '')+
        '</span><span class="track" aria-hidden="true"><i class="fill" style="width:'+
        (100*value/max)+'%"></i></span><span class="amount">'+value.toFixed(6)+'</span></div>';
    }).join('');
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
    el('budget').textContent = (1-used*.25).toFixed(2)+' of 1.00 left';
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
    el('decision').innerHTML = '<div class="tag">'+(stopped ? 'Stop' : 'Panel '+(used+1)+' · cost 0.25')+
      '</div><h3>'+title+'</h3><p>'+reason+'</p>';
    el('outcomes').innerHTML = stopped ? '' : '<h3>Choose the panel’s prediction</h3>'+
      labels.map((label,j) => '<button type="button" data-outcome="'+j+'">'+label+'<span>g/m²</span></button>').join('');
    el('tip').textContent = stopped ? 'Use Back to try another prediction or Reset to return to the start.' :
      'Each symbol is a model prediction. Select one to reveal the next decision.';
    showScores(n);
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
      row('Upper harm rate','At most 2% of all August cases',pct(rate,3),rate <= .02)+
      '<p class="'+(a.eligible ? 'success' : 'warn')+'"><b>'+
      (a.eligible ? 'Eligible for human review' : 'Blocked · keep the greedy policy')+'</b></p>';
    el('approve').disabled = !a.eligible || !!review;
    el('hold').disabled = !!review;
    el('clear').hidden = !review;
    el('receipt').textContent = review || (a.eligible ? 'A human decision is still required.' :
      'Approval is unavailable because at least one check failed.');
  }

  function showPolicy() {
    path = [0];
    review = '';
    el('learned').setAttribute('aria-pressed',String(!selected));
    el('repair').setAttribute('aria-pressed',String(!!selected));
    el('provenance').textContent = selected ?
      'One pass improves the trained policy under its July model. The scores below use the repaired continuation. Switching policies resets the path and review.' :
      'The two agents learnt to nominate panels together. Compare their choices with a one-step policy improvement. Switching policies resets the path and review.';
    showPath();
    const summary = active().summary;
    const row = (label,errors,spend,J,chosen) => '<tr class="'+(chosen ? 'current' : '')+
      '"><th scope="row">'+label+'</th><td>'+count(errors)+'</td><td>'+spend.toFixed(4)+'</td><td>'+
      J.toFixed(6)+'</td></tr>';
    el('cases').textContent = count(summary.n);
    el('results').innerHTML = row('Greedy',summary.ref_errors,summary.ref_spend,summary.ref_J,false)+
      policies.map((data,i) => row(policyNames[i],data.summary.errors,data.summary.spend,data.summary.J,selected===i)).join('');
    el('delta').textContent = policyNames[selected]+' minus greedy · '+signed(summary.J-summary.ref_J)+
      '. Loss J is the error rate plus 0.10 times mean spend.';
    el('plans').innerHTML = active().audit.map((a,i) => '<label><input type="radio" name="plan" value="'+i+'"'+
      (i===plan ? ' checked' : '')+'><span>'+pct(a.frac,0)+'</span></label>').join('');
    showPlan();
  }

  try {
    validate(policies[0]);
    if (policies[1]) validate(policies[1]);
    else {
      policies.pop();
      el('policy').hidden = true;
    }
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
    el('issue').textContent = 'The replay could not load. Check that the matching team-data.js is present. '+error.message;
    el('issue').hidden = false;
    console.error(error);
  }
})();
