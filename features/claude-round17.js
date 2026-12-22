/* Claude round 17 (2026-11-17): the "care toolbox" — fifteen owner tools, see docs/CLAUDE_ROUND_20261117.md.
   Hooked by wrapping render/handleAction/handleSubmit, so no existing app.js line changes.
   Records (breathing rate, episode timer, heat cycle, milestones, hold-and-weigh) are ordinary health/diary rows
   written through write(), so they follow the existing guest/cloud, backup and sharing rules.
   Lists (contacts, outing list, training, pinned notes, activity goal, target weight) stay on this device in one
   scoped localStorage key; tool 15 exports/imports them as a file. Informational only: nothing here judges health,
   predicts a cycle or suggests a dose. The browser copy is the generated block at the end of app.js
   (node scripts/sync_claude_round17.cjs). */
const R17_PREFIX='pawdays-r17:',R17_MAX={contacts:20,pins:3,trip:40,tricks:40};
const R17_MOODS=[['happy','🥰','開心','Happy'],['calm','🌿','平靜','Calm'],['playful','🎾','活潑','Playful'],['tired','😴','疲累','Tired'],['other','💛','其他','Other']];
const r17Live={tick:null,breath:null,episode:null,cal:'',day:'',recap:'month',imported:null,confirm:''};
const r17T=(zh,en)=>uiCopy(zh,en);
function r17Report(e){try{insightReport(e)}catch{}}
function r17Scope(){return JSON.stringify([meta.mode,meta.user?.id||null])}
function r17Id(){return 'r'+Date.now().toString(36)+Math.random().toString(36).slice(2,8)}
function r17Str(v,max){return typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,max).join(''):''}
function r17Text(v,max,label,required=true){
 const s=String(v??'').normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim();
 if(!s){if(required)throw Error(r17T('請填寫'+label,'Please fill in '+label));return ''}
 if([...s].length>max)throw Error(r17T(label+'最多 '+max+' 個字',label+': at most '+max+' characters'));return s}
function r17Num(v,min,max,label,decimals=0){
 const s=String(v??'').normalize('NFKC').trim();
 if(!(decimals?new RegExp('^\\d+(?:\\.\\d{1,'+decimals+'})?$'):/^\d+$/).test(s))throw Error(r17T(label+'請填數字'+(decimals?'（最多 '+decimals+' 位小數）':'（整數）'),label+' must be a number'+(decimals?' (up to '+decimals+(decimals===1?' decimal place)':' decimal places)'):' (whole number)')));
 const n=Number(s);if(n<min||n>max)throw Error(r17T(label+'要在 '+min+'～'+max+' 之間',label+' must be between '+min+' and '+max));return n}
function r17Date(v,label){const s=String(v||'').trim();if(!validDate(s)||s<'1990-01-01'||s>localDate())throw Error(r17T(label+'不正確，也不能是未來的日期',label+' is not valid or is in the future'));return s}
function r17NeedPet(){const p=currentPet();if(!p)throw Error(r17T('請先建立毛孩','Add a pet first'));return p}
/* C200 audit: English counts say "1 day", and English text uses ' · ' and '• ' instead of the Chinese 「・」 and 「～」. */
/* C200-097, 110: dates in the recap, 那年今日, cycle history, breathing summary and period comparison read 11/30（一） / Mon, Nov 30 instead of ISO (pdDay/pdMdL live in claude-round30.js). */
function r17Day(d){return typeof pdDay==='function'?pdDay(d):d}
function r17Md(d){return typeof pdMdL==='function'?pdMdL(d):d}
function r17DayN(n){return n+(Number(n)===1?' day':' days')}
function r17Dot(){return isEnglishUI()?' · ':'・'}
function r17Bullet(){return isEnglishUI()?'• ':'・'}
function r17Sep(){return isEnglishUI()?' | ':'｜'}
function r17Parts(note){return String(note).split(/\s*[｜|]\s*/)}

/* Device data: one key per mode/account. */
function r17CleanPet(p){
 const o={pins:[],goalMin:null,targetKg:null,trip:null,tricks:[]};if(!p||typeof p!=='object'||Array.isArray(p))return o;if(p.r23Show===true)o.r23Show=true;
 if(Array.isArray(p.pins))o.pins=p.pins.map(x=>({id:r17Str(x?.id,40)||r17Id(),text:r17Str(x?.text,40),...(typeof r24CleanRem==='function'&&x?.rem?{rem:r24CleanRem(x.rem)}:{})})).filter(x=>x.text).slice(0,R17_MAX.pins);
 if(Number.isInteger(p.goalMin)&&p.goalMin>=10&&p.goalMin<=10080)o.goalMin=p.goalMin;
 if(typeof p.targetKg==='number'&&p.targetKg>=0.01&&p.targetKg<500)o.targetKg=Math.round(p.targetKg*100)/100;
 if(Array.isArray(p.trip))o.trip=p.trip.map(x=>({id:r17Str(x?.id,40)||r17Id(),text:r17Str(x?.text,40),done:x?.done===true})).filter(x=>x.text).slice(0,R17_MAX.trip);
 if(Array.isArray(p.tricks))o.tricks=p.tricks.map(x=>({id:r17Str(x?.id,40)||r17Id(),name:r17Str(x?.name,40),status:x?.status==='done'?'done':'learning',count:Number.isInteger(x?.count)&&x.count>=0&&x.count<=99999?x.count:0,last:validDate(String(x?.last||''))?x.last:null,learned:x?.status==='done'&&validDate(String(x?.learned||''))?x.learned:null,...(typeof r23CleanPlan==='function'&&x?.plan?{plan:r23CleanPlan(x.plan)}:{})})).filter(x=>x.name).slice(0,R17_MAX.tricks);
 return o}
