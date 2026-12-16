{
const ORDER=Object.keys(RESP),ids=Object.keys(M);
const col=m=>`var(--${m.r[0]})`;
const pips=d=>`<span class="pips" title="Difficulty ${d} of 5">Level${[1,2,3,4,5].map(i=>`<i class="${i<=d?'on':''}"></i>`).join('')}</span>`;
const srcShort=m=>m.src.length?'From '+m.src.map(c=>SRC[c][0]).join(', '):'General knowledge';
let st={r:'',t:[],q:'',sort:'s',hide:false,cmp:[]};
try{Object.assign(st,JSON.parse(localStorage.getItem('emc-state')||'{}'))}catch(e){}
/* shared links: ?r=count&t=zero,re sets the ticks, then the address is tidied */
const canShare=(()=>{try{return /^https?:$/.test(location.protocol)&&window.top===window}catch(e){return false}})();
try{const u=new URLSearchParams(location.search);if(u.has('r')||u.has('t')){st.r=u.get('r')||'';st.t=(u.get('t')||'').split(',').filter(Boolean);st.q='';history.replaceState(null,'',location.pathname+location.hash)}}catch(e){}
st.cmp=(st.cmp||[]).filter(id=>M[id]);if(st.r&&!RESP[st.r])st.r='';st.t=(st.t||[]).filter(t=>TAGS[t]);
const save=()=>{try{localStorage.setItem('emc-state',JSON.stringify(st))}catch(e){}};
const $=id=>document.getElementById(id);
/* sheets add one history entry, so the phone Back button closes the sheet instead of leaving the site; focus goes back to what opened it */
let opener=null,pushed=false;
const showOv=()=>{if(ov.hidden)opener=document.activeElement;ov.hidden=false};
const setHash=h=>{if(location.hash===h)return;try{if(!pushed&&!ov.hidden){history.pushState(null,'',h);pushed=true}else history.replaceState(null,'',h)}catch(e){try{history.replaceState(null,'',h)}catch(e2){}}};
const deck=$('deck'),tooldeck=$('tooldeck'),classicdeck=$('classicdeck'),tdeck=$('tdeck'),ov=$('ov'),sheet=$('sheet'),tray=$('tray');

const TIP={rv:'you surveyed the same sites several times in a short period (e.g. 3 visits in one season), so a model can tell how often you miss animals. Measured the same plots or animals again over time? That is Grouped data (and maybe Nearby times are alike) instead.',det:'an animal can be there but go unseen, so a 0 may not mean absent.',zero:'more zeros than a Poisson or negative binomial would expect.',od:'the counts vary more than a Poisson model allows.',re:'observations come in groups (sites, ponds, animals, years) that are more alike inside than between.',nl:'the effect of a predictor bends instead of following a straight line.',cyc:'a predictor that wraps around, like day of year or compass direction.',sp:'sites close together are more alike than sites far apart.',tm:'values close in time are more alike than values far apart.',gaps:'missing years or unequal time steps in a series.',step:'something happened at a known time (a dam removal, a new law) and you want its effect.',trunc:'zero can never appear in your data (only infected fish, group sizes).',cens:'some values are only known as below or above a limit (a detection limit, a study end).',spread:'your question is about the spread or the extremes, not just the average.',eff:'samples differ in effort, time or area, so raw counts are not comparable.',obs:'your measurements or counts have error on top of the real change.',po:'you only have records of where the species was found, no confirmed absences.',many:'several predictors move together, so the model struggles to separate them.'};
$('fresp').insertAdjacentHTML('beforeend',ORDER.map(k=>`<button class="chip" data-r="${k}" style="--c:var(--${k})"><i></i>${RESP[k]}</button>`).join(''));
/* common ticks first; on phones the rest fold behind a "More" button */
const COMMON=['rv','det','zero','od','re','nl','sp','tm','eff'],TORD=[...COMMON.filter(k=>TAGS[k]),...Object.keys(TAGS).filter(k=>!COMMON.includes(k))];
$('ftags').insertAdjacentHTML('beforeend',TORD.map(k=>`<button class="chip${COMMON.includes(k)?'':' xtra'}" data-g="${k}" title="${TIP[k]}">${TAGS[k]}</button>`).join('')+`<button class="moretags" id="moretags" aria-expanded="false">More ticks (${TORD.length-COMMON.length}) ▾</button>`);
$('moretags').addEventListener('click',e=>{e.stopPropagation();const f=$('ftags'),o=f.classList.toggle('open');e.currentTarget.setAttribute('aria-expanded',o);e.currentTarget.textContent=o?'Fewer ticks ▴':`More ticks (${TORD.length-COMMON.length}) ▾`});
const jpCheck=()=>{const jp=$('jump'),r=$('count').getBoundingClientRect();jp.hidden=!(jp.dataset.on&&r.top>innerHeight-40)};
addEventListener('scroll',jpCheck,{passive:true});addEventListener('resize',jpCheck);
$('jump').addEventListener('click',()=>$('count').scrollIntoView({behavior:'smooth',block:'start'}));
$('q').value=st.q;$('sort').value=st.sort;$('hide').checked=st.hide;

const tagList=m=>m.h.length?m.h.map(t=>`<span class="tag">${TAGS[t]}</span>`).join(''):'<span class="tag">The simple case</span>';
const cardHTML=id=>{const m=M[id];return `<article class="card${m.deck?' '+m.deck:''}" data-id="${id}" style="--c:${col(m)}">
<div class="top"><div><small>${m.r.map(r=>RESP[r]).join(' · ')}${m.deck==='tool'?'<span class="badge">Toolbox</span>':m.deck==='classic'?'<span class="badge">Classic test</span>':''}</small><h3>${m.n}</h3></div><svg viewBox="0 0 44 44" aria-hidden="true">${ICON[m.r[0]]}</svg></div>
<div class="body"><p class="comb" hidden></p><p class="w">${m.w}</p><div><span class="lbl">Handles</span><span class="tags">${tagList(m)}</span></div><div class="weak"><span class="lbl">Weak spot</span><p>${m.br}</p></div><p class="srcl">${srcShort(m)}</p></div>
<div class="foot">${pips(m.d)}<button class="cmp" data-c="${id}">Compare</button></div>
<button class="open" data-o="${id}" aria-label="Open ${m.n}"></button></article>`};
const mainIds=ids.filter(id=>!M[id].deck),toolIds=ids.filter(id=>M[id].deck==='tool'),classicIds=ids.filter(id=>M[id].deck==='classic');
deck.innerHTML=mainIds.map(cardHTML).join('')+'<div class="empty" id="empty" hidden>No card ticks every box. Try removing one tick, or open a decision card below.</div>';
tooldeck.innerHTML=toolIds.map(cardHTML).join('');
classicdeck.innerHTML=classicIds.map(cardHTML).join('');
const LIDS=Object.keys(LEARN);
$('ldeck').innerHTML=[1,2,3].map(v=>`<h3 class="lvl">${LVL[v]}</h3><div class="lgrid">${LIDS.filter(k=>LEARN[k].lvl===v).map(k=>`<button class="lcard" data-lesson="${k}"><span class="num">Lesson ${LIDS.indexOf(k)+1}</span><h3>${LEARN[k].n}</h3><p>${LEARN[k].w}</p></button>`).join('')}</div>`).join('');
$('ddeck').innerHTML=Object.entries(DEC).map(([k,d])=>`<button class="dcard" data-h="${k}"><span class="warn">Decide</span><h3>${d.n}</h3><p>${d.intro.replace(/\s*<details[\s\S]*<\/details>/,'')}</p></button>`).join('');
tdeck.innerHTML=TRAPS.map(t=>`<article class="trap" id="trap-${TRAPS.indexOf(t)}" data-t="${t.t}"><span class="warn">Trap</span><span class="lit" hidden></span><h3>${t.n}</h3><p><span class="lbl">Symptom</span>${t.sym}</p><p><span class="lbl">Why it matters</span>${t.why}</p><p><span class="lbl">How to spot it</span>${t.spot}</p><span class="lbl">Cards that fix it</span><div class="fixes">${t.fix.map(f=>`<button data-o="${f}">${M[f].n}</button>`).join('')}${t.help?`<button data-h="${t.help}">Help me decide</button>`:''}</div><p class="src" style="color:#c9b8aa;margin-top:8px">${t.src.map(c=>SRC[c][0]).join(', ')}</p></article>`).join('');

const fits=m=>(!st.r||m.r.includes(st.r))&&st.t.every(t=>m.h.includes(t));
const score=m=>(st.r&&m.r.includes(st.r)?(m.r[0]===st.r?1.5:1):0)+st.t.filter(t=>m.h.includes(t)).length;
const hit=m=>{const q=st.q.trim().toLowerCase();return !q||[m.n,m.a,m.w,m.use,m.fun,m.pkg,m.br,m.code,srcShort(m)].join(' ').toLowerCase().includes(q)};
/* v13 combine hints: which ticked boxes a base card could take on as a standard add-on from another card */
function addons(m,id){
 const miss=st.t.filter(t=>!m.h.includes(t));if(!miss.length||m.deck)return null;
 const g=COMB.groups.find(g=>g.cards.includes(id));if(!g)return null;
 const resp=st.r||m.r[0],out=[];
 for(const t of miss){
  if(!g.add.includes(t))return null;
  if(COMB.only[t]&&!COMB.only[t].includes(resp))return null;
  const [c,ph]=(g.over&&g.over[t])||(COMB.byresp[t]&&COMB.byresp[t][resp])||COMB.addon[t];
  if(c===id)return null;out.push([t,c,ph]);
 }
 return out;
}
function draw(){
 document.querySelectorAll('#fresp .chip').forEach(b=>b.setAttribute('aria-pressed',b.dataset.r===st.r));
 document.querySelectorAll('#ftags .chip').forEach(b=>b.setAttribute('aria-pressed',st.t.includes(b.dataset.g)));
 const sorted=[...ids].sort((a,b)=>{const A=M[a],B=M[b];if(st.sort==='a')return A.n.localeCompare(B.n);if(st.sort==='d')return A.d-B.d||A.n.localeCompare(B.n);return ORDER.indexOf(A.r[0])-ORDER.indexOf(B.r[0])||A.d-B.d});
 let n=0,nt=0,nk=0;
 const active=!!(st.r||st.t.length||st.q.trim());
 const near={};if(st.t.length){let best=9;mainIds.forEach(id=>{const m=M[id];if(fits(m)||!hit(m)||(st.r&&!m.r.includes(st.r)))return;const a=addons(m,id);if(a&&a.length<=2){near[id]=a;best=Math.min(best,a.length)}});Object.keys(near).forEach(id=>{if(near[id].length>best)delete near[id]})}
 const close3={};if(st.t.length&&!Object.keys(near).length&&!mainIds.some(id=>fits(M[id])&&hit(M[id]))){mainIds.filter(id=>hit(M[id])&&(!st.r||M[id].r.includes(st.r))).map(id=>[id,st.t.filter(t=>M[id].h.includes(t)).length]).filter(x=>x[1]>0||st.r).sort((a,b)=>b[1]-a[1]||M[a[0]].d-M[b[0]].d).slice(0,3).forEach(([id])=>close3[id]=1)}
 /* best fit first: cards built for the ticked response, then the simplest */
 const rk={};if(active&&st.sort==='s')ids.filter(id=>fits(M[id])&&hit(M[id])).sort((a,b)=>{const A=M[a],B=M[b],pa=st.r&&A.r[0]!==st.r?1:0,pb=st.r&&B.r[0]!==st.r?1:0;return pa-pb||A.d-B.d||sorted.indexOf(a)-sorted.indexOf(b)}).forEach((id,j)=>rk[id]=j);
 let nn=0;
 sorted.forEach((id,i)=>{const el=document.querySelector(`.card[data-id="${id}"]`),m=M[id],ok=fits(m)&&hit(m),nr=!ok&&(near[id]||close3[id]);nn+=!!nr;el.style.order=!active?i:ok?(rk[id]??i):nr?500+i:1000+Math.round((st.t.length+2-score(m))*200)+i;el.classList.toggle('off',!ok&&!nr);el.classList.toggle('near',!!nr);el.hidden=st.hide&&!ok&&!nr;
  const cb=el.querySelector('.comb');if(cb){cb.hidden=!nr;if(nr)cb.innerHTML=near[id]?`<b>Combine:</b> ${nr.map(([t,c,ph])=>`add ${ph}, see <button data-o="${c}">${M[c].n}</button>`).join('; ')}`:(()=>{const hs=st.t.filter(t=>m.h.includes(t)).map(t=>TAGS[t].toLowerCase()),no=st.t.filter(t=>!m.h.includes(t)).map(t=>TAGS[t].toLowerCase());return `<b>Closest:</b> ${hs.length?'handles '+hs.join(', ')+', but ':''}not ${no.join(', ')}`})()}if(m.deck==='tool')nt+=ok;else if(m.deck==='classic')nk+=ok;else n+=ok;el.querySelector('.cmp').setAttribute('aria-pressed',st.cmp.includes(id))});
 $('empty').hidden=!!n||!!nn;$('empty').style.order=-1;$('empty').innerHTML=(nk||nt)?`No main card ticks every box, but ${[nk&&`<a href="#classicdeck">${nk} classic test${nk>1?'s':''}</a>`,nt&&`<a href="#tooldeck">${nt} toolbox card${nt>1?'s':''}</a>`].filter(Boolean).join(' and ')} below ${nk+nt>1?'do':'does'}.`:'No card ticks every box. Try removing one tick, or open a decision card below.';
 const what=[st.r&&RESP[st.r].toLowerCase(),...st.t.map(t=>TAGS[t].toLowerCase())].filter(Boolean);
 $('count').textContent=n?`${n} of ${mainIds.length} cards fit${what.length?' '+what.join(', '):''}${nn?` · ${nn} more if you combine`:''}`:nn&&Object.keys(near).length?`No single card ticks every box: ${nn} card${nn>1?'s':''} fit if you combine`:nn?`No card covers this mix yet: the ${nn} closest card${nn>1?'s are':' is'} first`:(nk||nt)?'Only the decks below fit':'No model card fits all of that yet';
 $('tcount').textContent=`Toolbox deck · ${nt} of ${toolIds.length} fit`;
 $('kcount').textContent=`Classic tests deck · ${nk} of ${classicIds.length} fit`;
 let nhot=0;tdeck.querySelectorAll('.trap').forEach(t=>{const ks=(t.dataset.t||'').split(' ').filter(k=>k&&(st.t.includes(k)||st.r===k));t.classList.toggle('hot',ks.length>0);nhot+=ks.length>0;t.style.order=ks.length?0:1;
  const l=t.querySelector('.lit');l.hidden=!ks.length;if(ks.length)l.textContent='Lit by your tick: '+ks.map(k=>TAGS[k]||RESP[k]).join(', ')});
 const hotT=TRAPS.map((t,i)=>[t,i]).filter(([t])=>(t.t||'').split(' ').some(k=>k&&(st.t.includes(k)||st.r===k)));
 const ta=$('trapalert');ta.hidden=!hotT.length;
 if(hotT.length)ta.innerHTML=`⚠ ${hotT.length} trap${hotT.length>1?'s':''} to watch for with this data: ${hotT.map(([t,i])=>`<button data-trap="${i}">${t.n}</button>`).join(', ')}`;
 const ntr=$('n-traps');if(ntr)ntr.textContent=hotT.length?`${hotT.length} lit`:TRAPS.length;
 const ts=$('trapstatus');if(ts)ts.textContent=(st.r||st.t.length)?(nhot?`${nhot} trap${nhot>1?'s':''} lit by your ticks.`:'None of your ticks lights a trap. The traps without a tick (like Blind AIC) apply to every model.'):'';
 tray.hidden=!st.cmp.length;upCheck();
 tray.innerHTML=`<b>Compare</b>${st.cmp.map(id=>`<span class="slot">${M[id].n}<button data-x="${id}" aria-label="Remove ${M[id].n}">×</button></span>`).join('')}${st.cmp.length<3?`<span style="font-size:14px;opacity:.8">Pick up to ${3-st.cmp.length} more</span>`:''}<button class="go" id="go" ${st.cmp.length<2?'disabled style="opacity:.5"':''}>Compare ${st.cmp.length} cards</button>`;
 const jp=$('jump');jp.dataset.on=active&&n?'1':'';jp.textContent=n?`See ${n} matching card${n>1?'s':''} ↓`:'';jpCheck();
 const sh=$('sharelink');if(sh)sh.hidden=!(canShare&&(st.r||st.t.length));
 const tipT=st.t[st.t.length-1];$('ftip').hidden=!tipT;if(tipT)$('ftip').innerHTML=`<b>${TAGS[tipT]}:</b> ${TIP[tipT]}`;
 save();
}
const li=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
function openCard(id){
 const m=M[id];if(!m)return;
 sheet.style.setProperty('--c',col(m));
 const src=(m.src.length?`<p>From your course: ${m.src.map(c=>SRC[c][1]).join('; ')}.</p>`:'')+(m.gk.length?`<p class="src" style="margin-top:6px">General knowledge, not from your lectures: ${m.gk.join('; ')}.</p>`:(m.src.length?'':'<p>General knowledge, not from your lectures.</p>'));
 sheet.innerHTML=`<div class="top"><div><small>${m.r.map(r=>RESP[r]).join(' · ')}${m.deck==='tool'?' · Toolbox deck':m.deck==='classic'?' · Classic test':''} · also called ${m.a}</small><h2 id="stitle">${m.n}</h2><p>${m.w}</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="sec"><h3>Use it when</h3><p>${m.use}</p></div>
 ${m.fam&&M[m.fam]?`<div class="sec"><h3>Special case of</h3><div class="rel"><button data-o="${m.fam}" style="--c:${col(M[m.fam])}">${M[m.fam].n}</button></div></div>`:''}
 ${(()=>{const kids=ids.filter(k=>M[k].fam===id);return kids.length?`<div class="sec"><h3>Classic tests that are this model</h3><div class="rel">${kids.map(k=>`<button data-o="${k}" style="--c:${col(M[k])}">${M[k].n}</button>`).join('')}</div></div>`:''})()}
 ${m.learn.length?`<div class="sec"><h3>Learn first</h3><div class="rel">${m.learn.map(k=>`<button class="helpbtn" data-lesson="${k}">Lesson ${Object.keys(LEARN).indexOf(k)+1}: ${LEARN[k].n}</button>`).join('')}</div></div>`:''}
 ${m.dec.length?`<div class="sec"><h3>How to decide</h3><div class="rel">${m.dec.map(k=>`<button class="helpbtn" data-h="${k}">${DEC[k].n}</button>`).join('')}</div></div>`:''}
 <div class="sec"><h3>Handles</h3><div class="tags">${tagList(m)} ${pips(m.d)}</div></div>
 <div class="sec"><h3>Assumes</h3>${li(m.as_)}</div>
 <div class="sec"><h3>Breaks when</h3><p>${m.br}</p></div>
 <div class="sec"><h3>How to check it</h3><p>${m.chk}</p></div>
 <div class="sec"><h3>In R</h3><div><pre><code id="code"></code></pre><button class="copy" id="copy" data-id="${id}">Copy code</button> <span class="src">Package: ${m.pkg}</span><p class="rbhint">New to R? <button class="linkbtn" data-rb="${RB_FOR[id]||'tour'}">R Basics: ${RB[RB_FOR[id]||'tour'].n}</button></p></div></div>
 ${EXAMPLES[id]?exHTML(EXAMPLES[id]):''}
 ${[['Simpler',r=>M[r].d<m.d],['Same level',r=>M[r].d===m.d],['More complex',r=>M[r].d>m.d]].map(([h,f])=>{const l=m.rel.filter(r=>M[r]).filter(f);return l.length?`<div class="sec"><h3>${h}</h3><div class="rel">${l.map(r=>`<button data-o="${r}" style="--c:${col(M[r])}">${M[r].n}</button>`).join('')}</div></div>`:''}).join('')}
 <div class="sec"><h3>Did you know?</h3><p class="funbox">${m.fun}</p></div>
 <div class="sec"><h3>Source</h3><div class="src">${src}<p style="margin-top:8px"><button class="linkbtn" data-fb="${id}">Spotted an error on this card? Tell us</button></p></div></div>`;
 $('code').textContent=m.code;
 showOv();sheet.querySelector('.x').focus();
 setHash('#card-'+id);
}
function exHTML(x){return `<div class="sec ex"><h3>Worked example<br><small>simulated data</small></h3><div class="exbox"><h4>${x.t}</h4><p>${x.story}</p>${x.fig}<dl class="excode">${x.wcode?`<dt class="w">${x.wl}</dt><dd><code>${esc(x.wcode)}</code></dd>`:''}<dt class="r">${x.rl}</dt><dd><code>${esc(x.rcode)}</code></dd></dl><p class="extake">${x.take}</p></div></div>`}
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
/* quiz mode */
let qz={order:[],i:0,score:0,picked:null,opts:[]};
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
function openQuiz(fresh){
 if(fresh||!qz.order.length){qz={order:shuffle(QUIZ.map((_,i)=>i)),i:0,score:0,picked:null,opts:[]}}
 drawQuiz();showOv();
 setHash('#quiz');
}
function drawQuiz(){
 sheet.style.setProperty('--c','var(--dec)');
 const n=qz.order.length;
 if(qz.i>=n){sheet.innerHTML=`<div class="top"><div><small>Quiz</small><h2 id="stitle">You scored ${qz.score} of ${n}</h2><p>${qz.score>=n*.8?'Ready for the exam.':qz.score>=n*.5?'Good. Open the cards you missed and read their "Breaks when".':'Keep going: each card\'s worked example shows why the choice matters.'}</p></div><button class="x" data-close aria-label="Close">×</button></div><div class="sec"><h3>Again?</h3><div class="rel"><button class="helpbtn" data-quiz="new">New round</button></div></div>`;sheet.querySelector('.x').focus();return}
 const q=QUIZ[qz.order[qz.i]];if(!qz.opts.length)qz.opts=shuffle(q.opts);
 const done=qz.picked!==null;
 const src=q.src.length?`From your course: ${q.src.map(c=>SRC[c][0]).join(', ')}.`:'General knowledge, not from your lectures.';
 sheet.innerHTML=`<div class="top"><div><small>Quiz · scenario ${qz.i+1} of ${n} · score ${qz.score}</small><h2 id="stitle">Which card fits?</h2><p>${q.q}</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="qopts">${qz.opts.map(o=>{const cls=!done?'':o===q.a?' ok':o===qz.picked?' no':' dim';return `<button class="qopt${cls}" data-qa="${o}" style="--c:${col(M[o])}" ${done?'aria-disabled="true"':''}><b>${M[o].n}</b>${done&&(o===q.a||o===qz.picked)?`<span>${q.why[o]}</span>`:''}</button>`}).join('')}</div>
 ${done?`<div class="qnext"><p><b>${qz.picked===q.a?'Right!':'Not quite.'}</b> <button class="linkbtn" data-o="${q.a}">Open the ${M[q.a].n} card</button></p><p class="src">${src}</p><button class="startbtn" data-quiz="next">${qz.i+1<n?'Next scenario':'See my score'}</button></div>`:''}`;
 (sheet.querySelector(done?'[data-quiz="next"]':'.qopt')||sheet.querySelector('.x')).focus();
}
/* decision helper: path is a list of [nodeId, answerIndex] */
let hk='',path=[];
const alab=(t,full)=>{const [a,b]=String(t).split('::');return b?(full?`<span>${a}</span><small>${b}</small>`:`${a} (${b})`):a};
function drawHelp(){
 const d=DEC[hk];let html='',node='a',end=null;
 path.forEach(([nid,ai])=>{const nd=d.nodes[nid],ans=nd.a[ai];html+=`<div class="step done"><h3>${nd.q}</h3><p class="chose">→ ${alab(ans[0])}</p></div>`;if(ans[1].next)node=ans[1].next;else end=ans[1]});
 if(end){
  html+=`<div class="verdict"><p><b>${end.end}</b></p>${end.go&&end.go.length?`<div class="rel">${end.go.filter(g=>M[g]).map(g=>`<button data-o="${g}" style="--c:${col(M[g])}">${M[g].n}</button>`).join('')}</div>`:''}${end.help?`<p style="margin:10px 0 0"><button class="helpbtn" data-h="${end.help}">Next: ${DEC[end.help].n}</button></p>`:''}</div>`;
 }else{
  const nd=d.nodes[node];
  html+=`<div class="step"><h3>${nd.q}</h3>${nd.why?`<p class="why">${nd.why}</p>`:''}<div class="ans">${nd.a.map((a,i)=>`<button data-ans="${node}:${i}">${alab(a[0],1)}</button>`).join('')}</div></div>`;
 }
 if(path.length)html+=`<div><button class="restart" data-back>Back one step</button> · <button class="restart" data-restart>Start again</button></div>`;
 sheet.querySelector('.flow').innerHTML=`<div class="intro">${d.intro}</div>`+html+`<p class="src">From your course: ${d.src.map(c=>SRC[c][1]).join('; ')}.</p>`;
}
function openHelp(k){
 if(k==='start')return openGuide();
 if(!DEC[k])return;hk=k;path=[];
 sheet.style.setProperty('--c','var(--dec)');
 sheet.innerHTML=`<div class="top"><div><small>Decision card</small><h2 id="stitle">${DEC[k].n}</h2></div><button class="x" data-close aria-label="Close">×</button></div><div class="flow"></div>`;
 drawHelp();showOv();sheet.querySelector('.x').focus();
 setHash('#decide-'+k);
}
/* v12 guided start: first question, then short follow-ups picked by the first answer (GUIDE from guide.py) */
let gd={b:'',ans:{},order:[]};
const gQ=(B,k)=>B.qs.find(q=>q.k===k);
const gEff=(q,v)=>v<0?(q.ns??1):v;
function gOk(cond,ans,B){return Object.entries(cond).every(([k,v])=>{if(!(k in ans))return false;const e=gEff(gQ(B,k),ans[k]);return Array.isArray(v)?v.includes(e):e===v})}
function gNext(B,ans){return B.qs.find(q=>!(q.k in ans)&&gOk(q.when,ans,B))}
function gLeft(B,ans){const a={...ans};let n=0,q;while((q=gNext(B,a))){n++;a[q.k]=q.ns??1}return n}
function gResult(B,ans){
 const r=B.rules.find(r=>gOk(r.if,ans,B));const seen=new Set([r.pick]);const also=[];
 r.also.forEach(([c,w])=>{if(!seen.has(c)){seen.add(c);also.push([c,w])}});
 Object.entries(B.alt).forEach(([k,[c,w,opt]])=>{if(k in ans&&ans[k]===(opt??0)&&!seen.has(c)){seen.add(c);also.push([c,w])}});
 return {r,also};
}
function drawGuide(){
 const d=DEC.start,fq=d.nodes.a;let html='';
 const stepDone=(q,lab)=>`<div class="step done"><h3>${q}</h3><p class="chose">→ ${lab}</p></div>`;
 if(!gd.b){
  html+=`<div class="step"><p class="gprog">Question 1 · 3 to 6 short questions in all</p><h3>${fq.q}</h3><div class="ans">${fq.a.map((a,i)=>`<button data-gfirst="${i}">${alab(a[0],1)}</button>`).join('')}</div></div>`;
 }else{
  const B=GUIDE.B[gd.b],fi=GUIDE.first.indexOf(gd.b);
  html+=stepDone(fq.q,alab(fq.a[fi][0]));
  gd.order.forEach(k=>{const q=gQ(B,k),v=gd.ans[k];html+=stepDone(q.q,v<0?'Not sure (treated as '+alab(q.a[gEff(q,v)]).split(' (')[0].toLowerCase()+')':alab(q.a[v]))});
  const q=gNext(B,gd.ans);
  if(q){
   const n=2+gd.order.length,tot=n+gLeft(B,{...gd.ans,[q.k]:q.ns??1});
   html+=`<div class="step"><p class="gprog">Question ${n} of about ${Math.max(tot,n)}</p><h3>${q.q}</h3>${q.why?`<p class="why">${q.why}</p>`:''}<div class="ans">${q.a.map((a,i)=>`<button data-gans="${i}">${alab(a,1)}</button>`).join('')}</div><button class="gns" data-gans="-1">Not sure</button></div>`;
  }else{
   const {r,also}=gResult(B,gd.ans),m=M[r.pick];
   const ns=gd.order.filter(k=>gd.ans[k]<0).map(k=>gQ(B,k).q);
   html+=`<div class="gres"><p class="glbl">Our pick</p>
<button class="gpick" data-o="${r.pick}" style="--c:${col(m)}"><small>${m.r.map(x=>RESP[x]).join(' · ')}</small><b>${m.n}</b><span>${m.w}</span><em>Open the card →</em></button>
<p class="gwhy">${r.why}</p>
${also.length?`<p class="glbl">Also consider</p><ul class="galso">${also.map(([c,w])=>`<li><button data-o="${c}" style="--c:${col(M[c])}">${M[c].n}</button><span>${w}</span></li>`).join('')}</ul>`:''}
${ns.length?`<p class="gnote">You weren't sure about: ${ns.map(x=>`"${x}"`).join(', ')}. We assumed the usual answer. If it turns out otherwise, go back and change it.</p>`:''}
<div class="gacts"><button class="startbtn" data-gfilter>Show similar cards in the deck</button>${B.more.length?`<span class="gmore">Step by step: ${B.more.map(h=>`<button class="helpbtn" data-h="${h}">${DEC[h].n}</button>`).join('')}</span>`:''}</div></div>`;
  }
 }
 if(gd.b)html+=`<div><button class="restart" data-gback>Back one step</button> · <button class="restart" data-grestart>Start again</button></div>`;
 sheet.querySelector('.flow').innerHTML=`<div class="intro">${d.intro}</div>`+html+`<p class="src">Routes follow your course's decision cards (${d.src.map(c=>SRC[c][0]).join(', ')}); each card shows its own sources.</p>`;
}
function openGuide(){
 hk='start';path=[];gd={b:'',ans:{},order:[]};
 sheet.style.setProperty('--c','var(--dec)');
 sheet.innerHTML=`<div class="top"><div><small>Guided start</small><h2 id="stitle">${DEC.start.n}</h2></div><button class="x" data-close aria-label="Close">×</button></div><div class="flow"></div>`;
 drawGuide();showOv();sheet.querySelector('.x').focus();
 setHash('#decide-start');
}
function gScroll(){const s=sheet.querySelector('.flow .step:not(.done),.gres');if(s)s.scrollIntoView({block:'nearest',behavior:'smooth'})}
sheet.addEventListener('click',e=>{
 const f=e.target.closest('[data-gfirst]');if(f){gd={b:GUIDE.first[+f.dataset.gfirst],ans:{},order:[]};drawGuide();gScroll();return}
 const a=e.target.closest('[data-gans]');if(a){const q=gNext(GUIDE.B[gd.b],gd.ans);if(q){gd.ans[q.k]=+a.dataset.gans;gd.order.push(q.k)}drawGuide();gScroll();return}
 if(e.target.closest('[data-gback]')){if(gd.order.length){delete gd.ans[gd.order.pop()]}else gd.b='';drawGuide();return}
 if(e.target.closest('[data-grestart]')){gd={b:'',ans:{},order:[]};drawGuide();return}
 if(e.target.closest('[data-gfilter]')){const B=GUIDE.B[gd.b];st.r=B.resp;const pk=M[gResult(B,gd.ans).r.pick];st.r=pk.r.includes(B.resp)?B.resp:pk.r[0];st.t=[...new Set(gd.order.map(k=>{const q=gQ(B,k),v=gd.ans[k];return v>=0?q.tag[v]:null}).filter(t=>t&&pk.h.includes(t)))];close();draw();setTimeout(()=>document.getElementById('count').scrollIntoView({behavior:'smooth',block:'start'}),50);return}
});
function openLesson(k){
 const L=LEARN[k];if(!L)return;const ks=Object.keys(LEARN),i=ks.indexOf(k),prev=ks[i-1],next=ks[i+1];
 sheet.style.setProperty('--c','var(--dec2)');
 sheet.innerHTML=`<div class="top"><div><small>Learn deck · Lesson ${i+1} of ${ks.length} · ${LVL[L.lvl]}</small><h2 id="stitle">${L.n}</h2><p>${L.w}</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="sec"><h3>In plain words</h3><div><p>${L.plain}</p>${L.fig?FIGS[L.fig]:''}</div></div>
 <div class="sec"><h3>How to read it</h3><ol>${L.read.map(x=>`<li>${x}</li>`).join('')}</ol></div>
 <div class="sec"><h3>From class</h3><p class="funbox">${L.ex}</p></div>
 <div class="sec"><h3>Watch out</h3><p>${L.watch}</p></div>
 <div class="sec"><h3>Try it in R</h3><div><pre><code id="code"></code></pre></div></div>
 ${L.cards.length?`<div class="sec"><h3>Cards that use this</h3><div class="rel">${L.cards.map(c=>`<button data-o="${c}" style="--c:${col(M[c])}">${M[c].n}</button>`).join('')}</div></div>`:''}
 <div class="sec"><h3>Source</h3><div class="src"><p>From your course: ${L.src.map(c=>SRC[c][1]).join('; ')}.</p>${L.gk.length?`<p style="margin-top:6px">General knowledge, not from your lectures: ${L.gk.join('; ')}.</p>`:''}<p style="margin-top:8px"><button class="linkbtn" data-fb="">Spotted an error in this lesson? Tell us</button></p></div></div>
 <div class="lnav">${prev?`<button class="helpbtn" data-lesson="${prev}">← ${LEARN[prev].n}</button>`:'<span></span>'}${next?`<button class="helpbtn" data-lesson="${next}">Next: ${LEARN[next].n} →</button>`:''}</div>`;
 $('code').textContent=L.code;
 showOv();sheet.querySelector('.x').focus();sheet.scrollIntoView({block:'start'});ov.scrollTop=0;
 setHash('#lesson-'+k);
}
function openCompare(){
 const cs=st.cmp.map(id=>M[id]);
 const rows=[['Response',m=>m.r.map(r=>RESP[r]).join(', ')],['Handles',m=>m.h.map(t=>TAGS[t]).join(', ')||'The simple case'],['Difficulty',m=>m.d+' of 5'],['Use it when',m=>m.use],['Assumes',m=>li(m.as_)],['Breaks when',m=>m.br],['How to check',m=>m.chk],['R package',m=>m.pkg],['Source',srcShort]];
 sheet.style.setProperty('--c','var(--forest)');
 sheet.innerHTML=`<div class="top"><div><h2 id="stitle">Side by side</h2><p>${cs.map(m=>m.n).join(' vs ')}</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="ctab"><table><thead><tr><th></th>${cs.map(m=>`<th style="--c:${col(m)}">${m.n}</th>`).join('')}</tr></thead><tbody>${rows.map(([h,f])=>`<tr><th>${h}</th>${cs.map(m=>`<td data-l="${m.n}">${f(m)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 showOv();sheet.querySelector('.x').focus();
}
const escA=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
function openCredits(){
 const codes=Object.entries(SRC).filter(([k])=>k!=='SN').sort((a,b)=>a[1][0].localeCompare(b[1][0],undefined,{numeric:true})).map(([k,v])=>`<li>${escA(v[1])}</li>`).join('');
 sheet.style.setProperty('--c','var(--forest)');
 sheet.innerHTML=`<div class="top"><div><small>About this page</small><h2 id="stitle">Sources &amp; credits</h2><p>Where the content comes from, and what this page is not.</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="sec"><h3>Made by</h3><p>Vincent Saflund, Ecological Modelling 2026.</p></div>
 <div class="sec"><h3>Not official</h3><p><b>This is not an official course resource.</b> It is an unofficial study aid made by students, and the lecturers have not reviewed it. If a card disagrees with your slides or your lecturer, trust the course. Spotted a mistake? <button class="linkbtn" data-fb="">Send feedback</button>.</p></div>
 <div class="sec"><h3>The course</h3><p>Ecological Modelling (2026), taught by Tiago A. Marques. The cards follow the course's terminology, examples and recommendations, and each card says which class it comes from.</p></div>
 <div class="sec"><h3>Guest lectures</h3><p>Species distribution models: A. Zarzo-Arias (Class 7). Distance sampling and density surface models: Miguel Pinto Martins (Class 8).</p></div>
 <div class="sec"><h3>Study notes</h3><p>"Ecological Modelling 101" plain-language study notes by Ana Pedroso, hosted on the <a href="https://tiagoamarques.github.io/EcologicalModelling/" target="_blank" rel="noopener">course website</a>. Cards cite them as "Study notes".</p></div>
 <div class="sec"><h3>Classes cited</h3><ul>${codes}</ul></div>
 <div class="sec"><h3>General knowledge</h3><p>Anything not from the course material is marked "general knowledge" on the card or lesson where it appears, for example most R package suggestions for models the course did not code.</p></div>
 <div class="sec"><h3>R Basics</h3><p>The seven R Basics starter cards are general knowledge, not from the lectures. Their bird survey data (birds.csv) are made up for practice, and the R output shown on them was produced by running the code in R 4.3.3.</p></div>
 <div class="sec"><h3>Worked examples</h3><p>All worked examples use simulated data, so the true answer is known. They are not course data, even when the story borrows a class example.</p></div>
 <div class="sec"><h3>Published work cited</h3><p>From the course: Broman &amp; Woo 2018 (tidy data), Cohen 1994, Silberzahn et al. 2018, Stanton-Geddes et al. 2014, Martin et al. 2005, Royle 2004, MacKenzie et al. 2002, Lobo et al. 2008, Miller et al. 2013, Bouchet et al. 2019, Marques et al. 2019, Langrock et al. 2014, Fieberg et al. 2021, Moore 2016. Other references on the cards (for example Dail &amp; Madsen 2011, Besag 1974, Besag, York &amp; Mollié 1991, Ferrari &amp; Cribari-Neto 2004) are general knowledge.</p></div>
 <div class="sec"><h3>Licence</h3><p>The card and lesson text may be shared and adapted for non-commercial purposes, with credit (<a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener">CC BY-NC 4.0</a>). The code is MIT licensed. Course material quoted here belongs to its authors and is not covered by either licence.</p></div>
 <div class="sec"><h3>How it was made</h3><p>Text and code were drafted with the help of an AI assistant (Claude) and checked against the course material. The R code on every card was run on simulated data in R 4.6.1 (December 2026), and all of it ran, except the two RMark examples, which need the separate Program MARK.</p></div>`;
 showOv();sheet.querySelector('.x').focus();ov.scrollTop=0;setHash('#credits');
}
let cmP=null;
const getCm=()=>{if(!cmP){cmP=(window.claude&&typeof window.claude.use==='function')?Promise.race([window.claude.use('comments').catch(()=>null),new Promise(r=>setTimeout(()=>r(null),10000))]):Promise.resolve(null)}return cmP};
let cmRef=null;
function openFeedback(card){
 const opts=['<option value="">The whole page</option>',...Object.keys(M).sort((a,b)=>M[a].n.localeCompare(M[b].n)).map(k=>`<option value="${k}"${k===card?' selected':''}>${escA(M[k].n)}</option>`)].join('');
 sheet.style.setProperty('--c','var(--acc)');
 sheet.innerHTML=`<div class="top"><div><small>Feedback</small><h2 id="stitle">Flag an error or suggest a card</h2><p>Spotted a mistake, found something hard to follow, or missing a model? Say so.</p></div><button class="x" data-close aria-label="Close">×</button></div>
 <div class="fbform">
  <label>Which card is it about?<select id="fbcard">${opts}</select></label>
  <p class="fbnote">Tips: say what is wrong and what it should say. A class or slide number helps. For a new card, name the model and the kind of data it is for.</p>
  <div id="fbcm"><p class="fbstatus">Checking whether comments work here…</p></div>
  <div id="fbfallback" hidden>
   <p>Comments are not available in this view (for example on a public link, or when you are not signed in). Write your feedback here, copy it, and send it to whoever shared this page with you.</p>
   <label>Your message<textarea id="fbmsg" rows="6" maxlength="2000"></textarea></label>
   <button type="button" class="fbsend" id="fbcopy">Copy message</button><p class="fbstatus" id="fbstatus" role="status"></p>
  </div>
 </div>`;
 showOv();sheet.querySelector('.x').focus();ov.scrollTop=0;
 getCm().then(cm=>{cmRef=cm;const box=$('fbcm');if(!box)return;
  if(cm){box.innerHTML='<button type="button" class="fbsend" id="fbopen">Open the comment box</button><p class="fbnote" style="margin-top:8px">Your comment is pinned to that card and is seen by the page owner and by others who can see comments on this page.</p>'}
  else{box.hidden=true;$('fbfallback').hidden=false}});
}
document.addEventListener('click',e=>{
 if(e.target.id==='fbopen'&&cmRef){
  const card=$('fbcard').value;close();
  let el=card?document.querySelector(`.card[data-id="${card}"]`):null;if(!el||el.hidden)el=document.querySelector('.foot2');
  el.scrollIntoView({block:'center'});
  cmRef.openComposer({element:el}).then(r=>{if(!r||!r.opened)alertLine('Could not open the comment box. Try the comment button in the page toolbar.')},()=>alertLine('Comments are not available here right now.'));
 }
 if(e.target.id==='fbcopy'){const card=$('fbcard').value;const txt=(card?'['+M[card].n+'] ':'')+($('fbmsg').value||'').trim();
  if(!txt.trim()){$('fbstatus').textContent='Write a message first.';return}
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(()=>{$('fbstatus').textContent='Copied. Paste it into a message to whoever shared this page.'},()=>{$('fbmsg').select();$('fbstatus').textContent='Select the text and copy it.'})}
});
function alertLine(t){let n=$('fbtoast');if(!n){n=document.createElement('p');n.id='fbtoast';n.className='fbtoast';n.setAttribute('role','status');document.body.appendChild(n)}n.textContent=t;n.hidden=false;clearTimeout(n._t);n._t=setTimeout(()=>{n.hidden=true},5000)}
document.addEventListener('click',e=>{const tb=e.target.closest('[data-trap]');if(tb){const el=$('trap-'+tb.dataset.trap);if(el){el.scrollIntoView({behavior:'smooth',block:'center'});el.classList.remove('flash');void el.offsetWidth;el.classList.add('flash')}}});
document.addEventListener('click',e=>{const j=e.target.closest('[data-jump]');if(!j)return;
 if(j.dataset.jump==='top'){scrollTo({top:0,behavior:'smooth'});return}
 const el=$(j.dataset.jump);if(el)el.scrollIntoView({behavior:'smooth',block:'start'})});
const navCounts=()=>{const set=(id,v)=>{const n=$(id);if(n)n.textContent=v};
 set('n-main',mainIds.length);set('n-classic',classicIds.length);set('n-tool',toolIds.length);set('n-decide',Object.keys(DEC).length);set('n-traps',TRAPS.length);set('n-learn',Object.keys(LEARN).length);set('n-rb',Object.keys(RB).length)};
navCounts();
if('IntersectionObserver' in window){const secs=['go-main','go-classic','go-tool','go-decide','rbasics','learn','go-traps'].map(id=>$(id)).filter(Boolean);
 const io=new IntersectionObserver(es=>{es.forEach(en=>{if(en.isIntersecting){document.querySelectorAll('.decknav [data-jump]').forEach(b=>{const on=b.dataset.jump===en.target.id;b.setAttribute('aria-current',on);if(on){const w=b.parentElement;w.scrollTo({left:b.offsetLeft-w.clientWidth/2+b.offsetWidth/2,behavior:'smooth'})}})}})},{rootMargin:'-70px 0px -70% 0px'});
 secs.forEach(s=>io.observe(s))}
const close=()=>{if(ov.hidden)return;ov.hidden=true;if(pushed){pushed=false;history.back()}else if(location.hash){try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}}
 if(opener&&opener.isConnected&&opener!==document.body){try{opener.focus({preventScroll:true})}catch(e){}}opener=null};

$('fresp').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b)return;st.r=st.r===b.dataset.r?'':b.dataset.r;draw()});
$('ftags').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b)return;const g=b.dataset.g;st.t=st.t.includes(g)?st.t.filter(x=>x!==g):[...st.t,g];draw()});
$('q').addEventListener('input',e=>{st.q=e.target.value;draw()});
$('sort').addEventListener('change',e=>{st.sort=e.target.value;draw()});
$('hide').addEventListener('change',e=>{st.hide=e.target.checked;draw()});
$('sharelink').addEventListener('click',()=>{const u=new URL(location.pathname,location.href);if(st.r)u.searchParams.set('r',st.r);if(st.t.length)u.searchParams.set('t',st.t.join(','));const url=u.toString().replace(/%2C/g,',');
 const fb=()=>{let i=$('shareurl');if(!i){i=document.createElement('input');i.id='shareurl';i.readOnly=true;i.className='shareurl';i.setAttribute('aria-label','Link to these ticks');$('sharelink').after(i)}i.value=url;i.hidden=false;i.select()};
 if(navigator.clipboard)navigator.clipboard.writeText(url).then(()=>alertLine('Link copied. Anyone who opens it sees the same ticks.'),fb);else fb()});
$('clear').onclick=()=>{st.r='';st.t=[];st.q='';$('q').value='';draw()};
document.addEventListener('click',e=>{
 const c=e.target.closest('[data-c]');if(c){const id=c.dataset.c;st.cmp=st.cmp.includes(id)?st.cmp.filter(x=>x!==id):[...st.cmp,id].slice(-3);draw();return}
 const a=e.target.closest('[data-ans]');if(a){const [nid,i]=a.dataset.ans.split(':');path.push([nid,+i]);drawHelp();return}
 if(e.target.closest('[data-back]')){path.pop();drawHelp();return}
 if(e.target.closest('[data-restart]')){path=[];drawHelp();return}
 const qa=e.target.closest('[data-qa]');if(qa){if(qz.picked===null){qz.picked=qa.dataset.qa;if(qz.picked===QUIZ[qz.order[qz.i]].a)qz.score++;drawQuiz()}return}
 const qq=e.target.closest('[data-quiz]');if(qq){const v=qq.dataset.quiz;if(v==='next'){qz.i++;qz.picked=null;qz.opts=[];drawQuiz()}else openQuiz(v==='new');return}
 const fb=e.target.closest('[data-fb]');if(fb){openFeedback(fb.dataset.fb);return}
 if(e.target.closest('[data-credits]')){openCredits();return}
 const h=e.target.closest('[data-h]');if(h){openHelp(h.dataset.h);return}
 const ls=e.target.closest('[data-lesson]');if(ls){openLesson(ls.dataset.lesson);return}
 const o=e.target.closest('[data-o]');if(o){openCard(o.dataset.o);return}
 const x=e.target.closest('[data-x]');if(x){st.cmp=st.cmp.filter(i=>i!==x.dataset.x);draw();return}
 if(e.target.closest('#go')&&st.cmp.length>1){openCompare();return}
 if(e.target.closest('[data-close]')||e.target===ov)close();
 if(e.target.id==='copy'){const id=e.target.dataset.id;navigator.clipboard?.writeText(M[id]?.code||'').then(()=>{e.target.textContent='Copied'},()=>{e.target.textContent='Select the code to copy'})}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!ov.hidden)close()});
/* R Basics deck: six Level 0 starter lessons, base R, one made-up dataset (RBCSV) */
const RBK=Object.keys(RB);
let rbDone={};try{rbDone=JSON.parse(localStorage.getItem('emc-rb')||'{}')||{}}catch(e){}
const rbQ={};
const rbCards=()=>{$('rbdeck').innerHTML=RBK.map((k,i)=>{const L=RB[k],dn=rbDone[k];return `<button class="lcard rb" data-rb="${k}"><span class="num">Starter card ${i+1}</span><h3>${L.n}</h3><p>${esc(L.w)}</p>${dn!=null?`<span class="rbdone">✓ Quiz done: ${dn} of ${L.quiz.length}</span>`:''}</button>`}).join('')};
const rbRows=RBCSV.trim().split('\n').map(l=>l.split(','));
const rbBtns='<div class="rbbtns"><button type="button" data-rbdl>Download birds.csv</button><button type="button" data-rbcsv>Copy CSV text</button></div><textarea class="rbta" readonly hidden aria-label="birds.csv as text"></textarea>';
$('rbdata').innerHTML=`<h3>Practice data: birds.csv</h3><p>Every starter card uses the same made-up bird survey: ${rbRows.length-1} sites, one row each.</p>
<dl class="rbcols"><dt>site</dt><dd>site name, S01 to S30</dd><dt>habitat</dt><dd>forest, farmland or town</dd><dt>trees</dt><dd>tree cover, % of the site (2 missing)</dd><dt>birds</dt><dd>number of birds counted</dd><dt>woodpecker</dt><dd>1 = a woodpecker was seen, 0 = not</dd></dl>
${rbBtns}<details><summary>See all ${rbRows.length-1} rows</summary><div class="rbtab"><table><thead><tr>${rbRows[0].map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${rbRows.slice(1).map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details><p class="src">Made up for practice (simulated in R). General knowledge, not from your lectures.</p>`;
rbCards();
const rbDLP=(window.claude&&typeof window.claude.use==='function')?window.claude.use('downloads').catch(()=>null):Promise.resolve(null);
let rbDL=null;rbDLP.then(x=>{rbDL=x});
const rbFallback=b=>{const ta=b.closest('.rbbtns').nextElementSibling;ta.value=RBCSV;ta.hidden=false;ta.focus();ta.select()};
function rbDownload(b){
 if(rbDL){rbDL.save({filename:'birds.csv',data:RBCSV}).then(()=>alertLine('birds.csv saved. Move it into your course folder.'),e=>{if(e&&e.code==='declined')return;alertLine('Download is not available here. Copy the text below, paste it into Notepad and save it as birds.csv.');rbFallback(b)});return}
 try{const u=URL.createObjectURL(new Blob([RBCSV],{type:'text/csv'})),a=document.createElement('a');a.href=u;a.download='birds.csv';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000);alertLine('Downloading birds.csv. Nothing happened? Use "Copy CSV text" instead.')}catch(e){rbFallback(b)}
}
function rbQuizHTML(k){
 const L=RB[k],st2=rbQ[k];let right=0,done=0;
 const qs=L.quiz.map((q,qi)=>{const pk=st2.p[qi],ord=st2.o[qi];if(pk!=null){done++;if(pk===q.a)right++}
  return `<div class="rbq"><p>${qi+1}. ${q.q}</p>${ord.map(oi=>{const cls=pk==null?'':oi===q.a?' ok':oi===pk?' no':' dim';return `<button type="button" class="rbopt${cls}" data-rbq="${k}:${qi}:${oi}" ${pk!=null?'aria-disabled="true"':''}>${pk!=null&&oi===q.a?'✓ ':pk!=null&&oi===pk?'✗ ':''}${esc(q.opts[oi])}</button>`}).join('')}${pk!=null?`<p class="rbwhy"><b>${pk===q.a?'Right!':'Not quite.'}</b> ${q.why}</p>`:''}</div>`}).join('');
 return qs+`<p class="rbscore" role="status">${done===L.quiz.length?`You got ${right} of ${L.quiz.length}. ${right===L.quiz.length?'Well done!':'Read the explanations, then try the code yourself.'}`:`${done} of ${L.quiz.length} answered`}</p>`;
}
function openRB(k){
 const L=RB[k];if(!L)return;const i=RBK.indexOf(k),prev=RBK[i-1],next=RBK[i+1];
 rbQ[k]={p:L.quiz.map(()=>null),o:L.quiz.map(q=>shuffle(q.opts.map((_,j)=>j)))};
 sheet.style.setProperty('--c','var(--rb)');
 const step=(s,j)=>`<div class="sec rbstep"><h3><span class="rbn">${j+1}</span>${s.t}</h3><div>${s.say?`<p>${s.say}</p>`:''}${s.dl?rbBtns:''}${s.code?`<pre><code>${esc(s.code)}</code></pre><button class="copy" data-rbcopy="${k}:${j}">Copy code</button>`:''}${s.out?`<span class="rblab">${s.code?'R prints':'In the file'}</span><pre class="rbout"><code>${esc(s.out.replace(/^\n+|\s+$/g,''))}</code></pre>`:''}${s.fig?`${['hist','box','scatter'].includes(s.fig)?'<span class="rblab">R draws</span>':''}${RBFIGS[s.fig]}`:''}${s.fig2?`<span class="rblab">How code travels</span>${RBFIGS[s.fig2]}`:''}${s.mean?`<p class="rbmean"><b>What it means.</b> ${s.mean}</p>`:''}</div></div>`;
 const keep=[...L.cards.map(c=>`<button data-o="${c}" style="--c:${col(M[c])}">${M[c].n}</button>`),...L.learn.map(x=>`<button class="helpbtn" data-lesson="${x}">Learn: ${LEARN[x].n}</button>`)].join('');
 sheet.innerHTML=`<div class="top"><div><small>R Basics · Level 0 · Starter card ${i+1} of ${RBK.length} · General knowledge</small><h2 id="stitle">${L.n}</h2><p><b>Goal:</b> ${L.goal}</p></div><button class="x" data-close aria-label="Close">×</button></div>
 ${L.steps.map(step).join('')}
 <div class="sec"><h3>Common mistake</h3><div class="rbmis"><b>${L.mistake.t}</b><pre><code>${esc(L.mistake.code)}</code></pre>${L.mistake.err?`<span class="rblab">R says</span><pre class="rbout err"><code>${esc(L.mistake.err)}</code></pre>`:''}<p><b>Fix:</b> ${L.mistake.fix}</p></div></div>
 <div class="sec"><h3>Mini-quiz</h3><div class="rbquiz" id="rbquiz">${rbQuizHTML(k)}</div></div>
 ${keep?`<div class="sec"><h3>Keep going</h3><div class="rel">${keep}</div></div>`:''}
 <div class="sec"><h3>Source</h3><div class="src"><p>General knowledge, not from your lectures. The bird data are made up for practice. Base R only: no extra packages needed.</p><p style="margin-top:8px"><button class="linkbtn" data-fb="">Spotted an error on this card? Tell us</button></p></div></div>
 <div class="lnav">${prev?`<button class="helpbtn" data-rb="${prev}">← ${RB[prev].n}</button>`:'<span></span>'}${next?`<button class="helpbtn" data-rb="${next}">Next: ${RB[next].n} →</button>`:`<button class="helpbtn" data-jump-learn>Next: the Learn deck →</button>`}</div>`;
 showOv();sheet.querySelector('.x').focus();ov.scrollTop=0;
 setHash('#r-'+k);
}
document.addEventListener('click',e=>{
 const r=e.target.closest('[data-rb]');if(r){openRB(r.dataset.rb);return}
 const q=e.target.closest('[data-rbq]');if(q){const [k,qi,oi]=q.dataset.rbq.split(':');const s2=rbQ[k];if(!s2||s2.p[+qi]!=null)return;s2.p[+qi]=+oi;$('rbquiz').innerHTML=rbQuizHTML(k);
  if(s2.p.every(x=>x!=null)){rbDone[k]=s2.p.filter((x,j)=>x===RB[k].quiz[j].a).length;try{localStorage.setItem('emc-rb',JSON.stringify(rbDone))}catch(e2){}rbCards()}
  const nb=$('rbquiz').querySelectorAll('.rbq')[+qi];if(nb){const w=nb.querySelector('.rbwhy');if(w)w.scrollIntoView({block:'nearest',behavior:'smooth'})}return}
 const c=e.target.closest('[data-rbcopy]');if(c){const [k,j]=c.dataset.rbcopy.split(':');const code=RB[k].steps[+j].code;(navigator.clipboard?navigator.clipboard.writeText(code):Promise.reject()).then(()=>{c.textContent='Copied'},()=>{c.textContent='Select the code to copy'});return}
 if(e.target.closest('[data-rbdl]')){rbDownload(e.target.closest('[data-rbdl]'));return}
 const v=e.target.closest('[data-rbcsv]');if(v){(navigator.clipboard?navigator.clipboard.writeText(RBCSV):Promise.reject()).then(()=>alertLine('Copied. Paste it into Notepad (or TextEdit as plain text) and save it as birds.csv.'),()=>rbFallback(v));return}
 if(e.target.closest('[data-jump-learn]')){const go=()=>$('learn').scrollIntoView({behavior:'smooth',block:'start'});const wasPushed=pushed;close();if(wasPushed){addEventListener('popstate',()=>setTimeout(go,30),{once:true});setTimeout(go,400)}else setTimeout(go,30)}
});
const route=()=>{const h=location.hash;if(!h||h==='#'){if(!ov.hidden){pushed=false;close()}}else if(h.startsWith('#card-')&&M[h.slice(6)])openCard(h.slice(6));else if(h.startsWith('#decide-')&&DEC[h.slice(8)])openHelp(h.slice(8));else if(h.startsWith('#lesson-')&&LEARN[h.slice(8)])openLesson(h.slice(8));else if(h.startsWith('#r-')&&RB[h.slice(3)])openRB(h.slice(3));else if(h==='#quiz')openQuiz();else if(h==='#credits')openCredits();else if(h==='#feedback')openFeedback('')};
addEventListener('hashchange',route);
draw();route();
}

/* v11.2 floating back-to-top button: shows after scrolling, sits above the compare tray */
function upCheck(){const u=document.getElementById('upbtn');if(!u)return;u.hidden=scrollY<600;u.style.bottom=tray.hidden?'':(tray.offsetHeight+14)+'px'}
const upb=document.getElementById('upbtn');
addEventListener('scroll',upCheck,{passive:true});addEventListener('resize',upCheck);
upb.addEventListener('click',()=>{scrollTo({top:0,behavior:'smooth'});upb.blur()});
