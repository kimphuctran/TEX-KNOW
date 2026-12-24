'use strict';

(() => {
  const {t} = window.TexI18n;
  const el = id => document.getElementById(id);
  const graph = window.TEX_ONTOLOGY;
  const panels = graph?.panels || [];
  const escape = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  const [lo,hi] = graph?.cuts || [140,200];
  const limit = graph?.tau ?? .02;
  const alpha = graph?.alpha ?? .05;
  const labels = ['≤ '+lo, '('+lo+', '+hi+']', '> '+hi];
  const actors = ['A', 'B'];
  const name = i => i < 0 ? t('Stop') : escape(t(panels[i].label));
  // Keep numerical rounding unchanged. Localise only displayed values, never CSS widths.
  const decimal = (x, places) => {
    const value = x.toFixed(places);
    return window.TexI18n.language === 'en' ? value : value.replace('.', ',');
  };
  const pct = (x, places = 1) => decimal(100*x, places)+'%';
  const signed = x => (x < 0 ? '−' : x > 0 ? '+' : '') + decimal(Math.abs(x), 6);
  const count = v => v.toLocaleString(window.TexI18n.language);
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
    if (n.s[j] >= 0) return t('already open');
    const pending = restricted ? panels[j].requires.filter(i => n.s[i] < 0) : [];
    if (pending.length) return t('requires {0}',pending.map(name).join(' '+t('and')+' '));
    return spent(n) + panels[j].cost > graph.cap + 1e-12 ? t('over budget') : '';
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
      const status = observed ? labels[n.s[j]]+' g/m²' : blocked ? t('Blocked')+' · '+blocked :
        n.action === j ? t('Requested') : t('Available');
      const cell = (heading,content) => '<td data-heading="'+heading+'">'+content+'</td>';
      return '<tr class="'+(n.action === j ? 'current' : '')+'">'+
        '<th scope="row">'+t('Agent {0}',escape(p.owner))+'</th>'+
        cell(t('Panel'),name(j))+cell(t('Concept'),escape(t(p.concept)))+
        cell(t('Inputs'),'<span>'+p.fields.map(f => '<code>'+escape(t(f))+'</code>').join(' ')+'</span>')+
        cell(t('Access or prediction'),'<span class="'+(blocked ? 'warn' : '')+'">'+status+'</span>')+'</tr>';
    }).join('');
    el('dependency').textContent = restricted ?
      t('prerequisite',graph.checks.base.histories,graph.checks.ordered.histories) :
      t('The base model has no prerequisites. A panel must be unopened, affordable and requested by its owner. Stopping is always allowed.');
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
      const note = reasons.length ? reasons.join('<br>') : t('Controls {0}',owned.map(name).join(' '+t('and')+' '));
      return '<div class="actor '+(first ? 'first' : '')+'"><h3>'+t('Agent {0}',a)+
        '<span>'+(first ? t('Priority') : t('Second'))+'</span></h3><p>'+
        (bid < 0 ? '<b>'+t('Pass turn')+'</b>' : t('Proposes')+' <b>'+name(bid)+'</b>')+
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
        '</span><span>'+t('Veto')+' · '+veto(n,action,policies === ordered)+'</span></div>';
      return '<div class="score '+(chosen ? 'selected' : '')+'"><span class="name">'+name(action)+
        (chosen ? '<span class="badge">'+t('Chosen')+'</span>' : '')+
        '</span><span class="track" aria-hidden="true"><i class="fill" style="width:'+
        (100*value/max)+'%"></i></span><span class="amount">'+decimal(value, 6)+'</span></div>';
    }).join('');
    const excluded = el('excluded');
    excluded.hidden = policies !== ordered || path.length !== 1;
    if (!excluded.hidden) {
      const unconstrained = base[selected].nodes[0];
      excluded.innerHTML = panels.flatMap((p,j) => p.requires.length ?
        [t('excluded',name(j),decimal(unconstrained.scores[j+1], 6))] : []).join(' ');
    }
    const margin = el('margin');
    margin.className = 'note';
    if (!alternatives.length) {
      margin.textContent = t('Only stopping is feasible. All four panels are open.');
      return;
    }
    const best = alternatives[0], gap = best.value-chosen;
    const indicator = gap < 0 ? t('The alternative has lower expected loss.') :
      gap > 0 ? t('The chosen action has lower expected loss.') : t('The two choices tie.');
    if (gap < 0) margin.classList.add('warn');
    margin.innerHTML = t('Best alternative − chosen')+' <strong>'+signed(gap)+'</strong><br>'+
      name(best.action)+' '+t('versus')+' '+name(n.action)+' · '+indicator;
  }

  function showPath() {
    const n = current(), used = n.s.filter(z => z >= 0).length;
    el('budget').textContent = t('{0} of {1} left',decimal(graph.cap-spent(n), 2),decimal(graph.cap, 2));
    el('meter').innerHTML = panels.map((_,i) => '<i class="'+(i < used ? 'used' : '')+'"></i>').join('');
    el('back').disabled = el('reset').disabled = path.length === 1;
    el('trail').innerHTML = path.slice(0,-1).map(index => {
      const j = active().nodes[index].action;
      return '<li>'+name(j)+'<b>'+labels[n.s[j]]+' g/m²</b></li>';
    }).join('');
    showActors(n);
    const stopped = n.action < 0;
    const first = n.priority;
    const reason = stopped ? t('Both agents pass. The most probable band becomes the prediction.') :
      n.proposals[first] < 0 ? t('Agent {0} passes. Agent {1} nominates the panel.', actors[first], actors[1-first]) :
      n.proposals[1-first] < 0 ? t('Agent {0} nominates the panel. The other agent passes.',actors[first]) :
      t('Both agents nominate a panel. Agent {0} has priority.',actors[first]);
    const title = stopped ? t('Predict {0} g/m²',labels[n.label]) : t('Open {0}',name(n.action));
    el('decision').innerHTML = '<div class="tag">'+(stopped ? t('Stop') : t('Panel {0} · cost {1}',used+1,decimal(panels[n.action].cost, 2)))+
      '</div><h3>'+title+'</h3><p>'+reason+'</p>';
    el('outcomes').innerHTML = stopped ? '' : '<h3>'+t('Choose the panel’s prediction')+'</h3>'+
      labels.map((label,j) => '<button type="button" data-outcome="'+j+'">'+label+'<span>g/m²</span></button>').join('');
    el('tip').textContent = stopped ? t('Use Back to try another prediction or Reset to return to the start.') :
      t('Each symbol is a model prediction. Select one to reveal the next decision.');
    showScores(n);
    showKnowledge(n);
    el('posterior').innerHTML = n.posterior.map((p,i) =>
      '<div class="prob '+(p === Math.max(...n.posterior) ? 'lead' : '')+
      '"><span>'+labels[i]+' g/m²</span><b>'+pct(p)+'</b></div>').join('');
    el('support').textContent = n.support ?
      t('support',count(n.support)) :
      t('No July records match this path. These probabilities come entirely from the uniform smoothing model.');
  }

  function showPlan() {
    const a = audit();
    const rate = a.upper_harm / a.n;
    const row = (label,rule,value,ok) => '<div class="criterion"><span>'+label+'<small>'+rule+
      '</small></span><strong class="'+(ok ? 'success' : 'warn')+'">'+value+'<small>'+(ok ? t('Pass') : t('Fail'))+
      '</small></strong></div>';
    el('sample').textContent = t('sample', count(a.q), count(a.m), a.sample_harm, a.sample_benefit,
      a.upper_harm, a.lower_benefit);
    el('checks').innerHTML = '<h3>'+t(policyNames[selected])+' · '+t('{0} plan', pct(a.frac,0))+'</h3>'+
      row(t('Upper loss gap vs greedy'),t('Must be below zero'),signed(a.upper_gap),a.upper_gap < 0)+
      row(t('Upper harm rate'),t('At most {0} of all August cases', pct(limit,0)),pct(rate,3),rate <= limit)+
      '<p class="'+(a.eligible ? 'success' : 'warn')+'"><b>'+
      (a.eligible ? t('Eligible for human review') : t('Blocked · keep the greedy policy'))+'</b></p>';
    el('approve').disabled = !a.eligible || !!review;
    el('hold').disabled = !!review;
    el('clear').hidden = !review;
    el('receipt').textContent = t(review) || (a.eligible ? t('A human reviewer must still decide.') :
      t('Approval is unavailable because at least one check failed.'));
  }

  function showPolicy(reset = true) {
    if (reset) { path = [0]; review = ''; }
    el('learned').setAttribute('aria-pressed',String(!selected));
    el('repair').setAttribute('aria-pressed',String(!!selected));
    el('provenance').textContent = selected ?
      t('One coordinated update uses July loss estimates to revise the team’s proposals. Scores use the revised policy.') :
      t('Each agent learns which panel to request or when to pass. Try the one-step repair to compare their joint decision.');
    el('scenario').textContent = policies === ordered ?
      t('Hypothetical rule on. We recomputed all three policies on the same records. Changing the rule resets the path and review.') :
      t('Base case. Any unopened panel is available. Try the hypothetical rule to compare policies.');
    const comparison = graph.checks.comparison;
    el('review-rule').textContent = policies === ordered ?
      t('reviewRule', count(base[0].summary.ref_errors), count(ordered[0].summary.ref_errors),
        count(comparison.extra_panel)) : t('All three policies use the base access rules.');
    showPath();
    const summary = active().summary;
    const row = (label,errors,spend,J,chosen) => '<tr class="'+(chosen ? 'current' : '')+
      '"><th scope="row">'+label+'</th><td>'+count(errors)+'</td><td>'+decimal(spend, 4)+'</td><td>'+
      decimal(J, 6)+'</td></tr>';
    el('cases').textContent = count(summary.n);
    el('results').innerHTML = row(t('Greedy'),summary.ref_errors,summary.ref_spend,summary.ref_J,false)+
      policies.map((data,i) => row(t(policyNames[i]),data.summary.errors,data.summary.spend,data.summary.J,selected===i)).join('');
    el('delta').textContent = t('delta', t(policyNames[selected]), signed(summary.J-summary.ref_J), decimal(graph.price, 2));
    el('plans').innerHTML = active().audit.map((a,i) => '<label><input type="radio" name="plan" value="'+i+'"'+
      (i===plan ? ' checked' : '')+'><span>'+pct(a.frac,0)+'</span></label>').join('');
    showPlan();
  }

  // This is a fixed retrospective analysis with its own single control.
  // It must never change the policy trace, sampled plan or approval above.
  function showReferences({paired, simultaneous, summary}) {
    const pair = (candidate,reference) => paired.find(r => r.candidate===candidate && r.reference===reference);
    const before = pair('A0','G0'), after = pair('A1','G1');
    const historical = pair('A1','G0');
    const references = [
      ['G1',t('Recomputed greedy')],
      ['L0',t('Cached replay')],
      ['P0',t('Full posterior replay')]
    ];
    const n = summary.records;
    const maximum = Math.floor(limit*n);
    for (const [r,trace] of [[before,base[1]],[after,ordered[1]]]) {
      const quarter = trace.audit.find(a => a.frac === .25);
      if (r.errors_A !== trace.summary.errors || summary.candidate_change !== 0 ||
          ['n','m','q','harm','upper_harm'].some(k => r[k] !== quarter[k])) {
        throw new Error('The saved comparison differs from the policy replay.');
      }
    }
    const fullChange = after.harm-before.harm;
    const increase = after.upper_harm-before.upper_harm;
    const distance = increase-fullChange;
    el('references-title').textContent = t('Why did the harm bound rise from {0} to {1}?', before.upper_harm, after.upper_harm);
    el('reference-intro').textContent = t('references', count(n), count(summary.greedy_change));
    const high = Math.ceil(Math.max(maximum,before.upper_harm,after.upper_harm)/50)*50;
    const scale = v => (100*v/high).toFixed(4)+'%';
    el('reference-bars').innerHTML = [[before,t('Original greedy')],[after,t('Recomputed greedy')]].map(([r,title]) =>
      '<div class="reference-bar"><div class="spread"><span>'+title+'</span><b>'+
      t('{0} actual · {1} bound', count(r.harm), count(r.upper_harm))+'</b></div>'+
      '<div class="reference-track" aria-hidden="true"><i style="width:'+scale(r.harm)+'"></i>'+
      '<i style="width:'+scale(r.upper_harm-r.harm)+'"></i><b style="left:'+scale(maximum)+'"></b></div></div>'
    ).join('');
    el('reference-limit').textContent = t('Limit · {0} cases',count(maximum));
    el('reference-difference').textContent = t('The {0}-case increase = {1} + {2}', count(increase),count(fullChange),count(distance));
    el('reference-explanation').textContent = t('explain', count(after.errors_A), count(summary.G1_only), count(summary.G0_only),
      count(fullChange), count(before.upper_harm-before.harm), count(after.upper_harm-after.harm), count(distance), maximum);
    el('reference-cross').textContent = t('cross', count(historical.upper_harm), count(summary.extra_candidate),
      signed(before.upper_gap), signed(historical.upper_gap));
    el('reference-setup').textContent = t('setup', decimal(graph.cap, 2), maximum);
    const rows = references.map(([code,label]) => {
      const single = pair('A1',code);
      const shared = simultaneous.find(r => r.reference===code);
      for (const r of [single,shared]) {
        if (r.n!==n || r.q!==Math.ceil(.25*r.m) || r.harm!==single.harm ||
            r.eligible!==(r.upper_harm<=maximum && r.upper_gap<0)) {
          throw new Error('The comparison failed a consistency check.');
        }
      }
      return {label,single,shared};
    });
    const draw = mode => {
      const cell = (heading,content) => '<td data-heading="'+heading+'">'+content+'</td>';
      el('reference-rows').innerHTML = rows.map(row => {
        const r = row[mode];
        const result = r.eligible ? t('Meets both') : r.upper_harm>maximum ? t('Harm too high') : t('Gap ≥ 0');
        return '<tr><th scope="row">'+row.label+'</th>'+cell(t('Reviewed'),t('{0} of {1}',count(r.q),count(r.m)))+
          cell(t('Actual harms'),count(r.harm))+cell(t('Harm bound'),count(r.upper_harm))+
          cell(t('Upper loss gap'),signed(r.upper_gap))+cell(t('Result'),
            '<b class="'+(r.eligible?'success':'warn')+'">'+result+'</b>')+'</tr>';
      }).join('');
      const last = rows[2];
      el('reference-result').textContent = mode==='single'
        ? t('separate', signed(last.single.upper_gap), maximum)
        : t('shared', signed(last.shared.upper_gap));
    };
    el('reference-plans').onchange = e => draw(e.target.value);
    draw(el('reference-plans').querySelector(':checked').value);
    el('reference-content').hidden = false;
  }

  function showFrontier({caps,floors,pure,widths,robust}) {
    const laws = ['plan','August','new_lots'];
    const rate = x => Number.isFinite(x) && x>=0 && x<=1;
    if (caps.length!==panels.length || caps.some((x,i)=>x!==(i+1)*panels[0].cost) ||
        caps.at(-1)!==graph.cap || widths[0]!==0 || widths.length!==robust.length ||
        !robust.every(rate) || !widths.every(rate) || robust[0]<floors.plan.at(-1) ||
        laws.some(k=>floors[k].length!==caps.length || !floors[k].every(rate) || !rate(pure[k]))) {
      throw new Error('Inconsistent feasibility data.');
    }
    const cap = el('frontier-cap'), band = el('frontier-band');
    const capIndex = cap.selectedIndex, bandIndex = band.selectedIndex;
    cap.replaceChildren();
    band.replaceChildren();
    caps.forEach((v,i)=>cap.add(new Option(decimal(v, 2)+' · '+(i+1)+' '+t(i?'panels':'panel'),i)));
    widths.forEach((v,i)=>band.add(new Option(v?'±'+Math.round(100*v)+' '+t(v===.01?'percentage point':'percentage points'):t('Exact'),i)));
    cap.selectedIndex = capIndex < 0 ? caps.length-1 : capIndex;
    band.selectedIndex = Math.max(0, bandIndex);
    cap.onchange = () => {
      const i = cap.selectedIndex;
      laws.forEach(k=>{ el('floor-'+k).textContent = pct(floors[k][i],3); });
      el('frontier-readout').textContent = i===caps.length-1
        ? t('full',pct(pure.plan,3))
        : t('reduced',decimal(panels[0].cost, 2));
    };
    el('floor-joint').textContent = pct(floors.plan.at(-1),3);
    band.onchange = () => { el('floor-marginals').textContent = pct(robust[band.selectedIndex],3); };
    cap.onchange();
    band.onchange();
    el('frontier-content').hidden = false;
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
    const descriptions = () => {
      el('limits').textContent = t('limits',decimal(alpha/2, 3),pct(1-alpha,0));
      el('cost-rule').textContent = t('cost',decimal(graph.price, 2),decimal(panels[0].cost, 2),
        decimal(panels[0].cost*graph.price, 3));
    };
    descriptions();
    const params = new URLSearchParams(location.search);
    el('ordered').checked = params.get('access') === 'ordered';
    policies = el('ordered').checked ? ordered : base;
    selected = params.get('policy') === 'repair' ? 1 : 0;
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
    function sections() {
      try {
        showReferences(window.TEX_REFERENCE);
      } catch (error) {
        el('reference-issue').hidden = false;
        el('reference-issue').textContent = t('Reference comparison unavailable. Check that the matching reference-data.js is present.');
        console.warn(error);
      }
      try {
        showFrontier(window.TEX_FRONTIER);
      } catch (error) {
        el('frontier-issue').hidden = false;
        el('frontier-issue').textContent = t('Feasibility results unavailable. Check that the matching frontier-data.js is present.');
        console.warn(error);
      }
    }
    sections();
    window.addEventListener('tex:language', () => {
      descriptions();
      showPolicy(false);
      sections();
    });
  } catch (error) {
    el('issue').textContent = t('The replay could not load. Check that the matching team-data.js and ontology-data.js are present.');
    el('issue').hidden = false;
    console.error(error);
  }
})();
