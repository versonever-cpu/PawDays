/* Claude round 23 (2026-11-17): owner's 21:5x iPhone feedback (section A) and the round-23 training plan (section B),
   see docs/CLAUDE_ROUND_20261117G.md. Appended after CLAUDE ROUND 22 (node scripts/sync_claude_round23.cjs);
   no existing app.js line changes. */

/* ===== A. Owner feedback 11/17 21:5x ===== */
/* A1. Every stand-alone "編輯 / Edit" button becomes a pencil icon button (same action, same accessible name). */
function r23EditIcons(root){if(!root)return;
 for(const b of root.querySelectorAll('button:not([data-r23-icon])')){const t=(b.textContent||'').replace(/\s+/g,' ').trim();
  if(!/^(?:✏️\s*)?(?:編輯|Edit)$/.test(t)||b.closest('summary'))continue;
  const label=uiCopy('編輯','Edit');b.dataset.r23Icon='1';b.classList.add('r23-edit-icon');b.setAttribute('aria-label',label);b.title=label;b.innerHTML='<span aria-hidden="true">✏️</span>'}}
/* A2. One frame only: a <details> whose <summary> already draws its own frame loses its outer frame. */
function r23OneFrame(root){if(!root)return;
 for(const d of root.querySelectorAll('details:not([data-r23-frame])')){const s=d.querySelector(':scope>summary');if(!s)continue;d.dataset.r23Frame='1';
  const ds=getComputedStyle(d),ss=getComputedStyle(s);if(parseFloat(ds.borderTopWidth)>0&&parseFloat(ss.borderTopWidth)>0)d.classList.add('r23-one-frame')}}
/* A3. Pinned notes: an amber "warning" text colour picked against the actual background of every theme (contrast ≥ 4.5),
   so it never matches the black/white greeting text. */
function r23Rgb(c){const m=String(c).match(/[\d.]+/g);return m&&m.length>=3?m.slice(0,4).map(Number):null}
function r23Lum([r,g,b]){const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)}
function r23Contrast(a,b){const x=r23Lum(a),y=r23Lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)}
function r23Hex(h){return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]}
function r23Bg(el){for(let e=el;e;e=e.parentElement){const c=r23Rgb(getComputedStyle(e).backgroundColor);if(c&&(c[3]===undefined||c[3]>0.5))return c.slice(0,3)}return [255,255,255]}
function r23PinColour(){for(const b of document.querySelectorAll('#screen .r17-pin-btn')){const bg=r23Bg(b),dark=r23Lum(bg)<0.3;
  const ramp=dark?['#ffbf47','#ffcd6b','#ffd98f','#ffe6b8']:['#8a4b00','#7a4100','#6b3800','#5a2e00'];const pick=ramp.find(h=>r23Contrast(r23Hex(h),bg)>=4.6)||ramp.at(-1);
  if(b.dataset.r23Pin!==pick){b.dataset.r23Pin=pick;b.style.setProperty('--r23-pin',pick)}}}
/* A4. The Home greeting changes every day (same phrase all day). */
const R23_GREET=[['今天也很美好','What a lovely day'],['今天也要好好陪伴','Another day together'],['一起慢慢過今天','Let’s take today slowly'],['今天也辛苦了','Thanks for another day of care'],
 ['每一天都值得記下','Every day is worth keeping'],['小小日常，大大幸福','Small days, big happiness'],['陪伴就是最好的禮物','Being there is the best gift'],['今天也一起加油','Let’s make today a good one'],
 ['慢慢來也沒關係','No need to hurry today'],['今天也是好日子','Today is a good day']];
function r23Greeting(day=localDate()){const [z,e]=R23_GREET[((dayNumber(day)%R23_GREET.length)+R23_GREET.length)%R23_GREET.length];return uiCopy(z,e)}
function r23Greet(){if(meta.tab!=='home')return;const h=document.querySelector('#screen .heading h2');if(!h)return;const t=h.textContent.trim();
 if(!['今天也很美好','Today was a good day too',...R23_GREET.flat()].includes(t))return;const want=r23Greeting();if(t!==want){h.textContent=want;h.dataset.r23Greet='1';h.setAttribute('data-no-translate','')}}
