/* Claude round 26 (2026-11-18): owner's 02:3x request — check every field and button, merge what belongs together,
   then build. Part A merges tool tiles of the same kind (two-in-one entries with a switch at the top, like the
   existing 里程碑／新體驗 pair) and makes the two weekly activity goals one number. Part B is the 📅 calendar overview
   in the care toolbox (PD30 R16): every reminder that can go into the phone calendar, what was already sent there,
   what changed since, one combined file, and how to remove old events. See docs/CLAUDE_ROUND_20261118C.md.
   Appended after CLAUDE ROUND 25 (node scripts/sync_claude_round26.cjs); no existing app.js line changes. */
const R26_PREFIX='pawdays-r26:';
const r26Live={filter:'all'};
function r26T(z,e){return uiCopy(z,e)}

/* ---------- A. Merge tools of the same kind ---------- */
const R26_GROUPS=[
 {lead:'r17Hold',page:'health',icon:'⚖️',name:['體重工具','Weight tools'],sub:['秤重和目標體重','Weigh and target'],members:[['r17Hold','⚖️','秤重','Weigh','r17HoldSheet'],['r17Target','🧭','目標體重','Target weight','r17TargetSheet']]},
 {lead:'r17Breath',page:'health',icon:'🫁',name:['呼吸與計時','Breathing & timer'],sub:['呼吸計數和事件計時','Breath count and episode timer'],members:[['r17Breath','🫁','呼吸計數','Breath count','r17BreathSheet'],['r17Episode','⏱️','事件計時','Episode timer','r17EpisodeSheet']]},
 {lead:'r17Trip',page:'walk',icon:'🎒',name:['出門與路線','Outings & routes'],sub:['出門清單和散步路線','Outing list and walking routes'],members:[['r17Trip','🎒','出門清單','Outing list','r17TripSheet'],['r24Routes','🗺️','散步路線','Walking routes','r24Sheet']]},
 {lead:'r18Pals',page:'walk',icon:'🐾',name:['玩伴與遊戲','Playmates & games'],sub:['玩伴名單和今天玩什麼','Playmates and play picker'],members:[['r18Pals','🐾','玩伴名單','Playmates','r18PalsSheet'],['r18Ideas','🎲','今天玩什麼','Play picker','r18IdeasSheet']]}];
const R26_HIDDEN=['r17Target','r17Episode','r18Ideas','r17Goal'];
function r26GroupOf(a){return R26_GROUPS.find(g=>g.members.some(m=>m[0]===a))}
function r26SwitchHtml(g,on){return r18Switch('data-r26-switch="'+g.lead+'"',r26T(...g.name),g.members.map(([a,e,zh,en])=>[a,a,e+' '+r26T(zh,en)]),on)}
function r26AddSwitch(a){const g=r26GroupOf(a);if(!g)return;const host=document.querySelector('.modal [data-r17-sheet],.modal [data-r18-sheet],.modal [data-r24-sheet]');
 if(!host||host.querySelector(':scope > [data-r26-switch]'))return;host.insertAdjacentHTML('afterbegin',r26SwitchHtml(g,a))}
