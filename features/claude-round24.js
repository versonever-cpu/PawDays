/* Claude round 24 (2026-11-17/18): owner 22:3x requests (section A) and the round-24 features (section B),
   see docs/CLAUDE_ROUND_20261118.md. Appended after CLAUDE ROUND 23 (node scripts/sync_claude_round24.cjs);
   no existing app.js line changes. */

/* ===== A1. Pinned notes can carry an in-app reminder (off by default) ===== */
/* Called from the round-17 cleaner, which may run before this block: literals and function declarations only. */
function r24CleanRem(r){if(!r||typeof r!=='object'||Array.isArray(r))return null;const d=String(r.on||'');if(!validDate(d)||d<'1990-01-01'||d>'2100-12-31')return null;
 const t=/^([01]\d|2[0-3]):[0-5]\d$/.test(String(r.at||''))?r.at:'09:00',every=['none','day','week','month'].includes(r.every)?r.every:'none',times=Number.isInteger(r.times)&&r.times>=1&&r.times<=365?r.times:null;
 return {on:d,at:t,every,times}}
function r24Step(day,every,k){if(every==='day')return addDays(day,k);if(every==='week')return addDays(day,7*k);if(every==='month'){const [y,m,d]=day.split('-').map(Number),t=new Date(y,m-1+k,1),last=new Date(t.getFullYear(),t.getMonth()+1,0).getDate();t.setDate(Math.min(d,last));return localDate(t)}return day}
/* Next occurrence on or after today (null when a non-repeating or counted reminder is over). */
function r24Next(rem,today=localDate()){if(!rem)return null;if(rem.every==='none')return rem.on>=today?rem.on:null;
 for(let k=0;k<(rem.times||3700);k++){const d=r24Step(rem.on,rem.every,k);if(d>=today)return d}return null}
function r24RemState(rem,now=new Date()){const today=localDate(now),next=r24Next(rem,today);if(!next){return rem&&rem.every==='none'&&rem.on<today?{st:'past',day:rem.on}:null}
 const hm=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');return {st:next===today?(hm>=rem.at?'due':'today'):'later',day:next}}
function r24RemText(rem){const s=r24RemState(rem);if(!s)return '';const md=s.day.slice(5).replace('-','/');
 return s.st==='due'?uiCopy('🔔 '+rem.at+' 到了','🔔 Due at '+rem.at):s.st==='today'?uiCopy('⏰ 今天 '+rem.at,'⏰ Today '+rem.at):s.st==='past'?uiCopy('⏰ '+md+' '+rem.at+' 已過','⏰ '+md+' '+rem.at+' passed'):uiCopy('⏰ '+md+' '+rem.at,'⏰ '+md+' '+rem.at)}
const R24_EVERY=[['none','不重複','Once'],['day','每天','Daily'],['week','每週','Weekly'],['month','每月','Monthly']];
r17ItemForm=(function(base){return function(ref){const r=base(ref);try{r24PinFields(ref)}catch(e){r17Report(e)}return r}})(r17ItemForm);
function r24PinFields(ref){const [kind,id]=String(ref||'').split(':');if(kind!=='pins')return;const f=document.querySelector('.modal form[data-form=r17Item]');if(!f||f.querySelector('[data-r24-rem]'))return;
 const pet=currentPet(),x=r17PetView(pet).pins.find(p=>p.id===id);if(!x)return;const rem=x.rem||null,on=!!rem;
 const html='<div data-r24-rem><label class="reminder-toggle"><span>'+esc(uiCopy('⏰ 加提醒（預設關）','⏰ Add a reminder (off by default)'))+'</span><input type="checkbox" role="switch" name="rem_on"'+(on?' checked':'')+'></label>'+
  '<div data-r24-rem-fields'+(on?'':' hidden')+'><div class="r23-two"><label><span class="field">'+esc(uiCopy('日期','Date'))+'</span><input class="input" type="date" name="rem_day" min="1990-01-01" max="'+addDays(localDate(),3650)+'" value="'+esc(rem?.on||localDate())+'"></label>'+
  '<label><span class="field">'+esc(uiCopy('時間','Time'))+'</span><input class="input" type="time" name="rem_at" value="'+esc(rem?.at||'09:00')+'"></label></div>'+
  '<p class="field">'+esc(uiCopy('多久一次','How often'))+'</p><div class="r17-chips r24-every" role="radiogroup">'+R24_EVERY.map(([k,z,e])=>'<label class="r17-chip"><input type="radio" name="rem_every" value="'+k+'"'+((rem?.every||'none')===k?' checked':'')+'><span>'+esc(uiCopy(z,e))+'</span></label>').join('')+'</div>'+
  '<label class="field">'+esc(uiCopy('重複幾次（空白＝不限）','How many times (blank = no end)'))+'</label><input class="input" name="rem_times" inputmode="numeric" pattern="[0-9]*" maxlength="3" data-no-quick value="'+(rem?.times||'')+'">'+
  '<p class="caption">'+esc(uiCopy('提醒顯示在首頁這則釘選上，只有打開 App 時看得到；要手機跳通知，請按下面「加到行事曆」。','The reminder shows on this pinned note on Home when you open the app. For a phone alert, use “Add to calendar” below.'))+'</p>'+
  (rem?'<button type="button" class="button outline wide" data-action="r24PinIcs" data-id="'+esc(id)+'">'+esc(uiCopy('📅 加到行事曆','📅 Add to calendar'))+'</button>':'')+'</div></div>';
 const row=f.querySelector('.r17-save-row');if(row)row.insertAdjacentHTML('beforebegin',html);else f.insertAdjacentHTML('beforeend',html);
 f.querySelector('[name=rem_on]').addEventListener('change',e=>{f.querySelector('[data-r24-rem-fields]').hidden=!e.target.checked})}
r17ItemSave=(function(base){return function(v){const [kind,id]=r17ItemRef(v.ref);if(kind!=='pins'||v.rem_on===undefined&&!('rem_day' in v))return base(v);
 let rem=null;if(v.rem_on==='on'){const day=String(v.rem_day||'');if(!validDate(day)||day<'1990-01-01'||day>addDays(localDate(),3650))throw Error(uiCopy('提醒日期不正確','The reminder date is not valid'));
  if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(String(v.rem_at||'')))throw Error(uiCopy('請選提醒時間','Choose a reminder time'));const every=['none','day','week','month'].includes(v.rem_every)?v.rem_every:'none';
  const tr=String(v.rem_times||'').normalize('NFKC').trim();if(tr&&(!/^\d{1,3}$/.test(tr)||+tr<1||+tr>365))throw Error(uiCopy('重複次數請填 1～365','Times must be 1–365'));
  if(every==='none'&&tr&&+tr>1)throw Error(uiCopy('「不重複」只會提醒一次','“Once” reminds only one time'));rem={on:day,at:v.rem_at,every,times:tr?+tr:null}}
 const out=base(v);const d=r17Read(),pet=r17NeedPet(),x=r17PetData(d,pet).pins.find(p=>p.id===id);if(x&&JSON.stringify(x.rem||null)!==JSON.stringify(rem)){if(rem)x.rem=rem;else delete x.rem;r17Save(d)}return out}})(r17ItemSave);