function r23Owner(){try{const s=document.getElementById('screen'),m=document.querySelector('.modal');r23EditIcons(s);r23EditIcons(m);r23OneFrame(s);r23OneFrame(m);r23PinColour();r23Greet()}catch(e){try{insightReport(e)}catch{}}}
let r23Queued=false;
function r23Queue(){if(r23Queued)return;r23Queued=true;queueMicrotask(()=>{r23Queued=false;r23Owner()})}
try{new MutationObserver(()=>r23Queue()).observe(document.body,{childList:true,subtree:true})}catch{}
(function(){if(document.getElementById('r23-css'))return;const s=document.createElement('style');s.id='r23-css';s.textContent=
 ':root:root .r23-edit-icon{min-width:48px;min-height:44px;padding:0 10px;font-size:20px;line-height:1;display:inline-flex;align-items:center;justify-content:center;text-decoration:none}'+
 ':root:root .r23-one-frame{border:0!important;padding:0!important;background:transparent!important}'+
 '#screen .r17-pin-btn .r17-pin-main{color:var(--r23-pin,#8a4b00)}';
 document.head.append(s)})();
r23Owner();

/* ===== B. ROUND 23 (C-R23-F01..F15): a light training plan inside 活動頁 → 🎓 訓練紀錄 (PD30 R18) =====
   Stored with the round-17 cue on this device (plan:{…}); exported by the toolbox 匯出匯入 like the rest.
   Owner-entered practice notes and arithmetic only: no training advice, no scoring of the pet. */
/* Called from the round-17 cleaner, which can run before this block is evaluated: literals and function declarations only. */
function r23CleanPlan(p){if(!p||typeof p!=='object'||Array.isArray(p))return {word:'',hand:'',cat:'',reward:'',steps:[],days:[],log:[],paused:false};
 const str=(v,n)=>typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,n).join(''):'';
 const day=v=>{const s=String(v||'');return validDate(s)&&s>='1990-01-01'&&s<='2100-12-31'?s:null},int=(v,a,b)=>Number.isInteger(v)&&v>=a&&v<=b?v:null;
 return {word:str(p.word,20),hand:str(p.hand,40),cat:str(p.cat,20),reward:str(p.reward,20),
  steps:(Array.isArray(p.steps)?p.steps:[]).map(x=>({t:str(x?.t,40),d:x?.d===true})).filter(x=>x.t).slice(0,10),
  days:[...new Set((Array.isArray(p.days)?p.days:[]).filter(d=>Number.isInteger(d)&&d>=0&&d<=6))].sort(),
  log:(Array.isArray(p.log)?p.log:[]).map(x=>({on:day(x?.on),tries:int(x?.tries,1,99),ok:int(x?.ok,0,99),note:str(x?.note,80)})).filter(x=>x.on&&(x.tries===null&&x.ok===null||x.tries&&x.ok!==null&&x.ok<=x.tries)).slice(-60),
  paused:p.paused===true}}
const R23_DAYS=[['日','Sun'],['一','Mon'],['二','Tue'],['三','Wed'],['四','Thu'],['五','Fri'],['六','Sat']];
const R23_CATS=[['基本口令','Basics'],['生活禮儀','Manners'],['才藝','Tricks']],R23_REWARDS=[['零食','Treats'],['玩具','Toy'],['稱讚摸摸','Praise']];
const R23_TEMPLATES={'坐下':['手拿零食在鼻子前','慢慢往頭上方移動','屁股坐下立刻給獎勵','加上口令「坐下」'],'Sit':['Hold a treat at the nose','Move it slowly over the head','Reward the moment it sits','Add the word “Sit”'],
 '握手':['先會坐下','輕碰前腳','抬腳就給獎勵','加上口令「握手」'],'Shake':['Start from Sit','Touch a front paw','Reward any lift','Add the word “Shake”'],
 '趴下':['先會坐下','零食往地板拉','手肘貼地就給獎勵','加上口令「趴下」'],'Down':['Start from Sit','Lure the treat to the floor','Reward elbows down','Add the word “Down”'],
 '等待':['坐下後說「等」','退一步再回來獎勵','慢慢拉長時間','慢慢拉長距離'],'Stay':['Say “Stay” from Sit','Step back, return, reward','Build up time','Build up distance'],
 '過來':['蹲低叫名字','往後退讓牠跟上','到身邊就給獎勵','換到有干擾的地方'],'Come':['Crouch and call the name','Step back so it follows','Reward on arrival','Practise with distractions']};