/* app.js is loaded as a module in the real app, so its functions are not properties of window: wrap each one by name. */
function r26Wrap(base,a,after){return function(...args){const r=base.apply(this,args);try{r26AddSwitch(a);if(after)after()}catch(e){r17Report(e)}return r}}
r17HoldSheet=r26Wrap(r17HoldSheet,'r17Hold',()=>r26WeighModes());r17TargetSheet=r26Wrap(r17TargetSheet,'r17Target');
r17BreathSheet=r26Wrap(r17BreathSheet,'r17Breath');r17EpisodeSheet=r26Wrap(r17EpisodeSheet,'r17Episode');
r17TripSheet=r26Wrap(r17TripSheet,'r17Trip');r24Sheet=r26Wrap(r24Sheet,'r24Routes');
r18PalsSheet=r26Wrap(r18PalsSheet,'r18Pals');r18IdeasSheet=r26Wrap(r18IdeasSheet,'r18Ideas');
/* Owner 03:3x: big dogs cannot be held — the weighing sheet also takes a weight read straight off the scale. */
const R26_WEIGH_KEY='pawdays-r26-weigh';
function r26WeighMode(){try{return localStorage.getItem(R26_WEIGH_KEY)==='direct'?'direct':'hold'}catch{return 'hold'}}
function r26WeighModes(){const m=document.querySelector('.modal'),form=m?.querySelector('form[data-form=r17Hold]');if(!form||form.querySelector('[data-r26-weigh]'))return;
 const h=m.querySelector('.modal-top h3');if(h)h.textContent=r26T('秤重','Weigh');m.querySelector('[role=dialog],.modal')?.setAttribute?.('aria-label',r26T('秤重','Weigh'));
 const total=form.querySelector('[name=total]'),self=form.querySelector('[name=self]'),out=form.querySelector('[data-r17-hold]'),note=m.querySelector('[data-r17-sheet] > .caption, [data-r17-sheet] > p:not([data-r26-switch])');
 const directLabel=r26T('直接秤','On the scale'),holdLabel=r26T('抱著秤','Holding them');
 const hint=r26T('輸入體重後，這裡會顯示換算結果。','Enter a weight to see the conversion here.');
 form.insertAdjacentHTML('afterbegin','<div class="r17-seg" role="group" data-r26-weigh aria-label="'+esc(r26T('怎麼秤','How you weigh'))+'"><button type="button" data-r26-mode="direct">🐕 '+esc(directLabel)+'</button><button type="button" data-r26-mode="hold">🤱 '+esc(holdLabel)+'</button></div><input type="hidden" name="r26_mode" value="hold">'+
  '<fieldset class="r26-weigh-fields" data-r26-direct aria-label="'+esc(directLabel)+'" hidden disabled><p class="caption">'+esc(r26T('大狗或願意站上體重計的毛孩：直接填體重計上的數字。','Big dogs, or pets that stay on the scale: type the number on the scale.'))+'</p>'+
  '<label class="field" for="r26-direct-kg">'+esc(r26T('牠的體重（公斤）','Your pet’s weight (kg)'))+'</label><input class="input" id="r26-direct-kg" name="r26_kg" inputmode="decimal" data-no-quick maxlength="6" autocomplete="off" aria-describedby="r26-direct-conversion">'+
  '<p class="r17-result" id="r26-direct-conversion" data-r26-direct-conversion role="status">'+esc(hint)+'</p></fieldset>');
 const direct=form.querySelector('[data-r26-direct]'),hold=document.createElement('fieldset');
 hold.className='r26-weigh-fields';hold.setAttribute('aria-label',holdLabel);
 const holdNodes=[total.previousElementSibling,total,self.previousElementSibling,self,out,form.querySelector('[data-r20-hold-diff]')].filter(Boolean);
 direct.after(hold);hold.append(...holdNodes);
 const set=mode=>{
  const holding=mode==='hold';
  form.elements.r26_mode.value=mode;
  for(const b of form.querySelectorAll('[data-r26-mode]')){const on=b.dataset.r26Mode===mode;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))}
  direct.hidden=direct.disabled=holding;hold.hidden=hold.disabled=!holding;
  form.querySelector('button[type=submit]').textContent=holding?r17T('存成體重紀錄','Save as a weight record'):'＋ '+r26T('新增體重紀錄','Add weight record');
  if(note&&!note.closest('form'))note.hidden=!holding;
 };
 const preview=direct.querySelector('[data-r26-direct-conversion]');
 form.elements.r26_kg.addEventListener('input',event=>{
  const raw=event.currentTarget.value.trim();
  let message=hint;
  if(raw)try{
   const kg=r26DirectKg(raw);
   message=t('weight.preview.ok',{kg:kg.toFixed(2),g:String(Math.round(kg*1000))});
  }catch(error){message=error.message}
  if(preview.textContent!==message)preview.textContent=message;
 });
 form.addEventListener('click',e=>{const b=e.target.closest?.('[data-r26-mode]');if(!b)return;set(b.dataset.r26Mode);try{localStorage.setItem(R26_WEIGH_KEY,b.dataset.r26Mode)}catch{}});
 set(r26WeighMode())}
function r26DirectKg(value){return r17Num(value,0.01,200,r26T('牠的體重','Your pet’s weight'),2)}
async function r26DirectSave(v){const pet=r17NeedPet(),raw=String(v.r26_kg||'').trim();if(!raw)throw Error(r26T('請填牠的體重','Enter your pet’s weight'));
 const kg=r26DirectKg(raw),date=r17Date(v.occurred_on,r17T('日期','The date'));
 await r17Record('health_records',{pet_id:pet.id,kind:'weight',occurred_on:date,note:defaultNote('體重'),weight_kg:kg});
 toast(r26T('已新增體重紀錄：'+kg.toFixed(2)+' 公斤','Weight record added: '+kg.toFixed(2)+' kg'),'success');close();meta.tab='health';render()}
for(const key of ['health','walk']){const t=R18_PAGES[key]?.tools;if(Array.isArray(t))for(let i=t.length-1;i>=0;i--)if(R26_HIDDEN.includes(t[i]))t.splice(i,1)}
/* The walking-route tile now lives inside 「出門與路線」. */
r24Tile=function(){};
const r26BasePanel=r18Panel;
r18Panel=function(key,pet){const panel=r26BasePanel(key,pet);
 for(const g of R26_GROUPS){if(g.page!==key)continue;const b=panel.querySelector('[data-action="'+g.lead+'"]');if(!b)continue;
  b.dataset.r26Group='';b.innerHTML='<span class="cl-ic" aria-hidden="true">'+g.icon+'</span>'+esc(r26T(...g.name))+'<span class="cl-sub">'+esc(r26T(...g.sub))+'</span>'}
 return panel};