function r24PinIcs(id){const pet=currentPet(),x=r17PetView(pet).pins.find(p=>p.id===id);if(!x?.rem)return;const r=x.rem,dt=r.on.replace(/-/g,'')+'T'+r.at.replace(':','')+'00',esc2=t=>String(t).replace(/\\/g,'\\\\').replace(/[;,]/g,m=>'\\'+m).replace(/\r?\n/g,' ');
 const rule=r.every==='none'?'':'RRULE:FREQ='+({day:'DAILY',week:'WEEKLY',month:'MONTHLY'}[r.every])+(r.times?';COUNT='+r.times:'');
 const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//Pinned//EN','BEGIN:VEVENT','UID:'+uuid()+'@pawdays.local','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').replace(/\.\d+/,''),'DTSTART:'+dt,rule,'SUMMARY:'+esc2(pet.name+'：'+x.text),'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+esc2(x.text),'TRIGGER:PT0M','END:VALARM','END:VEVENT','END:VCALENDAR'].filter(Boolean).join('\r\n')+'\r\n';
 if(typeof supDownload==='function')supDownload('pawdays-pin-'+x.id+'.ics',ics)}
function r24PinPaint(){for(const b of document.querySelectorAll('#screen [data-r17-home-pins] [data-action=r17PinHome]')){const id=String(b.dataset.id).split(':')[1],x=r17PetView(currentPet()).pins.find(p=>p.id===id),t=x?.rem?r24RemText(x.rem):'',old=b.querySelector('[data-r24-when]');
  if((old?.textContent||'')===t)continue;old?.remove();if(!t)continue;const s=r24RemState(x.rem);b.querySelector('.r17-pin-main')?.insertAdjacentHTML('beforeend','<small class="r24-when" data-r24-when data-st="'+s.st+'">'+esc(t)+'</small>');if(s.st==='due')b.dataset.r24Due='1';else delete b.dataset.r24Due}}

/* ===== A2. Home greeting: 45 phrases (10 + 35 new, each with English), a different random-looking pick every day ===== */
const R24_GREET=[...R23_GREET,['今天也好好愛牠','Love them a little more today'],['有你陪著真好','So glad you’re here together'],['一起把今天過好','Let’s make today count'],['今天的毛孩也很可愛','Your pet is lovely today too'],
 ['每天都是新的回憶','Every day is a new memory'],['慢慢走，好好看','Walk slow, look around'],['今天也謝謝你的照顧','Thank you for caring today'],['一點點進步就很棒','A little progress is great'],['日子因為有牠而溫暖','Days are warmer with them'],
 ['今天也一起散散心','Take a breather together today'],['記下今天的小幸福','Note today’s small joys'],['毛孩的今天由你守護','You look after their day'],['今天也要記得喝水','Remember to drink water today'],['平凡的一天也很珍貴','Ordinary days are precious too'],
 ['今天也給牠一個擁抱','Give them a hug today'],['好好休息也是照顧','Rest is care too'],['今天的天氣適合陪伴','Good weather for company'],['一起慢慢變老','Growing old together, slowly'],['今天也在一起','Together again today'],
 ['小步伐，大陪伴','Small steps, big company'],['今天也辛苦你了，主人','Well done today, human'],['每一天都算數','Every day counts'],['把今天收進回憶裡','Keep today in your memories'],['今天也是陪伴日','Another day of being there'],
 ['有牠在，就是好日子','With them, it’s a good day'],['今天也笑一個','Smile today'],['照顧別人前，先照顧自己','Look after yourself too'],['今天也一起努力','Doing our best today'],['一起發現新的小事','Find something new together'],
 ['今天的你也很棒','You’re doing great today'],['謝謝今天也平安','Grateful for a safe day'],['今天也在牠的心裡','You’re in their heart today'],['慢慢記，慢慢愛','Note slowly, love slowly'],['今天也是值得的一天','Today is worth it'],['一起過好每個今天','Make each today good']];