const r23Live={sort:'default',confirm:''};
function r23T(z,e){return uiCopy(z,e)}
function r23Plan(x){return x.plan||r23CleanPlan(null)}
function r23Rate(l){return l.tries?Math.round(l.ok/l.tries*100):0}
/* F07: consecutive practice days ending today or yesterday. */
function r23Streak(log){const days=new Set(log.map(l=>l.on));let d=localDate();if(!days.has(d))d=addDays(d,-1);let n=0;while(days.has(d)){n++;d=addDays(d,-1)}return n}
/* F02: average success of the last three sessions against the three before. */
function r23Trend(log){const s=log.filter(l=>l.tries).sort((a,b)=>a.on.localeCompare(b.on));if(s.length<6)return null;const avg=a=>Math.round(a.reduce((t,l)=>t+r23Rate(l),0)/a.length);const now=avg(s.slice(-3)),before=avg(s.slice(-6,-3));return {now,before,d:now-before}}
function r23Today(){return new Date(localDate()+'T12:00:00').getDay()}
function r23Week(list){const from=r17Monday(localDate());let n=0;const cues=new Set();for(const x of list)for(const l of r23Plan(x).log)if(l.on>=from){n++;cues.add(x.id)}return {n,cues:cues.size}}
function r23Due(list){const t=r23Today();return list.filter(x=>x.status!=='done'&&!r23Plan(x).paused&&r23Plan(x).days.includes(t))}
function r23Find(id){const pet=r17NeedPet(),d=r17Read(),x=r17PetData(d,pet).tricks.find(i=>i.id===id);if(!x)throw Error(r23T('找不到這個指令，可能已刪除','That cue no longer exists'));x.plan=r23Plan(x);return {pet,d,x}}
/* Tricks sheet additions: week summary (F15), sort (F13), per-cue plan button, days-since line (F08), paused mark (F12), Activity switch (F06). */
r17TricksSheet=(function(base){return function(...a){const r=base.apply(this,a);try{r23Decorate()}catch(e){r17Report(e)}return r}})(r17TricksSheet);
function r23Decorate(){const host=document.querySelector('.modal [data-r17-sheet]'),pet=currentPet();if(!host||!pet||!host.querySelector('[data-r17-trick-count]'))return;
 const pd=r17PetView(pet),list=pd.tricks,w=r23Week(list),box=host.querySelector('[data-r17-tricks]');
 host.querySelector('[data-r17-trick-count]').insertAdjacentHTML('afterend','<p class="caption" data-r23-week>'+esc(r23T('本週練習 '+w.n+' 次、'+w.cues+' 個指令','This week: '+w.n+(w.n===1?' session':' sessions')+', '+w.cues+(w.cues===1?' cue':' cues')))+'</p>'+
  (list.length>=2?'<div class="segmented r23-sort" role="group" aria-label="'+esc(r23T('排序','Sort'))+'">'+[['default','預設','Default'],['recent','最近練習','Recent'],['most','最常練習','Most']].map(([k,z,e])=>'<button type="button" data-action="r23Sort" data-id="'+k+'" aria-pressed="'+(r23Live.sort===k)+'">'+esc(r23T(z,e))+'</button>').join('')+'</div>':'')+
  '<label class="reminder-toggle r23-show"><span>'+esc(r23T('在活動頁顯示「今天要練」（預設關）','Show “Practise today” on Activity (off by default)'))+'</span><input type="checkbox" role="switch" data-r23-show'+(pd.r23Show?' checked':'')+'></label>');
 if(!box)return;const rows=[...box.querySelectorAll('[data-r17-trick]')],last=x=>r23Plan(x).log.reduce((m,l)=>l.on>m?l.on:m,x.last||'');
 const order=r23Live.sort==='recent'?list.slice().sort((a,b)=>last(b).localeCompare(last(a))):r23Live.sort==='most'?list.slice().sort((a,b)=>(b.count+r23Plan(b).log.length)-(a.count+r23Plan(a).log.length)):list;
 for(const x of order){const row=rows.find(r=>r.dataset.r17Trick===x.id);if(!row)continue;box.append(row);const p=r23Plan(x),text=row.querySelector('.r17-contact-text'),l=last(x);
  if(p.paused){row.dataset.r23Paused='1';text?.insertAdjacentHTML('beforeend','<small data-r23-paused>'+esc(r23T('⏸ 暫停練習中','⏸ Paused'))+'</small>')}
  else if(l&&x.status!=='done'){const n=dayNumber(localDate())-dayNumber(l);if(n>=7)text?.insertAdjacentHTML('beforeend','<small data-r23-gap>'+esc(r23T('已經 '+n+' 天沒練','Not practised for '+n+' days'))+'</small>')}
  const acts=row.querySelector('.r17-contact-actions');acts?.insertAdjacentHTML('beforeend','<button type="button" class="button outline" data-action="r23Plan" data-id="'+esc(x.id)+'">'+esc(r23T('📋 計畫','📋 Plan'))+'</button>')}}
