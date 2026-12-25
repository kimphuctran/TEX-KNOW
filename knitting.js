'use strict';

(() => {
  const by = id => document.getElementById(id);
  const items = selector => [...document.querySelectorAll(selector)].filter(el => !el.closest('#research-direction'));
  const set = (key, value) => items('[data-'+key+']').forEach(b =>
    b.setAttribute('aria-pressed',String(b.dataset[key] === value)));
  const catalog = window.TEX_LANDING;
  const data = window.TEX_TRANSFER;
  const referenceIDs = ['G1','L0','P0'];
  const control = by('language');
  const description = document.querySelector('meta[name=description]');
  const textEntries = items('[data-label-text]').map(el => {
    // Replace just the direct text, preserving inline icons, links and controls.
    const node = [...el.childNodes].find(n => n.nodeType === Node.TEXT_NODE && n.data.trim());
    return [node, el.dataset.labelText, node.data];
  });
  const labels = items('[data-label]').map(el => [el, el.dataset.label, el.getAttribute('aria-label')]);
  const counts = items('.timeline strong').map(el => [el, Number(el.textContent.replace(/,/g,''))]);
  const defaultDescription = description.content;
  const links = items('a[href^="team.html"], .brand').map(el => [el, el.getAttribute('href')]);
  const langParam = new URLSearchParams(location.search).get('lang');
  let lang = '', copy, number, percentage, ready = false;
  let mode='free', cohort='August', chosen='pair_00_p05_f000', metric='worst';
  const num = n => number.format(n);
  const percent = n => percentage.format(n);
  const pair = (label,value) => {
    const row = document.createElement('div');
    const key = document.createElement('dt'), val = document.createElement('dd');
    key.textContent = label;
    val.textContent = value;
    row.append(key,val);
    return row;
  };

  // Matched pair replay from study/results/access_cost.csv.
  const matched = [[4300, 376, 494, 403], [1168, 125, 167, 136]];
  // ET rows of study/controls/results/fitted.csv, with X_plus_P as X+P and H as D.
  // Keep both samples here so that the comparison works from a local file.
  const formats = [
    ["X", 366, 183],
    ["X+P", 273, 148],
    ["P", 269, 146],
    ["Q16", 333, 157],
    ["Q8", 471, 156],
    ["Q4", 419, 145],
    ["Q2", 474, 162],
    ["D", 494, 167]
  ];
  let pool = 'August';
  function showPair() {
    const index = Number(pool === 'new_lots');
    const [n, raw, fixed, adaptive] = matched[index];
    const rate = new Intl.NumberFormat(lang, {style:'percent', minimumFractionDigits:2, maximumFractionDigits:2});
    const names = [copy.rawFields, copy.fixedMessages, copy.adaptiveQueries];
    set('pool', pool);
    by('pair-axis').textContent = copy.errorCount + ' · ' + copy.samples[index];
    by('pair-rows').replaceChildren(...[raw, fixed, adaptive].map((count,i) => {
      const row = document.createElement('div');
      row.className = 'pair-row';
      const name = document.createElement('span');
      name.textContent = names[i];
      const track = document.createElement('span');
      track.className = 'track';
      track.setAttribute('aria-hidden','true');
      const bar = document.createElement('i');
      bar.style.width = (100 * count / n / 0.15) + '%';
      track.append(bar);
      const errors = document.createElement('strong');
      errors.textContent = count;
      const pct = document.createElement('span');
      pct.textContent = rate.format(count / n);
      row.append(name, track, errors, pct);
      return row;
    }));
    by('control-axis').textContent = copy.errorCount + ' · ' + copy.samples[index];
    by('control-values').replaceChildren(...formats.map(([label, ...values]) =>
      pair(label, values[index])));
    by('pair-delta').textContent = fixed - adaptive;
    by('pair-finding').textContent = copy.pairFinding[index];
  }
  items('[data-pool]').forEach(b=>b.addEventListener('click',()=>{ pool=b.dataset.pool; showPair(); }));

  function showAccess() {
    const ordered = mode === 'ordered';
    const i = Number(ordered);
    set('access', mode);
    by('agent').textContent = ordered ? 'A' : 'B';
    by('lookup-owner').textContent = copy.requests[i];
    by('lookup-name').textContent = copy.panel[i];
    document.querySelector('.sample').classList.toggle('ordered', ordered);
    for (const [el, original] of links) {
      const url = new URL(original, location.href);
      if (el.id === 'lookup-link') url.searchParams.set('access', mode);
      url.searchParams.set('lang', lang);
      el.setAttribute('href', original.split(/[?#]/)[0]+url.search+url.hash);
    }
  }

  function showDetails() {
    const row = data[cohort].find(r=>r.id===chosen);
    set('rule',chosen);
    by('cohort').textContent = copy.samples[Number(cohort==='new_lots')];
    by('choice').textContent = copy.policies[chosen][0];
    by('choice-note').textContent = copy.policies[chosen][1];
    const values = [percent(row.worst),num(row.J),percent(row.error),num(row.spend)];
    by('numbers').replaceChildren(...copy.totals.map((name,i)=>pair(name,values[i])));
    by('by-ref').replaceChildren(...referenceIDs.map((k,i)=>pair(copy.references[i],percent(row[k]))));
  }

  function show() {
    set('test',cohort);
    const [label,info] = copy.metrics[metric];
    const format = ['worst','error'].includes(metric) ? percent : num;
    by('axis').textContent = label+' · '+copy.direction;
    by('definition').textContent = info;
    // Keep an identical zero-based scale across cohorts.
    const max = Math.max(...Object.values(data).flat().map(r=>r[metric]));
    by('ranking').replaceChildren(...data[cohort].map(row=>{
      const b = document.createElement('button');
      b.type='button';
      b.dataset.rule = row.id;
      const name = document.createElement('span');
      name.textContent = copy.policies[row.id][0];
      const track = document.createElement('span');
      track.className = 'track';
      const bar = document.createElement('i');
      bar.style.width = (100*row[metric]/max).toFixed(3)+'%';
      track.append(bar);
      const value = document.createElement('strong');
      value.textContent = format(row[metric]);
      b.append(name, track, value);
      b.addEventListener('click',()=>{ chosen=row.id; showDetails(); });
      return b;
    }));
    showDetails();
  }

  function changeLanguage(requested) {
    lang = Object.hasOwn(catalog,requested) ? requested : 'en';
    copy = catalog[lang];
    control.value = lang;
    document.documentElement.lang = lang;
    by('english-name').hidden = lang === 'en';
    description.content = copy.description || defaultDescription;
    number = new Intl.NumberFormat(lang,{minimumFractionDigits:5,maximumFractionDigits:5});
    percentage = new Intl.NumberFormat(lang,{style:'percent',minimumFractionDigits:3,maximumFractionDigits:3});
    for (const [el,n] of counts) el.textContent = n.toLocaleString(lang);
    for (const [node,key,original] of textEntries) node.data = copy[key] ?? original;
    for (const [el,key,original] of labels) el.setAttribute('aria-label',copy[key] ?? original);
    showAccess();
    showPair();
    if (ready) show();
  }
  control.addEventListener('change',()=>{
    changeLanguage(control.value);
    const url = new URL(location.href);
    url.searchParams.set('lang', lang);
    // Browsers may restrict changes to a file: URL even when offline viewing works.
    try { history.replaceState(history.state,'',url); } catch { /* local links still carry the selection */ }
  });
  changeLanguage(langParam);
  for (const button of items('[data-access]')) {
    button.addEventListener('click', () => { mode=button.dataset.access; showAccess(); });
  }
  try {
    for (const name of ['August','new_lots']) {
      const rows = data[name];
      if (rows.length!==6 || new Set(rows.map(r=>r.id)).size!==6) throw Error('Missing policies');
      for (const r of rows) {
        if (!copy.policies[r.id] || [...Object.keys(copy.metrics),...referenceIDs].some(k=>!Number.isFinite(r[k]) || r[k]<0 || r[k]>1) ||
            Math.abs(r.J-r.error-.10*r.spend)>1e-8 ||
            Math.abs(r.worst-Math.max(r.G1,r.L0,r.P0))>1e-8) throw Error('Bad replay values');
      }
    }
    by('metric').value = metric;
    by('metric').addEventListener('change',e=>{ metric=e.target.value; show(); });
    items('[data-test]').forEach(b=>b.addEventListener('click',()=>{ cohort=b.dataset.test; show(); }));
    show();
    ready = true;
    by('explorer').hidden = false;
  } catch (e) {
    by('transfer-error').hidden = false;
    console.error(e);
  }
})();