/* One weekly activity goal: the Activity tools keep one 🎯 tile; both sheets read and save the same number. */
function r26PetGoal(pet){return r17PetView(pet).goalMin}
function r26SetR17Goal(pet,min){const d=r17Read();r17PetData(d,pet).goalMin=Number.isInteger(min)&&min>=10&&min<=10080?min:null;r17Save(d)}
const r26BaseGoalSave=r17GoalSave,r26BaseGoalClear=r17GoalClear;
r17GoalSave=function(v){const r=r26BaseGoalSave(v),pet=currentPet(),g=pet?r26PetGoal(pet):null;if(g&&g<=5000)saveInsightPrefs({weekly_goal_min:g});return r};
r17GoalClear=function(){const r=r26BaseGoalClear();saveInsightPrefs({weekly_goal_min:0});return r};
const r26BaseGoalSheet=r17GoalSheet;
r17GoalSheet=function(...args){const r=r26BaseGoalSheet.apply(this,args),host=document.querySelector('.modal [data-r17-sheet]');
 if(host&&!host.querySelector('[data-r26-goal-same]'))host.insertAdjacentHTML('afterbegin','<p class="caption" data-r26-goal-same>'+esc(r26T('這裡和活動頁的「🎯 每週目標」是同一個目標，改哪一邊都一樣。','This is the same goal as “🎯 Weekly goal” on the Activity page; changing either one changes both.'))+'</p>');return r};
/* The insight goal sheet is reached through the insight action table, so it is decorated after it opens. */
function r26InsightGoalBefore(){const pet=currentPet(),old=pet?r26PetGoal(pet):null;if(pet&&old&&!insightPrefs().weekly_goal_min&&old<=5000)saveInsightPrefs({weekly_goal_min:old})}
function r26InsightGoalAfter(){const form=document.querySelector('.modal form[data-form=insightGoal]');
 if(form&&!document.querySelector('.modal [data-r26-week]'))form.insertAdjacentHTML('afterend','<button type="button" class="button outline wide" data-r26-week data-action="r17Goal">📅 '+esc(r26T('看本週（週一到週日）進度和上週比較','This week (Mon–Sun) and last week'))+'</button>')}
function r26GoalAfterInsight(){const pet=currentPet();if(!pet)return;const g=insightPrefs().weekly_goal_min;r26SetR17Goal(pet,g>=10?g:null)}
/* When both goal boxes would show on the Activity page, keep one: the 7-day line moves under the weekly bar. */
function r26GoalOne(){const s=document.getElementById('screen');if(!s||meta.tab!=='walk')return;const bar=s.querySelector('[data-r17-goal]'),ins=s.querySelector('[data-insight-panel=walk] [data-insight-goal]');
 if(!bar||!ins||bar.contains(ins))return;for(const n of [...ins.children])if(!n.matches('p.caption'))n.remove();ins.classList.add('r26-goal-line');bar.querySelector('[data-r17-goal-bar]')?.append(ins)}

/* ---------- B. 📅 Calendar overview (care toolbox) ---------- */
const R26_KINDS=[['med','💊','用藥','Medicine'],['routine','🧽','例行照護','Routine care'],['visit','🩺','回診','Vet visits'],['anniv','🎂','紀念日','Anniversaries'],['supply','🛒','用品用完日','Supply run-out'],['pin','📌','釘選提醒','Pinned reminders'],['claim','🧾','理賠送件期限','Claim deadlines']];
function r26Key(){return R26_PREFIX+r17Scope()}
function r26Read(){try{const v=JSON.parse(localStorage.getItem(r26Key())||'null');return v&&typeof v==='object'&&v.pets&&typeof v.pets==='object'?v:{pets:{},home:false}}catch{return {pets:{},home:false}}}
function r26Write(d){try{localStorage.setItem(r26Key(),JSON.stringify(d))}catch{throw Error(r26T('這台裝置的儲存空間不足，沒有存到','This device is out of storage; nothing was saved'))}}
function r26Log(pet){const d=r26Read(),v=d.pets[pet.id];const out={};if(v&&typeof v==='object')for(const [k,x] of Object.entries(v))if(x&&typeof x.sig==='string'&&validDate(String(x.on||'')))out[k]={sig:x.sig.slice(0,400),on:x.on,how:x.how==='file'?'file':'open'};return out}
function r26Mark(pet,keys,how){const d=r26Read(),items=r26Items(pet),box=d.pets[pet.id]&&typeof d.pets[pet.id]==='object'?d.pets[pet.id]:{};
 for(const k of keys){const it=items.find(x=>x.key===k);if(it)box[k]={sig:it.sig,on:localDate(),how}}d.pets[pet.id]=box;r26Write(d)}