document.addEventListener('change',e=>{const t=e.target;if(!t?.matches?.('[data-r23-show]'))return;try{const pet=r17NeedPet(),d=r17Read(),pd=r17PetData(d,pet);if(t.checked)pd.r23Show=true;else delete pd.r23Show;r17Save(d);toast(r23T(t.checked?'活動頁會顯示今天要練的指令':'活動頁不再顯示今天要練',t.checked?'Activity now shows today’s cues':'Activity no longer shows today’s cues'),'success')}catch(err){toast(err.message,'warning')}});
/* Per-cue plan sheet (F01, F02, F03, F04, F05, F07, F09, F10, F11, F12, F14). */
function r23Chips(name,opts,val,max){const vals=opts.map(o=>r23T(o[0],o[1])),own=val&&!vals.includes(val);
 return '<div class="r17-chips" role="radiogroup">'+['',...vals].map(v=>'<label class="r17-chip"><input type="radio" name="'+name+'" value="'+esc(v)+'"'+((v===val&&!own)?' checked':'')+'><span>'+esc(v||r23T('不填','Skip'))+'</span></label>').join('')+
  '<label class="r17-chip"><input type="radio" name="'+name+'" value="__custom"'+(own?' checked':'')+'><span>✏️ '+esc(r23T('自填','Custom'))+'</span></label></div><input class="input r17-custom" name="'+name+'_custom" maxlength="'+max+'" value="'+esc(own?val:'')+'" placeholder="'+esc(r23T('自己填寫','Type your own'))+'"'+(own?'':' hidden')+'>'}
