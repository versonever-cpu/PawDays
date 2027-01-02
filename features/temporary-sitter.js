/* PD-103 臨時保姆限時授權（畫面層）。真正的權限一律由資料庫判斷（supabase/patches/pd103-temporary-sitter-approval-required.sql）；
   這裡只負責顯示與送出。照護卡只放在記憶體：不寫 localStorage／IndexedDB／Service Worker，不進 meta.state，所以不會被備份或匯出。
   到期、撤銷、被拒絕、登出、換帳號、重新連線確認失敗時立刻清掉畫面與記憶體。 */
const SITTER_KEY='pawdays-sit',SITTER_CODE=/^[A-Za-z0-9]{24,64}$/;
const SITTER_TASKS=[['feed','🍚','餵食','Feed'],['water','💧','換水','Water'],['walk','🦮','散步','Walk'],['toilet','🚽','上廁所','Toilet']];
const sitter={user:null,seq:0,available:null,grants:[],card:null,timer:0,poll:0,watch:0,checked:0,ops:new Map(),sending:new Set(),get busy(){return this.sending.size>0},cut:0,cuts:new Map()};
const sitterT=(zh,en)=>uiCopy(zh,en);
const sitterTitle=()=>sitterT('臨時照護卡','Sitter care card');
function sitterWhen(iso){const d=new Date(iso);return Number.isFinite(d.getTime())?d.toLocaleString(currentLocale()==='en'?'en-GB':'zh-TW',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false}):''}
function sitterDevice(){const u=navigator.userAgent||'',os=/iPhone/.test(u)?'iPhone':/iPad/.test(u)?'iPad':/Android/.test(u)?'Android':/Mac/.test(u)?'Mac':/Windows/.test(u)?'Windows':'Other',b=/Edg\//.test(u)?'Edge':/CriOS|Chrome\//.test(u)?'Chrome':/FxiOS|Firefox/.test(u)?'Firefox':/Safari/.test(u)?'Safari':'Browser';return os+' '+b}
const sitterDenied=e=>e?.code==='42501'||e?.status===403||e?.code==='PGRST301';
const sitterMissing=e=>e?.code==='PGRST202'||e?.code==='PGRST205'||e?.code==='42883'||e?.code==='42P01';
function sitterContext(){if(meta.mode!=='cloud'||!meta.user)throw Error(sitterT('臨時保姆需要登入雲端帳號','Pet sitting needs a cloud account'));if(navigator.onLine===false)throw Error(sitterT('目前離線，請連線後再試','You are offline. Reconnect and try again'));return {user:meta.user.id,seq:sitter.seq,cut:sitter.cut}}
const sitterAlive=ctx=>meta.mode==='cloud'&&meta.user?.id===ctx.user&&sitter.seq===ctx.seq;
/* 授權結束後才收到的舊回覆不能用：清除時記一個號碼，比它早送出的查詢對這隻毛孩（或全部）都作廢。 */
const sitterCut=pet=>{sitter.cuts.set(pet||'*',++sitter.cut)};
const sitterStale=(at,pet)=>Math.max(sitter.cuts.get('*')||0,sitter.cuts.get(pet)||0)>at;
const sitterShown=()=>document.querySelector('.modal [data-sitter-card]')?.dataset.sitterCard;
const sitterNoAccess=()=>Error(sitterT('這個授權已到期、已撤銷或還沒開始，無法查看','This access has ended, was revoked, or has not started yet'));

/* 清除：記憶體、計時器、畫面上的卡片一起清。 */
function sitterClearCard(message){clearTimeout(sitter.timer);clearInterval(sitter.poll);sitter.timer=0;sitter.poll=0;const had=Boolean(sitter.card);sitter.card=null;sitter.ops.clear();
 if(document.querySelector('.modal [data-sitter-card]'))close();if(message&&had)toast(message,'warning')}
function sitterReset(){sitter.seq++;sitter.cuts.clear();sitter.user=null;sitter.available=null;sitter.grants=[];sitter.sending.clear();clearTimeout(sitter.watch);sitterClearCard();document.querySelector('#screen [data-sitter-home]')?.remove()}
function sitterEnded(){const id=sitter.card?.grant_id;sitterCut(sitter.card?.pet.id);sitterClearCard(sitterT('臨時照護授權已結束，照護卡已從這台裝置清除','Your sitting access has ended. The care card was cleared from this device'));if(id)sitter.grants=sitter.grants.filter(g=>g.grant_id!==id);sitterHome()}
/* 本機時鐘只會讓畫面更早清除，不會延長：裝置時間或經過時間任一個到了就清。從送出查詢那一刻起算，回覆再慢也不會變長。 */
const sitterNow=()=>({perf:performance.now(),wall:Date.now()});
const sitterLimit=(server,ends,at)=>{const left=Date.parse(ends)-Date.parse(server);return {perf:at.perf+left,wall:at.wall+left}};
const sitterOver=l=>performance.now()>=l.perf||Date.now()>=l.wall;
function sitterArm(){clearTimeout(sitter.timer);clearInterval(sitter.poll);const c=sitter.card;if(!c)return;if(sitterOver(c.limit))return sitterEnded();
 sitter.timer=setTimeout(sitterArm,Math.max(20,Math.min(c.limit.perf-performance.now(),c.limit.wall-Date.now(),3e4)));
 sitter.poll=setInterval(()=>{if(document.visibilityState==='visible')sitterRevalidate()},6e4)}

async function sitterLoad(){
 if(meta.mode!=='cloud'||!meta.user||meta.cloudStatus!=='ready')return;const ctx={user:meta.user.id,seq:sitter.seq,cut:sitter.cut};
 try{const c=await getClient(),at=sitterNow(),{data,error}=await c.rpc('pawdays_sitter_mine',{});if(!sitterAlive(ctx))return;
  if(error){if(sitterMissing(error))sitter.available=false;if(sitterMissing(error)||sitterDenied(error)){sitterCut();sitter.grants=[];sitterClearCard()}sitterHome();return}
  sitter.available=true;sitter.user=ctx.user;const before=sitter.grants;
  sitter.grants=(Array.isArray(data?.grants)?data.grants:[]).map(g=>({...g,limit:sitterLimit(data.server_now,g.ends_at,at),opens:performance.now()+Date.parse(g.starts_at)-Date.parse(data.server_now)})).filter(g=>!sitterOver(g.limit)&&!sitterStale(ctx.cut,g.pet_id));
  for(const g of before)if(!sitter.grants.some(x=>x.pet_id===g.pet_id))sitterCut(g.pet_id);sitterWatch();
  if(sitter.card&&!sitter.grants.some(g=>g.pet_id===sitter.card.pet.id&&g.state==='active'))sitterEnded();
  sitterHome();if(sitterCode()&&!meta.modal)sitterJoinSheet()}catch{/* 功能未啟用或暫時斷線：首頁不顯示，不影響其他資料 */}}
async function sitterFetch(petId,refresh=false){
 const ctx=sitterContext(),c=await getClient(),at=sitterNow(),{data,error}=await c.rpc('pawdays_sitter_card',{target_pet:petId});
 if(!sitterAlive(ctx))return null;
 if(error){if(sitterDenied(error)){sitterCut(petId);sitter.grants=sitter.grants.filter(g=>g.pet_id!==petId);if(sitter.card?.pet.id===petId)sitterEnded();sitterHome();throw sitterNoAccess()}
  throw Error(sitterT('照護卡讀取失敗，請稍後再試','Could not load the care card. Please try again'))}
 if(refresh&&sitterShown()!==petId)return null; /* 確認期間已關閉或改開另一張：不再放回記憶體 */
 const limit=sitterLimit(data.server_now,data.ends_at,at);
 if(sitterOver(limit)||sitterStale(ctx.cut,petId)){if(sitter.card?.pet.id===petId&&sitterOver(limit))sitterEnded();if(refresh)return null;throw sitterNoAccess()}
 sitter.card={...data,limit};sitterArm();return sitter.card}
async function sitterRevalidate(){const c=sitter.card;if(!c||sitter.sending.has(c.pet.id))return;if(sitterOver(c.limit))return sitterEnded();if(navigator.onLine===false)return;
 const petId=c.pet.id,open=Boolean(document.querySelector('.modal [data-sitter-card]'));try{if(await sitterFetch(petId,true)&&open&&!document.querySelector('.modal [data-sitter-repeat]'))sitterCardSheet();if(!document.querySelector('.modal [data-sitter-card]'))sitterClearCard()}catch(e){/* 沒有網路時保留到期限為止；被拒絕時 sitterFetch 已清除 */}}

/* 到開始時間向伺服器再問一次；到結束時間從首頁拿掉（名字也不留在畫面或記憶體） */
function sitterWatch(){clearTimeout(sitter.watch);const next=sitter.grants.map(g=>g.state==='active'?Math.min(g.limit.perf-performance.now(),g.limit.wall-Date.now()):g.opens-performance.now());if(!next.length)return;
 sitter.watch=setTimeout(()=>{const open=sitter.grants.some(g=>g.state!=='active'&&g.opens<=performance.now());sitter.grants=sitter.grants.filter(g=>!sitterOver(g.limit));sitterHome();if(open)sitterLoad();else sitterWatch()},Math.max(50,Math.min(6e4,...next)))}

/* 首頁：正在臨時照顧的毛孩 */
function sitterHome(){const host=document.getElementById('screen');if(!host)return;const old=host.querySelector('[data-sitter-home]');
 const rows=meta.mode==='cloud'&&sitter.user===meta.user?.id?sitter.grants.filter(g=>!sitterOver(g.limit)):[];
 if(meta.tab!=='home'||!rows.length){old?.remove();return}
 const html='<h3 class="settings-group">'+esc(sitterT('我正在臨時照顧','Pets I’m sitting'))+'</h3>'+rows.map(g=>g.state==='active'
  ?'<button type="button" class="button secondary wide" data-action="sitterCard" data-id="'+esc(g.pet_id)+'">🐾 '+esc(g.pet_name||'')+'<small>'+esc(sitterT('到 '+sitterWhen(g.ends_at)+' 為止','Until '+sitterWhen(g.ends_at)))+'</small></button>'
  :'<p class="card-note" data-sitter-upcoming>'+esc(sitterT('有一個照護授權將在 '+sitterWhen(g.starts_at)+' 開始，開始前看不到照護卡。','A sitting access starts '+sitterWhen(g.starts_at)+'. The care card is hidden until then.'))+'</p>').join('');
 if(old){if(old._html!==html){old.innerHTML=html;old._html=html}return}
 const box=document.createElement('section');box.dataset.sitterHome='';box.dataset.pdBlk='top';box.className='sitter-home'; /* top：首頁固定顯示；沒標會被收進預設關閉的「今天的摘要與工具」 */box.innerHTML=html;box._html=html;const head=host.querySelector(':scope>.heading,:scope>header,:scope>.page-title')||host.firstElementChild;if(head)head.after(box);else host.append(box)}

function sitterSlots(m,day){const med={...m,active:true};if(!medDueOn(med,day))return [];if(m.dose_pattern)return medSlots(med,day);const t=medTimes(med);return t.length?t:['']}
function sitterCardSheet(){const c=sitter.card;if(!c)return;if(sitterOver(c.limit))return sitterEnded();
 const p=c.pet,e=c.emergency||{},day=localDate(),today=(c.events||[]).filter(x=>localDate(new Date(x.at))===day);
 const age=p.birthday?p.birthday:'',row=(k,v)=>v?'<div class="sitter-row"><dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd></div>':'',tel=(k,name,no)=>name||no?'<div class="sitter-row"><dt>'+esc(k)+'</dt><dd>'+esc(name||'')+(no?' <a href="tel:'+esc(String(no).replace(/[^0-9+#]/g,''))+'">'+esc(no)+'</a>':'')+'</dd></div>':'';
 const tasks=SITTER_TASKS.map(([k,icon,zh,en])=>{const done=today.filter(x=>x.kind===k);return '<button type="button" class="button secondary sitter-task" data-action="sitterCheck" data-id="'+k+'"><span aria-hidden="true">'+icon+'</span><strong>'+esc(sitterT(zh,en))+'</strong><small>'+esc(done.length?sitterT('今天 '+done.length+' 次・'+sitterWhen(done[0].at).split(' ').pop(),done.length+' today · '+sitterWhen(done[0].at).split(' ').pop()):sitterT('今天還沒記','Not yet today'))+'</small></button>'}).join('');
 const meds=(c.medications||[]).flatMap(m=>sitterSlots(m,day).map(t=>{const same=x=>x.medication_id===m.id&&x.dose_on===day&&(x.dose_time==null||String(x.dose_time).slice(0,5)===t);const log=(c.dose_logs||[]).find(same),given=log?.status==='taken'||(c.events||[]).some(x=>x.kind==='medication_given'&&same(x));
  return '<div class="sitter-med"><div><strong>'+esc(m.name)+'</strong><p class="smallprint">'+esc([t,m.dose,m.instructions].filter(Boolean).join('・'))+'</p></div>'+(given?'<span class="sitter-given">'+esc(sitterT('已記錄 ✅','Recorded ✅'))+'</span>':log?.status==='skipped'?'<span class="sitter-given">'+esc(sitterT('主照顧者記為略過','Marked skipped'))+'</span>':'<button type="button" class="button secondary" data-action="sitterDose" data-id="'+esc(m.id)+'" data-slot="'+esc(t)+'">'+esc(sitterT('回報已投藥','Report given'))+'</button>')+'</div>'})).join('');
 modal(sitterTitle(),'<div data-sitter-card="'+esc(p.id)+'"><h3 class="settings-group">'+esc(p.name)+'</h3><p class="card-note">'+esc(sitterT('臨時授權到 '+sitterWhen(c.ends_at)+' 為止，之後會自動失效並從這台裝置清除。','Access ends '+sitterWhen(c.ends_at)+', then this card is cleared from this device.'))+'</p>'+
  '<h3 class="settings-group">'+esc(sitterT('今天的照護','Today’s care'))+'</h3><div class="sitter-tasks">'+tasks+'</div>'+(meds?'<h3 class="settings-group">'+esc(sitterT('今天的用藥','Today’s medicine'))+'</h3>'+meds:'')+
  '<h3 class="settings-group">'+esc(sitterT('照護資訊','Care info'))+'</h3><dl class="sitter-info">'+row(sitterT('品種','Breed'),p.breed)+row(sitterT('生日','Birthday'),age)+row(sitterT('過敏','Allergies'),p.allergies)+row(sitterT('照護備註','Care notes'),p.care_notes)+tel(sitterT('緊急聯絡人','Emergency contact'),e.contact_name,e.contact_phone)+tel(sitterT('動物醫院','Vet clinic'),e.clinic,e.clinic_phone)+'</dl>'+
  '<p class="smallprint">'+esc(sitterT('你勾選的每一筆都會留下時間與裝置，主照顧者看得到，送出後不能修改。用藥內容由主照顧者填寫，有疑問請先聯絡對方。','Each check is saved with its time and device for the caregiver to see, and cannot be edited. Medicine details come from the caregiver; contact them if unsure.'))+'</p></div>')}
async function sitterOpen(petId){if(!await sitterFetch(petId))return;sitterCardSheet()}
async function sitterSend(task,med=null,slot=null,confirmRepeat=false){
 const c=sitter.card;if(!c||sitter.sending.has(c.pet.id))return;if(sitterOver(c.limit))return sitterEnded();
 const ctx=sitterContext(),day=med?localDate():null,key=[task,med,day,slot,confirmRepeat].join('|');if(!sitter.ops.has(key))sitter.ops.set(key,crypto.randomUUID()); /* 沒收到回覆就重按：沿用同一編號，不會變兩筆 */
 /* 回覆可能在關卡、換卡或授權結束後才到：那時只告訴使用者結果，不動現在的畫面。 */
 const mine=()=>sitterShown()===c.pet.id&&!sitterStale(ctx.cut,c.pet.id);
 const lock=on=>{if(sitterShown()===c.pet.id)document.querySelectorAll('.modal [data-sitter-card] button').forEach(b=>b.disabled=on)};
 sitter.sending.add(c.pet.id);lock(true);let result=null;
 try{const cl=await getClient();if(!sitterAlive(ctx)||sitterStale(ctx.cut,c.pet.id))return;
  const {data,error}=await cl.rpc('pawdays_sitter_check',{target_pet:c.pet.id,op:sitter.ops.get(key),task,device:sitterDevice(),medication:med,dose_day:day,dose_slot:slot||null,confirm_repeat:confirmRepeat});
  if(!sitterAlive(ctx))return;
  if(error){const here=mine();
   if(sitterDenied(error)){if(here)sitterEnded();else if(!sitterStale(ctx.cut,c.pet.id)){sitterCut(c.pet.id);sitter.grants=sitter.grants.filter(g=>g.pet_id!==c.pet.id);sitterHome()}
    throw Error(here?sitterT('授權已結束，這次沒有記錄','Access has ended. Nothing was recorded'):sitterT('剛才那一筆沒有記錄，那個授權已結束','Your last check was not recorded. That access has ended'))}
   throw Error(here?sitterT('還沒確認記錄成功，請再按一次；同一次不會重複記錄','Not confirmed yet. Tap again; it will not be recorded twice'):sitterT('剛才那一筆還沒確認記錄成功，請重新打開那張照護卡查看','Your last check is not confirmed yet. Open that care card again to see it'))}
  result=data;if(mine())sitter.ops.delete(key)
 }finally{sitter.sending.delete(c.pet.id);lock(false)}
 if(!mine())return toast(result?.status==='already_recorded'?sitterT('剛才那一筆沒有記錄：那一劑已經有紀錄了','Your last check was not recorded: that dose is already recorded'):sitterT('剛才那一筆已記錄','Your last check was recorded'),result?.status==='already_recorded'?'warning':'success');
 if(result?.status==='already_recorded')return sitterRepeat(med,slot);
 toast(sitterT('已記錄','Recorded'),'success');try{await sitterFetch(c.pet.id,true)}catch(e){return}if(mine())sitterCardSheet()}
/* 同一劑已有紀錄：先提醒，要再按一次才會多記一筆 */
function sitterRepeat(med,slot){const host=document.querySelector('.modal [data-sitter-card]');if(!host)return;host.querySelector('[data-sitter-repeat]')?.remove();
 const n=document.createElement('div');n.dataset.sitterRepeat='';n.className='card-note';n.setAttribute('role','alert');n.innerHTML='<strong>'+esc(sitterT('這一劑已經有紀錄了','This dose is already recorded'))+'</strong><p>'+esc(sitterT('可能有人剛剛餵過。請先跟主照顧者確認，不要重複投藥。','Someone may have just given it. Check with the caregiver before giving it again.'))+'</p><div class="two-buttons"><button type="button" class="button outline" data-action="sitterRepeatNo">'+esc(sitterT('不記錄','Don’t record'))+'</button><button type="button" class="button" data-action="sitterRepeatYes" data-id="'+esc(med)+'" data-slot="'+esc(slot||'')+'">'+esc(sitterT('仍要多記一筆','Record again'))+'</button></div>';
 host.prepend(n);n.querySelector('button').focus();document.querySelector('.modal').scrollTop=0}

/* 主照顧者：建立、查看、撤銷 */
async function sitterOwnerSheet(petId){
 const p=meta.state.pets.find(x=>x.id===petId);if(!p||isSharedPet(p))throw Error(sitterT('只有主照顧者可以授權臨時保姆','Only the primary caregiver can add a sitter'));
 const ctx=sitterContext(),title=sitterT('臨時保姆','Temporary sitter')+'：'+p.name,c=await getClient();
 const [g,ev]=await Promise.all([c.from('pet_sitter_grants').select('id,pet_id,display_name,code_expires_at,starts_at,ends_at,accepted_at,revoked_at,created_at').eq('pet_id',p.id).order('created_at',{ascending:false}).limit(20),
  c.from('pet_sitter_events').select('id,grant_id,actor_role,kind,medication_name,dose_time,repeat_confirmed,device,created_at').eq('pet_id',p.id).order('id',{ascending:false}).limit(30)]);
 if(!sitterAlive(ctx))return;
 if(g.error||ev.error)return modal(title,'<div class="card-note" data-sitter-unavailable>'+esc(sitterMissing(g.error||ev.error)?sitterT('臨時保姆還沒在雲端啟用，目前無法使用。','Temporary sitters are not enabled in the cloud yet.'):sitterT('目前讀不到臨時保姆資料，請稍後再試。','Could not load sitter access. Please try again.'))+'</div>'+sitterBack(p));
 const now=Date.now(),rows=(g.data||[]).map(x=>{const over=Date.parse(x.ends_at)<=now,wait=!x.accepted_at,dead=wait&&Date.parse(x.code_expires_at)<=now,state=x.revoked_at?sitterT('已撤銷','Revoked'):over?sitterT('已到期','Ended'):dead?sitterT('邀請已失效','Invite expired'):wait?sitterT('等待對方加入','Waiting to join'):Date.parse(x.starts_at)>now?sitterT('尚未開始','Not started'):sitterT('使用中','Active');
  return '<div class="sitter-grant" data-sitter-grant="'+esc(x.id)+'"><div><strong>'+esc(x.display_name||sitterT('臨時保姆','Sitter'))+'</strong> <span class="sitter-state">'+esc(state)+'</span><p class="smallprint">'+esc(sitterWhen(x.starts_at)+' – '+sitterWhen(x.ends_at))+'</p></div>'+(x.revoked_at||over||dead?'':'<button type="button" class="button danger" data-action="sitterRevoke" data-id="'+esc(p.id)+'" data-slot="'+esc(x.id)+'">'+esc(sitterT('撤銷','Revoke'))+'</button>')+'</div>'}).join('');
 const KIND={grant_created:['建立授權','Access created'],grant_accepted:['保姆加入','Sitter joined'],grant_revoked:['撤銷授權','Access revoked'],medication_given:['回報已投藥','Medicine given'],...Object.fromEntries(SITTER_TASKS.map(t=>[t[0],[t[2],t[3]]]))},ROLE={owner:['主照顧者','Caregiver'],temporary_sitter:['臨時保姆','Sitter'],system:['系統','System']};
 const log=(ev.data||[]).map(x=>'<li>'+esc([sitterWhen(x.created_at),sitterT(...(ROLE[x.actor_role]||['','']))+' '+sitterT(...(KIND[x.kind]||['',''])),x.medication_name?x.medication_name+(x.dose_time?' '+String(x.dose_time).slice(0,5):''):'',x.repeat_confirmed?sitterT('同一劑重複回報','repeat report'):'',x.device].filter(Boolean).join('・'))+'</li>').join('');
 modal(title,'<div class="card-note">'+esc(sitterT('保姆只能看照護卡（品種、過敏、照護備註、今天的用藥、緊急聯絡方式）、勾選餵食／換水／散步／上廁所，以及回報已投藥。看不到日記、照片、基金、文件，也不能修改任何資料。時間到會自動失效。','A sitter only sees the care card (breed, allergies, care notes, today’s medicine, emergency contacts), can check off feeding, water, walks and toilet, and can report medicine given. Diary, photos, fund and documents stay hidden. Access ends by itself.'))+'</div>'+
  '<form data-form="sitterInvite"><input type="hidden" name="pet_id" value="'+esc(p.id)+'"><label class="field" for="sitter-days">'+esc(sitterT('授權幾天','How many days'))+'</label><select class="input" id="sitter-days" name="days">'+Array.from({length:14},(_,i)=>'<option value="'+(i+1)+'">'+esc(sitterT((i+1)+' 天',(i+1)+(i?' days':' day')))+'</option>').join('')+'</select><label class="field" for="sitter-start">'+esc(sitterT('開始時間（留空＝現在）','Starts (blank = now)'))+'</label><input class="input" id="sitter-start" name="starts" type="datetime-local" data-r29-now><div class="two-buttons"><button type="button" class="button outline" data-action="family" data-id="'+esc(p.id)+'">'+esc(sitterT('返回','Back'))+'</button><button type="submit" class="button">'+esc(sitterT('建立邀請連結','Create invite link'))+'</button></div></form>'+
  '<h3 class="settings-group">'+esc(sitterT('授權紀錄','Access'))+'</h3>'+(rows||'<p class="smallprint">'+esc(sitterT('還沒有臨時保姆。','No sitters yet.'))+'</p>')+(log?'<h3 class="settings-group">'+esc(sitterT('照護與授權紀錄','Care and access log'))+'</h3><ul class="sitter-log">'+log+'</ul>':''))}
const sitterBack=p=>'<button type="button" class="button outline wide" data-action="family" data-id="'+esc(p.id)+'">'+esc(sitterT('返回','Back'))+'</button>';
async function sitterInvite(form,v){
 const p=meta.state.pets.find(x=>x.id===v.pet_id),days=Number(v.days);if(!p||isSharedPet(p))throw Error(sitterT('只有主照顧者可以授權臨時保姆','Only the primary caregiver can add a sitter'));
 if(!Number.isInteger(days)||days<1||days>14)throw Error(sitterT('授權天數只能是 1–14 天','Access must be 1–14 days'));
 const start=v.starts?new Date(v.starts):null;if(start&&(!Number.isFinite(start.getTime())||start<Date.now()-6e5||start>Date.now()+60*864e5))throw Error(sitterT('開始時間要在現在到 60 天內','Start must be within the next 60 days'));
 const ctx=sitterContext(),code=randomInviteCode(),hash=await sha256Hex(code),c=await getClient();if(!sitterAlive(ctx))return;
 const {data,error}=await c.rpc('pawdays_sitter_invite',{target_pet:p.id,invite_hash:hash,days,starts:start?start.toISOString():null,device:sitterDevice()});if(!sitterAlive(ctx))return;
 if(error)throw Error(/limit/.test(error.message||'')?sitterT('每隻毛孩最多同時 5 個臨時授權，請先撤銷不用的','Up to 5 active sitter accesses per pet. Revoke one first'):sitterMissing(error)?sitterT('臨時保姆還沒在雲端啟用','Temporary sitters are not enabled in the cloud yet'):sitterT('沒有建立成功，請稍後再試','Could not create the invite. Please try again'));
 const link=location.origin+location.pathname+'#sit='+code;
 modal(sitterT('臨時保姆邀請','Sitter invite')+'：'+p.name,'<div class="card-note">'+esc(sitterT('把連結傳給保姆。48 小時內有效，只能使用一次；對方要先登入 PawDays 雲端帳號。授權時間：'+sitterWhen(data.starts_at)+' 到 '+sitterWhen(data.ends_at)+'。','Send this link to your sitter. It works once, within 48 hours, and they need a PawDays cloud account. Access: '+sitterWhen(data.starts_at)+' to '+sitterWhen(data.ends_at)+'.'))+'</div><input class="input" readonly data-invite-link value="'+esc(link)+'" aria-label="'+esc(sitterT('邀請連結','Invite link'))+'"><div class="two-buttons"><button type="button" class="button outline" data-action="sitterOwner" data-id="'+esc(p.id)+'">'+esc(sitterT('返回','Back'))+'</button><button type="button" class="button" data-action="familyInviteCopy">'+esc(sitterT('複製連結','Copy link'))+'</button></div><p class="smallprint">'+esc(sitterT('連結就是鑰匙，只傳給你信任的人。關閉後無法再看到這個連結。','Anyone with the link can use it, so only send it to someone you trust. It cannot be shown again.'))+'</p>')}
async function sitterRevoke(petId,grantId){const b=document.querySelector('.modal [data-action=sitterRevoke][data-slot="'+CSS.escape(grantId||'')+'"]');
 if(b&&b.dataset.confirm!=='1'){b.dataset.confirm='1';b.textContent=sitterT('再按一次撤銷','Tap again to revoke');return}
 const ctx=sitterContext(),c=await getClient();if(!sitterAlive(ctx))return;const {error}=await c.rpc('pawdays_sitter_revoke',{target_grant:grantId,device:sitterDevice()});if(!sitterAlive(ctx))return;
 if(error)throw Error(sitterT('撤銷沒有成功，保姆可能仍有權限，請再試一次','Not revoked. The sitter may still have access; please try again'));await sitterOwnerSheet(petId);toast(sitterT('已撤銷，保姆立刻失去權限','Revoked. The sitter lost access immediately'),'success')}

/* 保姆：打開邀請連結 */
function sitterCapture(){try{const m=/^#sit=([A-Za-z0-9]{24,64})$/.exec(location.hash||'');if(!m)return false;sessionStorage.setItem(SITTER_KEY,m[1]);history.replaceState(null,'',location.pathname+location.search);return true}catch{return false}}
function sitterCode(){try{const c=sessionStorage.getItem(SITTER_KEY);return SITTER_CODE.test(c||'')?c:null}catch{return null}}
function sitterForget(){try{sessionStorage.removeItem(SITTER_KEY)}catch{}}
function sitterJoinSheet(){if(!sitterCode())return;const title=sitterT('臨時保姆邀請','Sitter invite'),no='<button type="button" class="button outline" data-action="sitterDismiss">'+esc(sitterT('不加入','Ignore'))+'</button>';
 if(meta.mode!=='cloud')return modal(title,'<div class="card-note" data-sitter-needs-login>'+esc(sitterT('有人請你臨時照顧毛孩。請先登入雲端帳號，登入後會再詢問是否加入。','Someone asked you to look after their pet. Sign in to a cloud account first; you will be asked again.'))+'</div><div class="two-buttons">'+no+'<button type="button" class="button" data-action="account">'+esc(sitterT('前往登入','Sign in'))+'</button></div>');
 modal(title,'<div class="card-note">'+esc(sitterT('加入後，你可以在授權時間內查看照護卡、勾選日常照護、回報已投藥。時間到會自動失效。你的每一筆勾選都會留下時間與裝置給主照顧者看。','During the access period you can view the care card, check off daily care and report medicine given. Access ends by itself. Every check is saved with its time and device for the caregiver.'))+'</div><form data-form="sitterJoin">'+field(esc(sitterT('主照顧者看到的你的稱呼','Your name shown to the caregiver')),'display_name','text','maxlength="40" required')+'<div class="two-buttons">'+no+'<button type="submit" class="button">'+esc(sitterT('加入','Join'))+'</button></div></form>')}
async function sitterJoin(form,v){const ctx=sitterContext(),code=sitterCode(),name=String(v.display_name||'').trim();if(!code)throw Error(sitterT('找不到邀請，請重新打開邀請連結','Invite not found. Open the link again'));if(!name||name.length>40)throw Error(sitterT('請填寫 1–40 字的稱呼','Enter a name of 1–40 characters'));
 const c=await getClient();if(!sitterAlive(ctx))return;const {error}=await c.rpc('pawdays_sitter_accept',{invite_code:code,sitter_name:name,device:sitterDevice()});if(!sitterAlive(ctx))return;
 if(error){if(error.code!=='22023')throw Error(sitterMissing(error)?sitterT('臨時保姆還沒在雲端啟用','Temporary sitters are not enabled in the cloud yet'):sitterT('暫時無法加入，請稍後再試','Could not join right now. Please try again'));sitterForget();
  throw Error(/own pet/.test(error.message)?sitterT('這是你自己的毛孩，不需要加入','This is your own pet'):/family/.test(error.message)?sitterT('你已經是這隻毛孩的家人，不需要臨時授權','You are already family for this pet'):sitterT('邀請已過期、已被使用或不正確，請主照顧者重新邀請','This invite has expired, was used, or is not valid. Ask for a new one'))}
 sitterForget();close();meta.tab='home';render();await sitterLoad();toast(sitterT('已加入，可在首頁打開照護卡','Joined. Open the care card from Home'),'success')}

const SITTER_ACTIONS={sitterOwner:id=>sitterOwnerSheet(id),sitterRevoke:(id,slot)=>sitterRevoke(id,slot),sitterCard:id=>sitterOpen(id),sitterCheck:id=>sitterSend(id),sitterDose:(id,slot)=>sitterSend('medication_given',id,slot),
 sitterRepeatYes:(id,slot)=>sitterSend('medication_given',id,slot,true),sitterRepeatNo:()=>document.querySelector('.modal [data-sitter-repeat]')?.remove(),sitterDismiss:()=>{sitterForget();close()}};
{const base=handleAction;handleAction=async function(action,id,slot,...rest){if(Object.hasOwn(SITTER_ACTIONS,action))return SITTER_ACTIONS[action](id,slot);return base.call(this,action,id,slot,...rest)}}
{const base=handleSubmit;handleSubmit=async function(form,...rest){const run={sitterInvite,sitterJoin}[form?.dataset?.form];if(run)return run(form,Object.fromEntries(new FormData(form)));return base.call(this,form,...rest)}}
{const base=familySheet;familySheet=function(petId){const r=base.call(this,petId),sheet=document.querySelector('.modal'),p=meta.state.pets.find(x=>x.id===petId)||currentPet();
 if(sheet&&p&&meta.mode==='cloud'&&meta.sharing?.available&&!isSharedPet(p)&&!isMemorialPet(p)){const b=document.createElement('div');b.dataset.sitterEntry='';b.innerHTML='<h3 class="settings-group">'+esc(sitterT('臨時保姆','Temporary sitter'))+'</h3><button type="button" class="button outline wide" data-action="sitterOwner" data-id="'+esc(p.id)+'">⏱ '+esc(sitterT('限時授權 1–14 天','Timed access, 1–14 days'))+'</button>';sheet.append(b)}return r}}
{const base=render;render=function(...a){const r=base.apply(this,a);sitterHome();return r}}
{const base=enterCloudUser;enterCloudUser=function(user){const r=base.call(this,user);if(r)sitterReset();return r}}
{const base=returnToGuest;returnToGuest=function(...a){sitterReset();return base.apply(this,a)}}
{const base=loadCloud;loadCloud=async function(...a){const r=await base.apply(this,a);await sitterLoad();return r}}
/* 回到前景、重新連線：先看本機期限，再向伺服器確認；確認不過就清除 */
for(const [target,type] of [[document,'visibilitychange'],[window,'focus'],[window,'online'],[window,'pageshow']])target.addEventListener(type,()=>{if(document.visibilityState!=='visible')return;if(sitter.card)sitterRevalidate();if(sitter.grants.length&&Date.now()-sitter.checked>2000){sitter.checked=Date.now();sitterLoad()}});
{const base=close;close=function(...a){const r=base.apply(this,a);if(sitter.card){sitter.card=null;sitterClearCard()}return r}}
window.addEventListener('pagehide',()=>sitterClearCard());
window.addEventListener('hashchange',()=>{if(sitterCapture()&&!meta.modal)sitterJoinSheet()});
if(sitterCapture()||sitterCode())setTimeout(()=>{if(meta.mode==='guest'&&!meta.modal&&!pendingJoinCode())sitterJoinSheet()},configured?2500:400);