function r17Phone(v){const s=String(v??'').normalize('NFKC').trim();return /^[0-9+()#\-\s]{3,30}$/.test(s)&&/\d{3}/.test(s.replace(/\D/g,''))?s:''}
function r17Clean(raw){
 const d={v:1,contacts:[],pets:{}};if(!raw||typeof raw!=='object'||Array.isArray(raw))return d;
 if(Array.isArray(raw.contacts))d.contacts=raw.contacts.map(c=>({id:r17Str(c?.id,40)||r17Id(),kind:r17Str(c?.kind,20),name:r17Str(c?.name,40),phone:r17Phone(c?.phone),address:r17Str(c?.address,120),note:r17Str(c?.note,200),h24:c?.h24===true,star:c?.star===true,called:validDate(String(c?.called||''))?c.called:null})).filter(c=>c.name&&c.phone).slice(0,R17_MAX.contacts);
 if(raw.pets&&typeof raw.pets==='object'&&!Array.isArray(raw.pets))for(const [k,v] of Object.entries(raw.pets).slice(0,200))if(/^[A-Za-z0-9-]{1,80}$/.test(k))d.pets[k]=r17CleanPet(v);
 return d}
function r17Read(){try{return r17Clean(JSON.parse(localStorage.getItem(R17_PREFIX+r17Scope())||'null'))}catch{return r17Clean(null)}}
function r17PetEmpty(v){return !v.pins.length&&v.goalMin===null&&v.targetKg===null&&v.trip===null&&!v.tricks.length&&!v.r23Show}
function r17Save(d){
 if((meta.mode==='guest'&&!meta.guestError)||(meta.mode==='cloud'&&meta.cloudStatus==='ready')){const live=new Set(meta.state.pets.map(p=>p.id));for(const k of Object.keys(d.pets))if(!live.has(k))delete d.pets[k]}
 for(const [k,v] of Object.entries(d.pets))if(r17PetEmpty(v))delete d.pets[k];
 try{if(d.contacts.length||Object.keys(d.pets).length)localStorage.setItem(R17_PREFIX+r17Scope(),JSON.stringify(d));else localStorage.removeItem(R17_PREFIX+r17Scope())}
 catch{throw Error(r17T('這台裝置的儲存空間不足，這次沒有保存','This device is out of storage; nothing was saved'))}
 render()}
function r17PetData(d,pet){if(!Object.hasOwn(d.pets,pet.id))d.pets[pet.id]=r17CleanPet(null);return d.pets[pet.id]}
function r17PetView(pet){const d=r17Read();return Object.hasOwn(d.pets,pet.id)?d.pets[pet.id]:r17CleanPet(null)}

/* Small UI helpers. */
/* User-entered text must stay as typed: the whole sheet opts out of the English DOM catalogue (our own strings already come from uiCopy). */
function r17Modal(title,html){return modal(title,'<div data-no-translate data-r17-sheet>'+html+'</div>')}
function r17Back(){return typeof r18BackFor==='function'?r18BackFor():'<button type="button" class="button outline wide r17-back" data-action="r17Tools">← '+esc(r17T('回照護工具箱','Back to the care toolbox'))+'</button>'}
function r17Note(zh,en){return '<p class="smallprint">'+esc(r17T(zh,en))+'</p>'}
function r17Chips(name,options,selected,max=20){
 return '<div class="r17-chips" role="radiogroup">'+options.map(o=>'<label class="r17-chip"><input type="radio" name="'+name+'" value="'+esc(o)+'"'+(o===selected?' checked':'')+'><span>'+esc(o)+'</span></label>').join('')+
  '<label class="r17-chip"><input type="radio" name="'+name+'" value="__custom"><span>✏️ '+esc(r17T('自填','Custom'))+'</span></label></div>'+
  '<input class="input r17-custom" name="'+name+'_custom" maxlength="'+max+'" placeholder="'+esc(r17T('自己填寫','Type your own'))+'" aria-label="'+esc(r17T('自填內容','Custom text'))+'" hidden>'}
function r17Chip(v,name,label,max=20){const c=String(v[name]||'');if(c==='__custom')return r17Text(v[name+'_custom'],max,label);if(!c)throw Error(r17T('請選擇'+label,'Please choose '+label));return r17Text(c,max,label)}
function r17DateField(label,name='occurred_on'){return '<label class="field">'+esc(label)+'</label><input class="input" type="date" name="'+name+'" value="'+localDate()+'" max="'+localDate()+'" min="1990-01-01">'}
function r17NoteField(){return '<label class="field">'+esc(r17T('備註（可略過）','Note (optional)'))+'</label><input class="input" name="note" maxlength="200" autocomplete="off">'}
function r17Rows(table,mark,pet){return meta.state[table].filter(r=>r.pet_id===pet.id&&typeof r.note==='string'&&r.note.startsWith(mark)).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))}
function r17History(rows,edit,line,empty){
 return '<h4 class="r17-h">'+esc(r17T('最近的紀錄','Recent records'))+'</h4>'+(rows.length?'<div class="r17-list" data-r17-history>'+rows.map(r=>{const [main,sub]=line(r);return '<div class="entry"><div class="entry-text"><strong>'+esc(main)+'</strong><small>'+esc(sub)+'</small></div><button type="button" class="mini-button" data-action="'+edit+'" data-id="'+esc(r.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div>'}).join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(empty)+'</p>')}
async function r17Record(table,row){const r=await write(table,row,'insert');render();return r}
function r17StopTick(){if(r17Live.tick){clearInterval(r17Live.tick);r17Live.tick=null}}
function r17Clock(sec){sec=Math.max(0,Math.floor(sec));return String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0')}
function r17Duration(sec){const m=Math.floor(sec/60),s=sec%60;return r17T((m?m+' 分 ':'')+s+' 秒',(m?m+' min ':'')+s+' s')}

/* The toolbox. */
const R17_TOOLS=[['r17Breath','🫁','呼吸計數','Breath count'],['r17Episode','⏱️','事件計時','Episode timer'],['r17Heat','🌸','生理週期','Heat cycle'],
 ['r17Miles','🏅','里程碑','Milestones'],['r17Hold','⚖️','抱著秤重','Hold & weigh'],['r17OnDay','📆','那年今日','On this day'],
 ['r17Recap','📊','期間回顧','Recap'],['r17Moods','😊','心情月曆','Mood calendar'],['r17Contacts','☎️','醫院電話','Vet contacts'],
 ['r17Trip','🎒','出門清單','Outing list'],['r17Tricks','🎓','訓練紀錄','Training'],['r17Pins','📌','釘選備忘','Pinned notes'],
 ['r17Goal','🎯','活動目標','Activity goal'],['r17Target','🧭','目標體重','Target weight']];
function r17Tools(){
 const pet=r17NeedPet();r17StopTick();r17Live.confirm='';
 return r17Modal(r17T('照護工具箱','Care toolbox'),'<p class="caption" data-r17-tools-for>'+esc(r17T('目前毛孩：'+pet.name+'。這些工具只幫你記錄和整理，不做健康判斷。','Current pet: '+pet.name+'. These tools only record and organise; they never judge health.'))+'</p>'+
  '<div class="r17-tiles" data-r17-tiles>'+R17_TOOLS.map(([a,e,zh,en])=>'<button type="button" class="r17-tile" data-action="'+a+'"><span class="r17-tile-icon" aria-hidden="true">'+e+'</span><span class="r17-tile-text">'+esc(r17T(zh,en))+'</span></button>').join('')+'</div>')}

/* 1. Breathing-rate counter. */
function r17BreathSheet(){
 const pet=r17NeedPet(),rows=r17Rows('health_records','🫁',pet).slice(0,8);r17StopTick();r17Live.breath={dur:30,count:0,start:0,done:false};
 return r17Modal(r17T('呼吸次數計數','Breathing rate counter'),r17Note('毛孩每呼吸一次（胸口起伏一次）就點一下大按鈕；第一下開始計時，時間到會自動換算成每分鐘次數。只做紀錄，數值代表什麼請問獸醫。','Tap the big button once per breath (one rise and fall of the chest). The first tap starts the timer; when time is up the count is converted to breaths per minute. This only records; ask your vet what the number means.')+
  '<div class="r17-seg" role="group" aria-label="'+esc(r17T('計時長度','Timer length'))+'">'+[15,30,60].map(n=>'<button type="button" data-action="r17BreathDur" data-id="'+n+'" class="'+(n===30?'on':'')+'" aria-pressed="'+(n===30)+'">'+n+' '+esc(r17T('秒','s'))+'</button>').join('')+'</div>'+
  '<button type="button" class="r17-tap" data-action="r17BreathTap"><strong data-r17-count>0</strong><span data-r17-hint>'+esc(r17T('點一下開始','Tap to start'))+'</span></button>'+
  '<div class="r17-pair"><button type="button" class="button outline" data-action="r17BreathUndo">↩︎ '+esc(r17T('少算一次','Undo one tap'))+'</button><button type="button" class="button outline" data-action="r17BreathReset">'+esc(r17T('重新開始','Start over'))+'</button></div>'+
  '<form data-form="r17Breath"><label class="field">'+esc(r17T('每分鐘呼吸次數（也可以直接輸入）','Breaths per minute (you can also type it)'))+'</label><input class="input" name="rate" inputmode="numeric" data-no-quick maxlength="3" autocomplete="off">'+
  '<p class="field" id="r17-state-label">'+esc(r17T('量的時候牠在','When measured, your pet was'))+'</p>'+r17Chips('state',[r17T('睡著','Asleep'),r17T('安靜休息','Resting quietly'),r17T('剛活動完','Just active')],r17T('睡著','Asleep'))+
  r17DateField(r17T('日期','Date'))+r17NoteField()+'<button type="submit" class="button wide">'+esc(r17T('儲存到健康紀錄','Save to health records'))+'</button></form>'+
  r17BreathStats(pet)+r17History(rows,'editHealth',r=>{const p=r17Parts(r.note);return [p[1]||r.note,r.occurred_on+(p[2]?' · '+p[2]:'')+(p[3]?' · '+p.slice(3).join(' '):'')]},r17T('還沒有呼吸次數紀錄。','No breathing-rate records yet.'))+r17Back())}
/* Round 19: plain arithmetic over the owner's own last ten counts; no range, no judgement. */
function r17BreathStats(pet){const nums=r17Rows('health_records','🫁',pet).slice(0,10).map(r=>Number((r17Parts(r.note)[1]||'').match(/\d+/)?.[0])).filter(n=>Number.isInteger(n)&&n>0);if(nums.length<2)return '';
 const avg=Math.round(nums.reduce((a,b)=>a+b,0)/nums.length*10)/10;return '<p class="caption" data-r17-breath-stats>'+esc(r17T('最近 '+nums.length+' 次：最低 '+Math.min(...nums)+'、最高 '+Math.max(...nums)+'、平均 '+avg+' 次／分鐘。這只是把你的紀錄算一算，數值代表什麼請問獸醫。','Last '+nums.length+' counts: lowest '+Math.min(...nums)+', highest '+Math.max(...nums)+', average '+avg+' breaths/min. This only sums up your own records; ask your vet what the numbers mean.'))+'</p>'}
function r17BreathPaint(){
 const b=r17Live.breath,count=document.querySelector('[data-r17-count]'),hint=document.querySelector('[data-r17-hint]');if(!b||!count||!hint){r17StopTick();return}
 count.textContent=String(b.count);
 if(!b.start){hint.textContent=r17T('點一下開始','Tap to start');return}
 const left=b.dur-(Date.now()-b.start)/1000;
 if(left<=0&&!b.done){b.done=true;r17StopTick();const rate=Math.round(b.count*60/b.dur),input=document.querySelector('form[data-form=r17Breath] [name=rate]');if(input)input.value=String(rate);hint.textContent=r17T('時間到：'+b.dur+' 秒 '+b.count+' 次，約每分鐘 '+rate+' 次','Time is up: '+b.count+' in '+b.dur+' s, about '+rate+' per minute');count.closest('.r17-tap')?.setAttribute('data-done','');return}
 if(!b.done)hint.textContent=r17T('還有 '+Math.ceil(left)+' 秒，繼續每呼吸一次點一下',Math.ceil(left)+' s left — keep tapping once per breath')}
function r17BreathTap(){const b=r17Live.breath;if(!b)return r17BreathSheet();if(b.done){toast(r17T('這一輪已經結束，按「重新開始」可以再量一次','This round is finished; tap “Start over” to measure again'));return}
 if(!b.start){b.start=Date.now();b.count=1;r17StopTick();r17Live.tick=setInterval(r17BreathPaint,200)}else b.count++;r17BreathPaint()}
function r17BreathUndo(){const b=r17Live.breath;if(!b||!b.start||b.done||b.count<1)return;b.count--;r17BreathPaint()}
function r17BreathReset(){const b=r17Live.breath;if(!b)return;r17StopTick();Object.assign(b,{count:0,start:0,done:false});document.querySelector('.r17-tap')?.removeAttribute('data-done');r17BreathPaint()}
function r17BreathDur(id){const b=r17Live.breath,n=Number(id);if(!b||![15,30,60].includes(n))return;if(b.start&&!b.done){toast(r17T('正在計時，請先按「重新開始」再換長度','A count is running; tap “Start over” before changing the length'));return}
 r17BreathReset();b.dur=n;document.querySelectorAll('[data-action=r17BreathDur]').forEach(x=>{const on=Number(x.dataset.id)===n;x.classList.toggle('on',on);x.setAttribute('aria-pressed',String(on))})}
async function r17BreathSave(v){
 const pet=r17NeedPet(),rate=r17Num(v.rate,1,300,r17T('每分鐘呼吸次數','Breaths per minute')),state=r17Chip(v,'state',r17T('量的時候的狀態','the state when measured')),date=r17Date(v.occurred_on,r17T('日期','The date')),note=r17Text(v.note,200,r17T('備註','The note'),false),s=r17Sep();
 await r17Record('health_records',{pet_id:pet.id,kind:'other',occurred_on:date,note:'🫁 '+r17T('呼吸次數','Breathing rate')+s+rate+r17T(' 次／分鐘',' breaths/min')+s+state+(note?s+note:'')});
 toast(r17T('已存到健康紀錄','Saved to health records'),'success');return r17BreathSheet()}

/* 2. Episode timer. */
function r17EpisodeSheet(){
 const pet=r17NeedPet(),rows=r17Rows('health_records','⏱️',pet).slice(0,8);r17StopTick();r17Live.episode={start:0,end:0};
 return r17Modal(r17T('事件計時','Episode timer'),r17Note('咳嗽、喘氣、抽搐這類事情發生時，按開始；結束時按停止，就能把「持續多久」記下來帶給獸醫看。只做紀錄；情況緊急請直接聯絡獸醫。','When something like coughing, panting or a seizure starts, tap Start; tap Stop when it ends, so you can show the vet how long it lasted. This only records; in an emergency contact your vet directly.')+
  '<div class="r17-timer" data-r17-elapsed aria-live="off">00:00</div>'+
  '<div class="r17-pair"><button type="button" class="button" data-action="r17EpToggle" data-r17-ep>▶ '+esc(r17T('開始計時','Start'))+'</button><button type="button" class="button outline" data-action="r17Contacts">☎️ '+esc(r17T('醫院電話','Vet contacts'))+'</button></div>'+
  '<form data-form="r17Episode"><p class="field">'+esc(r17T('發生了什麼','What happened'))+'</p>'+r17Chips('what',[r17T('咳嗽','Coughing'),r17T('喘氣','Panting'),r17T('抽搐','Seizure'),r17T('乾嘔','Retching'),r17T('搔抓','Scratching')],'')+
  '<div class="r17-pair"><div><label class="field">'+esc(r17T('分鐘','Minutes'))+'</label><input class="input" name="minutes" inputmode="numeric" data-no-quick maxlength="4" value="0" autocomplete="off"></div><div><label class="field">'+esc(r17T('秒','Seconds'))+'</label><input class="input" name="seconds" inputmode="numeric" data-no-quick maxlength="2" value="0" autocomplete="off"></div></div>'+
  r17DateField(r17T('日期','Date'))+'<label class="field">'+esc(r17T('開始時間（可略過）','Start time (optional)'))+'</label><input class="input" type="time" name="started">'+r17NoteField()+
  '<button type="submit" class="button wide">'+esc(r17T('儲存到健康紀錄','Save to health records'))+'</button></form>'+
  r17History(rows,'editHealth',r=>{const p=r17Parts(r.note);return [(p[1]||'')+' · '+(p[2]||''),r.occurred_on+(p[3]?' · '+p.slice(3).join(' '):'')]},r17T('還沒有事件計時紀錄。','No timed episodes yet.'))+r17Back())}
function r17EpPaint(){const e=r17Live.episode,box=document.querySelector('[data-r17-elapsed]');if(!e||!box){r17StopTick();return}box.textContent=r17Clock(((e.end||Date.now())-e.start)/1000)}
function r17EpToggle(){
 const e=r17Live.episode,btn=document.querySelector('[data-r17-ep]'),form=document.querySelector('form[data-form=r17Episode]');if(!e||!btn||!form)return r17EpisodeSheet();
 if(!e.start||e.end){e.start=Date.now();e.end=0;r17StopTick();r17Live.tick=setInterval(r17EpPaint,250);btn.textContent='■ '+r17T('停止','Stop');const d=new Date(e.start);form.started.value=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');r17EpPaint();return}
 e.end=Date.now();r17StopTick();r17EpPaint();const sec=Math.min(86400,Math.max(1,Math.round((e.end-e.start)/1000)));form.minutes.value=String(Math.floor(sec/60));form.seconds.value=String(sec%60);btn.textContent='▶ '+r17T('重新計時','Time again')}
async function r17EpisodeSave(v){
 if(r17Live.episode?.start&&!r17Live.episode.end)throw Error(r17T('還在計時，請先按「停止」','The timer is still running; tap Stop first'));
 const pet=r17NeedPet(),what=r17Chip(v,'what',r17T('發生了什麼','what happened')),min=r17Num(v.minutes||'0',0,1440,r17T('分鐘','Minutes')),sec=r17Num(v.seconds||'0',0,59,r17T('秒','Seconds')),total=min*60+sec;
 if(total<1||total>86400)throw Error(r17T('持續時間要在 1 秒到 24 小時之間','The duration must be between 1 second and 24 hours'));
 const date=r17Date(v.occurred_on,r17T('日期','The date')),started=/^([01]\d|2[0-3]):[0-5]\d$/.test(String(v.started||''))?v.started:'',note=r17Text(v.note,200,r17T('備註','The note'),false),s=r17Sep();
 await r17Record('health_records',{pet_id:pet.id,kind:'other',occurred_on:date,note:'⏱️ '+r17T('事件計時','Timed episode')+s+what+s+r17Duration(total)+(started?s+r17T(started+' 開始','from '+started):'')+(note?s+note:'')});
 toast(r17T('已存到健康紀錄','Saved to health records'),'success');return r17EpisodeSheet()}

/* 3. Heat-cycle log: dates and gaps only, never a prediction. */
function r17HeatCycles(pet){
 const rows=r17Rows('health_records','🌸',pet).slice().reverse(),isEnd=r=>/結束|ended/i.test(r17Parts(r.note)[0]),starts=rows.filter(r=>!isEnd(r)),ends=rows.filter(isEnd);
 return starts.map((s,i)=>{const next=starts[i+1],end=ends.find(e=>e.occurred_on>=s.occurred_on&&(!next||e.occurred_on<next.occurred_on)),prev=starts[i-1];
  return {start:s,end:end||null,days:end?dayNumber(end.occurred_on)-dayNumber(s.occurred_on)+1:null,gap:prev?dayNumber(s.occurred_on)-dayNumber(prev.occurred_on):null}}).reverse()}
function r17HeatSheet(){
 const pet=r17NeedPet(),cycles=r17HeatCycles(pet),open=cycles[0]&&!cycles[0].end;
 return r17Modal(r17T('生理週期紀錄','Heat cycle log'),r17Note('記下每次開始和結束的日期，這裡會列出持續幾天、和上一次相隔幾天。只列出你記的日期，不預測下一次。','Record when each cycle starts and ends; this lists how many days it lasted and the gap since the previous one. It only shows the dates you entered and does not predict the next one.')+
  (cycles.length?'<p class="caption" data-r17-heat-since>'+esc(r17T('距離最近一次開始：'+(dayNumber(localDate())-dayNumber(cycles[0].start.occurred_on))+' 天',r17DayN(dayNumber(localDate())-dayNumber(cycles[0].start.occurred_on))+' since the most recent start'))+'</p>':'')+
  '<form data-form="r17Heat"><div class="r17-chips" role="radiogroup"><label class="r17-chip"><input type="radio" name="phase" value="start"'+(open?'':' checked')+'><span>'+esc(r17T('開始了','Started'))+'</span></label><label class="r17-chip"><input type="radio" name="phase" value="end"'+(open?' checked':'')+'><span>'+esc(r17T('結束了','Ended'))+'</span></label></div>'+
  r17DateField(r17T('日期','Date'))+r17NoteField()+'<button type="submit" class="button wide">'+esc(r17T('儲存到健康紀錄','Save to health records'))+'</button></form>'+
  '<h4 class="r17-h">'+esc(r17T('每一次的紀錄','Each cycle'))+'</h4>'+(cycles.length?'<div class="r17-list" data-r17-history>'+cycles.map(c=>'<div class="entry"><div class="entry-text"><strong>'+esc(r17Md(c.start.occurred_on)+' → '+(c.end?r17Md(c.end.occurred_on):r17T('還沒記結束','no end yet')))+'</strong><small>'+esc([c.days?r17T('持續 '+c.days+' 天','lasted '+r17DayN(c.days)):'',c.gap?r17T('和上一次相隔 '+c.gap+' 天',r17DayN(c.gap)+' after the previous start'):''].filter(Boolean).join(' · ')||r17T('第一筆紀錄','first record'))+'</small></div>'+
   '<button type="button" class="mini-button" data-action="editHealth" data-id="'+esc(c.start.id)+'">'+esc(r17T('編輯開始','Edit start'))+'</button>'+(c.end?'<button type="button" class="mini-button" data-action="editHealth" data-id="'+esc(c.end.id)+'">'+esc(r17T('編輯結束','Edit end'))+'</button>':'')+'</div>').join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(r17T('還沒有紀錄。','No records yet.'))+'</p>')+r17Back())}
async function r17HeatSave(v){
 const pet=r17NeedPet(),phase=v.phase==='end'?'end':v.phase==='start'?'start':'',date=r17Date(v.occurred_on,r17T('日期','The date')),note=r17Text(v.note,200,r17T('備註','The note'),false),cycles=r17HeatCycles(pet),s=r17Sep();
 if(!phase)throw Error(r17T('請選擇「開始了」或「結束了」','Please choose Started or Ended'));
 if(phase==='start'){if(cycles.some(c=>c.start.occurred_on===date))throw Error(r17T('這一天已經記過開始了','A start is already recorded on this date'));if(cycles[0]&&!cycles[0].end&&date>cycles[0].start.occurred_on)throw Error(r17T('上一次（'+cycles[0].start.occurred_on+'）還沒記結束，請先記結束日','The previous cycle ('+cycles[0].start.occurred_on+') has no end yet; record its end first'))}
 else{const open=cycles.find(c=>!c.end&&c.start.occurred_on<=date);if(!open)throw Error(r17T('找不到這天以前、還沒結束的開始紀錄','There is no unfinished start on or before this date'));const later=cycles.find(c=>c.start.occurred_on>open.start.occurred_on&&c.start.occurred_on<=date);if(later)throw Error(r17T('結束日不能晚於下一次開始（'+later.start.occurred_on+'）','The end cannot be after the next start ('+later.start.occurred_on+')'))}
 await r17Record('health_records',{pet_id:pet.id,kind:'other',occurred_on:date,note:'🌸 '+(phase==='start'?r17T('生理週期開始','Heat cycle started'):r17T('生理週期結束','Heat cycle ended'))+(note?s+note:'')});
 toast(r17T('已存到健康紀錄','Saved to health records'),'success');return r17HeatSheet()}

/* 4. Milestones ("firsts") kept as diary entries so they appear in memories and backups. */
function r17MilesSheet(){
 const pet=r17NeedPet(),rows=r17Rows('diary_entries','🏅',pet);
 return r17Modal(r17T(pet.name+' 的里程碑',pet.name+'’s milestones'),r17Note('把「第一次」記下來。會存成一篇日記，所以回憶頁、搜尋和備份都找得到。','Keep the “firsts”. Each one is saved as a diary entry, so it shows in memories, search and backups.')+
  '<form data-form="r17Mile"><p class="field">'+esc(r17T('哪一個里程碑','Which milestone'))+'</p>'+r17Chips('what',[r17T('第一次洗澡','First bath'),r17T('第一次散步','First walk'),r17T('第一次看醫生','First vet visit'),r17T('學會坐下','Learned to sit'),r17T('第一次出遠門','First trip'),r17T('第一個生日','First birthday')],'',30)+
  r17DateField(r17T('哪一天','Which day'))+r17NoteField()+'<button type="submit" class="button wide">'+esc(r17T('記下里程碑','Save milestone'))+'</button></form>'+
  '<h4 class="r17-h">'+esc(r17T('已經記下的里程碑（'+rows.length+'）','Saved milestones ('+rows.length+')'))+'</h4>'+(rows.length?'<div class="r17-list" data-r17-history>'+rows.map(r=>{const p=r17Parts(r.note);return '<div class="entry"><div class="entry-emoji">🏅</div><div class="entry-text"><strong>'+esc(p[1]||r.note)+'</strong><small>'+esc(r.occurred_on+(p[2]?' · '+p.slice(2).join(' '):''))+'</small></div><button type="button" class="mini-button" data-action="editDiary" data-id="'+esc(r.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div>'}).join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(r17T('還沒有里程碑。','No milestones yet.'))+'</p>')+r17Back())}
async function r17MileSave(v){
 const pet=r17NeedPet(),what=r17Chip(v,'what',r17T('里程碑','the milestone'),30),date=r17Date(v.occurred_on,r17T('日期','The date')),note=r17Text(v.note,200,r17T('備註','The note'),false),s=r17Sep();
 if(r17Rows('diary_entries','🏅',pet).some(r=>r.occurred_on===date&&r17Parts(r.note)[1]===what))throw Error(r17T('這一天已經記過同一個里程碑','This milestone is already saved for that date'));
 await r17Record('diary_entries',{pet_id:pet.id,occurred_on:date,mood:'happy',note:'🏅 '+r17T('里程碑','Milestone')+s+what+(note?s+note:'')});
 toast(r17T('已記下里程碑','Milestone saved'),'success');return r17MilesSheet()}

/* 5. Hold-and-weigh: owner+pet minus owner. The owner's own weight is never stored. */
function r17HoldSheet(){
 r17NeedPet();
 return r17Modal(r17T('抱著秤重','Hold and weigh'),r17Note('毛孩不肯乖乖站上體重計時：先量你抱著牠的重量，再量你自己的體重，兩個相減就是牠的體重。你的體重只用來計算，不會被保存。','When your pet will not stay on the scale: weigh yourself holding your pet, then yourself alone; the difference is your pet’s weight. Your own weight is only used for the sum and is never saved.')+
  '<form data-form="r17Hold"><label class="field">'+esc(r17T('你抱著牠的重量（公斤）','You holding your pet (kg)'))+'</label><input class="input" name="total" inputmode="decimal" data-no-quick maxlength="6" autocomplete="off">'+
  '<label class="field">'+esc(r17T('你自己的體重（公斤）','You alone (kg)'))+'</label><input class="input" name="self" inputmode="decimal" data-no-quick maxlength="6" autocomplete="off">'+
  '<p class="r17-result" data-r17-hold role="status">'+esc(r17T('填好兩個數字後，這裡會顯示牠的體重','Fill in both numbers to see your pet’s weight here'))+'</p>'+r17DateField(r17T('量的日期','Date weighed'))+
  '<button type="submit" class="button wide">'+esc(r17T('存成體重紀錄','Save as a weight record'))+'</button></form>'+r17Back())}
function r17HoldValue(total,self){const t=r17Num(total,1,500,r17T('抱著牠的重量','Weight holding your pet'),2),s=r17Num(self,1,400,r17T('你自己的體重','Your own weight'),2),kg=Math.round((t-s)*100)/100;
 if(kg<=0)throw Error(r17T('抱著牠的重量要比你自己的體重重','The weight holding your pet must be more than your own weight'));if(kg>=200)throw Error(r17T('相減後的體重超過 200 公斤，請檢查數字','The difference is over 200 kg; please check the numbers'));return kg}
function r17HoldLive(form){const out=form.querySelector('[data-r17-hold]');if(!out)return;if(!form.total.value.trim()||!form.self.value.trim()){out.textContent=r17T('填好兩個數字後，這裡會顯示牠的體重','Fill in both numbers to see your pet’s weight here');return}
 try{out.textContent=r17T('牠的體重：'+r17HoldValue(form.total.value,form.self.value).toFixed(2)+' 公斤','Your pet weighs '+r17HoldValue(form.total.value,form.self.value).toFixed(2)+' kg')}catch(e){out.textContent=e.message}}
async function r17HoldSave(v){
 const pet=r17NeedPet(),kg=r17HoldValue(v.total,v.self),date=r17Date(v.occurred_on,r17T('日期','The date'));
 await r17Record('health_records',{pet_id:pet.id,kind:'weight',occurred_on:date,note:defaultNote('體重'),weight_kg:kg});
 toast(r17T('已存成體重紀錄：'+kg.toFixed(2)+' 公斤','Saved as a weight record: '+kg.toFixed(2)+' kg'),'success');close();meta.tab='health';render()}

/* 6. On this day. */
function r17Events(pet){
 const out=[];
 for(const r of meta.state.diary_entries)if(r.pet_id===pet.id&&validDate(String(r.occurred_on||'')))out.push({date:r.occurred_on,e:'📔',text:String(r.note||'')});
 for(const r of meta.state.health_records)if(r.pet_id===pet.id&&validDate(String(r.occurred_on||'')))out.push({date:r.occurred_on,e:r.kind==='weight'?'⚖️':r.kind==='vaccine'?'💉':r.kind==='visit'?'🏥':'🩺',text:(r.kind==='weight'&&r.weight_kg?Number(r.weight_kg).toFixed(2)+' kg · ':'')+String(r.note||'')});
 for(const r of meta.state.walk_sessions)if(r.pet_id===pet.id){const d=new Date(r.started_at);if(!Number.isNaN(d.getTime()))out.push({date:localDate(d),e:'🐾',text:r17T('活動 '+Math.max(1,Math.round((r.duration_seconds||0)/60))+' 分鐘','Activity, '+Math.max(1,Math.round((r.duration_seconds||0)/60))+' min')})}
 return out}
function r17ShiftMonths(date,n){const [y,m,d]=date.split('-').map(Number),first=new Date(Date.UTC(y,m-1+n,1)),last=new Date(Date.UTC(first.getUTCFullYear(),first.getUTCMonth()+1,0)).getUTCDate();return first.toISOString().slice(0,8)+String(Math.min(d,last)).padStart(2,'0')}
function r17OnDayGroups(pet,today=localDate()){
 const events=r17Events(pet).filter(e=>e.date<today),groups=[],add=(label,date)=>{const list=events.filter(e=>e.date===date);if(list.length)groups.push({label,date,list})};
 add(r17T('一個月前的今天','One month ago today'),r17ShiftMonths(today,-1));add(r17T('半年前的今天','Six months ago today'),r17ShiftMonths(today,-6));
 const first=events.map(e=>e.date).sort()[0];if(first)for(let n=1;n<=Number(today.slice(0,4))-Number(first.slice(0,4));n++)add(r17T(n+' 年前的今天',n+(n===1?' year':' years')+' ago today'),r17ShiftMonths(today,-12*n));
 return {groups,first:first||''}}
function r17OnDaySheet(){
 const pet=r17NeedPet(),{groups,first}=r17OnDayGroups(pet);
 return r17Modal(r17T('那年今日','On this day'),'<p class="caption">'+esc(r17T(pet.name+'・今天 '+r17Day(localDate()),pet.name+' · today is '+r17Day(localDate())))+'</p>'+
  (groups.length?'<div data-r17-onday>'+groups.map(g=>'<h4 class="r17-h">'+esc(g.label+'（'+g.date+'）')+'</h4><div class="r17-list">'+g.list.slice(0,12).map(e=>'<div class="entry"><div class="entry-emoji">'+e.e+'</div><div class="entry-text"><strong>'+esc([...e.text].slice(0,90).join('')+([...e.text].length>90?'…':''))+'</strong></div></div>').join('')+'</div>').join('')+'</div>'
+'<button type="button" class="button outline wide" data-action="r17OnDayCopy">📋 '+esc(r17T('複製成文字','Copy as text'))+'</button>'
   :'<p class="caption" data-r17-empty>'+esc(first?r17T('一個月前、半年前和往年的今天都沒有紀錄。最早的一筆紀錄是 '+r17Md(first)+'。','Nothing was recorded one month, six months or earlier years ago today. The earliest record is '+r17Md(first)+'.'):r17T('還沒有以前的紀錄。記得越久，這裡越精彩。','No earlier records yet. The longer you keep records, the richer this gets.'))+'</p>')+r17Back())}

async function r17OnDayCopy(){const pet=r17NeedPet(),{groups}=r17OnDayGroups(pet);if(!groups.length)return;const text=r17T(pet.name+' 的那年今日（'+localDate()+'）',pet.name+' on this day ('+localDate()+')')+'\n'+groups.map(g=>g.label+'（'+g.date+'）\n'+g.list.slice(0,12).map(e=>'・'+e.text).join('\n')).join('\n');
 try{await navigator.clipboard.writeText(text);toast(r17T('已複製，可以貼到訊息或備忘錄','Copied; paste it into a message or note'),'success')}catch{throw Error(r17T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'))}}

/* 7. Period recap. */
function r17Monday(date){const d=new Date(date+'T00:00:00Z'),w=(d.getUTCDay()+6)%7;return addDays(date,-w)}
function r17Range(kind,today=localDate()){
 if(kind==='week')return [r17Monday(today),today];if(kind==='year')return [today.slice(0,4)+'-01-01',today];
 if(kind==='last'){const start=r17ShiftMonths(today.slice(0,8)+'01',-1);return [start,addDays(today.slice(0,8)+'01',-1)]}
 return [today.slice(0,8)+'01',today]}
function r17RecapData(pet,kind){
 const [from,to]=r17Range(kind),inR=d=>d>=from&&d<=to,diary=meta.state.diary_entries.filter(r=>r.pet_id===pet.id&&inR(String(r.occurred_on))),health=meta.state.health_records.filter(r=>r.pet_id===pet.id&&inR(String(r.occurred_on))),
  walks=meta.state.walk_sessions.filter(r=>r.pet_id===pet.id&&inR(localDate(new Date(r.started_at)))),fund=meta.state.fund_transactions.filter(r=>r.pet_id===pet.id&&inR(String(r.occurred_on))),
  weights=health.filter(r=>r.kind==='weight'&&Number(r.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))||String(a.created_at||'').localeCompare(String(b.created_at||''))),sum=k=>fund.filter(r=>r.kind===k).reduce((n,r)=>n+Number(r.amount_minor||0),0);
 return {from,to,diary:diary.length,moods:R17_MOODS.map(([k,e])=>[e,diary.filter(r=>r.mood===k).length]).filter(x=>x[1]),walks:walks.length,minutes:Math.round(walks.reduce((n,r)=>n+Number(r.duration_seconds||0),0)/60),
  health:health.length,visits:health.filter(r=>r.kind==='visit').length,vaccines:health.filter(r=>r.kind==='vaccine').length,weightFrom:weights[0]?Number(weights[0].weight_kg):null,weightTo:weights.length>1?Number(weights.at(-1).weight_kg):null,deposit:sum('deposit'),expense:sum('expense'),cur:petCurrency(pet)}}
function r17RecapText(pet,d){
 const lines=[r17T(pet.name+' 的回顧（'+r17Md(d.from)+'～'+r17Md(d.to)+'）',pet.name+' recap ('+r17Md(d.from)+' to '+r17Md(d.to)+')'),r17T('日記 '+d.diary+' 篇','Diary entries: '+d.diary)+(d.moods.length?'　'+d.moods.map(m=>m[0]+'×'+m[1]).join(' '):''),
  r17T('活動 '+d.walks+' 次，共 '+d.minutes+' 分鐘','Activities: '+d.walks+', '+d.minutes+' min in total'),r17T('健康紀錄 '+d.health+' 筆（看診 '+d.visits+'、疫苗 '+d.vaccines+'）','Health records: '+d.health+' (visits '+d.visits+', vaccines '+d.vaccines+')')];
 if(d.weightFrom!==null)lines.push(d.weightTo!==null?r17T('體重 '+d.weightFrom.toFixed(2)+' → '+d.weightTo.toFixed(2)+' kg','Weight '+d.weightFrom.toFixed(2)+' → '+d.weightTo.toFixed(2)+' kg'):r17T('體重 '+d.weightFrom.toFixed(2)+' kg','Weight '+d.weightFrom.toFixed(2)+' kg'));
 lines.push(r17T('基金存入 +'+formatMoney(d.deposit,d.cur)+'，支出 −'+formatMoney(d.expense,d.cur),'Fund deposits +'+formatMoney(d.deposit,d.cur)+', spending −'+formatMoney(d.expense,d.cur)));return lines.join('\n')}
function r17RecapSheet(kind){
 if(['week','month','last','year'].includes(kind))r17Live.recap=kind;const pet=r17NeedPet(),k=r17Live.recap,d=r17RecapData(pet,k),tabs=[['week',r17T('本週','This week')],['month',r17T('本月','This month')],['last',r17T('上個月','Last month')],['year',r17T('今年','This year')]];
 const stat=(e,label,value,cls='')=>'<div class="r17-stat"><span aria-hidden="true">'+e+'</span><small>'+esc(label)+'</small><strong class="'+cls+'">'+esc(value)+'</strong></div>';
 return r17Modal(r17T('期間回顧','Recap'),'<div class="r17-seg" role="group" aria-label="'+esc(r17T('期間','Period'))+'">'+tabs.map(([id,label])=>'<button type="button" data-action="r17Recap" data-id="'+id+'" class="'+(id===k?'on':'')+'" aria-pressed="'+(id===k)+'">'+esc(label)+'</button>').join('')+'</div>'+
  '<p class="caption" data-r17-recap-range>'+esc(pet.name+r17Dot()+r17Md(d.from)+r17T(' ～ ',' to ')+r17Md(d.to))+'</p><div class="r17-stats" data-r17-recap>'+
  stat('📔',r17T('日記','Diary'),r17T(d.diary+' 篇',String(d.diary)))+stat('🐾',r17T('活動','Activity'),r17T(d.walks+' 次・'+d.minutes+' 分鐘',d.walks+' · '+d.minutes+' min'))+
  stat('🩺',r17T('健康紀錄','Health records'),r17T(d.health+' 筆',String(d.health)))+stat('⚖️',r17T('體重','Weight'),d.weightFrom===null?r17T('沒有紀錄','No records'):d.weightTo===null?d.weightFrom.toFixed(2)+' kg':d.weightFrom.toFixed(2)+' → '+d.weightTo.toFixed(2)+' kg')+
  stat('💰',r17T('基金存入','Fund deposits'),(d.deposit?'+':'')+formatMoney(d.deposit,d.cur),d.deposit?'r17-pos':'')+stat('🧾',r17T('基金支出','Fund spending'),(d.expense?'−':'')+formatMoney(d.expense,d.cur),d.expense?'r17-neg':'')+'</div>'+
  (d.moods.length?'<p class="caption" data-r17-recap-moods>'+esc(r17T('日記心情：','Diary moods: ')+d.moods.map(m=>m[0]+' ×'+m[1]).join('　'))+'</p>':'')+
  '<button type="button" class="button wide" data-action="r17RecapCopy">'+esc(r17T('複製這段回顧文字','Copy this recap as text'))+'</button>'+r17Back())}
async function r17RecapCopy(){const pet=r17NeedPet(),text=r17RecapText(pet,r17RecapData(pet,r17Live.recap));try{await navigator.clipboard.writeText(text);toast(r17T('已複製，可以貼到訊息或備忘錄','Copied; paste it into a message or note'),'success')}catch{throw Error(r17T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'))}}

/* 8. Mood calendar. */
function r17MoodSheet(month){
 const pet=r17NeedPet(),now=localDate().slice(0,7);if(/^\d{4}-\d{2}$/.test(String(month||''))&&month<=now&&month>='1990-01')r17Live.cal=month;if(!r17Live.cal||r17Live.cal>now)r17Live.cal=now;
 const m=r17Live.cal,[y,mo]=m.split('-').map(Number),days=new Date(Date.UTC(y,mo,0)).getUTCDate(),lead=new Date(Date.UTC(y,mo-1,1)).getUTCDay(),byDay=new Map();
 for(const r of meta.state.diary_entries.filter(r=>r.pet_id===pet.id&&String(r.occurred_on).startsWith(m)).sort((a,b)=>String(a.created_at||'').localeCompare(String(b.created_at||''))))byDay.set(r.occurred_on,[...(byDay.get(r.occurred_on)||[]),r]);
 const emoji=k=>(R17_MOODS.find(x=>x[0]===k)||R17_MOODS[4])[1],week=isEnglishUI()?['S','M','T','W','T','F','S']:['日','一','二','三','四','五','六'],cells=[];
 for(let i=0;i<lead;i++)cells.push('<span class="r17-cal-pad"></span>');
 for(let d=1;d<=days;d++){const date=m+'-'+String(d).padStart(2,'0'),list=byDay.get(date);cells.push(list?'<button type="button" class="r17-cal-day has" data-action="r17CalDay" data-id="'+date+'" aria-label="'+esc(date+' '+r17T(list.length+' 篇日記',list.length+' diary entries'))+'"><span>'+d+'</span><b aria-hidden="true">'+emoji(list.at(-1).mood)+'</b></button>':'<span class="r17-cal-day"><span>'+d+'</span></span>')}
 const counts=R17_MOODS.map(([k,e,zh,en])=>[e,r17T(zh,en),[...byDay.values()].flat().filter(r=>r.mood===k).length]);
 if(r17Live.day.slice(0,7)!==m)r17Live.day='';const picked=byDay.get(r17Live.day)||[];
 return r17Modal(r17T('心情月曆','Mood calendar'),'<div class="r17-cal-nav"><button type="button" class="button outline" data-action="r17Moods" data-id="'+r17ShiftMonths(m+'-01',-1).slice(0,7)+'"'+(m<='1990-01'?' disabled':'')+'>← '+esc(r17T('上個月','Previous'))+'</button><strong data-r17-cal-month>'+esc(pet.name+r17Dot()+m)+'</strong><button type="button" class="button outline" data-action="r17Moods" data-id="'+r17ShiftMonths(m+'-01',1).slice(0,7)+'"'+(m>=now?' disabled':'')+'>'+esc(r17T('下個月','Next'))+' →</button></div>'+
  '<div class="r17-cal" data-r17-cal>'+week.map(w=>'<span class="r17-cal-head">'+w+'</span>').join('')+cells.join('')+'</div>'+
  '<p class="caption" data-r17-mood-counts>'+esc(counts.map(c=>c[0]+' '+c[1]+' '+c[2]).join('　'))+'</p>'+
  (picked.length?'<h4 class="r17-h">'+esc(r17Live.day)+'</h4><div class="r17-list" data-r17-day>'+picked.map(r=>'<div class="entry"><div class="entry-emoji">'+emoji(r.mood)+'</div><div class="entry-text"><strong>'+esc([...String(r.note)].slice(0,120).join(''))+'</strong></div><button type="button" class="mini-button" data-action="editDiary" data-id="'+esc(r.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div>').join('')+'</div>':'<p class="smallprint">'+esc(r17T('有表情的日子可以點開看當天的日記。表情是那天最後一篇日記選的心情。','Tap a day with a face to read that day’s diary. The face is the mood of that day’s latest entry.'))+'</p>')+r17Back())}
function r17CalDay(date){if(validDate(String(date||'')))r17Live.day=date;return r17MoodSheet(r17Live.cal)}

/* 9. Vet and care contacts (this device, shared by every pet of this account). */
function r17ProfileClinic(pet){const p=pet?.profile_details?.emergency||{},name=r17Str(p.clinic,40),phone=r17Phone(p.clinic_phone);return name&&phone?{name,phone}:null}
function r17ContactsSheet(){
 const pet=r17NeedPet(),d=r17Read(),list=d.contacts.slice().sort((a,b)=>Number(b.star)-Number(a.star)||a.name.localeCompare(b.name)),clinic=r17ProfileClinic(pet),known=clinic&&list.some(c=>c.name===clinic.name&&c.phone.replace(/\D/g,'')===clinic.phone.replace(/\D/g,''));
 return r17Modal(r17T('醫院與常用電話','Vet and care contacts'),r17Note('把動物醫院、24 小時急診、美容和保母的電話放在一起，要用時一按就撥。存在這台裝置，所有毛孩共用。','Keep the vet, 24-hour emergency clinic, groomer and sitter numbers together and call with one tap. Stored on this device and shared by all your pets.')+
  (list.length?'<div class="r17-list" data-r17-contacts>'+list.map(c=>'<div class="r17-contact" data-r17-contact="'+esc(c.id)+'"><div class="r17-contact-text"><strong>'+(c.star?'⭐ ':'')+esc(c.name)+'</strong><small>'+esc([c.kind,c.h24?r17T('24 小時','24 hours'):'',c.phone].filter(Boolean).join(' · '))+'</small>'+(c.address?'<small>'+esc(c.address)+'</small>':'')+(c.note?'<small>'+esc(c.note)+'</small>':'')+'</div>'+
   '<div class="r17-contact-actions"><a class="button" href="tel:'+esc(c.phone.replace(/[^0-9+#]/g,''))+'" data-r17-call>📞 '+esc(r17T('撥打','Call'))+'</a>'+(c.address?'<button type="button" class="button outline" data-action="r17ContactCopy" data-id="'+esc(c.id)+'">'+esc(r17T('複製地址','Copy address'))+'</button>':'')+'<button type="button" class="button outline" data-action="r17ContactEdit" data-id="'+esc(c.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div></div>').join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(r17T('還沒有聯絡人。','No contacts yet.'))+'</p>')+
  (clinic&&!known&&list.length<R17_MAX.contacts?'<button type="button" class="button outline wide" data-action="r17ContactFromProfile">'+esc(r17T('從毛孩檔案帶入「'+clinic.name+'」','Add “'+clinic.name+'” from the pet profile'))+'</button>':'')+
  (list.length?'<button type="button" class="button outline wide" data-action="r17ContactsCopyAll">📋 '+esc(r17T('複製全部聯絡資訊','Copy all contacts'))+'</button>':'')+(list.length<R17_MAX.contacts?'<button type="button" class="button wide" data-action="r17ContactEdit" data-id="">＋ '+esc(r17T('新增聯絡人','Add a contact'))+'</button>':'<p class="smallprint">'+esc(r17T('最多 '+R17_MAX.contacts+' 筆聯絡人。','Up to '+R17_MAX.contacts+' contacts.'))+'</p>')+r17Back())}
function r17ContactForm(id){
 const d=r17Read(),c=d.contacts.find(x=>x.id===id)||null,kinds=[r17T('動物醫院','Vet clinic'),r17T('24 小時急診','24-hour emergency'),r17T('美容','Groomer'),r17T('寵物旅館','Pet hotel'),r17T('保母','Sitter')],asking=c&&r17Live.confirm==='contact:'+c.id;if(!asking)r17Live.confirm='';
 const custom=c&&c.kind&&!kinds.includes(c.kind);
 return r17Modal(c?r17T('編輯聯絡人','Edit contact'):r17T('新增聯絡人','Add a contact'),'<form data-form="r17Contact"><input type="hidden" name="id" value="'+esc(c?.id||'')+'"><p class="field">'+esc(r17T('類型','Type'))+'</p>'+
  r17Chips('kind',kinds,c?(custom?'':c.kind):kinds[0]).replace('value="__custom"',custom?'value="__custom" checked':'value="__custom"').replace('name="kind_custom"',custom?'name="kind_custom" value="'+esc(c.kind)+'"':'name="kind_custom"').replace(custom?' hidden>':'\u0000','>')+
  '<label class="field" for="r17-contact-name">'+esc(r17T('名稱（可略過，會用類型和電話）','Name (optional; type and phone are used)'))+'</label><input class="input" id="r17-contact-name" name="name" maxlength="40" value="'+esc(c?.name||'')+'" autocomplete="off">'+
  '<label class="field" for="r17-contact-phone">'+esc(r17T('電話','Phone'))+'</label><input class="input" id="r17-contact-phone" name="phone" type="tel" inputmode="tel" maxlength="30" value="'+esc(c?.phone||'')+'" autocomplete="off">'+
  '<label class="field" for="r17-contact-address">'+esc(r17T('地址（可略過）','Address (optional)'))+'</label><input class="input" id="r17-contact-address" name="address" maxlength="120" value="'+esc(c?.address||'')+'" autocomplete="off">'+
  '<label class="field" for="r17-contact-note">'+esc(r17T('備註（可略過），例如看診時間','Note (optional), e.g. opening hours'))+'</label><input class="input" id="r17-contact-note" name="note" maxlength="200" value="'+esc(c?.note||'')+'" autocomplete="off">'+
  '<label class="r17-check"><input type="checkbox" name="h24"'+(c?.h24?' checked':'')+'><span>'+esc(r17T('24 小時都能打','Open 24 hours'))+'</span></label><label class="r17-check"><input type="checkbox" name="star"'+(c?.star?' checked':'')+'><span>⭐ '+esc(r17T('緊急時優先（排在最上面）','Emergency first (listed at the top)'))+'</span></label>'+
  '<button type="submit" class="button wide">'+esc(r17T('儲存','Save'))+'</button></form>'+
  (c?(asking?'<div class="card-note" role="alert" data-r17-confirm>'+esc(r17T('確定刪除「'+c.name+'」？刪除後無法復原。','Delete “'+c.name+'”? This cannot be undone.'))+'</div><button type="button" class="button danger wide" data-action="r17ContactDelNow" data-id="'+esc(c.id)+'">'+esc(r17T('確定刪除','Yes, delete'))+'</button>':'<button type="button" class="button outline wide r17-del" data-action="r17ContactDelAsk" data-id="'+esc(c.id)+'">'+esc(r17T('刪除這個聯絡人','Delete this contact'))+'</button>'):'')+
  '<button type="button" class="button outline wide" data-action="r17Contacts">← '+esc(r17T('回聯絡人清單','Back to contacts'))+'</button>')}
function r17ContactSave(v){
 const d=r17Read(),c=d.contacts.find(x=>x.id===v.id)||null,kind=r17Chip(v,'kind',r17T('類型','the type')),raw=r17Text(v.phone,30,r17T('電話','the phone number')),phone=r17Phone(raw);
 if(!phone)throw Error(r17T('電話只能有數字、空白和 + - ( ) #，而且至少 3 個數字','A phone number may only contain digits, spaces and + - ( ) #, with at least 3 digits'));
 // Owner decision 2026-12-22: a phone number is enough. A blank name becomes “type phone”, so no list row is blank.
 const name=r17Text(v.name,40,r17T('名稱','the name'),false)||[...[kind,phone].filter(Boolean).join(' ')].slice(0,40).join('');
 if(!c&&d.contacts.length>=R17_MAX.contacts)throw Error(r17T('聯絡人已達上限','The contact limit has been reached'));
 if(d.contacts.some(x=>x!==c&&x.name===name&&x.phone.replace(/\D/g,'')===phone.replace(/\D/g,'')))throw Error(r17T('已經有同名同電話的聯絡人','A contact with this name and number already exists'));
 const next={id:c?.id||r17Id(),kind,name,phone,address:r17Text(v.address,120,r17T('地址','The address'),false),note:r17Text(v.note,200,r17T('備註','The note'),false),h24:v.h24==='on',star:v.star==='on'};
 if(c)Object.assign(c,next);else d.contacts.push(next);r17Save(d);toast(r17T('已儲存聯絡人','Contact saved'),'success');return r17ContactsSheet()}
function r17ContactFromProfile(){const pet=r17NeedPet(),clinic=r17ProfileClinic(pet),d=r17Read();if(!clinic)throw Error(r17T('毛孩檔案裡沒有醫院名稱和電話','The pet profile has no clinic name and phone'));if(d.contacts.length>=R17_MAX.contacts)throw Error(r17T('聯絡人已達上限','The contact limit has been reached'));
 if(!d.contacts.some(x=>x.name===clinic.name&&x.phone.replace(/\D/g,'')===clinic.phone.replace(/\D/g,'')))d.contacts.push({id:r17Id(),kind:r17T('動物醫院','Vet clinic'),name:clinic.name,phone:clinic.phone,address:'',note:'',h24:false,star:false});r17Save(d);toast(r17T('已帶入','Added'),'success');return r17ContactsSheet()}
async function r17ContactsCopyAll(){const list=r17Read().contacts.slice().sort((a,b)=>Number(b.star)-Number(a.star)||a.name.localeCompare(b.name));if(!list.length)return;const text=list.map(c=>(c.star?'⭐ ':'')+c.name+(c.kind?r17T('（'+c.kind+'）',' ('+c.kind+')'):'')+(c.h24?r17T('・24 小時',' · 24 hours'):'')+'\n'+c.phone+(c.address?'\n'+c.address:'')+(c.note?'\n'+c.note:'')).join('\n\n');
 try{await navigator.clipboard.writeText(text);toast(r17T('已複製全部聯絡資訊，可以貼給家人','All contacts copied; paste them to your family'),'success')}catch{throw Error(r17T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'))}}
async function r17ContactCopy(id){const c=r17Read().contacts.find(x=>x.id===id);if(!c?.address)return;try{await navigator.clipboard.writeText(c.address);toast(r17T('已複製地址，可以貼到地圖','Address copied; paste it into a map app'),'success')}catch{throw Error(r17T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'))}}
function r17ContactDelNow(id){const d=r17Read(),c=d.contacts.find(x=>x.id===id);if(!c||r17Live.confirm!=='contact:'+id)return r17ContactsSheet();d.contacts=d.contacts.filter(x=>x.id!==id);r17Live.confirm='';r17Save(d);toast(r17T('已刪除聯絡人','Contact deleted'),'success');return r17ContactsSheet()}

/* 10–12. Per-pet lists: outing checklist, training, pinned notes. One shared edit sheet with a two-step delete. */
const R17_LISTS={trip:{max:R17_MAX.trip,len:40,key:'text'},tricks:{max:R17_MAX.tricks,len:40,key:'name'},pins:{max:R17_MAX.pins,len:40,key:'text'}};
function r17TripDefault(){return [r17T('牽繩或胸背帶','Leash or harness'),r17T('水和水碗','Water and bowl'),r17T('便袋','Waste bags'),r17T('零食','Treats'),r17T('濕紙巾','Wet wipes'),r17T('毛巾','Towel'),r17T('常用的藥','Regular medicine'),r17T('疫苗手冊','Vaccination booklet')].map((text,i)=>({id:'d'+i,text,done:false}))}
function r17List(pd,kind){if(kind==='trip'&&pd.trip===null)pd.trip=r17TripDefault();return pd[kind]}
function r17AddRow(kind,placeholder){return '<form data-form="r17Add" class="r17-add"><input type="hidden" name="kind" value="'+kind+'"><input class="input" name="text" maxlength="'+R17_LISTS[kind].len+'" placeholder="'+esc(placeholder)+'" aria-label="'+esc(placeholder)+'" autocomplete="off"><button type="submit" class="button" aria-label="'+esc(r17T('新增','Add'))+'">＋</button></form>'}
function r17TripSheet(){
 const pet=r17NeedPet(),list=r17List(r17PetView(pet),'trip'),done=list.filter(x=>x.done).length;
 return r17Modal(r17T(pet.name+' 的出門清單',pet.name+'’s outing list'),r17Note('出門前點一下打勾；下次出門按「全部取消打勾」就能重用。每隻毛孩各有一份，存在這台裝置。','Tick items before you leave; tap “Untick all” to reuse the list next time. Each pet has its own list, stored on this device.')+
  '<p class="caption" data-r17-trip-count>'+esc(r17T('已準備 '+done+'／'+list.length,done+' of '+list.length+' ready'))+'</p>'+
  '<div class="r17-list" data-r17-trip>'+list.map(x=>'<div class="r17-item"><button type="button" class="r17-tick'+(x.done?' on':'')+'" data-action="r17TripToggle" data-id="'+esc(x.id)+'" aria-pressed="'+x.done+'"><span aria-hidden="true">'+(x.done?'✅':'⬜')+'</span><span>'+esc(x.text)+'</span></button><button type="button" class="mini-button" data-action="r17ItemEdit" data-id="trip:'+esc(x.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div>').join('')+'</div>'+
  (list.length<R17_MAX.trip?r17AddRow('trip',r17T('新增要帶的東西','Add something to bring'))+'<p class="field">'+esc(r17T('一鍵加入常用組合（已有的不會重複）','Add a ready-made set (items you already have are skipped)'))+'</p><div class="r17-seg" role="group" data-r17-trip-presets>'+Object.entries(R17_TRIP_SETS).map(([k,v])=>'<button type="button" data-action="r17TripPreset" data-id="'+k+'">'+v[0]+' '+esc(r17T(v[1],v[2]))+'</button>').join('')+'</div>':'')+'<button type="button" class="button outline wide" data-action="r17TripReset"'+(done?'':' disabled')+'>'+esc(r17T('全部取消打勾','Untick all'))+'</button>'+r17Back())}
const R17_TRIP_SETS={vet:['🏥','看醫生','Vet visit',[['健康手冊或疫苗本','Health or vaccine booklet'],['外出籠或提袋','Carrier'],['最近的用藥紀錄','Recent medicine notes'],['想問醫生的事','Questions for the vet']]],night:['🌙','過夜','Overnight',[['平常吃的飼料','Usual food'],['碗','Bowls'],['睡墊或小毯子','Bed or blanket'],['便袋或貓砂','Waste bags or litter']]],car:['🚗','搭車','Car ride',[['外出籠或安全帶','Carrier or seat belt'],['尿布墊','Pee pads'],['水和水碗','Water and bowl']]]};
function r17TripPreset(id){if(!Object.hasOwn(R17_TRIP_SETS,id))return r17TripSheet();const pet=r17NeedPet(),d=r17Read(),list=r17List(r17PetData(d,pet),'trip');let added=0;
 for(const [zh,en] of R17_TRIP_SETS[id][3]){const text=r17T(zh,en);if(list.length>=R17_MAX.trip)break;if(!list.some(x=>x.text===text)){list.push({id:r17Id(),text,done:false});added++}}
 if(added)r17Save(d);toast(added?r17T('已加入 '+added+' 項','Added '+added+' items'):r17T('這些都已經在清單裡了','These are all on the list already'),added?'success':'info');return r17TripSheet()}
function r17TripToggle(id){const pet=r17NeedPet(),d=r17Read(),list=r17List(r17PetData(d,pet),'trip'),x=list.find(i=>i.id===id);if(x){x.done=!x.done;r17Save(d)}return r17TripSheet()}
function r17TripReset(){const pet=r17NeedPet(),d=r17Read();r17List(r17PetData(d,pet),'trip').forEach(x=>x.done=false);r17Save(d);return r17TripSheet()}
function r17TricksSheet(){
 const pet=r17NeedPet(),list=r17PetView(pet).tricks,done=list.filter(x=>x.status==='done').length,presets=[r17T('坐下','Sit'),r17T('握手','Shake'),r17T('趴下','Down'),r17T('等待','Stay'),r17T('過來','Come'),r17T('定點上廁所','Potty spot')].filter(n=>!list.some(x=>x.name===n));
 return r17Modal(r17T(pet.name+' 的訓練紀錄',pet.name+'’s training log'),r17Note('記下正在練的指令；每次練習按「今天練了」加一次。存在這台裝置。','List the cues you are practising; tap “Practised today” after each session. Stored on this device.')+
  '<button type="button" class="button wide" data-action="r17QuickPractice">✅ '+esc(r17T('今天有練習','We practised today'))+'</button>'+
  '<p class="caption" data-r17-trick-count>'+esc(r17T('已學會 '+done+'／'+list.length,done+' of '+list.length+' learned'))+'</p>'+
  (list.length?'<div class="r17-list" data-r17-tricks>'+list.map(x=>'<div class="r17-contact" data-r17-trick="'+esc(x.id)+'"><div class="r17-contact-text"><strong>'+(x.status==='done'?'🎓 ':'📖 ')+esc(x.name)+'</strong><small>'+esc((x.status==='done'?r17T('已學會','Learned'):r17T('學習中','Learning'))+' · '+r17T('練習 '+x.count+' 次',x.count+' sessions')+(x.last?' · '+r17T('上次 '+x.last,'last '+x.last):''))+'</small></div>'+
   '<div class="r17-contact-actions"><button type="button" class="button" data-action="r17TrickPractice" data-id="'+esc(x.id)+'">＋1 '+esc(r17T('今天練了','Practised today'))+'</button><button type="button" class="button outline" data-action="r17ItemEdit" data-id="tricks:'+esc(x.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div></div>').join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(r17T('還沒有指令。','No cues yet.'))+'</p>')+
  (list.length<R17_MAX.tricks?(presets.length?'<div class="r17-chips">'+presets.map(n=>'<button type="button" class="r17-chip r17-chip-btn" data-action="r17TrickPreset" data-id="'+esc(n)+'"><span>＋ '+esc(n)+'</span></button>').join('')+'</div>':'')+r17AddRow('tricks',r17T('自填指令，例如「轉圈」','Your own cue, e.g. “Spin”')):'')+r17Back())}
// Owner decision 2026-12-22: “今天有練習” records a session without choosing a cue, counted once per day on a general entry.
function r17QuickPractice(){const pet=r17NeedPet(),d=r17Read(),list=r17PetData(d,pet).tricks,name=r17T('一般練習','General practice');let x=list.find(i=>i.name===name);
 if(!x){if(list.length>=R17_MAX.tricks)throw Error(r17T('已達上限 '+R17_MAX.tricks+' 項','The limit of '+R17_MAX.tricks+' items is reached'));x={id:r17Id(),name,status:'learning',count:0,last:null};list.push(x)}
 if(x.last===localDate())toast(r17T('今天已經記過了','Already recorded today'));else{if(x.count<99999)x.count++;x.last=localDate();r17Save(d);toast(r17T('已記下今天有練習','Practice recorded for today'),'success')}return r17TricksSheet()}
function r17TrickPractice(id){const pet=r17NeedPet(),d=r17Read(),x=r17PetData(d,pet).tricks.find(i=>i.id===id);if(x&&x.count<99999){x.count++;x.last=localDate();r17Save(d)}return r17TricksSheet()}
function r17PinsSheet(){
 const pet=r17NeedPet(),list=r17PetView(pet).pins;
 return r17Modal(r17T(pet.name+' 的釘選備忘',pet.name+'’s pinned notes'),r17Note('最重要的提醒（例如「不能吃雞肉」）會釘在首頁最上面。每隻最多 '+R17_MAX.pins+' 則，存在這台裝置。','Your most important reminders (for example “No chicken”) stay pinned at the top of Home. Up to '+R17_MAX.pins+' per pet, stored on this device.')+
  (list.length?'<div class="r17-list" data-r17-pins>'+list.map(x=>'<div class="r17-item"><span class="r17-pin-text">📌 '+esc(x.text)+'</span><button type="button" class="mini-button" data-action="r17ItemEdit" data-id="pins:'+esc(x.id)+'">'+esc(r17T('編輯','Edit'))+'</button></div>').join('')+'</div>':'<p class="caption" data-r17-empty>'+esc(r17T('還沒有釘選備忘。','No pinned notes yet.'))+'</p>')+
  (list.length<R17_MAX.pins?r17AddRow('pins',r17T('新增一則備忘','Add a note')):'<p class="smallprint">'+esc(r17T('已達 '+R17_MAX.pins+' 則上限；要新增請先編輯或刪除一則。','The limit of '+R17_MAX.pins+' is reached; edit or delete one to add another.'))+'</p>')+r17Back())}
function r17ListSheet(kind){return kind==='trip'?r17TripSheet():kind==='tricks'?r17TricksSheet():r17PinsSheet()}
function r17AddItem(kind,text){
 if(!Object.hasOwn(R17_LISTS,kind))throw Error(r17T('清單種類不正確','Unknown list'));const pet=r17NeedPet(),d=r17Read(),list=r17List(r17PetData(d,pet),kind),cfg=R17_LISTS[kind],value=r17Text(text,cfg.len,r17T('內容','the text'));
 if(list.length>=cfg.max)throw Error(r17T('已達上限 '+cfg.max+' 項','The limit of '+cfg.max+' items is reached'));if(list.some(x=>x[cfg.key]===value))throw Error(r17T('清單裡已經有「'+value+'」','“'+value+'” is already on the list'));
 list.push(kind==='tricks'?{id:r17Id(),name:value,status:'learning',count:0,last:null}:kind==='trip'?{id:r17Id(),text:value,done:false}:{id:r17Id(),text:value});r17Save(d);return r17ListSheet(kind)}
function r17ItemRef(ref){const [kind,id]=String(ref||'').split(':');if(!Object.hasOwn(R17_LISTS,kind))throw Error(r17T('清單種類不正確','Unknown list'));return [kind,id]}
function r17ItemForm(ref){
 const [kind,id]=r17ItemRef(ref),pet=r17NeedPet(),x=r17List(r17PetView(pet),kind).find(i=>i.id===id),cfg=R17_LISTS[kind];if(!x)return r17ListSheet(kind);const asking=r17Live.confirm===ref;if(!asking)r17Live.confirm='';
 return r17Modal(r17T('編輯項目','Edit item'),'<form data-form="r17Item"><input type="hidden" name="ref" value="'+esc(ref)+'"><label class="field">'+esc(r17T('內容','Text'))+'</label><input class="input" name="text" maxlength="'+cfg.len+'" value="'+esc(x[cfg.key])+'" autocomplete="off">'+
  (kind==='tricks'?'<p class="field">'+esc(r17T('進度','Progress'))+'</p><div class="r17-chips" role="radiogroup"><label class="r17-chip"><input type="radio" name="status" value="learning"'+(x.status==='done'?'':' checked')+'><span>📖 '+esc(r17T('學習中','Learning'))+'</span></label><label class="r17-chip"><input type="radio" name="status" value="done"'+(x.status==='done'?' checked':'')+'><span>🎓 '+esc(r17T('已學會','Learned'))+'</span></label></div><label class="field">'+esc(r17T('練習次數','Sessions'))+'</label><input class="input" name="count" inputmode="numeric" data-no-quick maxlength="5" value="'+x.count+'" autocomplete="off">':'')+
  /* Owner 11/17 21:0x: back on the left, save on the right, side by side. */
  '<div class="r17-pair r17-save-row">'+(r17Live.from==='home'?'<button type="button" class="button outline" data-action="r17ItemBack" data-id="home">← '+esc(r17T('回首頁','Back to Home'))+'</button>':'<button type="button" class="button outline" data-action="r17ItemBack" data-id="'+esc(kind)+'">← '+esc(r17T('回清單','Back to the list'))+'</button>')+'<button type="submit" class="button">'+esc(r17T('儲存','Save'))+'</button></div></form>'+
  (kind==='pins'&&r17List(r17PetView(pet),kind)[0]!==undefined&&r17List(r17PetView(pet),kind)[0].id!==id?'<button type="button" class="button outline wide" data-action="r17PinTop" data-id="'+esc(ref)+'">⬆️ '+esc(r17T('移到最上面','Move to the top'))+'</button>':'')+
  (asking?'<div class="card-note" role="alert" data-r17-confirm>'+esc(r17T('確定刪除「'+x[cfg.key]+'」？刪除後無法復原。','Delete “'+x[cfg.key]+'”? This cannot be undone.'))+'</div><button type="button" class="button danger wide" data-action="r17ItemDelNow" data-id="'+esc(ref)+'">'+esc(r17T('確定刪除','Yes, delete'))+'</button>':'<button type="button" class="button outline wide r17-del" data-action="r17ItemDelAsk" data-id="'+esc(ref)+'">'+esc(r17T('刪除這一項','Delete this item'))+'</button>'))}
function r17ItemSave(v){
 const [kind,id]=r17ItemRef(v.ref),pet=r17NeedPet(),d=r17Read(),list=r17List(r17PetData(d,pet),kind),x=list.find(i=>i.id===id),cfg=R17_LISTS[kind];if(!x)throw Error(r17T('找不到這一項，可能已經被刪除','This item no longer exists'));
 const value=r17Text(v.text,cfg.len,r17T('內容','the text'));if(list.some(i=>i!==x&&i[cfg.key]===value))throw Error(r17T('清單裡已經有「'+value+'」','“'+value+'” is already on the list'));
 if(kind==='tricks'){const count=r17Num(v.count===''?'0':v.count,0,99999,r17T('練習次數','Sessions'));const was=x.status;x.status=v.status==='done'?'done':'learning';x.count=count;x.learned=x.status==='done'?(was==='done'&&x.learned?x.learned:localDate()):null}
 x[cfg.key]=value;r17Save(d);toast(r17T('已儲存','Saved'),'success');if(r17Live.from==='home'){r17Live.from='';return close()}return r17ListSheet(kind)}
function r17PinTop(ref){const [kind,id]=r17ItemRef(ref);if(kind!=='pins')return r17ListSheet(kind);const pet=r17NeedPet(),d=r17Read(),pd=r17PetData(d,pet),i=pd.pins.findIndex(x=>x.id===id);if(i>0){pd.pins.unshift(pd.pins.splice(i,1)[0]);r17Save(d);toast(r17T('已移到最上面','Moved to the top'),'success')}return r17ListSheet(kind)}
function r17ItemDelNow(ref){const [kind,id]=r17ItemRef(ref);if(r17Live.confirm!==ref)return r17ListSheet(kind);const pet=r17NeedPet(),d=r17Read(),pd=r17PetData(d,pet);r17List(pd,kind);pd[kind]=pd[kind].filter(i=>i.id!==id);r17Live.confirm='';r17Save(d);toast(r17T('已刪除','Deleted'),'success');if(r17Live.from==='home'){r17Live.from='';return close()}return r17ListSheet(kind)}

/* 13. Weekly activity goal. */
function r17WeekMinutes(pet,today=localDate()){const from=r17Monday(today);return Math.round(meta.state.walk_sessions.filter(r=>r.pet_id===pet.id).reduce((n,r)=>{const d=localDate(new Date(r.started_at));return d>=from&&d<=today?n+Number(r.duration_seconds||0):n},0)/60)}
function r17GoalBar(pet,goal){const done=r17WeekMinutes(pet),pct=Math.min(100,Math.round(done/goal*100));return '<div class="r17-goal" data-r17-goal-bar><div class="r17-goal-text"><strong>🎯 '+esc(r17T('本週活動 '+done+'／'+goal+' 分鐘','This week: '+done+' of '+goal+' min'))+'</strong><small>'+esc(done>=goal?r17T('這週的目標達成了','This week’s goal is reached'):r17T('還差 '+(goal-done)+' 分鐘（週一到週日）',(goal-done)+' min to go (Monday to Sunday)'))+'</small></div><div class="r17-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+pct+'"><i style="width:'+pct+'%"></i></div></div>'}
function r17GoalSheet(){
 const pet=r17NeedPet(),goal=r17PetView(pet).goalMin,options=['60','120','180','300'];
 return r17Modal(r17T('每週活動目標','Weekly activity goal'),r17Note('自己訂一個每週活動（散步、玩耍）的總分鐘數。設定後，活動頁上方會顯示這週的進度。只是你自己的目標，不是建議量。','Set your own weekly total of activity minutes (walks and play). Once set, the Activity page shows this week’s progress. It is your own goal, not a recommendation.')+
  (goal?r17GoalBar(pet,goal):'<p class="caption" data-r17-empty>'+esc(r17T(pet.name+' 目前沒有設定目標。',pet.name+' has no goal yet.'))+'</p>')+
  '<form data-form="r17Goal"><p class="field">'+esc(r17T('每週幾分鐘','Minutes per week'))+'</p>'+r17Chips('goal',options,options.includes(String(goal))?String(goal):'',5).replace('value="__custom"',goal&&!options.includes(String(goal))?'value="__custom" checked':'value="__custom"').replace('name="goal_custom"','name="goal_custom" inputmode="numeric" data-no-quick'+(goal&&!options.includes(String(goal))?' value="'+goal+'"':'')).replace(goal&&!options.includes(String(goal))?' hidden>':'\u0000','>')+
  '<button type="submit" class="button wide">'+esc(r17T('儲存目標','Save goal'))+'</button></form>'+(goal?'<button type="button" class="button outline wide" data-action="r17GoalClear">'+esc(r17T('取消這個目標','Remove this goal'))+'</button>':'')+r17Back())}
function r17GoalSave(v){const pet=r17NeedPet(),raw=v.goal==='__custom'?v.goal_custom:v.goal;if(!String(raw||'').trim())throw Error(r17T('請選擇或填寫每週分鐘數','Choose or type the minutes per week'));const goal=r17Num(raw,10,10080,r17T('每週分鐘數','Minutes per week')),d=r17Read();r17PetData(d,pet).goalMin=goal;r17Save(d);toast(r17T('已儲存目標','Goal saved'),'success');return r17GoalSheet()}
function r17GoalClear(){const pet=r17NeedPet(),d=r17Read();r17PetData(d,pet).goalMin=null;r17Save(d);toast(r17T('已取消目標','Goal removed'),'success');return r17GoalSheet()}

/* 14. Target weight: the owner's own number and plain arithmetic, no judgement. */
function r17LatestWeight(pet){return meta.state.health_records.filter(r=>r.pet_id===pet.id&&r.kind==='weight'&&Number(r.weight_kg)>0).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0]||null}
function r17TargetLine(pet,target){const w=r17LatestWeight(pet);if(!w)return r17T('目標 '+target.toFixed(2)+' kg；還沒有體重紀錄','Target '+target.toFixed(2)+' kg; no weight recorded yet');const now=Number(w.weight_kg),diff=Math.round((now-target)*100)/100;
 return r17T('目標 '+target.toFixed(2)+' kg；最近一次 '+now.toFixed(2)+' kg（'+w.occurred_on+'），'+(diff===0?'剛好等於目標':diff>0?'比目標多 '+diff.toFixed(2)+' kg':'比目標少 '+(-diff).toFixed(2)+' kg'),'Target '+target.toFixed(2)+' kg; latest '+now.toFixed(2)+' kg ('+w.occurred_on+'), '+(diff===0?'exactly on target':diff>0?diff.toFixed(2)+' kg above target':(-diff).toFixed(2)+' kg below target'))}
function r17TargetSheet(){
 const pet=r17NeedPet(),target=r17PetView(pet).targetKg;
 return r17Modal(r17T('目標體重','Target weight'),r17Note('把獸醫建議的體重，或你想維持的體重記在這裡。設定後，健康頁上方會顯示最近一次體重和目標差多少。只做加減，不判斷胖瘦。','Note the weight your vet suggested or the one you want to keep. Once set, the Health page shows how far the latest weight is from it. It only does the subtraction and never judges body condition.')+
  '<p class="r17-result" data-r17-target-line>'+esc(target?r17TargetLine(pet,target):r17T(pet.name+' 目前沒有設定目標體重。',pet.name+' has no target weight yet.'))+'</p>'+
  '<form data-form="r17Target"><label class="field">'+esc(r17T('目標體重（公斤）','Target weight (kg)'))+'</label><input class="input" name="target" inputmode="decimal" data-no-quick maxlength="6" value="'+(target?target.toFixed(2):'')+'" autocomplete="off"><button type="submit" class="button wide">'+esc(r17T('儲存目標體重','Save target weight'))+'</button></form>'+
  (target?'<button type="button" class="button outline wide" data-action="r17TargetClear">'+esc(r17T('取消目標體重','Remove target weight'))+'</button>':'')+r17Back())}
function r17TargetSave(v){const pet=r17NeedPet(),target=r17Num(v.target,0.1,300,r17T('目標體重','Target weight'),2),d=r17Read();r17PetData(d,pet).targetKg=target;r17Save(d);toast(r17T('已儲存目標體重','Target weight saved'),'success');return r17TargetSheet()}
function r17TargetClear(){const pet=r17NeedPet(),d=r17Read();r17PetData(d,pet).targetKg=null;r17Save(d);toast(r17T('已取消目標體重','Target weight removed'),'success');return r17TargetSheet()}


/* Home, Activity and Health decoration. */
function r17Decorate(){
 const screen=document.getElementById('screen'),pet=currentPet();if(!screen||!pet)return;const pd=r17PetView(pet);
 if(meta.tab==='home'&&!screen.querySelector('[data-r17-home]')){
  const box=document.createElement('div');box.dataset.r17Home='';box.dataset.noTranslate='';box.className='r17-home';
  box.innerHTML='<button type="button" class="button outline wide" data-action="r17Tools">🧰 '+esc(r17T('照護工具箱','Care toolbox'))+'</button>';
  const mc=screen.querySelector('[data-mc-home]'),anchor=screen.querySelector('.today-overview');if(mc)mc.after(box);else if(anchor)anchor.before(box);else screen.prepend(box);
  /* Owner 11/17 21:0x: pinned notes sit at the very top of Home; tapping one opens it to edit, save or delete (two taps). */
  if(pd.pins.length){const pins=document.createElement('div');pins.className='r17-pins';pins.dataset.r17HomePins='';pins.dataset.noTranslate='';pins.setAttribute('role','group');pins.setAttribute('aria-label',r17T('釘選備忘','Pinned notes'));
   pins.innerHTML=pd.pins.map(x=>'<button type="button" class="r17-pin-btn" data-action="r17PinHome" data-id="pins:'+esc(x.id)+'"><span class="r17-pin-main">📌 '+esc(x.text)+'</span><span class="r17-pin-edit" aria-hidden="true">'+esc(r17T('編輯 ›','Edit ›'))+'</span></button>').join('');screen.prepend(pins)}}
 if(meta.tab==='walk'&&pd.goalMin&&!isMemorialPet(pet)&&!screen.querySelector('[data-r17-goal]')){const box=document.createElement('div');box.dataset.r17Goal='';box.dataset.noTranslate='';box.innerHTML=r17GoalBar(pet,pd.goalMin);r17Place(screen,box)}
 if(meta.tab==='health'&&pd.targetKg&&!isMemorialPet(pet)&&!screen.querySelector('[data-r17-target]')){const box=document.createElement('div');box.dataset.r17Target='';box.dataset.noTranslate='';box.className='r17-target';box.setAttribute('role','note');box.textContent='🧭 '+r17TargetLine(pet,pd.targetKg);r17Place(screen,box)}
}
function r17Place(screen,box){const first=screen.firstElementChild;if(first)first.after(box);else screen.append(box)}
function r17Styles(){
 if(document.getElementById('r17-style'))return;const s=document.createElement('style');s.id='r17-style';
 s.textContent='.r17-home{margin:10px 0;display:grid;gap:8px}.r17-home .button{margin:0}.r17-pins{display:grid;gap:6px;margin:0 0 12px}.r17-pin-btn{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;min-height:52px;padding:10px 14px;border-radius:14px;border:1.5px solid var(--line);border-left:6px solid #c0392b;background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-size:17px;font-weight:800;text-align:left;cursor:pointer}.r17-pin-main{flex:1;min-width:0;overflow-wrap:anywhere}.r17-pin-edit{flex:none;font-size:14px;font-weight:700;color:var(--muted,#6b6b6b)}.r17-pin-btn:focus-visible{outline:3px solid var(--green);outline-offset:2px}.r17-save-row{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 8px}.r17-save-row>.button{margin:0!important;min-height:48px;width:100%;align-self:stretch}'+
  '.r17-tiles{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin:10px 0}.r17-tiles .r17-tile{grid-column:span 2}.r17-tiles .r17-tile:last-child:nth-child(3n+2),.r17-tiles .r17-tile:nth-last-child(2):nth-child(3n+1){grid-column:span 3}.r17-tiles .r17-tile:last-child:nth-child(3n+1){grid-column:span 6}.r17-tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:84px;padding:8px 4px;border-radius:14px;border:1.5px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font:inherit;cursor:pointer}.r17-tile-icon{font-size:26px;line-height:1}.r17-tile-text{font-size:13px;font-weight:700;line-height:1.25;text-align:center;overflow-wrap:anywhere}.r17-tile:focus-visible,.r17-tap:focus-visible,.r17-tick:focus-visible,.r17-cal-day.has:focus-visible{outline:3px solid var(--green);outline-offset:2px}'+
  '.r17-seg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:6px;margin:10px 0}.r17-seg button{min-height:44px;border-radius:12px;border:1.5px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-weight:700;cursor:pointer;padding:6px 4px}.r17-seg button.on{background:var(--action-bg,var(--green));border-color:var(--action-bg,var(--green));color:var(--action-ink,#fff)}'+
  '.r17-tap{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;width:100%;min-height:150px;margin:8px 0;border-radius:20px;border:2px solid var(--green);background:var(--paper,var(--bg));color:var(--ink);font:inherit;cursor:pointer;touch-action:manipulation;-webkit-user-select:none;user-select:none}.r17-tap strong{font-size:52px;line-height:1;font-variant-numeric:tabular-nums}.r17-tap span{font-size:14px;font-weight:700;padding:0 10px;text-align:center}.r17-tap[data-done]{border-style:dashed}'+
  '.r17-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0}.r17-pair .button{margin:0;min-height:44px}.r17-timer{font-size:48px;font-weight:800;text-align:center;font-variant-numeric:tabular-nums;margin:8px 0}'+
  '.r17-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.r17-chips .r17-chip{flex:1 1 calc(33.333% - 6px);min-width:0}.r17-chips:has(.r17-chip:nth-child(4):last-child) .r17-chip{flex-basis:calc(50% - 6px)}.r17-chip{position:relative;display:block;margin:0;padding:0;border:0;background:none;font:inherit;color:inherit}.r17-chip input{position:absolute;inset:0;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}.r17-chip span{display:flex;align-items:center;justify-content:center;min-height:44px;padding:6px 8px;border-radius:12px;border:1.5px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font-weight:700;text-align:center;line-height:1.25}.r17-chip input:checked+span{background:var(--action-bg,var(--green));border-color:var(--action-bg,var(--green));color:var(--action-ink,#fff)}.r17-chip input:focus-visible+span{outline:3px solid var(--green);outline-offset:2px}.r17-chip-btn{cursor:pointer}.r17-custom{margin-top:4px}'+
  '.r17-h{font-size:17px;font-weight:800;margin:16px 0 6px}.r17-list{display:grid;gap:6px;margin:6px 0}.r17-list .entry{align-items:center}.r17-list .mini-button{min-height:44px;flex:none}.r17-back{margin-top:14px}.r17-result{padding:10px 12px;border-radius:12px;background:var(--bg);font-weight:700;margin:8px 0;overflow-wrap:anywhere}'+
  '.r17-stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0}.r17-stat{display:grid;gap:2px;padding:10px;border-radius:14px;background:var(--bg);text-align:center}.r17-stat span{font-size:22px}.r17-stat small{color:var(--muted)}.r17-stat strong{font-size:15px;overflow-wrap:anywhere}.r17-pos{color:var(--green)}.r17-neg{color:var(--danger)}'+
  '.r17-cal-nav{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;margin:6px 0}.r17-cal-nav .button{margin:0;min-height:44px;padding-left:6px;padding-right:6px}.r17-cal-nav strong{text-align:center}.r17-cal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin:8px 0}.r17-cal-head{text-align:center;font-size:12px;font-weight:700;color:var(--muted)}.r17-cal-day{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:46px;border-radius:10px;font-size:12px;color:var(--muted);background:none;border:1px solid transparent;font-family:inherit;padding:0}.r17-cal-day.has{border-color:var(--line);background:var(--paper,var(--bg));color:var(--ink);cursor:pointer}.r17-cal-day b{font-size:16px;line-height:1}'+
  '.r17-contact{display:grid;gap:8px;padding:10px 12px;border-radius:14px;background:var(--bg)}.r17-contact-text{display:grid;gap:2px;overflow-wrap:anywhere}.r17-contact-text small{color:var(--muted)}.r17-contact-actions{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:6px}.r17-contact-actions .button{margin:0;min-height:44px;padding:6px 4px;text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center}'+
  '.r17-check{display:flex;align-items:center;gap:10px;min-height:44px;margin:6px 0;font-weight:700}.r17-check input{width:22px;height:22px;flex:none}.r17-del{color:var(--danger)}'+
  '.r17-item{display:flex;align-items:center;gap:8px}.r17-tick{flex:1;display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-weight:700;text-align:left;cursor:pointer;overflow-wrap:anywhere}.r17-tick.on{border-color:var(--green)}.r17-pin-text{flex:1;padding:10px 12px;border-radius:12px;background:var(--bg);font-weight:700;overflow-wrap:anywhere}.r17-item .mini-button{min-height:44px;flex:none}'+
  '.r17-add{display:grid;grid-template-columns:minmax(0,1fr) 56px;gap:8px;margin:8px 0;align-items:center}.r17-add .button{margin:0;min-height:48px;font-size:22px;padding:0}.r17-add .input{margin:0}'+
  '.r17-goal{display:grid;gap:8px;padding:12px;border-radius:14px;background:var(--bg);margin:10px 0}.r17-goal-text{display:grid;gap:2px}.r17-goal-text small{color:var(--muted)}.r17-bar{height:12px;border-radius:999px;background:var(--line);overflow:hidden}.r17-bar i{display:block;height:100%;background:var(--green);border-radius:999px}.r17-target{padding:10px 12px;border-radius:14px;background:var(--bg);font-weight:700;margin:10px 0;overflow-wrap:anywhere}';
 document.head.append(s)}

const R17_ACTIONS={r17Tools:()=>r17Tools(),r17Breath:()=>r17BreathSheet(),r17BreathTap:()=>r17BreathTap(),r17BreathUndo:()=>r17BreathUndo(),r17BreathReset:()=>r17BreathReset(),r17BreathDur:id=>r17BreathDur(id),
 r17Episode:()=>r17EpisodeSheet(),r17EpToggle:()=>r17EpToggle(),r17Heat:()=>r17HeatSheet(),r17Miles:()=>r17MilesSheet(),r17Hold:()=>r17HoldSheet(),r17OnDay:()=>r17OnDaySheet(),
 r17Recap:id=>r17RecapSheet(id),r17RecapCopy:()=>r17RecapCopy(),r17Moods:id=>r17MoodSheet(id),r17CalDay:id=>r17CalDay(id),
 r17Contacts:()=>{r17Live.confirm='';return r17ContactsSheet()},r17ContactEdit:id=>{r17Live.confirm='';return r17ContactForm(id||'')},r17ContactFromProfile:()=>r17ContactFromProfile(),r17ContactCopy:id=>r17ContactCopy(id),r17ContactsCopyAll:()=>r17ContactsCopyAll(),r17OnDayCopy:()=>r17OnDayCopy(),r17TripPreset:id=>r17TripPreset(id),r17PinTop:ref=>r17PinTop(ref),
 r17ContactDelAsk:id=>{r17Live.confirm='contact:'+id;return r17ContactForm(id)},r17ContactDelNow:id=>r17ContactDelNow(id),
 r17Trip:()=>r17TripSheet(),r17TripToggle:id=>r17TripToggle(id),r17TripReset:()=>r17TripReset(),r17Tricks:()=>r17TricksSheet(),r17TrickPractice:id=>r17TrickPractice(id),r17QuickPractice:()=>r17QuickPractice(),r17TrickPreset:id=>r17AddItem('tricks',id),r17Pins:()=>r17PinsSheet(),
 r17ItemEdit:ref=>{r17Live.confirm='';r17Live.from='';return r17ItemForm(ref)},r17PinHome:ref=>{r17Live.confirm='';r17Live.from='home';return r17ItemForm(ref)},r17ItemDelAsk:ref=>{r17Live.confirm=ref;return r17ItemForm(ref)},r17ItemDelNow:ref=>r17ItemDelNow(ref),r17ItemBack:kind=>{r17Live.confirm='';if(kind==='home'){r17Live.from='';return close()}r17Live.from='';return r17ListSheet(kind)},
 r17Goal:()=>r17GoalSheet(),r17GoalClear:()=>r17GoalClear(),r17Target:()=>r17TargetSheet(),r17TargetClear:()=>r17TargetClear()};
const R17_FORMS={r17Breath:v=>r17BreathSave(v),r17Episode:v=>r17EpisodeSave(v),r17Heat:v=>r17HeatSave(v),r17Mile:v=>r17MileSave(v),r17Hold:v=>r17HoldSave(v),r17Contact:v=>r17ContactSave(v),
 r17Add:v=>r17AddItem(String(v.kind||''),v.text),r17Item:v=>r17ItemSave(v),r17Goal:v=>r17GoalSave(v),r17Target:v=>r17TargetSave(v)};
const r17BaseRender=render,r17BaseAction=handleAction,r17BaseSubmit=handleSubmit;
render=function(...args){const r=r17BaseRender.apply(this,args);try{r17Styles();r17Decorate()}catch(e){r17Report(e)}return r};
handleAction=async function(action,id,slot,...rest){if(Object.hasOwn(R17_ACTIONS,action))return R17_ACTIONS[action](id,slot);return r17BaseAction(action,id,slot,...rest)};
handleSubmit=async function(form,submitter=null){const type=form?.dataset?.form;if(Object.hasOwn(R17_FORMS,type))return R17_FORMS[type](Object.fromEntries(new FormData(form)),form);return r17BaseSubmit(form,submitter)};
document.addEventListener('change',event=>{
 const t=event.target;
 if(t?.matches?.('.r17-chips input[type=radio]')){const custom=t.closest('.r17-chips')?.nextElementSibling;if(custom?.classList.contains('r17-custom')){custom.hidden=t.value!=='__custom';if(!custom.hidden)custom.focus()}}
});
document.addEventListener('input',event=>{const form=event.target?.closest?.('form[data-form=r17Hold]');if(form)r17HoldLive(form)});
/* Round 20 (2026-11-17, C-R20-F01..F15): small additions inside the round-17 tools, no new entry points.
   Each wraps a round-17 sheet after it is drawn, so the original sheet code stays as it was. Plain arithmetic
   over the owner's own records only: nothing here judges health, predicts a cycle or suggests a dose. */
const r20Live={tripOpen:false};
function r20Sheet(){return document.querySelector('.modal [data-r17-sheet]')}
function r20Html(html){const t=document.createElement('template');t.innerHTML=html;return t.content}
function r20Wrap(fn,after){return function(...args){const r=fn.apply(this,args);try{after(...args)}catch(e){r17Report(e)}return r}}
function r20Short(day){return isEnglishUI()?day.slice(5):Number(day.slice(5,7))+'/'+Number(day.slice(8))}
function r20Delta(n,unit=''){return n>0?'▲'+n+unit:n<0?'▼'+Math.abs(n)+unit:r17T('持平','same')}

/* F01 (Codex E4): the breathing summary names the dates its samples came from and keeps the unit and the ask-your-vet line. */
r17BreathStats=function(pet){
 const rows=r17Rows('health_records','🫁',pet).slice(0,10).map(r=>({n:Number((r17Parts(r.note)[1]||'').match(/\d+/)?.[0]),on:String(r.occurred_on)})).filter(x=>Number.isInteger(x.n)&&x.n>0);if(rows.length<2)return '';
 const nums=rows.map(x=>x.n),days=rows.map(x=>x.on).sort(),avg=Math.round(nums.reduce((a,b)=>a+b,0)/nums.length*10)/10,from=days[0],to=days.at(-1);
 return '<p class="caption" data-r17-breath-stats>'+esc(r17T('最近 '+nums.length+' 次（'+r20Short(from)+'～'+r20Short(to)+'）：最低 '+Math.min(...nums)+'、最高 '+Math.max(...nums)+'、平均 '+avg+' 次／分鐘。這只是把你的紀錄算一算，數值代表什麼請問獸醫。',
  'Last '+nums.length+' counts ('+r17Md(from)+' to '+r17Md(to)+'): lowest '+Math.min(...nums)+', highest '+Math.max(...nums)+', average '+avg+' breaths/min. This only sums up your own records; ask your vet what the numbers mean.'))+'</p>'};

/* F02 counts by kind over the last 30 days; F03 copies the recent timed episodes as plain text for a vet visit. */
function r20Episodes(pet){return r17Rows('health_records','⏱️',pet).map(r=>{const p=r17Parts(r.note);return {on:String(r.occurred_on),what:p[1]||'',dur:p[2]||'',rest:p.slice(3).join(' ')}}).filter(x=>x.what)}
r17EpisodeSheet=r20Wrap(r17EpisodeSheet,()=>{
 const pet=currentPet(),host=r20Sheet(),form=host?.querySelector('form[data-form=r17Episode]');if(!pet||!form)return;const all=r20Episodes(pet),since=addDays(localDate(),-29),recent=all.filter(x=>x.on>=since);
 if(recent.length){const counts=[...recent.reduce((m,x)=>m.set(x.what,(m.get(x.what)||0)+1),new Map())].sort((a,b)=>b[1]-a[1]);
  form.before(r20Html('<p class="caption" data-r20-ep-month>'+esc(r17T('最近 30 天：','Last 30 days: ')+counts.map(([w,n])=>r17T(w+' '+n+' 次',w+' ×'+n)).join(r17T('、',', ')))+'</p>'))}
 const list=host.querySelector('[data-r17-history]');if(list&&all.length)list.after(r20Html('<button type="button" class="button outline wide" data-action="r20EpCopy">📋 '+esc(r17T('複製最近紀錄（給獸醫看）','Copy recent records (for the vet)'))+'</button>'))});
async function r20EpCopy(){const pet=r17NeedPet(),all=r20Episodes(pet).slice(0,10);if(!all.length)return;
 const text=r17T(pet.name+' 的事件計時紀錄',pet.name+'’s timed episodes')+'\n'+all.map(x=>r17Bullet()+x.on+' '+x.what+' '+x.dur+(x.rest?' '+x.rest:'')).join('\n');
 try{await navigator.clipboard.writeText(text);toast(r17T('已複製，可以貼給獸醫或家人','Copied; paste it to your vet or family'),'success')}catch{throw Error(r17T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically; please select the text yourself'))}}

/* F04 the average length of the cycles the owner closed; dates only, no forecast. */
r17HeatSheet=r20Wrap(r17HeatSheet,()=>{
 const pet=currentPet(),host=r20Sheet();if(!pet||!host)return;const done=r17HeatCycles(pet).filter(c=>c.days);if(done.length<2)return;const avg=Math.round(done.reduce((n,c)=>n+c.days,0)/done.length*10)/10;
 const at=host.querySelector('[data-r17-heat-since]')||host.querySelector('form[data-form=r17Heat]');
 at[at.matches('form')?'before':'after'](r20Html('<p class="caption" data-r20-heat-avg>'+esc(r17T('你記的 '+done.length+' 次，平均持續 '+avg+' 天。只是把你記的日期算一算，不預測下一次。','Your '+done.length+' recorded cycles lasted '+avg+' days on average. This only uses the dates you entered and does not predict the next one.'))+'</p>'))});

/* F05 hold-and-weigh also shows the change from the latest saved weight. */
r17HoldLive=r20Wrap(r17HoldLive,form=>{
 const out=form.querySelector('[data-r17-hold]');if(!out)return;let diff=form.querySelector('[data-r20-hold-diff]');if(!diff){diff=document.createElement('p');diff.className='caption';diff.dataset.r20HoldDiff='';out.after(diff)}
 diff.textContent='';const pet=currentPet(),last=pet&&r17LatestWeight(pet);if(!last)return;let kg;try{kg=r17HoldValue(form.total.value,form.self.value)}catch{return}
 const d=Math.round((kg-Number(last.weight_kg))*100)/100;diff.textContent=r17T('和上次 '+Number(last.weight_kg).toFixed(2)+' 公斤（'+last.occurred_on+'）比：'+(d===0?'一樣':(d>0?'多 ':'少 ')+Math.abs(d).toFixed(2)+' 公斤'),
  'Compared with the last '+Number(last.weight_kg).toFixed(2)+' kg ('+last.occurred_on+'): '+(d===0?'the same':Math.abs(d).toFixed(2)+' kg '+(d>0?'more':'less')))});

/* F06 one tap copies the latest weight into the target field; the owner still decides and saves. */
r17TargetSheet=r20Wrap(r17TargetSheet,()=>{
 const pet=currentPet(),input=r20Sheet()?.querySelector('form[data-form=r17Target] [name=target]'),last=pet&&r17LatestWeight(pet);if(!input||!last)return;
 input.after(r20Html('<button type="button" class="button outline wide" data-action="r20TargetFill">'+esc(r17T('帶入最近一次體重 '+Number(last.weight_kg).toFixed(2)+' 公斤','Use the latest weight, '+Number(last.weight_kg).toFixed(2)+' kg'))+'</button>'))});
function r20TargetFill(){const pet=r17NeedPet(),last=r17LatestWeight(pet),input=r20Sheet()?.querySelector('form[data-form=r17Target] [name=target]');if(!last||!input)return;input.value=Number(last.weight_kg).toFixed(2);input.focus()}

/* F07 contacts remember when they were last called from here. */
r17ContactsSheet=r20Wrap(r17ContactsSheet,()=>{
 const host=r20Sheet();if(!host)return;for(const c of r17Read().contacts){if(!c.called)continue;const row=[...host.querySelectorAll('[data-r17-contact]')].find(x=>x.dataset.r17Contact===c.id);
  row?.querySelector('.r17-contact-text')?.append(r20Html('<small data-r20-called>'+esc(r17T('上次從這裡撥打：','Last called from here: ')+r18AgoSafe(c.called))+'</small>'))}});
function r18AgoSafe(day){if(typeof r18Ago==='function')return r18Ago(day);return day}
document.addEventListener('click',event=>{const a=event.target?.closest?.('[data-r17-call]');if(!a)return;try{const id=a.closest('[data-r17-contact]')?.dataset.r17Contact,d=r17Read(),c=d.contacts.find(x=>x.id===id);
 if(c&&c.called!==localDate()){c.called=localDate();localStorage.setItem(R17_PREFIX+r17Scope(),JSON.stringify(d))}}catch(e){r17Report(e)}},true);

/* F08 last week's total next to this week; F09 what is left this week, as plain division. */
r17GoalBar=(base=>function(pet,goal){const html=base(pet,goal);try{
 const today=localDate(),mon=r17Monday(today),last=r17WeekMinutes(pet,addDays(mon,-1)),done=r17WeekMinutes(pet),left=7-Math.round((dayNumber(today)-dayNumber(mon))),need=Math.max(0,goal-done),per=Math.ceil(need/left);
 const extra='<small data-r20-goal-last>'+esc(r17T('上週共 '+last+' 分鐘（這週 '+r20Delta(done-last,' 分鐘')+'）','Last week: '+last+' min (this week '+r20Delta(done-last,' min')+')'))+'</small>'+
  (need?'<small data-r20-goal-left>'+esc(r17T('這週還剩 '+left+' 天（含今天），平均每天約 '+per+' 分鐘就能達成。',left+(left===1?' day':' days')+' left this week (including today): about '+per+' min a day reaches it.'))+'</small>':'');
 return html.replace(/<\/div>$/,extra+'</div>')}catch(e){r17Report(e);return html}})(r17GoalBar);

/* F10 learned cues show the day they were marked as learned. */
r17TricksSheet=r20Wrap(r17TricksSheet,()=>{
 const pet=currentPet(),host=r20Sheet();if(!pet||!host)return;for(const x of r17PetView(pet).tricks){if(!x.learned)continue;const row=[...host.querySelectorAll('[data-r17-trick]')].find(r=>r.dataset.r17Trick===x.id);
  row?.querySelector('.r17-contact-text')?.append(r20Html('<small data-r20-learned>'+esc(r17T('🎓 '+x.learned+' 學會','🎓 Learned on '+x.learned))+'</small>'))}});

/* F11 show only what is not packed yet; F12 a clear "all set" line when everything is ticked. */
r17TripSheet=r20Wrap(r17TripSheet,()=>{
 const pet=currentPet(),host=r20Sheet(),box=host?.querySelector('[data-r17-trip]');if(!pet||!box)return;const list=r17List(r17PetView(pet),'trip'),open=list.filter(x=>!x.done).length;
 if(list.length&&!open){r20Live.tripOpen=false;box.before(r20Html('<p class="r17-result" data-r20-trip-ready role="status">'+esc(r17T('✅ 全部準備好了，可以出門！下次出門前按「全部取消打勾」就能重用。','✅ All packed — off you go! Tap “Untick all” before the next outing to reuse the list.'))+'</p>'));return}
 if(open===list.length&&!r20Live.tripOpen)return;
 box.before(r20Html('<button type="button" class="button outline wide" data-action="r20TripOnly" aria-pressed="'+r20Live.tripOpen+'" data-r20-trip-only>'+esc(r20Live.tripOpen?r17T('顯示全部（'+list.length+'）','Show everything ('+list.length+')'):r17T('只看還沒準備的（'+open+'）','Show only what is not packed ('+open+')'))+'</button>'));
 if(r20Live.tripOpen)box.querySelectorAll('.r17-tick.on').forEach(b=>{const row=b.closest('.r17-item');if(row){row.hidden=true;row.style.display='none'}})});
function r20TripOnly(){r20Live.tripOpen=!r20Live.tripOpen;return r17TripSheet()}

/* F13 milestones show how old the pet was that day, when a birthday is on the profile. */
function r20AgeAt(pet,date){const n=petAgeMonths(pet,date);if(n===null)return '';const y=Math.floor(n/12),m=n%12;
 return r17T('那時 '+[y?y+' 歲':'',m||!y?m+' 個月':''].filter(Boolean).join(' ')+'大',(y?y+(y===1?' year':' years'):'')+(y&&m?' ':'')+(m||!y?m+(m===1?' month':' months'):'')+' old then')}
r17MilesSheet=r20Wrap(r17MilesSheet,()=>{
 const pet=currentPet(),host=r20Sheet();if(!pet||!host)return;const rows=new Map(r17Rows('diary_entries','🏅',pet).map(r=>[r.id,r]));
 host.querySelectorAll('[data-r17-history] .entry').forEach(e=>{const r=rows.get(e.querySelector('[data-action=editDiary]')?.dataset.id),age=r&&r20AgeAt(pet,String(r.occurred_on)),small=e.querySelector('.entry-text small');if(age&&small){const t=document.createElement('small');t.dataset.r20Age='';t.textContent=age;small.after(t)}})});

/* F14 the recap compares its counts with the period just before it. */
function r20PrevRange(kind,today=localDate()){
 if(kind==='week')return [addDays(r17Monday(today),-7),addDays(today,-7)];if(kind==='year'){const t=r17ShiftMonths(today,-12);return [t.slice(0,4)+'-01-01',t]}
 if(kind==='last'){const t=r17ShiftMonths(today.slice(0,8)+'01',-1);return [r17ShiftMonths(t,-1),addDays(t,-1)]}const t=r17ShiftMonths(today,-1);return [t.slice(0,8)+'01',t]}
function r20Counts(pet,from,to){const inR=d=>d>=from&&d<=to,walks=meta.state.walk_sessions.filter(r=>r.pet_id===pet.id&&inR(localDate(new Date(r.started_at))));
 return {diary:meta.state.diary_entries.filter(r=>r.pet_id===pet.id&&inR(String(r.occurred_on))).length,walks:walks.length,minutes:Math.round(walks.reduce((n,r)=>n+Number(r.duration_seconds||0),0)/60),health:meta.state.health_records.filter(r=>r.pet_id===pet.id&&inR(String(r.occurred_on))).length}}
r17RecapSheet=r20Wrap(r17RecapSheet,()=>{
 const pet=currentPet(),stats=r20Sheet()?.querySelector('[data-r17-recap]');if(!pet||!stats)return;const [f,t]=r17Range(r17Live.recap),[pf,pt]=r20PrevRange(r17Live.recap),now=r20Counts(pet,f,t),was=r20Counts(pet,pf,pt);
 (stats.parentElement.querySelector('[data-r17-recap-moods]')||stats).after(r20Html('<p class="caption" data-r20-recap-delta>'+esc(r17T('和前一段（'+r17Md(pf)+' ～ '+r17Md(pt)+'）比：日記 '+r20Delta(now.diary-was.diary)+'、活動 '+r20Delta(now.walks-was.walks,' 次')+'、活動時間 '+r20Delta(now.minutes-was.minutes,' 分鐘')+'、健康紀錄 '+r20Delta(now.health-was.health),
  'Compared with the period before ('+r17Md(pf)+' to '+r17Md(pt)+'): diary '+r20Delta(now.diary-was.diary)+', activities '+r20Delta(now.walks-was.walks)+', activity time '+r20Delta(now.minutes-was.minutes,' min')+', health records '+r20Delta(now.health-was.health)))+'</p>'))});

/* F15 the mood calendar counts the days with an entry and offers a way back to this month. */
r17MoodSheet=r20Wrap(r17MoodSheet,()=>{
 const pet=currentPet(),host=r20Sheet(),cal=host?.querySelector('[data-r17-cal]');if(!pet||!cal)return;const m=r17Live.cal,now=localDate().slice(0,7),days=new Set(meta.state.diary_entries.filter(r=>r.pet_id===pet.id&&String(r.occurred_on).startsWith(m)).map(r=>String(r.occurred_on))).size;
 cal.after(r20Html('<p class="caption" data-r20-mood-days>'+esc(r17T('這個月有 '+days+' 天寫了日記','Diary entries on '+days+(days===1?' day':' days')+' this month'))+'</p>'));
 if(m!==now)host.querySelector('.r17-cal-nav')?.after(r20Html('<button type="button" class="button outline wide" data-action="r17Moods" data-id="'+now+'" data-r20-mood-now>'+esc(r17T('回到本月','Back to this month'))+'</button>'))});

Object.assign(R17_ACTIONS,{r20EpCopy:()=>r20EpCopy(),r20TargetFill:()=>r20TargetFill(),r20TripOnly:()=>r20TripOnly()});
try{r17Styles();r17Decorate()}catch(e){r17Report(e)}