function r24Hash(s){let h=2166136261;for(const c of s){h^=c.codePointAt(0);h=Math.imul(h,16777619)>>>0}return h}
function r24PickDay(day){return r24Hash('pawdays-greet:'+day)%R24_GREET.length}
/* Pseudo-random per date (stable all day), never the same phrase two days running. */
r23Greeting=function(day=localDate()){let i=r24PickDay(day);if(i===r24PickDay(addDays(day,-1)))i=(i+1)%R24_GREET.length;const [z,e]=R24_GREET[i];return uiCopy(z,e)};
const r24BaseGreet=r23Greet;
r23Greet=function(){if(meta.tab!=='home')return;const h=document.querySelector('#screen .heading h2');if(!h)return;const t=h.textContent.trim();
 if(!['今天也很美好','Today was a good day too',...R24_GREET.flat()].includes(t))return;const want=r23Greeting();if(t!==want){h.textContent=want;h.dataset.r23Greet='1';h.setAttribute('data-no-translate','')}};

/* ===== A3. Fund (taken over from GPT's original-currency work, owner 22:3x) ===== */
/* Amount fields in the original-currency sheets get the phone number keyboard. (The shared-expense "I confirmed the currency"
   box stays unticked on purpose: GPT's CC4 design asks the owner to confirm it, and its own test requires that.) */
function r24FcKeyboard(){for(const sheet of document.querySelectorAll('.modal [data-fc-sheet]')){const cur=sheet.querySelector('select[name=currency]')?.value||petCurrency();
  for(const i of sheet.querySelectorAll('input[name=amount],input[name=target]')){const dec=cur==='USD',mode=dec?'decimal':'numeric';
   if(i.inputMode!==mode)i.inputMode=mode;if(i.enterKeyHint!=='done')i.enterKeyHint='done';if(i.dataset.nativeKeypad!=='1')i.dataset.nativeKeypad='1';if(i.dataset.numericInput!=='1'){i.dataset.numericInput='1';i.dataset.r24Kb='1'}
   const st=dec?'0.01':'1';if(i.getAttribute('step')!==st)i.setAttribute('step',st);i.autocomplete='off'}}}
document.addEventListener('change',e=>{if(e.target?.matches?.('.modal [data-fc-sheet] select[name=currency]'))r24FcKeyboard()});
/* A3c. Bug found while taking over (11/17): editing a record from the Fund week overview opens the form with openModal directly,
   so the original-currency guard was never stamped and every save was refused as "changed". Stamp it once when the form appears,
   exactly as the normal entry does. */
function r24FcStamp(){if(meta.mode!=='guest')return;for(const f of document.querySelectorAll('.modal form[data-form=fund],.modal form[data-form=fundEdit]')){if(f._fcNative||f.dataset.r24Fp)continue;f.dataset.r24Fp='1';
  /* Opened without going through handleAction (week overview → openModal('editFund')), so the guard was never stamped. */
  const p=currentPet();if(p)f._fcNative={pet:p.id,currency:petCurrency(),fingerprint:JSON.stringify([meta.state.pets,meta.state.fund_transactions])}}}
function r24Owner(){try{r24PinPaint();r24FcKeyboard();r24FcStamp()}catch(e){try{insightReport(e)}catch{}}}
let r24Queued=false;try{new MutationObserver(()=>{if(r24Queued)return;r24Queued=true;queueMicrotask(()=>{r24Queued=false;r24Owner()})}).observe(document.body,{childList:true,subtree:true})}catch{}
(function(){if(document.getElementById('r24-css'))return;const s=document.createElement('style');s.id='r24-css';s.textContent=
 '.r24-when{display:block;font-size:14px;font-weight:700;margin-top:2px}.r17-pin-btn[data-r24-due] {border-color:var(--r23-pin,#8a4b00)}.r24-every{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.r24-every .r17-chip{min-width:0}';
 document.head.append(s)})();
r24Owner();
/* A3b. Saved expense shortcuts (legacy templates without a currency) work again in guest mode: they only pre-fill the normal
   expense form, which already carries the pet's current currency; the owner checks the amount and taps Save. Auto-recording stays paused. */
