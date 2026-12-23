'use strict'
const $=id=>document.getElementById(id)
const languages=['en','fr','nl','vi']
const copy={
tag:'Sequential design · synthetic lab|Plan séquentiel · simulation|Sequentieel ontwerp · simulatie|Thiết kế tuần tự · mô phỏng',
title:'Which test should come first?|Quel test réaliser en premier ?|Welke test komt eerst?|Nên thực hiện phép thử nào trước?',
intro:'Compare a one-step ranking with a policy that plans ahead. Both minimise expected classification error plus a price per credit spent. A smaller objective J is better.|Comparez un classement à une étape à une stratégie qui anticipe les résultats. Le critère J à minimiser combine erreur attendue et coût des crédits utilisés.|Vergelijk één stap met vooruitplannen. Minimaliseer J, de verwachte foutkans plus de prijs van de gebruikte punten.|So sánh cách chọn từng bước với kế hoạch xét các kết quả tương lai. J bằng xác suất phân loại sai cộng chi phí kỳ vọng nhân với hệ số phạt. J càng nhỏ càng tốt.',
domain:'Scenario|Scénario|Scenario|Kịch bản',budget:'Budget|Budget|Budget|Ngân sách',price:'Price λ|Prix λ|Prijs λ|Hệ số phạt λ',
weights:'Prior weights (0–100) are normalised automatically.|Les poids initiaux (0–100) sont normalisés automatiquement.|Begingewichten (0–100) worden automatisch genormaliseerd.|Trọng số ban đầu (0–100) được tự động chuẩn hóa.',
preset:'Counterexample|Contre-exemple|Tegenvoorbeeld|Phản ví dụ',reset:'Reset run|Réinitialiser|Opnieuw|Đặt lại lượt',
rank:'Compare first tests|Comparer les premiers tests|Vergelijk de eerste tests|So sánh các phép thử đầu tiên',test:'Test|Test|Test|Phép thử',net:'Net, 1 step|Net, 1 étape|Netto, 1 stap|Ròng, 1 bước',cost:'Credits|Crédits|Punten|Tín chỉ',error:'Error|Erreur|Fout|Sai số',next:'Next|Suite|Volgende|Tiếp theo',
explain:'Net is the immediate drop in error less λ × credits. Q includes optimal follow-up. A dash means used or unaffordable. Scores refer to the current state and exclude past costs.|Le gain net déduit λ × crédits de la baisse immédiate du risque. Q inclut la suite optimale. Un tiret indique un test passé ou trop cher. Les coûts passés sont exclus.|Netto is de directe foutdaling min λ × punten. Q omvat het optimale vervolg. Een streepje betekent al gebruikt of te duur. Eerdere kosten tellen niet mee.|Lợi ích ròng là mức giảm sai số tức thời trừ λ × tín chỉ. Q tính cả bước tiếp theo tối ưu. Dấu gạch chỉ phép thử đã dùng hoặc vượt ngân sách. Các giá trị loại trừ chi phí đã chi.',
pricePlot:'How price changes J|Effet du prix sur J|Hoe de prijs J verandert|Ảnh hưởng của hệ số phạt đến J',graphHint:'Select a price on the chart before starting. Lines connect sampled policies. J can jump at ties.|Choisissez un prix avant de commencer. Les courbes relient les points calculés. J peut sauter en cas d’égalité.|Kies vóór de start een prijs. Lijnen verbinden steekproefpunten. J kan verspringen bij gelijke scores.|Chọn hệ số trên đồ thị trước khi bắt đầu. Đường nối các điểm tính mẫu. J có thể nhảy tại điểm đồng hạng.',
greedy:'Greedy|Glouton|Gretig|Tham lam',dp:'Dynamic programming|Programmation dynamique|Dynamisch programmeren|Quy hoạch động',gap:'Gap|Écart|Verschil|Chênh lệch',diff:'Greedy J minus optimal J|J glouton moins J optimal|Gretige J min optimale J|J tham lam trừ J tối ưu',
assumptions:'Likelihoods & transfer|Vraisemblances et transfert|Kansen en overdracht|Xác suất và điều kiện chuyển giao',indep:'Each column gives P(+ given H). One mechanism, conditionally independent signals, one use per test, equal error costs. All numbers are invented for teaching.|Chaque colonne donne P(+ sachant H). Mécanisme unique, signaux indépendants sous H, un usage par test, coûts d’erreur égaux. Données fictives.|Elke kolom geeft P(+ gegeven H). Eén oorzaak, conditioneel onafhankelijke signalen, elke test één keer, gelijke foutkosten. Fictieve gegevens.|Mỗi cột cho P(+ khi biết H). Một cơ chế, tín hiệu độc lập có điều kiện, mỗi phép thử một lần, mọi sai lầm cùng chi phí. Toàn bộ số liệu là giả lập.',
pathTitle:'Decision tree|Arbre de décision|Beslisboom|Cây quyết định',stop:'Stop|Arrêt|Stop|Dừng',approve:'Approve|Approuver|Goedkeuren|Phê duyệt',defer:'Defer|Reporter|Uitstellen|Hoãn',cancel:'Cancel|Annuler|Annuleren|Hủy',positive:'Positive|Positif|Positief|Dương tính',negative:'Negative|Négatif|Negatief|Âm tính',review:'Review the next test.|Examinez le test proposé.|Beoordeel de volgende test.|Xem xét phép thử được đề xuất.',approved:'Choose a simulated signal.|Choisissez un signal simulé.|Kies een gesimuleerd signaal.|Chọn tín hiệu mô phỏng.',deferred:'Deferred. Beliefs unchanged.|Reporté. Probabilités inchangées.|Uitgesteld. Kansen ongewijzigd.|Đã hoãn. Xác suất giữ nguyên.',
locked:'Reset to edit the scenario.|Réinitialisez pour modifier le scénario.|Herstart om te wijzigen.|Đặt lại lượt để sửa kịch bản.',evidence:'Current beliefs|Probabilités actuelles|Huidige kansen|Xác suất hiện tại',export:'Export JSON|Exporter JSON|JSON opslaan|Xuất JSON',synthetic:'Synthetic examples only|Simulations uniquement|Alleen simulaties|Chỉ dùng ví dụ mô phỏng',score:'Selected signals cannot establish calibration.|Les signaux choisis ne valident pas la calibration.|Gekozen signalen bewijzen geen kalibratie.|Tín hiệu tự chọn không kiểm chứng được độ hiệu chuẩn.',
invalid:'Use weights from 0 to 100 with a positive sum and λ from 0 to 1.|Poids de 0 à 100, somme positive et λ entre 0 et 1.|Gewichten van 0 tot 100 met positieve som en λ van 0 tot 1.|Trọng số từ 0 đến 100, tổng dương và λ từ 0 đến 1.'
}
const names=[
['Textiles|Textiles|Textiel|Dệt may','Fibre damage|Fibres endommagées|Vezelschade|Hỏng sợi xơ','Weave distortion|Armure déformée|Weefvervorming|Biến dạng dệt','Weak interface|Interface faible|Zwak grensvlak|Liên kết yếu','Yarn strength|Résistance du fil|Garensterkte|Độ bền sợi','Weave imaging|Imagerie du tissage|Weefselbeeld|Ảnh cấu trúc dệt','Conditioned coupon|Éprouvette conditionnée|Geconditioneerd proefstuk|Mẫu đã điều hòa','Dry coupon|Éprouvette sèche|Droog proefstuk|Mẫu khô','Replicate on new batches in another lab.|Répéter sur de nouveaux lots dans un autre laboratoire.|Herhaal op nieuwe batches in een ander lab.|Lặp lại trên lô mới ở phòng thử nghiệm khác.'],
['Batteries|Batteries|Batterijen|Pin','Calendar ageing|Vieillissement calendaire|Kalenderveroudering|Lão hóa theo thời gian','Cycle wear|Usure cyclique|Cyclische slijtage|Hao mòn chu kỳ','Contact loss|Perte de contact|Contactverlies|Mất tiếp xúc','Storage check|Test de stockage|Opslagtest|Kiểm tra lưu kho','Cycle trace|Profil cyclique|Cyclusprofiel|Dữ liệu chu kỳ','Contact check|Test de contact|Contacttest|Đo tiếp xúc','Voltage screen|Tension|Spanningsmeting|Đo điện áp','Validate on separate cell lots with matched histories.|Valider sur des lots distincts à historique comparable.|Valideer op aparte partijen met vergelijkbaar gebruik.|Kiểm định trên lô pin độc lập có lịch sử tương đương.'],
['Manufacturing|Production|Productie|Sản xuất','Tool wear|Usure outil|Slijtage|Mòn dụng cụ','Gauge drift|Dérive du capteur|Meetdrift|Trôi cảm biến','Feed variation|Variation du débit|Aanvoervariatie|Biến động cấp liệu','Tool inspection|Contrôle outil|Inspectie|Kiểm tra dụng cụ','Reference gauge|Étalon|Referentiemeter|Đo chuẩn','Feed trace|Courbe de débit|Aanvoerprofiel|Dữ liệu cấp liệu','Vibration|Vibration|Trilling|Rung động','Check with an independent gauge on a second line.|Vérifier sur une autre ligne avec un étalon indépendant.|Controleer op een tweede lijn met een aparte meter.|Kiểm tra bằng thiết bị độc lập trên dây chuyền khác.'],
['Education|Éducation|Onderwijs|Giáo dục','Concept gap|Lacune théorique|Begripslacune|Hổng khái niệm','Tool reliance|Dépendance à l’outil|Toolafhankelijkheid|Phụ thuộc công cụ','Language barrier|Obstacle linguistique|Taalbarrière|Rào cản ngôn ngữ','Concept item|Question de fond|Begripsvraag|Câu hỏi khái niệm','Unaided task|Tâche sans aide|Zonder hulp|Bài tự làm','Reworded item|Reformulation|Herformulering|Đề diễn đạt lại','Transfer task|Transfert|Toepassing|Bài vận dụng','Use unseen tasks in a later cohort and review fairness.|Utiliser de nouvelles tâches dans une autre cohorte et vérifier l’équité.|Gebruik nieuwe taken in een volgend cohort en toets eerlijkheid.|Dùng bài mới với khóa sau và đánh giá công bằng.'],
['Water networks|Réseaux d’eau|Waternetten|Mạng nước','Leak|Fuite|Lek|Rò rỉ','Meter bias|Biais du compteur|Meterafwijking|Lệch đồng hồ','Demand shift|Variation de demande|Vraagwijziging|Thay đổi nhu cầu','Acoustic survey|Contrôle acoustique|Akoestische test|Khảo sát âm','Meter check|Étalonnage|Metertest|Đối chiếu đồng hồ','Demand audit|Audit de la demande|Vraaganalyse|Rà soát nhu cầu','Flow screen|Contrôle du débit|Debiettest|Đo lưu lượng','Replicate on separate districts and seasons.|Répéter sur d’autres secteurs et saisons.|Herhaal in andere wijken en seizoenen.|Lặp lại tại khu vực khác và mùa khác.']]
let lang=Math.max(0,languages.indexOf(new URLSearchParams(location.search).get('lang')))
let d=0,events=[],historyLog=[],stage='review',snapshot
const tr=s=>s.split('|')[lang], t=k=>tr(copy[k]), name=i=>tr(names[d][i]), test=i=>i<0?t('stop'):name(i+4)
const fmt=x=>x.toFixed(5),pct=x=>(100*x).toFixed(2)+'%'
const table=(heads,rows,focus=-1)=>'<table><tr>'+heads.map(h=>'<th>'+h+'</th>').join('')+'</tr>'+rows.map((r,i)=>'<tr class="'+(i===focus?'focus':'')+'">'+r.map(a=>'<td>'+a+'</td>').join('')+'</tr>').join('')+'</table>'
function localise(){
 document.documentElement.lang=$('lang').value=languages[lang]
 document.querySelectorAll('[data-t]').forEach(x=>x.textContent=t(x.dataset.t))
 $('scenario').innerHTML=names.map((a,i)=>'<option value="'+i+'">'+tr(a[0])+'</option>').join('')
 $('scenario').value=d
 for(let i=0;i<3;i++)$('h'+i).textContent=name(i+1)
 render()
}
function setup(i,legacy=false){
 d=i
 const p=legacy?TK.prior:TK.models[i].prior
 p.forEach((v,j)=>$('p'+j).value=Math.round(100*v))
 $('price').value=legacy ? .03 : .01
 $('budget').value=legacy?6:4
 $('pick').value='dp'
 localise()
}
function drawTree(a){
 if(a.i<0)return '<span class="leaf">'+t('stop')+' → '+name(a.label+1)+'</span>'
 return '<span class="node">'+test(a.i)+'</span><ul>'+[1,0].map(s=>'<li><b class="'+(s?'yes':'no')+'">'+(s?'+ ':'− ')+pct(s?a.q:1-a.q)+'</b> · '+drawTree(s?a.yes:a.no)+'</li>').join('')+'</ul>'
}
function chart(e,p,b,used,l){
 const end=Math.max(.16,l*1.1), N=80, val=[[],[]]
 for(let j=0;j<=N;j++)['greedy','dp'].forEach((m,k)=>val[k].push(e.solve(p,b,end*j/N,used,m).root.J))
 const low=Math.max(0,Math.min(...val.flat())-.02),high=Math.max(...val.flat())+.02
 const y=v=>145-128*(v-low)/(high-low)
 let s='<svg viewBox="0 0 480 178" role="img" aria-label="'+t('pricePlot')+'"><g font-size="12" fill="#435962">'
 for(let i=0;i<=4;i++){
   let v=low+(high-low)*i/4
   s+='<path stroke="#dbe4e4" d="M47 '+y(v)+'h420"/><text x="0" y="'+(y(v)+4)+'">'+v.toFixed(3)+'</text><text x="'+(46+104*i)+'" text-anchor="middle" y="166">'+(i*end/4).toFixed(2)+'</text>'
 }
 val.forEach((a,i)=>s+='<polyline stroke="'+(i?'#006c5d':'#bc651f')+'" stroke-width="'+(i?2.8:5)+'" '+(i?'stroke-dasharray="6 3"':'')+' fill="none" points="'+a.map((v,j)=>(47+420*j/N)+','+y(v)).join(' ')+'"/>')
 $('plot').innerHTML=s+'<path d="M'+(47+420*l/end)+' 9v137" stroke="#142b34" stroke-width="2"/></g></svg>'
 $('at').textContent='λ = '+l
 $('plot').onclick=ev=>{
   if(events.length)return
   const r=$('plot').getBoundingClientRect()
   $('price').value=Math.min(1,Math.max(0,Math.min(1,((ev.clientX-r.left)/r.width*480-47)/420))*end).toFixed(4)
   render()
 }
}
function render(){
 const m=TK.models[d],budget=+$('budget').value,price=$('price').valueAsNumber
 const w=[0,1,2].map(i=>$('p'+i).valueAsNumber),total=w.reduce((x,y)=>x+y)
 const invalid=!(total>0&&w.every(x=>x>=0&&x<=100)&&price>=0&&price<=1)
 $('err').textContent=invalid?t('invalid'):''
 $('output').hidden=invalid
 if(invalid)return
 const prior=w.map(x=>x/total),e=TK.engine(m,prior),state=e.replay(historyLog,budget),{p,used,spent,brier}=state,b=budget-spent
 const dp=e.solve(p,b,price,used),g=e.solve(p,b,price,used,'greedy').root,a=dp.root,mode=$('pick').value
 const choice=mode==='dp'?a:g
 snapshot={synthetic:true,version:2,model:m,prior,budget,penalty:price,mode,events,history:historyLog,result:state,stage,remaining:{greedy:g,dp:a}}
 document.querySelectorAll('#controls input,#controls select,#preset,#legacy').forEach(x=>x.disabled=!!events.length)
 $('pick').disabled=stage!=='review'
 $('curtain').textContent=events.length?t('locked'):''
 $('cards').innerHTML=[g,a].map((x,i)=>'<section class="panel"><b>'+t(i?'dp':'greedy')+'</b><div class="big">'+fmt(x.J)+'</div><b>'+test(x.i)+'</b><small>'+t('error')+' '+fmt(x.error)+' · '+t('cost')+' '+x.cost.toFixed(3)+'</small></section>').join('')+'<section class="panel"><b>'+t('gap')+'</b><div class="big">'+fmt(Math.max(0,g.J-a.J))+'</div><small>'+t('diff')+'</small></section>'
 const rows=e.plan(p,b,price,used).sort((a,b)=>a.i-b.i)
 $('table').innerHTML=table([t('test'),t('cost'),'P(+)',t('net'),'Q'],rows.map(r=>{
   const v=dp.actions.find(x=>x.i===r.i)
   return [test(r.i),r.cost,v?pct(r.q):'—',v?fmt(r.net):'—',v?fmt(v.J):'—']
 }),a.i)
 $('assume').innerHTML=table([t('test'),...p.map((_,j)=>name(j+1))],m.L.map((x,j)=>[test(j),...x.map(pct)]))
 $('validation').textContent=name(8)
 $('path').innerHTML=drawTree(choice)
 $('stage').textContent=stage==='deferred'?t('deferred'):choice.i===-1?t('stop'):t(stage)
 $('buttons').innerHTML=''
 const keys=stage==='deferred'||choice.i<0?[]:stage==='approved'?['positive','negative','cancel']:['approve','defer']
 keys.forEach((k,i)=>{
   const u=document.createElement('button');u.id=k;u.className=i?'':'primary';u.textContent=t(k)
   u.onclick=()=>{
     events.push({action:k,i:choice.i,mode,forecast:choice.q,objective:choice.J})
     if(k==='positive'||k==='negative')historyLog.push({i:choice.i,signal:k==='positive'})
     stage=k==='approve'?'approved':k==='defer'?'deferred':'review'
     render()
   }
   $('buttons').append(u)
 })
 $('bars').innerHTML=p.map((v,i)=>'<div class="row"><span>'+name(i+1)+'</span><b>'+pct(v)+'</b></div><div class="bar"><div style="width:'+100*v+'%"></div></div>').join('')
 $('risk').textContent=t('error')+' '+fmt(TK.risk(p))+' · '+t('budget')+' '+b+'/'+budget
 $('log').innerHTML=events.map(x=>'<li>'+t(x.action)+' · '+test(x.i)+' · '+t(x.mode)+'</li>').join('')
 $('brier').textContent=brier===null?'':'Brier '+fmt(brier)+' · '+t('score')
 chart(e,p,b,used,price)
}
$('save').onclick=()=>{
 const a=document.createElement('a');a.download='tex-know.json'
 a.href=URL.createObjectURL(new Blob([JSON.stringify(snapshot,null,2)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
$('budget').innerHTML=Array.from({length:9},(_,i)=>'<option>'+i+'</option>').join('')
$('scenario').onchange=()=>setup(+$('scenario').value)
$('legacy').onclick=()=>setup(0,true)
$('preset').onclick=()=>setup(0)
$('reset').onclick=()=>{stage='review';events=[];historyLog=[];render()}
$('lang').onchange=()=>{lang=languages.indexOf($('lang').value);localise()}
for(const id of ['price','p0','p1','p2','budget','pick'])$(id).oninput=render
const preset=new URLSearchParams(location.search).get("scenario")
setup(Math.max(0,TK.models.findIndex(m=>m.id===preset)),preset==="readme")