function r23PlanSheet(id){const {pet,x}=r23Find(id),p=x.plan,t=r23Trend(p.log),streak=r23Streak(p.log),logs=p.log.map((l,i)=>({...l,i})).sort((a,b)=>b.on.localeCompare(a.on)).slice(0,10),tpl=R23_TEMPLATES[x.name];r23Live.confirm='';
 const html='<p class="caption">'+esc(r23T('自己的練習筆記：步驟、每週哪幾天練、每次試幾次成功幾次。只是記錄，不是訓練建議。','Your own practice notes: steps, which days to practise, tries and successes. Records only, not training advice.'))+'</p>'+
  '<p class="r23-stats" data-r23-stats>'+esc(r23T('連續練習 '+streak+' 天 · 共記 '+p.log.length+' 次',streak+(streak===1?'-day':'-day')+' streak · '+p.log.length+(p.log.length===1?' session':' sessions')+' logged'))+'</p>'+
  (t?'<p class="caption '+(t.d>0?'money-pos':t.d<0?'money-neg':'')+'" data-r23-trend>'+esc(t.d===0?r23T('最近 3 次成功率和前 3 次一樣（'+t.now+'%）','Last 3 sessions: same success rate as the 3 before ('+t.now+'%)'):r23T((t.d>0?'▲ ':'▼ ')+'最近 3 次成功率 '+t.now+'%（前 3 次 '+t.before+'%）',(t.d>0?'▲ ':'▼ ')+'Last 3 sessions '+t.now+'% (the 3 before '+t.before+'%)'))+'</p>':'')+
  '<h4 class="r17-h">'+esc(r23T('記一次練習','Log a session'))+'</h4><form data-form="r23Log" data-id="'+esc(x.id)+'" data-idx="">'+
  '<label class="field">'+esc(r23T('日期','Date'))+'</label><input class="input" type="date" name="on" value="'+localDate()+'" max="'+localDate()+'" min="1990-01-01" required>'+
  '<div class="r23-two"><label><span class="field">'+esc(r23T('試了幾次（可略過）','Tries (optional)'))+'</span><input class="input" name="tries" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick></label><label><span class="field">'+esc(r23T('成功幾次（可略過）','Successes (optional)'))+'</span><input class="input" name="ok" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick></label></div>'+
  '<label class="field">'+esc(r23T('備註（可略過）','Note (optional)'))+'</label><input class="input" name="note" maxlength="80" autocomplete="off">'+
  '<div class="r21-pair"><button type="button" class="button outline" data-action="r23Back">'+esc(r23T('← 回訓練紀錄','← Back to training'))+'</button><button type="submit" class="button">'+esc(r23T('記下這次','Save session'))+'</button></div></form>'+
  (logs.length?'<h4 class="r17-h">'+esc(r23T('最近的練習','Recent sessions'))+'</h4><div class="r17-list" data-r23-logs>'+logs.map(l=>'<div class="entry"><div class="entry-text"><strong>'+esc(l.on+' · '+(l.tries?l.ok+'/'+l.tries+'（'+r23Rate(l)+'%）':r23T('有練習','Practised')))+'</strong>'+(l.note?'<small>'+esc(l.note)+'</small>':'')+'</div><button type="button" class="mini-button" data-action="r23LogEdit" data-id="'+esc(x.id+':'+l.i)+'">'+esc(r23T('編輯','Edit'))+'</button></div>').join('')+'</div>':'')+
  (p.steps.length?'<h4 class="r17-h">'+esc(r23T('步驟（點一下打勾）','Steps (tap to tick)'))+'</h4><div class="r23-steps" data-r23-steps>'+p.steps.map((s,i)=>'<button type="button" class="r17-tick" data-action="r23Step" data-id="'+esc(x.id+':'+i)+'" aria-pressed="'+s.d+'">'+(s.d?'✅ ':'⬜ ')+esc(s.t)+'</button>').join('')+'</div><p class="caption" data-r23-step-count>'+esc(r23T('完成 '+p.steps.filter(s=>s.d).length+'／'+p.steps.length+' 步',p.steps.filter(s=>s.d).length+' of '+p.steps.length+' steps done'))+'</p>':'')+
  '<h4 class="r17-h">'+esc(r23T('計畫設定','Plan settings'))+'</h4><form data-form="r23Plan" data-id="'+esc(x.id)+'">'+
  '<label class="field">'+esc(r23T('口令（可略過）','Verbal cue (optional)'))+'</label><input class="input" name="word" maxlength="20" autocomplete="off" value="'+esc(p.word)+'">'+
  '<label class="field">'+esc(r23T('手勢說明（可略過）','Hand signal (optional)'))+'</label><input class="input" name="hand" maxlength="40" autocomplete="off" value="'+esc(p.hand)+'">'+
  '<p class="field">'+esc(r23T('類別','Category'))+'</p>'+r23Chips('cat',R23_CATS,p.cat,20)+
  '<p class="field">'+esc(r23T('用什麼獎勵','Reward'))+'</p>'+r23Chips('reward',R23_REWARDS,p.reward,20)+
  '<p class="field">'+esc(r23T('每週哪幾天練','Practice days'))+'</p><div class="r23-days">'+R23_DAYS.map(([z,e],i)=>'<label class="r17-chip"><input type="checkbox" name="day_'+i+'"'+(p.days.includes(i)?' checked':'')+'><span>'+esc(r23T(z,e))+'</span></label>').join('')+'</div>'+
  '<label class="field">'+esc(r23T('步驟（一行一步，最多 10 步）','Steps (one per line, up to 10)'))+'</label><textarea class="input" name="steps" rows="4" maxlength="450">'+esc(p.steps.map(s=>s.t).join('\n'))+'</textarea>'+
  (tpl?'<button type="button" class="button outline wide" data-action="r23Template" data-id="'+esc(x.id)+'">'+esc(r23T('📝 帶入「'+x.name+'」常見步驟','📝 Fill common steps for “'+x.name+'”'))+'</button>':'')+
  '<label class="reminder-toggle"><span>'+esc(r23T('暫停練習（先不練，資料保留）','Pause this cue (data kept)'))+'</span><input type="checkbox" role="switch" name="paused"'+(p.paused?' checked':'')+'></label>'+
  '<div class="r21-pair"><button type="button" class="button outline" data-action="r23Back">'+esc(r23T('← 回訓練紀錄','← Back to training'))+'</button><button type="submit" class="button">'+esc(r23T('儲存計畫','Save plan'))+'</button></div></form>'+
  '<button type="button" class="button outline wide" data-action="r23Copy" data-id="'+esc(x.id)+'">'+esc(r23T('📋 複製這個指令的練習摘要','📋 Copy this cue’s practice summary'))+'</button>';
 return r17Modal(r23T(pet.name+'：'+x.name+' 的訓練計畫',pet.name+': plan for '+x.name),html)}