function r26Forget(pet,key){const d=r26Read();if(d.pets[pet.id])delete d.pets[pet.id][key];r26Write(d)}
function r26Ev(uid,title,day,time,alarms,extra={}){return {uid,title:String(title).slice(0,120),start:day+'T'+time,durationMin:15,alarmsMin:alarms,...extra}}
function r26Items(pet){
 const out=[],today=localDate(),memo=isMemorialPet(pet);
 if(!memo){
  for(const m of (meta.state.medications||[]).filter(x=>x.pet_id===pet.id&&x.active)){let ev=[];try{ev=calendarEventsForMed(m,pet)}catch{}
   out.push({key:'med:'+m.id,kind:'med',title:m.name+(m.dose?' '+m.dose:''),day:ev[0]?.start.slice(0,10)||'',time:ev[0]?.start.slice(11,16)||'',repeat:!!ev[0]?.repeat,sig:ev.length?ev.map(e=>e.uid).join('|'):'none',events:ev,act:['medCalendar',m.id],blocked:ev.length?'':r26T('還沒填吃藥時間，請先到用藥設定填','No dose time yet; add one in the medicine settings')})}
  for(const r of routineRows(pet).filter(x=>!x.paused)){let ev=[];try{ev=calendarEventsForRoutine(r,pet)}catch{}
   out.push({key:'routine:'+r.id,kind:'routine',title:r.title,day:ev[0]?.start.slice(0,10)||r.next_due_on,time:ev[0]?.start.slice(11,16)||'',repeat:!!ev[0]?.repeat||ev.length>1,sig:ev.length?ev.map(e=>e.uid).join('|'):'none',events:ev,act:['routineCalendar',r.id],blocked:ev.length?'':r26T('這個排程沒有可加入的日期','This schedule has no date to add')})}
  for(const h of (meta.state.health_records||[]).filter(x=>x.pet_id===pet.id&&x.next_visit_at)){let ev;try{ev=calendarEventForVisit(h,pet)}catch{continue}const day=ev.start.slice(0,10);if(day<today)continue;
   out.push({key:'visit:'+h.id,kind:'visit',title:h.clinic_name||r26T('回診','Vet visit'),day,time:ev.start.slice(11,16),repeat:false,sig:ev.uid,events:[ev],act:['calendarVisit',h.id],blocked:''})}
  for(const s of supList(pet)){if(s.r21?.paused)continue;const left=Math.max(0,supLeft(s)),day=addDays(today,left),sig=calendarSig([s.name,s.opened_on,s.days]);
   out.push({key:'supply:'+s.id,kind:'supply',title:s.name,day,time:'09:00',repeat:false,sig,events:[r26Ev('supply-'+safeUid(s.id)+'-'+sig,'🛒 '+pet.name+'｜'+s.name+r26T(' 預計用完',' runs out'),day,'09:00',[2880],{description:r26T('PawDays 依開封日與可用天數估算，只是提醒。','Estimated by PawDays from the opening date and days of use; reminder only.')})],act:['supplyIcs',s.id],blocked:''})}
  for(const c of r22List(pet)){if(!c.due_on||c.due_on<today||!['prep','more'].includes(c.status))continue;const sig=calendarSig([c.title,c.due_on,c.insurer]);
   out.push({key:'claim:'+c.id,kind:'claim',title:c.title,day:c.due_on,time:'09:00',repeat:false,sig,events:[r26Claim(c,pet,sig)],act:['r26ClaimIcs',c.id],blocked:''})}
 }
 for(const type of ['birthday','joined']){let n=null;try{n=anniversarySchedule(type)}catch{}if(!n)continue;const sig=calendarSig([type,n.date,n.time,n.remindOn]);
  const label=type==='birthday'?r26T('生日','Birthday'):r26T('收編日','Adoption day');
  out.push({key:'anniv:'+type,kind:'anniv',title:label,day:n.date,time:n.time,repeat:false,sig,events:[r26Ev('anniv-'+type+'-'+sig,'🎂 '+pet.name+'｜'+label,n.date,n.time,[dayNumber(n.date)-dayNumber(n.remindOn)>0?(dayNumber(n.date)-dayNumber(n.remindOn))*1440:0])],act:['anniversaryCalendar',type],blocked:''})}
 for(const p of r17PetView(pet).pins){if(!p.rem)continue;const next=r24Next(p.rem);if(!next)continue;const sig=calendarSig([p.text,p.rem]),freq={day:'DAILY',week:'WEEKLY',month:'MONTHLY'}[p.rem.every];
  out.push({key:'pin:'+p.id,kind:'pin',title:p.text,day:next,time:p.rem.at,repeat:!!freq,sig,events:[r26Ev('pin-'+safeUid(p.id)+'-'+sig,'📌 '+pet.name+'｜'+p.text,p.rem.on,p.rem.at,[0],freq?{repeat:{freq,interval:1,...(p.rem.times?{count:p.rem.times}:{})}}:{})],act:['r24PinIcs',p.id],blocked:''})}
 return out}