async function r24FtUse(id){await ftUse(id);const f=document.querySelector('.modal form[data-form=fund]');if(!f||f.querySelector('[data-r24-ft-note]'))return;
 f.insertAdjacentHTML('afterbegin','<p class="caption card-note" data-r24-ft-note>'+esc(uiCopy('這個捷徑沒有記錄幣別，這次會以 '+moneySymbol(petCurrency())+' 記帳；請確認金額後再按保存。','This shortcut has no saved currency; this entry will be in '+moneySymbol(petCurrency())+'. Check the amount, then tap Save.'))+'</p>')}
const R24_ACTIONS={r24PinIcs:id=>r24PinIcs(id),ftUse:id=>meta.mode==='guest'?r24FtUse(id):r24BaseActionRef(id)};
const r24BaseAction=handleAction,r24BaseRender=render;function r24BaseActionRef(id){return r24BaseAction('ftUse',id)}
handleAction=async function(action,id,...rest){if(Object.hasOwn(R24_ACTIONS,action))return R24_ACTIONS[action](id);return r24BaseAction(action,id,...rest)};
render=function(...args){const r=r24BaseRender.apply(this,args);try{r24Owner()}catch(e){r17Report(e)}return r};

/* A3d. Bug found while taking over (11/18): with CC4 the guest savings goal lives in the original-currency ledger, and the old
   goal check was switched off, so reaching a goal never showed the 🎉 celebration or the 「儲蓄目標達成紀錄」 any more.
   In guest mode with a currency goal, compare the same-currency, tagged balance with that goal and celebrate exactly as before. */
function r24FcGoal(p){const g=(p?.profile_details?.fund_currency_v1?.goals||[]).find(g=>g.currency===petCurrency(p));return g&&g.target_minor>0?g.target_minor:0}
function r24FcBalance(p){const cur=petCurrency(p);let n=0;for(const r of meta.state.fund_transactions||[]){if(r.pet_id!==p.id||r.record_currency!==cur||r.record_withdrawn_at||r.record_fx)continue;const a=Math.abs(Number(r.amount_minor)||0);n+=r.kind==='deposit'?a:r.kind==='expense'?-a:0}return n}
const r24BaseSnapshot=goalSnapshot,r24BaseGoalCheck=goalCheck;
goalSnapshot=function(){const snap=r24BaseSnapshot();if(!snap||meta.mode!=='guest')return snap;const p=currentPet(),g=r24FcGoal(p);return g?{pet:snap.pet,goal:g,balance:r24FcBalance(p),fc:true}:snap};
goalCheck=function(before){if(meta.mode!=='guest'||!before?.fc)return r24BaseGoalCheck(before);
 const p=currentPet(),now=goalSnapshot();if(!p||!now?.fc||before.pet!==now.pet||!(now.goal>0)||now.balance<now.goal)return false;if(before.goal===now.goal&&before.balance>=before.goal)return false;
 const list=goalHistory(p);if(list.some(x=>x.goal_minor===now.goal))return false;const entry={goal_minor:now.goal,balance_minor:now.balance,achieved_at:new Date().toISOString()};
 try{b11Write(goalKey(p),[...list,entry].slice(-50))}catch{}goalCelebrate(p,entry);return true};

/* ===== B. ROUND 24 (C-R24-F01..F15): 🗺️ walking routes on the Activity page (PD30 R19, owner-typed, no GPS) =====
   One tile in the Activity tools panel. Stored on this device per account and pet (pawdays-r24:<scope>); nothing reads location. */
const R24_PREFIX='pawdays-r24:',R24_MAX=30,R24_KINDS=[['公園','Park'],['街道','Streets'],['河堤','Riverside'],['山路','Trail']],R24_TAGS=[['遮蔭','Shade'],['草地','Grass'],['飲水點','Water'],['垃圾桶','Bins'],['狗多','Many dogs'],['車多','Busy traffic'],['階梯','Steps']];
const r24Live={sort:'fav',confirm:'',pickLast:''};
function r24T(z,e){return uiCopy(z,e)}
function r24Scope(){try{return r17Scope()}catch{return 'guest'}}
function r24CleanRoute(x){const s=(v,n)=>typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,n).join(''):'';
 const km=typeof x?.km==='number'&&x.km>0&&x.km<=100?Math.round(x.km*100)/100:null,min=Number.isInteger(x?.min)&&x.min>=1&&x.min<=600?x.min:null,url=s(x?.url,300);
 return {id:s(x?.id,40)||r17Id(),name:s(x?.name,40),kind:s(x?.kind,20),km,min,tags:[...new Set((Array.isArray(x?.tags)?x.tags:[]).map(t=>s(t,20)).filter(Boolean))].slice(0,10),
  note:s(x?.note,200),url:/^https:\/\/[^\s]+$/.test(url)?url:'',fav:x?.fav===true,hidden:x?.hidden===true,uses:(Array.isArray(x?.uses)?x.uses:[]).filter(d=>validDate(String(d))).slice(-100)}}