function r23Pick(v,name,max){if(v[name]==='__custom'){const s=r17Text(v[name+'_custom'],max,r23T('自填內容','the custom text'),true);return s}return r17Text(v[name]||'',max,'',false)}
function r23PlanSave(v,form){const {d,x}=r23Find(form.dataset.id),p=x.plan;
 p.word=r17Text(v.word,20,r23T('口令','The cue'),false);p.hand=r17Text(v.hand,40,r23T('手勢說明','The hand signal'),false);p.cat=r23Pick(v,'cat',20);p.reward=r23Pick(v,'reward',20);
 p.days=[0,1,2,3,4,5,6].filter(i=>v['day_'+i]==='on');const lines=String(v.steps||'').split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
 if(lines.length>10)throw Error(r23T('步驟最多 10 步','Up to 10 steps'));if(lines.some(s=>[...s].length>40))throw Error(r23T('每一步最多 40 個字','Each step: at most 40 characters'));
 const old=new Map(p.steps.map(s=>[s.t,s.d]));p.steps=lines.map(t=>({t,d:old.get(t)===true}));p.paused=v.paused==='on';
 r17Save(d);toast(r23T('已儲存計畫','Plan saved'),'success');return r23PlanSheet(x.id)}
function r23LogSave(v,form){const {d,x}=r23Find(form.dataset.id),p=x.plan,idx=form.dataset.idx===''?null:Number(form.dataset.idx);
 // Owner decision 2026-12-22: tries and successes may both be left blank (“we practised”); they stay null, never 0.
 const on=r17Date(v.on,r23T('日期','The date')),blank=k=>String(v[k]??'').trim()==='';
 if(blank('tries')!==blank('ok'))throw Error(r23T('試了幾次和成功幾次請一起填，或都留白','Fill in both tries and successes, or leave both blank'));
 const tries=blank('tries')?null:r17Num(v.tries,1,99,r23T('試了幾次','Tries')),ok=blank('ok')?null:r17Num(v.ok,0,99,r23T('成功幾次','Successes'));
 if(tries!==null&&ok>tries)throw Error(r23T('成功次數不能比試的次數多','Successes cannot be more than tries'));const entry={on,tries,ok,note:r17Text(v.note,80,r23T('備註','The note'),false)};
 if(idx===null){if(p.log.length>=60)p.log.shift();p.log.push(entry);if(x.count<99999)x.count++;if(!x.last||on>x.last)x.last=on}else{if(!p.log[idx])throw Error(r23T('找不到這筆練習','That session no longer exists'));p.log[idx]=entry}
 r17Save(d);toast(r23T(idx===null?'已記下這次練習':'已更新這次練習',idx===null?'Session saved':'Session updated'),'success');return r23PlanSheet(x.id)}