function r26Claim(c,pet,sig){return r26Ev('claim-'+safeUid(c.id)+'-'+sig,'🧾 '+pet.name+'｜'+r26T('理賠送件期限：','Claim deadline: ')+c.title,c.due_on,'09:00',[4320,0],{description:r26T('PawDays 理賠追蹤：請確認文件都準備好了再送件。','PawDays claim tracker: check the documents before filing.')})}
function r26State(it,log){const l=log[it.key];return !l?'new':l.sig===it.sig?'same':'changed'}
/* The phone calendar file, same layout as the app's own calendar route (Taipei time). */
function r26IcsText(events,name){
 const enc=new TextEncoder(),x=s=>String(s).replace(/\\/g,'\\\\').replace(/;/g,'\\;').replace(/,/g,'\\,').replace(/\r\n|\r|\n/g,'\\n'),pad=n=>String(n).padStart(2,'0');
 const loc=s=>s.slice(0,10).replace(/-/g,'')+'T'+s.slice(11,16).replace(':','')+'00';
 const endOf=(s,min)=>{const [y,mo,d]=s.slice(0,10).split('-').map(Number),[h,mi]=s.slice(11,16).split(':').map(Number),t=new Date(Date.UTC(y,mo-1,d,h,mi)+min*60000);return t.getUTCFullYear()+pad(t.getUTCMonth()+1)+pad(t.getUTCDate())+'T'+pad(t.getUTCHours())+pad(t.getUTCMinutes())+'00'};
 const utc=t=>t.toISOString().replace(/[-:]/g,'').replace(/\.\d+/,'');
 const trig=m=>!m?'PT0S':m%1440===0?'-P'+m/1440+'D':m%60===0?'-PT'+m/60+'H':'-PT'+m+'M';
 const rule=r=>{const p=['FREQ='+r.freq];if(r.interval>1)p.push('INTERVAL='+r.interval);if(r.byDay?.length)p.push('BYDAY='+r.byDay.join(','));if(r.count)p.push('COUNT='+r.count);if(r.until){const [y,mo,d]=r.until.split('-').map(Number);p.push('UNTIL='+utc(new Date(Date.UTC(y,mo-1,d,23,59,59)-8*3600000)))}return p.join(';')};
 const fold=line=>{if(enc.encode(line).length<=75)return line;const out=[];let cur='',b=0,lim=75;for(const ch of line){const n=enc.encode(ch).length;if(b+n>lim){out.push(cur);cur='';b=0;lim=74}cur+=ch;b+=n}out.push(cur);return out.join('\r\n ')};
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//Calendar overview//ZH-TW','CALSCALE:GREGORIAN','METHOD:PUBLISH','X-WR-CALNAME:'+x(name),'X-WR-TIMEZONE:Asia/Taipei','BEGIN:VTIMEZONE','TZID:Asia/Taipei','BEGIN:STANDARD','TZOFFSETFROM:+0800','TZOFFSETTO:+0800','TZNAME:CST','DTSTART:19700101T000000','END:STANDARD','END:VTIMEZONE'],stamp=utc(new Date());
 for(const e of events){lines.push('BEGIN:VEVENT','UID:'+e.uid+'@pawdays.app','DTSTAMP:'+stamp,'DTSTART;TZID=Asia/Taipei:'+loc(e.start),'DTEND;TZID=Asia/Taipei:'+endOf(e.start,e.durationMin||15),'SUMMARY:'+x(e.title));
  if(e.repeat)lines.push('RRULE:'+rule(e.repeat));if(e.description)lines.push('DESCRIPTION:'+x(e.description));if(e.location)lines.push('LOCATION:'+x(e.location));
  (e.alarmsMin||[0]).forEach(m=>lines.push('BEGIN:VALARM','TRIGGER:'+trig(m),'ACTION:DISPLAY','DESCRIPTION:'+x(e.title),'END:VALARM'));lines.push('END:VEVENT')}
 lines.push('END:VCALENDAR');return lines.map(fold).join('\r\n')+'\r\n'}