function r24Read(){try{const raw=JSON.parse(localStorage.getItem(R24_PREFIX+r24Scope())||'null'),d={v:1,pets:{}};if(raw&&typeof raw.pets==='object'&&!Array.isArray(raw.pets))for(const [k,v] of Object.entries(raw.pets).slice(0,200))if(/^[A-Za-z0-9-]{1,80}$/.test(k)&&Array.isArray(v))d.pets[k]=v.map(r24CleanRoute).filter(x=>x.name).slice(0,R24_MAX);return d}catch{return {v:1,pets:{}}}}
function r24Save(d){const live=new Set((meta.state.pets||[]).map(p=>p.id));for(const k of Object.keys(d.pets))if(!d.pets[k].length||(meta.mode==='guest'&&!live.has(k)))delete d.pets[k];
 try{if(Object.keys(d.pets).length)localStorage.setItem(R24_PREFIX+r24Scope(),JSON.stringify(d));else localStorage.removeItem(R24_PREFIX+r24Scope())}catch{throw Error(r24T('這台裝置的儲存空間不足，這次沒有保存','This device is out of storage; nothing was saved'))}render()}
function r24Routes(pet){return r24Read().pets[pet.id]||[]}
function r24Last(x){return x.uses.length?x.uses.reduce((m,d)=>d>m?d:m,''):''}
function r24Ago(day){const n=dayNumber(localDate())-dayNumber(day);return n<=0?r24T('今天','today'):n===1?r24T('昨天','yesterday'):r24T(n+' 天前',n+' days ago')}
function r24WeekKm(list){const from=r17Monday(localDate());let km=0,n=0;for(const x of list)for(const d of x.uses)if(d>=from){n++;km+=x.km||0}return {n,km:Math.round(km*10)/10}}
function r24Modal(title,html){return modal(title,'<div data-no-translate data-r24-sheet>'+html+'</div>')}
/* List (F02 favourites, F04 uses, F09 week, F10 pick, F12 hidden, F13 sort). */
function r24Sheet(){const pet=r17NeedPet(),all=r24Routes(pet),shown=all.filter(x=>!x.hidden),hidden=all.length-shown.length,w=r24WeekKm(all);r24Live.confirm='';
 const order=r24Live.sort==='recent'?shown.slice().sort((a,b)=>r24Last(b).localeCompare(r24Last(a))):r24Live.sort==='most'?shown.slice().sort((a,b)=>b.uses.length-a.uses.length):shown.slice().sort((a,b)=>(b.fav-a.fav)||a.name.localeCompare(b.name));
 const card=x=>'<div class="r24-card" data-r24-route="'+esc(x.id)+'"><div class="r24-card-text"><strong>'+(x.fav?'⭐ ':'')+esc(x.name)+'</strong><small>'+esc([x.kind,x.km?x.km+' km':'',x.min?r24T('約 '+x.min+' 分鐘','about '+x.min+' min'):''].filter(Boolean).join(' · '))+'</small>'+
  (x.tags.length?'<small data-r24-tags>'+esc(x.tags.join(r24T('、',', ')))+'</small>':'')+'<small data-r24-used>'+esc(x.uses.length?r24T('走過 '+x.uses.length+' 次 · 上次 '+r24Ago(r24Last(x)),'Walked '+x.uses.length+(x.uses.length===1?' time':' times')+' · last '+r24Ago(r24Last(x))):r24T('還沒走過','Not walked yet'))+'</small></div>'+
  '<div class="r17-pair"><button type="button" class="button" data-action="r24Walk" data-id="'+esc(x.id)+'">'+esc(r24T('🐾 今天走這條','🐾 Walk it today'))+'</button><button type="button" class="button outline" data-action="r24Edit" data-id="'+esc(x.id)+'">'+esc(r24T('編輯','Edit'))+'</button></div></div>';
 const html=r17Note('記下常走的路線：距離、大約多久、路上有什麼。不會讀取定位，只記你填的內容；存在這台裝置。','Keep your usual walking routes: distance, usual time and what is along the way. No location is read; only what you type, stored on this device.')+
  '<p class="caption" data-r24-week>'+esc(r24T('本週照路線走了 '+w.n+' 次，約 '+w.km+' km','This week: '+w.n+(w.n===1?' route walk':' route walks')+', about '+w.km+' km'))+'</p>'+
  (shown.length>=2?'<div class="segmented r24-sort" role="group" aria-label="'+esc(r24T('排序','Sort'))+'">'+[['fav','常用優先','Favourites'],['recent','最近走過','Recent'],['most','最常走','Most walked']].map(([k,z,e])=>'<button type="button" data-action="r24Sort" data-id="'+k+'" aria-pressed="'+(r24Live.sort===k)+'">'+esc(r24T(z,e))+'</button>').join('')+'</div>'+
   '<button type="button" class="button outline wide" data-action="r24Pick">'+esc(r24T('🎲 幫我選一條（最近沒走的優先）','🎲 Pick one for me (least recent first)'))+'</button><p class="caption" data-r24-picked aria-live="polite"></p>':'')+
  (order.length?'<div class="r24-list">'+order.map(card).join('')+'</div>':'<p class="caption" data-r24-empty>'+esc(all.length?r24T('路線都暫停了。','All routes are paused.'):r24T('還沒有路線。','No routes yet.'))+'</p>')+
  (hidden?'<p class="caption" data-r24-hidden>'+esc(r24T('另有 '+hidden+' 條暫停中的路線，在「編輯」裡可恢復。','Plus '+hidden+' paused '+(hidden===1?'route':'routes')+'; resume one from Edit.'))+'</p>'+all.filter(x=>x.hidden).map(x=>'<div class="entry"><div class="entry-text"><strong>⏸ '+esc(x.name)+'</strong></div><button type="button" class="mini-button" data-action="r24Edit" data-id="'+esc(x.id)+'">'+esc(r24T('編輯','Edit'))+'</button></div>').join(''):'')+
  (all.length<R24_MAX?'<button type="button" class="button wide" data-action="r24New">'+esc(r24T('＋ 新增路線','＋ Add a route'))+'</button>':'<p class="caption">'+esc(r24T('最多 '+R24_MAX+' 條','Up to '+R24_MAX+' routes'))+'</p>')+(typeof r18BackFor==='function'?r18BackFor():r17Back());
 r18Live.tool='r24Routes';return r24Modal(r24T(pet.name+' 的散步路線',pet.name+'’s walking routes'),html)}