function r23LogForm(ref){const [id,i]=String(ref).split(':'),{pet,x}=r23Find(id),l=x.plan.log[Number(i)];if(!l)return r23PlanSheet(id);const asking=r23Live.confirm===ref;
 return r17Modal(r23T('編輯這次練習','Edit session'),'<form data-form="r23Log" data-id="'+esc(id)+'" data-idx="'+Number(i)+'"><label class="field">'+esc(r23T('日期','Date'))+'</label><input class="input" type="date" name="on" value="'+esc(l.on)+'" max="'+localDate()+'" min="1990-01-01" required>'+
  '<div class="r23-two"><label><span class="field">'+esc(r23T('試了幾次（可略過）','Tries (optional)'))+'</span><input class="input" name="tries" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick value="'+(l.tries??'')+'"></label><label><span class="field">'+esc(r23T('成功幾次（可略過）','Successes (optional)'))+'</span><input class="input" name="ok" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick value="'+(l.ok??'')+'"></label></div>'+
  '<label class="field">'+esc(r23T('備註（可略過）','Note (optional)'))+'</label><input class="input" name="note" maxlength="80" autocomplete="off" value="'+esc(l.note)+'">'+
  '<div class="r21-pair"><button type="button" class="button outline" data-action="r23Plan" data-id="'+esc(id)+'">'+esc(r23T('← 回計畫','← Back to plan'))+'</button><button type="submit" class="button">'+esc(r23T('儲存','Save'))+'</button></div></form>'+
  '<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r23LogDel" data-id="'+esc(ref)+'"'+(asking?' data-confirm="1"':'')+'>'+esc(asking?r23T('再按一次確認刪除','Tap again to delete'):r23T('刪除這次練習','Delete this session'))+'</button></div>')}
function r23LogDel(ref){const [id,i]=String(ref).split(':');if(r23Live.confirm!==ref){r23Live.confirm=ref;return r23LogForm(ref)}r23Live.confirm='';const {d,x}=r23Find(id);x.plan.log.splice(Number(i),1);r17Save(d);toast(r23T('已刪除這次練習','Session deleted'),'success');return r23PlanSheet(id)}
function r23Step(ref){const [id,i]=String(ref).split(':'),{d,x}=r23Find(id),s=x.plan.steps[Number(i)];if(s){s.d=!s.d;r17Save(d)}return r23PlanSheet(id)}
function r23Template(id){const {x}=r23Find(id),tpl=R23_TEMPLATES[x.name];const ta=document.querySelector('.modal form[data-form=r23Plan] [name=steps]');if(!tpl||!ta)return;
 if(ta.value.trim()&&!ta.dataset.r23Ask){ta.dataset.r23Ask='1';toast(r23T('步驟欄已經有內容；再按一次就換成常見步驟','The steps box already has text; tap again to replace it'),'info');return}ta.value=tpl.join('\n');delete ta.dataset.r23Ask;toast(r23T('已帶入，按「儲存計畫」才會存','Filled in; tap “Save plan” to keep it'),'info')}