function r26Download(name,text){const url=URL.createObjectURL(new Blob([text],{type:'text/calendar'})),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)}
function r26KindMeta(k){return R26_KINDS.find(x=>x[0]===k)||R26_KINDS[0]}
function r26Md(day){if(!isEnglishUI())return mdText(day);const [y,m,d]=day.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('en-US',{month:'short',day:'numeric',weekday:'short'})}
function r26When(it){if(!it.day)return '';return r26Md(it.day)+(it.time?' '+it.time:'')+(it.repeat?r26T('（重複）',' (repeats)'):'')}
function r26Ago(on){const n=dayNumber(localDate())-dayNumber(on);return n<=0?r26T('今天','today'):r26T(n+' 天前',n+(n===1?' day ago':' days ago'))}
function r26Sheet(){
 const pet=r17NeedPet(),items=r26Items(pet),log=r26Log(pet),st=Object.fromEntries(items.map(it=>[it.key,r26State(it,log)])),f=r26Live.filter;
 const n={all:items.length,new:items.filter(it=>st[it.key]==='new'&&!it.blocked).length,changed:items.filter(it=>st[it.key]==='changed').length,same:items.filter(it=>st[it.key]==='same').length};
 const shown=items.filter(it=>f==='all'||st[it.key]===f),soon=addDays(localDate(),30),next=items.filter(it=>it.day&&it.day<=soon).sort((a,b)=>(a.day+a.time).localeCompare(b.day+b.time));
 const chip=(k,zh,en)=>'<button type="button" data-action="r26Filter" data-id="'+k+'" class="'+(f===k?'on':'')+'" aria-pressed="'+(f===k)+'">'+esc(r26T(zh,en))+' '+n[k]+'</button>';
 const row=it=>{const [,e,zh,en]=r26KindMeta(it.kind),s=st[it.key],l=log[it.key];
  const stText=it.blocked?it.blocked:s==='new'?r26T('還沒從 PawDays 加入行事曆','Not sent to the calendar from PawDays yet'):s==='same'?r26T((l.how==='file'?'已下載行事曆檔 ':'已開啟加入 ')+r26Ago(l.on)+'，內容沒變',(l.how==='file'?'Calendar file downloaded ':'Opened for the calendar ')+r26Ago(l.on)+'; unchanged'):r26T('⚠️ 加入後內容改過了，行事曆裡還是舊的','⚠️ Changed after it was added; the calendar still has the old one');
  return '<div class="r26-item" data-r26-item="'+esc(it.key)+'" data-st="'+(it.blocked?'blocked':s)+'"><label class="r26-pick"><input type="checkbox" name="k" value="'+esc(it.key)+'"'+(it.blocked?' disabled':'')+' aria-label="'+esc(r26T('勾選 ','Select ')+it.title)+'"></label>'+
   '<div class="r26-text"><strong>'+e+' '+esc(it.title)+'</strong><small>'+esc(r26T(zh,en))+(it.day?' · '+esc(r26When(it)):'')+'</small><small class="r26-st">'+esc(stText)+'</small></div>'+
   '<div class="r26-acts">'+(it.blocked?'':'<button type="button" class="button outline" data-action="r26Add" data-id="'+esc(it.key)+'">'+esc(s==='changed'?r26T('重新加入','Add again'):r26T('加入','Add'))+'</button>')+
   (l?'<button type="button" class="button outline" data-action="r26Forget" data-id="'+esc(it.key)+'" aria-label="'+esc(r26T('我已從行事曆刪掉：','I removed it from the calendar: ')+it.title)+'">'+esc(r26T('已刪掉','Removed'))+'</button>':'')+'</div></div>'};
 const home=r26Read().home===true;
 const html='<div data-r26-cal>'+r17Note('把 '+pet.name+' 所有可以放進手機行事曆的提醒集中在這裡：一項一項加入，或勾選後下載成一個行事曆檔。行事曆裡的行程不會跟著 PawDays 自動更新，內容改過的會標出來。','Everything for '+pet.name+' that can go into the phone calendar is collected here: add items one by one, or tick several and download one calendar file. Calendar events do not update with PawDays; changed ones are marked.')+
  '<p class="r26-count" data-r26-count><strong>'+esc(r26T('共 '+n.all+' 項','Total '+n.all))+'</strong> · '+esc(r26T('還沒加入 '+n.new+'・內容改過 '+n.changed+'・已加入 '+n.same,n.new+' not added · '+n.changed+' changed · '+n.same+' added'))+'</p>'+
  (items.length?'<div class="r17-seg" role="group" data-r26-filter aria-label="'+esc(r26T('篩選','Filter'))+'">'+chip('all','全部','All')+chip('new','還沒加入','Not added')+chip('changed','內容改過','Changed')+'</div>'+
   '<form data-form="r26Bundle" novalidate><div class="r26-list" data-r26-list>'+(shown.length?shown.map(row).join(''):'<p class="caption" data-r26-none>'+esc(r26T('這個篩選沒有項目。','Nothing matches this filter.'))+'</p>')+'</div>'+
   (shown.some(it=>!it.blocked)?'<div class="r26-pair"><button type="button" class="button outline" data-action="r26PickNew">'+esc(r26T('勾選還沒加入的','Tick the ones not added'))+'</button><button type="submit" class="button">📥 '+esc(r26T('下載勾選的行事曆檔','Download ticked as one file'))+'</button></div>':'')+'</form>'
  :'<p class="caption" data-r26-empty>'+esc(r26T(pet.name+' 目前沒有可以加入行事曆的提醒。用藥、例行照護、回診、紀念日、用品、釘選提醒和理賠送件期限設定好之後會出現在這裡。','Nothing for '+pet.name+' can go into the calendar yet. Medicine, routine care, vet visits, anniversaries, supplies, pinned reminders and claim deadlines appear here once set.'))+'</p>')+
  '<details class="r26-fold" data-r26-next><summary>🗓️ '+esc(r26T('接下來 30 天（'+next.length+' 項）','Next 30 days ('+next.length+')'))+'</summary>'+(next.length?'<ul class="r26-days">'+next.map(it=>'<li><strong>'+esc(r26When(it))+'</strong> '+r26KindMeta(it.kind)[1]+' '+esc(it.title)+'</li>').join('')+'</ul><button type="button" class="button outline wide" data-action="r26CopyNext">📋 '+esc(r26T('複製這 30 天的清單','Copy this 30-day list'))+'</button>':'<p class="caption">'+esc(r26T('30 天內沒有日期。','No dates in the next 30 days.'))+'</p>')+'</details>'+
  '<details class="r26-fold" data-r26-help><summary>🧹 '+esc(r26T('怎麼刪掉行事曆裡的舊行程？','How do I remove old calendar events?'))+'</summary><ol class="steps"><li>'+esc(r26T('打開 iPhone「行事曆」，點右上角的放大鏡。','Open the iPhone Calendar app and tap the search icon.'))+'</li><li>'+esc(r26T('搜尋「'+pet.name+'」或「PawDays」，找到舊的行程。','Search for “'+pet.name+'” or “PawDays” to find the old event.'))+'</li><li>'+esc(r26T('點進行程，拉到最下面按「刪除行程」；重複的行程可選「刪除所有未來的行程」。','Open it, scroll down and tap “Delete Event”; for repeating events choose “Delete All Future Events”.'))+'</li><li>'+esc(r26T('回到這裡按「已刪掉」，這一項就會回到「還沒加入」。','Come back and tap “Removed” so the item shows as not added again.'))+'</li></ol><p class="smallprint">'+esc(r26T('PawDays 沒辦法替你刪除或修改行事曆裡的行程，也不會知道你有沒有按「加入」；這裡記的是你從 PawDays 開啟或下載的時間。','PawDays cannot delete or change events in your calendar and cannot tell whether you tapped “Add”; this page records when you opened or downloaded from PawDays.'))+'</p></details>'+
  '<label class="r26-home"><input type="checkbox" data-r26-home'+(home?' checked':'')+'> '+esc(r26T('首頁提醒「內容改過、行事曆還是舊的」項目（預設關）','Show a Home note when calendar items changed (off by default)'))+'</label></div>';
 r18Live.tool='r26Cal';return r17Modal(r26T('📅 '+pet.name+' 的行事曆總覽','📅 '+pet.name+'’s calendar overview'),html+r17Back())}