/* Form (F01 name/kind/km/min, F05 tags, F06 note, F12 pause, F14 delete, F15 map link). */
function r24Form(id){const pet=r17NeedPet(),x=id?r24Routes(pet).find(r=>r.id===id):null;if(id&&!x)return r24Sheet();const d=x||r24CleanRoute({}),asking=x&&r24Live.confirm==='del:'+x.id;
 const kinds=R24_KINDS.map(([z,e])=>r24T(z,e)),own=d.kind&&!kinds.includes(d.kind);
 const html='<form data-form="r24Route" data-id="'+esc(x?.id||'')+'"><label class="field">'+esc(r24T('路線名稱（可略過）','Route name (optional)'))+'</label><input class="input" name="name" maxlength="40" autocomplete="off" value="'+esc(d.name)+'" placeholder="'+esc(r24T('例如：河堤一圈','e.g. Riverside loop'))+'">'+
  '<p class="field">'+esc(r24T('類型','Type'))+'</p><div class="r17-chips" role="radiogroup">'+['',...kinds].map(k=>'<label class="r17-chip"><input type="radio" name="kind" value="'+esc(k)+'"'+(k===d.kind&&!own||(!k&&!d.kind)?' checked':'')+'><span>'+esc(k||r24T('不填','Skip'))+'</span></label>').join('')+'<label class="r17-chip"><input type="radio" name="kind" value="__custom"'+(own?' checked':'')+'><span>✏️ '+esc(r24T('自填','Custom'))+'</span></label></div><input class="input r17-custom" name="kind_custom" maxlength="20" value="'+esc(own?d.kind:'')+'"'+(own?'':' hidden')+'>'+
  '<div class="r23-two"><label><span class="field">'+esc(r24T('距離（公里，可略過）','Distance (km, optional)'))+'</span><input class="input" name="km" inputmode="decimal" maxlength="6" data-no-quick value="'+(d.km??'')+'"></label><label><span class="field">'+esc(r24T('大約幾分鐘（可略過）','About how many minutes (optional)'))+'</span><input class="input" name="min" inputmode="numeric" pattern="[0-9]*" maxlength="3" data-no-quick value="'+(d.min??'')+'"></label></div>'+
  '<p class="field">'+esc(r24T('路上有什麼（可複選）','Along the way (pick any)'))+'</p><div class="r24-tags">'+R24_TAGS.map(([z,e])=>{const t=r24T(z,e);return '<label class="r17-chip"><input type="checkbox" name="tag" value="'+esc(t)+'"'+(d.tags.includes(t)?' checked':'')+'><span>'+esc(t)+'</span></label>'}).join('')+'</div>'+
  '<label class="field">'+esc(r24T('其他（自填，可略過）','Other (optional)'))+'</label><input class="input" name="tag_custom" maxlength="20" autocomplete="off" value="'+esc(d.tags.filter(t=>!R24_TAGS.some(([z,e])=>t===r24T(z,e))).join(''))+'">'+
  '<label class="field">'+esc(r24T('備註（例如：早上比較涼）','Note (e.g. cooler in the morning)'))+'</label><input class="input" name="note" maxlength="200" autocomplete="off" value="'+esc(d.note)+'">'+
  '<label class="field">'+esc(r24T('地圖連結（可略過，貼上 https 網址）','Map link (optional, an https address)'))+'</label><input class="input" name="url" maxlength="300" inputmode="url" autocomplete="off" value="'+esc(d.url)+'">'+
  '<label class="reminder-toggle"><span>'+esc(r24T('⭐ 常用路線','⭐ Favourite'))+'</span><input type="checkbox" role="switch" name="fav"'+(d.fav?' checked':'')+'></label>'+
  (x?'<label class="reminder-toggle"><span>'+esc(r24T('暫停這條（先不顯示，資料保留）','Pause this route (kept, not shown)'))+'</span><input type="checkbox" role="switch" name="hidden"'+(d.hidden?' checked':'')+'></label>':'')+
  '<div class="r21-pair"><button type="button" class="button outline" data-action="r24Back">'+esc(r24T('← 返回路線','← Back to routes'))+'</button><button type="submit" class="button">'+esc(r24T('儲存','Save'))+'</button></div></form>'+
  (x?(x.url?'<a class="button outline wide" href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer" data-r24-map>'+esc(r24T('🗺️ 打開地圖連結','🗺️ Open the map link'))+'</a>':'')+'<button type="button" class="button outline wide" data-action="r24Copy" data-id="'+esc(x.id)+'">'+esc(r24T('📋 複製路線說明（給保母或家人）','📋 Copy the route for a sitter or family'))+'</button>'+
   '<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r24Del" data-id="'+esc(x.id)+'"'+(asking?' data-confirm="1"':'')+'>'+esc(asking?r24T('再按一次確認刪除','Tap again to delete'):r24T('刪除這條路線','Delete this route'))+'</button></div>':'');
 return r24Modal(r24T(x?'編輯路線':'新增路線',x?'Edit route':'Add a route'),html)}