async function r23Copy(id){const {pet,x}=r23Find(id),p=x.plan,t=r23Trend(p.log),days=p.days.map(i=>r23T(R23_DAYS[i][0],R23_DAYS[i][1])).join(r23T('、',', '));
 const text=[r23T(pet.name+' 的訓練：'+x.name,pet.name+' training: '+x.name),r23T('狀態：','Status: ')+(x.status==='done'?r23T('已學會','Learned'):p.paused?r23T('暫停中','Paused'):r23T('學習中','Learning')),p.word?r23T('口令：','Cue: ')+p.word:'',p.hand?r23T('手勢：','Hand signal: ')+p.hand:'',p.reward?r23T('獎勵：','Reward: ')+p.reward:'',days?r23T('每週練習：','Practice days: ')+days:'',
  p.steps.length?r23T('步驟：','Steps: ')+p.steps.map((s,i)=>(i+1)+'.'+(s.d?'✅':'')+s.t).join(' '):'',r23T('練習紀錄 '+p.log.length+' 次、連續 '+r23Streak(p.log)+' 天',p.log.length+' sessions logged, '+r23Streak(p.log)+'-day streak'),t?r23T('最近 3 次成功率 '+t.now+'%','Last 3 sessions: '+t.now+'%'):''].filter(Boolean).join('\n');
 await r18Copy(text)}
/* F06: Activity page line (only when the owner switched it on). */
function r23ActivityPaint(){const s=document.getElementById('screen'),pet=currentPet();if(!s||!pet||meta.tab!=='walk')return;const pd=r17PetView(pet),old=s.querySelector('[data-r23-today]');
 const due=pd.r23Show&&!isMemorialPet(pet)?r23Due(pd.tricks):[],key=pet.id+'|'+uiCopy('zh','en')+'|'+due.map(x=>x.id+(r23Plan(x).log.some(l=>l.on===localDate())?'y':'n')).join(',');if(old&&old.dataset.key===key)return;old?.remove();if(!pd.r23Show)return;
 const html='<div class="card-note r23-today" data-r23-today data-key="'+esc(key)+'" data-no-translate><p><strong>'+esc(r23T('🎓 今天要練','🎓 Practise today'))+'</strong></p>'+(due.length?due.map(x=>'<p>'+(r23Plan(x).log.some(l=>l.on===localDate())?'✅ ':'⬜ ')+esc(x.name)+'</p>').join(''):'<p>'+esc(r23T('今天沒有排練習。','Nothing planned today.'))+'</p>')+'<button type="button" class="button outline wide" data-action="r17Tricks">'+esc(r23T('打開訓練紀錄','Open training log'))+'</button></div>';
 const panel=s.querySelector('[data-r18-panel=walk]');if(panel)panel.insertAdjacentHTML('afterend',html);else s.insertAdjacentHTML('beforeend',html)}
const R23_ACTIONS={r23Plan:id=>r23PlanSheet(id),r23Back:()=>r17TricksSheet(),r23Sort:id=>{r23Live.sort=['default','recent','most'].includes(id)?id:'default';return r17TricksSheet()},r23LogEdit:ref=>{r23Live.confirm='';return r23LogForm(ref)},r23LogDel:ref=>r23LogDel(ref),r23Step:ref=>r23Step(ref),r23Template:id=>r23Template(id),r23Copy:id=>r23Copy(id)};
const R23_FORMS={r23Plan:(v,f)=>r23PlanSave(v,f),r23Log:(v,f)=>r23LogSave(v,f)};
const r23BaseAction=handleAction,r23BaseSubmit=handleSubmit,r23BaseRender=render;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R23_ACTIONS,action))return R23_ACTIONS[action](id);return r23BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){const type=form?.dataset?.form;if(Object.hasOwn(R23_FORMS,type))return R23_FORMS[type](Object.fromEntries(new FormData(form)),form);return r23BaseSubmit(form,submitter)};
render=function(...args){const r=r23BaseRender.apply(this,args);try{r23ActivityPaint();r23Owner()}catch(e){r17Report(e)}return r};
(function(){const s=document.getElementById('r23-css');if(!s||s.dataset.b)return;s.dataset.b='1';s.textContent+=
 '.r23-two{display:grid;grid-template-columns:1fr 1fr;gap:8px}.r23-two label{display:block}.r23-days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin:6px 0}.r23-days .r17-chip{min-width:0}'+
 '.r23-steps{display:grid;gap:6px;margin:6px 0}.r23-stats{font-weight:800;margin:6px 0}.r23-sort{margin:6px 0}.r23-show{margin:6px 0}.r23-today p{margin:0 0 4px}[data-r23-paused="1"]{opacity:.8}'})();
try{r23ActivityPaint()}catch(e){}