async function r26Add(key){const pet=r17NeedPet(),it=r26Items(pet).find(x=>x.key===key);if(!it||it.blocked)return;await handleAction(it.act[0],it.act[1])}
function r26Bundle(form){const pet=r17NeedPet(),keys=[...form.querySelectorAll('input[name=k]:checked')].map(i=>i.value),items=r26Items(pet).filter(it=>keys.includes(it.key)&&!it.blocked);
 if(!items.length)throw Error(r26T('請至少勾選一項','Tick at least one item'));
 const events=items.flatMap(it=>it.events);r26Download('pawdays-'+localDate()+'-'+items.length+'.ics',r26IcsText(events,'PawDays · '+pet.name));
 r26Mark(pet,items.map(it=>it.key),'file');toast(r26T('已下載 '+items.length+' 項（'+events.length+' 個行程）的行事曆檔，打開它就能加入','Downloaded '+items.length+' items ('+events.length+' events) as one calendar file; open it to add them'),'success');return r26Sheet()}
function r26ClaimIcs(id){const pet=r17NeedPet(),c=r22List(pet).find(x=>x.id===id);if(!c?.due_on)return;const sig=calendarSig([c.title,c.due_on,c.insurer]);
 r26Download('pawdays-claim-'+c.id+'.ics',r26IcsText([r26Claim(c,pet,sig)],'PawDays · '+pet.name));toast(r26T('已下載送件期限的行事曆檔','Claim deadline calendar file downloaded'),'success')}
async function r26CopyNext(){const pet=r17NeedPet(),soon=addDays(localDate(),30),next=r26Items(pet).filter(it=>it.day&&it.day<=soon).sort((a,b)=>(a.day+a.time).localeCompare(b.day+b.time));if(!next.length)return;
 await r18Copy(r26T(pet.name+' 接下來 30 天',pet.name+' — next 30 days')+'\n'+next.map(it=>'・'+r26When(it)+' '+r26T(...r26KindMeta(it.kind).slice(2))+'：'+it.title).join('\n'))}
const R26_LOGGED={medCalendar:'med',routineCalendar:'routine',calendarVisit:'visit',anniversaryCalendar:'anniv',supplyIcs:'supply',r24PinIcs:'pin',r26ClaimIcs:'claim'};
/* Claim deadlines get their own button inside each claim card. */
function r26ClaimButtons(){const m=document.querySelector('.modal');if(!m)return;for(const card of m.querySelectorAll('[data-r22-due]')){const id=card.closest('[data-r22]')?.dataset?.r22;
 if(!id||card.nextElementSibling?.matches?.('.r26-claim-row')||!r22List().some(c=>c.id===id&&c.due_on))continue;card.insertAdjacentHTML('afterend','<p class="r26-claim-row"><button type="button" class="mini-link r26-claim-ics" data-r26-claim-ics data-action="r26ClaimIcs" data-id="'+esc(id)+'">📅 '+esc(r26T('送件期限加到行事曆','Add the deadline to the calendar'))+'</button></p>')}}
function r26HomePaint(){const s=document.getElementById('screen');s?.querySelector('[data-r26-home-note]')?.remove();if(!s||meta.tab!=='home'||r26Read().home!==true)return;const pet=currentPet();if(!pet)return;
 const log=r26Log(pet),n=r26Items(pet).filter(it=>r26State(it,log)==='changed').length;if(!n)return;
 const b=document.createElement('button');b.type='button';b.className='r26-home-note';b.dataset.r26HomeNote='';b.dataset.action='r26Cal';b.dataset.noTranslate='';b.textContent='📅 '+r26T(n+' 項提醒改過了，行事曆裡還是舊的（點這裡看）',n+' reminders changed; the calendar still has the old ones (tap to review)');
 const top=s.querySelector('[data-r25-home-banner]')||null;if(top)top.after(b);else s.prepend(b)}