function r24FormSave(v,form){const pet=r17NeedPet(),id=form.dataset.id,d=r24Read(),list=d.pets[pet.id]||(d.pets[pet.id]=[]),old=id?list.find(r=>r.id===id):null;if(id&&!old)throw Error(r24T('找不到這條路線，可能已刪除','That route no longer exists'));
 // A blank name gets the first free 路線 N, so a route can be saved in one tap and renamed later.
 let name=r17Text(v.name,40,r24T('路線名稱','the route name'),false);if(!name){let n=1;while(list.some(r=>r!==old&&r.name===r24T('路線 '+n,'Route '+n)))n++;name=r24T('路線 '+n,'Route '+n)}
 if(list.some(r=>r!==old&&r.name===name))throw Error(r24T('已經有「'+name+'」','“'+name+'” already exists'));if(!old&&list.length>=R24_MAX)throw Error(r24T('最多 '+R24_MAX+' 條','Up to '+R24_MAX+' routes'));
 const kind=v.kind==='__custom'?r17Text(v.kind_custom,20,r24T('類型','the type')):r17Text(v.kind||'',20,'',false);
 const kmS=String(v.km||'').normalize('NFKC').trim(),minS=String(v.min||'').normalize('NFKC').trim();
 if(kmS&&(!/^\d{1,3}(\.\d{1,2})?$/.test(kmS)||+kmS<=0||+kmS>100))throw Error(r24T('距離請填 0.01～100 公里（最多 2 位小數）','Distance must be 0.01–100 km (up to 2 decimals)'));
 if(minS&&(!/^\d{1,3}$/.test(minS)||+minS<1||+minS>600))throw Error(r24T('分鐘請填 1～600 的整數','Minutes must be a whole number from 1 to 600'));
 const url=String(v.url||'').trim();if(url&&!/^https:\/\/[^\s]{3,}$/.test(url))throw Error(r24T('地圖連結請貼 https:// 開頭的網址','The map link must start with https://'));
 const tags=[...form.querySelectorAll('input[name=tag]:checked')].map(i=>i.value),own=r17Text(v.tag_custom,20,r24T('其他','Other'),false);if(own)tags.push(own);
 const item=r24CleanRoute({...(old||{}),id:old?.id||r17Id(),name,kind,km:kmS?+kmS:null,min:minS?+minS:null,tags,note:r17Text(v.note,200,r24T('備註','the note'),false),url,fav:v.fav==='on',hidden:v.hidden==='on',uses:old?.uses||[]});
 if(old)list[list.indexOf(old)]=item;else list.push(item);r24Save(d);toast(r24T('已儲存路線','Route saved'),'success');return r24Sheet()}
/* F03: one tap asks, the second records a walk with the route's usual minutes (ending now) and remembers the route use. */
async function r24Walk(id){const pet=r17NeedPet(),x=r24Routes(pet).find(r=>r.id===id);if(!x)return r24Sheet();const btn=document.querySelector('.modal [data-action=r24Walk][data-id="'+CSS.escape(id)+'"]');
 if(r24Live.confirm!=='walk:'+id){r24Live.confirm='walk:'+id;if(btn){btn.textContent=x.min?r24T('再按一次：記 '+x.min+' 分鐘散步','Tap again: log a '+x.min+'-min walk'):r24T('再按一次：只記走過這條','Tap again: just note this route');btn.dataset.confirm='1'}return}
 r24Live.confirm='';if(x.min&&!isMemorialPet(pet)){const end=new Date(),start=new Date(end.getTime()-x.min*60000);await write('walk_sessions',{pet_id:pet.id,activity_type:'walk',started_at:start.toISOString(),ended_at:end.toISOString(),duration_seconds:x.min*60})}
 const d=r24Read(),r=(d.pets[pet.id]||[]).find(i=>i.id===id);if(r){r.uses.push(localDate());r.uses=r.uses.slice(-100);r24Save(d)}
 toast(x.min?r24T('已記一筆 '+x.min+' 分鐘散步（'+x.name+'）','Logged a '+x.min+'-min walk ('+x.name+')'):r24T('已記下今天走了「'+x.name+'」','Noted today’s walk on “'+x.name+'”'),'success');return r24Sheet()}
