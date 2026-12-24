'use strict';

(() => {
  const by = id => document.getElementById(id);
  const items = selector => [...document.querySelectorAll(selector)];
  const set = (key, value) => items('[data-'+key+']').forEach(b =>
    b.setAttribute('aria-pressed',String(b.dataset[key] === value)));
  const access = items('[data-access]');
  for (const button of access) {
    button.addEventListener('click', () => {
      const mode = button.dataset.access;
      const ordered = mode === 'ordered';
      set('access', mode);
      by('agent').textContent = ordered ? 'A' : 'B';
      by('lookup-owner').textContent = 'Agent ' + (ordered ? 'A' : 'B') + ' requests';
      by('lookup-name').textContent = ordered ? 'Construction' : 'Yarn & composition';
      by('lookup-link').href = 'team.html?policy=repair&access='+mode+'#policy';
      document.querySelector('.sample').classList.toggle('ordered', ordered);
    });
  }

  const policies = {
    penalty_0:['Minimum loss','Choose panels to minimise the predicted error rate plus the price of consulting records.'],
    known_f000:['July joint model','Use the entire fitted distribution of panel predictions and fabric weight bands.'],
    joint_tv_05_f000:['Joint TV','Allow the full distribution of predictions and weight bands to shift within a total variation radius of 0.05.'],
    single_00_p00_f000:['Single panels','Keep the fitted frequencies for each panel within each weight band. Let the panels depend on one another in any way.'],
    pair_00_p00_f000:['Panel pairs','Match all six pairs of panel predictions within each weight band, keeping weight band frequencies fixed.'],
    pair_00_p05_f000:['Pairs + prior TV','Keep the six pair distributions within each weight band. Allow weight band frequencies to move within a total variation radius of 0.05.']
  };
  const percent = n => (n*100).toFixed(3)+'%';
  const num = n => n.toFixed(5);
  const metrics = {
    worst:['Largest new-error rate',percent,'For each reference, count cases it gets right that the new rule gets wrong. Divide by all records and take the highest of the three rates.'],
    J:['Priced loss',num,'The overall error rate plus 0.10 times mean spend. A rule can pay more for information to avoid a classification error.'],
    error:['All classification errors',percent,'The share of records assigned to the wrong fabric weight band, regardless of what the reference policies predicted.'],
    spend:['Mean spend',num,'The expected fraction of a one-credit budget spent per case. Every additional panel costs 0.25 credit.']
  };
  const refs = {G1:'Recomputed greedy', L0:'Replay old decisions', P0:'Use all purchased results'};
  const data = window.TEX_TRANSFER;
  let cohort='August', chosen='pair_00_p05_f000', metric='worst';
  const pair = (label,value) => {
    const row = document.createElement('div');
    const key = document.createElement('dt'), val = document.createElement('dd');
    key.textContent = label;
    val.textContent = value;
    row.append(key,val);
    return row;
  };

  function showDetails() {
    const row = data[cohort].find(r=>r.id===chosen);
    set('rule',chosen);
    by('cohort').textContent = cohort === 'August' ? 'August · 4,300 records' : 'New lots · 1,168 records';
    by('choice').textContent = policies[chosen][0];
    by('choice-note').textContent = policies[chosen][1];
    by('numbers').replaceChildren(
      pair('New errors',percent(row.worst)), pair('Loss',num(row.J)),
      pair('All errors',percent(row.error)), pair('Mean spend',num(row.spend)));
    by('by-ref').replaceChildren(...Object.entries(refs).map(([k,label])=>pair(label,percent(row[k]))));
  }

  function show() {
    set('test',cohort);
    const [label,format,info] = metrics[metric];
    by('axis').textContent = label+' · lower is better';
    by('definition').textContent = info;
    // Keep an identical zero-based scale across cohorts.
    const max = Math.max(...Object.values(data).flat().map(r=>r[metric]));
    by('ranking').replaceChildren(...data[cohort].map(row=>{
      const b = document.createElement('button');
      b.type='button';
      b.dataset.rule = row.id;
      const name = document.createElement('span');
      name.textContent = policies[row.id][0];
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
  try {
    for (const name of ['August','new_lots']) {
      const rows = data[name];
      if (rows.length!==6 || new Set(rows.map(r=>r.id)).size!==6) throw Error('Missing policies');
      for (const r of rows) {
        if (!policies[r.id] || [...Object.keys(metrics),...Object.keys(refs)].some(k=>!Number.isFinite(r[k]) || r[k]<0 || r[k]>1) ||
            Math.abs(r.J-r.error-.10*r.spend)>1e-8 ||
            Math.abs(r.worst-Math.max(r.G1,r.L0,r.P0))>1e-8) throw Error('Bad replay values');
      }
    }
    by('metric').value = metric;
    by('metric').addEventListener('change',e=>{ metric=e.target.value; show(); });
    items('[data-test]').forEach(b=>b.addEventListener('click',()=>{ cohort=b.dataset.test; show(); }));
    show();
    by('explorer').hidden = false;
  } catch (e) {
    by('transfer-error').hidden = false;
    console.error(e);
  }
})();