R18_TOOLS.push(['r26Cal','📅','行事曆總覽','Calendar overview']);R18_BOX.push('r26Cal');R18_PLACE.r26Cal='tools';
const R26_ACTIONS={r26Cal:()=>{r26Live.filter='all';return r26Sheet()},r26Filter:id=>{r26Live.filter=['all','new','changed'].includes(id)?id:'all';return r26Sheet()},r26Add:id=>r26Add(id),r26ClaimIcs:id=>r26ClaimIcs(id),
 r26Forget:id=>{const pet=r17NeedPet();r26Forget(pet,id);toast(r26T('已標記為從行事曆刪掉','Marked as removed from the calendar'),'success');return r26Sheet()},
 r26PickNew:()=>{const m=document.querySelector('.modal [data-r26-list]');if(!m)return;let n=0;for(const row of m.querySelectorAll('[data-r26-item]')){const i=row.querySelector('input[name=k]');if(!i||i.disabled)continue;i.checked=row.dataset.st==='new'||row.dataset.st==='changed';if(i.checked)n++}toast(n?r26T('已勾選 '+n+' 項',n+' ticked'):r26T('全部都加入過了','Everything was already added'),n?'success':'warning')},
 r26CopyNext:()=>r26CopyNext()};
const R26_FORMS={r26Bundle:(v,f)=>r26Bundle(f)};
const r26BaseAction=handleAction,r26BaseSubmit=handleSubmit,r26BaseRender=render;
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(R26_ACTIONS,action))return R26_ACTIONS[action](id);
 if(action==='insightGoal'){try{r26InsightGoalBefore()}catch(e){r17Report(e)}const r=await r26BaseAction(action,id,...rest);try{r26InsightGoalAfter()}catch(e){r17Report(e)}return r}
 if(Object.hasOwn(R26_LOGGED,action)){const pet=currentPet(),r=await r26BaseAction(action,id,...rest);try{if(pet&&currentPet()?.id===pet.id){const key=R26_LOGGED[action]+':'+id,file=['supplyIcs','r24PinIcs','r26ClaimIcs'].includes(action);if(r26Items(pet).some(x=>x.key===key)&&(file||document.querySelector('.modal .calendar-go'))){r26Mark(pet,[key],file?'file':'open');if(document.querySelector('.modal [data-r26-cal]'))r26Sheet()}}}catch(e){r17Report(e)}return r}
 return r26BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){const t=form?.dataset?.form;if(Object.hasOwn(R26_FORMS,t))return R26_FORMS[t](Object.fromEntries(new FormData(form)),form);
 if(t==='r17Hold'&&form.elements.r26_mode?.value==='direct')return r26DirectSave(Object.fromEntries(new FormData(form)));
 const r=await r26BaseSubmit(form,submitter);if(t==='insightGoal'){try{r26GoalAfterInsight();render()}catch(e){r17Report(e)}}return r};
render=function(...args){const r=r26BaseRender.apply(this,args);try{r26GoalOne();r26HomePaint()}catch(e){r17Report(e)}return r};
document.addEventListener('change',e=>{const t=e.target;if(!t?.matches?.('.modal [data-r26-home]'))return;try{const d=r26Read();d.home=t.checked;r26Write(d);toast(t.checked?r26T('首頁會提醒改過的行程','Home will note changed items'):r26T('已關閉首頁提醒','Home note turned off'),'success')}catch(err){t.checked=!t.checked;toast(err.message,'error')}});
new MutationObserver(()=>{try{r26ClaimButtons()}catch{}}).observe(document.body,{childList:true,subtree:true});
(function(){if(document.getElementById('r26-css'))return;const s=document.createElement('style');s.id='r26-css';s.textContent=
 '.r26-count{margin:6px 0}.r26-list{display:grid;gap:8px;margin:8px 0}'+
 '.r26-item{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 8px;align-items:start;padding:8px 10px;border-radius:14px;background:var(--bg)}.r26-item[data-st=changed]{box-shadow:inset 4px 0 0 var(--sup-out,#a1262b)}'+
 '.r26-pick{display:flex;align-items:center;justify-content:center;min-height:44px;min-width:44px}.r26-pick input{width:22px;height:22px}'+
 '.r26-text{display:grid;gap:2px;min-width:0;overflow-wrap:anywhere}.r26-text small{color:var(--muted)}.r26-item[data-st=changed] .r26-st{color:var(--sup-out,#a1262b);font-weight:700}'+
 '.r26-acts{grid-column:1/-1;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:8px}.r26-acts .button{margin:0;min-height:44px}'+
 '.r26-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0}.r26-pair .button{margin:0;min-height:48px;white-space:normal;line-height:1.25}'+
 '.r26-fold{margin:8px 0}.r26-fold>summary{display:flex;align-items:center;min-height:44px;font-weight:700;cursor:pointer}.r26-days{margin:4px 0 8px;padding-left:20px}.r26-days li{margin:4px 0;overflow-wrap:anywhere}'+
 '.r26-home{display:flex;gap:10px;align-items:center;min-height:44px;margin:8px 0}.r26-home input{width:22px;height:22px;flex:none}'+
 '.r26-claim-row{margin:2px 0}.r26-claim-ics{min-height:44px;display:inline-flex;align-items:center}'+
 '.r26-goal-line{margin-top:6px}.r26-goal-line .caption{margin:0}'+
 '.r26-home-note{display:block;width:100%;min-height:48px;margin:0 0 10px;padding:10px 14px;border-radius:14px;border:2px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-weight:700;text-align:left;cursor:pointer;overflow-wrap:anywhere}';
 document.head.append(s)})();
try{r26HomePaint()}catch(e){}