/* F10: least recently walked favourite first, never the same pick twice in a row when there is a choice. */
function r24Pick(){const pet=r17NeedPet(),list=r24Routes(pet).filter(x=>!x.hidden);if(!list.length)return;const pool=(list.some(x=>x.fav)?list.filter(x=>x.fav):list).slice().sort((a,b)=>r24Last(a).localeCompare(r24Last(b)));
 const pick=pool.find(x=>x.id!==r24Live.pickLast)||pool[0];r24Live.pickLast=pick.id;const out=document.querySelector('.modal [data-r24-picked]');if(out)out.textContent=r24T('今天走「'+pick.name+'」如何？'+(r24Last(pick)?'上次是 '+r24Ago(r24Last(pick))+'。':'還沒走過。'),'How about “'+pick.name+'” today? '+(r24Last(pick)?'Last walked '+r24Ago(r24Last(pick))+'.':'Not walked yet.'))}
async function r24Copy(id){const pet=r17NeedPet(),x=r24Routes(pet).find(r=>r.id===id);if(!x)return;
 const text=[r24T(pet.name+' 的散步路線：'+x.name,pet.name+'’s walking route: '+x.name),x.kind?r24T('類型：','Type: ')+x.kind:'',x.km?r24T('距離：約 ','Distance: about ')+x.km+' km':'',x.min?r24T('時間：約 '+x.min+' 分鐘','Time: about '+x.min+' min'):'',x.tags.length?r24T('路上：','Along the way: ')+x.tags.join(r24T('、',', ')):'',x.note?r24T('備註：','Note: ')+x.note:'',x.url?r24T('地圖：','Map: ')+x.url:''].filter(Boolean).join('\n');
 await r18Copy(text)}
function r24Del(id){const pet=r17NeedPet();if(r24Live.confirm!=='del:'+id){r24Live.confirm='del:'+id;return r24Form(id)}r24Live.confirm='';const d=r24Read();d.pets[pet.id]=(d.pets[pet.id]||[]).filter(r=>r.id!==id);r24Save(d);toast(r24T('已刪除路線','Route deleted'),'success');return r24Sheet()}
/* Tile in the Activity tools panel (no new page section). */
function r24Tile(){const s=document.getElementById('screen'),pet=currentPet();if(!s||!pet||meta.tab!=='walk'||isMemorialPet(pet))return;const grid=s.querySelector('[data-r18-panel=walk] .cl-tools');if(!grid||grid.querySelector('[data-action=r24Routes]'))return;
 const n=r24Routes(pet).filter(x=>!x.hidden).length,b=document.createElement('button');b.type='button';b.className='button outline cl-tile';b.dataset.clTile='';b.dataset.action='r24Routes';
 b.innerHTML='<span class="cl-ic" aria-hidden="true">🗺️</span>'+esc(r24T('散步路線','Walking routes'))+(n?'<span class="cl-sub">'+esc(r24T(n+' 條',n+(n===1?' route':' routes')))+'</span>':'');grid.append(b);grid.closest('[data-r18-panel]')?.classList.remove('fi-panel');grid.removeAttribute('data-n')}
Object.assign(R24_ACTIONS,{r24Routes:()=>r24Sheet(),r24Back:()=>r24Sheet(),r24New:()=>{r24Live.confirm='';return r24Form('')},r24Edit:id=>{r24Live.confirm='';return r24Form(id)},r24Walk:id=>r24Walk(id),r24Pick:()=>r24Pick(),r24Copy:id=>r24Copy(id),r24Del:id=>r24Del(id),
 r24Sort:id=>{r24Live.sort=['fav','recent','most'].includes(id)?id:'fav';return r24Sheet()}});
const r24BaseSubmit=handleSubmit;handleSubmit=async function(form,submitter=null){if(form?.dataset?.form==='r24Route')return r24FormSave(Object.fromEntries(new FormData(form)),form);return r24BaseSubmit(form,submitter)};
const r24BaseOwner=r24Owner;r24Owner=function(){r24BaseOwner();try{r24Tile()}catch(e){try{insightReport(e)}catch{}}};
(function(){const s=document.getElementById('r24-css');if(!s||s.dataset.b)return;s.dataset.b='1';s.textContent+=
 '.r24-list{display:grid;gap:10px;margin:8px 0}.r24-card{border:1.5px solid var(--line);border-radius:14px;padding:12px;background:var(--paper)}.r24-card-text{display:grid;gap:2px;margin-bottom:8px}.r24-card-text strong{overflow-wrap:anywhere}'+
 '.r24-card .r17-pair .button{min-height:44px;margin:0}.r24-tags{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.r24-tags .r17-chip{min-width:0}.r24-sort{margin:6px 0}[data-r24-picked]{font-weight:700;min-height:1.4em}'})();
try{r24Tile()}catch(e){}
if(typeof R18_PLACE==='object')R18_PLACE.r24Routes='walk';
