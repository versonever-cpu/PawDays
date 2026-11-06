/* BEGIN GENERATED CUSTOM TRACKERS — edit features/custom-trackers.js */
/* Pure custom-tracker contract. The generated copy in app.js is the browser delivery. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysCustomTrackers=api})(globalThis,function(){
'use strict';
const SCHEMA='pawdays-custom-trackers',BACKUP='pawdays-custom-trackers-backup';
const LIMITS=Object.freeze({pets:10,definitions:50,versions:50,records:2000,operations:5000,bytes:512*1024});
const TYPES=Object.freeze({number:'數值',check:'勾選',time:'時間',text:'文字'});
const own=(o,k)=>Object.hasOwn(o,k),copy=v=>JSON.parse(JSON.stringify(v));
function fail(message){throw Error(message)}
function object(v,keys,required=keys){if(!v||typeof v!=='object'||Array.isArray(v)||![Object.prototype,null].includes(Object.getPrototypeOf(v))||Object.keys(v).some(k=>!keys.includes(k))||required.some(k=>!own(v,k)))fail('自訂追蹤欄位不完整或含有不支援的內容')}
function id(v){if(typeof v!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(v))fail('自訂追蹤編號不正確');return v}
function integer(v,min=0,max=Number.MAX_SAFE_INTEGER){if(!Number.isSafeInteger(v)||v<min||v>max)fail('自訂追蹤版本或數量不正確');return v}
function text(v,max,required=false){if(typeof v!=='string'||v.length>max||/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(v)||required&&!v.trim())fail('文字內容未填寫、太長或含有控制字元');return v}
function name(v,max){text(v,max,true);if(v!==v.normalize('NFKC').trim()||/[\r\n\t]/.test(v))fail('名稱或單位請勿包含換行或前後空白');return v}
function decimal(v){const s=typeof v==='number'?String(v):v;if(typeof s!=='string'||! /^-?(?:0|[1-9]\d*)(?:\.\d{1,6})?$/.test(s))fail('請輸入一般十進位數字，最多六位小數');const n=Number(s);if(!Number.isFinite(n)||Math.abs(n)>1e9)fail('數值超過可記錄範圍');return Object.is(n,-0)?0:n}
function date(v){if(typeof v!=='string'||!/^\d{4}-\d\d-\d\d$/.test(v)||v<'1900-01-01'||v>'2200-12-31'||!Number.isFinite(Date.parse(v+'T12:00:00Z'))||new Date(v+'T12:00:00Z').toISOString().slice(0,10)!==v)fail('記錄日期不正確');return v}
function stamp(v){if(typeof v!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(v)||!Number.isFinite(Date.parse(v))||new Date(v).toISOString()!==v)fail('記錄時間不正確');return v}
function definition(v){
 object(v,['name','kind','unit','min','max']);name(v.name,40);if(!own(TYPES,v.kind))fail('請選擇數值、勾選、時間或文字');
 if(typeof v.unit!=='string'||v.unit.length>16||v.unit!==v.unit.normalize('NFKC').trim()||/[\u0000-\u001f\u007f]/u.test(v.unit))fail('單位最多十六個字，不能包含換行');
 if(v.kind!=='number'&&(v.unit!==''||v.min!==null||v.max!==null))fail('只有數值項目可以設定單位與上下限');
 for(const k of ['min','max'])if(v[k]!==null&&(typeof v[k]!=='number'||decimal(v[k])!==v[k]))fail('上下限必須是有效數字或留空');
 if(v.min!==null&&v.max!==null&&v.min>v.max)fail('下限不能大於上限');return v;
}
function normalizeDefinition(v){object(v,['name','kind','unit','min','max']);if(typeof v.name!=='string'||typeof v.unit!=='string')fail('名稱與單位必須是文字');const d={name:String(v.name).normalize('NFKC').trim(),kind:v.kind,unit:String(v.unit).normalize('NFKC').trim(),min:v.min===''||v.min===null?null:decimal(v.min),max:v.max===''||v.max===null?null:decimal(v.max)};return copy(definition(d))}
function checkValue(value,d){
 if(d.kind==='number'){if(typeof value!=='number'||decimal(value)!==value)fail('數值格式不正確');if(d.min!==null&&value<d.min||d.max!==null&&value>d.max)fail('數值超出這個項目自行設定的上下限')}
 else if(d.kind==='check'){if(typeof value!=='boolean')fail('請明確選擇「有／已完成」或「沒有／未完成」')}
 else if(d.kind==='time'){if(typeof value!=='string'||! /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(value))fail('請輸入有效的時間')}
 else text(value,1000,true);return value;
}
function event(v){object(v,['occurred_on','occurred_at','utc_offset_minutes','value','note']);date(v.occurred_on);stamp(v.occurred_at);integer(v.utc_offset_minutes,-840,840);text(v.note,1000);if(new Date(Date.parse(v.occurred_at)+v.utc_offset_minutes*60000).toISOString().slice(0,10)!==v.occurred_on)fail('日期、時間與記錄當時時區不一致');return v}
function record(row,definitions){
 object(row,['id','tracker_id','definition_version','revision','occurred_on','occurred_at','utc_offset_minutes','value','note','withdrawn','created_at','updated_at']);id(row.id);id(row.tracker_id);integer(row.revision,1);integer(row.definition_version,1);
 const d=definitions.find(d=>d.id===row.tracker_id),version=d?.versions.find(v=>v.version===row.definition_version);if(!version)fail('紀錄缺少對應的項目版本');
 event({occurred_on:row.occurred_on,occurred_at:row.occurred_at,utc_offset_minutes:row.utc_offset_minutes,value:row.value,note:row.note});checkValue(row.value,version);
 stamp(row.created_at);stamp(row.updated_at);if(row.updated_at<row.created_at||Date.parse(row.occurred_at)>Date.parse(row.updated_at)+60000||typeof row.withdrawn!=='boolean')fail('紀錄時間或撤回狀態不正確');return row;
}
function empty(){return {schema:SCHEMA,version:1,pets:[]}}
function validate(value,allowedPetIds=null,portable=false){
 object(value,['schema','version','pets']);if(value.schema!==(portable?BACKUP:SCHEMA)||value.version!==1||!Array.isArray(value.pets)||value.pets.length>LIMITS.pets)fail('自訂追蹤資料版本或毛孩清單不正確');
 const petIds=new Set(),allIds=new Set();
 for(const p of value.pets){
  object(p,portable?['pet_id','revision','definitions','records']:['pet_id','revision','definitions','records','operations']);id(p.pet_id);integer(p.revision);if(petIds.has(p.pet_id)||allowedPetIds&&!allowedPetIds.includes(p.pet_id))fail('自訂追蹤含有重複或不屬於這份資料的毛孩');petIds.add(p.pet_id);
  if(!Array.isArray(p.definitions)||p.definitions.length>LIMITS.definitions||!Array.isArray(p.records)||p.records.length>LIMITS.records)fail('自訂追蹤項目或紀錄超過上限');
  const names=new Set();
  for(const d of p.definitions){
   object(d,['id','revision','active','versions']);id(d.id);integer(d.revision,1);if(allIds.has(d.id)||typeof d.active!=='boolean'||!Array.isArray(d.versions)||!d.versions.length||d.versions.length>LIMITS.versions)fail('項目編號、版本或啟用狀態不正確');allIds.add(d.id);
   d.versions.forEach((v,i)=>{object(v,['version','name','kind','unit','min','max']);if(v.version!==i+1)fail('項目版本必須連續且不能覆寫');definition({name:v.name,kind:v.kind,unit:v.unit,min:v.min,max:v.max})});
   if(d.revision<d.versions.length)fail('項目版本不正確');const key=d.versions.at(-1).name.toLowerCase();if(names.has(key))fail('同一隻毛孩的項目名稱不能重複');names.add(key);
  }
  for(const r of p.records){if(allIds.has(r.id))fail('自訂追蹤紀錄編號重複');record(r,p.definitions);allIds.add(r.id)}
  if(!portable){
   if(!Array.isArray(p.operations)||p.operations.length>LIMITS.operations)fail('自訂追蹤操作記錄超過上限');const ops=new Set();
   for(const o of p.operations){object(o,['id','request','result']);id(o.id);if(ops.has(o.id)||typeof o.request!=='string'||o.request.length>5000)fail('自訂追蹤操作編號重複或損壞');ops.add(o.id);object(o.result,['id','revision','entity']);id(o.result.id);integer(o.result.revision,1);if(!['definition','record'].includes(o.result.entity))fail('自訂追蹤操作結果不正確');let q;try{q=JSON.parse(o.request)}catch{fail('自訂追蹤操作內容損壞')}request(q);if(q.op_id!==o.id||q.id!==o.result.id)fail('自訂追蹤操作關聯不正確')}
  }
 }
 let raw;try{raw=JSON.stringify(value,(k,v)=>{if(typeof v==='number'&&!Number.isFinite(v))fail('自訂追蹤含有無效數值');return v})}catch{fail('自訂追蹤資料無法序列化')}
 if(new TextEncoder().encode(raw).length>LIMITS.bytes)fail('自訂追蹤資料超過 512 KB，請先完整備份並保留原始資料');return copy(value);
}
function request(q){object(q,['op_id','kind','id','base','values']);id(q.op_id);id(q.id);integer(q.base);if(!['define','revise','active','drop','record','edit','withdraw','restore'].includes(q.kind))fail('自訂追蹤操作不正確');
 if(q.kind==='define')definition(q.values);
 else if(q.kind==='revise'){object(q.values,['definition','confirm_schema_change']);definition(q.values.definition);if(typeof q.values.confirm_schema_change!=='boolean')fail('請確認項目版本變更')}
 else if(q.kind==='active'){object(q.values,['active']);if(typeof q.values.active!=='boolean')fail('項目啟用狀態不正確')}
 else if(q.kind==='record'){object(q.values,['tracker_id','definition_version','event']);id(q.values.tracker_id);integer(q.values.definition_version,1);event(q.values.event)}
 else if(q.kind==='edit')event(q.values);
 else if(q.values!==null)fail('這個操作不接受額外欄位');return q;
}
function pet(snapshot,petId){id(petId);return snapshot.pets.find(p=>p.pet_id===petId)||{pet_id:petId,revision:0,definitions:[],records:[],operations:[]}}
function apply(snapshot,petId,command,now=new Date().toISOString()){
 const next=validate(snapshot);id(petId);request(command);stamp(now);const q=copy(command),p=pet(next,petId),payload=JSON.stringify(q),receipt=p.operations.find(o=>o.id===q.op_id);
 if(receipt){if(receipt.request!==payload)fail('同一操作編號不能改內容重送，請重新確認');return {snapshot:next,result:{...receipt.result,replayed:true}}}
 if(p.operations.length>=LIMITS.operations)fail('自訂追蹤操作記錄已滿，請先完整備份並保留資料');
 let target,entity;
 if(['define','revise','active','drop'].includes(q.kind)){
  entity='definition';target=p.definitions.find(d=>d.id===q.id);
  if(q.kind==='define'){
   if(target||q.base!==0||next.pets.some(x=>x.definitions.some(d=>d.id===q.id)||x.records.some(r=>r.id===q.id)))fail('項目已存在或編號重複');
   target={id:q.id,revision:1,active:true,versions:[{version:1,...q.values}]};p.definitions.push(target);
  }else{
   if(!target||target.revision!==q.base)fail('項目已被其他操作修改，請重新開啟');
   if(q.kind==='drop'){if(p.records.some(r=>r.tracker_id===q.id))fail('項目已有歷史紀錄，請改用停用，不能刪除歷史');p.definitions=p.definitions.filter(d=>d.id!==q.id);target={...target,revision:target.revision+1}}
   else if(q.kind==='active'){target.active=q.values.active;target.revision++}
   else{const prior=target.versions.at(-1),v=q.values.definition;if((prior.kind!==v.kind||prior.unit!==v.unit)&&p.records.some(r=>r.tracker_id===q.id)&&!q.values.confirm_schema_change)fail('變更輸入方式或單位前，請確認會建立新版本；舊紀錄不會換算');target.versions.push({version:prior.version+1,...v});target.revision++}
  }
 }else{
  entity='record';target=p.records.find(r=>r.id===q.id);
  if(q.kind==='record'){
   const d=p.definitions.find(d=>d.id===q.values.tracker_id),version=d?.versions.at(-1);
   if(!d||!d.active||d.revision!==q.base||version.version!==q.values.definition_version)fail('項目已停用或版本已改變，請重新開啟記錄');
   if(target||next.pets.some(x=>x.definitions.some(d=>d.id===q.id)||x.records.some(r=>r.id===q.id)))fail('紀錄編號已存在');
   checkValue(q.values.event.value,version);target={id:q.id,tracker_id:d.id,definition_version:version.version,revision:1,...q.values.event,withdrawn:false,created_at:now,updated_at:now};p.records.push(target);
  }else{
   if(!target||target.revision!==q.base)fail('這筆紀錄已被其他操作修改，請重新開啟');
   if(q.kind==='edit'){if(target.withdrawn)fail('請先恢復已撤回的紀錄，再修改');const version=p.definitions.find(d=>d.id===target.tracker_id).versions.find(v=>v.version===target.definition_version);checkValue(q.values.value,version);Object.assign(target,q.values)}
   else{const withdrawn=q.kind==='withdraw';if(target.withdrawn===withdrawn)fail(withdrawn?'這筆紀錄已撤回':'這筆紀錄目前沒有撤回');target.withdrawn=withdrawn}
   target.revision++;target.updated_at=new Date(Math.max(Date.parse(now),Date.parse(target.updated_at)+1)).toISOString();
  }
 }
 const result={id:target.id,revision:target.revision,entity};p.revision++;p.operations.push({id:q.op_id,request:payload,result});if(!next.pets.some(x=>x.pet_id===petId))next.pets.push(p);
 return {snapshot:validate(next),result:{...result,replayed:false}};
}
function versionFor(p,r){return p.definitions.find(d=>d.id===r.tracker_id)?.versions.find(v=>v.version===r.definition_version)}
function history(snapshot,petId,options={}){
 const p=pet(validate(snapshot),petId),{from='',to='',trackerId='',includeWithdrawn=false,limit=20,cursor=null}=options;if(from)date(from);if(to)date(to);if(from&&to&&from>to)fail('開始日期不能晚於結束日期');integer(limit,1,50);if(trackerId)id(trackerId);
 let rows=p.records.filter(r=>(includeWithdrawn||!r.withdrawn)&&(!from||r.occurred_on>=from)&&(!to||r.occurred_on<=to)&&(!trackerId||r.tracker_id===trackerId)).sort((a,b)=>b.occurred_at.localeCompare(a.occurred_at)||a.id.localeCompare(b.id));
 const total=rows.length;if(cursor){object(cursor,['at','id']);stamp(cursor.at);id(cursor.id);rows=rows.filter(r=>r.occurred_at<cursor.at||r.occurred_at===cursor.at&&r.id>cursor.id)}
 const page=rows.slice(0,limit).map(r=>({...r,definition:versionFor(p,r)})),last=page.at(-1);return {total,rows:page,next:rows.length>limit?{at:last.occurred_at,id:last.id}:null};
}
function lastValue(snapshot,petId,trackerId){const p=pet(validate(snapshot),petId),d=p.definitions.find(d=>d.id===trackerId);if(!d)return null;const current=d.versions.at(-1);for(const r of p.records.filter(r=>r.tracker_id===trackerId&&!r.withdrawn).sort((a,b)=>b.occurred_at.localeCompare(a.occurred_at)||a.id.localeCompare(b.id))){const v=versionFor(p,r);if(v.kind!==current.kind||v.unit!==current.unit)continue;try{checkValue(r.value,current);return {value:r.value,note:r.note}}catch{}}return null}
function summary(snapshot,petId,on){date(on);const p=pet(validate(snapshot),petId),groups=new Map();
 for(const r of p.records.filter(r=>r.occurred_on===on&&!r.withdrawn)){const d=p.definitions.find(d=>d.id===r.tracker_id),v=versionFor(p,r),key=JSON.stringify([r.tracker_id,v.kind,v.unit]);let g=groups.get(key);if(!g){g={tracker_id:r.tracker_id,name:d.versions.at(-1).name,kind:v.kind,unit:v.unit,count:0,total:null,yes:0,no:0,values:[],versions:[]};groups.set(key,g)}g.count++;if(!g.versions.includes(v.version))g.versions.push(v.version);
  if(v.kind==='number'){const sum=(g._scaled||0)+Math.round(r.value*1e6);g._scaled=sum;if(!Number.isSafeInteger(sum)){g.overflow=true;g.total=null}else if(!g.overflow)g.total=sum/1e6}
  else if(v.kind==='check'){if(r.value)g.yes++;else g.no++}else g.values.push(r.value);
 }
 for(const d of p.definitions.filter(d=>d.active)){const v=d.versions.at(-1),key=JSON.stringify([d.id,v.kind,v.unit]);if(!groups.has(key))groups.set(key,{tracker_id:d.id,name:v.name,kind:v.kind,unit:v.unit,count:0,total:null,yes:0,no:0,values:[],versions:[v.version]})}
 return [...groups.values()].map(g=>{delete g._scaled;return g});
}
function toPortable(snapshot,allowedPetIds=null){const s=validate(snapshot,allowedPetIds);return validate({schema:BACKUP,version:1,pets:s.pets.filter(p=>p.definitions.length||p.records.length).map(({operations,...p})=>p)},allowedPetIds,true)}
function fromPortable(value,allowedPetIds){const s=validate(value,allowedPetIds,true);return validate({schema:SCHEMA,version:1,pets:s.pets.map(p=>({...p,operations:[]}))},allowedPetIds)}
function csvCell(v){if(typeof v==='number'&&Number.isFinite(v))return '"'+String(v)+'"';const s=String(v??''),guard=/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(s)?"'"+s:s;return '"'+guard.replace(/"/g,'""')+'"'}
function exportCsv(snapshot,petId){const p=pet(validate(snapshot),petId),rows=[['紀錄編號','項目編號','項目名稱','輸入方式','定義版本','單位','日期','原事件時間 UTC','當時時區分鐘','數值或內容','備註','狀態','修改版本']];for(const r of p.records.slice().sort((a,b)=>a.occurred_at.localeCompare(b.occurred_at)||a.id.localeCompare(b.id))){const v=versionFor(p,r);rows.push([r.id,r.tracker_id,v.name,TYPES[v.kind],v.version,v.unit,r.occurred_on,r.occurred_at,r.utc_offset_minutes,r.value,r.note,r.withdrawn?'已撤回':'有效',r.revision])}return '\ufeff'+rows.map(row=>row.map(csvCell).join(',')).join('\r\n')+'\r\n'}
function scopeKey(mode,ownerId){if(!['guest','cloud'].includes(mode)||mode==='guest'&&ownerId!==null||mode==='cloud'&&(typeof ownerId!=='string'||!ownerId))fail('自訂追蹤帳號作用域不正確');if(ownerId!==null)id(ownerId);return 'pawdays-custom-trackers:'+JSON.stringify([mode,ownerId])}
return Object.freeze({TYPES,LIMITS,empty,validate,normalizeDefinition,decimal,apply,pet,history,lastValue,summary,toPortable,fromPortable,exportCsv,scopeKey});
});
/* END GENERATED CUSTOM TRACKERS */
/* PawDays V2 / prototype implementation. Never insert privileged keys into this file. */
const $ = (id) => document.getElementById(id);
const STORE_KEY = 'pawdays-v2-guest';
const BUCKET = 'pawdays-private';
const CORE_TABLES = ['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets'];
const TABLES = [...CORE_TABLES,'health_observations','care_routines'];
const fresh = () => Object.fromEntries(TABLES.map(t=>[t,[]]));
const uuid = () => crypto.randomUUID?.() || `local-${Date.now()}-${Math.random().toString(36).slice(2)}`;
const localDate = (d = new Date()) => [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const esc = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const formatMoney = minor => (Number(minor||0)<0?'-':'') + 'NT$' + (Math.abs(Number(minor||0))/100).toLocaleString('zh-TW',{maximumFractionDigits:2});
const petEmoji = p => p?.species==='cat'?'🐈':'🐕';
const labelKind = {visit:'就醫',weight:'體重',vaccine:'疫苗',test:'檢查',other:'其他'};
const moodIcon = {happy:'🥰',calm:'🌿',playful:'🎾',tired:'😴',other:'💛'};
function daysTogether(s){if(!s)return 0;const a=new Date(`${s}T12:00:00`),b=new Date(`${localDate()}T12:00:00`);return Math.max(1,Math.round((b-a)/86400000)+1)}
const meta = {mode:'guest', currentPet:null, tab:'home', busy:false, modal:'', user:null, client:null, photoUrls:{}, guestsPhotos:new Map(), activeWalk:null, walkSeconds:0, state:fresh(), viewer:null, cloudStatus:'idle', cloudError:'', cloudReadSeq:0, photoReadSeq:0, photoLinksExpiresAt:0, emailCooldownUntil:0,otpFailures:0,otpPauseUntil:0,pendingOtpEmail:'', preparedBackup:null, guestError:'', schemaV25:null, activityType:null, avatarSeq:0, avatarLinksExpiresAt:0};
const config = window.PAWDAYS_CONFIG||{};
const configured = Boolean(config.supabaseUrl?.startsWith('https://') && /^(sb_publishable_|eyJ)/.test(config.supabasePublishableKey||''));
// Only enable after Supabase actually sends numeric OTP emails (custom SMTP + email template).
const emailOtpEnabled = configured && config.emailOtpEnabled === true;
/* Google Identity Services returns an ID token directly to THIS PWA.
   Public web client IDs are not secrets; never place Google OAuth secrets here. */
const googleClientId=String(config.googleClientId||'');
const googleLoginEnabled=config.googleLoginEnabled===true&&configured&&
 /^[0-9]+-[a-z0-9-]+\.apps\.googleusercontent\.com$/.test(googleClientId);
const googleLinkEnabled=googleLoginEnabled&&config.googleLinkEnabled===true;
let googleScriptPromise=null,googleFlow=null,googleIntentSeq=0,googleExchangeInFlight=false;
async function createGoogleNonce(){
 // GIS puts the hashed value in its ID token; Supabase verifies the raw value.
 // Never fall back to Math.random for an authentication challenge.
 if(!crypto?.getRandomValues||!crypto?.subtle)throw Error('此瀏覽器無法安全建立登入驗證');
 const raw=Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('');
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw));
 return {raw,hashed:Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')};
}
function googleFlowAlive(flow){
 return googleFlow===flow&&flow.seq===googleIntentSeq&&meta.modal===flow.title&&
  (flow.purpose==='signin'?meta.mode==='guest':meta.mode==='cloud'&&meta.user?.id===flow.ownerId);
}
function loadGoogleLibrary(){
 if(!googleLoginEnabled)throw Error('Google 帳號登入暫時停用，請稍後再試');
 if(navigator.onLine===false)throw Error('Google 登入需要網路');
 if(window.google?.accounts?.id)return Promise.resolve();
 if(googleScriptPromise)return googleScriptPromise;
 googleScriptPromise=new Promise((resolve,reject)=>{
  const script=document.createElement('script');script.src='https://accounts.google.com/gsi/client';
  script.async=true;
  let done=false;
  const finish=ok=>{
   if(done)return;done=true;clearTimeout(timeout);
   if(ok&&window.google?.accounts?.id)resolve();
   else reject(Error('Google 登入元件未能載入'));
  };
  const timeout=setTimeout(()=>finish(false),12000);
  script.onload=()=>finish(true);script.onerror=()=>finish(false);
  document.head.appendChild(script);
 }).catch(err=>{googleScriptPromise=null;throw err});
 return googleScriptPromise;
}
async function receiveGoogleCredential(reply,flow){
 if(!googleFlowAlive(flow)||flow.processing||googleExchangeInFlight||!flow.rawNonce)return;
 const token=reply?.credential;
 if(typeof token!=='string'||token.length>16384||
  !/^[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+$/.test(token)){
  toast('Google 未回傳有效登入憑證');return;
 }
 // Consume each challenge once, even when the provider or network rejects it.
 // A retry must create a fresh Google button and a fresh nonce.
 const nonce=flow.rawNonce;flow.rawNonce=null;
 flow.processing=true;flow.processingSince=Date.now();googleExchangeInFlight=true;
 const slot=$('google-auth-slot');
 if(slot)slot.textContent='正在安全驗證 Google 帳號，請稍候…';
 try{
  if(navigator.onLine===false)throw Error('目前離線');
  const c=await getClient();
  if(!googleFlowAlive(flow))return;
  if(flow.purpose==='signin'){
   const result=await c.auth.signInWithIdToken({provider:'google',token,nonce});
   if(result.error||!result.data?.session?.user||!result.data?.user)throw Error('Google 尚未通過 Supabase 驗證');
   flow.authorized=true;
   if(meta.mode==='guest'){
    const changed=enterCloudUser(result.data.user);
    if(changed){
     try{await loadCloud()}
     catch{toast('Google 已成功登入，但雲端紀錄暫時無法讀取；請稍後重新讀取');return}
    }
   }
   if(meta.mode==='cloud'&&meta.user?.id===result.data.user.id)
    toast('已使用 Google 帳號登入；請檢查雲端紀錄');
  }else{
   const owner=flow.ownerId;
   const before=await c.auth.getUser();
   if(before.error||before.data?.user?.id!==owner||!googleFlowAlive(flow))throw Error('登入帳號已改變');
   const linked=await c.auth.linkIdentity({provider:'google',token,nonce});
   if(linked.error)throw Error('目前無法綁定 Google');
   const after=await c.auth.getUser();
   if(after.error||after.data?.user?.id!==owner)throw Error('綁定後的登入身分不一致');
   const identities=await c.auth.getUserIdentities();
   if(identities.error||!identities.data?.identities?.some(id=>id.provider==='google'))
    throw Error('無法確認 Google 身分已綁定');
   close();toast('Google 已綁定至原帳號，毛孩紀錄不變');
  }
 }catch{
  toast(flow.purpose==='signin'?(flow.authorized?'Google 已成功登入，但雲端讀取尚未確認':'Google 登入未完成，本機資料未變更'):
   'Google 綁定尚未確認完成；在重新登入前請先核對已連結的身分');
 }finally{
  flow.processing=false;googleExchangeInFlight=false;
  if(googleFlowAlive(flow)){
   const retry=$('google-auth-slot');
   if(retry)retry.innerHTML='<button type="button" class="button secondary wide" data-action="googleRetry">重新嘗試 Google 驗證</button>';
  }
 }
}
async function mountGoogleButton(purpose){
 if(!googleLoginEnabled||purpose==='link'&&!googleLinkEnabled)throw Error('Google 登入暫時停用，請稍後再試');
 if(googleExchangeInFlight)throw Error('上一次 Google 驗證尚未結束，請稍候或重新整理後確認登入狀態');
 if(location.protocol!=='https:'&&!['localhost','127.0.0.1'].includes(location.hostname))throw Error('必須使用 HTTPS');
 const ownerId=purpose==='link'?meta.user?.id:null;
 if(purpose==='signin'&&meta.mode!=='guest')throw Error('請先登出目前帳號');
 if(purpose==='link'&&(!ownerId||meta.mode!=='cloud'))throw Error('必須先登入才可綁定');
 const title=purpose==='link'?'確認 Google 帳號綁定':'使用 Google 帳號登入';
 if(googleFlow)googleFlow.rawNonce=null;
 const seq=++googleIntentSeq;
 modal(title,'<div class="card-note">'+(purpose==='link'?
  '只綁定至目前登入的雲端帳號，不會合併另一個帳號的毛孩資料。':
  '不需寄送 Email；原本本機資料不會自動搬移到雲端。')+
  '</div><div id="google-auth-slot" role="group" aria-label="Google 登入按鈕" style="min-height:48px">正在載入 Google 登入按鈕…</div><div id="google-auth-help" aria-live="polite"></div>'+
  '<p class="smallprint">Google 帳號驗證需要網路連線。</p>');
 const flow={seq,purpose,ownerId,title,processing:false};googleFlow=flow;
 try{
  await loadGoogleLibrary();
  if(!googleFlowAlive(flow))return;
  const nonce=await createGoogleNonce();
  if(!googleFlowAlive(flow))return;
  flow.rawNonce=nonce.raw;
  const slot=$('google-auth-slot');if(!slot)throw Error('登入視窗已關閉');
  window.google.accounts.id.initialize({
   client_id:googleClientId,ux_mode:'popup',auto_select:false,nonce:nonce.hashed,
   callback:response=>receiveGoogleCredential(response,flow)
  });
  slot.textContent='';
  window.google.accounts.id.renderButton(slot,{
   type:'standard',theme:'outline',size:'large',text:purpose==='link'?'continue_with':'signin_with',
   shape:'rectangular',width:Math.max(220,Math.min(320,slot.clientWidth||300)),locale:'zh-TW'
  });
  // An iframe may be inserted even when Google cannot display its contents.
  // Offer a fresh attempt without claiming to know the cause.
  setTimeout(()=>{
   if(!googleFlowAlive(flow)||flow.processing)return;
   const help=$('google-auth-help');
   if(help)help.innerHTML='<p class="smallprint">如果上方沒有顯示 Google 按鈕，請重新載入登入按鈕。</p><button type="button" class="button secondary wide" data-action="googleRetry">重新載入 Google 登入按鈕</button>';
  },10000);
 }catch{
  if(googleFlowAlive(flow)){
   const slot=$('google-auth-slot');
   if(slot)slot.innerHTML='<p>Google 登入元件無法載入，請檢查網路後重試。</p><button type="button" class="button secondary wide" data-action="googleRetry">重新載入 Google 登入按鈕</button>';
  }
 }
}

function emailCodeForm(email=''){
 return '<form data-form="verifyEmailOtp">'+
 '<label for="paw-otp-email">接收驗證碼的 Email</label><input id="paw-otp-email" type="email" name="otp_email" required autocomplete="email" autocapitalize="none" placeholder="name@example.com" value="'+esc(email)+'">'+
 '<label for="paw-email-code">六位數驗證碼</label><input id="paw-email-code" name="otp_code" type="text" required maxlength="6" minlength="6" inputmode="numeric" pattern="[0-9]{6}" autocomplete="one-time-code" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="123456">'+
 '<button type="submit" class="button wide">驗證並登入</button></form>';
}

function loadGuest(){
 try{
  const raw=localStorage.getItem(STORE_KEY);
  if(!raw){meta.guestError='';meta.state=fresh();meta.currentPet=null;return}
  const parsed=JSON.parse(raw);
  if(!Array.isArray(parsed?.state?.pets)||TABLES.some(table=>parsed.state[table]!==undefined&&!Array.isArray(parsed.state[table])))throw Error('本機紀錄結構不完整');
  meta.guestError='';
  meta.state={...fresh(),...parsed.state};
  meta.currentPet=parsed.currentPet||null;
 }catch(error){
  // Do not overwrite possibly recoverable local records with empty data.
  meta.guestError='本機資料無法正常讀取；為避免覆蓋，已停止本機新增與修改';
  meta.state=fresh();meta.currentPet=null;
 }
}
function saveGuest(){if(meta.mode!=='guest')return;if(meta.guestError)throw Error(meta.guestError);try{localStorage.setItem(STORE_KEY,JSON.stringify({state:meta.state,currentPet:meta.currentPet}))}catch(e){throw Error('本機儲存空間不足，這次修改未成功保存；請先備份後清出空間')}}
function toast(message,tone='info'){const n=$('toast');n.dataset.tone=['info','success','warning','error'].includes(tone)?tone:'info';n.textContent=message;n.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>n.classList.remove('show'),Math.min(3300,1800+String(message).length*40))}
function owned(table){const p=currentPet();return p?meta.state[table].filter(row=>row.pet_id===p.id):[]}
function currentPet(){return meta.state.pets.find(p=>p.id===meta.currentPet)||meta.state.pets[0]||null}
function changePet(id){if(id!==meta.currentPet&&(meta.activeWalk||meta.walkSeconds>0)){toast('請先完成或取消目前的活動計時，再切換毛孩');return}meta.currentPet=id;meta.activityType=null;if(meta.mode==='guest')saveGuest();meta.tab='home';meta.photoReadSeq++;render()}
function chooseValidPet(){if(!meta.state.pets.some(p=>p.id===meta.currentPet))meta.currentPet=meta.state.pets[0]?.id||null}
/* PD-21-04 (guest mode): delete one pet with all of its records and local photos.
   Preview counts first, exact-name confirmation, single localStorage commit with rollback, then photo bytes. */
// PD-24-01 寵物群組（本機試用版）：群組只是分類，存在獨立的本機鍵，不進 meta.state、不改任何紀錄格式。
// 「一起記錄」為每位成員各寫一筆一般紀錄，所以既有畫面、搜尋、ZIP、封存都不用改；用藥刻意排除。
const PET_GROUP_KEY='pawdays-pet-groups-v1:guest',PET_GROUP_MAX_GROUPS=20,PET_GROUP_MAX_MEMBERS=10;
function readPetGroups(){let d=null;try{d=JSON.parse(localStorage.getItem(PET_GROUP_KEY)||'null')}catch{d=null}
 const pets=new Set(meta.state.pets.map(x=>x.id));
 const groups=(Array.isArray(d?.groups)?d.groups:[]).filter(g=>g&&typeof g.id==='string'&&typeof g.name==='string'&&g.name.trim())
  .slice(0,PET_GROUP_MAX_GROUPS).map(g=>({id:g.id,name:g.name.trim().slice(0,40),members:[...new Set(Array.isArray(g.members)?g.members:[])].filter(id=>pets.has(id)).slice(0,PET_GROUP_MAX_MEMBERS)}));
 return {groups,batches:(Array.isArray(d?.batches)?d.batches:[]).filter(x=>typeof x==='string').slice(-100)}}
function savePetGroups(d){try{localStorage.setItem(PET_GROUP_KEY,JSON.stringify({version:1,groups:d.groups,batches:d.batches.slice(-100)}))}catch{throw Error('本機儲存空間不足，群組未保存')}}
// ZIP v6：只有本機群組非空時才寫入 manifest.groups 並升到 v6；舊版 App 只認 v1–v5，會拒絕而不是默默丟掉群組。
// 冪等批次紀錄（batches）不進備份。
function validateBackupGroups(raw,petIds){
 if(!Array.isArray(raw)||!raw.length||raw.length>PET_GROUP_MAX_GROUPS)throw Error('備份的寵物群組數量或格式不正確');
 const ids=new Set(),names=new Set();
 return raw.map(g=>{
  if(!g||typeof g!=='object'||Array.isArray(g)||Object.keys(g).some(k=>!['id','name','members'].includes(k)))throw Error('備份的寵物群組格式不正確');
  if(typeof g.id!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(g.id)||ids.has(g.id))throw Error('備份的寵物群組 ID 重複或不正確');
  if(typeof g.name!=='string'||!g.name.trim()||g.name!==g.name.trim()||g.name.length>40||names.has(g.name))throw Error('備份的寵物群組名稱重複或不正確');
  if(!Array.isArray(g.members)||g.members.length<2||g.members.length>PET_GROUP_MAX_MEMBERS||new Set(g.members).size!==g.members.length||g.members.some(m=>typeof m!=='string'||!petIds.has(m)))throw Error('備份的寵物群組成員不在這份備份裡');
  ids.add(g.id);names.add(g.name);return {id:g.id,name:g.name,members:[...g.members]}})}
// 共同散步／玩耍計時：每個群組一份暫存，鍵含模式與帳號，重新整理不遺失，也不會被別的帳號看到。
// 時間來源一律是這台裝置的時鐘；暫停期間不計入 duration_seconds。結束時為每位成員各寫一筆。
function groupWalkKey(gid){return 'pawdays-group-activity:'+JSON.stringify([meta.mode,meta.user?.id||null,gid])}
function readGroupWalk(gid){let d=null;try{d=JSON.parse(localStorage.getItem(groupWalkKey(gid))||'null')}catch{return {invalid:true}}
 if(!d)return null;
 if(d.v!==1||d.group_id!==gid||!Array.isArray(d.members)||!Array.isArray(d.row_ids)||d.row_ids.length!==d.members.length||!Object.hasOwn(ACTIVITY,d.type)||!Number.isFinite(d.started_at)||!Number.isInteger(d.accum)||d.accum<0||d.run_since!=null&&!Number.isFinite(d.run_since))return {invalid:true};
 return d}
function writeGroupWalk(gid,d){try{if(d)localStorage.setItem(groupWalkKey(gid),JSON.stringify(d));else localStorage.removeItem(groupWalkKey(gid))}catch{throw Error('裝置無法保存計時狀態，這次操作未生效')}}
function groupWalkSeconds(d,now=Date.now()){return d.accum+(d.run_since!=null?Math.max(0,Math.floor((now-d.run_since)/1000)):0)}
function petInRunningGroupWalk(petId){try{for(const g of readPetGroups().groups){const d=readGroupWalk(g.id);if(d&&(d.invalid||d.members.includes(petId)))return g}}catch{}return null}
function groupObsTime(date,time){const at=new Date(date+'T'+time+':00');return Number.isFinite(at.getTime())?at:null}
setInterval(()=>{for(const n of document.querySelectorAll('[data-group-timer]')){const d=readGroupWalk(n.dataset.groupTimer);if(d&&!d.invalid)n.textContent=timerString(groupWalkSeconds(d))}},500);
// 首頁群組區塊：只是把成員各自的今日待辦「合併顯示」，不產生群組提醒；計數逐隻用原本的 todayTasks 算。
function petPendingCount(petId){const keep=meta.currentPet;try{meta.currentPet=petId;return todayTasks().filter(t=>t.state!=='done').length}catch{return null}finally{meta.currentPet=keep}}
function homeGroupStrip(){
 if(meta.mode!=='guest')return '';const groups=readPetGroups().groups.filter(g=>g.members.length>=2);if(!groups.length)return '';
 return '<section class="home-groups" aria-label="寵物群組">'+section('寵物群組')+groups.map(g=>{const ps=groupPets(g),w=readGroupWalk(g.id);
  return '<div class="card home-group" data-home-group="'+esc(g.id)+'"><div class="dose-head"><strong>👥 '+esc(g.name)+'（'+ps.length+' 隻）</strong></div><p class="caption">'+ps.map(x=>{const n=petPendingCount(x.id);return esc(x.name)+(n==null?'':n?' 待辦 '+n+' 項':' 今日待辦完成')}).join('・')+'</p>'+
  (w?'<button type="button" class="button secondary wide" data-action="petGroupWalk" data-id="'+esc(g.id)+'">⏱️ 共同活動計時中 '+(w.invalid?'（需要核對）':'<span data-group-timer="'+esc(g.id)+'">'+timerString(groupWalkSeconds(w))+'</span>')+'</button>':'')+
  '<button type="button" class="button outline wide" data-action="petGroupRecord" data-id="'+esc(g.id)+'">一起記錄（為 '+ps.length+' 隻各記一筆）</button></div>'}).join('')+'<p class="smallprint">待辦和提醒仍逐隻計算，群組不會另外建立提醒；完成請到各自毛孩頁。</p></section>'}
function petGroup(id){return readPetGroups().groups.find(g=>g.id===id)}
function groupPets(g){return (g?.members||[]).map(id=>meta.state.pets.find(x=>x.id===id)).filter(Boolean)}
function splitEvenMinor(total,n){if(!Number.isSafeInteger(total)||n<1||total<n)return null;const base=Math.floor(total/n),r=total%n;return Array.from({length:n},(_,i)=>base+(i<r?1:0))}
function groupFundShares(form){const g=petGroup(form.querySelector('[name=group_id]')?.value),ps=groupPets(g),amt=Number(form.querySelector('[name=amount]')?.value),split=form.querySelector('[name=split]:checked')?.value;
 if(!ps.length||!/^\d+$/.test(String(form.querySelector('[name=amount]')?.value||''))||!Number.isSafeInteger(amt)||amt<=0)return {ps,split,shares:null};
 const total=amt*100;return {ps,split,shares:split==='even'?splitEvenMinor(total,ps.length):split==='first'?ps.map((_,i)=>i?0:total):null}}
function syncGroupFundPreview(form){const out=form.querySelector('[data-group-fund-preview]');if(!out)return;const {ps,split,shares}=groupFundShares(form);
 out.textContent=!split?'請先選擇分攤方式':!shares?'請填寫金額（平均分攤時，總額至少每隻 0.01 元）':ps.map((x,i)=>shares[i]?x.name+' '+formatMoney(shares[i]):'').filter(Boolean).join('、')+(split==='first'&&ps.length>1?'；其他毛孩不記這筆':'')}
function petGroupsSection(){
 if(meta.mode!=='guest')return '<div class="line"></div><p class="smallprint">寵物群組：雲端帳號尚未開通（需要先套用資料庫設定 v32）。</p>';
 const {groups}=readPetGroups();
 return '<div class="line"></div><h3 class="pet-group-title">寵物群組</h3><p class="smallprint">把幾隻毛孩放在一起，一次幫每隻各記一筆。群組只是分類：刪除群組不會刪除任何紀錄。</p>'+
  groups.map(g=>{const ps=groupPets(g);return '<div class="pet-card" data-pet-group="'+esc(g.id)+'"><div class="entry-emoji pet-face">👥</div><div class="pet-meta"><strong>'+esc(g.name)+'</strong><small>'+(ps.length?esc(ps.map(x=>x.name).join('、')):'沒有成員')+'</small></div><button class="mini-button" data-action="petGroupEdit" data-id="'+esc(g.id)+'">編輯</button><button class="mini-button" data-action="petGroupRecord" data-id="'+esc(g.id)+'"'+(ps.length<2?' disabled':'')+'>一起記錄</button></div>'}).join('')+
  (meta.state.pets.length<2?'<p class="smallprint">至少要有兩隻毛孩才能建立群組。</p>':groups.length>=PET_GROUP_MAX_GROUPS?'<p class="smallprint">最多 20 個群組。</p>':'<button class="button outline wide" data-action="petGroupEdit">＋ 新增群組</button>')}
/* PD-17 毛孩文件（本機試用版）：疫苗證明、晶片登記、保單、健檢報告等 PDF／照片。
   中繼資料存在獨立本機鍵，原檔位元組存在獨立 IndexedDB（不動照片資料庫），只在這台裝置上，
   不產生任何可被猜到的公開連結。雲端版需要另外的資料表與私有 Storage 路徑（見 docs/PET_DOCUMENTS.md）。 */
const DOC_KEY='pawdays-documents-v1:guest',DOC_DB='pawdays-docs-v1',DOC_MAX_BYTES=10*1024*1024,DOC_MAX_PER_PET=50;
const DOC_TYPES=[['vaccine','💉','疫苗證明'],['microchip','🔖','晶片登記'],['insurance','🛡️','保險單'],['checkup','🩺','健檢報告'],['other','📄','其他文件']];
const DOC_MIMES={'application/pdf':'pdf','image/jpeg':'jpg','image/png':'png','image/webp':'webp'};
function docType(k){return DOC_TYPES.find(([x])=>x===k)||DOC_TYPES[4]}
function validDocMeta(d){
 return Boolean(d&&typeof d==='object'&&!Array.isArray(d)&&typeof d.id==='string'&&/^[a-zA-Z0-9_-]{1,128}$/.test(d.id)&&typeof d.pet_id==='string'&&d.pet_id&&
  DOC_TYPES.some(([k])=>k===d.category)&&typeof d.title==='string'&&d.title===d.title.trim()&&d.title.length>=1&&d.title.length<=60&&
  (d.doc_date===''||typeof d.doc_date==='string'&&validDate(d.doc_date))&&typeof d.note==='string'&&d.note.length<=500&&
  Object.hasOwn(DOC_MIMES,d.mime_type)&&Number.isSafeInteger(d.size_bytes)&&d.size_bytes>0&&d.size_bytes<=DOC_MAX_BYTES&&
  typeof d.file_name==='string'&&d.file_name.length<=120&&typeof d.created_at==='string'&&Number.isFinite(Date.parse(d.created_at))&&
  Object.keys(d).every(k=>['id','pet_id','category','title','doc_date','note','mime_type','size_bytes','file_name','pages','created_at','updated_at'].includes(k))&&
  (d.pages==null||Number.isInteger(d.pages)&&d.pages>=1&&d.pages<=2000))}
function readDocs(){let d=null;try{d=JSON.parse(localStorage.getItem(DOC_KEY)||'null')}catch{d=null}return (Array.isArray(d?.docs)?d.docs:[]).filter(validDocMeta)}
function saveDocs(list){try{localStorage.setItem(DOC_KEY,JSON.stringify({version:1,docs:list}))}catch{throw Error('本機儲存空間不足，文件資訊未保存')}}
function petDocs(petId){return readDocs().filter(d=>d.pet_id===petId).sort((a,b)=>(b.doc_date||b.created_at).localeCompare(a.doc_date||a.created_at)||a.id.localeCompare(b.id))}
function sniffDocMime(b){
 if(b.length>=5&&String.fromCharCode(...b.subarray(0,5))==='%PDF-')return 'application/pdf';
 if(b.length>=3&&b[0]===255&&b[1]===216&&b[2]===255)return 'image/jpeg';
 if(b.length>=8&&[137,80,78,71,13,10,26,10].every((x,i)=>b[i]===x))return 'image/png';
 if(b.length>=12&&String.fromCharCode(...b.subarray(0,4))==='RIFF'&&String.fromCharCode(...b.subarray(8,12))==='WEBP')return 'image/webp';
 return null}
// 只是顯示用的頁數估算（數 /Type /Page，不含 /Pages）；讀不到就不顯示，不影響保存。
function pdfPageCount(b){try{const t=new TextDecoder('latin1').decode(b);const n=(t.match(/\/Type\s*\/Page(?![a-zA-Z])/g)||[]).length;return n>=1&&n<=2000?n:null}catch{return null}}
function docDb(){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return reject(Error('目前環境不支援 IndexedDB，無法保存文件'));const req=indexedDB.open(DOC_DB,1);req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error||Error('無法開啟本機文件資料庫'))})}
async function docTx(mode,fn){const db=await docDb();return new Promise((resolve,reject)=>{const tx=db.transaction('files',mode),store=tx.objectStore('files');let out;try{out=fn(store)}catch(e){db.close();reject(e);return}tx.oncomplete=()=>{db.close();resolve(out?.result??out)};tx.onabort=()=>{const e=tx.error;db.close();reject(e||Error('本機文件資料庫交易失敗'))};tx.onerror=()=>{}})}
// 以位元組（Uint8Array）保存，WebKit 對 IndexedDB 內的 Blob 支援不穩定。
function docPutMany(rows){return docTx('readwrite',st=>{for(const r of rows)st.put({type:r.mime,bytes:r.bytes},r.id)})}
function docDeleteMany(ids){return docTx('readwrite',st=>{for(const id of ids)st.delete(id)})}
async function docGet(id){const r=await docTx('readonly',st=>st.get(id));return r&&r.bytes?new Blob([r.bytes],{type:r.type}):null}
function docSizeText(n){return n>=1048576?(n/1048576).toFixed(1)+' MB':Math.max(1,Math.round(n/1024))+' KB'}
function revokeDocUrl(){if(meta.docUrl){try{URL.revokeObjectURL(meta.docUrl)}catch{}meta.docUrl=null}}
function docForm(d,petId){
 return '<form data-form="'+(d?'docEdit':'docAdd')+'">'+(d?'<input type="hidden" name="doc_id" value="'+esc(d.id)+'"><input type="hidden" name="doc_rev" value="'+esc(d.updated_at||d.created_at)+'">':'<input type="hidden" name="pet_id" value="'+esc(petId)+'"><label class="button secondary wide file-button">📎 選擇 PDF 或照片（10 MB 以內）<input type="file" name="doc_file" accept="application/pdf,image/jpeg,image/png,image/webp" required data-file-label></label>')+
  '<label class="field" for="field-doc_category">文件類型</label><select class="input" id="field-doc_category" name="doc_category"><option value="">請選擇</option>'+DOC_TYPES.map(([k,e,l])=>'<option value="'+k+'"'+(d?.category===k?' selected':'')+'>'+e+' '+l+'</option>').join('')+'</select>'+
  field('文件名稱','doc_title','text','maxlength="60" required placeholder="例如：狂犬病疫苗 2026" value="'+esc(d?.title||'')+'"')+
  field('文件日期（可略過）','doc_date','date','value="'+esc(d?.doc_date||'')+'"')+
  '<label class="field" for="field-doc_note">備註（可略過）</label><textarea class="input" id="field-doc_note" name="doc_note" maxlength="500" placeholder="例如：保單號碼末四碼、到期日">'+esc(d?.note||'')+'</textarea>'+
  '<button class="button wide" type="submit">'+(d?'儲存變更':'保存文件')+'</button>'+(d?'<button type="button" class="button danger wide" data-action="docDeleteAsk" data-id="'+esc(d.id)+'">刪除這份文件…</button>':'')+
  '<p class="smallprint">文件只存在這台裝置；完整備份 ZIP 會一起帶走。PawDays 不判讀文件內容。</p></form>'}
function petDeletionCounts(id){const counts={};for(const t of TABLES.filter(t=>t!=='pets'))counts[t]=meta.state[t].filter(r=>r.pet_id===id).length;return counts}
function petDeletionFingerprint(id){
 // The confirmation must change when any affected record changes, even if counts do not.
 // This is a local stale-preview guard, not an authorization token; server deletes use RLS.
 const snapshot=TABLES.map(t=>[t,meta.state[t].filter(r=>(t==='pets'?r.id:r.pet_id)===id)
  .slice().sort((a,b)=>String(a.id).localeCompare(String(b.id)))]);
 const text=JSON.stringify([meta.mode,meta.user?.id||null,id,snapshot,meta.mode==='guest'?petDocs(id):[],meta.mode==='guest'?CT.pet(readCustomTrackers('guest',null),id):null]);
 let h1=0x811c9dc5,h2=0x9e3779b9;
 for(let i=0;i<text.length;i++){
  const unit=text.charCodeAt(i);
  h1=Math.imul(h1^unit,0x01000193);
  h2=Math.imul(h2^unit,0x85ebca6b);
 }
 return text.length+':'+(h1>>>0).toString(16).padStart(8,'0')+(h2>>>0).toString(16).padStart(8,'0');
}
function petHasRunningActivity(id){
 if(meta.walkScope?.scope?.[2]===id&&(meta.activeWalk||meta.walkSeconds||meta.walkSaveAttempt))return true;
 if(meta.mode==='guest'&&petInRunningGroupWalk(id))return true;
 try{if(localStorage.getItem('pawdays-activity-draft:'+JSON.stringify([meta.mode,meta.user?.id||null,id])))return true}catch{}
 return false;
}
function section(name, action='', label=''){return `<div class="section-row"><h3>${esc(name)}</h3>${action?`<button class="mini-link" data-action="${action}">${esc(label||'新增 ＋')}</button>`:''}</div>`}
function heading(name,desc,btn=''){return `<div class="heading"><div><h2>${esc(name)}</h2><p>${esc(desc)}</p></div>${btn?`<button class="pet-switch" data-action="${btn}">${btn==='pets'?'切換毛孩':'新增 ＋'}</button>`:''}</div>`}
function empty(message){return `<div class="empty">${message}</div>`}
function appearanceScope(){return JSON.stringify([meta.mode,meta.user?.id||null])}
/* Core UI copy only. zh-TW is the current product wording. The other five are drafts and need native review.
   Missing keys fall back to zh-TW. User-entered names, notes, amounts and stored dates are never translated. */
const LOCALES={
 "zh-TW": {
  "autonym": "繁體中文",
  "html": "zh-Hant",
  "review": "source",
  "badge": "原文",
  "strings": {
   "brand.tagline": "毛孩日子 · V2.6.2 開發版",
   "tab.home": "首頁",
   "tab.diary": "回憶",
   "tab.health": "健康",
   "tab.walk": "活動",
   "tab.fund": "基金",
   "nav.language": "🌐 語言",
   "nav.appearance": "🎨 外觀與顯示",
   "locale.title": "顯示語言",
   "locale.note": "目前已翻譯分頁、外觀設定與快速體重，其他內容仍以繁體中文顯示。翻譯持續校對中。",
   "locale.cantonese": "粵語介面採用繁體字口語寫法。",
   "locale.legend": "選擇語言",
   "locale.save": "使用這個語言",
   "locale.saved": "顯示語言已更新。其餘畫面仍待翻譯與母語覆核。",
   "locale.partial": "部分說明尚未翻譯，仍以繁體中文顯示。",
   "locale.invalid": "語言選項不正確",
   "locale.switched": "帳號已切換，請重新開啟語言設定",
   "appearance.title": "外觀與顯示",
   "appearance.note": "保存在這台裝置，依帳號分開；切換不改變紀錄、金額或提醒。完成維持鮮淺綠色，提醒使用暖黃色。",
   "appearance.mode": "畫面明暗",
   "appearance.mode.system": "跟隨手機系統",
   "appearance.mode.light": "淺色",
   "appearance.mode.dark": "深色",
   "appearance.surface": "深色底色",
   "appearance.surface.soft": "柔和深色",
   "appearance.surface.black": "全黑",
   "appearance.surface.warm": "暖夜",
   "appearance.surface.hint": "全黑與暖夜只在深色，或手機系統為深色時出現。淺色模式仍用淺底。",
   "appearance.accent": "主題色",
   "appearance.save": "儲存外觀設定",
   "appearance.saved": "外觀已更新",
   "appearance.invalid": "外觀選項不正確",
   "appearance.scope": "帳號已切換，請重新開啟外觀設定",
   "appearance.quota": "外觀設定未能保存",
   "accent.forest": "森林綠",
   "accent.blue": "湖水藍",
   "accent.plum": "柔和紫",
   "accent.clay": "暖陶",
   "accent.tide": "潮青",
   "weight.title": "快速記體重",
   "weight.date": "日期",
   "weight.unit": "單位",
   "weight.unit.kg": "kg 公斤",
   "weight.unit.g": "g 公克",
   "weight.value": "體重",
   "weight.save": "保存體重",
   "weight.precision": "體重以 0.01 kg（10 g）為單位保存；日期請填本次測量日。",
   "weight.placeholder.kg": "例如 4.25",
   "weight.placeholder.g": "例如 4250",
   "weight.repeat": "同上次 {kg} kg",
   "weight.none": "還沒有體重，從第一筆開始。",
   "weight.last": "上次 {date}：{kg} kg",
   "weight.invalid": "請輸入有效體重數字",
   "weight.range": "體重需介於 0.01 kg 與 499.99 kg；請核對單位與輸入",
   "weight.precisionError": "體重需以 0.01 kg（10 g）為單位，請核對輸入值。",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "這次 {kg} kg 與 {date} 的 {prev} kg 差距較大。請核對小數點、單位與數字；這只是輸入確認，不是健康判斷。",
   "weight.confirmCheck": "我已核對，這次數字正確",
   "weight.confirmError": "請核對體重並勾選確認，再儲存",
   "weight.pet": "請先建立毛孩",
   "numpad.done": "完成輸入",
   "numpad.label": "數字鍵盤",
   "numpad.back": "退格",
   "numpad.clear": "清除",
   "numpad.editing": "正在輸入：{field}",
   "number.invalid": "請核對「{field}」的數值（範圍 {min}～{max}，間隔 {step}）。"
  }
 },
 "zh-CN": {
  "autonym": "简体中文",
  "html": "zh-Hans",
  "review": "needs-native-review",
  "badge": "部分界面",
  "strings": {
   "brand.tagline": "毛孩日子 · V2.6.2 开发版",
   "tab.home": "首页",
   "tab.diary": "回忆",
   "tab.health": "健康",
   "tab.walk": "活动",
   "tab.fund": "养宠账本",
   "nav.language": "🌐 语言",
   "nav.appearance": "🎨 外观与显示",
   "locale.title": "显示语言",
   "locale.note": "目前已翻译导航、外观设置和体重记录，其他内容仍显示繁体中文。翻译正在持续校对。",
   "locale.cantonese": "粤语界面使用繁体字，按粤语口语书写。",
   "locale.legend": "选择语言",
   "locale.save": "使用此语言",
   "locale.saved": "显示语言已更新。其他画面还要翻译，并请母语者复核。",
   "locale.partial": "部分说明尚未翻译，仍显示繁体中文。",
   "locale.invalid": "语言选项不正确",
   "locale.switched": "账号已切换，请重新打开语言设置",
   "appearance.title": "外观与显示",
   "appearance.note": "保存在这台设备上，按账号分开。更改外观不会改记录、金额或提醒。完成仍用浅绿色，提醒仍用暖黄色。",
   "appearance.mode": "显示模式",
   "appearance.mode.system": "跟随系统",
   "appearance.mode.light": "浅色",
   "appearance.mode.dark": "深色",
   "appearance.surface": "深色背景",
   "appearance.surface.soft": "柔和深色",
   "appearance.surface.black": "纯黑",
   "appearance.surface.warm": "暖夜",
   "appearance.surface.hint": "纯黑和暖夜只在深色，或手机系统为深色时使用。浅色模式仍是浅底。",
   "appearance.accent": "主题色",
   "appearance.save": "保存外观设置",
   "appearance.saved": "外观已更新",
   "appearance.invalid": "外观选项不正确",
   "appearance.scope": "账号已切换，请重新打开外观设置",
   "appearance.quota": "无法保存外观设置，请重试。",
   "accent.forest": "森林绿",
   "accent.blue": "湖水蓝",
   "accent.plum": "柔和紫",
   "accent.clay": "暖陶",
   "accent.tide": "潮青",
   "weight.title": "记体重",
   "weight.date": "日期",
   "weight.unit": "单位",
   "weight.unit.kg": "kg 千克",
   "weight.unit.g": "g 克",
   "weight.value": "体重",
   "weight.save": "保存体重",
   "weight.precision": "体重按 0.01 kg（10 g）记录，请填写本次测量日期。",
   "weight.placeholder.kg": "例如 4.25",
   "weight.placeholder.g": "例如 4250",
   "weight.repeat": "同上次 {kg} kg",
   "weight.none": "还没有体重记录，记下第一笔吧。",
   "weight.last": "上次 {date}：{kg} kg",
   "weight.invalid": "请输入有效的体重数字",
   "weight.range": "体重需在 0.01 kg 到 499.99 kg 之间，请核对单位和数字",
   "weight.precisionError": "体重需为 0.01 kg（10 g）的整数倍，请检查输入值。",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "这次 {kg} kg 和 {date} 的 {prev} kg 相差较大。请核对小数点、单位和数字。这只是输入确认，不是健康判断。",
   "weight.confirmCheck": "我已核对，这次数字正确",
   "weight.confirmError": "请核对体重并勾选确认，再保存",
   "weight.pet": "请先建立宠物档案",
   "numpad.done": "完成输入",
   "numpad.label": "数字键盘",
   "numpad.back": "退格",
   "numpad.clear": "清除",
   "numpad.editing": "正在输入：{field}",
   "number.invalid": "请检查“{field}”的数值（范围 {min}～{max}，步长 {step}）。"
  }
 },
 "yue-Hant": {
  "autonym": "粵語",
  "html": "yue-Hant",
  "review": "needs-native-review",
  "badge": "部分介面",
  "strings": {
   "brand.tagline": "毛孩日子 · V2.6.2 開發版",
   "tab.home": "首頁",
   "tab.diary": "回憶",
   "tab.health": "健康",
   "tab.walk": "活動",
   "tab.fund": "基金",
   "nav.language": "🌐 語言",
   "nav.appearance": "🎨 外觀同顯示",
   "locale.title": "顯示語言",
   "locale.note": "分頁、外觀設定同體重紀錄已經有翻譯，其他內容暫時仍用繁體中文。翻譯仲校對緊。",
   "locale.cantonese": "粵語介面用繁體字，按廣東話口語寫法顯示。",
   "locale.legend": "揀語言",
   "locale.save": "用呢種語言",
   "locale.saved": "顯示語言已更新。其他畫面仲要翻譯同母語覆核。",
   "locale.partial": "部分說明未翻譯，暫時仍用繁體中文。",
   "locale.invalid": "語言選項唔正確",
   "locale.switched": "你已經轉咗帳戶，請重新開啟語言設定。",
   "appearance.title": "外觀同顯示",
   "appearance.note": "儲存喺呢部裝置，每個帳號分開。轉外觀唔會改紀錄、金額或者提醒。完成維持淺綠色，提醒用暖黃色。",
   "appearance.mode": "顯示模式",
   "appearance.mode.system": "跟隨系統",
   "appearance.mode.light": "淺色",
   "appearance.mode.dark": "深色",
   "appearance.surface": "深色底",
   "appearance.surface.soft": "柔和深色",
   "appearance.surface.black": "全黑",
   "appearance.surface.warm": "暖夜",
   "appearance.surface.hint": "全黑同暖夜只會喺深色，或者手機系統係深色嗰陣先出現。淺色模式仍然用淺底。",
   "appearance.accent": "主題色",
   "appearance.save": "儲存外觀設定",
   "appearance.saved": "外觀已更新",
   "appearance.invalid": "外觀選項唔正確",
   "appearance.scope": "你已經轉咗帳戶，請重新開啟外觀設定。",
   "appearance.quota": "外觀設定儲存唔到",
   "accent.forest": "森林綠",
   "accent.blue": "湖水藍",
   "accent.plum": "柔和紫",
   "accent.clay": "暖陶",
   "accent.tide": "潮青",
   "weight.title": "快速記體重",
   "weight.date": "日期",
   "weight.unit": "單位",
   "weight.unit.kg": "kg 公斤",
   "weight.unit.g": "g 克",
   "weight.value": "體重",
   "weight.save": "儲存體重",
   "weight.precision": "體重以 0.01 公斤（10 克）為單位記錄，日期請填今次量度嗰日。",
   "weight.placeholder.kg": "例如 4.25",
   "weight.placeholder.g": "例如 4250",
   "weight.repeat": "跟上次 {kg} kg",
   "weight.none": "仲未有體重紀錄，記低第一筆啦。",
   "weight.last": "上次 {date}：{kg} kg",
   "weight.invalid": "請輸入有效嘅體重數字",
   "weight.range": "體重要喺 0.01 kg 到 499.99 kg 之間，請核對單位同數字",
   "weight.precisionError": "體重要以 0.01 公斤（10 克）為單位，請核對輸入嘅數值。",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "今次係 {kg} kg，同 {date} 記錄嘅 {prev} kg 相差較大。請核對小數點、單位同數字。呢個只係核對輸入，唔係評估健康。",
   "weight.confirmCheck": "我核對過，今次數字正確",
   "weight.confirmError": "請先核對體重，再剔選確認同儲存。",
   "weight.pet": "請先建立寵物檔案。",
   "numpad.done": "完成輸入",
   "numpad.label": "數字鍵盤",
   "numpad.back": "刪除",
   "numpad.clear": "清除",
   "numpad.editing": "輸入緊：{field}",
   "number.invalid": "請核對「{field}」嘅數字（範圍 {min}～{max}，每格 {step}）。"
  }
 },
 "en": {
  "autonym": "English",
  "html": "en",
  "review": "needs-native-review",
  "badge": "Partial translation",
  "strings": {
   "brand.tagline": "PawDays · V2.6.2 preview",
   "tab.home": "Home",
   "tab.diary": "Memories",
   "tab.health": "Health",
   "tab.walk": "Activity",
   "tab.fund": "Care fund",
   "nav.language": "🌐 Language",
   "nav.appearance": "🎨 Appearance",
   "locale.title": "Display language",
   "locale.note": "Navigation, appearance settings and weight entry are translated. Other content is still in Traditional Chinese. Translations are being reviewed.",
   "locale.cantonese": "Cantonese is written in traditional characters using Cantonese wording.",
   "locale.legend": "Choose a language",
   "locale.save": "Use this language",
   "locale.saved": "Display language updated. Some content is still in Traditional Chinese.",
   "locale.partial": "Some instructions are still in Traditional Chinese.",
   "locale.invalid": "That language is not available",
   "locale.switched": "The account changed. Open language settings again.",
   "appearance.title": "Appearance",
   "appearance.note": "Saved on this device for this account. Your records and reminders stay the same. Completed items use light green; reminders use yellow.",
   "appearance.mode": "Display mode",
   "appearance.mode.system": "Use system setting",
   "appearance.mode.light": "Light",
   "appearance.mode.dark": "Dark",
   "appearance.surface": "Dark background",
   "appearance.surface.soft": "Soft dark",
   "appearance.surface.black": "Black",
   "appearance.surface.warm": "Warm dark",
   "appearance.surface.hint": "The dark background applies only in dark mode. Light mode keeps a light background.",
   "appearance.accent": "Accent color",
   "appearance.save": "Save appearance",
   "appearance.saved": "Appearance updated",
   "appearance.invalid": "Those appearance choices are not available",
   "appearance.scope": "The account changed. Open appearance settings again.",
   "appearance.quota": "Appearance settings could not be saved",
   "accent.forest": "Forest",
   "accent.blue": "Lake blue",
   "accent.plum": "Soft plum",
   "accent.clay": "Clay",
   "accent.tide": "Tide",
   "weight.title": "Log weight",
   "weight.date": "Date",
   "weight.unit": "Unit",
   "weight.unit.kg": "kg · Kilograms",
   "weight.unit.g": "g · Grams",
   "weight.value": "Weight",
   "weight.save": "Save weight",
   "weight.precision": "Record weight in steps of 0.01 kg (10 g). Use the date of this measurement.",
   "weight.placeholder.kg": "Example: 4.25",
   "weight.placeholder.g": "Example: 4250",
   "weight.repeat": "Same as last time, {kg} kg",
   "weight.none": "No weight yet. Start with the first entry.",
   "weight.last": "Last time {date}: {kg} kg",
   "weight.invalid": "Enter a valid weight",
   "weight.range": "Weight must be from 0.01 kg to 499.99 kg. Check the unit and the number.",
   "weight.precisionError": "Enter weight in steps of 0.01 kg (10 g).",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "This entry ({kg} kg) differs significantly from the weight recorded on {date} ({prev} kg). Check the decimal point, unit and value. This checks your entry, not your pet’s health.",
   "weight.confirmCheck": "I have checked this weight",
   "weight.confirmError": "Check the weight and select the confirmation before saving.",
   "weight.pet": "Add a pet first",
   "numpad.done": "Done",
   "numpad.label": "Number pad",
   "numpad.back": "Delete",
   "numpad.clear": "Clear",
   "numpad.editing": "Entering: {field}",
   "number.invalid": "Check {field}: enter a number from {min} to {max} in steps of {step}."
  }
 },
 "ja": {
  "autonym": "日本語",
  "html": "ja",
  "review": "needs-native-review",
  "badge": "一部のみ翻訳",
  "strings": {
   "brand.tagline": "PawDays · V2.6.2 開発版",
   "tab.home": "ホーム",
   "tab.diary": "思い出",
   "tab.health": "健康",
   "tab.walk": "活動",
   "tab.fund": "ケア費用",
   "nav.language": "🌐 言語",
   "nav.appearance": "🎨 外観",
   "locale.title": "表示言語",
   "locale.note": "タブ、外観設定、体重入力は翻訳済みです。それ以外は繁体字中国語で表示されます。翻訳は引き続き確認中です。",
   "locale.cantonese": "広東語は、話し言葉に合わせた表現を繁体字で表記します。",
   "locale.legend": "言語を選ぶ",
   "locale.save": "この言語を使う",
   "locale.saved": "表示言語を変更しました。一部の内容は繁体字中国語で表示されます。",
   "locale.partial": "未翻訳の説明は繁体字中国語で表示されます。",
   "locale.invalid": "その言語は選べません",
   "locale.switched": "アカウントが変わっています。言語設定を開き直してください",
   "appearance.title": "外観",
   "appearance.note": "この端末に、アカウントごとに保存します。記録や通知は変わりません。完了は薄い緑色、リマインダーは黄色で表示します。",
   "appearance.mode": "外観モード",
   "appearance.mode.system": "端末の設定に合わせる",
   "appearance.mode.light": "ライト",
   "appearance.mode.dark": "ダーク",
   "appearance.surface": "ダークモードの背景",
   "appearance.surface.soft": "ソフトダーク",
   "appearance.surface.black": "ブラック",
   "appearance.surface.warm": "ウォームダーク",
   "appearance.surface.hint": "背景色の設定はダークモードでのみ適用されます。ライトモードでは明るい背景になります。",
   "appearance.accent": "テーマカラー",
   "appearance.save": "外観設定を保存",
   "appearance.saved": "外観設定を変更しました",
   "appearance.invalid": "その表示の組み合わせは選べません",
   "appearance.scope": "アカウントが変わっています。表示設定を開き直してください",
   "appearance.quota": "表示設定を保存できませんでした",
   "accent.forest": "フォレスト",
   "accent.blue": "レイクブルー",
   "accent.plum": "やわらかい紫",
   "accent.clay": "クレイ",
   "accent.tide": "タイド",
   "weight.title": "体重を記録",
   "weight.date": "日付",
   "weight.unit": "単位",
   "weight.unit.kg": "kg キログラム",
   "weight.unit.g": "g グラム",
   "weight.value": "体重",
   "weight.save": "体重を保存",
   "weight.precision": "体重は 0.01 kg（10 g）単位で記録できます。今回の測定日を入力してください。",
   "weight.placeholder.kg": "例：4.25",
   "weight.placeholder.g": "例：4250",
   "weight.repeat": "前回と同じ {kg} kg",
   "weight.none": "体重の記録はまだありません。最初の記録を追加しましょう。",
   "weight.last": "前回 {date}：{kg} kg",
   "weight.invalid": "体重の数字を確認してください",
   "weight.range": "体重は 0.01 kg から 499.99 kg までです。単位と数字を確認してください。",
   "weight.precisionError": "体重は 0.01 kg（10 g）単位で入力してください。",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "今回の体重（{kg} kg）は、前回の記録（{date}、{prev} kg）と大きく異なります。小数点、単位、数値を確認してください。入力内容の確認であり、健康状態の判断ではありません。",
   "weight.confirmCheck": "入力した体重を確認しました",
   "weight.confirmError": "体重を確認し、確認欄にチェックを入れてから保存してください。",
   "weight.pet": "先にペットを登録してください",
   "numpad.done": "完了",
   "numpad.label": "数字キーパッド",
   "numpad.back": "1文字削除",
   "numpad.clear": "クリア",
   "numpad.editing": "入力中：{field}",
   "number.invalid": "「{field}」は {min}～{max} の範囲で、{step} 刻みで入力してください。"
  }
 },
 "ko": {
  "autonym": "한국어",
  "html": "ko",
  "review": "needs-native-review",
  "badge": "일부 번역",
  "strings": {
   "brand.tagline": "PawDays · V2.6.2 개발판",
   "tab.home": "홈",
   "tab.diary": "추억",
   "tab.health": "건강",
   "tab.walk": "활동",
   "tab.fund": "돌봄 자금",
   "nav.language": "🌐 언어",
   "nav.appearance": "🎨 화면 모드",
   "locale.title": "표시 언어",
   "locale.note": "탭, 화면 설정, 체중 입력은 번역되었습니다. 나머지 내용은 번체 중국어로 표시됩니다. 번역은 계속 검토 중입니다.",
   "locale.cantonese": "광둥어는 구어체 표현을 번체자로 표기합니다.",
   "locale.legend": "언어 선택",
   "locale.save": "이 언어 사용",
   "locale.saved": "표시 언어를 변경했습니다. 일부 내용은 번체 중국어로 표시됩니다.",
   "locale.partial": "번역되지 않은 안내는 번체 중국어로 표시됩니다.",
   "locale.invalid": "선택할 수 없는 언어입니다",
   "locale.switched": "계정이 변경되었습니다. 언어 설정을 다시 열어 주세요.",
   "appearance.title": "화면 모드",
   "appearance.note": "이 기기에 계정별로 저장됩니다. 기록과 알림은 변경되지 않습니다. 완료한 항목은 연한 초록색, 알림은 노란색으로 표시됩니다.",
   "appearance.mode": "화면 모드",
   "appearance.mode.system": "기기 설정 따르기",
   "appearance.mode.light": "라이트",
   "appearance.mode.dark": "다크",
   "appearance.surface": "다크 모드 배경",
   "appearance.surface.soft": "소프트 다크",
   "appearance.surface.black": "블랙",
   "appearance.surface.warm": "웜 다크",
   "appearance.surface.hint": "배경색 설정은 다크 모드에서만 적용됩니다. 라이트 모드에서는 밝은 배경이 유지됩니다.",
   "appearance.accent": "테마색",
   "appearance.save": "화면 설정 저장",
   "appearance.saved": "화면 설정을 변경했습니다",
   "appearance.invalid": "선택할 수 없는 화면 설정입니다",
   "appearance.scope": "계정이 변경되었습니다. 화면 설정을 다시 열어 주세요.",
   "appearance.quota": "화면 설정을 저장하지 못했습니다",
   "accent.forest": "포레스트",
   "accent.blue": "레이크 블루",
   "accent.plum": "부드러운 보라",
   "accent.clay": "클레이",
   "accent.tide": "타이드",
   "weight.title": "체중 기록",
   "weight.date": "날짜",
   "weight.unit": "단위",
   "weight.unit.kg": "kg 킬로그램",
   "weight.unit.g": "g 그램",
   "weight.value": "체중",
   "weight.save": "체중 저장",
   "weight.precision": "체중은 0.01 kg(10 g) 단위로 기록됩니다. 이번 측정일을 입력해 주세요.",
   "weight.placeholder.kg": "예: 4.25",
   "weight.placeholder.g": "예: 4250",
   "weight.repeat": "지난번과 같음 {kg} kg",
   "weight.none": "아직 체중 기록이 없습니다. 첫 기록을 남겨 보세요.",
   "weight.last": "지난번 {date}: {kg} kg",
   "weight.invalid": "몸무게 숫자를 확인해 주세요",
   "weight.range": "몸무게는 0.01 kg에서 499.99 kg까지입니다. 단위와 숫자를 확인해 주세요.",
   "weight.precisionError": "체중은 0.01 kg(10 g) 단위로 입력해 주세요.",
   "weight.preview.ok": "{kg} kg · {g} g",
   "weight.confirmBody": "입력한 체중({kg} kg)이 이전 기록({date}, {prev} kg)과 차이가 큽니다. 소수점, 단위, 숫자를 확인해 주세요. 입력 내용을 확인하는 절차이며 건강 상태를 판단하는 것은 아닙니다.",
   "weight.confirmCheck": "입력한 체중을 확인했습니다",
   "weight.confirmError": "체중을 확인하고 확인란을 선택한 후 저장해 주세요.",
   "weight.pet": "먼저 반려동물을 등록해 주세요",
   "numpad.done": "완료",
   "numpad.label": "숫자 키패드",
   "numpad.back": "지우기",
   "numpad.clear": "지우기",
   "numpad.editing": "입력 중: {field}",
   "number.invalid": "{field}에 {min}~{max} 범위의 숫자를 {step} 단위로 입력해 주세요."
  }
 }
};
function localePack(id){return Object.hasOwn(LOCALES,id)?LOCALES[id]:LOCALES['zh-TW']}
function currentLocale(){try{const id=localStorage.getItem('pawdays-locale:'+appearanceScope());if(Object.hasOwn(LOCALES,id))return id}catch{}return 'zh-TW'}
function t(key,vars){let text=localePack(currentLocale()).strings[key]??LOCALES['zh-TW'].strings[key]??key;if(vars)for(const [name,value] of Object.entries(vars))text=text.split('{'+name+'}').join(String(value));return text}
function uiCopy(zh,en){return currentLocale()==='en'?en:zh}
const tr=t; // event listeners often bind the target to t; use tr there so the translator stays reachable.
function applyChrome(){const id=currentLocale(),pack=localePack(id);document.documentElement.lang=pack.html;document.documentElement.dataset.locale=id;const tabs={home:t('tab.home'),diary:t('tab.diary'),health:t('tab.health'),walk:t('tab.walk'),fund:t('tab.fund')};document.querySelectorAll('.tabbar [data-tab]').forEach(btn=>{const label=btn.querySelector('small');if(label&&tabs[btn.dataset.tab])label.textContent=tabs[btn.dataset.tab]});const brand=document.querySelector('.identity small');if(brand)brand.textContent=t('brand.tagline')}
const ACCENTS=[['forest','accent.forest','#416b54'],['blue','accent.blue','#315d86'],['plum','accent.plum','#6b4b78'],['clay','accent.clay','#7a4032'],['tide','accent.tide','#1e5c64']];
const SURFACES=[['soft','appearance.surface.soft'],['black','appearance.surface.black'],['warm','appearance.surface.warm']];
const APPEARANCE_MODES=['system','light','dark'];
function appearancePrefs(){try{const p=JSON.parse(localStorage.getItem('pawdays-appearance:'+appearanceScope())||'null');if(APPEARANCE_MODES.includes(p?.mode)&&ACCENTS.some(([k])=>k===p.accent))return {mode:p.mode,accent:p.accent,surface:SURFACES.some(([k])=>k===p.surface)?p.surface:'soft'}}catch{}return {mode:'system',accent:'forest',surface:'soft'}}
function applyAppearance(){const p=appearancePrefs(),dark=p.mode==='dark'||p.mode==='system'&&window.matchMedia?.('(prefers-color-scheme: dark)').matches;document.documentElement.dataset.theme=dark?'dark':'light';document.documentElement.dataset.accent=p.accent;document.documentElement.dataset.surface=p.surface;document.documentElement.style.colorScheme=dark?'dark':'light';const colors={light:'#f7f4ed',soft:'#2c3832',black:'#000000',warm:'#1c1612'};document.querySelector('meta[name=theme-color]')?.setAttribute('content',dark?(colors[p.surface]||colors.soft):colors.light)}
function appearanceModal(){const p=appearancePrefs();return modal(t('appearance.title'),'<p class="caption">'+esc(t('appearance.note'))+'</p><form data-form="appearance"><input type="hidden" name="appearance_scope" value="'+esc(appearanceScope())+'"><label class="field">'+esc(t('appearance.mode'))+'</label><select class="input" name="appearance_mode">'+editOptions(APPEARANCE_MODES.map(k=>[k,t('appearance.mode.'+k)]),p.mode)+'</select><fieldset class="appearance-accents"><legend>'+esc(t('appearance.surface'))+'</legend>'+SURFACES.map(([k,label])=>'<label><input type="radio" name="appearance_surface" value="'+k+'"'+(p.surface===k?' checked':'')+'>'+esc(t(label))+'</label>').join('')+'</fieldset><p class="smallprint">'+esc(t('appearance.surface.hint'))+'</p><fieldset class="appearance-accents"><legend>'+esc(t('appearance.accent'))+'</legend>'+ACCENTS.map(([k,label,color])=>'<label><input type="radio" name="appearance_accent" value="'+k+'"'+(p.accent===k?' checked':'')+'><span class="accent-swatch" style="background:'+color+'" aria-hidden="true"></span>'+esc(t(label))+'</label>').join('')+'</fieldset><button type="submit" class="button wide">'+esc(t('appearance.save'))+'</button></form>')}
function languageModal(){const id=currentLocale();return modal(t('locale.title'),'<p class="caption">'+esc(t('locale.note'))+'</p><p class="smallprint">'+esc(t('locale.cantonese'))+'</p><form data-form="locale"><input type="hidden" name="locale_scope" value="'+esc(appearanceScope())+'"><fieldset class="locale-choices"><legend>'+esc(t('locale.legend'))+'</legend>'+Object.entries(LOCALES).map(([k,pack])=>'<label><input type="radio" name="locale_id" value="'+k+'"'+(k===id?' checked':'')+'><span>'+esc(pack.autonym)+'</span><small>'+esc(pack.badge)+'</small></label>').join('')+'</fieldset><button type="submit" class="button wide">'+esc(t('locale.save'))+'</button></form>')}
// Front-end plan only. No retention executor or database API is connected here.
// A saved request must never become active merely because a future backend appears.
function retentionScope(){return JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id||null])}
function retentionStorageKey(){return 'pawdays-retention-plan:'+retentionScope()}
function retentionRaw(){try{return localStorage.getItem(retentionStorageKey())}catch{throw Error('無法讀取此裝置的保留設定，已維持關閉')}}
function retentionPrefs(raw){
 const fallback={version:1,enabled:false,method:'off',keep_days:180,kinds:['medication','care'],revision:0};
 try{const v=JSON.parse(raw);if(v?.version!==1||!['off','archive','delete'].includes(v.method)||!Number.isInteger(v.keep_days)||v.keep_days<30||v.keep_days>3650||!Array.isArray(v.kinds)||!v.kinds.length||v.kinds.length>2||new Set(v.kinds).size!==v.kinds.length||v.kinds.some(k=>!['medication','care'].includes(k))||!Number.isSafeInteger(v.revision)||v.revision<0)return fallback;return {...v,enabled:false}}catch{return fallback}
}
function retentionModal(){
 if(meta.mode==='cloud'&&currentPet())return retentionCloudModal();
 if(!currentPet())return modal('完成紀錄保留設定','<p class="card-note">請先建立毛孩檔案，再設定這隻毛孩的紀錄保留方式。</p><button type="button" class="button wide" data-action="addPet">建立毛孩檔案</button>');
 const raw=retentionRaw(),p=retentionPrefs(raw),days=[30,90,180,365].includes(p.keep_days)?String(p.keep_days):'custom';
 modal('完成紀錄保留設定','<div class="card-note retention-status" role="status"><strong>自動處理：關閉</strong><p>封存／刪除尚未開通。此處只儲存待啟用設定，不會移動或刪除任何紀錄。功能開通前，仍需重新確認才可啟用。</p></div>'+
 '<p class="caption">毛孩：'+esc(currentPet().name)+' · 僅保存於這台裝置，依帳號與毛孩分開，不會套用至其他裝置。</p>'+
 (p.method!=='off'?'<p class="card-note">已保存待啟用設定：'+(p.method==='archive'?'封存':'刪除')+'超過 '+p.keep_days+' 天的完成紀錄；目前仍為關閉。</p>':'')+
 '<form data-form="retention" novalidate><input type="hidden" name="scope" value="'+esc(retentionScope())+'"><label class="field" for="retention-method">保留方式</label><select id="retention-method" class="input" name="method" data-retention-choice>'+editOptions([['off','保留全部紀錄（預設，不自動處理）'],['archive','封存較早的完成紀錄（待啟用）'],['delete','刪除較早的完成紀錄（待啟用）']],p.method)+'</select>'+
 '<fieldset class="retention-options" data-retention-options><legend>處理範圍</legend><label class="field" for="retention-days">只處理多久以前的完成紀錄</label><select id="retention-days" class="input" name="days" data-retention-choice>'+editOptions([['30','超過 30 天'],['90','超過 90 天'],['180','超過 180 天'],['365','超過 365 天'],['custom','自訂天數']],days)+'</select>'+
 '<div data-retention-custom>'+field('保留天數（30～3650 天）','keep_days','number','min="30" max="3650" step="1" inputmode="numeric" data-retention-choice value="'+p.keep_days+'" required')+'</div>'+
 '<label class="retention-check"><input type="checkbox" name="kind_medication" data-retention-choice'+(p.kinds.includes('medication')?' checked':'')+'> 已吃藥紀錄</label><label class="retention-check"><input type="checkbox" name="kind_care" data-retention-choice'+(p.kinds.includes('care')?' checked':'')+'> 已完成的例行照護（含梳毛）</label>'+
 '<p class="smallprint" data-retention-method-note></p><p class="smallprint">預定保護：待辦、尚未完成的工作、仍可按綠色按鈕還原的項目，以及體重、就醫、觀察、照片與基金。實際可處理筆數會在功能開通前核對；現在不會處理資料。</p></fieldset>'+
 '<div data-retention-confirm aria-live="polite"></div><button type="submit" class="button wide" data-retention-review>檢查設定</button><button type="button" class="button outline wide" data-action="close">取消</button></form>');
 const form=document.querySelector('form[data-form=retention]');form._retentionBaseline=raw;syncRetentionForm(form);form.closest('.modal')._initial=modalDraftSnapshot(form.closest('.modal'));
}
function syncRetentionForm(form,force=false){
 const choices=JSON.stringify([...form.querySelectorAll('[data-retention-choice]')].map(n=>[n.name,n.type==='checkbox'?n.checked:n.value])),changed=form._retentionChoices!==choices;
 // Rewriting the pressed button during an unchanged blur can also cancel its click.
 if(!changed&&!force)return;form._retentionChoices=choices;
 const off=form.elements.method.value==='off',options=form.querySelector('[data-retention-options]'),custom=form.querySelector('[data-retention-custom]');options.hidden=off;options.disabled=off;custom.hidden=form.elements.days.value!=='custom';form.elements.keep_days.disabled=off||custom.hidden;
 if(form.dataset.form==='retentionCloud')form.querySelector('[data-retention-method-note]').textContent=form.elements.method.value==='delete'?'刪除會先封存並保留 30 天，期間可以還原；30 天後在下次處理時永久刪除。':'封存＝從日常清單移到長期封存區，可隨時還原，完整備份也會一起帶走。';
 else form.querySelector('[data-retention-method-note]').textContent=form.elements.method.value==='delete'?'依目前方案，刪除會先封存，保留 30 天供還原；緩衝期滿後在下次處理時才永久刪除。功能尚未開通，正式啟用前需再次確認並先備份。':'封存的目標是保留長期歷史、減少日常清單顯示；不等於釋出資料庫容量，也不保證減少同步流量。';
 form.querySelector('[data-retention-review]').textContent=off?'儲存：保留全部紀錄':form.dataset.form==='retentionCloud'?'下一步：預覽影響筆數':'下一步：啟用前確認';
 // WebKit can dispatch a delayed change on blur after submit. Invalidate consent
 // only when an option actually changes, not when its unchanged value is repeated.
 form.querySelector('[data-retention-confirm]').replaceChildren();delete form._retentionPending;form.querySelector('[data-retention-review]').hidden=false;refreshNumericInputs(form.closest('.modal'));
}
function retentionSelection(form){
 if(form.elements.scope.value!==retentionScope()||!currentPet())throw Error('帳號或毛孩已切換，請重新開啟保留設定');
 const method=form.elements.method.value,keep_days=Number(form.elements.days.value==='custom'?form.elements.keep_days.value:form.elements.days.value),kinds=['medication','care'].filter(k=>form.elements['kind_'+k].checked);
 if(!['off','archive','delete'].includes(method))throw Error('請選擇有效的保留方式');
 if(method!=='off'&&(!Number.isInteger(keep_days)||keep_days<30||keep_days>3650))throw Error('保留天數請填寫 30～3650 的整數');
 if(method!=='off'&&!kinds.length)throw Error('請至少選擇一種已完成紀錄');
 return {method,purge_grace_days:30,keep_days:method==='off'?180:keep_days,kinds:method==='off'?['medication','care']:kinds};
}
function saveRetentionPlan(form,selection){
 retentionSelection(form);if(retentionRaw()!==form._retentionBaseline)throw Error('設定已在其他視窗更新，請重新開啟後核對');
 const prior=retentionPrefs(form._retentionBaseline),next={version:1,enabled:false,...selection,revision:prior.revision+1};
 if(!Number.isSafeInteger(next.revision))throw Error('設定版本無效，請重新開啟保留設定');
 try{localStorage.setItem(retentionStorageKey(),JSON.stringify(next))}catch{throw Error('保留設定未能儲存；原設定與所有紀錄都已保留，請稍後重試')}
 close();toast(selection.method==='off'?'已設為保留全部紀錄，自動處理維持關閉':'待啟用設定已保存；自動處理仍為關閉，沒有移動或刪除紀錄');
}
function reviewRetentionPlan(form){
 const selection=retentionSelection(form);if(selection.method==='off')return saveRetentionPlan(form,selection);
 const day=localDate(),cutoff=addDays(day,-selection.keep_days),box=form.querySelector('[data-retention-confirm]');form._retentionPending={selection,day,scope:retentionScope()};
 box.innerHTML='<div class="card-note retention-review"><h4 tabindex="-1">確認待啟用設定</h4><p>毛孩：'+esc(currentPet().name)+'<br>方式：'+(selection.method==='archive'?'封存到長期資料庫':'永久刪除')+'<br>範圍：'+esc(selection.kinds.map(k=>k==='medication'?'已吃藥':'已完成例行照護').join('、'))+'<br>只處理超過 '+selection.keep_days+' 天的紀錄；以今天預覽為 '+esc(cutoff)+' 之前（不含當日）。</p>'+
 '<p><strong>影響筆數：功能開通前需先核對。目前只儲存設定，自動處理仍為關閉。</strong>不會開始封存或刪除。啟用時會再次顯示實際範圍、筆數並確認。</p>'+
 (selection.method==='delete'?'<p>依目前方案會先封存，保留 30 天供還原，期滿後在下次處理時才永久刪除。永久刪除可能影響歷史統計，且無法再還原。這項功能仍未開通；正式啟用前需再次確認並先完成備份。</p>':'<p>封存的目標是保留長期歷史，並減少日常清單顯示。封存的查閱與同步方式會在功能開通時說明。</p>')+
 '<label class="retention-check"><input type="checkbox" name="retention_ack"> 我了解這是待啟用設定，目前不會處理資料；正式啟用前還需確認'+(selection.method==='delete'?'刪除範圍與備份':'封存範圍')+'。</label><button type="button" class="button wide" data-action="confirmRetentionPlan">確認儲存待啟用設定</button><button type="button" class="button outline wide" data-action="editRetentionPlan">返回修改</button></div>';
 form.querySelector('[data-retention-review]').hidden=true;box.querySelector('h4').focus();
}
function confirmRetentionPlan(){
 const form=document.querySelector('form[data-form=retention]'),pending=form?._retentionPending;
 try{
  form?.querySelector('[data-retention-error]')?.remove();if(!pending)throw Error('請先檢查保留設定');
  if(pending.scope!==retentionScope()||pending.day!==localDate()||JSON.stringify(pending.selection)!==JSON.stringify(retentionSelection(form)))throw Error('日期、帳號或設定已改變，請返回修改後重新核對');
  if(!form.elements.retention_ack?.checked)throw Error('請先勾選說明，再儲存待啟用設定');
  return saveRetentionPlan(form,pending.selection);
 }catch(error){if(form?.isConnected){const feedback=document.createElement('p');feedback.dataset.retentionError='';feedback.className='form-error card-note';feedback.setAttribute('role','alert');feedback.tabIndex=-1;feedback.textContent=error.message;form.querySelector('[data-action=confirmRetentionPlan]')?.before(feedback);feedback.focus()}throw error}
}
/* Cloud completed-record retention (owner approved 2026-11-05), wired to the v29 RPCs already in production.
   Preview shows the real count from the server; enabling needs the v40 consistent backup snapshot so ZIP backups
   keep working once records move to the archive. Runs on confirm and once a day when the app opens. */
const RETENTION_NULL_PET='00000000-0000-0000-0000-000000000000',RETENTION_BATCHES=8;
function retentionZone(){try{return Intl.DateTimeFormat().resolvedOptions().timeZone||'Asia/Taipei'}catch{return 'Asia/Taipei'}}
function retentionOwnsPet(p){return !!p&&meta.mode==='cloud'&&(!p.owner_id||p.owner_id===meta.user?.id)}
async function retentionCloudRead(c,petId){
 const r=await c.from('completed_record_retention').select('*').eq('pet_id',petId);
 if(r.error){if(['42P01','PGRST205'].includes(r.error.code))return {available:false,setting:null};throw Error('保留設定讀取失敗，請稍後再試')}
 return {available:true,setting:(r.data||[])[0]||null};
}
async function retentionSnapshotReady(c){
 const r=await c.rpc('pawdays_backup_snapshot',{p_pet_id:RETENTION_NULL_PET});
 return !(r.error&&['PGRST202','42883'].includes(r.error.code));
}
async function retentionArchiveRows(c,petId,limit=200){
 const r=await c.from('record_archive').select('source_table,id,record_on,row_data,purge_after,restored_at,archived_at').eq('pet_id',petId).is('restored_at',null).order('record_on',{ascending:false}).limit(limit);
 if(r.error)throw Error('封存紀錄讀取失敗，請稍後再試');
 return r.data||[];
}
function retentionArchiveLabel(a){
 const d=a.row_data||{};
 if(a.source_table==='medication_logs'){const m=(meta.state.medications||[]).find(x=>x.id===d.medication_id);return '💊 '+(m?.name||'已吃藥紀錄')+(d.dose_time?' '+String(d.dose_time).slice(0,5):'')}
 return '✅ '+String(d.note||'例行照護').replace(/^例行照護｜/,'').split('\n')[0].slice(0,40);
}
async function retentionCloudModal(){
 const pet=currentPet();
 if(!retentionOwnsPet(pet))return modal('完成紀錄保留設定','<div class="card-note">這是家人共享給你的毛孩。完成紀錄的封存或刪除只有主照顧者可以設定。</div>');
 modal('完成紀錄保留設定','<p class="smallprint" role="status">正在讀取雲端保留設定…</p>');
 const scope=retentionScope();let state,snapshot=false,archive=[];
 try{const c=await getClient();state=await retentionCloudRead(c,pet.id);if(state.available){snapshot=await retentionSnapshotReady(c);archive=await retentionArchiveRows(c,pet.id)}}
 catch(error){if(meta.modal==='完成紀錄保留設定'&&scope===retentionScope())modal('完成紀錄保留設定','<div class="card-note">'+esc(error.message||'雲端讀取失敗')+'</div>');return}
 if(meta.modal!=='完成紀錄保留設定'||scope!==retentionScope())return;
 if(!state.available)return modal('完成紀錄保留設定','<div class="card-note">雲端資料庫尚未提供紀錄保留功能（v29）。所有紀錄都完整保留。</div>');
 const s=state.setting,on=!!s?.enabled,method=on?s.strategy:'off',keep=s?.keep_days||180,kinds=s?.kinds||['medication','care'],days=[30,90,180,365].includes(keep)?String(keep):'custom';
 meta.retentionCloud={scope,setting:s,snapshot,archiveCount:archive.length};
 const status=on?'<strong>自動處理：開啟</strong><p>'+(s.strategy==='delete'?'刪除':'封存')+'超過 '+s.keep_days+' 天的'+esc(kinds.map(k=>k==='medication'?'已吃藥':'已完成例行照護').join('、'))+'紀錄。'+(s.last_run_at?'上次處理：'+esc(new Date(s.last_run_at).toLocaleString('zh-TW'))+'，'+s.last_count+' 筆。':'尚未執行。')+'每天第一次開啟 App 時自動處理。</p>':'<strong>自動處理：關閉</strong><p>所有完成紀錄都保留在日常清單。</p>';
 modal('完成紀錄保留設定','<div class="card-note retention-status" role="status">'+status+'</div><p class="caption">毛孩：'+esc(pet.name)+' · 設定存在雲端，所有登入此帳號的裝置一致。</p>'+
  (archive.length?'<button type="button" class="button outline wide" data-action="retentionArchive">🗄️ 查看封存紀錄（'+(archive.length>=200?'200+':archive.length)+' 筆）· 可還原</button>':'')+
  (snapshot?'':'<div class="card-note" data-retention-snapshot>啟用前需要先開通「一致備份快照」（資料庫 v40，待核准）。開通前可以預覽會影響幾筆，但不能啟用，以免完整備份停止運作。</div>')+
  '<form data-form="retentionCloud" novalidate><input type="hidden" name="scope" value="'+esc(scope)+'"><label class="field" for="retention-method">保留方式</label><select id="retention-method" class="input" name="method" data-retention-choice>'+editOptions([['off','保留全部紀錄（不自動處理）'],['archive','封存較早的完成紀錄'],['delete','刪除較早的完成紀錄（先封存 30 天）']],method)+'</select>'+
  '<fieldset class="retention-options" data-retention-options><legend>處理範圍</legend><label class="field" for="retention-days">只處理多久以前的完成紀錄</label><select id="retention-days" class="input" name="days" data-retention-choice>'+editOptions([['30','超過 30 天'],['90','超過 90 天'],['180','超過 180 天'],['365','超過 365 天'],['custom','自訂天數']],days)+'</select>'+
  '<div data-retention-custom>'+field('保留天數（30～3650 天）','keep_days','number','min="30" max="3650" step="1" inputmode="numeric" data-retention-choice value="'+keep+'" required')+'</div>'+
  '<label class="retention-check"><input type="checkbox" name="kind_medication" data-retention-choice'+(kinds.includes('medication')?' checked':'')+'> 已吃藥紀錄</label><label class="retention-check"><input type="checkbox" name="kind_care" data-retention-choice'+(kinds.includes('care')?' checked':'')+'> 已完成的例行照護（含梳毛）</label>'+
  '<p class="smallprint" data-retention-method-note></p><p class="smallprint">永遠不處理：待辦、仍可按綠色按鈕還原的照護、體重、就醫、觀察、日記、照片與基金。</p></fieldset>'+
  '<div data-retention-confirm aria-live="polite"></div><button type="submit" class="button wide" data-retention-review>檢查設定</button><button type="button" class="button outline wide" data-action="close">取消</button></form>');
 const form=document.querySelector('form[data-form=retentionCloud]');syncRetentionForm(form,true);
 form.closest('.modal')._initial=modalDraftSnapshot(form.closest('.modal'));
}
async function retentionCloudReview(form){
 const selection=retentionSelection(form),pet=currentPet(),st=meta.retentionCloud;
 if(!st||st.scope!==retentionScope())throw Error('帳號或毛孩已切換，請重新開啟保留設定');
 const c=await getClient(),zone=retentionZone();
 if(selection.method==='off'){
  if(!st.setting?.enabled){close();toast('維持保留全部紀錄，沒有變更');return}
  const {error}=await c.rpc('pawdays_save_retention',{p_pet_id:pet.id,p_expected_revision:st.setting.revision,p_enabled:false,p_strategy:'archive',p_days:st.setting.keep_days,p_grace_days:st.setting.purge_grace_days||30,p_kinds:st.setting.kinds,p_zone:st.setting.time_zone||zone,p_fingerprint:null,p_confirmation_id:uuid(),p_ack:false});
  if(error)throw Error(error.code==='40001'?'設定已在其他裝置變更，請重新開啟後再試':'保留設定未能關閉，請稍後再試');
  close();toast('已關閉自動處理；已封存的紀錄仍在封存區，可隨時還原；待刪除的封存已取消刪除','success');return;
 }
 const {data:preview,error}=await c.rpc('pawdays_retention_preview',{p_pet_id:pet.id,p_days:selection.keep_days,p_kinds:selection.kinds,p_zone:zone});
 if(error||!preview)throw Error('無法預覽影響筆數，請稍後再試；沒有處理任何紀錄');
 if(!form.isConnected||st.scope!==retentionScope())return;
 form._retentionPending={selection,preview,zone,confirmation:uuid(),revision:st.setting?.revision||0,scope:st.scope};
 const box=form.querySelector('[data-retention-confirm]'),del=selection.method==='delete';
 box.innerHTML='<div class="card-note retention-review"><h4 tabindex="-1">確認'+(del?'刪除':'封存')+'範圍</h4><p>毛孩：'+esc(pet.name)+'<br>處理 '+esc(preview.cutoff)+' 以前（不含當日）的'+esc(selection.kinds.map(k=>k==='medication'?'已吃藥':'已完成例行照護').join('、'))+'紀錄。</p>'+
  '<p data-retention-count><strong>目前符合：'+Number(preview.count)+' 筆</strong>（已吃藥 '+Number(preview.medication)+'、例行照護 '+Number(preview.care)+'）'+(preview.oldest?'，最早 '+esc(preview.oldest):'')+'。'+(Number(preview.protected)?'另有 '+Number(preview.protected)+' 筆仍可按綠色按鈕還原，會保留。':'')+'</p>'+
  (del?'<p>先封存並保留 30 天可還原，期滿後下次處理時永久刪除，之後無法復原，歷史統計也會少掉這些紀錄。</p>':'<p>封存後日常清單不再顯示，可在「查看封存紀錄」隨時還原。</p>')+
  (st.snapshot?'<label class="retention-check"><input type="checkbox" name="retention_ack"> 我已確認上面的範圍與筆數</label>'+(del?'<label class="retention-check"><input type="checkbox" name="retention_backup"> 我已下載完整備份（帳號與資料安全 › 備份全部資料）</label>':'')+'<button type="button" class="button wide" data-action="retentionCloudConfirm">啟用並立即處理</button>':'<p class="form-error">一致備份快照（v40）尚未開通，現在只能預覽，不能啟用。</p>')+
  '<button type="button" class="button outline wide" data-action="editRetentionPlan">返回修改</button></div>';
 form.querySelector('[data-retention-review]').hidden=true;box.querySelector('h4').focus();
}
async function retentionRun(c,petId,revision){
 let archived=0,purged=0,more=true,batches=0;
 while(more&&batches<RETENTION_BATCHES){
  const {data,error}=await c.rpc('pawdays_run_retention',{p_pet_id:petId,p_expected_revision:revision,p_run_id:uuid()});
  if(error)throw Error(error.code==='40001'?'保留設定已變更，這次沒有處理':'自動處理沒有完成，已處理的紀錄都在封存區');
  archived+=Number(data?.archived||0);purged+=Number(data?.purged||0);more=data?.has_more===true;batches++;
 }
 return {archived,purged,more};
}
async function retentionCloudConfirm(){
 const form=document.querySelector('form[data-form=retentionCloud]'),pending=form?._retentionPending,pet=currentPet();
 if(!pending)throw Error('請先檢查保留設定');
 if(pending.scope!==retentionScope()||JSON.stringify(pending.selection)!==JSON.stringify(retentionSelection(form)))throw Error('帳號、毛孩或設定已改變，請返回修改後重新預覽');
 if(!meta.retentionCloud?.snapshot)throw Error('一致備份快照尚未開通，不能啟用');
 if(!form.elements.retention_ack?.checked)throw Error('請先勾選確認範圍與筆數');
 if(pending.selection.method==='delete'&&!form.elements.retention_backup?.checked)throw Error('選擇刪除前，請先下載完整備份並勾選');
 if(meta.busy)throw Error('目前有其他資料操作進行中，請稍後再試');
 const c=await getClient(),sel=pending.selection;
 const {data:saved,error}=await c.rpc('pawdays_save_retention',{p_pet_id:pet.id,p_expected_revision:pending.revision,p_enabled:true,p_strategy:sel.method,p_days:sel.keep_days,p_grace_days:30,p_kinds:sel.kinds,p_zone:pending.zone,p_fingerprint:pending.preview.fingerprint,p_confirmation_id:pending.confirmation,p_ack:true});
 if(error)throw Error(error.code==='40001'?'預覽之後紀錄或設定有變動，請返回修改並重新預覽；沒有處理任何紀錄':'保留設定未能啟用，沒有處理任何紀錄');
 let result={archived:0,purged:0,more:false};
 try{result=await retentionRun(c,pet.id,saved.revision)}catch(e){close();toast('已啟用，但第一次處理沒有完成：'+e.message+'；明天開啟 App 時會再試','warning');return}
 try{localStorage.setItem('pawdays-retention-ran:'+meta.user.id,localDate())}catch{}
 close();toast('已啟用並封存 '+result.archived+' 筆'+(result.more?'，其餘會在下次開啟時繼續':'')+'；可在保留設定查看或還原','success');
 if(result.archived)try{await loadCloud()}catch{}
}
async function retentionAutoRun(){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready'||!meta.user||navigator.onLine===false)return;
 const uid=meta.user.id,key='pawdays-retention-ran:'+uid,today=localDate();
 try{if(localStorage.getItem(key)===today)return;localStorage.setItem(key,today)}catch{return}
 let total=0;
 try{
  const c=await getClient(),r=await c.from('completed_record_retention').select('pet_id,revision,last_run_at').eq('enabled',true);
  if(r.error||meta.user?.id!==uid)return;
  for(const s of r.data||[]){
   if(!meta.state.pets.some(p=>p.id===s.pet_id&&retentionOwnsPet(p)))continue;
   if(s.last_run_at&&localDate(new Date(s.last_run_at))===today)continue;
   try{total+=(await retentionRun(c,s.pet_id,s.revision)).archived}catch{}
   if(meta.user?.id!==uid)return;
  }
 }catch{return}
 if(total){meta.retentionAutoArchived=total;try{await loadCloud()}catch{}toast('已依保留設定封存 '+total+' 筆較早的完成紀錄')}
}
async function retentionArchiveSheet(limit=50){
 const pet=currentPet();if(!retentionOwnsPet(pet))throw Error('只有主照顧者可以查看封存紀錄');
 const c=await getClient(),rows=await retentionArchiveRows(c,pet.id,Math.min(limit,200));
 meta.retentionArchiveRows=rows;meta.retentionArchiveLimit=limit;
 return modal('封存紀錄','<p class="smallprint">毛孩：'+esc(pet.name)+' · 由新到舊。勾選後按「還原」，紀錄會回到日常清單。</p>'+(rows.length?'<form data-form="retentionRestore"><div class="retention-archive-list">'+rows.map(a=>'<label class="retention-check"><input type="checkbox" name="item" value="'+esc(a.source_table+':'+a.id)+'"> <span>'+esc(mdText(a.record_on))+' · '+esc(retentionArchiveLabel(a))+(a.purge_after?' <small class="form-error">'+esc(String(a.purge_after).slice(0,10))+' 後刪除</small>':'')+'</span></label>').join('')+'</div>'+(rows.length>=limit&&limit<200?'<button type="button" class="button outline wide" data-action="retentionArchiveMore">顯示更多</button>':'')+'<button type="submit" class="button wide">還原選取的紀錄</button></form>':'<div class="card-note">目前沒有封存紀錄。</div>')+'<button type="button" class="button outline wide" data-action="retentionSettings">返回保留設定</button>');
}
async function retentionRestore(form){
 const pet=currentPet(),items=[...form.querySelectorAll('input[name=item]:checked')].map(n=>{const [table,id]=n.value.split(':');return {table,id}});
 if(!items.length)throw Error('請先勾選要還原的紀錄');if(items.length>250)throw Error('一次最多還原 250 筆');
 if(!retentionOwnsPet(pet))throw Error('只有主照顧者可以還原');
 const c=await getClient(),{data,error}=await c.rpc('pawdays_restore_archived',{p_pet_id:pet.id,p_items:items});
 if(error)throw Error('還原沒有完成，封存資料保持不變；請稍後再試');
 const list=data?.items||[],ok=list.filter(x=>x.status==='restored'||x.status==='already_restored').length,conflict=list.filter(x=>x.status==='conflict').length;
 try{await loadCloud()}catch{}
 await retentionArchiveSheet(meta.retentionArchiveLimit||50);
 toast('已還原 '+ok+' 筆'+(conflict?'；'+conflict+' 筆因同時段已有新紀錄或藥物已刪除而保留在封存區':''),conflict?'warning':'success');
}
function row(emoji,title,subtitle,right=''){return `<div class="entry"><div class="entry-emoji">${emoji}</div><div class="entry-text"><strong>${esc(title)}</strong><small>${esc(subtitle)}</small></div>${right?`<div class="entry-end">${right}</div>`:''}</div>`}
function validRecordDate(date){const stamp=typeof date==='string'?Date.parse(date+'T00:00:00Z'):NaN;return /^\d{4}-\d{2}-\d{2}$/.test(date)&&date<=localDate()&&Number.isFinite(stamp)&&new Date(stamp).toISOString().slice(0,10)===date}
function editOptions(choices,current){return choices.map(([value,label])=>'<option value="'+esc(value)+'"'+(value===current?' selected':'')+'>'+esc(label)+'</option>').join('')}
function editButton(action,id){return `<button class="mini-button" data-action="${esc(action)}" data-id="${esc(id)}" aria-label="編輯紀錄">編輯</button>`}
// Claude 2026-11-05 (ported from PR #20): user-initiated deletion of health, fund and activity rows, two-tap confirm like diaryDelete.
const RECORD_DELETE_TABLES={health_records:['健康紀錄','health record'],fund_transactions:['基金紀錄','fund record'],walk_sessions:['活動紀錄','activity record']};
function recordDeleteButton(table,id,wide=false){return `<button type="button" class="${wide?'button outline wide':'mini-button'} record-delete" data-action="recordDelete" data-table="${esc(table)}" data-id="${esc(id)}" aria-label="${esc(uiCopy('刪除這筆'+RECORD_DELETE_TABLES[table][0],'Delete this '+RECORD_DELETE_TABLES[table][1]))}">${esc(uiCopy(wide?'刪除這筆紀錄':'刪除',wide?'Delete this record':'Delete'))}</button>`}
function recordDeleteBlocked(table,r){
 if(table==='health_records'&&((meta.state.care_routines||[]).some(c=>c.completion_log?.entries?.some(e=>e.record?.id===r.id))||meta.routineUndo?.recordId===r.id))return uiCopy('這筆是例行照護的完成紀錄，請到「例行照護」撤回完成，不要直接刪除','This is a routine care completion; undo it from Routine care instead');
 if(table==='health_records'&&meta.quickWeightUndo?.row?.id===r.id)return uiCopy('這筆體重剛新增，請先用畫面上的「復原」，或稍後再刪除','This weight was just added; use Undo on screen or delete it later');
 if(table==='walk_sessions'&&(meta.walkSaveAttempt?.id===r.id||meta.walkScope?.id===r.id))return uiCopy('這筆活動仍在保存中，請完成後再刪除','This activity is still being saved; try again after it finishes');
 return '';
}
function moneyBalance(){return owned('fund_transactions').reduce((s,r)=>s+(r.kind==='deposit'?Number(r.amount_minor):-Number(r.amount_minor)),0)}
function petJoinedLabel(p){const label=p.profile_details?.joined_label;return !label||label==='到家日'?'收編日':label}
/* Home banner for a living pet's birthday / joined day: today, or a gentle countdown within 3 days. */
function celebrationBanner(p,today=localDate()){
 if(!p||isMemorialPet(p))return '';
 const items=[['birthday','生日',p.birthday,'🎂'],['joined',petJoinedLabel(p),p.joined_on,'🏡']].map(([kind,label,date,emoji])=>{const n=nextAnniversary(date,today);if(!n||n.days>3)return null;
  const years=Number(n.date.slice(0,4))-Number(String(date).slice(0,4));if(kind==='joined'&&years<1)return null;
  return {kind,days:n.days,text:n.days===0?emoji+' 今天是'+esc(p.name)+'的'+esc(label)+(years>0?'（'+(kind==='birthday'?years+' 歲':'第 '+years+' 年')+'）':'')+'！':emoji+' 再 '+n.days+' 天就是'+esc(p.name)+'的'+esc(label)}}).filter(Boolean).sort((a,b)=>a.days-b.days);
 return items.length?'<p class="card-note celebration-banner" role="status" style="margin:0 18px 16px">'+items.map(i=>i.text).join('<br>')+'</p>':'';
}
function petIntro(){const p=currentPet();if(!p)return `<div class="empty">🐾 從建立第一隻毛孩開始吧。<button class="button" data-action="addPet">＋ 建立毛孩檔案</button></div>`;const d=p.profile_details||{},end=d.stopped_on||localDate(),days=Math.max(1,dayNumber(end)-dayNumber(p.joined_on)+1);return '<section class="pet-overview"><div class="hero" style="--pet-accent:'+esc(d.color||'#416b54')+'"><button type="button" class="avatar avatar-button" data-action="avatarMenu" aria-label="更換 '+esc(p.name)+' 的大頭照">'+petFace(p)+'<span class="avatar-edit">📷</span></button><div><h2>'+esc(p.name)+'</h2><p>'+esc([p.breed|| (p.species==='cat'?'貓咪':'狗狗'),petAgeText(p),p.sex==='male'?'男孩':p.sex==='female'?'女孩':'性別未填'].filter(Boolean).join(' · '))+'</p><button class="mini-button" data-action="petProfile" data-id="'+esc(p.id)+'">編輯毛孩資料</button>'+(d.stopped_on?'':' <button class="mini-button" data-action="emergencySheet">🆘 緊急／走失</button>')+'</div></div><div class="pet-date-grid"><div><small>生日</small><strong>'+esc(p.birthday||'尚未填寫')+'</strong></div><div><small>'+esc(petJoinedLabel(p))+'</small><strong>'+esc(p.joined_on)+'</strong></div><div><small>我們相伴</small><strong>'+days.toLocaleString('zh-TW')+' 天</strong></div><div><small>'+ (d.stopped_on?'奔向彩虹的日子':'年齡')+'</small><strong>'+esc(d.stopped_on||petAgeText(p)||'生日未知')+'</strong></div></div>'+(d.stopped_on?'':celebrationBanner(p))+(d.stopped_on?'<p class="rainbow-memorial">🌈在彩虹橋🍀悠遊 '+Math.max(0,dayNumber(localDate())-dayNumber(d.stopped_on)).toLocaleString('zh-TW')+' 天</p>':'')+'</section>'}
// petEdit uses application validation: WebKit marks a cleared optional date invalid.
function profileExtraFields(p){if(meta.mode==='cloud'&&!meta.profileSchema)return '';const d=p.profile_details||{};return '<fieldset class="profile-group"><legend>個人化與備忘</legend>'+'<input type="hidden" name="profile_color" value="'+esc(d.color||'#416b54')+'"><label class="field">識別色</label><button type="button" class="profile-color-button input" data-action="editProfileColor"><span class="profile-color-swatch" style="background:'+esc(d.color||'#416b54')+'" aria-hidden="true"></span><span data-profile-color-text>'+esc(d.color||'#416b54')+'</span><span>選擇顏色 ›</span></button>'+'<label class="field" for="profile-memo">毛孩備忘錄</label><textarea id="profile-memo" class="input" name="profile_memo" maxlength="2000">'+esc(d.memo||'')+'</textarea>'+field('奔向彩虹的日子（可留空）','stopped_on','date','value="'+esc(d.stopped_on||'')+'"')+emergencyFields(d.emergency)+'<button type="button" class="mini-button" data-action="clearRainbowDate">清除彩虹日期</button><p class="smallprint">設定後，年齡與相伴天數留在那一天，首頁會顯示在彩虹橋畔悠遊的天數，並切換成「紀念模式」：首頁改為回憶，不再顯示今日提醒與快速記錄，也不開始新的計時。所有紀錄都保留；用藥與例行照護請另外結束，iPhone 行事曆中的提醒需自行刪除。清除日期即恢復一般模式。</p></fieldset>'}
function petJoinedDateField(p){
 const editable=meta.mode==='guest'||meta.profileSchema;
 return '<div class="profile-date-heading"><label class="field" for="field-joined_on" data-joined-date-label>'+esc(petJoinedLabel(p))+'</label>'+(editable?'<button type="button" class="mini-button" data-action="editJoinedLabel" aria-label="編輯收編日名稱">✎</button>':'')+'</div>'+(editable?'<input type="hidden" name="joined_label" value="'+esc(petJoinedLabel(p))+'">':'')+'<input class="input" id="field-joined_on" name="joined_on" type="date" value="'+esc(p.joined_on)+'" min="'+DATE_MIN+'" max="'+localDate()+'" required>';
}
function closeProfileEditor(){const dialog=document.querySelector('dialog[data-profile-editor]');if(!dialog)return;const focus=dialog._returnFocus;dialog.close();dialog.remove();if(focus?.isConnected)focus.focus()}
function openProfileEditor(kind){
 const form=document.querySelector('form[data-form=petEdit]');if(!form||!['color','label'].includes(kind))throw Error('請重新開啟毛孩資料');
 const target=form.elements[kind==='color'?'profile_color':'joined_label'];if(!target)throw Error('目前無法編輯此欄位');
 closeProfileEditor();const dialog=document.createElement('dialog');dialog.className='profile-editor-dialog';dialog.dataset.profileEditor=kind;dialog._form=form;dialog._returnFocus=document.activeElement;dialog._context={mode:meta.mode,owner:meta.user?.id||null,petId:form.elements.petId.value,activePetId:currentPet()?.id};
 dialog.setAttribute('aria-labelledby','profile-editor-title');
 const color=/^#[0-9a-f]{6}$/i.test(target.value)?target.value:'#416b54',palette=['#416b54','#a855aa','#ca6900','#edb95f','#684832','#252525','#ffffff','#8da7c4'];
 dialog.innerHTML='<div class="modal-top"><h3 id="profile-editor-title">'+(kind==='color'?'選擇識別色':'編輯收編日名稱')+'</h3><button type="button" class="close" data-action="cancelProfileEditor" aria-label="取消編輯">✕</button></div>'+(kind==='label'?'<label class="field" for="profile-label-draft">日期名稱</label><input class="input" id="profile-label-draft" maxlength="20" value="'+esc(target.value)+'" placeholder="例如：收編日、相遇日">':'<div class="profile-color-preview" data-color-preview style="background:'+color+'"></div><div class="profile-color-palette">'+palette.map(c=>'<button type="button" data-action="profileColorPreset" data-id="'+c+'" aria-label="選擇 '+c+'" style="background:'+c+'"></button>').join('')+'</div><label class="field" for="profile-color-hex">色碼（# 加六位英數字）</label><input class="input" id="profile-color-hex" value="'+color+'" maxlength="7" autocapitalize="off" spellcheck="false">'+['紅','綠','藍'].map((label,i)=>'<label class="profile-rgb-label" for="profile-rgb-'+i+'">'+label+' <output data-rgb-value="'+i+'">'+parseInt(color.slice(1+i*2,3+i*2),16)+'</output></label><input class="profile-rgb" id="profile-rgb-'+i+'" data-profile-rgb="'+i+'" type="range" min="0" max="255" value="'+parseInt(color.slice(1+i*2,3+i*2),16)+'">').join(''))+'<p class="smallprint">套用後請按「儲存修改」，才會保存到毛孩資料。</p><p data-profile-editor-error class="smallprint" role="status"></p><div class="two-buttons"><button type="button" class="button secondary" data-action="cancelProfileEditor">取消</button><button type="button" class="button" data-action="applyProfileEditor">'+(kind==='color'?'套用顏色':'套用名稱')+'</button></div>';
 $('overlay').append(dialog);dialog.addEventListener('cancel',event=>{event.preventDefault();closeProfileEditor()});dialog.showModal();dialog.querySelector(kind==='label'?'input':'[data-action=applyProfileEditor]').focus();
}
function syncProfileColor(color){const dialog=document.querySelector('dialog[data-profile-editor=color]');if(!dialog||!/^#[0-9a-f]{6}$/i.test(color))return;dialog.querySelector('#profile-color-hex').value=color.toLowerCase();dialog.querySelector('[data-color-preview]').style.background=color;dialog.querySelectorAll('[data-profile-rgb]').forEach((input,i)=>{input.value=parseInt(color.slice(1+i*2,3+i*2),16);dialog.querySelector('[data-rgb-value="'+i+'"]').value=input.value})}
function applyProfileEditor(){
 const dialog=document.querySelector('dialog[data-profile-editor]'),form=dialog?._form,c=dialog?._context;
 if(!form?.isConnected||!c||meta.mode!==c.mode||(meta.user?.id||null)!==c.owner||currentPet()?.id!==c.activePetId||form.elements.petId.value!==c.petId||!meta.state.pets.some(p=>p.id===c.petId)){closeProfileEditor();throw Error('帳號或毛孩已切換，請重新編輯')}
 const color=dialog.dataset.profileEditor==='color',value=dialog.querySelector(color?'#profile-color-hex':'#profile-label-draft').value.trim();
 if(color?!/^#[0-9a-f]{6}$/i.test(value):!value||value.length>20){dialog.querySelector('[data-profile-editor-error]').textContent=color?'請輸入有效色碼，例如 #CA6900':'請輸入 1 至 20 字的日期名稱';return}
 if(color){form.elements.profile_color.value=value.toLowerCase();form.querySelector('.profile-color-swatch').style.background=value;form.querySelector('[data-profile-color-text]').textContent=value.toLowerCase()}
 else{form.elements.joined_label.value=value;form.querySelector('[data-joined-date-label]').textContent=value}
 closeProfileEditor();toast('已套用到表單，請儲存修改');
}
function validateAgeEstimate(a,stop=''){
 if(a==null)return null;if(!Number.isInteger(a.months)||a.months<0||a.months>1200||!['year','month'].includes(a.precision)||!validRecordDate(a.as_of)||stop&&a.as_of>stop||a.precision==='year'&&a.months%12)throw Error('請核對約略年齡、估計日期與精度');return a;
}
function ageEstimateFields(p={}){
 if(meta.mode==='cloud'&&!meta.profileSchema)return '';const a=p.profile_details?.age_estimate;
 return '<details class="batch-more"'+(a&&!p.birthday?' open':'')+'><summary>不知道生日？填約略年齡（可略過）</summary><p class="caption">不會推算或建立假的生日；有精確生日時優先使用生日。</p><div class="time-row two"><div>'+field('估計幾歲','estimated_years','number','min="0" max="100" step="1" inputmode="numeric" value="'+(a?Math.floor(a.months/12):'')+'"')+'</div><div>'+field('另外幾個月（可略過）','estimated_months','number','min="0" max="11" step="1" inputmode="numeric" value="'+(a?.precision==='month'?a.months%12:'')+'"')+'</div></div><label class="field">估計精度</label><select class="input" name="age_precision">'+editOptions([['year','只確定大約幾歲'],['month','可估計到月份']],a?.precision||'year')+'</select>'+field('這是哪一天估計的','estimated_on','date','max="'+localDate()+'" value="'+esc(a?.as_of||p.profile_details?.stopped_on||localDate())+'"')+'</details>';
}
/* Emergency info (batch 8): microchip, usual clinic and an emergency contact, kept in profile_details.emergency.
   Optional; shown on the emergency card and lost-pet poster. Phone numbers are only what the owner typed. */
const EMERGENCY_FIELDS=[['chip','晶片號碼',30,/^[0-9A-Za-z-]*$/],['clinic','常去的動物醫院',60,null],['clinic_phone','醫院電話',30,/^[0-9+()#\-\s]*$/],['contact_name','緊急聯絡人',40,null],['contact_phone','聯絡人電話',30,/^[0-9+()#\-\s]*$/]];
function validateEmergency(e){
 if(e==null)return null;if(typeof e!=='object'||Array.isArray(e))throw Error('緊急資訊格式不正確');
 const out={};for(const [key,label,max,re] of EMERGENCY_FIELDS){const v=e[key]==null?'':String(e[key]).trim();if(v.length>max||re&&!re.test(v))throw Error(label+'格式不正確（最多 '+max+' 字'+(re?'，只能包含數字與符號':'')+'）');if(v)out[key]=v}
 return Object.keys(out).length?out:null;
}
function emergencyFields(e={}){e=e||{};return '<details class="profile-group"'+(Object.keys(e).length?' open':'')+'><summary>🆘 緊急資訊（選填）</summary><p class="caption">會顯示在「緊急資訊卡」與「走失協尋海報」。電話只保存你填的內容'+(meta.mode==='cloud'?'，家人共享時共享成員也看得到':'')+'。</p>'+EMERGENCY_FIELDS.map(([key,label,max,re])=>field(label,'em_'+key,re&&key!=='chip'?'tel':'text','maxlength="'+max+'" value="'+esc(e[key]||'')+'"'+(key==='chip'?' inputmode="text" autocapitalize="characters"':''))).join('')+'</details>'}
function parseProfileExtra(v){
 const hasProfile=Object.hasOwn(v,'profile_memo'),hasAge=Object.hasOwn(v,'estimated_years');if(!hasProfile&&!hasAge)return {};
 const existing=meta.state.pets.find(p=>p.id===v.petId)?.profile_details||{},color=String(v.profile_color||existing.color||'#416b54'),label=String(v.joined_label||existing.joined_label||'收編日').trim(),memo=String(v.profile_memo??existing.memo??'').trim(),stop=String(v.stopped_on??existing.stopped_on??'');
 if(!/^#[0-9a-f]{6}$/i.test(color)||!label||label.length>20||memo.length>2000||stop&&(!validRecordDate(stop)||stop<v.joined_on||v.birthday&&stop<v.birthday))throw Error('請核對識別色、備忘與彩虹日期');
 let age=existing.age_estimate||null;if(hasAge){const y=String(v.estimated_years||''),m=String(v.estimated_months||'');if(y||m){if(y&&!/^\d{1,3}$/.test(y)||m&&!/^\d{1,2}$/.test(m)||Number(m)>11)throw Error('約略年齡請填整數，月份為 0 至 11');age=validateAgeEstimate({months:Number(y||0)*12+Number(m||0),precision:v.age_precision,as_of:v.estimated_on},stop)}else age=null}
 if(!hasProfile)return age?{profile_details:{...existing,age_estimate:age}}:{};
 const emergency=Object.hasOwn(v,'em_chip')?validateEmergency(Object.fromEntries(EMERGENCY_FIELDS.map(([k])=>[k,v['em_'+k]]))):existing.emergency??null;
 return {profile_details:{...existing,color,joined_label:label,memo,stopped_on:stop||null,age_estimate:age,emergency}};
}
/* ---------- Daily observations (PD-04-04, PD-05-01..08) ---------- */
const OBSERVATIONS={
 appetite:{label:'食慾',emoji:'🍽️',choices:[['finished','吃完'],['left','剩一些'],['refused','沒吃'],['unobserved','未觀察'],['unknown','不確定']],unit:'g'},
 water:{label:'喝水',emoji:'💧',choices:[['usual','和平常差不多'],['less','比平常少'],['more','比平常多'],['none','沒有喝'],['unobserved','未觀察'],['unknown','不確定']],unit:'mL'},
 stool:{label:'便便',emoji:'💩',choices:[['formed','成形'],['soft','偏軟'],['liquid','水狀'],['hard','偏硬'],['none','沒有排便'],['unobserved','未觀察'],['unknown','不確定']],count:true},
 urine:{label:'尿尿',emoji:'🐾',choices:[['usual','和平常差不多'],['less','比平常少'],['more','比平常多'],['none','沒有排尿'],['unobserved','未觀察'],['unknown','不確定']],count:true},
 vomit:{label:'嘔吐',emoji:'🧻',choices:[['happened','有嘔吐'],['none','沒有嘔吐'],['unobserved','未觀察'],['unknown','不確定']],count:true},
 energy:{label:'精神',emoji:'💛',choices:[['usual','和平常差不多'],['lively','有活力'],['tired','比較疲倦'],['unobserved','未觀察'],['unknown','不確定']]}
};
const OBS_COLUMNS=['id','pet_id','owner_id','recorded_by','kind','status','occurred_at','occurred_on','utc_offset_minutes','amount','unit','event_count','food_type','note','revision','created_at','updated_at'];
const OBS_CONTENT=['kind','status','occurred_at','occurred_on','utc_offset_minutes','amount','unit','event_count','food_type','note'];
function observationsReady(){return meta.mode==='guest'||meta.observationSchema===true}
function observationRows(kind='',pet=currentPet(),date=''){
 return pet?(meta.state.health_observations||[]).filter(r=>r.pet_id===pet.id&&Object.hasOwn(OBSERVATIONS,r.kind)&&(!kind||r.kind===kind)&&(!date||r.occurred_on===date))
  .slice().sort((a,b)=>Date.parse(b.occurred_at)-Date.parse(a.occurred_at)||String(b.created_at||'').localeCompare(String(a.created_at||''))||String(b.id).localeCompare(String(a.id))):[];
}
const OBS_GROUPS={diet:{label:'飲食紀錄',emoji:'🥣',kinds:['appetite','water']},elimination:{label:'黃金與泉水',emoji:'💩💧',kinds:['stool','urine']},vomit:{label:'嘔吐｜異常',emoji:'⚠️',kinds:['vomit','energy']}};
const OBS_ATTRIBUTES={vomit:[['vomit_appearance','嘔吐外觀',['吐毛球／毛髮','吐黃水','白色泡沫','未消化飼料','可見異物','其他','不確定']]],stool:[['stool_color','糞便外觀',['棕色','偏黑','偏紅／可見血色','其他','不確定']],['place','排泄地點',['貓砂盆','尿墊','戶外','其他','不確定']]],urine:[['urine_appearance','尿液外觀',['淡黃色','深黃色','偏紅／可見血色','其他','不確定']],['place','排泄地點',['貓砂盆','尿墊','戶外','其他','不確定']]]};
// Controlled human-readable note headers preserve compatibility with existing cloud and ZIP records.
function observationAttributes(r){const attrs={},lines=String(r.note||'').split('\n');while(lines.length){const line=lines[0],spec=(OBS_ATTRIBUTES[r.kind]||[]).find(([,label,values])=>values.some(v=>line===label+'：'+v));if(!spec)break;attrs[spec[0]]=line.slice(spec[1].length+1);lines.shift()}return {attrs,note:lines.join('\n')}}
function observationAttributeFields(kind,r={}){const {attrs}=observationAttributes({...r,kind});return (OBS_ATTRIBUTES[kind]||[]).map(([key,label,values])=>'<label class="field" for="obs-'+key+'">'+label+'（可略過）</label><select class="input" id="obs-'+key+'" name="'+key+'" data-observation-attribute>'+editOptions([['','未分類'],...values.map(v=>[v,v])],attrs[key]||'')+'</select>').join('')}
function groupedObservationMenu(group){const spec=OBS_GROUPS[group];if(!spec)throw Error('觀察分類無效');const hidden=trackerPrefs().hidden;if(OBS_BATCH_ROWS[group])return observationBatchForm(group);return modal(spec.label,'<p class="smallprint">選擇這次要記錄的項目，下一步再填狀態、份量或次數。</p><div class="observation-menu '+group+'">'+(group==='diet'?(!hidden.includes('water')?'<button class="button outline wide" data-action="observation" data-id="water">💧 喝水</button>':'')+(!hidden.includes('appetite')?['乾糧','罐頭','零食'].map(food=>'<button class="button outline wide" data-action="foodObservation" data-id="'+food+'">🥣 '+food+'</button>').join('')+'<button class="button outline wide" data-action="observation" data-id="appetite">🍽️ 食慾／自訂食物</button>':''):spec.kinds.filter(k=>!hidden.includes(k)).map(k=>'<button class="button outline wide" data-action="observation" data-id="'+k+'">'+OBSERVATIONS[k].emoji+' '+(k==='stool'?'黃金（便便）':'泉水（尿尿）')+'</button>').join(''))+'</div>')}
/* One-sheet batch recording: pick several items (e.g. water + dry food + wet food), save once. */
const OBS_BATCH_ROWS={
 diet:[{key:'water',kind:'water',label:'💧 喝水'},{key:'dry',kind:'appetite',label:'🥣 乾糧',food:'乾糧'},{key:'wet',kind:'appetite',label:'🥫 罐頭',food:'罐頭'},{key:'snack',kind:'appetite',label:'🍪 零食',food:'零食'},{key:'other',kind:'appetite',label:'🍽️ 其他食物',custom:true}],
 elimination:[{key:'stool',kind:'stool',label:'💩 便便'},{key:'urine',kind:'urine',label:'💧 尿尿'}],
 vomit:[{key:'vomit',kind:'vomit',label:'🤮 嘔吐'},{key:'energy',kind:'energy',label:'💛 精神'}]
};
function observationBatchRows(group){const hidden=trackerPrefs().hidden;return (OBS_BATCH_ROWS[group]||[]).filter(r=>!hidden.includes(r.kind))}
function observationBatchForm(group){
 if(!observationsReady())throw Error('雲端資料庫版本較舊，暫時無法記錄日常觀察；請按「立即重新讀取雲端紀錄」後再試');
 const pet=currentPet(),spec=OBS_GROUPS[group],rows=observationBatchRows(group);if(!pet||!spec)throw Error('找不到目前毛孩');
 if(!rows.length)throw Error('這組卡片的項目都已隱藏，可在「管理卡片」重新顯示');
 const now=new Date(),time=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');
 const rowHtml=r=>{const s=OBSERVATIONS[r.kind],choices=s.choices.filter(([v])=>!['unobserved','unknown'].includes(v));
  return '<fieldset class="batch-row" data-batch-row="'+r.key+'"><legend>'+esc(r.label)+'</legend>'+
  (r.custom?'<input class="input batch-food" name="food_'+r.key+'" maxlength="80" placeholder="食物名稱（可略過），例如 鮮食" aria-label="其他食物名稱（可略過）">':'')+
  '<div class="batch-chips">'+choices.map(([v,l])=>'<label><input type="radio" name="st_'+r.key+'" value="'+v+'" data-batch-chip><span>'+esc(l.replace('和平常差不多','正常').replace('比平常',''))+'</span></label>').join('')+'</div>'+
  '<details class="batch-more"><summary>'+[s.unit?'份量':'',s.count?'次數':'',(OBS_ATTRIBUTES[r.kind]||[]).length?'外觀':'','備註'].filter(Boolean).join('、')+'（可略過）</summary>'+
  (s.unit?field((r.kind==='water'?'喝水量':'吃下的份量')+' '+s.unit,'amt_'+r.key,'number','inputmode="decimal" min="0.01" max="999999.99" step="0.01"'):'')+
  (s.count?field('次數','cnt_'+r.key,'number','inputmode="numeric" min="1" max="100" step="1"'):'')+
  (OBS_ATTRIBUTES[r.kind]||[]).map(([key,label,values])=>'<label class="field">'+label+'</label><select class="input" name="'+key+'_'+r.key+'">'+editOptions([['','未分類'],...values.map(v=>[v,v])],'')+'</select>').join('')+
  (r.kind==='appetite'?field('品牌（可略過）','brand_'+r.key,'text','maxlength="80"'):'')+
  '<label class="field">備註</label><input class="input" name="note_'+r.key+'" maxlength="500"></details></fieldset>'};
 modal(spec.label,'<form class="observation-form batch-form '+group+'" data-form="observationBatch">'+
  '<p class="smallprint">'+esc(pet.name)+' · 每一項點一個狀態，可一次記好幾項，最後按一次儲存。沒點的項目不會記錄。</p>'+
  '<div class="time-row two"><div>'+field('日期','occurred_on','date','required value="'+localDate(now)+'"')+'</div><div>'+field('時間','event_time','time','required value="'+time+'"')+'</div></div>'+
  rows.map(rowHtml).join('')+
  '<button type="button" class="button secondary wide" data-action="observationBatchRepeat">帶入上次狀態</button>'+
  '<p class="smallprint observation-feedback" data-observation-feedback role="status" aria-live="polite"></p>'+
  '<p class="smallprint batch-detail-links">需要「未觀察／不確定」或單項詳細欄位：'+[...new Set(rows.map(r=>r.kind))].map(k=>'<button type="button" class="mini-button" data-action="observation" data-id="'+k+'">'+OBSERVATIONS[k].emoji+' '+OBSERVATIONS[k].label+'</button>').join(' ')+'</p><div class="sheet-savebar batch-savebar"><button type="button" class="button wide" data-batch-submit data-action="observationBatchSave">儲存（尚未選擇）</button></div></form>');
 const form=document.querySelector('form[data-form=observationBatch]');
 form._batch={mode:meta.mode,owner:meta.user?.id||null,petId:pet.id,group,ids:Object.fromEntries(rows.map(r=>[r.key,uuid()])),saved:{},chips:{}};
 syncObservationBatch(form);
}
function syncObservationBatch(form){
 const b=form?._batch;if(!b)return;const picked=observationBatchRows(b.group).filter(r=>form.elements['st_'+r.key]?.value&&!b.saved[r.key]);
 for(const r of observationBatchRows(b.group)){const st=form.elements['st_'+r.key]?.value||'',zero=['none','refused'].includes(st);
  const amt=form.elements['amt_'+r.key];if(amt){amt.disabled=zero||Boolean(b.saved[r.key]);if(amt.disabled)amt.value=''}
  const cnt=form.elements['cnt_'+r.key];if(cnt){cnt.disabled=st==='none'||Boolean(b.saved[r.key]);if(st==='none')cnt.value=''}
  form.querySelector('[data-batch-row="'+r.key+'"]')?.classList.toggle('picked',Boolean(st));
 }
 const btn=form.querySelector('[data-batch-submit]');if(btn)btn.textContent=picked.length?'儲存 '+picked.length+' 項：'+picked.map(r=>r.label.replace(/^\S+\s/,'')).join('、'):'儲存（尚未選擇）';
}
function parseObservationBatch(form){
 const b=form._batch,v=Object.fromEntries(new FormData(form)),date=v.occurred_on,time=v.event_time;
 if(!validDate(date)||!TIME_RE.test(time||''))throw Error('請填寫有效日期與時間');
 const d=new Date(date+'T'+time+':00');
 if(localDate(d)!==date)throw Error('這個時間因時區調整而不存在，請核對時間');
 if(d.getTime()>Date.now())throw Error('不可記錄未來時間');
 const out=[];
 for(const r of observationBatchRows(b.group)){
  const status=v['st_'+r.key];if(!status||b.saved[r.key])continue;
  const s=OBSERVATIONS[r.kind],amount=String(v['amt_'+r.key]||'').trim(),count=String(v['cnt_'+r.key]||'').trim();
  if(amount&&!/^\d+(?:\.\d{1,2})?$/.test(amount)||count&&!/^\d+$/.test(count))throw Error(r.label+'：份量最多兩位小數，次數需為整數');
  const food=r.custom?(String(v['food_'+r.key]||'').trim()||'其他食物'):(r.food||'');
  const headers=(OBS_ATTRIBUTES[r.kind]||[]).map(([key,label,values])=>{const x=v[key+'_'+r.key]||'';if(x&&!values.includes(x))throw Error('分類選項不正確');return x?label+'：'+x:''}).filter(Boolean);
  const brand=r.kind==='appetite'?String(v['brand_'+r.key]||'').trim():'';
  if(brand&&(brand.length>80||/[\r\n\u0000-\u001f]/u.test(brand)))throw Error('品牌名稱不正確');
  const note=[...(brand?['品牌：'+brand]:[]),...headers,String(v['note_'+r.key]||'').trim()].filter(Boolean).join('\n');
  const zero=['none','refused'].includes(status);
  out.push({key:r.key,label:r.label.replace(/^\S+\s/,''),values:validateObservation({kind:r.kind,status,occurred_at:d.toISOString(),occurred_on:date,utc_offset_minutes:-d.getTimezoneOffset(),
   amount:amount&&!zero?Number(amount):null,unit:amount&&!zero?s.unit:null,event_count:s.count&&status==='none'?0:count?Number(count):null,food_type:r.kind==='appetite'?food:'',note,revision:1})});
 }
 if(!out.length)throw Error('請至少點選一個項目的狀態');
 return out;
}
async function saveObservationBatch(form){
 const b=form._batch;if(!observationContextAlive(b))throw Error('帳號或毛孩已切換，請重新開啟記錄');
 const items=parseObservationBatch(form),done=[];
 observationFeedback(form,'儲存中，請稍候…');
 for(const it of items){
  const c={mode:b.mode,owner:b.owner,petId:b.petId,id:b.ids[it.key],original:null,kind:it.values.kind};
  try{const row=await writeObservation(c,it.values,'insert');b.saved[it.key]={...c,original:{...row}};done.push(it.label)}
  catch(error){
   const savedNames=Object.keys(b.saved).map(k=>observationBatchRows(b.group).find(r=>r.key===k)?.label.replace(/^\S+\s/,'')).filter(Boolean);
   form.querySelectorAll('[data-batch-row]').forEach(n=>{if(b.saved[n.dataset.batchRow]){n.classList.add('saved');n.querySelectorAll('input,select').forEach(i=>i.disabled=true)}});
   syncObservationBatch(form);
   observationFeedback(form,(savedNames.length?'已保存：'+savedNames.join('、')+'。':'')+it.label+' 未保存：'+(error.message||'未知錯誤')+'。可再按儲存重試，不會重複新增已保存的項目。');
   if(b.mode==='cloud'&&savedNames.length){try{await loadCloud()}catch{}}
   throw Error(it.label+' 未保存，請看表單上的說明');
  }
 }
 const all=Object.values(b.saved);
 meta.observationUndo={mode:b.mode,owner:b.owner,petId:b.petId,id:all.at(-1).id,kind:all.at(-1).kind,original:all.at(-1).original,batch:all};
 await afterObservationWrite(all[0],form,'已記錄 '+all.length+' 項：'+all.map(c=>c.original.food_type||OBSERVATIONS[c.kind].label).join('、'));
}
function observationBatchRepeat(){
 const form=document.querySelector('form[data-form=observationBatch]'),b=form?._batch;if(!observationContextAlive(b))throw Error('毛孩或帳號已切換');
 const filled=[];
 for(const r of observationBatchRows(b.group)){
  if(b.saved[r.key]||r.custom)continue;
  const last=observationRows(r.kind).find(x=>observationKnown(x)&&(r.kind!=='appetite'||x.food_type===r.food));if(!last)continue;
  const input=form.querySelector('input[name="st_'+r.key+'"][value="'+last.status+'"]');if(!input)continue;
  input.checked=true;b.chips['st_'+r.key]=last.status;filled.push(r.label.replace(/^\S+\s/,'')+'（'+observationStatus(last)+'）');
 }
 syncObservationBatch(form);
 observationFeedback(form,filled.length?'已帶入上次：'+filled.join('、')+'。時間仍是這次，請核對後儲存。':'這些項目還沒有上次紀錄可帶入。');
}
/* ---------- Routine care (PD-07): deworming, heartworm, vaccines, bath, nails … ---------- */
// Presets are common owner-chosen intervals, NOT medical advice; every field stays editable.
const ROUTINE_KINDS={
 deworm:['🪱','體內驅蟲',3,'month'],heartworm:['❤️','心絲蟲預防',1,'month'],flea:['🐜','體外驅蟲（跳蚤／壁蝨）',1,'month'],
 vaccine:['💉','綜合疫苗',1,'year'],rabies:['💉','狂犬病疫苗',1,'year'],checkup:['🩺','健康檢查',1,'year'],
 dental:['🦷','刷牙／口腔清潔',1,'day'],bath:['🛁','洗澡',2,'week'],brush:['🪮','梳毛',1,'day'],nail:['✂️','剪指甲',2,'week'],custom:['📌','自訂項目',1,'month']
};
/* PD-07-07: species/age only change the ORDER of the common presets and mark a few as commonly used.
   Nothing is created, scheduled or dated automatically, and no vaccine course or dose is suggested. */
function petAgeMonths(p,today=localDate()){if(!p?.birthday||!validDate(p.birthday))return null;const [by,bm,bd]=p.birthday.split('-').map(Number),[y,m,d]=today.split('-').map(Number);let n=(y-by)*12+(m-bm);if(d<bd)n--;return n<0?null:n}
const ROUTINE_COMMON={dog:['heartworm','flea','deworm','rabies','vaccine','checkup','nail','bath'],cat:['deworm','flea','vaccine','rabies','checkup','brush','dental','nail']};
function routineSuggestion(p=currentPet()){
 const order=ROUTINE_COMMON[p?.species]||[],months=petAgeMonths(p),group=months==null?'unknown':months<12?'young':months>=84?'senior':'adult';
 let common=order.slice(0,5);if(group==='senior'&&!common.includes('checkup'))common=[...common.slice(0,4),'checkup'];if(group==='senior')common=['checkup',...common.filter(k=>k!=='checkup')];
 const rest=Object.keys(ROUTINE_KINDS).filter(k=>!common.includes(k)&&k!=='custom');
 return {group,common,ordered:[...common,...rest,'custom']};
}
function routinePresetChips(kind){
 const p=currentPet(),sug=routineSuggestion(p),label={young:uiCopy('未滿 1 歲','under 1 year'),adult:uiCopy('成年','adult'),senior:uiCopy('7 歲以上','7 years or older'),unknown:''}[sug.group];
 const who=p?.species==='dog'?uiCopy('狗狗','dogs'):p?.species==='cat'?uiCopy('貓咪','cats'):'';
 const hint=sug.common.length?'<p class="smallprint" data-routine-hint>'+esc(uiCopy('依'+who+(label?'（'+label+'）':'')+'排出常見項目，只是排序參考；點選只會帶入表單，日期與頻率請依獸醫建議確認後再保存。PawDays 不決定疫苗療程或劑量。','Common items for '+who+(label?' ('+label+')':'')+' are listed first as a starting point only. Tapping fills the form; confirm dates and frequency with your vet before saving. PawDays does not decide vaccine courses or doses.'))+'</p>':'';
 return '<p class="field">'+esc(uiCopy('常用項目（點選帶入，可再修改）','Common items (tap to fill, then edit)'))+'</p>'+hint+'<div class="routine-presets">'+sug.ordered.map(k=>{const [em,l]=ROUTINE_KINDS[k];return '<button type="button" class="chip-button'+(k===kind?' on':'')+(sug.common.includes(k)?' common':'')+'" data-action="routinePreset" data-id="'+k+'">'+em+' '+esc(l.replace('（跳蚤／壁蝨）',''))+(sug.common.includes(k)?'<span class="chip-tag">'+esc(uiCopy('常見','common'))+'</span>':'')+'</button>'}).join('')+'</div>';
}
const ROUTINE_UNITS={once:'只有一次',day:'天',week:'週',month:'個月',year:'年'};
const ROUTINE_LIMITS={once:1,day:90,week:26,month:24,year:5};
function routinesReady(){return meta.mode==='guest'||meta.routineSchema===true}
function addMonthsClamped(date,n){const [y,m,d]=date.split('-').map(Number),t=new Date(Date.UTC(y,m-1+n,1)),last=new Date(Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,0)).getUTCDate();return new Date(Date.UTC(t.getUTCFullYear(),t.getUTCMonth(),Math.min(d,last))).toISOString().slice(0,10)}
function routineStep(date,r,multiple=1){const n=(Number(r.repeat_every)||1)*multiple;return r.repeat_unit==='day'?addDays(date,n):r.repeat_unit==='week'?addDays(date,7*n):r.repeat_unit==='month'?addMonthsClamped(date,n):r.repeat_unit==='year'?addMonthsClamped(date,12*n):null}
function routineEveryText(r){const n=Number(r.repeat_every)||1,u={day:'天',week:'週',month:'個月',year:'年'}[r.repeat_unit];return (r.repeat_unit==='once'?'只有一次':n===1?'每'+u:'每 '+n+' '+u)+(Number(r.repeat_times||1)>1?' '+r.repeat_times+' 次':'')}
function routineDueText(r,today=localDate()){if(r.paused)return r.repeat_unit==='once'&&r.last_done_on?'已完成':'已暫停';const d=dayNumber(r.next_due_on)-dayNumber(today);return d<0?'已過 '+(-d)+' 天':d===0?'今天':d===1?'明天':'還有 '+d+' 天'}
function routineRows(pet=currentPet()){return pet?(meta.state.care_routines||[]).filter(r=>r.pet_id===pet.id).slice().sort((a,b)=>Number(a.paused)-Number(b.paused)||a.next_due_on.localeCompare(b.next_due_on)||a.title.localeCompare(b.title)):[]}
function routinePeriod(r,today=localDate()){
 const log=r.completion_log;
 if(log&&!(log.entries.length>=Number(r.repeat_times||1)&&!r.paused&&r.next_due_on>log.period_on&&today>=r.next_due_on))return structuredClone(log);
 return {version:1,period_on:r.next_due_on,previous:{next_due_on:r.next_due_on,last_done_on:r.last_done_on||null,paused:Boolean(r.paused),schedule_anchor_on:r.schedule_anchor_on||null},entries:[]};
}
function routineSlots(r){const p=routinePeriod(r);return Array.from({length:Number(r.repeat_times||1)},(_,slot)=>({slot,receipt:p.entries.find(e=>e.slot===slot),legacy:!r.completion_log&&r.last_done_on===localDate()}))}
function routineCompleteCount(r){return routineSlots(r).filter(s=>s.receipt||s.legacy).length}
function routinePeriodText(r){const p=routinePeriod(r),n=Number(r.repeat_times||1);return n>1?routineCompleteCount(r)+' / '+n+' 次 · 本期 '+mdText(p.period_on):r.last_done_on===localDate()?'今天已完成':mdText(r.next_due_on)+' · '+routineDueText(r)}
function sameCareRecord(a,b){if(!a||!b)return false;const normalize=x=>({...x,created_at:x.created_at?new Date(x.created_at).toISOString():null});return sameRoutine(normalize(a),normalize(b))}
function routineDueSoon(days=3){const limit=addDays(localDate(),days);return routineRows().filter(r=>!r.paused&&r.next_due_on<=limit)}
function validateRoutine(r){
 if(!Object.hasOwn(ROUTINE_KINDS,r.kind))throw Error('照護類型不正確');
 if(typeof r.title!=='string'||!r.title.trim()||r.title.trim().length>40)throw Error('照護名稱請填 1 到 40 字');
 if(!Object.hasOwn(ROUTINE_UNITS,r.repeat_unit))throw Error('重複頻率不正確');
 const n=Number(r.repeat_every);if(!Number.isInteger(n)||n<1||n>ROUTINE_LIMITS[r.repeat_unit]||r.repeat_unit==='once'&&n!==1)throw Error('重複間隔超出範圍（天 1–90、週 1–26、月 1–24、年 1–5）');
 if(!['after_done','fixed'].includes(r.anchor))throw Error('排程方式不正確');
 if(!validDate(r.next_due_on))throw Error('請填寫下次日期');
 if(r.schedule_anchor_on!=null&&(!validDate(r.schedule_anchor_on)||r.schedule_anchor_on>r.next_due_on))throw Error('固定排程基準日不正確');
 if(r.end_on!=null&&r.end_on!==''&&(!validDate(r.end_on)||!r.paused&&r.end_on<r.next_due_on))throw Error('結束日期不可早於下次日期');
 if(r.last_done_on!=null&&r.last_done_on!==''&&!validDate(r.last_done_on))throw Error('上次完成日期不正確');
 if(!TIME_RE.test(String(r.reminder_time||'').slice(0,5)))throw Error('提醒時間不正確');
 if(typeof r.paused!=='boolean'||typeof (r.note??'')!=='string'||String(r.note||'').length>500)throw Error('照護備註或暫停狀態不正確');
 if(r.repeat_times!=null&&(!Number.isInteger(r.repeat_times)||r.repeat_times<1||r.repeat_times>12||r.repeat_unit==='once'&&r.repeat_times!==1))throw Error('每期次數請填 1 至 12 次；單次項目限一次');
 if(r.completion_log!=null){
  const p=r.completion_log,previous=p.previous,target=Number(r.repeat_times||1);
  if(p.version!==1||!validDate(p.period_on)||!previous||!Array.isArray(p.entries)||p.entries.length>target||JSON.stringify(p).length>32000)throw Error('照護完成資訊格式不正確');
  if(Object.keys(previous).some(k=>!['next_due_on','last_done_on','paused','schedule_anchor_on'].includes(k))||previous.next_due_on!==p.period_on||previous.last_done_on!=null&&!validDate(previous.last_done_on)||typeof previous.paused!=='boolean'||previous.schedule_anchor_on!=null&&(!validDate(previous.schedule_anchor_on)||previous.schedule_anchor_on>p.period_on))throw Error('照護完成前的排程資訊不正確');
  const slots=new Set(),ids=new Set();for(const e of p.entries){
   const h=e.record;
   if(!Number.isInteger(e.slot)||e.slot<0||e.slot>=target||slots.has(e.slot)||!h||r.pet_id&&h.pet_id!==r.pet_id||!validDate(e.on)||h.occurred_on!==e.on||typeof h.id!=='string'||!h.id||h.id.length>100||ids.has(h.id)||typeof h.pet_id!=='string'||!h.pet_id||!['other','vaccine'].includes(h.kind)||typeof h.note!=='string'||h.note.length>2000||typeof h.created_at!=='string'||!Number.isFinite(Date.parse(h.created_at))||Object.keys(h).some(k=>!['id','pet_id','kind','occurred_on','note','created_at'].includes(k)))throw Error('照護完成資訊或毛孩關聯不正確');
   slots.add(e.slot);ids.add(h.id);
  }
 }
 return r;
}
function careRoutineSection(){
 if(!routinesReady())return section('例行照護')+'<p class="smallprint">雲端例行照護尚待資料庫升級開通；本機試用模式可先使用。</p>';
 const rows=routineRows(),done=rows.filter(r=>routineCompleteCount(r)===Number(r.repeat_times||1)),active=rows.filter(r=>!done.includes(r));
 return '<section class="care-routines">'+section('例行照護','addRoutine','＋ 新增')+(rows.length?active.map(routineEntry).join('')+(done.length?'<details class="completed-tasks" data-collapse-key="'+esc('care:'+currentPet().id)+'"><summary>查看已完成照護 '+done.length+' 項</summary><p class="caption">誤按時再點綠色按鈕，可改回待完成。</p>'+done.map(routineEntry).join('')+'</details>':''):'<div class="empty">驅蟲、心絲蟲、疫苗、洗澡、梳毛、剪指甲…<br>設定頻率，完成後自動算下次日期。<button type="button" class="button wide" style="margin-top:12px;display:block" data-action="addRoutine">＋ 新增例行照護</button></div>')+routineUndoNotice()+'<p class="caption">頻率由你依獸醫建議設定；PawDays 不提供醫療或用藥建議。</p></section>';
}
function routineEntry(r){
 const [em]=ROUTINE_KINDS[r.kind]||ROUTINE_KINDS.custom,late=!r.paused&&r.next_due_on<localDate();
 return '<div class="entry routine'+(late?' late':'')+(r.paused?' inactive':'')+'"><div class="entry-emoji">'+em+'</div><div class="entry-text">'+routineName(r)+'<small>'+esc((r.paused?'':'下次 '+mdText(r.next_due_on)+'（'+routineDueText(r)+'）· ')+(r.paused?routineDueText(r)+' · ':'')+routineEveryText(r)+(r.last_done_on?' · 上次 '+mdText(r.last_done_on):''))+'</small></div>'+
 ((!r.paused||r.last_done_on===localDate()||routineCompleteCount(r)>0)?'<div class="med-actions">'+(!r.paused?'<button type="button" class="button outline" data-action="routineCalendar" data-id="'+esc(r.id)+'">⏰ 提醒</button>':'')+routineDoneControl(r,'button')+'</div>':'')+routineQuickError(r)+'</div>';
}
function routineName(r){return '<div class="task-name"><strong>'+esc(r.title)+'</strong><button type="button" class="mini-button edit-pencil" data-action="editRoutine" data-id="'+esc(r.id)+'" aria-label="編輯'+esc(r.title)+'或更換照護項目"'+((routineQuickAttempts.get(routineQuickKey(r))?.busy||routineQuickAttempts.get(routineQuickKey(r))?.error)?' disabled':'')+'><span aria-hidden="true">✎</span></button></div>'}
function routineQuickKey(r){return JSON.stringify([meta.mode,meta.user?.id||null,r.pet_id,r.id])}
const routineQuickAttempts=new Map();
const routineReverts=new Set(),doseActions=new Set();
function routineDoneControl(r,cls='mini-button',slot=null){
 const slots=routineSlots(r);if(slot==null&&slots.length>1)return '<div class="routine-checks">'+slots.slice().sort((a,b)=>Number(Boolean(a.receipt||a.legacy))-Number(Boolean(b.receipt||b.legacy))||a.slot-b.slot).map(s=>routineDoneControl(r,cls,s.slot)).join('')+'</div>';
 slot=Number(slot||0);const status=slots[slot],attempt=routineQuickAttempts.get(routineQuickKey(r)),blocked=attempt?.error&&attempt.context.slot!==slot,retry=attempt?.error&&!blocked,done=Boolean(status?.receipt||status?.legacy),labels={brush:['待梳毛','已梳毛 ✅'],bath:['待洗澡','已洗澡 ✅'],nail:['待剪指甲','已剪指甲 ✅'],dental:['待清潔','已清潔 ✅']},label=labels[r.kind]||['待完成','已完成 ✅'];
 return '<button type="button" class="'+cls+' routine-check'+(done?' done':'')+'" data-action="routineDone" data-view-day="'+localDate()+'" data-id="'+esc(r.id)+'" data-slot="'+slot+'" aria-pressed="'+done+'" aria-label="'+esc(r.title+(slots.length>1?'第 '+(slot+1)+' 次':'')+'：'+(retry?'重試原本的完成紀錄':done?'取消這次完成':'記錄今天完成'))+'"'+(attempt?.busy?' disabled aria-busy="true"':blocked?' disabled':'')+'>'+(attempt?.busy?'儲存中…':retry?'重試完成':(slots.length>1?(slot+1)+' / '+slots.length+' ':'')+(done?label[1]:r.next_due_on>localDate()?'提前完成':label[0]))+'</button>';
}
function routineQuickError(r){const a=routineQuickAttempts.get(routineQuickKey(r));return a?.error?'<p class="smallprint form-error routine-error" role="alert">'+esc(r.title+'（原本 '+mdText(a.done)+' 第 '+(Number(a.context.slot||0)+1)+' 次）：'+a.error)+'。按「重試完成」會沿用同一筆紀錄。</p>':''}
function routineUndoNotice(){const u=meta.routineUndo;if(!u||u.mode!==meta.mode||u.owner!==(meta.user?.id||null)||u.petId!==currentPet()?.id||!routineRows().some(r=>r.id===u.routineId&&sameRoutine(r,u.after)))return '';return '<div class="card-note observation-saved" role="status">'+esc(u.title)+' 已記錄完成。<button type="button" class="mini-button" data-action="routineUndo">復原這次完成</button></div>'}
function routineToday(){
 if(!routinesReady())return '';const due=routineDueSoon(3).filter(r=>r.next_due_on>localDate()&&r.last_done_on!==localDate());if(!due.length)return '';
 return '<section class="routine-today" aria-label="接下來的照護">'+section('接下來的照護','careSchedules','查看排程 →')+due.slice(0,3).map(r=>'<div class="entry"><div class="entry-emoji">'+(ROUTINE_KINDS[r.kind]||ROUTINE_KINDS.custom)[0]+'</div><div class="entry-text">'+routineName(r)+'<small>'+esc(mdText(r.next_due_on)+' · '+routineDueText(r))+'</small></div></div>').join('')+'</section>';
}
function routineForm(r=null){
 if(!routinesReady())throw Error('雲端例行照護尚待資料庫升級開通');
 const pet=currentPet();if(!pet)throw Error('請先建立毛孩');
 const kind=r?.kind||'deworm',[,label,every,unit]=ROUTINE_KINDS[kind];
 modal(r?'編輯例行照護':'新增例行照護','<form novalidate data-form="routine"'+(r?' data-id="'+esc(r.id)+'"':'')+'>'+
  (r?'':routinePresetChips(kind))+
  (r?'<label class="field">照護項目（可更換）</label><select class="input" name="kind" data-routine-kind>'+editOptions(Object.entries(ROUTINE_KINDS).map(([k,[em,l]])=>[k,em+' '+l]),kind)+'</select>':'<input type="hidden" name="kind" value="'+esc(kind)+'">')+field('名稱','title','text','required maxlength="40" value="'+esc(r?.title||label)+'"')+
  '<label class="field">多久一個週期</label><div class="time-row two"><div><input class="input" type="number" name="repeat_every" inputmode="numeric" min="1" max="90" step="1" required value="'+esc(r?.repeat_every||every)+'" aria-label="間隔數字"></div><div><select class="input" name="repeat_unit" aria-label="間隔單位">'+editOptions(Object.entries(ROUTINE_UNITS).map(([k,l])=>[k,l]),r?.repeat_unit||unit)+'</select></div></div>'+field('每個週期完成幾次','repeat_times','number','min="1" max="12" step="1" inputmode="numeric" required value="'+Number(r?.repeat_times||1)+'"')+'<p class="caption">例如每 1 天 2 次、每 3 天 4 次。每次分開勾選，全部完成後才排下期；時間由你安排。</p>'+
  field(r?'下次日期':'第一次（下次）日期','next_due_on','date','required value="'+esc(r?.next_due_on||localDate())+'"')+
  '<label class="field">下次日期怎麼算</label><select class="input" name="anchor">'+editOptions([['after_done','從完成那天往後算（晚做就順延）'],['fixed','固定日期（例如每月 1 號）']],r?.anchor||'after_done')+'</select>'+
  field('提醒時間（加入 iPhone 行事曆時使用）','reminder_time','time','required value="'+esc(String(r?.reminder_time||'09:00').slice(0,5))+'"')+
  '<details class="batch-more"'+(r?.end_on||r?.note||r?.paused?' open':'')+'><summary>結束日期、暫停、備註（可略過）</summary>'+field('結束日期','end_on','date','value="'+esc(r?.end_on||'')+'"')+
  '<label class="reminder-toggle"><span>暫停這個提醒</span><input type="checkbox" role="switch" name="paused"'+(r?.paused?' checked':'')+'></label>'+field('備註','note','text','maxlength="500" value="'+esc(r?.note||'')+'"')+'</details>'+
  '<details class="batch-more routine-preview"><summary>預覽接下來的日期</summary><div data-routine-preview role="status"></div></details><p class="smallprint">照護頻率可自行調整；醫療項目請依獸醫建議。</p><div class="sheet-savebar"><button type="submit" class="button wide">只儲存</button><button type="submit" class="button outline wide" data-with-calendar="1">儲存並加入行事曆</button></div>'+
  (r?(!r.paused?'<button type="button" class="button outline wide" data-action="routineBackfill" data-id="'+esc(r.id)+'">補記完成日期與備註</button>':'')+'<button type="button" class="button danger wide" data-action="routineDelete" data-id="'+esc(r.id)+'">刪除這個例行照護</button><p class="smallprint">刪除只移除排程；已完成的紀錄保留在醫療時間軸。</p>':'')+'</form>');
 const form=document.querySelector('form[data-form=routine]');form._routineOriginal=r?{...r}:null;form._routineScope=[meta.mode,meta.user?.id||null,pet.id];syncRoutineForm(form);
}
function parseRoutineForm(v,original=null){
 const unit=String(v.repeat_unit||''),every=unit==='once'?1:Number(v.repeat_every);
 const times=unit==='once'?1:Number(v.repeat_times||1),changed=!original||['kind','next_due_on','repeat_unit','repeat_every','anchor','repeat_times'].some(k=>String(k==='repeat_times'?original[k]||1:original[k])!==String(k==='repeat_every'?every:k==='repeat_times'?times:v[k]));
 const schedule_anchor_on=v.anchor==='fixed'?(changed?v.next_due_on:original.schedule_anchor_on||original.next_due_on):null;
 return validateRoutine({schedule_anchor_on,kind:String(v.kind||''),title:String(v.title||'').trim(),repeat_unit:unit,repeat_every:every,anchor:String(v.anchor||''),next_due_on:String(v.next_due_on||''),
  repeat_times:times,completion_log:changed?null:original?.completion_log||null,end_on:v.end_on?String(v.end_on):null,last_done_on:!changed&&original?.kind===v.kind?original.last_done_on||null:null,reminder_time:String(v.reminder_time||''),paused:v.paused==='on',note:String(v.note||'').trim()});
}
function routineDoneModal(r){
 modal('補記：'+r.title,'<form data-form="routineDone" data-id="'+esc(r.id)+'">'+field('完成日期','done_on','date','required value="'+localDate()+'" max="'+localDate()+'"'+(r.last_done_on?' min="'+esc(r.last_done_on)+'"':''))+field('備註（可略過）','note','text','maxlength="200"')+
  '<p class="smallprint">'+(r.repeat_unit==='once'?'完成後這個項目會結束。':(r.anchor==='fixed'?'固定日期：下次仍依原排程（'+routineEveryText(r)+'）。':'下次日期會從完成日期起算（'+routineEveryText(r)+'）。'))+'這裡補記目前這一期；早於上一筆完成的歷史請至健康紀錄新增。完成會記錄到醫療時間軸。</p><button type="submit" class="button wide">✓ 記錄完成</button></form>');
 document.querySelector('form[data-form=routineDone]')._routineContext={mode:meta.mode,owner:meta.user?.id||null,petId:r.pet_id,original:{...r},recordId:uuid()};
}
function routineCycleIndex(r,date){
 const base=r.schedule_anchor_on||r.next_due_on,n=Number(r.repeat_every)||1;
 if(r.repeat_unit==='day'||r.repeat_unit==='week')return Math.max(0,Math.floor((dayNumber(date)-dayNumber(base))/(n*(r.repeat_unit==='week'?7:1))));
 const [y,m]=date.split('-').map(Number),[by,bm]=base.split('-').map(Number);
 return Math.max(0,Math.floor(((y-by)*12+m-bm)/(n*(r.repeat_unit==='year'?12:1))));
}
function routineDates(r,limit=6,from=r.next_due_on){
 if(r.paused||r.end_on&&r.next_due_on>r.end_on)return [];
 if(r.repeat_unit==='once'||r.anchor!=='fixed')return [r.next_due_on];
 const base=r.schedule_anchor_on||r.next_due_on,dates=[],start=from>r.next_due_on?from:r.next_due_on;let i=routineCycleIndex(r,start);
 while(dates.length<limit){const d=routineStep(base,r,i++);if(!d||d>'2199-12-31'||r.end_on&&d>r.end_on)break;if(d>=start)dates.push(d)}
 return dates;
}
function routineOccursOn(r,date){
 if(r.paused||date<r.next_due_on||r.end_on&&date>r.end_on)return false;
 if(r.anchor!=='fixed'||r.repeat_unit==='once')return date===r.next_due_on;
 return routineStep(r.schedule_anchor_on||r.next_due_on,r,routineCycleIndex(r,date))===date;
}
function syncRoutineForm(form){
 if(!form)return;const unit=form.elements.repeat_unit.value,n=form.elements.repeat_every;
 n.disabled=unit==='once';n.parentElement.hidden=unit==='once';n.parentElement.parentElement.style.gridTemplateColumns=unit==='once'?'1fr':'';n.max=String(ROUTINE_LIMITS[unit]||1);if(unit==='once')n.value='1';
 if(form.elements.repeat_times){form.elements.repeat_times.disabled=unit==='once';if(unit==='once')form.elements.repeat_times.value='1'}
 const node=form.querySelector('[data-routine-preview]');if(!node)return;
 try{const v=Object.fromEntries(new FormData(form)),r=parseRoutineForm(v,form._routineOriginal),dates=routineDates(r);
  node.textContent=(dates.length?dates.join('、'):'沒有可顯示的日期，請檢查日期範圍或暫停設定。')+(r.anchor!=='fixed'&&r.repeat_unit!=='once'?'。之後依實際完成日期計算。':r.anchor==='fixed'&&['month','year'].includes(r.repeat_unit)?'。遇到不存在的日期，以當月最後一天安排；下一期回到原日期。':'');
 }catch{node.textContent='填好有效的日期與頻率後，這裡會列出安排。'}
}
function routineNextAfterDone(r,doneOn){
 if(r.repeat_unit==='once')return {next_due_on:r.next_due_on,paused:true};
 let next;
 if(r.anchor==='fixed'){
  const threshold=doneOn>r.next_due_on?doneOn:r.next_due_on,base=r.schedule_anchor_on||r.next_due_on;let i=routineCycleIndex(r,threshold);
  do{next=routineStep(base,r,i++)}while(next<=threshold);
 }else next=routineStep(doneOn,r);
 const ended=r.end_on&&next>r.end_on;return {next_due_on:ended?r.next_due_on:next,paused:Boolean(ended)};
}
function routineContextAlive(c){return c&&c.mode===meta.mode&&c.owner===(meta.user?.id||null)&&c.petId===currentPet()?.id}
function sameRoutine(a,b){return a&&b&&JSON.stringify(Object.keys({...a,...b}).sort().map(k=>[k,a[k]??null]))===JSON.stringify(Object.keys({...a,...b}).sort().map(k=>[k,b[k]??null]))}
async function writeRoutineTransaction(c,changes,record,operation){
 if(!routineContextAlive(c)||meta.busy||meta.exporting||meta.restoring)throw Error('帳號、毛孩或處理狀態已變更');
 if(c.mode==='cloud')sharedGuard('care_routines',operation,c.petId,null);
 if(meta.mode==='cloud'&&(meta.cloudStatus!=='ready'||navigator.onLine===false))throw Error('請連線並重新讀取雲端後再試');
 meta.busy=true;
 try{
  if(c.mode==='cloud'){
   const client=await getClient();if(!routineContextAlive(c))throw Error('帳號或毛孩已切換，未送出操作');
   const result=await client.rpc('pawdays_routine_transaction',{p_expected:c.original,p_changes:changes,p_record:record,p_operation:operation});
   if(!routineContextAlive(c))throw Error('帳號或毛孩已切換，請回原帳號重新同步確認結果');
   if(result.error){if(result.error.code==='PGRST202')throw Error('雲端資料庫版本較舊，未執行保存；請重新讀取雲端紀錄後再試');throw Error('照護未能確認保存；請保留原內容重試。'+(result.error.message||''))}
   if(!result.data?.routine||operation==='complete'&&!result.data?.record)throw Error('未收到完整保存結果，請以原內容重試');
   return result.data;
  }
  const routines=meta.state.care_routines,history=meta.state.health_records,r=routines.find(x=>x.id===c.original.id&&x.pet_id===c.petId),h=history.find(x=>x.id===record.id),target={...c.original,...changes};
  if(operation==='complete'&&sameRoutine(r,target)&&h&&Object.keys(record).every(k=>h[k]===record[k]))return {routine:{...r},record:{...h}};
  if(['undo','reopen'].includes(operation)&&sameRoutine(r,target)&&!h)return {routine:{...r},record:null};
  if(!sameRoutine(r,c.original)||operation==='complete'&&h||operation==='undo'&&!sameRoutine(h,record))throw Error('照護排程或完成紀錄已變更，請重新讀取後確認');
  const saved=operation==='complete'?{...record,created_at:record.created_at||new Date().toISOString()}:null;
  try{
   meta.state.care_routines=routines.map(x=>x.id===r.id?target:x);
   meta.state.health_records=operation==='complete'?[...history,saved]:operation==='undo'?history.filter(x=>x.id!==record.id):history;
   saveGuest();
  }catch(error){meta.state.care_routines=routines;meta.state.health_records=history;throw error}
  return {routine:{...target},record:saved?{...saved}:null};
 }finally{meta.busy=false}
}
async function commitRoutineCompletion(c,done,note){
 if(!routineContextAlive(c))throw Error('帳號或毛孩已切換，未送出完成紀錄');
 if(!validRecordDate(done))throw Error('完成日期不可晚於今天');if(note.length>200)throw Error('備註請在 200 字內');
 if(c.original.last_done_on&&done<c.original.last_done_on)throw Error('補記日期早於上一筆完成，請至健康紀錄新增歷史；本期排程未更動');
 const candidate=JSON.stringify([done,note]);if(c.candidate&&c.candidate!==candidate)throw Error('上次保存結果尚待確認，請先以原內容重試或重新同步');
 if(c.mode==='cloud')c.candidate=candidate;
 const period=routinePeriod(c.original),target=Number(c.original.repeat_times||1),slot=c.slot??Array.from({length:target},(_,i)=>i).find(i=>!period.entries.some(e=>e.slot===i));
 if(!Number.isInteger(slot)||slot<0||slot>=target||period.entries.some(e=>e.slot===slot))throw Error('這次照護已完成，請重新檢查狀態');
 c.createdAt??=new Date().toISOString();
 const record={id:c.recordId,pet_id:c.petId,...(c.owner?{owner_id:c.owner}:{}),kind:['vaccine','rabies'].includes(c.original.kind)?'vaccine':'other',occurred_on:done,note:'例行照護｜'+c.original.title+(note?'｜'+note:''),created_at:c.createdAt};
 const receiptRecord={...record};delete receiptRecord.owner_id;period.entries.push({slot,on:done,record:receiptRecord});
 const next={last_done_on:done,schedule_anchor_on:c.original.anchor==='fixed'?(c.original.schedule_anchor_on||period.period_on):null,completion_log:period,...(period.entries.length===target?routineNextAfterDone(c.original,done):{next_due_on:period.period_on,paused:false})};
 const result=await writeRoutineTransaction(c,next,record,'complete');return {next,result};
}
async function showRoutineCompletion(c,{next,result},sheet){
 if(!routineContextAlive(c))return;
 meta.routineUndo={...c,routineId:c.original.id,title:c.original.title,recordId:result.record.id,record:{...result.record},before:{...c.original},after:{...result.routine}};
 // Render the authoritative atomic response immediately; a slow refresh must not
 // leave a successfully completed task looking tappable for several more seconds.
 if(c.mode==='cloud'){
  meta.state.care_routines=meta.state.care_routines.map(r=>r.id===c.original.id&&r.pet_id===c.petId?{...result.routine}:r);
  meta.state.health_records=[...meta.state.health_records.filter(r=>r.id!==result.record.id),{...result.record}];
 }
 const keepTasks=taskSheetIsCurrent(sheet);
 if(sheet&&sheet===document.querySelector('.modal')&&!keepTasks)close();render();if(keepTasks)refreshTodayTasksModal();
 toast(next.completion_log.entries.length<Number(c.original.repeat_times||1)?c.original.title+' 已記錄 '+next.completion_log.entries.length+' / '+c.original.repeat_times+' 次':next.paused?c.original.title+' 已完成':c.original.title+' 已完成，下次 '+mdText(next.next_due_on),'success');
 if(c.mode==='cloud')try{await loadCloud()}catch{if(routineContextAlive(c))toast(c.original.title+' 已保存完成，但畫面重新讀取失敗；請稍後同步','warning')}
}
async function completeRoutineToday(id,slot=0){
 const r=routineRows().find(x=>x.id===id);if(!r)throw Error('找不到這個例行照護');
 const key=routineQuickKey(r);let a=routineQuickAttempts.get(key);
 if(a?.busy||meta.busy||routineReverts.has(key))return;
 const status=routineSlots(r)[slot];if(!status)throw Error('照護次數不正確');
 if(!a&&(status.receipt||status.legacy)){
  const scope={mode:meta.mode,owner:meta.user?.id||null,petId:r.pet_id},sheet=meta.modal==='今日待辦'?document.querySelector('.modal'):null;
  routineReverts.add(key);
  document.querySelectorAll('[data-action=routineDone],[data-action=editRoutine]').forEach(b=>{if(b.dataset.id===id){b.disabled=true;b.setAttribute('aria-busy','true')}});
  try{return await revertRoutineSlot(r,slot)}finally{routineReverts.delete(key);if(routineContextAlive(scope)){render();if(taskSheetIsCurrent(sheet))refreshTodayTasksModal()}}
 }
 if(!a&&r.paused)return;
 if(!a){a={context:{mode:meta.mode,owner:meta.user?.id||null,petId:r.pet_id,original:structuredClone(r),recordId:uuid(),slot},done:localDate(),busy:false,error:''};routineQuickAttempts.set(key,a)}
 const sheet=document.querySelector('.modal');a.busy=true;a.error='';
 document.querySelectorAll('[data-action=routineDone]').forEach(b=>{if(b.dataset.id===id){b.disabled=true;b.setAttribute('aria-busy','true');b.textContent='儲存中…'}});
 document.querySelectorAll('[data-action=editRoutine]').forEach(b=>{if(b.dataset.id===id)b.disabled=true});
 try{
  const saved=await commitRoutineCompletion(a.context,a.done,'');a.busy=false;routineQuickAttempts.delete(key);
  await showRoutineCompletion(a.context,saved,sheet);
 }catch(error){a.busy=false;a.error=error.message||'未能確認保存';if(routineContextAlive(a.context)){render();if(taskSheetIsCurrent(sheet))refreshTodayTasksModal()}throw error}
}
async function revertRoutineSlot(r,slot){
 if(meta.busy)return;const period=routinePeriod(r),receipt=period.entries.find(e=>e.slot===slot),c={mode:meta.mode,owner:meta.user?.id||null,petId:r.pet_id,original:structuredClone(r)},sheet=meta.modal==='今日待辦'?document.querySelector('.modal'):null;
 let changes,record,op;
 if(receipt){record=meta.state.health_records.find(h=>h.id===receipt.record.id&&h.pet_id===r.pet_id);const expected={...receipt.record,...(c.owner?{owner_id:c.owner}:{})};if(!sameCareRecord(record,expected))throw Error('這筆完成紀錄已修改，請先查看醫療時間軸');period.entries=period.entries.filter(e=>e.slot!==slot);changes={...period.previous,last_done_on:period.entries.map(e=>e.on).sort().at(-1)||period.previous.last_done_on||null,completion_log:period};op='undo'}
 else{if(r.last_done_on!==localDate())throw Error('找不到今天的完成狀態');record={id:uuid(),pet_id:r.pet_id,...(c.owner?{owner_id:c.owner}:{}),occurred_on:localDate()};changes={last_done_on:null,next_due_on:localDate(),paused:false,schedule_anchor_on:r.schedule_anchor_on&&r.schedule_anchor_on<=localDate()?r.schedule_anchor_on:null,completion_log:null};op='reopen'}
 const result=await writeRoutineTransaction(c,changes,record,op);if(!routineContextAlive(c))return;
 if(c.mode==='cloud'){meta.state.care_routines=meta.state.care_routines.map(x=>x.id===r.id?result.routine:x);if(op==='undo')meta.state.health_records=meta.state.health_records.filter(h=>h.id!==record.id)}
 meta.routineUndo=null;render();if(taskSheetIsCurrent(sheet))refreshTodayTasksModal();toast(op==='reopen'?'已改回待完成；舊版歷史紀錄保留':r.title+' 已改回待完成','info');
 if(c.mode==='cloud')try{await loadCloud()}catch{if(routineContextAlive(c))toast('已取消完成，但重新讀取失敗；請稍後同步','warning')}
}
function calendarEventForRoutine(r,pet){
 const freq={day:'DAILY',week:'WEEKLY',month:'MONTHLY',year:'YEARLY'}[r.repeat_unit],time=String(r.reminder_time||'09:00').slice(0,5);
 const repeat=r.anchor==='fixed'&&freq?{freq,interval:Number(r.repeat_every)||1,...(r.end_on?{until:r.end_on}:{})}:undefined;
 return {uid:'routine-'+safeUid(r.id)+'-'+calendarSig([r.title,r.next_due_on,time,r.repeat_unit,r.repeat_every,r.anchor,r.end_on]),title:((ROUTINE_KINDS[r.kind]||ROUTINE_KINDS.custom)[0]+' '+pet.name+'｜'+r.title).slice(0,120),
  start:r.next_due_on+'T'+time,durationMin:15,alarmsMin:[0],description:(repeat?'由 PawDays 建立的固定週期提醒。':'由 PawDays 建立。完成後回 App 按「完成」，再把新的下次日期加入行事曆。').slice(0,1000),...(repeat?{repeat}:{})};
}
function calendarEventsForRoutine(r,pet){
 if(r.anchor!=='fixed'||!['month','year'].includes(r.repeat_unit))return [calendarEventForRoutine(r,pet)];
 const from=r.next_due_on>localDate()?r.next_due_on:localDate(),horizon=addMonthsClamped(from,60);
 return routineDates(r,12,from).filter(d=>d<=horizon).map(d=>{const e=calendarEventForRoutine({...r,next_due_on:d},pet);delete e.repeat;e.description='固定日期照護安排；月底與閏日依 App 排程。只包含這次預覽列出的日期，變更或停用請自行移除舊行程。';return e});
}
function recordRecommendations(){return modal('新增紀錄','<p class="smallprint">貓狗常用推薦，點選後進入記錄表單；不會自動建立紀錄或醫療排程。</p>'+[['medicalMenu','💊 用藥／醫療'],['quickWeight','⚖️ 體重／身材'],['groomingMenu','✂️ 美容／護理（用日記記錄）'],['addActivity','🌳 活動（'+(currentPet()?.species==='cat'?'玩耍':'散步')+'）'],['moodDiary','💛 心情／睡眠（用日記記錄）']].map(([action,label])=>'<button type="button" class="button outline wide" data-action="'+action+'">'+label+'</button>').join(''))}
function observationStatus(r){return OBSERVATIONS[r.kind]?.choices.find(([s])=>s===r.status)?.[1]||'未知狀態'}
function observationTime(r){return new Date(Date.parse(r.occurred_at)+Number(r.utc_offset_minutes)*60000).toISOString().slice(11,16)}
function observationZone(offset){return 'UTC'+(offset>=0?'+':'−')+String(Math.floor(Math.abs(offset)/60)).padStart(2,'0')+':'+String(Math.abs(offset)%60).padStart(2,'0')}
function foodBrandParts(r){
 if(r?.kind!=='appetite')return {brand:'',note:String(r?.note||'')};
 const lines=String(r.note||'').split('\n'),match=/^品牌：([^\n]{1,80})$/u.exec(lines[0]||'');
 return match?{brand:match[1],note:lines.slice(1).join('\n')}:{brand:'',note:String(r.note||'')};
}
function observationDetail(r){
 const brand=foodBrandParts(r),decoded=observationAttributes({...r,note:brand.note});return [observationStatus(r),...Object.values(decoded.attrs),r.food_type||'',brand.brand?'品牌：'+brand.brand:'',r.amount!=null?Number(r.amount)+' '+r.unit:'',r.event_count!=null?r.event_count+' 次':'',decoded.note||''].filter(Boolean).join(' · ');
}
function observationKnown(r){return !['unobserved','unknown'].includes(r.status)}
function validateObservation(r){
 const spec=Object.hasOwn(OBSERVATIONS,r.kind)?OBSERVATIONS[r.kind]:null;
 if(!spec||!spec.choices.some(([s])=>s===r.status))throw Error('觀察類型或狀態不正確');
 if(!validDate(r.occurred_on)||typeof r.occurred_at!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(r.occurred_at)||!Number.isFinite(Date.parse(r.occurred_at))||!Number.isInteger(r.utc_offset_minutes)||Math.abs(r.utc_offset_minutes)>840)throw Error('觀察事件時間或時區不正確');
 if(localDate(new Date(r.occurred_on+'T12:00:00'))!==r.occurred_on||new Date(Date.parse(r.occurred_at)+r.utc_offset_minutes*60000).toISOString().slice(0,10)!==r.occurred_on)throw Error('觀察日期與事件時間不一致');
 const absent=!observationKnown(r),none=r.status==='none';
 if(r.amount!=null&&(typeof r.amount!=='number'&&typeof r.amount!=='string'||!Number.isFinite(Number(r.amount))||Number(r.amount)<=0||Number(r.amount)>999999.99||Math.abs(Number(r.amount)*100-Math.round(Number(r.amount)*100))>1e-7))throw Error('數量請填大於 0、最多兩位小數的數字');
 if((r.amount!=null&&(r.unit!==spec.unit||!spec.unit||absent||none||r.status==='refused'))||(r.amount==null&&r.unit!=null))throw Error('數量、單位與觀察狀態不一致');
 if(r.event_count!=null&&(!Number.isInteger(r.event_count)||r.event_count<0||r.event_count>100||!spec.count||absent||(!none&&r.event_count===0)))throw Error('次數請填 1 至 100 的整數；沒有發生使用 0 次');
 if(none&&spec.count&&r.event_count!==0||none&&r.event_count!=null&&r.event_count!==0)throw Error('沒有發生需記為 0 次');
 if(typeof r.note!=='string'||r.note.length>2000||typeof r.food_type!=='string'||r.food_type.length>80||r.kind!=='appetite'&&r.food_type)throw Error('備註或食物種類格式不正確');
 if(!Number.isSafeInteger(r.revision)||r.revision<1)throw Error('觀察紀錄版本不正確');
 return r;
}
function observationContextAlive(c){return c&&meta.mode===c.mode&&(meta.user?.id||null)===c.owner&&currentPet()?.id===c.petId}
function observationSame(a,b){return OBS_CONTENT.every(k=>['amount','event_count','utc_offset_minutes'].includes(k)?(a[k]==null&&b[k]==null||a[k]!=null&&b[k]!=null&&Number(a[k])===Number(b[k])):k==='occurred_at'?Date.parse(a[k])===Date.parse(b[k]):(a[k]??null)===(b[k]??null))}
function observationFeedback(form,message){const node=form.querySelector('[data-observation-feedback]');if(node)node.textContent=message}
function observationForm(kind,id='',preset=''){
 if(!observationsReady())throw Error('雲端資料庫版本較舊，暫時無法記錄日常觀察；請按「立即重新讀取雲端紀錄」後再試');
 const pet=currentPet(),original=id?observationRows().find(r=>r.id===id):null;
 if(!pet||!Object.hasOwn(OBSERVATIONS,kind)||id&&!original)throw Error('找不到目前毛孩的觀察紀錄');
 const spec=OBSERVATIONS[kind],now=new Date(),date=original?.occurred_on||localDate(now),time=original?observationTime(original):String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0'),last=observationRows(kind)[0];
 const html='<p class="smallprint observation-intro '+kind+'">'+esc(pet.name)+' · '+esc(spec.label)+'。沒有記錄不代表正常。</p><form class="observation-form observation-'+kind+'" data-form="observation">'+
 field('事件日期','occurred_on','date','required value="'+esc(date)+'"')+field('事件時間','event_time','time','required value="'+esc(time)+'"')+
 (original&&original.utc_offset_minutes!==-new Date(Date.parse(original.occurred_at)).getTimezoneOffset()?'<p class="smallprint" data-observation-zone>保留原事件時區 '+observationZone(original.utc_offset_minutes)+'</p>':'')+
 '<fieldset class="observation-choices"><legend>'+esc(spec.label)+'狀態（請選一項）</legend>'+spec.choices.map(([value,label])=>'<label><input type="radio" name="status" value="'+value+'" required'+(original?.status===value?' checked':'')+'><span>'+esc(label)+'</span></label>').join('')+'</fieldset>'+
 (kind==='appetite'?field('食物分類／種類（可略過）','food_type','text','maxlength="80" value="'+esc(original?.food_type||preset||'')+'" placeholder="例如 乾糧、罐頭、鮮食"')+
 field('品牌（可略過）','food_brand','text','maxlength="80" value="'+esc(original?foodBrandParts(original).brand:'')+'" placeholder="例如 皇家、希爾思"'):'')+
 (spec.unit?field((kind==='appetite'?'實際吃下的份量':'觀察到的喝水量')+' '+spec.unit+'（可略過）','amount','number','inputmode="decimal" min="0.01" max="999999.99" step="0.01" value="'+esc(original?.amount??'')+'"'):'')+
 (spec.count?field('這次觀察到的次數（可略過）','event_count','number','inputmode="numeric" min="1" max="100" step="1" value="'+esc(original?.event_count??'')+'"'):'')+
 observationAttributeFields(kind,original||{})+(kind==='vomit'?'<p class="smallprint">外觀分類只是描述，不代表診斷。</p>':'')+'<label class="field" for="observation-note">備註（可略過）</label><textarea class="input" id="observation-note" name="note" maxlength="2000">'+esc(observationAttributes(original?{...original,note:foodBrandParts(original).note}:{kind}).note)+'</textarea>'+
 observationPhotoFields(original)+(!original&&last?'<button type="button" class="button secondary wide" data-action="observationRepeat">帶入上次內容（保留本次時間）</button>':'')+
 '<p class="smallprint observation-feedback" data-observation-feedback role="status" aria-live="polite"></p><button type="submit" class="button wide">'+(original?'儲存修改':'儲存觀察')+'</button>'+
 (original?'<button type="button" class="button danger wide" data-action="observationDelete" data-id="'+esc(id)+'">撤回這筆紀錄</button><p class="smallprint">記錄者：'+esc(recorderName(original)||(original.recorded_by?'本人（雲端帳號）':'本機記錄'))+'；修改不改寫原記錄者。</p>':'')+'</form>';
 modal(original?'編輯'+spec.label+'觀察':'記錄'+spec.label,html);
 const form=document.querySelector('form[data-form=observation]');
 form._observationContext={mode:meta.mode,owner:meta.user?.id||null,petId:pet.id,id:original?.id||uuid(),original:original?{...original}:null,kind};form._obsDetach=new Set();
 syncObservationInputs(form);loadObservationThumbs(form);
}
/* Health observation photos: up to 3 per observation, stored like album photos with observation_id.
   Guest keeps bytes on this device; cloud needs v37 (media_assets.observation_id) and, for family members,
   the diary/photo permission because photos live in the shared album. Deleting or undoing the observation
   keeps the photos in the album (cloud FK sets observation_id to null). */
const OBS_PHOTO_MAX=3,OBS_PHOTO_TYPES=['image/jpeg','image/png','image/webp'];
function observationPhotosReady(petId=currentPet()?.id){if(meta.mode==='guest')return true;return meta.mode==='cloud'&&meta.obsPhotoSchema===true&&!!petId&&sharedCan(petId,'diary')}
async function photoUrlFor(m){
 if(!m)return null;if(meta.photoUrls[m.id])return meta.photoUrls[m.id];
 const mode=meta.mode,user=meta.user?.id||null;
 if(mode==='guest'){let blob=null;try{blob=await idbGet(m.id)}catch{}if(meta.mode!==mode||blob==null)return null;return meta.photoUrls[m.id]=URL.createObjectURL(blob)}
 if(mode!=='cloud'||!m.object_path||String(m.object_path).startsWith('local:'))return null;
 try{const c=await getClient();const {data,error}=await c.storage.from(BUCKET).createSignedUrl(m.object_path,600);if(error||!data?.signedUrl||meta.mode!=='cloud'||(meta.user?.id||null)!==user)return null;return meta.photoUrls[m.id]=data.signedUrl}catch{return null}
}
function observationPhotos(r){return r?meta.state.media_assets.filter(m=>m.observation_id===r.id&&m.pet_id===r.pet_id):[]}
function observationForPhoto(m){return m?.observation_id?(meta.state.health_observations||[]).find(r=>r.id===m.observation_id&&r.pet_id===m.pet_id)||null:null}
function observationPhotoCaption(r){const s=OBSERVATIONS[r.kind];return (s?s.emoji+' '+s.label+'｜'+observationStatus(r):'觀察')+'｜'+r.occurred_on+' '+observationTime(r)}
function vetObservationPhotos(from,to){return observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to).flatMap(r=>observationPhotos(r).map(m=>({m,r})))}
function vetPhotoSection(items){
 if(!items.length)return '';
 return '<details class="vet-photos"><summary>📷 觀察照片（'+items.length+' 張，可直接給獸醫看）</summary>'+items.map(({m,r})=>'<figure><img alt="'+esc(observationPhotoCaption(r))+'" data-vet-photo="'+esc(m.id)+'"'+(meta.photoUrls[m.id]?' src="'+esc(meta.photoUrls[m.id])+'"':'')+'><figcaption>'+esc(observationPhotoCaption(r))+(r.note?'｜'+esc(r.note):'')+'</figcaption></figure>').join('')+'</details>';
}
async function loadVetPhotos(){
 const imgs=[...document.querySelectorAll('[data-vet-photo]')];
 for(const img of imgs){const id=img.dataset.vetPhoto,m=meta.state.media_assets.find(x=>x.id===id);const url=await photoUrlFor(m);if(img.isConnected&&url)img.src=url}
}
function observationPhotoFields(original){
 if(!observationPhotosReady(original?.pet_id||currentPet()?.id))return '';
 const list=observationPhotos(original);
 return '<fieldset class="observation-photos"><legend>附照片（可略過，最多 '+OBS_PHOTO_MAX+' 張）</legend><p class="smallprint">例如便便、皮膚、傷口的樣子，看診時給獸醫參考。'+(meta.mode==='guest'?'照片只存在這台裝置，也會出現在相簿。':'照片存在你的私人雲端相簿，家人共享時家人也看得到。')+'</p>'+
  (list.length?'<div class="obs-photo-row">'+list.map(m=>'<figure data-obs-photo="'+esc(m.id)+'"><img alt="觀察照片（點一下放大）" tabindex="0" role="button" data-obs-thumb="'+esc(m.id)+'"'+(meta.photoUrls[m.id]?' src="'+esc(meta.photoUrls[m.id])+'"':'')+'><button type="button" class="mini-button" data-action="observationPhotoDetach" data-id="'+esc(m.id)+'">移出</button></figure>').join('')+'</div>':'')+
  '<input class="input" type="file" name="obs_photos" accept="image/jpeg,image/png,image/webp" multiple aria-label="選擇觀察照片"><p class="smallprint" data-obs-photo-count></p></fieldset>';
}
async function loadObservationThumbs(form){
 const c=form?._observationContext;if(!c)return;
 for(const m of observationPhotos(c.original)){
  const url=await photoUrlFor(m);if(!observationContextAlive(c)||!form.isConnected)return;
  const img=form.querySelector('[data-obs-thumb="'+CSS.escape(m.id)+'"]');if(img&&url)img.src=url;
 }
}
function observationPhotoPlan(form,c){
 if(!observationPhotosReady(c.petId))return {files:[],detach:[]};
 const files=[...(form.elements.obs_photos?.files||[])],detach=[...(form._obsDetach||[])],kept=observationPhotos(c.original).filter(m=>!detach.includes(m.id)).length;
 if(kept+files.length>OBS_PHOTO_MAX)throw Error('每筆觀察最多 '+OBS_PHOTO_MAX+' 張照片；目前會有 '+(kept+files.length)+' 張');
 for(const f of files)if(!OBS_PHOTO_TYPES.includes(f.type)||f.size>5*1024*1024)throw Error('照片請選 JPG、PNG 或 WebP，每張不超過 5 MB');
 return {files,detach};
}
async function applyObservationPhotos(c,row,plan){
 if(!row||!plan.files.length&&!plan.detach.length)return '';
 if(c.mode==='cloud'){
  let failed=0,detached=0;
  for(const id of plan.detach){if(!observationContextAlive(c)){failed++;continue}try{await write('media_assets',{observation_id:null},'update',id);detached++}catch{failed++}}
  for(const f of plan.files){if(!observationContextAlive(c)){failed++;continue}try{await savePhoto(f,null,c.petId,{observation_id:row.id})}catch(e){failed++;if(/limit reached/i.test(String(e?.message||'')))break}}
  return failed?'；'+failed+' 張照片未完成（附加或移出），可再編輯重試':'';
 }
 if(plan.detach.length){const previous=meta.state.media_assets.slice();meta.state.media_assets=previous.map(m=>plan.detach.includes(m.id)&&m.observation_id===row.id?{...m,observation_id:null}:m);try{saveGuest()}catch(e){meta.state.media_assets=previous;return '；移出照片未完成'}}
 let failed=0;
 for(const f of plan.files){if(!observationContextAlive(c)){failed++;continue}try{await savePhoto(f,null,c.petId,{observation_id:row.id})}catch{failed++}}
 return failed?'；'+failed+' 張照片未存入，可再編輯補上':'';
}
function syncObservationInputs(form){
 const status=form.elements.status?.value,absent=['unobserved','unknown'].includes(status),zero=status==='none'||status==='refused';
 form.querySelectorAll('[data-observation-attribute]').forEach(input=>{input.disabled=['unobserved','unknown','none'].includes(status);if(input.disabled)input.value=''});
 for(const name of ['amount','event_count']){const input=form.elements[name];if(!input)continue;
  const wasDisabled=input.disabled;input.disabled=absent||zero;if(wasDisabled&&!input.disabled)input.value='';if(input.disabled)input.value=name==='event_count'&&status==='none'?'0':'';
 }
}
function parseObservationForm(form,c){
 const v=Object.fromEntries(new FormData(form)),date=v.occurred_on,time=v.event_time;
 if(!validDate(date)||!TIME_RE.test(time||''))throw Error('請填寫有效日期與時間');
 let stamp,offset;
 if(c.original){offset=c.original.utc_offset_minutes;stamp=date===c.original.occurred_on&&time===observationTime(c.original)?Date.parse(c.original.occurred_at):Date.parse(date+'T'+time+':00Z')-offset*60000}
 else{
  const d=new Date(date+'T'+time+':00');
  if(localDate(d)!==date||String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')!==time)throw Error('這個時間因時區調整而不存在，請核對事件時間');
  stamp=d.getTime();offset=-d.getTimezoneOffset();
 }
 if(!Number.isFinite(stamp)||stamp>Date.now())throw Error('觀察事件不可填未來時間');
 let note=String(v.note||'').trim();
 const brand=c.kind==='appetite'?String(v.food_brand||'').trim():'';
 if(brand&&(brand.length>80||/[\r\n\u0000-\u001f]/u.test(brand)))throw Error('品牌名稱格式不正確');
 const headers=(OBS_ATTRIBUTES[c.kind]||[]).map(([key,label,values])=>{const value=v[key]||'';if(value&&!values.includes(value))throw Error('分類選項不正確');return value?label+'：'+value:''}).filter(Boolean);note=[...(brand?['品牌：'+brand]:[]),...headers,note].filter(Boolean).join('\n');
 const amount=String(v.amount||'').trim(),count=String(v.event_count||'').trim();
 if(amount&&!/^\d+(?:\.\d{1,2})?$/.test(amount)||count&&!/^\d+$/.test(count))throw Error('數量最多兩位小數，次數需為整數');
 return validateObservation({kind:c.kind,status:v.status,occurred_at:new Date(stamp).toISOString(),occurred_on:date,utc_offset_minutes:offset,
  amount:amount?Number(amount):null,unit:amount?OBSERVATIONS[c.kind].unit:null,event_count:OBSERVATIONS[c.kind].count&&v.status==='none'?0:count?Number(count):null,
  food_type:String(v.food_type||'').trim(),note,revision:c.original?.revision||1});
}
async function writeObservation(c,values,operation='insert'){
 if(!observationContextAlive(c)||!observationsReady())throw Error('帳號或毛孩已切換，請重新開啟記錄');
 if(meta.busy||meta.exporting||meta.restoring)throw Error('正在處理其他紀錄，請稍後重試');
 if(meta.mode==='cloud'&&(meta.cloudStatus!=='ready'||navigator.onLine===false))throw Error('請連線並重新讀取雲端後重試；這次尚未確認保存');
 meta.busy=true;
 try{
  if(c.mode==='guest'){
   const previous=meta.state.health_observations.slice(),existing=previous.find(r=>r.id===c.id),now=new Date().toISOString();
   if(operation!=='insert'&&(!existing||existing.pet_id!==c.petId||existing.revision!==c.original.revision||!observationSame(existing,c.original)))throw Error('紀錄已被修改，請關閉並重新讀取後確認');
   if(operation==='insert'&&existing){if(observationSame(existing,values)&&existing.pet_id===c.petId)return existing;throw Error('這次記錄已保存且內容不同，請重新讀取後確認')}
   const row=operation==='insert'?{...values,id:c.id,pet_id:c.petId,recorded_by:null,revision:1,created_at:now,updated_at:now}:operation==='update'?{...existing,...values,revision:existing.revision+1,updated_at:now}:existing;
   const previousMedia=meta.state.media_assets;
   try{meta.state.health_observations=operation==='delete'?previous.filter(r=>r.id!==c.id):operation==='update'?previous.map(r=>r.id===c.id?row:r):[...previous,row];
    if(operation==='delete'&&previousMedia.some(m=>m.observation_id===c.id))meta.state.media_assets=previousMedia.map(m=>m.observation_id===c.id?{...m,observation_id:null}:m);saveGuest()}
   catch(error){meta.state.health_observations=previous;meta.state.media_assets=previousMedia;throw error}
   return {...row};
  }
  sharedGuard('health_observations',operation,c.petId,c.original);
  const client=await getClient();if(!observationContextAlive(c))throw Error('帳號或毛孩已切換，未送出這次操作');
  let result;
  if(operation==='insert'){
   const payload={...values,id:c.id,pet_id:c.petId,owner_id:petOwnerOf(c.petId),recorded_by:c.owner};delete payload.revision;
   result=await client.from('health_observations').insert(payload).select().single();
   if(!observationContextAlive(c))throw Error('帳號或毛孩已切換，請回原帳號核對結果');
   if(result.error?.code==='23505'){
    result=await client.from('health_observations').select('*').eq('id',c.id).eq('owner_id',petOwnerOf(c.petId)).eq('pet_id',c.petId).single();
    if(!result.error&&(!result.data||!observationSame(result.data,values)))throw Error('這次記錄已保存且內容不同，請重新讀取後確認，勿重複新增');
   }
  }else{
   const payload={...values};delete payload.revision;
   let q=operation==='delete'?client.from('health_observations').delete():client.from('health_observations').update(payload);
   result=await q.eq('id',c.id).eq('owner_id',petOwnerOf(c.petId)).eq('pet_id',c.petId).eq('revision',c.original.revision).select().single();
  }
  if(!observationContextAlive(c))throw Error('帳號或毛孩已切換，請回原帳號核對結果');
  if(result.error||!result.data)throw Error(operation==='insert'?'尚未確認雲端保存；輸入已保留，可重試，重試會核對同一筆紀錄':'紀錄可能已在其他裝置修改；請重新讀取後確認，未覆寫新內容');
  return result.data;
 }finally{meta.busy=false}
}
async function afterObservationWrite(c,form,success){
 if(!observationContextAlive(c))return;
 if(c.mode==='cloud'){
  try{await loadCloud()}catch{if(observationContextAlive(c)){if(form?.isConnected)close();toast('雲端操作已完成，但重新讀取失敗；請勿重複新增，稍後重新讀取')}return}
 }
 if(!observationContextAlive(c))return;
 if(form?.isConnected)close();render();toast(success);
}
function observationUndoNotice(){
 const u=meta.observationUndo,list=u?.batch||(u?[u]:[]);if(!u||!observationContextAlive(u)||!list.some(x=>observationRows().some(r=>r.id===x.id)))return '';
 return '<div class="card-note observation-saved" role="status">'+esc(list.map(x=>x.original?.food_type||OBSERVATIONS[x.kind].label).join('、'))+' 已記錄。<button class="mini-button" data-action="observationUndo">'+(list.length>1?'復原這次 '+list.length+' 項':'復原這筆觀察')+'</button></div>';
}
/* Device-local reminders are separate from cloud records and system notifications. */
function dailyReminderKey(){return 'pawdays-daily-reminder:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet()?.id||''])}
function dailyReminderSettings(){
 const all=Object.keys(OBSERVATIONS),fallback={enabled:false,time:'20:00',kinds:all};
 try{const p=JSON.parse(localStorage.getItem(dailyReminderKey())||'null');return {enabled:p?.enabled===true,time:TIME_RE.test(p?.time||'')?p.time:'20:00',kinds:Array.isArray(p?.kinds)?all.filter(k=>p.kinds.includes(k)):all}}catch{return fallback}
}
function dailyMissing(){const rows=observationRows('',currentPet(),localDate()),kinds=dailyReminderSettings().kinds;return Object.entries(OBSERVATIONS).filter(([kind])=>kinds.includes(kind)&&!rows.some(r=>r.kind===kind&&observationKnown(r)))}
function dailyReminderDue(){if(isMemorialPet(currentPet()))return false;const p=dailyReminderSettings(),now=new Date(),time=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');return p.enabled&&time>=p.time&&dailyMissing().length>0}
function reminderKindLabel(kind){return uiCopy(OBSERVATIONS[kind]?.label||kind,({appetite:'Appetite',water:'Water',stool:'Stool',urine:'Urine',vomit:'Vomiting',energy:'Energy'})[kind]||kind)}
function dailyReminderBanner(){
 if(!dailyReminderDue())return '';
 return '<div class="card-note" role="status">⏰ '+esc(uiCopy('今日仍有待觀察項目：','Still to observe today: '))+dailyMissing().map(([kind])=>esc(reminderKindLabel(kind))).join(uiCopy('、',', '))+' <button type="button" class="mini-button" data-action="dailyMissing">'+esc(uiCopy('前往記錄','Record observations'))+'</button></div>';
}
function dailyReminderModal(){
 const p=dailyReminderSettings();
 return modal(uiCopy('今日記錄提醒','Daily observation reminders'),
 '<p class="smallprint">'+esc(uiCopy('設定只保留在這台裝置，依帳號與毛孩分開。App 內提示只在開啟 PawDays 時顯示。','Settings stay on this device, separately for each account and pet. In-app reminders appear only while PawDays is open.'))+' '+esc(pushStatusText())+'</p><form data-form="dailyReminder"><input type="hidden" name="reminder_key" value="'+esc(dailyReminderKey())+'">'+
 '<label class="reminder-toggle"><span>'+esc(uiCopy('啟用 App 內提醒','Enable in-app reminders'))+'</span><input type="checkbox" role="switch" name="enabled"'+(p.enabled?' checked':'')+'></label>'+field(uiCopy('每日提醒時間','Daily reminder time'),'reminder_time','time','required value="'+p.time+'"')+
 '<fieldset class="reminder-kinds"><legend>'+esc(uiCopy('要提醒哪些項目','What to remind me about'))+'</legend>'+Object.entries(OBSERVATIONS).map(([k,spec])=>'<label><input type="checkbox" name="remind_'+k+'"'+(p.kinds.includes(k)?' checked':'')+'> '+spec.emoji+' '+esc(reminderKindLabel(k))+'</label>').join('')+'</fieldset>'+
 '<p class="caption">'+esc(uiCopy('只把勾選的項目放進提醒與今日待辦；隱藏卡片不會更改這裡。','Only selected items appear in reminders and today’s tasks. Hiding a card does not change these choices.'))+'</p><div class="sheet-savebar"><button type="submit" class="button wide">'+esc(uiCopy('儲存設定','Save settings'))+'</button><button type="submit" class="button outline wide" data-with-calendar="1">'+esc(uiCopy('儲存並加入行事曆','Save and add to calendar'))+'</button></div></form>'+
 '<button type="button" class="button outline wide" data-action="dailyMissing">'+esc(uiCopy('查看今日待觀察項目','View today’s missing observations'))+'</button><p class="smallprint">'+esc(uiCopy('「儲存並加入行事曆」會先保存這次設定，再準備 30 天提醒。系統通知：未確認。需在行事曆預覽按加入，並檢查提醒與系統設定。行事曆無法依填報自動取消，已填完仍會提醒；修改時間、停用或重複匯入前，請先自行刪除舊行程。雲端帳號也可在「帳號與資料安全 › 背景通知」開啟 App 關閉時的通知。','“Save and add to calendar” saves these settings and prepares 30 days of reminders. System notification delivery has not been verified. Add the events from the calendar preview, then check your calendar alerts and system settings. Completing an observation does not cancel calendar events. Remove old events before changing the time, disabling reminders or importing again. Cloud accounts can also enable notifications while the app is closed in Account and data safety › Background notifications.'))+'</p>');
}
function dailyMissingModal(){
 const missing=dailyMissing();
 return modal(uiCopy('今日待觀察項目','Today’s missing observations'),'<p class="smallprint">'+esc(uiCopy('未填報、未觀察或不確定仍會列在這裡；不表示異常，也不要求為了完成進度填入正常。','Items with no record, “not observed” or “uncertain” stay here. This does not mean anything is wrong. Do not record a normal result just to complete the list.'))+'</p>'+
 (missing.length?missing.map(([kind,spec])=>'<button type="button" class="button outline wide" data-action="observation" data-id="'+kind+'">'+spec.emoji+' '+esc(reminderKindLabel(kind))+' · '+esc(uiCopy('前往記錄','Record'))+'</button>').join(''):'<div class="card-note">'+esc(dailyReminderSettings().kinds.length?uiCopy('今天所選項目都有明確觀察紀錄。','All selected items have an observation recorded today.'):uiCopy('尚未選擇要提醒的項目。','No reminder items selected yet.'))+'</div>'));
}
function groomingTile(){
 const last=owned('diary_entries').filter(d=>String(d.note||'').startsWith('美容／護理｜')).sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on))[0];
 const what=last?String(last.note).slice(6).split(/\n/)[0]:'';
 return '<button type="button" class="panel panel-button observation-group grooming" data-action="groomingMenu"><strong>✂️ 美容護理 <span class="record-plus" aria-hidden="true">＋</span></strong><span class="desc">'+esc(last?'上次 '+what+' · '+mdText(last.occurred_on):'還沒有紀錄')+'</span><span class="observation-last">洗澡、剪指甲、刷牙、梳毛</span></button>';
}
function observationToday(){
 if(!observationsReady())return '<section class="daily-observations">'+section('日常觀察')+'<p class="smallprint">雲端日常觀察待升級開通；既有健康紀錄仍可使用。</p></section>';
 const rows=observationRows('',currentPet(),localDate()),filled=new Set(rows.map(r=>r.kind)),prefs=trackerPrefs(),groups=Object.entries(OBS_GROUPS).filter(([,g])=>g.kinds.some(k=>!prefs.hidden.includes(k))).sort((a,b)=>Math.min(...a[1].kinds.map(k=>prefs.order.indexOf(k)))-Math.min(...b[1].kinds.map(k=>prefs.order.indexOf(k))));
 return '<section class="daily-observations" aria-label="今日觀察">'+section('日常觀察','dailyReminder',uiCopy('⏰ 提醒設定','⏰ Reminder settings'))+dailyReminderBanner()+'<p class="caption">今天已有填報 '+filled.size+' / 6 項</p><div class="observation-grid">'+groups.map(([key,g])=>{const latest=rows.find(r=>g.kinds.includes(r.kind));return '<button type="button" class="panel panel-button observation-group '+key+'" data-action="observationGroup" data-id="'+key+'"><strong>'+g.emoji+' '+g.label+' <span class="record-plus" aria-hidden="true">＋</span></strong><span class="desc">'+esc(latest?OBSERVATIONS[latest.kind].label+' · '+observationStatus(latest)+' · '+observationTime(latest):'今日尚未記錄')+'</span><span class="observation-last">'+esc(key==='diet'?'喝水、乾糧、罐頭、零食':key==='elimination'?'便便、尿尿與排泄狀態':'嘔吐（毛球、黃水…）與精神')+'</span></button>'}).join('')+groomingTile()+'</div><button type="button" class="button outline wide" data-action="recordRecommendations">＋ 新增紀錄 · 常用推薦</button><div class="two-buttons"><button type="button" class="button outline" data-action="trackerSettings">⚙️ 管理卡片</button><button type="button" class="button outline" data-action="healthAssessment">📋 健康評估表</button></div>'+'<button type="button" class="button outline wide" data-action="observationTrends">📊 日常觀察趨勢</button><button type="button" class="button outline wide" data-action="observationTemplateManage">★ 常用觀察範本</button>'+'<button type="button" class="button outline wide" data-action="customTrackers">＋ 自訂追蹤 · 數值、勾選、時間、文字</button>'+observationUndoNotice()+'</section>';
}

/* Quick observation templates are device-local, per account and pet. They do not change history. */
function observationTemplateKey(){
 return 'pawdays-observation-templates:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet()?.id||'']);
}
function observationTemplates(){
 try{
  const values=JSON.parse(localStorage.getItem(observationTemplateKey())||'[]');
  if(!Array.isArray(values)||values.length>20)return [];
  return values.filter(t=>t&&typeof t.id==='string'&&typeof t.label==='string'&&
   t.values&&Object.hasOwn(OBSERVATIONS,t.values.kind)&&
   OBSERVATIONS[t.values.kind].choices.some(([status])=>status===t.values.status));
 }catch{return []}
}
function saveObservationTemplates(templates){
 if(!currentPet())throw Error('請先選擇毛孩');
 if(templates.length>20)throw Error('每隻毛孩最多保存 20 個常用範本');
 try{localStorage.setItem(observationTemplateKey(),JSON.stringify(templates))}
 catch{throw Error('裝置無法保存常用範本，請先檢查空間')}
}
function observationTemplateValues(r){
 return {kind:r.kind,status:r.status,food_type:r.food_type||'',amount:r.amount??null,
  unit:r.unit??null,event_count:r.event_count??null,note:r.note||''};
}
function observationTemplateSave(recordId){
 const source=observationRows().find(r=>r.id===recordId);
 if(!source)throw Error('找不到目前毛孩的原紀錄');
 const templates=observationTemplates(),values=observationTemplateValues(source);
 if(templates.some(item=>JSON.stringify(observationTemplateValues(item.values))===JSON.stringify(values))){toast('這個常用範本已經存在');return}
 if(templates.length>=20)throw Error('常用範本已達上限，請先移除不用的範本');
 const label=(OBSERVATIONS[source.kind].label+(source.food_type?' · '+source.food_type:'')+
  (foodBrandParts(source).brand?' · '+foodBrandParts(source).brand:'')).slice(0,60);
 saveObservationTemplates([...templates,{id:uuid(),label,values}]);
 toast('已存成此裝置的常用範本；原紀錄沒有改動');
}
function observationTemplateManage(){
 const templates=observationTemplates();
 modal('常用觀察範本','<p class="smallprint">範本只儲存在目前裝置、帳號與毛孩。點「再記一次」會使用現在時間建立新紀錄，成功後可撤回，不會修改舊紀錄。</p>'+
  (templates.length?templates.map(t=>'<div class="entry"><div class="entry-text"><strong>'+
   esc(t.label)+'</strong><small>'+esc(observationStatus(t.values))+'</small></div>'+
   '<div class="entry-end"><button type="button" class="mini-button" data-action="observationTemplateRepeat" data-id="'+esc(t.id)+'">再記一次</button>'+
   '<button type="button" class="mini-button" data-action="observationTemplateRemove" data-id="'+esc(t.id)+'">移除</button></div></div>').join(''):
   '<p class="caption">尚未保存範本。可到下方「觀察歷史」，從既有紀錄直接加入。</p>'));
}
async function observationQuickRecord(data,key){
 const p=currentPet();if(!p)throw Error('請先選擇毛孩');
 if(meta.quickObservationWorking)return;
 const scope=JSON.stringify([meta.mode,meta.user?.id||null,p.id]);
 let pending=meta.quickObservationPending;
 if(!pending||pending.scope!==scope||pending.key!==key){
  const now=new Date();
  const values={...data,occurred_at:now.toISOString(),occurred_on:localDate(now),
   utc_offset_minutes:-now.getTimezoneOffset(),revision:1};
  validateObservation(values);
  pending={scope,key,values,context:{mode:meta.mode,owner:meta.user?.id||null,petId:p.id,
    id:uuid(),original:null,kind:data.kind}};
  meta.quickObservationPending=pending;
 }
 meta.quickObservationWorking=true;
 try{
  const saved=await writeObservation(pending.context,pending.values,'insert');
  if(!observationContextAlive(pending.context))return;
  meta.quickObservationPending=null;
  meta.observationUndo={...pending.context,original:{...saved}};
  if(key.startsWith('template:')&&meta.modal==='常用觀察範本')close();
  await afterObservationWrite(pending.context,null,'已再記一筆'+OBSERVATIONS[data.kind].label+'；可從日常觀察復原');
 }finally{meta.quickObservationWorking=false}
}

function observationHistoryContext(){
 const scope=trackerKey();
 if(meta.observationHistoryScope!==scope){
  meta.observationHistoryScope=scope;meta.observationHistoryMode='all';
  meta.observationHistoryDate=localDate();meta.observationHistoryHour='';
  meta.observationKindFilter='';meta.observationLimit=20;
 }
 return {mode:meta.observationHistoryMode||'all',date:meta.observationHistoryDate||localDate(),hour:meta.observationHistoryHour||''};
}
// Sum only recorded values from the same observation kind, food and physical unit.
// Unknown/unobserved/blank entries never become numeric zero.
function observationDailyTotals(rows){
 const groups=new Map();
 for(const r of rows){
  if(!observationKnown(r))continue;
  const unit=r.amount!=null?r.unit:(r.event_count!=null?'次':null);
  const value=unit==='次'?Number(r.event_count):Number(r.amount);
  if(!unit||!Number.isFinite(value)||value<0)continue;
  const brand=foodBrandParts(r).brand;
  const label=OBSERVATIONS[r.kind].label+(r.kind==='appetite'?' · '+(r.food_type||'未分類')+(brand?' · '+brand:''):'');
  const key=JSON.stringify([r.kind,r.kind==='appetite'?r.food_type||'':null,r.kind==='appetite'?brand:null,unit]);
  const total=groups.get(key)||{label,unit,value:0,count:0};
  total.value+=value;total.count++;groups.set(key,total);
 }
 if(!groups.size)return '<p class="caption">本日沒有可加總的已填份量或次數；未知資料不補零。</p>';
 return '<div class="observation-daily-totals" aria-label="本日已填紀錄小計">'+
  [...groups.values()].map(g=>'<p class="caption" data-observation-total>'+esc(g.label)+'：'+esc(Number(g.value.toFixed(2)))+' '+esc(g.unit)+'（'+g.count+' 筆已填）</p>').join('')+
  '<p class="caption">僅合計已填數值；不同項目、食物、單位分開，不推估全天總量。</p></div>';
}
function observationHistory(){
 if(!observationsReady())return '';
 const view=observationHistoryContext(),kind=meta.observationKindFilter||'';
 const source=observationRows(kind),byDate=view.mode==='all'?source:source.filter(r=>r.occurred_on===view.date);
 const all=view.mode==='hour'&&view.hour?byDate.filter(r=>observationTime(r).slice(0,2)===view.hour):byDate;
 const rows=all.slice(0,meta.observationLimit||20);
 const details=r=>row(OBSERVATIONS[r.kind].emoji,OBSERVATIONS[r.kind].label+' · '+observationDetail(r),
  r.occurred_on+' '+observationTime(r)+' ('+observationZone(r.utc_offset_minutes)+') · '+(recorderName(r)?'記錄：'+recorderName(r):r.recorded_by?'本人記錄':'本機記錄')+(observationPhotos(r).length?' · 📷 '+observationPhotos(r).length+' 張':''),
  editButton('editObservation',r.id)+
  '<button type="button" class="mini-button" data-action="observationTemplateSave" data-id="'+esc(r.id)+'">存範本</button>'+
  '<button type="button" class="mini-button" data-action="observationQuickRepeat" data-id="'+esc(r.id)+'">再記</button>');
 let history='';
 if(view.mode==='day'){
  history='<div data-obs-day="'+esc(view.date)+'">'+observationDailyTotals(byDate)+rows.map(details).join('')+'</div>';
 }else if(view.mode==='hour'){
  const buckets=new Map();
  for(const r of rows){const hour=observationTime(r).slice(0,2),items=buckets.get(hour)||[];items.push(r);buckets.set(hour,items)}
  history=observationDailyTotals(byDate)+[...buckets].map(([hour,items])=>
   '<div data-obs-hour="'+esc(hour)+'"><h4>'+esc(hour)+':00–'+esc(hour)+':59</h4>'+items.map(details).join('')+'</div>').join('');
 }else history=rows.map(details).join('');
 return '<section class="observation-history">'+section('觀察歷史')+
  '<label class="field" for="observation-filter">觀察類型</label><select class="input" id="observation-filter" data-observation-filter>'+
  editOptions([['','全部觀察'],...Object.entries(OBSERVATIONS).map(([k,v])=>[k,v.label])],kind)+'</select>'+
  '<div class="segmented" aria-label="觀察歷史瀏覽方式">'+
  [['all','全部紀錄'],['day','按日期'],['hour','按小時']].map(([mode,label])=>'<button type="button" class="'+(view.mode===mode?'on':'')+'" aria-pressed="'+(view.mode===mode)+'" data-action="observationHistoryMode" data-id="'+mode+'">'+label+'</button>').join('')+'</div>'+
  (view.mode==='all'?'':'<label class="field" for="observation-history-date">紀錄日期</label><input class="input" type="date" id="observation-history-date" data-observation-date max="'+localDate()+'" value="'+esc(view.date)+'">')+
  (view.mode==='hour'?'<label class="field" for="observation-history-hour">時段</label><select class="input" id="observation-history-hour" data-observation-hour>'+
    editOptions([['','全部時段'],...Array.from({length:24},(_,h)=>[String(h).padStart(2,'0'),String(h).padStart(2,'0')+':00–'+String(h).padStart(2,'0')+':59'])],view.hour)+'</select>':'')+
  '<p class="caption" data-observation-count>符合條件 '+all.length+' 筆'+(view.mode==='all'?'':' · '+esc(view.date))+'</p>'+
  (rows.length?history:empty('這個條件沒有觀察紀錄；未填報不會補成正常。'))+
  (rows.length<all.length?'<button type="button" class="button secondary wide" data-action="observationMore">查看更多（目前 '+rows.length+' / '+all.length+' 筆）</button>':'')+'</section>';
}
/* Vet-facing brief: one line per item, counts only. Full detail stays in history / assessment. */
function observationBriefLines(from=addDays(localDate(),-6),to=localDate()){
 const total=dayNumber(to)-dayNumber(from)+1,all=observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to);
 const md=d=>Number(d.slice(5,7))+'/'+Number(d.slice(8,10)),lines=['【最近 '+total+' 天日常觀察（'+md(from)+'–'+md(to)+'）】'];
 if(!observationsReady())return [...lines,'雲端資料庫版本較舊，日常觀察暫不列入。'];
 const count=values=>{const m=new Map();values.filter(Boolean).forEach(v=>m.set(v,(m.get(v)||0)+1));return [...m].sort((a,b)=>b[1]-a[1]).map(([v,n])=>v+' '+n).join('、')};
 const changes={appetite:['left','refused'],water:['less','more','none'],stool:['soft','liquid','hard','none'],urine:['less','more','none'],vomit:['happened'],energy:['tired']};
 const empty=[],different=[];
 Object.entries(OBSERVATIONS).forEach(([kind,spec])=>{
  const rows=all.filter(r=>r.kind===kind);if(!rows.length){empty.push(spec.label);return}
  const days=new Set(rows.map(r=>r.occurred_on)).size,known=rows.filter(observationKnown),parts=[days+'/'+total+' 天有記錄'];
  if(kind==='appetite'){const foods=[...new Set(rows.map(r=>r.food_type||'未填食物'))];parts.push(foods.map(f=>f+' '+count(rows.filter(r=>(r.food_type||'未填食物')===f).map(observationStatus))).join('；'))}else parts.push(count(rows.map(observationStatus)))
  if(spec.unit){const a=known.filter(r=>r.amount!=null);if(a.length)parts.push('已填 '+Number(a.reduce((n,r)=>n+Number(r.amount),0).toFixed(2))+' '+spec.unit)}
  if(spec.count){const c=known.filter(r=>r.event_count!=null);if(c.length)parts.push('共 '+c.reduce((n,r)=>n+Number(r.event_count),0)+' 次')}
  const attrs=(OBS_ATTRIBUTES[kind]||[]).map(([key])=>count(known.map(r=>observationAttributes(r).attrs[key]))).filter(Boolean);parts.push(...attrs);
  lines.push('• '+spec.label+'：'+parts.filter(Boolean).join('｜'));
  const dd=new Set(known.filter(r=>changes[kind].includes(r.status)).map(r=>r.occurred_on)).size;if(dd)different.push(spec.label+' '+dd+' 天');
 });
 if(empty.length)lines.push('• 沒有記錄：'+empty.join('、'));
 if(different.length)lines.push('和平常不同的天數：'+different.join('、'));
 const notes=all.map(r=>observationAttributes(r).note).filter(Boolean),top=[...new Set(notes)].slice(0,3);
 if(top.length)lines.push('飼主備註：'+top.map(n=>n.slice(0,40)+(n.length>40?'…':'')).join('；'));
 lines.push('（沒有記錄不代表正常；逐筆時間見 App「健康 → 觀察歷史」）');
 return lines;
}
function observationSummaryLines(from=addDays(localDate(),-6),to=localDate()){
 const total=dayNumber(to)-dayNumber(from)+1,all=observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to),lines=['【日常觀察統計 '+from+' ～ '+to+'】','依事件原日期彙整；狀態以筆數統計，次數與份量僅加總已填數值，不推估全天總量。未填報、未觀察、不確定均不視為正常。'];
 if(!observationsReady())return [...lines,'雲端資料庫版本較舊，日常觀察暫不列入。'];
 const frequencies=values=>{const counts=new Map();values.filter(Boolean).forEach(v=>counts.set(v,(counts.get(v)||0)+1));return [...counts].map(([v,n])=>v+' '+n+' 筆').join('、')};
 Object.entries(OBSERVATIONS).forEach(([kind,spec])=>{
  const rows=all.filter(r=>r.kind===kind),days=new Set(rows.map(r=>r.occurred_on)),known=rows.filter(observationKnown),observed=new Set(known.map(r=>r.occurred_on)),missing=[];
  if(total<=31)for(let i=0;i<total;i++){const day=addDays(from,i);if(!days.has(day))missing.push(day)}
  lines.push('• '+spec.label+'：'+rows.length+' 筆；有填報 '+days.size+'/'+total+' 天，明確觀察 '+observed.size+'/'+total+' 天；未填報日期：'+(total<=31?(missing.join('、')||'無'):(total-days.size)+' 天'));
  lines.push('  狀態分布：'+(frequencies(rows.map(observationStatus))||'尚無資料'));
  if(spec.unit){const amounts=known.filter(r=>r.amount!=null),sum=amounts.reduce((n,r)=>n+Number(r.amount),0);lines.push('  已記錄份量合計：'+(amounts.length?Number(sum.toFixed(2))+' '+spec.unit:'未知')+'（有填份量 '+amounts.length+' / '+known.length+' 筆明確觀察）')}
  if(spec.count){const counts=known.filter(r=>r.event_count!=null),sum=counts.reduce((n,r)=>n+Number(r.event_count),0);lines.push('  已記錄次數合計：'+(counts.length?sum+' 次':'未知')+'（有填次數 '+counts.length+' / '+known.length+' 筆明確觀察）')}
  if(kind==='appetite'){
   const groups=new Map();
   for(const r of rows){const food=r.food_type||'未分類',brand=foodBrandParts(r).brand,label=food+(brand?' · '+brand:''),group=groups.get(label)||[];
    group.push(r);groups.set(label,group)}
   lines.push('  食物／品牌分布：'+([...groups].map(([label,rs])=>{
    const quant=rs.filter(r=>observationKnown(r)&&r.amount!=null&&r.unit==='g');
    return label+' '+rs.length+' 筆'+(quant.length?'，已填 '+Number(quant.reduce((n,r)=>n+Number(r.amount),0).toFixed(2))+' g':'，份量未知');
   }).join('；')||'無'));
  }
  (OBS_ATTRIBUTES[kind]||[]).forEach(([key,label])=>{lines.push('  '+label+'：'+(frequencies(known.map(r=>observationAttributes(r).attrs[key]||'未分類'))||'尚無資料'))});
  const notes=rows.map(r=>observationAttributes({...r,note:foodBrandParts(r).note}).note).filter(Boolean),distinct=[...new Set(notes)];if(distinct.length)lines.push('  飼主備註重點：'+distinct.slice(0,5).map(note=>note.slice(0,160)+(note.length>160?'…':'')+'（'+notes.filter(n=>n===note).length+' 筆）').join('；')+(distinct.length>5?'；另 '+(distinct.length-5)+' 種備註請查觀察歷史':''));
 });return lines;
}

/* Descriptive owner observations only; never a diagnostic score. */
function healthAssessmentData(from,to){
 const total=dayNumber(to)-dayNumber(from)+1;
 const changes={appetite:['left','refused'],water:['less','more','none'],stool:['soft','liquid','hard','none'],urine:['less','more','none'],vomit:['happened'],energy:['tired']};
 return Object.entries(OBSERVATIONS).map(([kind,spec])=>{
  const rows=observationRows(kind).filter(r=>r.occurred_on>=from&&r.occurred_on<=to),known=rows.filter(observationKnown),days=new Set(rows.map(r=>r.occurred_on));
  const changed=known.filter(r=>changes[kind].includes(r.status)),missing=[];
  for(let i=0;i<total;i++){const day=addDays(from,i);if(!days.has(day))missing.push(day)}
  const counts=spec.choices.map(([value,label])=>{const n=rows.filter(r=>r.status===value).length;return n?label+' '+n+' 筆':''}).filter(Boolean).join('、');
  return {kind,spec,rows,known,changed,missing,days:days.size,total,counts};
 });
}
function trendMetrics(kind){const spec=OBSERVATIONS[kind];return [['records','明確填報筆數'],['changed','有變化的填報筆數'],...(spec?.count?[['events','已填次數']]:[]),...(spec?.unit?[['amount','已填數量（'+spec.unit+'）']]:[])]}
function observationTrendData(kind,from,to,metric='records'){
 if(!Object.hasOwn(OBSERVATIONS,kind)||!validRecordDate(from)||!validRecordDate(to)||from>to||dayNumber(to)-dayNumber(from)>30||!trendMetrics(kind).some(([k])=>k===metric))throw Error('請選擇有效項目、統計方式與最多 31 天的日期範圍');
 const source=healthAssessmentData(from,to).find(d=>d.kind===kind),days=[];
 for(let i=0;i<source.total;i++){const date=addDays(from,i),rows=source.rows.filter(r=>r.occurred_on===date),known=rows.filter(observationKnown),measured=known.filter(r=>metric==='amount'?r.amount!=null:metric==='events'?r.event_count!=null:true);let value=null;
  if(known.length){if(metric==='records')value=known.length;else if(metric==='changed')value=source.changed.filter(r=>r.occurred_on===date).length;else if(measured.length)value=measured.reduce((n,r)=>n+Number(metric==='amount'?r.amount:r.event_count),0)}
  days.push({date,value,known:known.length,unknown:rows.length-known.length,measured:measured.length,partial:['amount','events'].includes(metric)&&measured.length<known.length});
 }
 return {kind,from,to,metric,days,unit:metric==='amount'?OBSERVATIONS[kind].unit:metric==='events'?'次':'筆',total:days.reduce((n,d)=>n+(d.value??0),0),covered:days.filter(d=>d.value!=null).length};
}
function observationTrendGraph(data){
 const width=300/data.days.length,max=Math.max(1,...data.days.map(d=>d.value??0)),bars=data.days.map((d,i)=>{const x=40+i*width+width/2,y=d.value==null?146:146-d.value/max*112,label=d.date+'：'+(d.value==null?'未填／未確定':d.value+' '+data.unit)+(d.partial?'，仍有未填數量':'');return d.value==null?'<text x="'+x+'" y="146" text-anchor="middle" class="trend-missing" aria-label="'+esc(label)+'">？</text>':d.value===0?'<circle cx="'+x+'" cy="146" r="3" class="trend-bar"><title>'+esc(label)+'</title></circle>':'<rect x="'+(x-width*.32)+'" y="'+y+'" width="'+width*.64+'" height="'+(146-y)+'" rx="2" class="trend-bar"><title>'+esc(label)+'</title></rect>'}).join('');
 return '<svg class="observation-trend-chart" viewBox="0 0 360 180" role="img" aria-label="'+esc(OBSERVATIONS[data.kind].label+'，'+data.from+' 至 '+data.to+'；可在下方讀取每日明細')+'"><title>'+esc(trendMetrics(data.kind).find(([k])=>k===data.metric)[1])+'</title><text x="4" y="32">'+max+'</text><text x="16" y="150">0</text><line x1="34" y1="146" x2="344" y2="146" class="weight-axis"/>'+bars+'<text x="40" y="170">'+data.from.slice(5)+'</text><text x="338" y="170" text-anchor="end">'+data.to.slice(5)+'</text></svg>';
}
function openObservationTrends(from=addDays(localDate(),-6),to=localDate(),kind='water',metric='records'){
 if(!currentPet()||!observationsReady())throw Error('請先建立毛孩並開通日常觀察');const d=observationTrendData(kind,from,to,metric);
 modal('日常觀察趨勢','<p class="caption">'+esc(currentPet().name)+' · 依事件原日期整理；問號表示沒有明確資料，未填數量不補成零。</p><form data-form="observationTrends"><input type="hidden" name="scope" value="'+esc(trackerKey())+'"><label class="field">觀察項目</label><select class="input" name="trend_kind">'+editOptions(Object.entries(OBSERVATIONS).map(([k,s])=>[k,s.emoji+' '+s.label]),kind)+'</select><label class="field">統計方式</label><select class="input" name="trend_metric">'+editOptions(trendMetrics(kind),metric)+'</select><div class="time-row two"><div>'+field('開始日期','trend_from','date','required value="'+from+'" max="'+localDate()+'"')+'</div><div>'+field('結束日期','trend_to','date','required value="'+to+'" max="'+localDate()+'"')+'</div></div><button type="submit" class="button wide">更新趨勢</button></form><div class="two-buttons"><button type="button" class="mini-button" data-action="observationTrendRange" data-id="7">近 7 天</button><button type="button" class="mini-button" data-action="observationTrendRange" data-id="30">近 30 天</button></div><p class="card-note" role="status">'+d.covered+' / '+d.days.length+' 天有明確數據 · '+(d.covered?'已填合計 '+Number(d.total.toFixed(2))+' '+d.unit:'沒有明確紀錄可加總（未知，不當作 0）')+'</p>'+observationTrendGraph(d)+'<p class="caption">有變化僅依飼主選取的狀態分類，不是診斷。數量或次數可能只涵蓋部分填報。</p><details class="trend-details"><summary>查看每日明細</summary><table><thead><tr><th>日期</th><th>數據</th><th>涵蓋</th></tr></thead><tbody>'+d.days.map(day=>'<tr><td>'+day.date+'</td><td>'+esc(day.value==null?'未填／未確定':Number(day.value.toFixed(2))+' '+d.unit)+(day.partial?'（部分）':'')+'</td><td>明確 '+day.known+' 筆<br>未確定 '+day.unknown+' 筆</td></tr>').join('')+'</tbody></table></details>');
}
function openHealthAssessment(from=addDays(localDate(),-6),to=localDate()){
 if(!currentPet())throw Error('請先選擇毛孩');
 if(!observationsReady())throw Error('雲端資料庫版本較舊，暫時無法使用日常觀察');
 if(!validRecordDate(from)||!validRecordDate(to)||from>to||dayNumber(to)-dayNumber(from)>30)throw Error('請選擇今天以前、最多 31 天的有效範圍');
 const data=healthAssessmentData(from,to),intro='依飼主填報整理，不是診斷或健康分數；未填報、未觀察與不確定不代表正常。有變化紀錄僅列出未吃完／沒吃、飲水或排尿改變／沒有、便便形態改變／沒有、嘔吐及疲倦，請連同備註向獸醫說明。';
 const lines=['【'+currentPet().name+'｜健康評估表】',...observationSummaryLines(from,to)];
 const body=data.map(d=>{
  return '<tr><th scope="row">'+d.spec.emoji+' '+d.spec.label+'</th><td>'+d.days+'/'+d.total+' 天<small>明確 '+d.known.length+' 筆<br>未觀察／不確定 '+(d.rows.length-d.known.length)+' 筆</small></td><td>'+esc(d.counts||'尚無資料')+'<small>有變化紀錄 '+d.changed.length+' 筆</small></td></tr>';
 }).join('');
 return modal('健康評估表','<p class="smallprint">'+esc(currentPet().name)+' · '+esc(intro)+'</p><div class="time-row two"><div>'+field('開始日期','assessment_from','date','value="'+from+'" max="'+localDate()+'"')+'</div><div>'+field('結束日期','assessment_to','date','value="'+to+'" max="'+localDate()+'"')+'</div></div><button type="button" class="button secondary wide" data-action="assessmentFilter">依日期整理</button><div class="assessment-table" tabindex="0" role="region" aria-label="六類日常觀察評估表"><table><caption>'+from+' ～ '+to+'（按事件原日期）</caption><thead><tr><th scope="col">項目</th><th scope="col">記錄涵蓋</th><th scope="col">填報狀態</th></tr></thead><tbody>'+body+'</tbody></table></div><details><summary>查看統計、缺漏日期與備註重點／分享文字</summary><textarea id="care-handoff-text" class="input" rows="14" aria-label="健康評估表內容">'+esc(lines.join('\n'))+'</textarea><div class="two-buttons"><button type="button" class="button" data-action="shareCareText">分享</button><button type="button" class="button secondary" data-action="copyCareHandoff">複製文字</button></div></details>');
}

/* ---------- Daily dashboard and fast weight entry (no schema change) ---------- */
function weightRecords(pet=currentPet()){
 return pet?meta.state.health_records.filter(r=>r.pet_id===pet.id&&r.weight_kg!=null&&Number.isFinite(Number(r.weight_kg))&&Number(r.weight_kg)>0&&validDate(r.occurred_on))
  .slice().sort((a,b)=>a.occurred_on.localeCompare(b.occurred_on)||String(a.created_at||'').localeCompare(String(b.created_at||''))||String(a.id).localeCompare(String(b.id))):[];
}
function weightNumber(kg){return Number(kg).toLocaleString('zh-TW',{maximumFractionDigits:2})}
function weightLabel(kg){return weightNumber(kg)+' kg（'+Math.round(Number(kg)*1000)+' g）'}
function weightAxisPrefs(){try{const p=JSON.parse(localStorage.getItem('pawdays-weight-axis:'+trackerKey())||'null');if(p?.mode==='custom'&&Number.isFinite(p.low)&&Number.isFinite(p.high)&&p.low>=0&&p.high<=500&&p.high>p.low)return p}catch{}return {mode:'auto'}}
function weightAxisBounds(rows){const values=rows.map(r=>Number(r.weight_kg)),min=Math.min(...values),max=Math.max(...values),pad=Math.max((max-min)*.15,max*.02,.01),p=weightAxisPrefs();return p.mode==='custom'?{low:Math.min(p.low,min),high:Math.max(p.high,max),expanded:min<p.low||max>p.high,prefs:p}:{low:Math.max(0,min-pad),high:max+pad,expanded:false,prefs:p}}
function syncWeightAxis(form){const custom=form.elements.axis_mode.value==='custom';for(const n of ['axis_low','axis_high'])form.elements[n].disabled=!custom;form.querySelector('.time-row').hidden=!custom;refreshNumericInputs(form.closest('.modal'))}
function weightAxisModal(){
 const p=weightAxisPrefs();
 return modal(uiCopy('體重圖表界線','Weight chart limits'),'<p class="caption">'+esc(currentPet().name)+' · '+esc(uiCopy('只調整這台裝置的圖表，不改變原始體重。界線是顯示範圍，不是健康標準。','Changes only the chart on this device, not recorded weights. These are display limits, not health standards.'))+'</p><form data-form="weightAxis"><input type="hidden" name="scope" value="'+esc(trackerKey())+'">'+
 '<label class="field" for="weight-axis-mode">'+esc(uiCopy('顯示方式','Display range'))+'</label><select class="input" id="weight-axis-mode" name="axis_mode"><option value="auto"'+(p.mode==='auto'?' selected':'')+'>'+esc(uiCopy('自動依資料調整','Adjust automatically'))+'</option><option value="custom"'+(p.mode==='custom'?' selected':'')+'>'+esc(uiCopy('自訂上下限','Custom limits'))+'</option></select><div class="time-row two"><div>'+field(uiCopy('下限 kg','Lower limit (kg)'),'axis_low','number','min="0" max="499.99" step="0.01" inputmode="decimal" value="'+(p.low??'')+'"')+'</div><div>'+field(uiCopy('上限 kg','Upper limit (kg)'),'axis_high','number','min="0.01" max="500" step="0.01" inputmode="decimal" value="'+(p.high??'')+'"')+'</div></div>'+
 '<p class="smallprint">'+esc(uiCopy('有資料超出自訂範圍時，圖表會註明並擴展範圍，保留全部點位。','If a recorded weight falls outside these limits, the chart expands and explains why, keeping every point visible.'))+'</p><button type="submit" class="button wide">'+esc(uiCopy('儲存圖表設定','Save chart settings'))+'</button></form>');
}
function parseWeightAxis(values){
 const invalid=()=>Error(uiCopy('下限需為 0 以上，上限需大於下限，最多 500 kg；請輸入最多兩位有效小數。','Enter decimal limits in steps of 0.01 kg: lower limit at least 0, upper limit greater than lower, up to 500 kg.'));
 if(values.axis_mode==='auto')return {mode:'auto'};
 if(values.axis_mode!=='custom')throw invalid();
 const parse=value=>{const raw=String(value??'').trim();if(!/^\d+(?:\.\d+)?$/.test(raw))throw invalid();const n=Number(raw);if(!Number.isFinite(n)||(raw.split('.')[1]||'').slice(2).replace(/0/g,''))throw invalid();return n};
 const low=parse(values.axis_low),high=parse(values.axis_high);
 if(low<0||high>500||high<=low)throw invalid();
 return {mode:'custom',low,high};
}
function parseWeight(value,unit='kg'){
 if(!['kg','g'].includes(unit)||!/^\d+(?:\.\d+)?$/.test(String(value).trim()))throw Error(t('weight.invalid'));
 const raw=String(value).trim(),fraction=raw.split('.')[1]||'';
 if((unit==='kg'?fraction.slice(2):fraction).replace(/0/g,'')||unit==='g'&&Number(raw)%10!==0)throw Error(t('weight.precisionError'));
 const kg=Number(raw)/(unit==='g'?1000:1),ticks=Math.round(kg*100);
 if(!Number.isFinite(kg)||kg<0.01||kg>=500)throw Error(t('weight.range'));
 if(Math.abs(kg*100-ticks)>1e-7)throw Error(t('weight.precisionError'));
 return ticks/100;
}
function convertWeightUnit(value,toGrams){
 const raw=String(value).trim();if(!/^\d+(?:\.\d*)?$/.test(raw))return raw;
 const [whole,fraction='']=raw.split('.'),digits=whole+fraction,index=whole.length+(toGrams?3:-3);
 let left=index<=0?'0':digits.slice(0,index).padEnd(index,'0'),right=index<=0?'0'.repeat(-index)+digits:digits.slice(index);
 left=left.replace(/^0+(?=\d)/,'');right=right.replace(/0+$/,'');return left+(right?'.'+right:'');
}
function syncWeightPreview(form){
 const slot=form?.querySelector('[data-weight-preview]');if(!slot)return;
 const value=String(form.elements.weight_value?.value||'').trim(),unit=form.elements.weight_unit?.value||'kg';
 if(!value||/^\d+\.$/.test(value)){slot.textContent='';return}
 try{const kg=parseWeight(value,unit);slot.textContent=t('weight.preview.ok',{kg:weightNumber(kg),g:String(Math.round(kg*1000))})}catch(error){slot.textContent=error.message||''}
}
function confirmWeightDifference(form,kg,date,excludeId){
 const previous=weightRecords().filter(r=>r.id!==excludeId&&r.occurred_on<=date).at(-1);
 const slot=form.querySelector('[data-weight-confirmation]');
 if(!previous||Math.abs(kg-Number(previous.weight_kg))/Number(previous.weight_kg)<0.2){if(slot)slot.remove();return}
 // A confirmation is tied to the exact candidate AND comparator, never a sticky flag.
 const key=JSON.stringify([kg,date,previous.id,Number(previous.weight_kg)]);
 if(slot?.dataset.candidate===key&&slot.querySelector('input')?.checked)return;
 if(slot)slot.remove();
 const box=document.createElement('div');box.className='card-note weight-warning';box.dataset.weightConfirmation='';box.dataset.candidate=key;
 box.innerHTML='<p>'+esc(t('weight.confirmBody',{kg:weightNumber(kg),date:previous.occurred_on,prev:weightNumber(previous.weight_kg)}))+'</p><label class="weight-ack"><input type="checkbox" name="weight_confirm">'+esc(t('weight.confirmCheck'))+'</label>';
 form.querySelector('button[type="submit"],button:not([type])')?.before(box);
 box.querySelector('input').focus();
 throw Error(t('weight.confirmError'));
}
function quickWeightForm(){
 const pet=currentPet();if(!pet)throw Error(t('weight.pet'));
 const last=weightRecords().at(-1);
 const intro=last?t('weight.last',{date:last.occurred_on,kg:weightNumber(last.weight_kg)}):t('weight.none');
 return modal(t('weight.title'),'<p class="smallprint">'+esc(pet.name)+' · '+esc(intro)+'</p><form data-form="quickWeight">'+
 '<input type="hidden" name="petId" value="'+esc(pet.id)+'"><div class="time-row two weight-date-unit"><div>'+field(t('weight.date'),'occurred_on','date','required max="'+localDate()+'" value="'+localDate()+'"')+'</div><div>'+
 '<label class="field" for="weight-unit">'+esc(t('weight.unit'))+'</label><select class="input" id="weight-unit" name="weight_unit" data-weight-unit><option value="kg">'+esc(t('weight.unit.kg'))+'</option><option value="g">'+esc(t('weight.unit.g'))+'</option></select></div></div>'+
 field(t('weight.value'),'weight_value','number','required inputmode="decimal" min="0.01" max="499.99" step="0.01" autocomplete="off" placeholder="'+esc(t('weight.placeholder.kg'))+'"')+
 '<p class="smallprint" data-weight-preview></p>'+
 (last?'<button type="button" class="button secondary wide" data-action="weightRepeat">'+esc(t('weight.repeat',{kg:weightNumber(last.weight_kg)}))+'</button>':'')+
 '<p class="smallprint">'+esc(t('weight.precision'))+'</p><button type="submit" class="button wide">'+esc(t('weight.save'))+'</button></form>');
}
function quickUndoVisible(){
 const u=meta.quickWeightUndo;return u&&u.mode===meta.mode&&u.owner===(meta.user?.id||null)&&u.petId===currentPet()?.id&&meta.state.health_records.some(r=>r.id===u.row.id);
}
function quickUndoNotice(){return quickUndoVisible()?'<div class="card-note quick-weight-saved" role="status">'+esc(uiCopy('體重 '+weightNumber(meta.quickWeightUndo.row.weight_kg)+' kg 已記錄。','Weight recorded: '+weightNumber(meta.quickWeightUndo.row.weight_kg)+' kg.'))+' <button class="mini-button" data-action="weightUndo">'+esc(uiCopy('復原這筆體重','Undo this weight'))+'</button></div>':''}
function weightTrend(){
 const all=weightRecords(),range=meta.weightRange||'all',cutoff=new Date();cutoff.setDate(cutoff.getDate()-(range==='7'?6:29));
 const rows=range==='all'?all:all.filter(r=>r.occurred_on>=localDate(cutoff));
 const control='<div class="weight-ranges" role="group" aria-label="'+esc(uiCopy('體重圖表日期範圍','Weight chart date range'))+'">'+[['7',uiCopy('7 天','7 days')],['30',uiCopy('30 天','30 days')],['all',uiCopy('全部','All')]].map(([v,l])=>'<button type="button" class="mini-button" aria-pressed="'+(range===v)+'" data-action="weightRange" data-id="'+v+'">'+esc(l)+'</button>').join('')+'</div>';
 const top='<section class="weight-trend" aria-label="'+esc(uiCopy('體重趨勢','Weight trend'))+'">'+section(uiCopy('體重趨勢','Weight trend'),'quickWeight',uiCopy('記體重 ＋','Record weight ＋'))+control+'<button type="button" class="mini-button" data-action="weightAxis">'+esc(uiCopy('調整圖表界線','Adjust chart limits'))+'</button>';
 if(!rows.length)return top+empty(all.length?esc(uiCopy('所選期間沒有體重。','No weights in this date range.'))+'<br><button class="button secondary" data-action="weightRange" data-id="all">'+esc(uiCopy('查看全部體重','View all weights'))+'</button>':esc(uiCopy('尚無體重紀錄。','No weights recorded yet.'))+'<br><button class="button" data-action="quickWeight">'+esc(uiCopy('記第一筆體重','Record the first weight'))+'</button>')+'</section>';
 const bounds=weightAxisBounds(rows),lo=bounds.low,hi=bounds.high;
 const first=dayNumber(rows[0].occurred_on),last=dayNumber(rows.at(-1).occurred_on),span=last-first;
 const coords=rows.map(r=>[span?44+(dayNumber(r.occurred_on)-first)/span*266:177,148-(Number(r.weight_kg)-lo)/(hi-lo)*124]);
 const desc=uiCopy(rows.length+' 筆體重，'+rows[0].occurred_on+' 至 '+rows.at(-1).occurred_on+'。同日多筆全部保留，點位可能重疊；下方可查看每筆紀錄。',rows.length+' weight records, '+rows[0].occurred_on+' to '+rows.at(-1).occurred_on+'. All records from the same day are kept; points may overlap. Each value is listed below.');
 const graph='<svg class="weight-svg" viewBox="0 0 330 190" role="img" aria-label="'+esc(desc)+'"><title>'+esc(uiCopy('體重趨勢，單位公斤','Weight trend in kilograms'))+'</title><line x1="44" y1="148" x2="310" y2="148" class="weight-axis"/>'+
 '<text x="2" y="24">'+esc(weightNumber(hi))+'</text><text x="2" y="151">'+esc(weightNumber(lo))+'</text>'+
 (coords.length>1?'<polyline points="'+coords.map(p=>p.join(',')).join(' ')+'" class="weight-line"/>':'')+
 coords.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="4" class="weight-dot"><title>'+esc(rows[i].occurred_on+'：'+weightLabel(rows[i].weight_kg))+'</title></circle>').join('')+
 '<text x="44" y="177">'+esc(rows[0].occurred_on)+'</text>'+(span?'<text x="310" y="177" text-anchor="end">'+esc(rows.at(-1).occurred_on)+'</text>':'')+'</svg>';
 return top+'<div class="panel"><strong>'+esc(uiCopy('最近 ','Latest '))+esc(weightLabel(rows.at(-1).weight_kg))+'</strong><p class="smallprint">'+esc(rows.length===1?uiCopy('已有第一筆，下一筆會自動連成趨勢。','First weight recorded. The next record will connect to show a trend.'):desc)+'</p>'+(bounds.prefs.mode==='custom'?'<p class="caption">'+esc(uiCopy('自訂 ','Custom '))+bounds.prefs.low+'～'+bounds.prefs.high+' kg'+(bounds.expanded?esc(uiCopy('；部分資料超出範圍，已擴展圖表保留全部點位。','; expanded to include all recorded weights.')):'')+'</p>':'')+graph+
 '<details><summary>'+esc(uiCopy('查看 '+rows.length+' 筆數值','View '+rows.length+' recorded values'))+'</summary><ol class="weight-values">'+rows.map(r=>'<li>'+esc(r.occurred_on)+' · '+esc(weightLabel(r.weight_kg))+'</li>').join('')+'</ol></details></div></section>';
}
function homeRecordShortcuts(){
 const w=weightRecords().at(-1),last=table=>owned(table).slice().sort((a,b)=>String(b.occurred_on||b.started_at).localeCompare(String(a.occurred_on||a.started_at)))[0];
 const diary=last('diary_entries'),fund=last('fund_transactions'),activity=last('walk_sessions');
 const tile=(action,title,desc)=>'<button type="button" class="panel panel-button" data-action="'+action+'"><strong>'+title+' <span aria-hidden="true">＋</span></strong><span class="desc">'+esc(desc)+'</span></button>';
 return '<div class="daily-shortcuts" aria-label="直接記錄">'+
  tile('quickWeight','⚖️ 體重',w?'上次 '+weightLabel(w.weight_kg)+' · '+shortMd(w.occurred_on):'記第一筆體重')+
  tile('addDiary','📖 日記',diary?'上次 '+shortMd(diary.occurred_on):'留下今天的故事')+
  tile('addActivity',(currentPet()?.species==='cat'?'🧶 玩耍':'🌳 散步'),activity?'上次 '+shortMd(localDate(new Date(activity.started_at)))+' · '+Math.ceil(Number(activity.duration_seconds)/60)+' 分':'補登一次活動')+
  tile('fundExpense','🧾 支出',fund?'上次 '+shortMd(fund.occurred_on)+' · '+formatMoney(fund.amount_minor):'記一筆花費')+'</div>';
}
async function undoQuickWeight(){
 const u=meta.quickWeightUndo;if(!quickUndoVisible())throw Error('這筆體重的帳號或毛孩已改變，請到健康紀錄確認');
 const r=meta.state.health_records.find(r=>r.id===u.row.id);
 if(['occurred_on','note','kind','weight_kg','created_at'].some(k=>String(r[k])!==String(u.row[k])))throw Error('這筆體重已被修改，請到健康紀錄確認，未執行復原');
 if(meta.mode==='guest')await write('health_records',{},'delete',r.id);
 else{
  if(meta.cloudStatus!=='ready'||navigator.onLine===false||meta.busy||meta.restoring||meta.exporting)throw Error('目前無法確認雲端狀態，請連線後再試');
  meta.busy=true;
  try{
   const c=await getClient();
   if(meta.mode!==u.mode||(meta.user?.id||null)!==u.owner)throw Error('帳號已變更');
   // Compare-and-delete: never undo a record another client has edited in the meantime.
   let q=c.from('health_records').delete().eq('id',r.id).eq('owner_id',u.owner).eq('pet_id',u.petId);
   for(const k of ['occurred_on','kind','note','weight_kg','created_at'])q=q.eq(k,u.row[k]);
   const result=await q.select().single();if(result.error)throw Error('這筆紀錄可能已變更或無法復原，請重新同步後確認');
   if(meta.mode!==u.mode||(meta.user?.id||null)!==u.owner)throw Error('帳號已變更，請重新登入原帳號確認復原結果');
  }finally{meta.busy=false}
 }
 meta.quickWeightUndo=null;await afterWrite('已復原這筆體重');
}

function todayTasks(){
 const today=localDate(),now=new Date(),time=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0'),tasks=[];
 for(const m of owned('medications').filter(m=>medDueOn(m,today)))for(const slot of medSlots(m)){
  const log=doseLog(m,today,slot),state=log?.status==='taken'?'done':log?.status==='skipped'?'skipped':slot&&slot<=time?'overdue':'pending';
  tasks.push({id:'med:'+m.id+':'+slot,label:m.name,detail:(slot||'未指定時間')+' · 用藥',state,sort:today+'T'+(slot||'23:59'),action:'dose',recordId:m.id,slot});
 }
 for(const r of routineRows()){
  const period=routinePeriod(r),slots=routineSlots(r),todayDone=slots.some(x=>x.receipt?.on===today||x.legacy);
  if(!todayDone&&(r.paused||r.next_due_on>today))continue;
  for(const item of slots){const done=Boolean(item.receipt||item.legacy),n=slots.length;
   tasks.push({id:'routine:'+r.id+(n>1?':'+item.slot:''),label:r.title,detail:(n>1?'第 '+(item.slot+1)+' / '+n+' 次 · ':'')+(done?'完成 '+mdText(item.receipt?.on||today):routinePeriodText(r)),state:done?'done':r.next_due_on<today||r.next_due_on===today&&String(r.reminder_time||'09:00').slice(0,5)<=time?'overdue':'pending',sort:period.period_on+'T'+String(r.reminder_time||'09:00').slice(0,5),action:'routineDone',recordId:r.id,slot:item.slot});
  }
 }
 if(dailyReminderSettings().enabled){const missing=new Set(dailyMissing().map(([k])=>k));for(const [k,spec] of Object.entries(OBSERVATIONS).filter(([k])=>dailyReminderSettings().kinds.includes(k)))tasks.push({id:'obs:'+k,label:spec.label,detail:'今日觀察',state:missing.has(k)?'pending':'done',sort:today+'T23:59',action:'observation',recordId:k})}
 const order={overdue:0,pending:1,skipped:2,done:3};
 return tasks.sort((a,b)=>order[a.state]-order[b.state]||a.sort.localeCompare(b.sort)||a.id.localeCompare(b.id));
}
function taskViewKey(){return JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id,localDate()])}
function completedTasksSection(tasks){const done=tasks.filter(t=>t.state==='done');return done.length?'<details class="completed-tasks" data-completed data-view-key="'+esc(taskViewKey())+'"><summary>查看已完成 '+done.length+' 項</summary><p class="caption">用藥或照護誤按時，再點綠色按鈕可改回待完成。</p>'+done.map(todayTaskEntry).join('')+'</details>':''}
function todayTaskOverview(){
 const tasks=todayTasks(),pending=tasks.filter(t=>t.state!=='done'),done=tasks.length-pending.length,late=pending.filter(t=>t.state==='overdue').length;
 const legacy=owned('medications').some(m=>medDueOn(m,localDate())&&medSlots(m).length>1&&meta.state.medication_logs.some(l=>l.medication_id===m.id&&l.pet_id===m.pet_id&&l.dose_on===localDate()&&!l.dose_time));
 return '<section class="today-overview today-tasks" aria-label="今日待辦進度"><div class="dose-head"><strong>今日待辦 '+done+' / '+tasks.length+'</strong><button type="button" class="mini-button" data-action="addRoutine">＋ 新增照護</button></div>'+
 (tasks.length?'<progress max="'+tasks.length+'" value="'+done+'" aria-label="已完成 '+done+'，共 '+tasks.length+' 項"></progress><p class="caption">'+(pending.length?pending.length+' 項待完成'+(late?' · '+late+' 項已到時間':''):'今天的待辦已全部完成 ✅')+'</p>':'<p class="caption">今天沒有排定待辦。</p>')+
 (legacy?'<p class="card-note">今天有舊版用藥紀錄，尚未對應時段；請先核對，避免重複給藥。</p>':'')+'<div class="task-preview">'+pending.slice(0,3).map(todayTaskEntry).join('')+'</div>'+
 (pending.length>3?'<button type="button" class="button outline wide task-more" data-action="todayTasks">查看待完成 '+pending.length+' 項（還有 '+(pending.length-3)+' 項）→</button>':'')+completedTasksSection(tasks)+
 (owned('medications').some(m=>m.active)?'<button type="button" class="mini-button wide task-more reminder-button" data-action="medReminders">⏰ 用藥提醒</button>':'<button type="button" class="mini-button wide task-more" data-action="addMedication">＋ 新增用藥</button>')+routineUndoNotice()+'</section>';
}
function todayTaskEntry(t){
 const routine=t.id.startsWith('routine:')?routineRows().find(r=>r.id===t.recordId):null,med=t.id.startsWith('med:'),done=t.state==='done';let control;
 if(routine)control=routineDoneControl(routine,'mini-button',t.slot);
 else if(med)control='<button type="button" class="mini-button dose-check'+(done?' done':'')+'" data-action="dose" data-view-day="'+localDate()+'" data-id="'+esc(t.recordId)+'" data-slot="'+esc(t.slot)+'" aria-pressed="'+done+'" aria-label="'+esc(t.label+' '+t.slot+(done?' 取消已吃藥':' 記錄已吃藥'))+'">'+(done?uiCopy('已吃藥 ✅','Taken ✅'):pendingDoseText())+'</button>';
 else control='<button type="button" class="mini-button task-state'+(done?' done':'')+'" data-action="todayTaskOpen" data-id="'+esc(t.id)+'">'+(done?'已記錄 ✅ · 編輯':'待觀察')+'</button>';
 return '<div class="entry task-entry '+t.state+'" data-task-id="'+esc(t.id)+'"><div class="entry-text">'+(routine?routineName(routine):'<strong>'+esc(t.label)+'</strong>')+'<small>'+esc(t.detail+(t.state==='overdue'?' · 已到時間':t.state==='skipped'?' · 已略過':''))+'</small></div>'+control+(routine?routineQuickError(routine):'')+'</div>';
}
// A refresh replaces the sheet element, but it is still the same user-opened
// task view. Preserve that identity so finalizers can unlock the current buttons.
function taskSheetIsCurrent(sheet){
 const current=document.querySelector('.modal'),session=sheet?._taskSession;
 return Boolean(session&&meta.modal==='今日待辦'&&current?._taskSession===session&&session.viewKey===taskViewKey());
}
function todayTasksModal(session=null){
 const tasks=todayTasks(),pending=tasks.filter(t=>t.state!=='done');
 modal('今日待辦','<p class="caption">'+esc(currentPet()?.name)+' · '+localDate()+' · '+pending.length+' 項待完成</p><div class="all-tasks">'+
 (pending.length?pending.map(todayTaskEntry).join(''):'<p class="card-note">目前的待辦已全部完成 ✅</p>')+completedTasksSection(tasks)+'</div>'+routineUndoNotice()+
 '<details class="batch-more"><summary>待辦進度怎麼算</summary><p class="smallprint">用藥按各次時段計算；照護依本期每次次數分開列出，跨天項目會標示本期與完成日期。未知、未觀察及略過不算完成。回診另列在首頁。</p></details>');
 document.querySelector('.modal')._taskSession=session?.viewKey===taskViewKey()?session:{viewKey:taskViewKey()};
}
function refreshTodayTasksModal(){
 const sheet=document.querySelector('.modal'),expanded=Boolean(sheet?.querySelector('[data-completed]')?.open&&sheet.querySelector('[data-completed]').dataset.viewKey===taskViewKey()),top=sheet?.scrollTop||0,active=document.activeElement,task=active?.closest('[data-task-id]')?.dataset.taskId,action=active?.dataset.action;
 todayTasksModal(sheet?._taskSession);const next=document.querySelector('.modal');if(expanded&&next.querySelector('[data-completed]'))next.querySelector('[data-completed]').open=true;next.scrollTop=top;
 const target=task&&[...next.querySelectorAll('[data-task-id] button')].find(b=>b.closest('[data-task-id]').dataset.taskId===task&&b.dataset.action===action);
 if(target){const visible=target.closest('details:not([open])')?.querySelector('summary')||target,r=visible.getBoundingClientRect(),s=next.getBoundingClientRect();if(r.top>=s.top+60&&r.bottom<=s.bottom)focusControlOrDisclosure(target)}
}
/* Memorial mode (紀念模式): a pet with a rainbow date keeps every record; home turns into memories,
   daily prompts and new timers stop, and the owner is told which reminders still need ending. */
function isMemorialPet(p){return !!p?.profile_details?.stopped_on}
function memorialDays(p){const d=p?.profile_details?.stopped_on;return d&&p.joined_on?Math.max(1,dayNumber(d)-dayNumber(p.joined_on)+1):0}
/* In-app cloud account deletion (App Store guideline 5.1.1(v)). The Edge Function `delete-account`
   verifies the caller's own login, removes their Storage files, then deletes the auth user; rows cascade.
   The app never holds a privileged key. Typed confirmation + checkbox; backup is offered first. */
const DELETE_ACCOUNT_WORD='刪除帳號';
function deleteAccountSummary(){
 const uid=meta.user?.id,own=meta.state.pets.filter(p=>!p.owner_id||p.owner_id===uid),joined=meta.state.pets.filter(p=>p.owner_id&&p.owner_id!==uid);
 const members=(meta.sharing?.rows||[]).filter(m=>own.some(p=>p.id===m.pet_id)).length;
 const count=t=>(meta.state[t]||[]).filter(r=>own.some(p=>p.id===r.pet_id)).length;
 return {own,joined,members,photos:count('media_assets'),records:['diary_entries','health_records','medication_logs','fund_transactions','walk_sessions','health_observations'].reduce((n,t)=>n+count(t),0)};
}
function deleteAccountSheet(){
 if(meta.mode!=='cloud'||!meta.user)throw Error('請先登入要刪除的雲端帳號');
 const s=deleteAccountSummary();
 return modal('刪除雲端帳號','<div class="card-note danger-note" data-delete-account-summary><strong>刪除後無法復原。</strong><p>會永久刪除：'+esc(meta.user.email||'這個帳號')+' 的登入資料、你建立的 '+s.own.length+' 隻毛孩、約 '+s.records+' 筆紀錄與 '+s.photos+' 張雲端照片。</p>'+
  (s.members?'<p>你邀請的 '+s.members+' 位家人將看不到這些毛孩。</p>':'')+(s.joined.length?'<p>你加入的家人共享（'+esc(s.joined.map(p=>p.name).join('、'))+'）會自動退出；你在那裡留下的紀錄和照片仍屬於主照顧者。</p>':'')+
  '<p>這台裝置上的「本機試用」資料不會被刪除。</p></div>'+
  '<button type="button" class="button secondary wide" data-action="exportFull">先備份全部資料（含照片）</button>'+
  '<form data-form="deleteAccount"><label class="field" for="delete-account-word">請輸入「'+DELETE_ACCOUNT_WORD+'」四個字</label><input id="delete-account-word" class="input" name="word" autocomplete="off" autocapitalize="off" spellcheck="false" required>'+
  '<label class="retention-check"><input type="checkbox" name="understand" value="yes" required><span>我已備份需要的資料，了解刪除後無法復原</span></label>'+
  '<button type="submit" class="button danger wide">永久刪除我的雲端帳號</button></form><button type="button" class="button outline wide" data-action="close">取消，保留帳號</button>');
}
async function deleteCloudAccount(form){
 const v=Object.fromEntries(new FormData(form));
 if(meta.mode!=='cloud'||!meta.user)throw Error('請先登入要刪除的雲端帳號');
 if(String(v.word||'').trim()!==DELETE_ACCOUNT_WORD)throw Error('請輸入「'+DELETE_ACCOUNT_WORD+'」確認');
 if(v.understand!=='yes')throw Error('請先勾選確認說明');
 if(navigator.onLine===false)throw Error('裝置目前離線，帳號沒有被刪除；請連線後再試');
 if(meta.busy||meta.exporting||meta.restoring)throw Error('目前有其他資料操作進行中，請稍後再試');
 const uid=meta.user.id;meta.busy=true;let result;
 try{
  const c=await getClient();if(meta.user?.id!==uid)throw Error('登入帳號已變更，沒有刪除任何資料');
  const {data,error}=await c.functions.invoke('delete-account',{body:{confirm:'DELETE_MY_ACCOUNT'}});
  if(error||!data?.ok){const status=error?.context?.status;throw Error(status===401?'登入已過期，請重新登入後再刪除；帳號沒有被刪除':status===404?'刪除服務尚未部署，帳號沒有被刪除':'刪除沒有完成，可能已刪除部分照片；請稍後再按一次（重複執行是安全的）')}
  result=data;
 }finally{meta.busy=false}
 try{const c=await getClient();await c.auth.signOut({scope:'local'})}catch{}
 if(meta.user?.id===uid&&meta.mode==='cloud')returnToGuest();
 close();render();toast('雲端帳號已刪除'+(result.removed_files?'（含 '+result.removed_files+' 個雲端檔案）':'')+'；已切回本機資料','success');
}
/* Background Web Push (owner approved 2026-11-05; needs v39 + push-dispatch). Cloud accounts only: the
   server keeps a 7-day plan of WHEN to notify (meds, routines with a time, the daily check-in) and sends a
   generic text unless this device turned on pet names. Doses are never sent. iPhone: iOS 16.4+ home-screen app. */
const PUSH_DAYS=7,PUSH_MAX=500;
function pushKey(){return 'pawdays-push:'+(meta.user?.id||'guest')}
function pushLocal(){try{const p=JSON.parse(localStorage.getItem(pushKey())||'null');return p&&typeof p.endpoint==='string'?p:null}catch{return null}}
function pushSupport(){
 const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1;
 const standalone=navigator.standalone===true||!!globalThis.matchMedia?.('(display-mode: standalone)').matches;
 const api='serviceWorker' in navigator&&'PushManager' in globalThis&&'Notification' in globalThis;
 if(ios&&!standalone)return {ok:false,reason:'iphone-home',text:'iPhone 需先把 PawDays「加入主畫面」，從主畫面圖示開啟後才能開啟背景通知（iOS 16.4 以上）。'};
 if(!api)return {ok:false,reason:'api',text:'這個瀏覽器不支援背景通知。iPhone 請更新到 iOS 16.4 以上並從主畫面開啟。'};
 return {ok:true,reason:'',text:''};
}
function pushStatusText(){
 if(meta.mode!=='cloud')return uiCopy('背景通知需登入雲端帳號後開啟；本機試用只有 App 內提示。','Background notifications require a cloud account. Local trial mode has in-app reminders only.');
 const local=pushLocal();
 if(local&&globalThis.Notification?.permission==='granted')return uiCopy('背景通知：已在這台裝置開啟'+(local.detail?'（顯示毛孩名稱）':'（通用文字）')+'。','Background notifications: enabled on this device'+(local.detail?' (pet names shown).':' (generic text).'));
 return uiCopy('背景通知：未開啟。可到「帳號與資料安全 › 背景通知」開啟。','Background notifications: off. Enable them in Account and data safety › Background notifications.');
}
function pushSlotTime(date,time){const d=new Date(date+'T'+time+':00');return Number.isNaN(d.getTime())?null:d}
function pushDailyFor(pet){
 const key='pawdays-daily-reminder:'+JSON.stringify([meta.mode,meta.user?.id||'guest',pet.id||'']);
 try{const p=JSON.parse(localStorage.getItem(key)||'null');return p?.enabled===true&&TIME_RE.test(p.time||'')?{time:p.time,kinds:Array.isArray(p.kinds)?p.kinds.filter(k=>Object.hasOwn(OBSERVATIONS,k)):Object.keys(OBSERVATIONS)}:null}catch{return null}
}
/* Pure plan from the current state. Exported to tests via the global scope. */
function pushPlan(now=new Date()){
 const out=[],today=localDate(now),end=now.getTime()+PUSH_DAYS*86400000,add=row=>{if(out.length<PUSH_MAX)out.push(row)};
 const alive=(meta.state.pets||[]).filter(p=>!isMemorialPet(p)),name=id=>alive.find(p=>p.id===id)?.name||'';
 const push=(kind,pet,ref,date,time,label)=>{const at=pushSlotTime(date,time);if(!at||at.getTime()<=now.getTime()||at.getTime()>end)return;add({pet_id:pet,kind,ref_id:ref||null,slot_on:date,slot_time:time,fire_at:at.toISOString(),label:String(label).slice(0,80)})};
 for(let i=0;i<=PUSH_DAYS;i++){
  const date=addDays(today,i);
  for(const m of meta.state.medications||[]){
   if(!name(m.pet_id)||!medDueOn(m,date))continue;
   for(const slot of medSlots(m,date)){if(!TIME_RE.test(slot||''))continue;if(doseLog(m,date,slot))continue;push('med',m.pet_id,m.id,date,slot,name(m.pet_id)+'：'+m.name)}
  }
  for(const pet of alive){
   const daily=pushDailyFor(pet);if(!daily||!daily.kinds.length)continue;
   if(date===today){const rows=observationRows('',pet,date);if(daily.kinds.every(k=>rows.some(r=>r.kind===k&&observationKnown(r))))continue}
   push('daily',pet.id,null,date,daily.time,pet.name+'：今日觀察記錄');
  }
 }
 for(const r of meta.state.care_routines||[]){
  if(r.paused||!name(r.pet_id)||!r.next_due_on||!r.reminder_time)continue;
  const time=String(r.reminder_time).slice(0,5);if(!TIME_RE.test(time))continue;
  push('routine',r.pet_id,r.id,r.next_due_on<today?today:r.next_due_on,time,name(r.pet_id)+'：'+r.title);
 }
 /* Vet revisits (health_records.next_visit_at): the evening before at 20:00 and 2 hours before. */
 for(const pet of alive)for(const h of upcomingVisits(pet)){
  const at=new Date(h.next_visit_at);if(Number.isNaN(at.getTime()))continue;
  const hm=d=>String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'),visitTime=hm(at),visitDay=localDate(at);
  push('visit',pet.id,h.id,addDays(visitDay,-1),'20:00',pet.name+'：明天 '+visitTime+' 回診');
  const before=new Date(at.getTime()-2*3600000);push('visit',pet.id,h.id,localDate(before),hm(before),pet.name+'：今天 '+visitTime+' 回診');
 }
 /* Birthday / joined day: only when that pet's in-app anniversary reminder is switched on. */
 for(const pet of alive)for(const kind of ['birthday','joined']){
  const pref=pushAnniversaryPref(pet,kind),date=kind==='birthday'?pet.birthday:pet.joined_on,next=pref.enabled&&nextAnniversary(date,today);
  if(!next)continue;
  const label=kind==='birthday'?'生日':petJoinedLabel(pet),remind=addDays(next.date,-pref.ahead);
  /* joined fires one minute later so it never shares the birthday's unique slot */
  const at=new Date(remind+'T'+pref.time+':00');if(kind==='joined')at.setMinutes(at.getMinutes()+1);
  push('anniversary',pet.id,null,localDate(at),String(at.getHours()).padStart(2,'0')+':'+String(at.getMinutes()).padStart(2,'0'),pet.name+'：'+(next.date===remind?'今天是'+label+' 🎂':label+'還有 '+pref.ahead+' 天'));
 }
 const muted=pushMuted();
 return out.filter(r=>!muted.includes(r.pet_id)).sort((a,b)=>a.fire_at.localeCompare(b.fire_at));
}
/* Anniversary prefs for any pet (anniversaryPrefs() only reads the current pet). Same storage key as anniversarySettings. */
function pushAnniversaryPref(pet,kind){
 try{const p=JSON.parse(localStorage.getItem('pawdays-anniversary:'+JSON.stringify([meta.mode,meta.user?.id||'guest',pet.id])+':'+kind)||'null');
  return {enabled:p?.enabled===true,time:TIME_RE.test(p?.time||'')?p.time:'09:00',ahead:[0,1,3,7].includes(p?.ahead)?p.ahead:0}}catch{return {enabled:false,time:'09:00',ahead:0}}
}
/* Per-pet mute for background push. Saved per account on this device; the plan from the device that synced last wins. */
function pushMuteKey(){return 'pawdays-push-mute:'+(meta.user?.id||'guest')}
function pushMuted(){try{const v=JSON.parse(localStorage.getItem(pushMuteKey())||'[]');return Array.isArray(v)?v.filter(x=>typeof x==='string'):[]}catch{return []}}
function pushMuteToggle(petId){
 if(!(meta.state.pets||[]).some(p=>p.id===petId))throw Error('找不到這隻毛孩');
 const list=pushMuted(),next=list.includes(petId)?list.filter(x=>x!==petId):[...list,petId];
 try{localStorage.setItem(pushMuteKey(),JSON.stringify(next))}catch{throw Error('這台裝置無法保存設定')}
 pushSchedule(200);return !list.includes(petId);
}
function pushMuteRows(){
 const pets=(meta.state.pets||[]).filter(p=>!isMemorialPet(p));if(pets.length<1)return '';const muted=pushMuted();
 return '<fieldset class="profile-group"><legend>依毛孩暫停通知</legend>'+pets.map(p=>'<label class="reminder-toggle"><span>'+esc(p.name)+'</span><input type="checkbox" role="switch" data-action="pushMute" data-id="'+esc(p.id)+'"'+(muted.includes(p.id)?'':' checked')+' aria-label="'+esc(p.name)+' 的背景通知"></label>').join('')+'<p class="caption">關閉的毛孩不再排背景通知（App 內提示不受影響）。多台裝置請設定一致，最後同步的裝置為準。</p></fieldset>';
}
let pushSyncTimer=null;
function pushSchedule(delay=1500){
 if(meta.mode!=='cloud'||!pushLocal())return;
 clearTimeout(pushSyncTimer);pushSyncTimer=setTimeout(()=>{pushSync().then(()=>{meta.pushSyncError=''},e=>{meta.pushSyncError=String(e?.message||'sync failed').slice(0,120)})},delay);
}
async function pushSync(){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready'||!pushLocal()||navigator.onLine===false)return 0;
 const uid=meta.user?.id,plan=pushPlan(),c=await getClient();
 if(meta.user?.id!==uid)return 0;
 const {data,error}=await c.rpc('pawdays_push_replace',{p_rows:plan});
 if(error)throw error;
 meta.pushSyncedAt=Date.now();return data;
}
async function pushSubscription(){
 if(!('serviceWorker' in navigator))return null;
 const reg=await Promise.race([navigator.serviceWorker.ready,new Promise(r=>setTimeout(()=>r(null),3000))]);
 try{return reg?.pushManager?await reg.pushManager.getSubscription():null}catch{return null}
}
function b64urlBytes(text){const t=String(text).replace(/-/g,'+').replace(/_/g,'/'),raw=atob(t+'='.repeat((4-t.length%4)%4));return Uint8Array.from(raw,ch=>ch.charCodeAt(0))}
async function pushLoadKey(){
 const c=await getClient(),{data,error}=await c.rpc('pawdays_push_public_key');
 if(error){meta.pushServer=['PGRST202','42883','PGRST205','42P01'].includes(error.code)?'missing':'error';meta.pushKeyValue='';return}
 meta.pushServer=data?'ready':'warming';meta.pushKeyValue=data||'';
}
async function pushSettingsSheet(){
 if(meta.mode!=='cloud')return modal('背景通知','<div class="card-note">背景通知需要雲端帳號：提醒時間要存在伺服器，App 關閉時才能由伺服器送出。本機試用只有開啟 App 時的提示，也可以用「加入行事曆」。</div>');
 modal('背景通知','<p class="smallprint" role="status">正在確認這台裝置與雲端設定…</p>');
 try{await pushLoadKey()}catch{meta.pushServer='error'}
 if(meta.modal!=='背景通知')return;
 const support=pushSupport(),local=pushLocal(),perm=globalThis.Notification?.permission||'default';
 let body='<p class="smallprint">App 關閉時也能收到用藥、例行照護（有設定時間的）、每日觀察、回診（前一晚 20:00 與 2 小時前）與已開啟的生日／紀念日提醒。只送提醒時間與簡短文字，<strong>不會送出劑量</strong>；預設只顯示「有照護提醒」，不顯示毛孩名稱。紀念模式的毛孩不會再收到提醒。</p>';
 if(meta.pushServer==='missing')body+='<div class="card-note">雲端背景通知尚未開通：需要先套用資料庫設定 v39 並部署通知服務。開通前請使用 App 內提示或「加入行事曆」。</div>';
 else if(meta.pushServer==='error')body+='<div class="card-note">暫時無法連到通知服務，請確認網路後再開一次。</div>';
 else if(meta.pushServer==='warming')body+='<div class="card-note">通知服務正在第一次準備金鑰，約 10 分鐘後再開啟這個設定即可。</div>';
 else if(!support.ok)body+='<div class="card-note">'+esc(support.text)+'</div>'+(support.reason==='iphone-home'?'<button type="button" class="button outline wide" data-action="installHelp">📲 如何加入主畫面</button>':'');
 else if(perm==='denied')body+='<div class="card-note">通知權限已被關閉。請到 iPhone「設定 › 通知 › PawDays」開啟允許通知，再回到這裡。</div>';
 else if(!local)body+='<button type="button" class="button wide" data-action="pushEnable">🔔 在這台裝置開啟背景通知</button><p class="smallprint">按下後 iPhone 會詢問是否允許通知，請選「允許」。每台裝置要各自開啟。</p>';
 else body+='<div class="card-note" role="status">✅ 這台裝置已開啟背景通知'+(meta.pushSyncedAt?'，已排好未來 7 天的提醒':'')+'。</div><form data-form="pushPrefs"><label class="reminder-toggle"><span>通知顯示毛孩名稱與項目</span><input type="checkbox" role="switch" name="detail"'+(local.detail?' checked':'')+'></label><p class="caption">關閉時只顯示「有 N 項照護提醒」，鎖定畫面不會透露毛孩或藥品名稱。</p><div class="time-row two"><div>'+field('勿擾開始（可留空）','quiet_start','time','value="'+esc(local.quiet_start||'')+'"')+'</div><div>'+field('勿擾結束','quiet_end','time','value="'+esc(local.quiet_end||'')+'"')+'</div></div><p class="caption">勿擾時段內到期的提醒會略過，不會補送。</p><button type="submit" class="button wide">儲存通知偏好</button></form>'+pushMuteRows()+'<button type="button" class="button outline wide" data-action="pushTest">送一則測試通知</button><button type="button" class="button outline wide" data-action="pushResync">重新排定提醒</button><button type="button" class="button danger wide" data-action="pushDisable">關閉這台裝置的背景通知</button>';
 body+='<p class="smallprint">提醒最晚可能延遲約 10 分鐘；已在 App 內標記完成的用藥不會再通知。每日觀察提醒在當天所選項目都填完後會取消。iPhone 實際送達仍需實機確認。</p>';
 return modal('背景通知',body);
}
async function pushEnable(){
 if(meta.mode!=='cloud'||!meta.user)throw Error('請先登入雲端帳號');
 const support=pushSupport();if(!support.ok)throw Error(support.text);
 if(meta.pushServer!=='ready'||!meta.pushKeyValue)throw Error('通知服務尚未準備好，請重新開啟設定再試');
 const permission=await Notification.requestPermission();
 if(permission!=='granted')throw Error(permission==='denied'?'已拒絕通知權限；請到 iPhone 設定開啟後再試':'沒有取得通知權限，背景通知未開啟');
 const uid=meta.user.id,reg=await Promise.race([navigator.serviceWorker.ready,new Promise(r=>setTimeout(()=>r(null),5000))]);
 if(!reg?.pushManager)throw Error('App 背景服務尚未就緒；請重新開啟 App 後再試');
 let sub=await reg.pushManager.getSubscription();
 if(!sub)sub=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64urlBytes(meta.pushKeyValue)});
 const json=sub.toJSON(),c=await getClient();
 if(meta.user?.id!==uid)throw Error('登入帳號已變更，背景通知未開啟');
 const {error}=await c.rpc('pawdays_push_register',{p_endpoint:json.endpoint,p_p256dh:json.keys?.p256dh,p_auth:json.keys?.auth,p_time_zone:Intl.DateTimeFormat().resolvedOptions().timeZone||'Asia/Taipei',p_label:/iPhone/.test(navigator.userAgent)?'iPhone':/iPad/.test(navigator.userAgent)?'iPad':'瀏覽器'});
 if(error)throw Error('裝置沒有登記成功，背景通知未開啟；請稍後再試');
 try{localStorage.setItem(pushKey(),JSON.stringify({endpoint:json.endpoint,detail:false,quiet_start:'',quiet_end:''}))}catch{}
 try{await pushSync()}catch{toast('背景通知已開啟，但提醒尚未排好；稍後會自動重試','warning')}
 await pushSettingsSheet();toast('這台裝置已開啟背景通知','success');
}
async function pushDisable(){
 const local=pushLocal();
 try{const sub=await pushSubscription();if(sub)await sub.unsubscribe()}catch{}
 if(meta.mode==='cloud'&&local){try{const c=await getClient();await c.from('push_subscriptions').delete().eq('endpoint',local.endpoint)}catch{}}
 try{localStorage.removeItem(pushKey())}catch{}
 close();toast('這台裝置的背景通知已關閉');
}
async function pushSavePrefs(form){
 const local=pushLocal();if(meta.mode!=='cloud'||!local)throw Error('這台裝置尚未開啟背景通知');
 const v=Object.fromEntries(new FormData(form)),qs=String(v.quiet_start||''),qe=String(v.quiet_end||'');
 if(Boolean(qs)!==Boolean(qe))throw Error('勿擾時段請同時填開始與結束，或兩個都留空');
 if(qs&&(!TIME_RE.test(qs)||!TIME_RE.test(qe)||qs===qe))throw Error('勿擾時段無效');
 const values={detail:v.detail==='on',quiet_start:qs||null,quiet_end:qe||null},c=await getClient();
 const {data,error}=await c.from('push_subscriptions').update(values).eq('endpoint',local.endpoint).select('id');
 if(error)throw Error('通知偏好未保存，請稍後再試');
 if(!data?.length){try{localStorage.removeItem(pushKey())}catch{};throw Error('這台裝置的通知登記已失效，請重新開啟背景通知')}
 try{localStorage.setItem(pushKey(),JSON.stringify({...local,detail:values.detail,quiet_start:qs,quiet_end:qe}))}catch{}
 close();toast('通知偏好已保存','success');
}
async function pushTest(){
 if(meta.mode!=='cloud'||!pushLocal())throw Error('這台裝置尚未開啟背景通知');
 if(navigator.onLine===false)throw Error('裝置目前離線，無法送出測試通知');
 const c=await getClient(),{data,error}=await c.functions.invoke('push-dispatch',{body:{action:'test'}});
 if(error||!data?.ok){const status=error?.context?.status;throw Error(status===404?'找不到已登記的裝置或通知服務尚未部署':status===401?'登入已過期，請重新登入後再試':'測試通知沒有送出，請稍後再試')}
 toast(data.sent?'已送出測試通知，請查看通知中心':'服務已回應，但沒有裝置成功收到；請關閉後重新開啟背景通知',data.sent?'success':'warning');
}
/* ---------- Image cards (batch 8): emergency card, lost-pet poster, memorial share card ----------
   Drawn on a canvas in the browser and offered as a PNG for the owner to save or share. Nothing is uploaded;
   a contact typed only for the poster is never saved. */
const CARD_FONT="-apple-system,BlinkMacSystemFont,'PingFang TC','Noto Sans TC','Helvetica Neue',sans-serif";
function cardWrap(ctx,text,maxWidth,maxLines){
 const out=[];let line='';
 for(const ch of String(text||'')){if(ch==='\n'){out.push(line);line='';continue}const next=line+ch;if(ctx.measureText(next).width>maxWidth&&line){out.push(line);line=ch}else line=next}
 if(line)out.push(line);
 if(out.length>maxLines){out.length=maxLines;out[maxLines-1]=out[maxLines-1].replace(/.$/,'…')}
 return out;
}
function cardText(ctx,text,x,y,{size=36,weight=600,color='#26382e',max=900,lines=1,lineHeight=1.35,align='left'}={}){
 ctx.font=weight+' '+size+'px '+CARD_FONT;ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline='top';
 const rows=cardWrap(ctx,text,max,lines);rows.forEach((r,i)=>ctx.fillText(r,x,y+i*size*lineHeight));return y+rows.length*size*lineHeight;
}
function cardRound(ctx,x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
/* Load the pet photo for drawing. The bytes are read into a Blob first (guest: IndexedDB; cloud: private storage
   download; else the already-loaded link) and decoded from a same-origin object URL / ImageBitmap, so a signed
   cross-origin link can never taint the canvas, and an expired link does not matter. null → emoji fallback. */
async function cardPhotoBlob(p){
 const id=p?.avatar_media_id;if(!id)return null;
 const m=(meta.state.media_assets||[]).find(x=>x.id===id),mode=meta.mode,user=meta.user?.id||null;
 const same=()=>meta.mode===mode&&(meta.user?.id||null)===user;
 const ok=b=>b instanceof Blob&&b.size>0&&(!b.type||b.type.startsWith('image/'))?b:null;
 if(mode==='guest'){try{const b=ok(await idbGet(id));if(b&&same())return b}catch{}}
 if(mode==='cloud'&&m?.object_path&&!String(m.object_path).startsWith('local:')){
  try{const c=await getClient();const {data,error}=await c.storage.from(BUCKET).download(m.object_path);const b=!error&&ok(data);if(b&&same())return b}catch{}
 }
 const url=meta.photoUrls?.[id];if(!url)return null;
 try{const r=await fetch(url,/^(blob|data):/.test(url)?{}:{mode:'cors',credentials:'omit'});if(!r.ok)return null;const b=ok(await r.blob());return b&&same()?b:null}catch{return null}
}
async function cardDecode(blob){
 if(typeof createImageBitmap==='function'){try{return await createImageBitmap(blob)}catch{}}
 const url=URL.createObjectURL(blob);
 try{return await new Promise(resolve=>{const img=new Image();img.onload=()=>resolve(img);img.onerror=()=>resolve(null);img.src=url})}
 finally{setTimeout(()=>{try{URL.revokeObjectURL(url)}catch{}},0)}
}
function cardPhoto(p){
 if(!p?.avatar_media_id)return Promise.resolve(null);
 const work=cardPhotoBlob(p).then(b=>b?cardDecode(b):null).catch(()=>null);
 return Promise.race([work,new Promise(r=>setTimeout(()=>r(null),6000))]);
}
function cardDrawPhoto(ctx,img,p,x,y,size,round){
 ctx.save();if(round){ctx.beginPath();ctx.arc(x+size/2,y+size/2,size/2,0,Math.PI*2);ctx.closePath()}else cardRound(ctx,x,y,size,size,size*.12);
 ctx.fillStyle='#e8f0e8';ctx.fill();ctx.clip();
 const w=img?(img.naturalWidth||img.width||0):0,h=img?(img.naturalHeight||img.height||0):0;
 if(w&&h){const s=Math.min(w,h),sx=(w-s)/2,sy=(h-s)/2;ctx.drawImage(img,sx,sy,s,s,x,y,size,size);meta.cardPhotoDrawn=true}
 else{ctx.font=Math.round(size*.55)+'px '+CARD_FONT;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(p?.species==='cat'?'🐱':'🐶',x+size/2,y+size/2+size*.04);meta.cardPhotoDrawn=false}
 ctx.restore();
}
async function cardBlob(canvas){
 return new Promise((resolve,reject)=>{try{canvas.toBlob(b=>b?resolve(b):reject(Error('圖片產生失敗')),'image/png')}catch(e){reject(Error('圖片產生失敗'))}});
}
/* Shows the PNG with save and share buttons. scope guards against switching pet/account while it renders. */
async function cardShow(title,draw,filename,note=''){
 const scope=[meta.mode,meta.user?.id||'guest',meta.currentPet].join('|');
 modal(title,'<p class="smallprint" role="status">正在產生圖片…</p>');
 let blob;meta.cardPhotoDrawn=false;
 try{blob=await cardBlob(await draw(true))}catch{meta.cardPhotoDrawn=false;blob=await cardBlob(await draw(false))}
 if(!meta.cardPhotoDrawn&&currentPet()?.avatar_media_id)note=(note?note+' ':'')+'這次沒有載入到大頭照，已先用圖示代替；可回到首頁等照片顯示後再產生一次。';
 if(meta.modal!==title||scope!==[meta.mode,meta.user?.id||'guest',meta.currentPet].join('|'))return null;
 if(meta.cardUrl)try{URL.revokeObjectURL(meta.cardUrl)}catch{}
 meta.cardUrl=URL.createObjectURL(blob);meta.cardFile=typeof File==='function'?new File([blob],filename,{type:'image/png'}):null;
 let shareable=false;try{shareable=Boolean(meta.cardFile&&navigator.canShare?.({files:[meta.cardFile]})&&typeof navigator.share==='function')}catch{}
 modal(title,'<img class="card-preview" src="'+esc(meta.cardUrl)+'" alt="'+esc(title)+'預覽" style="width:100%;border-radius:14px;border:1px solid var(--line)">'+
  (shareable?'<button type="button" class="button wide" data-action="cardShare">分享圖片（LINE、存到照片）</button>':'')+
  '<a class="button '+(shareable?'outline':'')+' wide" style="display:block;text-align:center;text-decoration:none;margin-top:9px" href="'+esc(meta.cardUrl)+'" download="'+esc(filename)+'" data-card-download>下載 PNG</a>'+
  '<p class="smallprint">圖片只在這台裝置產生，不會上傳。'+esc(note)+'</p>');
 return blob;
}
async function cardShare(){
 if(!meta.cardFile||typeof navigator.share!=='function')throw Error('此裝置不支援分享圖片，請改用「下載 PNG」');
 try{await navigator.share({files:[meta.cardFile],title:'PawDays'})}catch(e){if(e?.name!=='AbortError')throw Error('分享沒有完成，請改用「下載 PNG」')}
}
function petLine(p){return [p.breed||(p.species==='cat'?'貓咪':'狗狗'),p.sex==='male'?'男孩':p.sex==='female'?'女孩':'',petAgeText(p),p.neutered===true?'已結紮':''].filter(Boolean).join(' · ')}
/* Emergency card: 1080x680 wallet-style card from the pet profile and profile_details.emergency. */
function emergencySheet(){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');
 const e=p.profile_details?.emergency||{},rows=EMERGENCY_FIELDS.filter(([k])=>e[k]);
 const can=meta.mode==='guest'||meta.profileSchema;
 return modal('緊急與走失','<p class="smallprint">給保母、寄宿或緊急時使用。資料來自毛孩檔案，可在「編輯毛孩資料 › 緊急資訊」修改。</p>'+
  (rows.length?rows.map(([k,label])=>row('🆘',label,e[k],'')).join(''):'<div class="card-note">尚未填寫晶片、常去醫院或緊急聯絡人。'+(can?'':'雲端資料庫版本較舊，暫時無法保存；請重新讀取雲端紀錄。')+'</div>')+
  (p.allergies?row('⚠️','過敏／注意（你填的）',p.allergies,''):'')+
  (can?'<button type="button" class="button outline wide" data-action="petProfile" data-id="'+esc(p.id)+'">編輯緊急資訊</button>':'')+
  '<button type="button" class="button wide" data-action="emergencyCard">🪪 產生緊急資訊卡圖片</button>'+
  '<button type="button" class="button secondary wide" data-action="lostPoster">📣 產生走失協尋海報</button>');
}
function emergencyCard(){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');
 const e=p.profile_details?.emergency||{},accent=/^#[0-9a-f]{6}$/i.test(p.profile_details?.color||'')?p.profile_details.color:'#416b54';
 return cardShow('緊急資訊卡',async withPhoto=>{
  const img=withPhoto?await cardPhoto(p):null,c=document.createElement('canvas');c.width=1080;c.height=680;const ctx=c.getContext('2d');
  ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,1080,680);ctx.fillStyle=accent;ctx.fillRect(0,0,1080,92);
  cardText(ctx,'🆘 緊急資訊卡',48,24,{size:40,weight:800,color:'#fff'});cardText(ctx,'PawDays',1032,32,{size:28,weight:700,color:'#ffffffcc',align:'right'});
  cardDrawPhoto(ctx,img,p,48,130,220,true);
  let y=cardText(ctx,p.name,300,140,{size:64,weight:800,max:730});
  y=cardText(ctx,petLine(p),300,y+6,{size:30,weight:500,color:'#5d6f63',max:730,lines:2});
  const items=[['晶片',e.chip],['醫院',[e.clinic,e.clinic_phone].filter(Boolean).join('　')],['聯絡人',[e.contact_name,e.contact_phone].filter(Boolean).join('　')],['注意',p.allergies]].filter(x=>x[1]);
  y=Math.max(y+24,380);
  if(!items.length)cardText(ctx,'尚未填寫緊急資訊',48,y,{size:34,color:'#9a503f'});
  for(const [label,value] of items){if(y>600)break;cardText(ctx,label,48,y,{size:30,weight:800,color:accent});y=cardText(ctx,value,200,y,{size:32,weight:600,max:830,lines:label==='注意'?2:1})+10}
  return c;
 },'pawdays-emergency-'+localDate()+'.png','卡上的電話與晶片號碼是你填的內容，分享前請確認對象。');
}
/* Lost-pet poster: contact and last-seen place are typed here and NOT saved anywhere. */
function lostPosterForm(){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');if(isMemorialPet(p))throw Error('紀念模式的毛孩不提供走失海報');
 const e=p.profile_details?.emergency||{};
 return modal('走失協尋海報','<form data-form="lostPoster"><p class="smallprint">以下內容只用來產生這張海報，<strong>不會保存</strong>。照片使用毛孩大頭照。</p>'+
  field('走失日期','lost_on','date','required value="'+esc(localDate())+'"')+field('最後出現地點','lost_place','text','required maxlength="60" placeholder="例如：台北市大安區○○公園附近"')+
  field('聯絡電話','lost_phone','tel','required maxlength="30" value="'+esc(e.contact_phone||'')+'"')+field('聯絡人稱呼（可留空）','lost_name','text','maxlength="20"')+
  '<label class="field" for="lost-features">特徵（可留空）</label><textarea id="lost-features" class="input" name="lost_features" maxlength="120" placeholder="例如：紅色項圈、右耳有缺口、怕生請勿追趕"></textarea>'+
  field('酬謝說明（可留空）','lost_reward','text','maxlength="30" placeholder="例如：必有重謝"')+
  '<button type="submit" class="button wide">產生海報</button></form>');
}
function lostPosterValues(v){
 const date=String(v.lost_on||''),place=String(v.lost_place||'').trim(),phone=String(v.lost_phone||'').trim();
 if(!validDate(date))throw Error('請選擇走失日期');if(date>localDate())throw Error('走失日期不能晚於今天');
 if(!place||place.length>60)throw Error('請填寫最後出現地點（60 字內）');
 if(!/^[0-9+()#\-\s]{6,30}$/.test(phone))throw Error('請填寫可聯絡的電話號碼');
 const features=String(v.lost_features||'').trim(),reward=String(v.lost_reward||'').trim(),name=String(v.lost_name||'').trim();
 if(features.length>120||reward.length>30||name.length>20)throw Error('文字太長，請縮短');
 return {date,place,phone,features,reward,name};
}
function lostPoster(form){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');const v=lostPosterValues(Object.fromEntries(new FormData(form)));
 const chip=p.profile_details?.emergency?.chip;
 return cardShow('走失協尋海報',async withPhoto=>{
  const img=withPhoto?await cardPhoto(p):null,c=document.createElement('canvas');c.width=1080;c.height=1440;const ctx=c.getContext('2d');
  ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,1080,1440);ctx.fillStyle='#b4412f';ctx.fillRect(0,0,1080,190);
  cardText(ctx,'協尋毛孩',540,34,{size:96,weight:900,color:'#fff',align:'center'});
  cardDrawPhoto(ctx,img,p,240,230,600,false);
  let y=cardText(ctx,p.name,540,860,{size:84,weight:900,align:'center',max:980});
  y=cardText(ctx,petLine(p),540,y+4,{size:36,weight:500,color:'#5d6f63',align:'center',max:980,lines:2});
  y=cardText(ctx,v.date+' 走失　'+v.place,540,y+18,{size:38,weight:700,align:'center',max:980,lines:2});
  if(v.features)y=cardText(ctx,v.features,540,y+12,{size:34,weight:500,align:'center',max:960,lines:3});
  if(chip)y=cardText(ctx,'晶片 '+chip,540,y+10,{size:32,weight:600,color:'#5d6f63',align:'center'});
  ctx.fillStyle='#26382e';ctx.fillRect(0,1250,1080,190);
  cardText(ctx,(v.name?v.name+'　':'')+v.phone,540,1272,{size:72,weight:900,color:'#fff',align:'center',max:1020});
  cardText(ctx,v.reward||'看到請來電，請勿追趕，謝謝您',540,1370,{size:34,weight:600,color:'#ffffffd9',align:'center',max:1020});
  return c;
 },'pawdays-lost-'+v.date+'.png','電話只出現在這張圖片，不會保存。張貼前請確認公開電話沒有問題。');
}
/* Vaccine and revisit overview (batch 8): lists what the owner already recorded; no schedule or dose is suggested. */
const PREVENTIVE_KINDS=['vaccine','rabies','heartworm','flea','deworm','checkup'];
function visitOverview(){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');const today=localDate();
 const vaccines=owned('health_records').filter(h=>h.kind==='vaccine').sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));
 const routines=routineRows(p).filter(r=>PREVENTIVE_KINDS.includes(r.kind));
 const visits=upcomingVisits(p),pastVisits=owned('health_records').filter(h=>h.kind==='visit').sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));
 const due=r=>r.paused?'已暫停':r.next_due_on<today?'已過預定日 '+r.next_due_on:r.next_due_on===today?'今天':'預定 '+r.next_due_on+'（'+(dayNumber(r.next_due_on)-dayNumber(today))+' 天後）';
 const when=v=>{const d=new Date(v.next_visit_at);return Number.isNaN(d.getTime())?'':localDate(d)+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')};
 return modal('疫苗與回診總覽','<p class="smallprint">整理你已記下的疫苗紀錄、預防類例行照護與回診時間。PawDays 不提供施打時程建議，請依獸醫師安排。</p>'+
  section('即將回診')+(visits.length?visits.slice(0,5).map(v=>row('🏥',when(v),[v.clinic_name,v.note].filter(Boolean).join(' · ')||'回診','')).join(''):empty('沒有已排定的回診時間'))+
  section('預防類例行照護')+(routines.length?routines.map(r=>row(r.paused?'⏸️':r.next_due_on<today?'⏰':'📅',r.title,due(r)+(r.last_done_on?' · 上次 '+r.last_done_on:''),'')).join(''):empty('尚未建立疫苗、驅蟲等例行照護'))+
  section('疫苗紀錄')+(vaccines.length?vaccines.slice(0,8).map(h=>row('💉',h.occurred_on,[h.note,h.clinic_name].filter(Boolean).join(' · ')||'疫苗','')).join('')+(vaccines.length>8?'<p class="caption">共 '+vaccines.length+' 筆，完整清單請看健康紀錄。</p>':''):empty('尚未記錄疫苗'))+
  (pastVisits[0]?'<p class="caption">最近一次就醫：'+esc(pastVisits[0].occurred_on)+'</p>':''));
}
/* Weekly review (batch 8): counts from the last 7 days for the current pet. Counts only, no health judgement. */
function weeklyReviewData(p,today=localDate()){
 const from=addDays(today,-6),inRange=d=>d>=from&&d<=today,mine=t=>(meta.state[t]||[]).filter(r=>r.pet_id===p.id);
 const walks=mine('walk_sessions').filter(r=>inRange(localDate(new Date(r.started_at))));
 let planned=0,done=0;
 for(let i=0;i<7;i++){const date=addDays(from,i);for(const m of mine('medications')){if(!medDueOn(m,date))continue;for(const slot of medSlots(m,date)){planned++;const l=doseLog(m,date,slot);if(l&&l.status==='taken')done++}}}
 const spend=mine('fund_transactions').filter(f=>f.kind==='expense'&&inRange(String(f.occurred_on||''))).reduce((n,f)=>n+Number(f.amount_minor||0),0);
 return {from,to:today,diary:mine('diary_entries').filter(r=>inRange(String(r.occurred_on||''))).length,
  photos:mine('media_assets').filter(r=>r.created_at&&inRange(localDate(new Date(r.created_at)))).length,
  walks:walks.length,minutes:Math.round(walks.reduce((n,r)=>n+Number(r.duration_seconds||0),0)/60),
  observations:mine('health_observations').filter(r=>inRange(r.occurred_on)).length,observationDays:new Set(mine('health_observations').filter(r=>inRange(r.occurred_on)).map(r=>r.occurred_on)).size,
  health:mine('health_records').filter(r=>inRange(r.occurred_on)).length,planned,done,spend};
}
function weeklyReview(){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');const d=weeklyReviewData(p);
 const cell=(label,value)=>'<div><small>'+esc(label)+'</small><strong>'+esc(value)+'</strong></div>';
 return modal('本週回顧','<p class="caption">'+esc(p.name)+' · '+esc(d.from)+' ～ '+esc(d.to)+'（最近 7 天）</p><div class="pet-date-grid" style="padding:4px 0">'+
  cell('日記',d.diary+' 篇')+cell('照片',d.photos+' 張')+cell('活動',d.walks+' 次 · '+d.minutes+' 分鐘')+cell('日常觀察',d.observations+' 筆（'+d.observationDays+' 天）')+
  cell('用藥打卡',d.planned?d.done+' / '+d.planned+' 次':'本週沒有排定')+cell('健康紀錄',d.health+' 筆')+cell('花費',d.spend?formatMoney(d.spend):'—')+'</div>'+
  '<p class="smallprint">只統計次數，不代表健康狀態。用藥打卡只計入標記為「已給藥」的次數。</p>');
}
/* Memorial share card (batch 8): photo, dates and days together; optionally the owner's latest words. */
function memorialShareForm(){
 const p=currentPet();if(!p||!isMemorialPet(p))throw Error('只有紀念模式的毛孩可以產生紀念卡');
 const words=memorialWords(p);
 return modal('紀念卡','<form data-form="memorialShare"><p class="smallprint">用毛孩的大頭照、生日與相伴天數產生一張圖片，可以存到照片或傳給家人。</p>'+
  (words.length?'<label class="reminder-toggle"><span>加上最新一則「想對牠說的話」</span><input type="checkbox" role="switch" name="with_words"></label>':'')+
  '<button type="submit" class="button wide">產生紀念卡</button></form>');
}
function memorialShare(form){
 const p=currentPet();if(!p||!isMemorialPet(p))throw Error('只有紀念模式的毛孩可以產生紀念卡');
 const d=p.profile_details||{},withWords=new FormData(form).get('with_words')==='on',latest=withWords?memorialWords(p).slice().sort((a,b)=>String(b.created_at||'').localeCompare(String(a.created_at||'')))[0]:null;
 const days=Math.max(1,dayNumber(d.stopped_on)-dayNumber(p.joined_on)+1);
 return cardShow('紀念卡',async withPhoto=>{
  const img=withPhoto?await cardPhoto(p):null,c=document.createElement('canvas');c.width=1080;c.height=1350;const ctx=c.getContext('2d');
  const g=ctx.createLinearGradient(0,0,1080,1350);g.addColorStop(0,'#eef3ec');g.addColorStop(1,'#f7ebdb');ctx.fillStyle=g;ctx.fillRect(0,0,1080,1350);
  cardDrawPhoto(ctx,img,p,340,150,400,true);
  let y=cardText(ctx,p.name,540,600,{size:88,weight:800,align:'center',max:980});
  y=cardText(ctx,(p.birthday||'?')+'  —  '+d.stopped_on,540,y+10,{size:38,weight:500,color:'#5d6f63',align:'center'});
  y=cardText(ctx,'我們相伴 '+days.toLocaleString('zh-TW')+' 天',540,y+30,{size:52,weight:700,color:'#416b54',align:'center'});
  if(latest)y=cardText(ctx,'「'+latest.text+'」',540,y+50,{size:40,weight:500,align:'center',max:900,lines:5,lineHeight:1.5});
  cardText(ctx,'🌈 永遠在心裡',540,1240,{size:36,weight:600,color:'#738076',align:'center'});
  return c;
 },'pawdays-memorial-'+localDate()+'.png');
}
/* Memorial home extras (2026-11-05 owner request): words the owner wants to say to the pet, saved in
   profile_details.memorial_words (no new table; cloud needs the profile_details column and owner rights),
   and gentle lines "from the pet" that rotate by day. Comfort lines are fixed copy: no medical or grief advice. */
const MEMORIAL_WORD_MAX=500,MEMORIAL_WORDS_MAX=200;
const MEMORIAL_COMFORT=[
 '謝謝你一直牽著我。現在換我在心裡陪著你。',
 '我記得你的聲音、你的手，還有你叫我名字的樣子。',
 '不要怪自己。你給我的，已經是最好的一輩子。',
 '想我的時候就看看照片吧，我在裡面都是笑著的。',
 '今天也要好好吃飯喔，就像以前你提醒我那樣。',
 '我走得很慢，因為每一步都想再多看你一眼。',
 '你哭的時候，我也想把頭靠在你腿上。',
 '那些散步的路，我都記得。你走的時候，我也在旁邊。',
 '我很幸運，被你選中，成為你的家人。',
 '慢慢來，不用急著不難過。想念也是愛的一種。',
 '如果有一天你笑著想起我，那就是我最喜歡的樣子。',
 '謝謝你為我做的每一個決定，我都知道那是因為愛。',
 '彩虹橋這邊天氣很好，我跑得很快，一點也不累。',
 '你給我的名字，我會一直帶著。',
 '晚上睡覺的時候，記得我曾經窩在你身邊。',
 '我不在旁邊的日子，也請你對自己溫柔一點。',
 '你是我的全世界。現在，也請讓世界好好照顧你。',
 '每一次你喊我回家，我都好開心。',
 '記得我們一起曬太陽的午後嗎？那是我最喜歡的時光。',
 '我一直都知道，你是最愛我的那個人。'
];
function memorialWords(p){const list=p?.profile_details?.memorial_words;return Array.isArray(list)?list.filter(w=>w&&typeof w.text==='string'&&typeof w.id==='string'):[]}
function validateMemorialWords(list){
 if(list==null)return;if(!Array.isArray(list)||list.length>MEMORIAL_WORDS_MAX)throw Error('想說的話格式不正確');
 const ids=new Set();for(const w of list){if(!w||typeof w.id!=='string'||!/^[A-Za-z0-9-]{1,64}$/.test(w.id)||ids.has(w.id)||typeof w.text!=='string'||!w.text.trim()||w.text.length>MEMORIAL_WORD_MAX||!validDate(w.on))throw Error('想說的話格式不正確');ids.add(w.id)}
}
function memorialWordsEditable(p){return !!p&&(meta.mode==='guest'||meta.mode==='cloud'&&meta.profileSchema===true&&!isSharedPet(p))}
function memorialComfort(p){
 const n=MEMORIAL_COMFORT.length,key=String(p.id)+localDate();let h=0;for(const ch of key)h=(h*31+ch.charCodeAt(0))>>>0;
 return MEMORIAL_COMFORT[(h+(meta.comfortShift||0))%n];
}
function memorialWordsSection(p){
 const list=memorialWords(p).slice().sort((a,b)=>String(b.on).localeCompare(String(a.on))||String(b.id).localeCompare(String(a.id)));
 const editable=memorialWordsEditable(p),showAll=meta.memorialWordsAll===p.id,shown=showAll?list:list.slice(0,3);
 const item=w=>'<li class="memorial-word"><p>'+esc(w.text)+'</p><small>'+esc(w.on)+'</small>'+(editable?'<button type="button" class="mini-button" data-action="memorialWordDelete" data-id="'+esc(w.id)+'"'+(meta.memorialWordArm===w.id?' data-armed="1">再按一次刪除':'>刪除')+'</button>':'')+'</li>';
 return '<section class="memorial-words" aria-labelledby="memorial-words-title"><h3 id="memorial-words-title">💌 想對 '+esc(p.name)+' 說的話</h3>'+
  (editable?'<form data-form="memorialWord" class="memorial-word-form"><label class="field" for="memorial-word-text">寫下想說的話（只有你看得到）</label><textarea id="memorial-word-text" class="input" name="text" maxlength="'+MEMORIAL_WORD_MAX+'" rows="3" placeholder="例如：今天經過我們常走的公園，好想你。" required></textarea><button class="button wide" type="submit">留下這句話</button></form>':
   '<p class="smallprint">'+(isSharedPet(p)?'只有主照顧者可以在這裡寫字。':'雲端資料庫版本較舊，暫時不能保存想說的話。')+'</p>')+
  (list.length?'<ul class="memorial-word-list">'+shown.map(item).join('')+'</ul>'+(list.length>3?'<button type="button" class="mini-link" data-action="memorialWordsAll">'+(showAll?'收合':'看全部 '+list.length+' 則')+'</button>':''):'<p class="smallprint">還沒有留言。想說什麼都可以，沒有字數壓力。</p>')+
 '</section>';
}
function memorialComfortCard(p){
 return '<section class="memorial-comfort" aria-live="polite"><small>🐾 '+esc(p.name)+' 想對你說</small><p data-memorial-comfort>「'+esc(memorialComfort(p))+'」</p><button type="button" class="mini-button" data-action="memorialComfortNext">再聽一句</button></section>';
}
function memorialHome(p){
 const meds=owned('medications').filter(m=>m.active).length,routines=routinesReady()?(meta.state.care_routines||[]).filter(r=>r.pet_id===p.id&&!r.paused).length:0;
 const count=t=>(meta.state[t]||[]).filter(r=>r.pet_id===p.id).length;
 return '<section class="memorial-home" aria-label="紀念模式"><h3>🌈 紀念模式</h3><p>'+esc(p.name)+' 的每一筆紀錄都好好保存著。首頁不再出現今日提醒與記錄捷徑，你隨時可以回來看看。</p>'+
  '<div class="memorial-stats"><div><small>日記</small><strong>'+count('diary_entries')+' 篇</strong></div><div><small>照片</small><strong>'+count('media_assets')+' 張</strong></div><div><small>健康紀錄</small><strong>'+count('health_records')+' 筆</strong></div><div><small>日常觀察</small><strong>'+count('health_observations')+' 筆</strong></div></div>'+
  '<div class="two-buttons"><button class="button" data-tab="diary">📖 翻翻回憶</button><button class="button secondary" data-tab="gallery">🖼️ 相簿</button></div>'+'<button class="button outline wide" data-action="memorialShare">🖼️ 產生紀念卡</button>'+
  (meds||routines?'<div class="card-note" role="status">仍有 '+[meds?meds+' 項用藥':'',routines?routines+' 項例行照護':''].filter(Boolean).join('、')+' 在進行中。若不再需要，請到健康頁按「結束療程」或停用排程；已加入 iPhone 行事曆的提醒，需在「行事曆」App 自行刪除。<button class="mini-button" data-tab="health">前往健康頁</button></div>':'')+
  '<p class="smallprint">想恢復一般模式：到「編輯毛孩資料」清除彩虹日期即可，資料不會改變。</p></section>'+memorialComfortCard(p)+memorialWordsSection(p);
}
function home(){
 const p=currentPet();if(!p)return heading('今天也很美好','每一天的小事，都是重要的回憶。','pets')+petIntro();
 if(isMemorialPet(p))return heading('想念的每一天','牠留下的點點滴滴，都在這裡。','pets')+petIntro()+memorialHome(p);
 const summary=section('今天的摘要')+todayTaskOverview()+(upcomingVisits()[0]?visitCard(upcomingVisits()[0]):'');
 const quick=homeGroupStrip()+section('快速記錄')+homeRecordShortcuts();
 return heading('今天也很美好','每一天的小事，都是重要的回憶。','pets')+petIntro()+summary+routineToday()+observationToday()+quick+quickUndoNotice()+'<div class="card-note">🐾 這是測試版：健康紀錄屬飼主自行輸入，不能取代獸醫診療。用藥與回診可加入行事曆，請在 iPhone 確認行程及提醒。</div>';
}
/* ---------- Memories: diary + photos + date timeline without migrating existing rows ---------- */
const MEMORY_TYPES=[['','全部類型'],['observation','日常觀察'],['diary','日記'],['health','健康／回診'],['medication','用藥'],['activity','活動'],['fund','收支'],['photo','照片']];
function eventCategory(e){return ({editObservation:'observation',editDiary:'diary',editHealth:'health',editMedication:'medication',editFund:'fund'})[e.action]||({walk:'activity',gallery:'photo'})[e.tab]||'health'}
function filterMemoryEvents(date){return memoryEvents(date).filter(e=>(!meta.memoryType||eventCategory(e)===meta.memoryType)&&(!meta.memoryState||(meta.memoryState==='planned')===e.planned))}
function recordSearchModal(){if(!currentPet())throw Error('請先建立毛孩');modal('搜尋紀錄','<form data-form="recordSearch"><input type="hidden" name="scope" value="'+esc(JSON.stringify([meta.mode,meta.user?.id||'guest']))+'">'+field('關鍵字（可留空）','query','search','maxlength="100" placeholder="日記、備註、食物、診所…"')+'<label class="field">毛孩</label><select class="input" name="search_pet">'+meta.state.pets.map(p=>'<option value="'+esc(p.id)+'"'+(p.id===currentPet()?.id?' selected':'')+'>'+esc(p.name)+'</option>').join('')+'</select><label class="field">類型</label><select class="input" name="search_type">'+editOptions(MEMORY_TYPES,'')+'</select><div class="time-row two"><div>'+field('開始日期','search_from','date')+'</div><div>'+field('結束日期','search_to','date')+'</div></div><button type="submit" class="button wide">搜尋</button></form><p class="smallprint">搜尋目前已載入的私人紀錄；不搜尋照片影像內容。先選毛孩，結果僅屬於該毛孩。</p><div id="record-search-results" aria-live="polite"></div>')}
function recordSearchRows(v){
 const pet=meta.state.pets.find(p=>p.id===v.search_pet);if(!pet)throw Error('找不到這隻毛孩');
 const from=v.search_from||'',to=v.search_to||'';if(from&&!validDate(from)||to&&!validDate(to)||from&&to&&from>to)throw Error('請核對搜尋日期範圍');
 if(!MEMORY_TYPES.some(([k])=>k===v.search_type))throw Error('搜尋類型不正確');
 const q=String(v.query||'').trim().toLocaleLowerCase(),rows=[],add=(type,date,title,detail,action,id)=>{if((!v.search_type||type===v.search_type)&&(!from||date>=from)&&(!to||date<=to)&&(!q||(title+' '+detail).toLocaleLowerCase().includes(q)))rows.push({type,date,title,detail,action,id,petId:pet.id})};
 const own=t=>meta.state[t].filter(r=>r.pet_id===pet.id);
 own('diary_entries').forEach(r=>add('diary',r.occurred_on,r.note,'生活日記','editDiary',r.id));
 own('health_records').forEach(r=>add('health',r.occurred_on,r.note||labelKind[r.kind],[r.clinic_name,r.clinic_phone,r.visit_reason,r.weight_kg?r.weight_kg+' kg':''].filter(Boolean).join(' · '),'editHealth',r.id));
 own('health_observations').forEach(r=>add('observation',r.occurred_on,OBSERVATIONS[r.kind]?.label||'日常觀察',observationDetail(r),'editObservation',r.id));
 own('fund_transactions').forEach(r=>add('fund',r.occurred_on,fundText(r),formatMoney(r.amount_minor),'editFund',r.id));
 own('walk_sessions').forEach(r=>add('activity',localDate(new Date(r.started_at)),ACTIVITY[activityOf(r)][1],r.note||'活動紀錄','',r.id));
 own('medications').forEach(r=>add('medication',r.start_on||String(r.created_at||'').slice(0,10),r.name,[r.instructions,r.dose].filter(Boolean).join(' · '),'editMedication',r.id));
 own('media_assets').forEach(r=>add('photo',localDate(new Date(r.created_at)),'照片回憶','私人相簿','',r.id));
 return rows.sort((a,b)=>b.date.localeCompare(a.date)||a.type.localeCompare(b.type)||String(a.id).localeCompare(String(b.id)));
}
function renderRecordSearchResults(form){const rows=form._searchRows||[],limit=form._searchLimit||20;document.getElementById('record-search-results').innerHTML='<p class="caption">找到 '+rows.length+' 筆，顯示 '+Math.min(limit,rows.length)+' 筆</p>'+rows.slice(0,limit).map((r,i)=>row('⌕',r.title,r.date+' · '+r.detail,'<button type="button" class="mini-button" data-action="searchOpen" data-id="'+i+'">開啟</button>')).join('')+(rows.length>limit?'<button type="button" class="button secondary wide" data-action="searchMore">載入更多</button>':'')+(!rows.length?empty('沒有符合條件的紀錄，請調整關鍵字或日期。'):'')}
function nextAnniversary(date,today=localDate()){
 if(!validDate(date))return null;const [y,m,d]=today.split('-').map(Number),parts=date.split('-').map(Number);let year=y;
 const occurrence=n=>{const last=new Date(Date.UTC(n,parts[1],0)).getUTCDate();return n+'-'+String(parts[1]).padStart(2,'0')+'-'+String(Math.min(parts[2],last)).padStart(2,'0')};
 if(occurrence(year)<today)year++;const next=occurrence(year);return {date:next,days:dayNumber(next)-dayNumber(today)};
}
function anniversaryKey(){return 'pawdays-anniversary:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet()?.id])}
function anniversarySpec(kind,pet=currentPet()){if(!pet||!['birthday','joined'].includes(kind))throw Error('紀念日類型不正確');return {label:kind==='birthday'?'生日':petJoinedLabel(pet),date:kind==='birthday'?pet.birthday:pet.joined_on}}
function anniversaryPrefs(kind){anniversarySpec(kind);try{const p=JSON.parse(localStorage.getItem(anniversaryKey()+':'+kind)||'null');return {enabled:p?.enabled===true,time:TIME_RE.test(p?.time||'')?p.time:'09:00',ahead:[0,1,3,7].includes(p?.ahead)?p.ahead:0}}catch{return {enabled:false,time:'09:00',ahead:0}}}
function anniversarySchedule(kind){const spec=anniversarySpec(kind),pref=anniversaryPrefs(kind),next=nextAnniversary(spec.date);return next?{...next,remindOn:addDays(next.date,-pref.ahead),time:pref.time,label:spec.label,enabled:pref.enabled}:null}
function anniversarySettings(kind){const spec=anniversarySpec(kind),p=anniversaryPrefs(kind),schedule=anniversarySchedule(kind);return modal(spec.label+'提醒設定','<p class="smallprint">生日與收編紀念日分開設定，只保存在本裝置。日期請在毛孩資料修改。</p><form data-form="anniversaryReminder"><input type="hidden" name="scope" value="'+esc(anniversaryKey())+'"><input type="hidden" name="kind" value="'+kind+'"><label class="reminder-toggle"><span>啟用此紀念日 App 內提醒</span><input type="checkbox" role="switch" name="enabled"'+(p.enabled?' checked':'')+(schedule?'':' disabled')+'></label><label class="field" for="anniversary-ahead">提前多久</label><select class="input" id="anniversary-ahead" name="ahead">'+editOptions([0,1,3,7].map(n=>[String(n),n?'提前 '+n+' 天':'當天']),String(p.ahead))+'</select>'+field('提醒時間','reminder_time','time','required value="'+p.time+'"')+'<button type="submit" class="button wide">儲存此紀念日提醒</button></form><p class="smallprint">'+(schedule?'下一次紀念日：'+esc(schedule.date)+'。':'尚未填寫日期，請先編輯毛孩資料。')+'先儲存時間與提前天數，再加入行事曆。</p>'+(schedule?'<button type="button" class="button outline wide" data-action="anniversaryCalendar" data-id="'+kind+'">⏰ 加入下一次行事曆提醒</button>':'')+'<div class="card-note">紀念日不使用背景通知（一年一次，建議加入行事曆）；這裡的開關只啟用 App 內提示。行事曆匯入與實際提示聲仍須在 iPhone 確認，並非時鐘鬧鐘。</div><p class="smallprint">只加入下一次紀念日，不自動跨年續訂；改時間或停用時需自行刪除已匯入的舊行程。若提醒時間已過，不會補響。本機偏好會納入新版完整 ZIP，還原前可選擇是否套用；不會自動新增系統行事曆。</p>')}
function anniversaries(){const p=currentPet();if(!p)return '';let enabled=false;enabled=true;try{enabled=localStorage.getItem(anniversaryKey())!=='hide'}catch{};const now=new Date(),time=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');return '<section>'+section('紀念日','anniversaryToggle',enabled?'隱藏倒數':'顯示倒數')+['birthday','joined'].map(kind=>{const spec=anniversarySpec(kind),n=nextAnniversary(spec.date),schedule=anniversarySchedule(kind);const due=schedule?.enabled&&schedule.remindOn<=localDate()&&n?.days>=0&&(schedule.remindOn<localDate()||time>=schedule.time);return '<div class="entry"><div class="entry-text"><strong>'+esc((kind==='birthday'?'🎂 ':'🏡 ')+spec.label)+'</strong><small>'+esc(enabled?(n?n.date+' · '+(n.days===0?'就是今天':'還有 '+n.days+' 天'):'尚未填寫日期'):'倒數已隱藏')+'</small>'+(due?'<small role="status">⏰ '+esc(spec.label)+'即將到來 · App 內提醒</small>':'')+'</div><button type="button" class="mini-button" data-action="anniversarySettings" data-id="'+kind+'" aria-label="'+esc(spec.label)+'提醒設定">'+(schedule?.enabled?'⏰ 提醒已開':'⏰ 提醒')+'</button></div>'}).join('')+([p.birthday,p.joined_on].some(d=>String(d||'').slice(5)==='02-29')?'<p class="smallprint">2 月 29 日在非閏年以 2 月最後一天顯示。</p>':'')+'</section>'}
function trackerKey(){return 'pawdays-trackers:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet()?.id])}
function trackerPrefs(){const kinds=Object.keys(OBSERVATIONS);try{const p=JSON.parse(localStorage.getItem(trackerKey())||'null');if(!Array.isArray(p?.order)||p.order.length!==kinds.length||new Set(p.order).size!==kinds.length||p.order.some(k=>!kinds.includes(k)))throw Error();return {order:p.order,hidden:Array.isArray(p.hidden)?p.hidden.filter(k=>kinds.includes(k)):[]}}catch{return {order:kinds,hidden:[]}}}
/* Custom business data uses a single IndexedDB transaction, including its retry receipt.
   localStorage is deliberately not a source of truth: WebKit tab caches can be stale. */
const CT=globalThis.PawDaysCustomTrackers;
const CUSTOM_GUEST_KEY=CT.scopeKey('guest',null);
function customStorageKey(){return CT.scopeKey(meta.mode,meta.user?.id||null)}
function customCache(key,raw,epoch=0){
 const value=raw===null?CT.empty():CT.validate(JSON.parse(raw));
 if(key===customStorageKey())meta.customTrackerCache={key,raw,value,epoch};return value;
}
function customDataTx(mode,work){
 if(location.origin==='null')return Promise.reject(Error('自訂追蹤需要從 PawDays 網頁開啟，這個頁面無法安全存取本機資料'));
 return new Promise((resolve,reject)=>{
  let cancelled=false;const opening=indexedDB.open('pawdays-custom-tracker-data-v1',1);
  opening.onupgradeneeded=()=>{if(!opening.result.objectStoreNames.contains('scopes'))opening.result.createObjectStore('scopes')};
  opening.onerror=()=>{cancelled=true;reject(opening.error||Error('無法開啟自訂追蹤資料，請保留原始紀錄'))};
  opening.onblocked=()=>{cancelled=true;reject(Error('另一個分頁尚未關閉舊資料庫，請關閉舊分頁後再試'))};
  opening.onsuccess=()=>{const db=opening.result;if(cancelled){db.close();return}db.onversionchange=()=>db.close();let result,error;
   const tx=db.transaction('scopes',mode),store=tx.objectStore('scopes');
   const failed=e=>{error=e;try{tx.abort()}catch{}};
   try{work(store,value=>{result=value},failed)}catch(e){failed(e)}
   tx.oncomplete=()=>{db.close();resolve(result)};
   tx.onabort=()=>{db.close();reject(error||tx.error||Error('自訂追蹤交易未完成，原資料保留'))};tx.onerror=()=>{};
  };
 });
}
async function customStoredRaw(key=CUSTOM_GUEST_KEY){
 if(location.origin==='null')return null; // Opaque pages cannot have persisted custom data or create it.
 return customDataTx('readonly',(store,done,fail)=>{const r=store.get(key);r.onsuccess=()=>{if(r.result!==undefined&&typeof r.result!=='string'){fail(Error('自訂追蹤儲存格式不正確'));return}done(r.result??null)}});
}
async function refreshCustomTrackers(mode=meta.mode,owner=meta.user?.id||null){const key=CT.scopeKey(mode,owner),state=await customStoredState(key);try{return customCache(key,state.raw,state.epoch)}catch{throw Error('本機自訂追蹤資料無法讀取，請先下載原始資料救援，不要清除瀏覽器')}}
function readCustomTrackers(mode=meta.mode,owner=meta.user?.id||null,petIds=null){const key=CT.scopeKey(mode,owner),cached=meta.customTrackerCache;return CT.validate(cached?.key===key?cached.value:CT.empty(),petIds)}
function customReadPair(store,key,done,fail){
 const a=store.get(key),b=store.get(key+'#deleted-pets'),c=store.get(key+'#epoch');let ready=0;
 const finish=()=>{if(++ready!==3)return;const raw=a.result??null,deleted=b.result??[],epoch=c.result??0;if(!Number.isSafeInteger(epoch)||epoch<0||raw!==null&&typeof raw!=='string'||!Array.isArray(deleted)||deleted.length>5000||new Set(deleted).size!==deleted.length||deleted.some(id=>typeof id!=='string'||! /^[a-zA-Z0-9_-]{1,128}$/.test(id))){fail(Error('自訂追蹤儲存格式或刪除狀態不正確'));return}done({raw,deleted,epoch})};a.onsuccess=finish;b.onsuccess=finish;c.onsuccess=finish;
}
async function customStoredState(key=CUSTOM_GUEST_KEY){if(location.origin==='null')return {raw:null,deleted:[],epoch:0};return customDataTx('readonly',(store,done,fail)=>customReadPair(store,key,done,fail))}
async function replaceCustomSnapshot(raw,expected,guards=null,key=CUSTOM_GUEST_KEY){
 if(raw!==null)CT.validate(JSON.parse(raw));
 if(guards&&(!Array.isArray(guards.after)||guards.after.length>5000||new Set(guards.after).size!==guards.after.length||guards.after.some(id=>typeof id!=='string'||! /^[a-zA-Z0-9_-]{1,128}$/.test(id))||!Number.isSafeInteger(guards.epochBefore)||!Number.isSafeInteger(guards.epochAfter)||guards.epochBefore<0||guards.epochAfter<0))throw Error('本機刪除防護已滿或格式不正確，原資料未更動');
 const saved=await customDataTx('readwrite',(store,done,fail)=>customReadPair(store,key,before=>{try{
  if(before.raw!==expected||guards&&(JSON.stringify(before.deleted)!==JSON.stringify(guards.before)||before.epoch!==guards.epochBefore))throw Error('自訂追蹤已被其他操作修改，請重新查看');
  if(raw===null)store.delete(key);else store.put(raw,key);
  if(guards){if(guards.after.length)store.put(guards.after,key+'#deleted-pets');else store.delete(key+'#deleted-pets');store.put(guards.epochAfter,key+'#epoch')}done({raw,epoch:guards?guards.epochAfter:before.epoch});
 }catch(e){fail(e)}},fail));customCache(key,saved.raw,saved.epoch);return raw;
}
async function writeCustomCommand(ctx,request){
 const key=CT.scopeKey(ctx.mode,ctx.owner);
 const out=await customDataTx('readwrite',(store,done,fail)=>customReadPair(store,key,before=>{try{
  assertCustomContext(ctx);if(before.deleted.includes(ctx.petId))throw Error('這隻毛孩已被刪除，請重新讀取資料後再操作');if(ctx.epoch!==before.epoch)throw Error('資料已經刪除或還原過，請重新開啟追蹤畫面再操作');
  const snapshot=before.raw===null?CT.empty():CT.validate(JSON.parse(before.raw),meta.state.pets.map(p=>p.id)),out=CT.apply(snapshot,ctx.petId,request),raw=JSON.stringify(out.snapshot);
  if(!out.result.replayed)store.put(raw,key);done({raw,result:out.result,epoch:before.epoch});
 }catch(e){fail(e)}},fail));customCache(key,out.raw,out.epoch);return out.result;
}
function customHasData(){return readCustomTrackers('guest',null).pets.some(p=>p.definitions.length||p.records.length)}
function captureCustomTrackers(mode,owner,pets){if(mode!=='guest')return null;const value=CT.toPortable(readCustomTrackers(mode,owner),pets.map(p=>p.id));return value.pets.length?value:null}
function customOrigin(){if(!currentPet())throw Error('請先選擇毛孩');return {mode:meta.mode,owner:meta.user?.id||null,petId:currentPet().id}}
function customAlive(origin){return origin?.mode==='guest'&&meta.mode===origin.mode&&(meta.user?.id||null)===origin.owner&&currentPet()?.id===origin.petId&&!meta.guestError}
async function withCustomTrackerLock(work,required=false){
 if(!navigator.locks?.request){if(required)throw Error('此瀏覽器暫時無法安全協調自訂追蹤，請更新瀏覽器後再試；現有資料仍可查看與備份');return work()}
 return navigator.locks.request('pawdays-custom-trackers:'+CUSTOM_GUEST_KEY,{mode:'exclusive'},work);
}
function customContext(extra={}){const key=customStorageKey();return {...customOrigin(),epoch:meta.customTrackerCache?.key===key?meta.customTrackerCache.epoch:0,opId:uuid(),...extra}}
function assertCustomContext(ctx){
 if(!customAlive(ctx)||meta.restoring||meta.busy)throw Error('毛孩、帳號或資料操作狀態已改變，請重新開啟自訂追蹤');
 let stored;try{stored=JSON.parse(localStorage.getItem(STORE_KEY)||'null')}catch{throw Error('本機毛孩資料無法讀取，已停止保存')}
 if(!stored?.state?.pets?.some(p=>p.id===ctx.petId))throw Error('這隻毛孩的本機資料已變更，請重新讀取後再操作');
}
async function commitCustomTracker(ctx,command){
 const request=JSON.parse(JSON.stringify({...command,op_id:ctx.opId}));
 return withCustomTrackerLock(async()=>{assertCustomContext(ctx);try{return await writeCustomCommand(ctx,request)}catch(error){if(error.name==='QuotaExceededError')throw Error('自訂追蹤未能保存，請檢查裝置儲存空間；輸入已保留');throw error}},true);
}

function customCurrent(){const origin=customOrigin(),snapshot=readCustomTrackers(meta.mode,meta.user?.id||null,meta.state.pets.map(p=>p.id));return {origin,snapshot,pet:CT.pet(snapshot,origin.petId)}}
function customValueText(r,v){if(v.kind==='check')return r.value?'有／已完成':'沒有／未完成';if(v.kind==='number')return Number(r.value).toLocaleString('zh-TW',{maximumFractionDigits:6})+(v.unit?' '+v.unit:'');return String(r.value)}
function customSummaryHtml(snapshot,petId,on){const groups=CT.summary(snapshot,petId,on);return groups.length?groups.map(g=>{
 let detail='尚未填寫';if(g.count){if(g.kind==='number')detail=g.overflow?'合計超出精確計算範圍，請查看各筆紀錄':'合計 '+g.total.toLocaleString('zh-TW',{maximumFractionDigits:6})+(g.unit?' '+g.unit:'');else if(g.kind==='check')detail='有／已完成 '+g.yes+' 筆；沒有／未完成 '+g.no+' 筆';else detail=g.values.map(x=>String(x)).join('、')}
 return '<div class="entry"><div class="entry-text"><strong>'+esc(g.name)+(g.unit?' · '+esc(g.unit):'')+'</strong><small>'+esc(detail)+'</small><small>'+g.count+' 筆'+(g.versions.length>1?' · 含不同定義版本':'')+'</small></div></div>'
 }).join(''):empty('還沒有自訂追蹤項目。')}
async function customManager(on=localDate()){
 if(meta.mode!=='guest')return modal('自訂追蹤','<p class="card-note">自訂追蹤目前僅開通本機試用版，雲端同步尚未開通。現有六類日常觀察仍可照常使用。</p>');
 const view=meta.customViewSeq=(meta.customViewSeq||0)+1;let current;try{const origin=customOrigin();await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(origin))throw Error('帳號或毛孩已切換');current=customCurrent()}catch(error){if(view!==meta.customViewSeq||meta.mode!=='guest'||meta.user)return;return modal('自訂追蹤資料需要檢查','<p class="card-note" role="alert">'+esc(error.message)+'</p><button type="button" class="button wide" data-action="customRawRescue">下載原始追蹤資料（救援）</button><p class="smallprint">原始檔未經修改，可能無法直接還原；請先保留，勿清除瀏覽器資料。</p>')}
 const {origin,snapshot,pet}=current,disabled=navigator.locks?.request?'':' disabled';
 modal('自訂追蹤 · '+currentPet().name,'<p class="smallprint">只存在本機，完整 ZIP 會包含項目與歷史。你可以記錄數值、勾選、時間或文字；上下限由你自行設定，不代表醫療正常值。</p>'+(disabled?'<p class="card-note">此瀏覽器目前僅供查看與匯出。請更新瀏覽器，再新增或修改追蹤。</p>':'')+'<button type="button" class="button wide" data-action="customDefine"'+disabled+'>＋ 新增追蹤項目</button><div class="custom-definition-list">'+pet.definitions.map(d=>{const v=d.versions.at(-1);return '<div class="entry'+(d.active?'':' inactive')+'"><div class="entry-text"><strong>'+esc(v.name)+'</strong><small>'+CT.TYPES[v.kind]+(v.unit?' · '+esc(v.unit):'')+' · '+(d.active?'啟用中':'已停用')+'</small></div><div class="custom-row-actions">'+(d.active?'<button type="button" class="mini-button" data-action="customRecord" data-id="'+d.id+'"'+disabled+'>記錄</button>':'')+'<button type="button" class="mini-button" data-action="customEditDefinition" data-id="'+d.id+'"'+disabled+'>編輯</button></div></div>'}).join('')+'</div><button type="button" class="button secondary wide" data-action="customHistory">查看追蹤歷史</button><details class="custom-day-summary" open><summary>按日摘要</summary><form data-form="customDay">'+field('摘要日期','custom_day','date','required value="'+esc(on)+'"')+'<button type="submit" class="button secondary wide">查看這一天</button></form>'+customSummaryHtml(snapshot,origin.petId,on)+'<p class="smallprint">依記錄當時的日期與時區；未填不算 0。不同輸入方式或單位分開統計，已撤回的紀錄不計入。</p></details><div class="two-buttons"><button type="button" class="button outline" data-action="customExport" data-id="json">匯出 JSON</button><button type="button" class="button outline" data-action="customExport" data-id="csv">匯出 CSV</button></div>');
 document.querySelector('form[data-form=customDay]')._customContext=customContext();
}
async function customDefinitionForm(id=''){
 const initialOrigin=customOrigin(),view=meta.customViewSeq=(meta.customViewSeq||0)+1;await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(initialOrigin))throw Error('帳號或毛孩已切換，請重新開啟');

 const {origin,pet}=customCurrent(),d=id?pet.definitions.find(x=>x.id===id):null;if(id&&!d)throw Error('追蹤項目已變更，請重新開啟');
 const v=d?.versions.at(-1)||{name:'',kind:'number',unit:'',min:null,max:null},hasHistory=Boolean(d&&pet.records.some(r=>r.tracker_id===id));
 modal(d?'編輯追蹤項目':'新增追蹤項目','<form data-form="customDefinition">'+field('項目名稱','custom_name','text','required maxlength="40" value="'+esc(v.name)+'" placeholder="例如：每日喝水量"')+'<label class="field" for="custom-kind">記錄什麼</label><select id="custom-kind" class="input" name="custom_kind">'+Object.entries(CT.TYPES).map(([k,label])=>'<option value="'+k+'"'+(v.kind===k?' selected':'')+'>'+label+'</option>').join('')+'</select><div data-custom-number>'+field('單位（可略過）','custom_unit','text','maxlength="16" value="'+esc(v.unit)+'" placeholder="例如：ml、次"')+field('自行設定下限（可略過）','custom_min','text','inputmode="decimal" data-native-keypad="1" value="'+esc(v.min??'')+'"')+'<button type="button" class="mini-button custom-sign" data-action="customSign" data-id="custom_min">下限切換正負號 ＋／−</button>'+field('自行設定上限（可略過）','custom_max','text','inputmode="decimal" data-native-keypad="1" value="'+esc(v.max??'')+'"')+'<button type="button" class="mini-button custom-sign" data-action="customSign" data-id="custom_max">上限切換正負號 ＋／−</button><p class="smallprint">最多六位小數；需要負數可按正負號按鈕。這些界線不代表醫療建議。</p></div>'+(hasHistory?'<label class="restore-preference-choice" data-custom-version-confirm hidden><input type="checkbox" name="confirm_schema_change" value="yes"> 我知道改變輸入方式或單位會建立新版本，舊紀錄保留原值，不會自動換算。</label>':'')+'<div class="sheet-savebar custom-savebar"><button type="submit" class="button wide">儲存追蹤項目</button></div></form>'+(d?'<button type="button" class="button secondary wide" data-action="customDefinitionState" data-id="'+d.id+'">'+(d.active?'停用項目（保留歷史）':'重新啟用項目')+'</button>'+(!hasHistory?'<button type="button" class="button danger wide" data-action="customDropDefinition" data-id="'+d.id+'">刪除這個未使用項目…</button>':'<p class="smallprint">已有歷史的項目只能停用，不能刪除歷史。</p>'):'')+'<button type="button" class="button outline wide" data-action="customTrackers">返回自訂追蹤</button>');
 const form=document.querySelector('form[data-form=customDefinition]');form._customContext=customContext({id:d?.id||uuid(),base:d?.revision||0,definition:d,hasHistory});syncCustomDefinition(form);const sheet=form.closest('.modal');sheet._initial=modalDraftSnapshot(sheet);
}
function syncCustomDefinition(form){if(!form)return;const numeric=form.elements.custom_kind.value==='number';form.querySelector('[data-custom-number]').hidden=!numeric;form.querySelectorAll('[data-custom-number] input').forEach(n=>n.disabled=!numeric);const c=form._customContext,prior=c?.definition?.versions.at(-1),confirm=form.querySelector('[data-custom-version-confirm]');if(confirm){const changed=prior&&(prior.kind!==form.elements.custom_kind.value||prior.unit!==(numeric?form.elements.custom_unit.value.normalize('NFKC').trim():''));confirm.hidden=!changed;confirm.querySelector('input').required=Boolean(changed)}}
async function customRecordForm(trackerId='',recordId=''){
 const initialOrigin=customOrigin(),view=meta.customViewSeq=(meta.customViewSeq||0)+1;await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(initialOrigin))throw Error('帳號或毛孩已切換，請重新開啟');

 const {snapshot,pet}=customCurrent(),r=recordId?pet.records.find(x=>x.id===recordId):null;if(recordId&&(!r||r.withdrawn))throw Error('紀錄已變更或已撤回，請重新查看歷史');
 const d=pet.definitions.find(x=>x.id===(r?.tracker_id||trackerId));if(!d||!r&&!d.active)throw Error('項目已停用或不存在');const v=r?d.versions.find(v=>v.version===r.definition_version):d.versions.at(-1),now=new Date(),eventTime=r?new Date(Date.parse(r.occurred_at)+r.utc_offset_minutes*60000).toISOString().slice(11,16):String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');
 const value=r?.value??'',control=v.kind==='number'?field('數值'+(v.unit?'（'+v.unit+'）':''),'custom_value','text','required inputmode="decimal" data-native-keypad="1" enterkeyhint="done" value="'+esc(value)+'" placeholder="點這裡輸入數字"')+'<button type="button" class="mini-button custom-sign" data-action="customSign">切換正負號 ＋／−</button>':v.kind==='check'?'<label class="field" for="custom-value">是否有／已完成</label><select class="input" id="custom-value" name="custom_value" required><option value="">請選擇</option><option value="yes"'+(value===true?' selected':'')+'>有／已完成</option><option value="no"'+(value===false?' selected':'')+'>沒有／未完成</option></select>':v.kind==='time'?field('時間內容','custom_value','time','required value="'+esc(value)+'"'):'<label class="field" for="custom-value">文字內容</label><textarea class="input" id="custom-value" name="custom_value" required maxlength="1000">'+esc(value)+'</textarea>';
 modal((r?'修改：':'記錄：')+v.name,'<p class="caption">'+esc(currentPet().name)+' · '+CT.TYPES[v.kind]+' · 第 '+v.version+' 版</p><form data-form="customRecord">'+control+(!r&&CT.lastValue(snapshot,currentPet().id,d.id)?'<button type="button" class="button secondary wide" data-action="customSameLast">帶入上次內容</button><p class="smallprint">只帶入內容與備註，仍使用這次的記錄日期與時間。</p>':'')+'<div class="time-row two"><div>'+field('記錄日期','occurred_on','date','required max="'+localDate()+'" value="'+(r?.occurred_on||localDate())+'"')+'</div><div>'+field('記錄時間','event_time','time','required value="'+eventTime+'"')+'</div></div><label class="field" for="custom-note">備註（可略過）</label><textarea id="custom-note" class="input" name="custom_note" maxlength="1000">'+esc(r?.note||'')+'</textarea>'+(r?'<p class="smallprint">未變更日期／時間時保留原記錄的時區；變更後使用目前裝置時區。此筆仍依第 '+v.version+' 版項目修改。</p>':'')+'<div class="sheet-savebar custom-savebar"><button type="submit" class="button wide">'+(r?'儲存這筆變更':'保存這筆追蹤')+'</button></div></form><button type="button" class="button outline wide" data-action="customHistory">查看追蹤歷史</button>');
 document.querySelector('form[data-form=customRecord]')._customContext=customContext({id:r?.id||uuid(),base:r?.revision||d.revision,trackerId:d.id,version:v.version,schema:v,record:r,originalTime:eventTime});
}
function customEventFromForm(form,v){
 const ctx=form._customContext;let occurred_at,utc_offset_minutes;
 if(ctx.record&&v.occurred_on===ctx.record.occurred_on&&v.event_time===ctx.originalTime){occurred_at=ctx.record.occurred_at;utc_offset_minutes=ctx.record.utc_offset_minutes}
 else{if(!validRecordDate(v.occurred_on)||!TIME_RE.test(v.event_time))throw Error('請輸入今天或之前的有效日期與時間');const d=new Date(v.occurred_on+'T'+v.event_time+':00');if(!Number.isFinite(d.getTime())||localDate(d)!==v.occurred_on||String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')!==v.event_time||d.getTime()>Date.now()+60000)throw Error('這個時間不存在或晚於現在，請重新核對');occurred_at=d.toISOString();utc_offset_minutes=-d.getTimezoneOffset()}
 const value=ctx.schema.kind==='number'?CT.decimal(String(v.custom_value||'').trim()):ctx.schema.kind==='check'?(v.custom_value==='yes'?true:v.custom_value==='no'?false:null):v.custom_value;
 return {occurred_on:v.occurred_on,occurred_at,utc_offset_minutes,value,note:String(v.custom_note||'').trim()};
}
async function customHistoryModal(filters=null){
 const initialOrigin=customOrigin(),view=meta.customViewSeq=(meta.customViewSeq||0)+1;await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(initialOrigin))throw Error('帳號或毛孩已切換，請重新開啟');

 const {origin,pet}=customCurrent(),saved=meta.customHistoryFilters,scope=JSON.stringify(origin),f=filters||saved?.scope===scope&&saved.filters||{from:addDays(localDate(),-29),to:localDate(),trackerId:'',includeWithdrawn:false};
 modal('自訂追蹤歷史','<form data-form="customHistory"><div class="time-row two"><div>'+field('開始日期','custom_from','date','required value="'+esc(f.from)+'"')+'</div><div>'+field('結束日期','custom_to','date','required value="'+esc(f.to)+'"')+'</div></div><label class="field" for="custom-filter">追蹤項目</label><select class="input" id="custom-filter" name="custom_tracker"><option value="">全部項目（含已停用）</option>'+pet.definitions.map(d=>'<option value="'+d.id+'"'+(f.trackerId===d.id?' selected':'')+'>'+esc(d.versions.at(-1).name)+(d.active?'':'（已停用）')+'</option>').join('')+'</select><label class="restore-preference-choice"><input type="checkbox" name="custom_withdrawn"'+(f.includeWithdrawn?' checked':'')+'> 顯示已撤回紀錄</label><button type="submit" class="button secondary wide">更新篩選</button></form><section id="custom-history-results" aria-live="polite"></section><button type="button" class="button outline wide" data-action="customTrackers">返回自訂追蹤</button>');
 const form=document.querySelector('form[data-form=customHistory]');form._customContext=customContext();form._customFilters=f;await renderCustomHistory(form,false);
}
async function renderCustomHistory(form,more=false){if(form._customHistoryLoading||more&&!form._customCursor)return;form._customHistoryLoading=true;const loadingButton=document.querySelector('#custom-history-results [data-action=customHistoryMore]');if(loadingButton){loadingButton.disabled=true;loadingButton.textContent='載入中…'}try{const disabled=navigator.locks?.request?'':' disabled';const ctx=form._customContext;if(!customAlive(ctx))throw Error('帳號或毛孩已切換，請重新查看');await refreshCustomTrackers();if(!form.isConnected)return;if(!customAlive(ctx))throw Error('帳號或毛孩已切換，請重新查看');const snapshot=readCustomTrackers(),revision=CT.pet(snapshot,ctx.petId).revision;if(more&&form._customHistoryRevision!==revision)throw Error('追蹤紀錄已更新，請按「更新篩選」重新載入');form._customHistoryRevision=revision;const page=CT.history(snapshot,ctx.petId,{...form._customFilters,limit:20,cursor:more?form._customCursor:null}),slot=document.getElementById('custom-history-results');
 if(!more){slot.innerHTML='<p class="caption" data-custom-history-count></p>';form._customSeen=new Set()}else slot.querySelector('[data-action=customHistoryMore]')?.remove();
 const rows=page.rows.filter(r=>!form._customSeen.has(r.id));rows.forEach(r=>form._customSeen.add(r.id));slot.insertAdjacentHTML('beforeend',rows.map(r=>'<div class="entry'+(r.withdrawn?' inactive':'')+'"><div class="entry-text"><strong>'+esc(r.definition.name)+(r.withdrawn?' · 已撤回':'')+'</strong><small>'+esc(customValueText(r,r.definition))+'</small><small>'+r.occurred_on+' '+new Date(Date.parse(r.occurred_at)+r.utc_offset_minutes*60000).toISOString().slice(11,16)+' · 第 '+r.definition_version+' 版</small>'+(r.note?'<small>'+esc(r.note)+'</small>':'')+'</div><div class="custom-row-actions">'+(!r.withdrawn?'<button type="button" class="mini-button" data-action="customEditRecord" data-id="'+r.id+'"'+disabled+'>修改</button>':'')+'<button type="button" class="mini-button" data-action="'+(r.withdrawn?'customRestoreAsk':'customWithdrawAsk')+'" data-id="'+r.id+'"'+disabled+'>'+ (r.withdrawn?'恢復':'撤回')+'</button></div></div>').join(''));
 slot.querySelector('[data-custom-history-count]').textContent='找到 '+page.total+' 筆，已顯示 '+form._customSeen.size+' 筆';form._customCursor=page.next;if(page.next)slot.insertAdjacentHTML('beforeend','<button type="button" class="button secondary wide" data-action="customHistoryMore">載入更多</button>');if(!page.total)slot.innerHTML=empty('這段日期沒有符合條件的追蹤紀錄。');
 meta.customHistoryFilters={scope:JSON.stringify(customOrigin()),filters:form._customFilters};
 }finally{delete form._customHistoryLoading;if(loadingButton?.isConnected){loadingButton.disabled=false;loadingButton.textContent='載入更多'}}
}
async function customStateForm(action,id){
 const initialOrigin=customOrigin(),view=meta.customViewSeq=(meta.customViewSeq||0)+1;await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(initialOrigin))throw Error('帳號或毛孩已切換，請重新開啟');
const {pet}=customCurrent(),isDefinition=['active','drop'].includes(action),target=(isDefinition?pet.definitions:pet.records).find(r=>r.id===id);if(!target)throw Error('項目或紀錄已變更');const d=isDefinition?target:pet.definitions.find(d=>d.id===target.tracker_id),v=isDefinition?d.versions.at(-1):d.versions.find(v=>v.version===target.definition_version),label=action==='active'?(target.active?'停用項目':'啟用項目'):action==='drop'?'刪除未使用項目':action==='withdraw'?'撤回這筆紀錄':'恢復這筆紀錄';
 modal(label,'<p>'+esc(currentPet().name)+' · '+esc(v.name)+'</p>'+(!isDefinition?'<p>'+esc(target.occurred_on+' · '+customValueText(target,v))+'</p>':'')+'<p class="smallprint">'+(action==='drop'?'只允許刪除從未留下紀錄的項目。':'歷史不會刪除，摘要會依目前有效狀態更新。')+'</p><form data-form="customState"><button type="submit" class="button '+(action==='drop'?'danger ':'')+'wide">確認'+label+'</button></form>');
 document.querySelector('form[data-form=customState]')._customContext=customContext({id,base:target.revision,operation:action,active:target.active});
}
async function customExport(type){
 const initialOrigin=customOrigin(),view=meta.customViewSeq=(meta.customViewSeq||0)+1;await refreshCustomTrackers();if(view!==meta.customViewSeq)return;if(!customAlive(initialOrigin))throw Error('帳號或毛孩已切換，請重新開啟');
const {origin,snapshot,pet}=customCurrent();if(!pet.definitions.length&&!pet.records.length)throw Error('目前沒有自訂追蹤資料可匯出');const value=type==='csv'?CT.exportCsv(snapshot,origin.petId):JSON.stringify(CT.toPortable({...snapshot,pets:snapshot.pets.filter(p=>p.pet_id===origin.petId)}),null,2),mime=type==='csv'?'text/csv;charset=utf-8':'application/json;charset=utf-8',url=URL.createObjectURL(new Blob([value],{type:mime}));modal('自訂追蹤匯出','<p class="smallprint">包含目前毛孩、定義版本、原單位、事件日期／時間／時區及已撤回狀態。請妥善保管私人資料。</p><a class="button wide" data-custom-download download="pawdays-custom-'+localDate()+'.'+type+'" href="'+esc(url)+'">下載 '+type.toUpperCase()+'</a><p class="smallprint">這是獨立資料匯出；需要完整恢復時，請另下載完整 ZIP。</p>');document.querySelector('.modal')._customExportURL=url}
async function handleCustomSubmit(form,v){if(form.dataset.customPrefill==='true')throw Error('正在帶入上次內容，請稍候再保存');const ctx=form._customContext;if(!customAlive(ctx))throw Error('帳號或毛孩已切換，請重新開啟');const type=form.dataset.form;
 if(type==='customDay')return customManager(v.custom_day);
 if(type==='customHistory'){form._customFilters={from:v.custom_from,to:v.custom_to,trackerId:v.custom_tracker,includeWithdrawn:v.custom_withdrawn==='on'};return renderCustomHistory(form,false)}
 let q;if(type==='customDefinition'){const kind=v.custom_kind,definition=CT.normalizeDefinition({name:v.custom_name,kind,unit:kind==='number'?v.custom_unit:'',min:kind==='number'?v.custom_min:null,max:kind==='number'?v.custom_max:null});q={id:ctx.id,base:ctx.base,kind:ctx.definition?'revise':'define',values:ctx.definition?{definition,confirm_schema_change:v.confirm_schema_change==='yes'}:definition}}
 else if(type==='customRecord'){const value=customEventFromForm(form,v);q={id:ctx.id,base:ctx.base,kind:ctx.record?'edit':'record',values:ctx.record?value:{tracker_id:ctx.trackerId,definition_version:ctx.version,event:value}}}
 else q={id:ctx.id,base:ctx.base,kind:ctx.operation,values:ctx.operation==='active'?{active:!ctx.active}:null};
 await commitCustomTracker(ctx,q);if(!customAlive(ctx))return;if(type==='customRecord'||type==='customState'&&['withdraw','restore'].includes(ctx.operation))await customHistoryModal();else await customManager();render();toast('自訂追蹤已保存');
}
async function customAction(action,id){
 if(action==='customTrackers')return customManager();
 if(action==='customRawRescue'){if(meta.mode!=='guest'||meta.user)throw Error('請回到本機試用模式進行救援');const raw=await customStoredRaw();if(meta.mode!=='guest'||meta.user)throw Error('帳號已切換，請重新開啟救援');if(raw===null)throw Error('沒有可救援的原始追蹤資料');const url=URL.createObjectURL(new Blob([raw],{type:'text/plain;charset=utf-8'}));modal('保存原始追蹤資料','<p class="smallprint">這個檔案保留目前原始內容，不會修改本機資料。請妥善保存，勿公開分享。</p><a class="button wide" data-custom-download download="pawdays-custom-rescue-'+localDate()+'.txt" href="'+esc(url)+'">下載原始資料</a>');document.querySelector('.modal')._customExportURL=url;return}
 if(action==='customDefine')return customDefinitionForm();if(action==='customEditDefinition')return customDefinitionForm(id);
 if(action==='customRecord')return customRecordForm(id);if(action==='customEditRecord')return customRecordForm('',id);
 if(action==='customHistory')return customHistoryModal();if(action==='customHistoryMore'){const f=document.querySelector('form[data-form=customHistory]');if(f)return renderCustomHistory(f,true);return}
 if(action==='customDefinitionState')return customStateForm('active',id);if(action==='customDropDefinition')return customStateForm('drop',id);if(action==='customWithdrawAsk')return customStateForm('withdraw',id);if(action==='customRestoreAsk')return customStateForm('restore',id);
 if(action==='customExport'){if(!['json','csv'].includes(id))throw Error('匯出格式不正確');return customExport(id)}
 if(action==='customSign'){const form=document.querySelector('form[data-form=customRecord],form[data-form=customDefinition]'),target=['custom_value','custom_min','custom_max'].includes(id)?id:'custom_value',input=form?.elements[target];if(form?.dataset.saving==='true'||!input||input.disabled)return;input.value=input.value.startsWith('-')?input.value.slice(1):'-'+input.value;resumeDraftEditing(form);input.focus();return}
 if(action==='customSameLast'){
  const form=document.querySelector('form[data-form=customRecord]'),ctx=form?._customContext;if(!customAlive(ctx)||form.dataset.saving==='true'||form.dataset.customPrefill==='true')return;
  const signature=JSON.stringify([form.elements.custom_value.value,form.elements.custom_note.value]),buttons=[...form.querySelectorAll('button')],states=buttons.map(b=>b.disabled);form.dataset.customPrefill='true';buttons.forEach(b=>b.disabled=true);
  try{await refreshCustomTrackers();if(!form.isConnected||!customAlive(ctx)||form.dataset.saving==='true')return;if(signature!==JSON.stringify([form.elements.custom_value.value,form.elements.custom_note.value])){toast('輸入已修改，請再按一次帶入上次內容');return}
   const last=CT.lastValue(readCustomTrackers(),ctx.petId,ctx.trackerId);if(!last)throw Error('這個版本沒有可帶入的上次內容');form.elements.custom_value.value=ctx.schema.kind==='check'?(last.value?'yes':'no'):String(last.value);form.elements.custom_note.value=last.note;resumeDraftEditing(form);toast('已帶入內容，日期與時間維持這次設定');
  }finally{delete form.dataset.customPrefill;if(form.dataset.saving!=='true')buttons.forEach((b,i)=>{if(b.isConnected)b.disabled=states[i]})}return;
 }

 throw Error('自訂追蹤操作不正確');
}

function trackerSettings(){const p=trackerPrefs();modal('管理日常觀察卡片','<p class="smallprint">只調整這台裝置、這個帳號與這隻毛孩的卡片顯示；隱藏不刪除資料，歷史／評估表／提醒仍涵蓋六類。</p><form data-form="trackerSettings"><input type="hidden" name="scope" value="'+esc(trackerKey())+'">'+p.order.map(k=>'<div class="entry" data-tracker-row="'+k+'"><label class="entry-text"><input type="checkbox" name="show_'+k+'"'+(!p.hidden.includes(k)?' checked':'')+'> '+OBSERVATIONS[k].emoji+' '+OBSERVATIONS[k].label+'</label><button type="button" class="mini-button" data-action="trackerMoveUp" data-id="'+k+'" aria-label="'+OBSERVATIONS[k].label+'往上移">↑</button><button type="button" class="mini-button" data-action="trackerMoveDown" data-id="'+k+'" aria-label="'+OBSERVATIONS[k].label+'往下移">↓</button></div>').join('')+'<button type="submit" class="button wide">儲存顯示與順序</button></form>')}
function fundPeriodSummary(from=localDate().slice(0,7)+'-01',to=localDate()){
 if(!currentPet()||!validDate(from)||!validDate(to)||from>to)throw Error('請核對有效的起訖日期');const all=owned('fund_transactions'),rows=all.filter(r=>r.occurred_on>=from&&r.occurred_on<=to),sum=(list,kind)=>list.filter(r=>r.kind===kind).reduce((n,r)=>{const next=n+Number(r.amount_minor);if(!Number.isSafeInteger(next)||Number(r.amount_minor)<0)throw Error('金額無法精確統計，請核對紀錄');return next},0),income=sum(rows,'deposit'),expense=sum(rows,'expense'),before=all.filter(r=>r.occurred_on<from),opening=sum(before,'deposit')-sum(before,'expense');
 if(![opening,income-expense,opening+income-expense].every(Number.isSafeInteger))throw Error('統計金額超出可精確計算範圍');
 return modal('基金期間摘要','<p class="caption">'+esc(currentPet().name)+' · 新台幣記帳，不涉及轉帳或資金保管</p><form data-form="fundPeriod"><input type="hidden" name="scope" value="'+esc(trackerKey())+'"><div class="time-row two"><div>'+field('開始日期','period_from','date','required value="'+from+'"')+'</div><div>'+field('結束日期','period_to','date','required value="'+to+'"')+'</div></div><button type="submit" class="button wide">更新摘要</button></form><div class="fund-period-summary">'+[['期初帳面餘額',opening],['期間存入（不算消費）',income],['期間支出',expense],['期間淨變動',income-expense],['期末帳面餘額',opening+income-expense]].map(([label,n])=>'<div class="entry"><div class="entry-text"><strong>'+label+'</strong></div><strong>'+('NT$'+(n/100).toLocaleString('zh-TW',{maximumFractionDigits:2}))+'</strong></div>').join('')+'</div>'+fundCategoryChart(from,to)+'<p class="smallprint">共 '+rows.length+' 筆；依紀錄日期與目前毛孩計算，包含目前載入的資料。目前以新台幣記帳。</p>'+rows.slice().sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on)).map(r=>row(r.kind==='deposit'?'＋':'−',r.note,r.occurred_on+' · '+('NT$'+(Number(r.amount_minor)/100).toLocaleString('zh-TW',{maximumFractionDigits:2})),editButton('editFund',r.id))).join(''));
}
function fundCategoryData(from,to){
 if(!currentPet()||!validDate(from)||!validDate(to)||from>to)throw Error('請核對分類統計日期');
 const rows=owned('fund_transactions').filter(r=>r.kind==='expense'&&r.occurred_on>=from&&r.occurred_on<=to),groups=new Map();let total=0;
 for(const r of rows){const amount=Number(r.amount_minor);if(!Number.isSafeInteger(amount)||amount<0||!Number.isSafeInteger(total+amount))throw Error('金額無法精確統計，請核對紀錄');total+=amount;const key=fundParts(r).cat||'未分類',g=groups.get(key)||{label:key,amount:0,count:0};g.amount+=amount;g.count++;groups.set(key,g)}
 return {rows:rows.length,total,groups:[...groups.values()].sort((a,b)=>b.amount-a.amount||a.label.localeCompare(b.label))};
}
function fundCategoryChart(from,to){
 const data=fundCategoryData(from,to),colors=['#477753','#4678a6','#a46c39','#96629e','#8b7338','#43857b','#a75f58','#777777'];let offset=0;
 if(!data.total)return '<section class="fund-category-chart"><h4>支出分類</h4><p class="caption">這段期間尚無支出，存入另列於收支摘要。</p></section>';
 const arcs=data.groups.map((g,i)=>{const share=g.amount/data.total*100,o=offset;offset+=share;return '<circle cx="60" cy="60" r="42" pathLength="100" fill="none" stroke="'+colors[i%colors.length]+'" stroke-width="20" stroke-dasharray="'+share+' '+(100-share)+'" stroke-dashoffset="'+(-o)+'" transform="rotate(-90 60 60)"><title>'+esc(g.label+'：'+formatMoney(g.amount))+'</title></circle>'}).join('');
 return '<section class="fund-category-chart"><h4>支出分類</h4><svg viewBox="0 0 120 120" role="img" aria-label="'+esc(data.groups.map(g=>g.label+' '+formatMoney(g.amount)).join('；'))+'"><title>期間支出合計 '+formatMoney(data.total)+'</title>'+arcs+'<text x="60" y="59" text-anchor="middle">'+data.rows+' 筆支出</text><text x="60" y="74" text-anchor="middle">'+formatMoney(data.total)+'</text></svg><table><thead><tr><th>分類</th><th>金額</th><th>比例</th></tr></thead><tbody>'+data.groups.map((g,i)=>'<tr><th scope="row"><span class="chart-dot" style="background:'+colors[i%colors.length]+'" aria-hidden="true"></span>'+esc(g.label)+'</th><td>'+formatMoney(g.amount)+'</td><td>'+(g.amount/data.total*100).toFixed(1)+'%</td></tr>').join('')+'</tbody></table><p class="caption">存入不算支出；未分類保留在合計內。比例經四捨五入。</p></section>';
}

function memoryNavigation(view){
 return '<div class="memory-nav" role="group" aria-label="回憶檢視">'+[['diary','📖 日記'],['gallery','📷 相簿'],['calendar','📆 月曆']].map(([key,label])=>'<button type="button" class="button '+(key===view?'':'secondary')+'" data-tab="'+key+'" aria-pressed="'+(key===view)+'">'+label+'</button>').join('')+'</div>';
}
function memoryEvents(date){
 const events=[],add=(emoji,title,detail,action='',id='',tab='',planned=false)=>events.push({emoji,title,detail,action,id,tab,planned});
 observationRows('',currentPet(),date).forEach(r=>add(OBSERVATIONS[r.kind].emoji,OBSERVATIONS[r.kind].label+' · '+observationDetail(r),observationTime(r)+' · 日常觀察','editObservation',r.id));
 owned('diary_entries').filter(r=>r.occurred_on===date).forEach(r=>add('📖',r.note,'生活日記','editDiary',r.id));
 owned('health_records').forEach(r=>{
  if(r.occurred_on===date)add(r.weight_kg?'⚖️':'🩺',(labelKind[r.kind]||'健康')+' · '+r.note,(r.weight_kg?weightLabel(r.weight_kg):'健康紀錄'),'editHealth',r.id);
  if(r.next_visit_at&&localDate(new Date(r.next_visit_at))===date)add('🏥',r.clinic_name||'回診安排',new Date(r.next_visit_at).toLocaleTimeString('zh-TW',{hour:'2-digit',minute:'2-digit'})+' · 計畫回診','editHealth',r.id,'',true);
 });
 routineRows().filter(r=>routineOccursOn(r,date)).forEach(r=>add((ROUTINE_KINDS[r.kind]||ROUTINE_KINDS.custom)[0],r.title,'例行照護 · '+(date<localDate()?'未找到完成紀錄':'依目前排程預定'),'editRoutine',r.id,'',true));
 owned('walk_sessions').filter(r=>localDate(new Date(r.started_at))===date).forEach(r=>add('🌳',ACTIVITY[activityOf(r)][1],Math.ceil(Number(r.duration_seconds)/60)+' 分鐘'+(r.note?' · '+r.note:''),'','','walk'));
 owned('fund_transactions').filter(r=>r.occurred_on===date).forEach(r=>add('🪙',fundText(r),(r.kind==='deposit'?'存入 ':'支出 ')+formatMoney(r.amount_minor),'editFund',r.id));
 owned('media_assets').filter(r=>localDate(new Date(r.created_at))===date).forEach(()=>add('📷','照片回憶','開啟私人相簿','','','gallery'));
 owned('medications').forEach(m=>{
  const logs=owned('medication_logs').filter(l=>l.medication_id===m.id&&l.dose_on===date);
  const slots=medDueOn(m,date)?medSlots(m,date):[];
  // Actual historical logs remain visible after a medication is paused/edited.
  const entries=new Map(slots.map(slot=>[slot,{slot,log:doseLog(m,date,slot)}]));
  logs.forEach(log=>{if([...entries.values()].some(e=>e.log?.id===log.id))return;const slot=String(log.dose_time||'').slice(0,5);if(!entries.has(slot))entries.set(slot,{slot,log})});
  entries.forEach(({slot,log})=>{
   const planned=!log?'依目前排程 · '+(date<localDate()?'未找到打卡':'待記錄'):log.status==='taken'?'已給藥紀錄':'已略過紀錄';
   add('💊',m.name,(slot||'未指定時段')+' · '+planned,'editMedication',m.id,'',!log);
  });
 });
 return events;
}
function calendarMemory(){
 if(!currentPet())return home();
 const now=localDate(),selected=validDate(meta.memoryDate)?meta.memoryDate:now;
 const month=/^\d{4}-\d{2}$/.test(meta.memoryMonth||'')?meta.memoryMonth:selected.slice(0,7);
 const first=new Date(month+'-01T12:00:00'),start=new Date(first);start.setDate(1-first.getDay());
 const weekdays=['日','一','二','三','四','五','六'];let cells='';
 for(let i=0;i<42;i++){
  const d=new Date(start);d.setDate(start.getDate()+i);const day=localDate(d),events=filterMemoryEvents(day),inMonth=day.startsWith(month);
  cells+='<button type="button" class="calendar-day'+(inMonth?'':' other-month')+(day===now?' today':'')+'" data-action="memoryDay" data-id="'+day+'" aria-pressed="'+(day===selected)+'" aria-label="'+esc(day+(day===now?' 今天':'')+'，'+events.length+' 項紀錄或安排')+'"><span>'+d.getDate()+'</span><small aria-hidden="true">'+(events.length?events.length+' 項':'')+'</small></button>';
 }
 const events=filterMemoryEvents(selected);
 return heading('回憶月曆','紀錄與安排放在一起，隨時回頭找。')+memoryNavigation('calendar')+
 '<label class="field">事件類型</label><select class="input" data-memory-type>'+editOptions(MEMORY_TYPES,meta.memoryType||'')+'</select><label class="field">紀錄或計畫</label><select class="input" data-memory-state>'+editOptions([['','全部'],['actual','已記錄'],['planned','依目前排程的計畫']],meta.memoryState||'')+'</select><p class="smallprint">已記錄：實際填報。計畫：回診安排或依目前用藥排程產生，未打卡不代表已完成。</p>'+
 '<div class="calendar-toolbar"><button type="button" class="mini-button" data-action="memoryMonth" data-id="-1" aria-label="上個月">‹</button><label for="memory-month">月份 <input class="input" id="memory-month" type="month" min="1900-01" max="2199-12" value="'+month+'" data-memory-month></label><button type="button" class="mini-button" data-action="memoryMonth" data-id="1" aria-label="下個月">›</button><button type="button" class="mini-button" data-action="memoryToday">今天</button></div>'+
 '<div class="calendar-weekdays" aria-hidden="true">'+weekdays.map(d=>'<span>'+d+'</span>').join('')+'</div><div class="calendar-grid" aria-label="'+esc(month)+' 月曆">'+cells+'</div><p class="smallprint">數字包含紀錄與計畫；用藥計畫依目前排程顯示，未打卡不等於沒給藥。</p>'+section(selected+' · '+events.length+' 項')+
 (events.length?events.map(e=>row(e.emoji,e.title,e.detail,e.action?editButton(e.action,e.id):e.tab?'<button type="button" class="mini-button" data-tab="'+esc(e.tab)+'">查看</button>':'')).join(''):empty('這天還沒有紀錄或安排。<br><button class="button secondary" data-action="addDiary">寫一篇日記</button>'));
}
function changeMemoryMonth(delta){
 const base=meta.memoryMonth||localDate().slice(0,7),date=new Date(base+'-01T12:00:00');date.setMonth(date.getMonth()+delta);
 if(date.getFullYear()<1900||date.getFullYear()>2199)throw Error('月份範圍為 1900 至 2199 年');
 meta.memoryMonth=localDate(date).slice(0,7);meta.memoryDate=meta.memoryMonth+'-01';render();
}

/* PD-23-06: long lists render in pages so thousands of records stay responsive; search still covers everything. */
const LIST_PAGE=100;
const PAGE_SIZES={gallery:48};
function listLimit(key){const page=PAGE_SIZES[key]||LIST_PAGE,k=key+':'+(currentPet()?.id||'');return Math.max(page,Number(meta.listLimits?.[k])||page)}
/* PD-10-08: only the photos on screen are read from IndexedDB or signed; the rest wait for 顯示更多. */
function galleryAssets(){return owned('media_assets').sort((a,b)=>String(b.created_at).localeCompare(String(a.created_at))||String(a.id).localeCompare(String(b.id)))}
function galleryVisible(){return galleryAssets().slice(0,listLimit('gallery'))}
function pagedList(key,items,renderItem){const limit=listLimit(key),shown=items.slice(0,limit).map(renderItem).join(''),rest=items.length-limit;return shown+(rest>0?'<button type="button" class="button outline wide list-more" data-action="listMore" data-id="'+esc(key)+'">顯示更多（還有 '+rest+' 筆）</button>':'')}
function diary(){if(!currentPet())return home();const items=owned('diary_entries').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));return heading('回憶日記','每天都有值得留下的一個瞬間。')+memoryNavigation('diary')+`<button class="button wide" data-action="addDiary">＋ 記錄今天的故事</button>`+'<button type="button" class="button outline wide" data-action="recordSearch">⌕ 搜尋所有紀錄</button>'+anniversaries()+section('回憶時間軸')+(items.length?pagedList('diary',items,d=>row(moodIcon[d.mood]||'🐾',d.note,d.occurred_on+recorderSuffix(d),editButton('editDiary',d.id))):empty('還沒有日記。<br>從今天的第一個小故事開始，也可以補登過去的日子。<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="addDiary">＋ 寫第一篇日記</button>'))}
function health(){if(!currentPet())return home();const rs=owned('health_records').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));const ms=owned('medications').slice().sort((a,b)=>medicationPriority(a)-medicationPriority(b)||String(a.id).localeCompare(String(b.id)));const logs=owned('medication_logs');const today=localDate();const visits=upcomingVisits();
return heading('健康檔案','把就醫、體重、疫苗和醫囑整理在一起。')+(isMemorialPet(currentPet())?'<div class="card-note" role="status" data-memorial-health>🌈 紀念模式：紀錄都保留，也可以補記；新的照護提醒不再加入行事曆。仍在進行的用藥可按「結束療程」。</div>':'')+(visits.length?visits.slice(0,2).map(visitCard).join(''):'')+`<div class="two-buttons"><button class="button" data-action="addHealth">＋ 健康紀錄</button><button class="button secondary" data-action="addMedication">＋ 用藥</button></div><div class="two-buttons"><button class="button outline" data-action="vetSummary">🩺 看診準備包</button><button class="button outline" data-action="careHandoff">📋 照護交接卡</button></div><button class="button outline wide" data-action="petDocuments">📁 毛孩文件${meta.mode==='guest'&&petDocs(currentPet().id).length?'（'+petDocs(currentPet().id).length+'）':''}</button><div class="two-buttons"><button class="button outline" data-action="visitOverview">💉 疫苗與回診</button><button class="button outline" data-action="weeklyReview">📊 本週回顧</button></div>${section('用藥與提醒')}`+
(ms.length?ms.map(m=>`<div class="entry medicate${m.active?'':' inactive'}"><div class="entry-emoji">💊</div><div class="entry-text"><strong>${esc(m.name)}${m.dose?` <span class="dose">${esc(m.dose)}</span>`:''}</strong><small>${m.active?esc(medScheduleText(m)):'✔ 療程已結束'}${m.instructions?' · '+esc(m.instructions):''}</small><button type="button" class="mini-link dose-history-link" data-action="medDoseHistory" data-id="${esc(m.id)}">用藥紀錄明細</button></div>${editButton('editMedication',m.id)}${m.active?medicationActions(m,today):''}</div>`).join(''):empty('尚未建立用藥。<br>依獸醫處方新增後，可每天打卡並加入 iPhone 行事曆提醒。<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="addMedication">＋ 新增用藥</button>'))+
`<p class="caption">提醒由 iPhone 行事曆發出；打卡按鈕只用來保存紀錄，PawDays 不提供任何藥物／劑量建議。</p>`+careRoutineSection()+observationToday()+observationHistory()+quickUndoNotice()+weightTrend()+section('醫療時間軸')+(rs.length?pagedList('health',rs,r=>row(r.kind==='weight'?'⚖️':'🩺',`${labelKind[r.kind]||'其他'} · ${r.note}`,r.occurred_on+(r.weight_kg?` · ${weightLabel(r.weight_kg)}`:'')+(r.clinic_name?` · ${r.clinic_name}`:'')+recorderSuffix(r),editButton('editHealth',r.id))):empty('還沒有健康紀錄。<br>就醫、疫苗、檢查和體重都能記在這裡，之後會排成時間軸並帶入看診準備包。<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="addHealth">＋ 新增第一筆健康紀錄</button>'))}
/* Expense categories ride in a controlled first note line ("分類：醫療") so no schema change is needed. */
const FUND_CATS=[['醫療','🩺'],['飼料零食','🥣'],['用品','🧺'],['美容','✂️'],['保險','🛡️'],['寄宿保母','🏠'],['其他','🧾']];
function fundCategoryKey(){return 'pawdays-fund-cats:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet()?.id||''])}
function fundCategoryName(raw){
 const name=String(raw||'').normalize('NFKC').trim();
 if(!name||name.length>24||/[\u0000-\u001f\u007f]/u.test(name)||name.startsWith('分類:'))throw Error('分類名稱請填 1–24 個字，不能包含換行或控制字元');
 return name;
}
function customFundCategories(){
 try{
  const raw=JSON.parse(localStorage.getItem(fundCategoryKey())||'[]');
  if(!Array.isArray(raw)||raw.length>50)return [];
  return raw.filter(c=>c&&typeof c.name==='string'&&typeof c.active==='boolean'&&c.name.length<=24&&c.name.length>0&&!/[\u0000-\u001f\u007f]/u.test(c.name)).map(c=>({name:c.name,active:c.active}));
 }catch{return []}
}
function allFundCategories(){return [...FUND_CATS.map(([name,emoji])=>({name,emoji,active:true,builtin:true})),...customFundCategories().map(c=>({...c,emoji:'🧾',builtin:false}))]}
function saveFundCategories(values){
 if(!currentPet())throw Error('請先選擇毛孩');
 if(values.length>50)throw Error('自訂分類已達上限 50 個，請先停用不使用的分類');
 try{localStorage.setItem(fundCategoryKey(),JSON.stringify(values))}
 catch{throw Error('裝置無法保存分類設定，請檢查儲存空間')}
}
function addFundCategory(raw){
 const name=fundCategoryName(raw),all=allFundCategories();
 if(all.some(c=>c.name.toLocaleLowerCase()===name.toLocaleLowerCase()))throw Error('已經有同名的支出分類');
 const custom=customFundCategories();saveFundCategories([...custom,{name,active:true}]);
}
function renameFundCategory(index,oldName,newName){
 const cats=customFundCategories(),entry=cats[index];
 if(!entry||!entry.active||entry.name!==oldName)throw Error('分類已變更，請重新開啟管理');
 const name=fundCategoryName(newName);
 if(allFundCategories().some(c=>c.name.toLocaleLowerCase()===name.toLocaleLowerCase()))throw Error('已經有同名分類');
 // Do not rewrite past transactions: the old name remains archived and readable.
 cats[index]={...entry,active:false};cats.push({name,active:true});saveFundCategories(cats);
}
function fundCategoryManage(){
 const list=customFundCategories();
 modal('管理支出分類','<p class="smallprint">自訂分類只在這台裝置保存，依帳號和毛孩隔離。重新命名或停用不會更改歷史紀錄；雲端跨裝置分類設定尚未同步。</p>'+
  '<form data-form="fundCategoryAdd"><input type="hidden" name="scope" value="'+esc(fundCategoryKey())+'">'+
  field('新增分類名稱','category_name','text','required maxlength="24"')+
  '<button class="button wide" type="submit">新增分類</button></form>'+
  (list.length?'<div class="line"></div>'+list.map((c,i)=>
    '<div class="entry"><div class="entry-text"><strong>'+esc(c.name)+'</strong><small>'+(c.active?'可選擇':'已停用 · 歷史仍保留')+'</small></div>'+
    (c.active?'<button type="button" class="mini-button" data-action="fundCategoryRename" data-id="'+i+'">改名</button>':'')+
    '<button type="button" class="mini-button" data-action="fundCategoryToggle" data-id="'+i+'">'+(c.active?'停用':'啟用')+'</button></div>').join(''):'<p class="caption">尚未新增自訂分類，仍可直接使用原有的七種分類。</p>'));
}
function fundCategoryRenameModal(index){
 const cats=customFundCategories(),entry=cats[index];
 if(!entry?.active)throw Error('分類已變更，請重新開啟管理');
 modal('重新命名支出分類',
  '<p class="smallprint">舊紀錄不會被改寫。改名後的舊分類會保留，方便查看歷史。</p>'+
  '<form data-form="fundCategoryRename"><input type="hidden" name="scope" value="'+esc(fundCategoryKey())+'">'+
  '<input type="hidden" name="index" value="'+index+'"><input type="hidden" name="old_name" value="'+esc(entry.name)+'">'+
  field('新的分類名稱','category_name','text','required maxlength="24" value="'+esc(entry.name)+'"')+
  '<button type="submit" class="button wide">儲存新名稱</button></form>');
}
function fundWholeAmount(raw,allowZero=false){
 const input=String(raw??'').trim();
 if(!input)throw Error('請輸入金額');
 if(!/^\d{1,9}$/.test(input))throw Error('金額請輸入一般整數，不支援小數或科學記號');
 const value=Number(input);
 if(!Number.isSafeInteger(value)||value>999999999||(!allowZero&&value===0))throw Error('金額超出允許範圍');
 return value;
}
function fundEditAmountMinor(raw,row){
 // Existing split expenses can contain cents; preserve them when editing a note or date.
 if(Number(row.amount_minor)%100===0)return fundWholeAmount(raw)*100;
 const input=String(raw??'').trim();
 if(!/^\d{1,9}(?:\.\d{1,2})?$/.test(input))throw Error('金額最多兩位小數，不支援科學記號');
 const [whole,cents='']=input.split('.'),minor=Number(whole)*100+Number(cents.padEnd(2,'0'));
 if(!Number.isSafeInteger(minor)||minor<1||minor>99999999900)throw Error('金額超出允許範圍');
 return minor;
}
function fundParts(t){
 const lines=String(t.note||'').split('\n'),m=t.kind==='expense'?/^分類：([^\n]{1,24})$/u.exec(lines[0]||''):null;
 const cat=m?m[1]:'';return {cat,note:(cat?lines.slice(1):lines).join('\n').trim()};
}
function fundNote(kind,cat,note){
 note=String(note||'').trim();if(kind!=='expense'||!cat)return note||(kind==='expense'?'支出':'存入');
 cat=fundCategoryName(cat);
 return ('分類：'+cat+(note?'\n'+note:'')).slice(0,300);
}
function fundText(r){const f=fundParts(r);return f.cat?f.cat+(f.note?' · '+f.note:''):(f.note||r.note)}
function fundCatEmoji(cat){return (FUND_CATS.find(([c])=>c===cat)||[,'🧾'])[1]}
function fundCatChips(current=''){
 const options=allFundCategories().filter(c=>c.active||c.name===current);
 if(current&&!options.some(c=>c.name===current))options.push({name:current,emoji:'🧾',active:false});
 return '<label class="field">支出分類</label><div class="batch-chips fund-cats">'+options.map(c=>
  '<label><input type="radio" name="category" value="'+esc(c.name)+'"'+(c.name===current?' checked':'')+'><span>'+c.emoji+' '+esc(c.name)+(c.active?'':'（舊分類）')+'</span></label>').join('')+'</div>';
}
function fundMonthSummary(){
 const month=localDate().slice(0,7),prev=new Date(Date.UTC(Number(month.slice(0,4)),Number(month.slice(5,7))-2,1)).toISOString().slice(0,7);
 const exp=owned('fund_transactions').filter(r=>r.kind==='expense'),cur=exp.filter(r=>r.occurred_on.startsWith(month)),last=exp.filter(r=>r.occurred_on.startsWith(prev));
 const sum=rs=>rs.reduce((n,r)=>n+Number(r.amount_minor),0),total=sum(cur),lastTotal=sum(last);
 if(!total&&!lastTotal)return '';
 const by=[...new Set(cur.map(r=>fundParts(r).cat||'其他'))].map(c=>[c,fundCatEmoji(c),sum(cur.filter(r=>(fundParts(r).cat||'其他')===c))]).filter(x=>x[2]>0).sort((a,b)=>b[2]-a[2]);
 const diff=total-lastTotal;
 return '<div class="panel fund-month"><p class="caption">本月支出</p><div class="fund-month-total">'+formatMoney(total)+'</div><small class="fund-diff">'+(lastTotal?'比上月'+(diff>=0?'多 ':'少 ')+formatMoney(Math.abs(diff)):'上月沒有支出紀錄')+'</small>'+
  (by.length?fundChartToggle():'')+(by.length&&fundChartKind()==='pie'?fundPie(by,total):
  by.map(([c,e,v])=>'<div class="fund-bar"><span class="fund-bar-label">'+e+' '+esc(c)+'</span><span class="fund-bar-track"><span style="width:'+Math.max(4,Math.round(v/total*100))+'%"></span></span><span class="fund-bar-value">'+formatMoney(v)+'</span></div>').join(''))+'</div>';
}
/* Monthly spending chart: bars stay the default; a pie is optional and remembered on this device only. */
const FUND_CHART_KEY='pawdays-fund-chart',FUND_PIE_COLORS=['#985b45','#416b54','#c08a2e','#5b6fa8','#a8577e','#4f8f8f','#7d6b4f','#8a8f98'];
function fundChartKind(){if(meta.fundChartPref)return meta.fundChartPref;try{return localStorage.getItem(FUND_CHART_KEY)==='pie'?'pie':'bar'}catch{return 'bar'}}
function fundChartToggle(){const k=fundChartKind();return '<div class="segmented fund-chart-toggle" role="group" aria-label="圖表樣式">'+[['bar','長條圖'],['pie','圓餅圖']].map(([v,l])=>'<button type="button" class="'+(k===v?'on':'')+'" aria-pressed="'+(k===v)+'" data-action="fundChart" data-id="'+v+'">'+l+'</button>').join('')+'</div>'}
function fundPieSlices(by,total){
 const top=by.slice(0,7),rest=by.slice(7),list=rest.length?[...top,['其他（合併）','🧾',rest.reduce((n,x)=>n+x[2],0)]]:top;
 let acc=0;return list.map(([c,e,v],i)=>{const start=acc;acc+=v;return {cat:c,emoji:e,value:v,color:FUND_PIE_COLORS[i%FUND_PIE_COLORS.length],start:start/total,end:acc/total,pct:Math.round(v/total*1000)/10}});
}
function fundPie(by,total){
 const slices=fundPieSlices(by,total),pt=f=>{const a=2*Math.PI*f-Math.PI/2;return (50+40*Math.cos(a)).toFixed(3)+' '+(50+40*Math.sin(a)).toFixed(3)};
 const paths=slices.map(s=>s.end-s.start>=0.9999?'<circle cx="50" cy="50" r="40" fill="'+s.color+'" stroke="var(--paper,#fffdfa)" stroke-width="1.5"/>':'<path d="M50 50 L'+pt(s.start)+' A40 40 0 '+(s.end-s.start>0.5?1:0)+' 1 '+pt(s.end)+' Z" fill="'+s.color+'" stroke="var(--paper,#fffdfa)" stroke-width="1.5"/>').join('');
 return '<div class="fund-pie"><svg viewBox="0 0 100 100" role="img" aria-label="本月支出分類圓餅圖">'+paths+'<circle cx="50" cy="50" r="18" fill="var(--paper,#fffdfa)"/></svg><ul class="fund-pie-legend">'+
  slices.map(s=>'<li><span class="fund-pie-dot" style="background:'+s.color+'"></span>'+s.emoji+' '+esc(s.cat)+'<b>'+s.pct+'%</b><small>'+formatMoney(s.value)+'</small></li>').join('')+'</ul></div>';
}
function fundPageLimit(){
 // Listing pagination belongs to one account + one pet, never carry a larger page to another animal.
 const scope=trackerKey();
 if(meta.fundPageScope!==scope){meta.fundPageScope=scope;meta.fundPageLimit=20}
 return meta.fundPageLimit;
}
function fund(){if(!currentPet())return home();const goal=Number(currentPet().fund_target_minor||0),balance=moneyBalance(),pct=goal?Math.max(0,Math.min(100,balance/goal*100)):0,rs=owned('fund_transactions').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on)||String(b.created_at||'').localeCompare(String(a.created_at||''))||String(b.id).localeCompare(String(a.id))),limit=fundPageLimit(),visible=rs.slice(0,limit);return heading('寵物基金','把未來的醫療與照護費用慢慢準備起來。')+`<div class="panel"><p class="caption">目前記帳餘額</p><div class="figure">${formatMoney(balance)}</div><div class="stat" style="margin-top:11px"><small>儲蓄目標 ${formatMoney(goal)}</small><small>${pct.toFixed(0)}%</small></div><div class="progress"><span style="width:${pct}%"></span></div><button class="button secondary wide" data-action="fundGoal">調整儲蓄目標</button></div><div class="two-buttons" style="margin-top:12px"><button class="button" data-action="fundDeposit">＋ 存入基金</button><button class="button outline" data-action="fundExpense">－ 記錄支出</button></div><button type="button" class="button outline wide" data-action="fundPeriod">查看期間收支摘要</button><button type="button" class="button outline wide" data-action="fundCategoryManage">⚙️ 管理支出分類</button>${fundMonthSummary()}${section('基金流水帳')}`+(rs.length?'<p class="caption">共 '+rs.length+' 筆，顯示 '+visible.length+' 筆；餘額和統計包含全部紀錄。</p>'+visible.map(x=>{const f=fundParts(x);return row(x.kind==='deposit'?'💚':fundCatEmoji(f.cat),f.cat?(f.cat+(f.note?' · '+f.note:'')):f.note||'支出',x.occurred_on,`<span class="fund-amount ${x.kind==='deposit'?'deposit':'expense'}">${x.kind==='deposit'?'+':'−'}${formatMoney(x.amount_minor)}</span>${editButton('editFund',x.id)}`)}).join('')+(visible.length<rs.length?'<button type="button" class="button secondary wide" data-action="fundMore">查看更多（目前 '+visible.length+' / '+rs.length+' 筆）</button>':''):empty(uiCopy('尚無收支紀錄。','No transactions yet.')+'<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="fundDeposit">'+uiCopy('＋ 存入第一筆基金','+ Add your first deposit')+'</button>'))+`<p class="caption">基金是手動帳本，不會代你保管資金或連結銀行帳戶。</p>`}
function timerString(s){return [Math.floor(s/3600),Math.floor(s%3600/60),Math.floor(s%60)].map(x=>String(x).padStart(2,'0')).join(':')}
function walkElapsed(){return meta.walkSeconds+(meta.activeWalk?Math.max(0,Math.floor((Date.now()-meta.activeWalk)/1000)):0)}
function walkDraftKey(){return 'pawdays-activity-draft:'+JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id])}
function checkpointWalk(){
 if(!meta.activeWalk&&!meta.walkSeconds&&!meta.walkSaveAttempt)return;
 if(meta.walkScope&&JSON.stringify(meta.walkScope.scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]))return;
 meta.walkScope??={scope:[meta.mode,meta.user?.id||null,currentPet()?.id],id:uuid(),startedAt:Date.now()-walkElapsed()*1000};
 const d={version:1,...meta.walkScope,type:currentActivityType(),seconds:meta.walkSeconds,runningSince:meta.activeWalk,savedAt:Date.now(),attempt:meta.walkSaveAttempt||null};
 try{localStorage.setItem(walkDraftKey(),JSON.stringify(d));meta.walkDraftError=false}catch{meta.walkDraftError=true}
}
function readWalkDraft(){
 try{const d=JSON.parse(localStorage.getItem(walkDraftKey())||'null');if(!d)return null;
  if(d.version!==1||JSON.stringify(d.scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id])||typeof d.id!=='string'||!Number.isInteger(d.seconds)||d.seconds<0||!Number.isFinite(d.startedAt)||!Number.isFinite(d.savedAt)||d.runningSince!=null&&!Number.isFinite(d.runningSince)||!Object.hasOwn(ACTIVITY,d.type))throw Error();
  if(d.attempt){const a=d.attempt,keys=['id','pet_id','started_at','ended_at','duration_seconds','activity_type','entry_mode',...(meta.mode==='cloud'?['owner_id']:[])];if(Object.keys(a).some(k=>!keys.includes(k))||a.id!==d.id||a.pet_id!==currentPet()?.id||meta.mode==='cloud'&&a.owner_id!==meta.user?.id||a.entry_mode!=='timer'||a.activity_type!==d.type||!Number.isInteger(a.duration_seconds)||a.duration_seconds<1||a.duration_seconds>86400||a.duration_seconds!==d.seconds||d.runningSince!=null||Date.parse(a.started_at)!==d.startedAt||!Number.isFinite(Date.parse(a.ended_at))||Date.parse(a.ended_at)<d.startedAt)throw Error()}
  if(owned('walk_sessions').some(r=>r.id===d.id)){try{localStorage.removeItem(walkDraftKey())}catch{}return null}
  const elapsed=d.seconds+(d.runningSince?Math.max(0,Math.floor((Date.now()-d.runningSince)/1000)):0);return {...d,elapsed,needsReview:elapsed>86400||d.savedAt>Date.now()+60000||d.startedAt>Date.now()+60000||d.runningSince>Date.now()+60000};
 }catch{return {invalid:true}}
}
function walkDraftBanner(){
 if(meta.activeWalk||meta.walkSeconds||meta.walkSaveAttempt)return meta.walkDraftError?'<p class="card-note">目前無法保存裝置計時暫存，請完成後確認紀錄或使用補登。</p>':'';
 const d=readWalkDraft();if(!d)return '';
 if(d.invalid||d.needsReview)return '<div class="card-note" role="status">'+(d.invalid?'裝置計時暫存無法讀取。':'活動計時需要核對。')+'請使用補登確認時長。<button type="button" class="mini-button" data-action="addActivity">補登活動</button><button type="button" class="mini-button" data-action="discardWalkDraft">移除計時暫存</button></div>';
 return '<div class="card-note" role="status">'+esc(currentPet().name)+' 有未結束的'+ACTIVITY[d.type][1]+'：'+timerString(d.elapsed)+(d.runningSince?'（包含離開 App 的時間）':'（上次已暫停）')+'<div class="two-buttons"><button type="button" class="button" data-action="resumeWalkDraft">恢復這次活動</button><button type="button" class="button outline" data-action="discardWalkDraft">取消這次活動</button></div></div>';
}
function clearWalkDraft(){try{localStorage.removeItem(walkDraftKey())}catch{}meta.walkScope=null;meta.walkSaveAttempt=null;meta.walkDraftError=false}
function restoreWalkDraft(){const d=readWalkDraft();if(!d||d.invalid||d.needsReview)throw Error('計時暫存需要核對，請使用補登');meta.activityType=d.type;meta.walkScope={scope:d.scope,id:d.id,startedAt:d.startedAt,tried:Boolean(d.tried||d.attempt)};meta.walkSaveAttempt=d.attempt||null;meta.walkSeconds=d.elapsed;meta.activeWalk=d.runningSince&&!d.attempt?Date.now():null;checkpointWalk();render()}
async function saveCurrentWalk(){
 if(meta.busy||meta.walkSaving)return;const p=currentPet(),seconds=walkElapsed();if(!p||seconds<1)throw Error('請先開始計時');if(seconds>86400)throw Error('活動超過 24 小時，請核對後以補登保存');
 checkpointWalk();const c=meta.walkScope;if(JSON.stringify(c.scope)!==JSON.stringify([meta.mode,meta.user?.id||null,p.id]))throw Error('活動所屬毛孩或帳號已切換');
 const alive=()=>JSON.stringify(c.scope)===JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]);meta.walkSaving=true;
 try{
 meta.walkSeconds=seconds;meta.activeWalk=null;const now=new Date();
 meta.walkSaveAttempt??={id:c.id,pet_id:p.id,started_at:new Date(c.startedAt).toISOString(),ended_at:now.toISOString(),duration_seconds:seconds,activity_type:currentActivityType(),entry_mode:'timer',...(meta.mode==='cloud'?{owner_id:meta.user.id}:{})};checkpointWalk();const values=meta.walkSaveAttempt;
 if(meta.tab==='walk')render();
 const existing=meta.state.walk_sessions.find(r=>r.id===c.id);
 if(!existing){
  if(meta.mode==='cloud'&&c.tried){const client=await getClient();if(!alive())throw Error('帳號或毛孩已切換，請回原帳號確認活動');const check=await client.from('walk_sessions').select('*').eq('id',c.id).eq('owner_id',c.scope[1]).eq('pet_id',p.id).maybeSingle();if(!alive())throw Error('帳號或毛孩已切換，請回原帳號確認活動');if(check.error)throw Error('尚未確認保存結果，請連線後再重試');if(check.data){if(Object.keys(values).some(k=>k.endsWith('_at')?Date.parse(check.data[k])!==Date.parse(values[k]):check.data[k]!==values[k]))throw Error('活動紀錄已變更，請先重新同步');meta.state.walk_sessions.push(check.data)}else await write('walk_sessions',values)}
  else{c.tried=true;checkpointWalk();await write('walk_sessions',values)}
 }
 if(!alive())return;
 meta.walkSeconds=0;meta.activeWalk=null;clearWalkDraft();await afterWrite(ACTIVITY[values.activity_type][1]+'紀錄已保存',null,c.scope);
 }finally{meta.walkSaving=false;if(alive()&&meta.tab==='walk')render()}
}
function activityMinutesText(seconds){return seconds>0&&seconds<6?'少於 0.1 分':Number((seconds/60).toFixed(1)).toLocaleString('zh-TW')+' 分'}
function activityReportData(from,to,type='',bounded=true){
 if(!validRecordDate(from)||!validRecordDate(to)||from>to||bounded&&dayNumber(to)-dayNumber(from)>365)throw Error('請選擇今天以前、最多 366 天的有效日期範圍');
 if(type&&!Object.hasOwn(ACTIVITY,type))throw Error('活動類型不正確');
 const rows=owned('walk_sessions').filter(r=>{const d=localDate(new Date(r.started_at));return d>=from&&d<=to&&(!type||activityOf(r)===type)}).slice().sort((a,b)=>b.started_at.localeCompare(a.started_at)||String(a.id).localeCompare(String(b.id)));
 const seconds=rows.reduce((n,r)=>n+Number(r.duration_seconds||0),0),days=new Set(rows.map(r=>localDate(new Date(r.started_at)))).size;
 return {rows,seconds,days,byType:Object.entries(ACTIVITY).map(([k,[emoji,label]])=>{const group=rows.filter(r=>activityOf(r)===k);return {kind:k,emoji,label,count:group.length,seconds:group.reduce((n,r)=>n+Number(r.duration_seconds||0),0)}})};
}
function activitySummaryLines(from,to){const d=activityReportData(from,to,'',false);return ['【活動統計】',from+' ～ '+to,d.rows.length?d.rows.length+' 次 · '+activityMinutesText(d.seconds)+' · '+d.days+' 天有紀錄':'這段期間尚無活動紀錄。',...d.byType.filter(g=>g.count).map(g=>g.label+'：'+g.count+' 次 · '+activityMinutesText(g.seconds)),'依活動開始的本機日期歸屬；未記錄不表示沒有活動。']}
function activityPeriodSummary(from=addDays(localDate(),-6),to=localDate(),type=''){
 const pet=currentPet();if(!pet)throw Error('請先建立毛孩');const data=activityReportData(from,to,type);
 modal('活動期間統計','<p class="caption">'+esc(pet.name)+' · '+from+' ～ '+to+'</p><form data-form="activityPeriod"><input type="hidden" name="scope" value="'+esc(trackerKey())+'"><div class="time-row two"><div>'+field('開始日期','period_from','date','required value="'+from+'"')+'</div><div>'+field('結束日期','period_to','date','required value="'+to+'"')+'</div></div><label class="field">活動類型</label><select class="input" name="activity_type">'+editOptions([['','全部活動'],...Object.entries(ACTIVITY).map(([k,v])=>[k,v[1]])],type)+'</select><button type="submit" class="button wide">更新統計</button></form><div class="two-buttons"><button type="button" class="mini-button" data-action="activityPeriodRange" data-id="7">近 7 天</button><button type="button" class="mini-button" data-action="activityPeriodRange" data-id="30">近 30 天</button></div><div class="card-note activity-period-total" role="status">'+data.rows.length+' 次 · '+activityMinutesText(data.seconds)+' · '+data.days+' 天有活動紀錄</div>'+data.byType.map(g=>row(g.emoji,g.label,g.count+' 次 · '+activityMinutesText(g.seconds))).join('')+'<p class="smallprint">依活動開始的本機日期歸屬；跨午夜也列在開始那天。沒有紀錄不代表沒有活動。</p><div data-activity-report-rows></div><button type="button" class="button outline wide" data-action="activityPeriodMore">載入更多</button>');
 const sheet=document.querySelector('.modal');sheet._activityReport={scope:trackerKey(),rows:data.rows,limit:20};renderActivityReportRows(sheet);
}
function renderActivityReportRows(sheet){
 const report=sheet?._activityReport;if(!report||report.scope!==trackerKey())throw Error('帳號或毛孩已切換，請重新開啟活動統計');
 sheet.querySelector('[data-activity-report-rows]').innerHTML=report.rows.slice(0,report.limit).map(r=>row(ACTIVITY[activityOf(r)][0],ACTIVITY[activityOf(r)][1]+(r.entry_mode==='manual'?'（補登）':''),new Date(r.started_at).toLocaleString('zh-TW',{year:'numeric',month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})+(r.note?' · '+r.note:''),activityMinutesText(Number(r.duration_seconds)))).join('')||empty('所選期間沒有活動紀錄。');
 sheet.querySelector('[data-action=activityPeriodMore]').hidden=report.limit>=report.rows.length;
}
function walk(){if(!currentPet())return home();const pet=currentPet(),pendingDraft=!meta.activeWalk&&!meta.walkSeconds&&!meta.walkSaveAttempt?readWalkDraft():null,type=pendingDraft&&!pendingDraft.invalid?pendingDraft.type:currentActivityType(),[em,label]=ACTIVITY[type];
const all=owned('walk_sessions').sort((a,b)=>b.started_at.localeCompare(a.started_at));const weekStart=addDays(localDate(),-6),week=all.filter(x=>{const d=localDate(new Date(x.started_at));return d>=weekStart&&d<=localDate()});
const minutes=rows=>activityMinutesText(rows.reduce((s,x)=>s+Number(x.duration_seconds),0));const running=Boolean(meta.activeWalk||meta.walkSeconds>0);
const byType=Object.keys(ACTIVITY).map(t=>[t,week.filter(x=>activityOf(x)===t)]).filter(([,rows])=>rows.length).map(([t,rows])=>ACTIVITY[t][1]+' '+rows.length+' 次').join('・');
return heading('活動紀錄','散步、玩耍，陪牠動一動。')+walkDraftBanner()+
(v25Ready()?`<div class="segmented" role="radiogroup" aria-label="活動類型">${['walk','play'].map(t=>`<button type="button" role="radio" aria-checked="${t===type}" class="${t===type?'on':''}" data-action="activityType" data-id="${t}"${pendingDraft||running&&t!==type?' disabled':''}>${ACTIVITY[t][0]} ${ACTIVITY[t][1]}</button>`).join('')}</div>`:'')+
(pendingDraft?'':isMemorialPet(pet)&&!running?`<div class="walk-circle memorial-walk" data-memorial-walk><div class="walk-face">${petFace(pet)}</div><p class="eyeline">🌈 ${esc(pet.name)} 在紀念模式中，不再開始新的計時。</p><p class="caption">一起走過的每一段路都保留在下方。想補記以前的散步，可以用「補登一筆」。</p></div>`:`<div class="walk-circle"><div class="walk-face">${petFace(pet)}</div><p class="eyeline">${type==='play'?'來一起玩一下吧！':type==='walk'?'今天要不要一起出去走走？':'今天一起動一動吧！'}</p><div class="timer" id="timer">${timerString(walkElapsed())}</div><div class="two-buttons"><button class="button" data-action="walkToggle"${meta.walkSaving?' disabled':''}>${meta.activeWalk?'暫停計時':walkElapsed()?'繼續計時':'開始計時'}</button><button class="button secondary" data-action="walkSave"${meta.walkSaving?' disabled aria-busy="true"':!meta.activeWalk&&walkElapsed()<1?' disabled':''}>${meta.walkSaving?'儲存中…':'完成'+label}</button></div>${running?`<button class="button outline wide" style="margin-top:10px" data-action="walkReset"${meta.walkSaving?' disabled':''}>取消本次計時</button>`:''}</div>`)+
(v25Ready()?`<button class="button outline wide" data-action="addActivity">＋ 補登一筆（忘了計時也沒關係）</button>`:cloudUpgradeNote())+
`<div class="grid2" style="margin-top:12px"><div class="panel"><span class="emoji">📆</span><strong>${week.length} 次</strong><span class="desc">最近 7 天${byType?'・'+esc(byType):''}</span></div><div class="panel"><span class="emoji">⏱</span><strong>${minutes(week)}</strong><span class="desc">最近 7 天活動時間</span></div></div>${section('活動歷史','activityPeriod','期間統計')}`+
(all.length?all.map(x=>{const [e,l]=ACTIVITY[activityOf(x)];return row(e,l+(x.entry_mode==='manual'?'（補登）':''),new Date(x.started_at).toLocaleString('zh-TW',{year:'numeric',month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})+(x.note?' · '+x.note:''),activityMinutesText(Number(x.duration_seconds))+recordDeleteButton('walk_sessions',x.id))}).join(''):empty('還沒有活動紀錄。<br>用上方計時開始散步或遊戲，或補記一筆已完成的活動。'+(v25Ready()?'<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="addActivity">＋ 補記活動</button>':'')))+`<p class="caption">計時會暫存在這台裝置；回到 App 可核對後恢復。清除網站資料會移除暫存。</p>`}
function gallery(){if(!currentPet())return home();const all=galleryAssets(),imgs=all.slice(0,listLimit('gallery')),moreCount=all.length-imgs.length;return heading('回憶相簿','把牠的模樣，好好收藏。')+memoryNavigation('gallery')+`<button class="button wide" data-action="addDiary">＋ 日記與照片</button><div class="card-note">${meta.mode==='cloud'?'☁️ 已上傳的圖片儲存在私人儲存桶，以限時連結檢視。':'📱 本機試用照片存於此瀏覽器的 IndexedDB，可能因清除網站資料而遺失；完整 ZIP 備份可包含照片，請妥善保存。'}</div>${section('照片回憶')}<div class="gallery">${imgs.map(x=>`<button class="gallery-item" data-action="viewPhoto" data-id="${x.id}"><div class="thumb">${meta.photoUrls[x.id]?`<img src="${esc(meta.photoUrls[x.id])}" alt="毛孩照片" loading="lazy">`:'📷'}</div><div class="date">${new Date(x.created_at).toLocaleDateString('zh-TW')}${observationForPhoto(x)?' · 🩺 觀察':''}</div></button>`).join('')}</div>${moreCount>0?'<button type="button" class="button outline wide list-more" data-action="listMore" data-id="gallery">'+esc(uiCopy('顯示更多照片（還有 '+moreCount+' 張）','Show more photos ('+moreCount+' more)'))+'</button>':''}${imgs.some(x=>!meta.photoUrls[x.id])?'<button type="button" class="button outline wide" data-action="photoReload">重新載入照片</button><p class="smallprint">還沒顯示的照片不代表遺失；可重新載入，或稍後再開相簿。</p>':''}${!imgs.length?empty('還沒有照片。<br><button type="button" class="button secondary" data-action="emptyAdd" data-id="addDiary">📷 寫日記並加入第一張照片</button>'):''}`}
function updateConnectionUI(){
 const banner=$('connection-banner');
 if(!banner)return;
 const offline=navigator.onLine===false;
 banner.hidden=!offline;
 if(offline)banner.textContent=meta.mode==='cloud'
  ?'⚠️ 裝置目前回報離線。雲端新增與修改暫停；請連線後重新同步再操作。'
  :'⚠️ 裝置目前回報離線。既有頁面仍可試用，但此手機的本機資料尚未雲端備份。';
}
function applyControlColors(root=document){root.querySelectorAll('[data-action],[data-with-calendar],[data-med-calendar]').forEach(b=>{
 if(/calendar|remind/i.test(b.dataset.action||'')||b.hasAttribute('data-with-calendar')||b.hasAttribute('data-med-calendar'))b.classList.add('reminder-button');
 const base=[meta.mode,meta.user?.id||null,currentPet()?.id],a=b.dataset.action;
 if(['routineDone','editRoutine'].includes(a)&&routineReverts.has(JSON.stringify([...base,b.dataset.id]))||['dose','doseOn'].includes(a)&&doseActions.has(JSON.stringify([...base,b.dataset.id,a==='doseOn'?b.dataset.slot.split('|')[0]:localDate(),a==='doseOn'?b.dataset.slot.split('|')[1]:b.dataset.slot]))){b.disabled=true;b.setAttribute('aria-busy','true')}
 })}
// Keep keyboard/switch-control users at the task they just changed. A completed
// task may now live in a closed disclosure; focus its summary without opening it.
function focusControlOrDisclosure(button){
 if(!button)return;
 const closed=button.closest('details:not([open])'),target=closed?closed.querySelector('summary'):button;
 if(target&&!target.disabled)target.focus({preventScroll:true});
}
function rememberTaskControl(screen=$('screen'),scope=screen.dataset.focusScope,tab=screen.dataset.focusTab){
 const active=document.activeElement,session=screen.closest('.modal')?._taskSession;
 if(!screen.contains(active))return null;
 const group=active.matches('summary')?active.parentElement:null;
 if(group?.matches('[data-completed],[data-collapse-key]'))return {scope,tab,session,group:group.hasAttribute('data-completed')?'completed':group.dataset.collapseKey};
 if(!active.matches('[data-action=dose],[data-action=routineDone],[data-action=weightRange],[data-action=activityType]'))return null;
 return {scope,tab,session,action:active.dataset.action,id:active.dataset.id,slot:active.dataset.slot};
}
function restoreTaskControl(saved,screen=$('screen')){
 const sheet=screen.closest('.modal'),active=document.activeElement;
 if(!saved||saved.scope!==taskViewKey()||saved.tab!==meta.tab||
  (sheet?meta.modal!=='今日待辦'||saved.session!==sheet._taskSession:document.querySelector('.app-layout').inert)||
  (active!==document.body&&!(sheet&&active.matches('.modal .close'))))return;
 if(saved.group){const group=[...screen.querySelectorAll('[data-completed],[data-collapse-key]')].find(n=>saved.group==='completed'?n.hasAttribute('data-completed'):n.dataset.collapseKey===saved.group);group?.querySelector('summary')?.focus({preventScroll:true});return}
 const button=[...screen.querySelectorAll('[data-action]')].find(n=>n.dataset.action===saved.action&&n.dataset.id===saved.id&&n.dataset.slot===saved.slot);
 focusControlOrDisclosure(button);
}
function render(){const savedFocus=rememberTaskControl();applyAppearance();applyChrome();const oldCompleted=document.querySelector('#screen [data-completed]'),completedOpen=Boolean(oldCompleted?.open&&oldCompleted.dataset.viewKey===taskViewKey()),openGroups=new Set([...document.querySelectorAll('#screen [data-collapse-key][open]')].map(n=>n.dataset.collapseKey));updateConnectionUI();chooseValidPet();document.querySelectorAll('[data-tab]').forEach(x=>{const selected=(x.dataset.tab===meta.tab||x.dataset.tab==='diary'&&['gallery','calendar'].includes(meta.tab))&&x.closest('.tabbar')!==null;x.classList.toggle('selected',selected);if(selected)x.setAttribute('aria-current','page');else x.removeAttribute('aria-current')});$('account-btn').textContent=meta.mode==='cloud'?'☁️ 我的帳號':'📱 本機試用';$('mode-banner').className='mode-banner'+(meta.mode==='cloud'?' cloud':meta.guestError?' error':'');$('mode-banner').textContent=meta.mode==='cloud'?(meta.cloudStatus==='error'?'⚠️ 雲端讀取失敗 · 請勿新增重要紀錄，先檢查連線或資料庫':meta.cloudStatus==='loading'?'☁️ 正在檢查雲端紀錄…':'☁️ 已登入個人資料庫 · 儲存後請檢查同步結果'):(meta.guestError?'⚠️ '+meta.guestError:'📱 本機試用｜尚未雲端備份，清除瀏覽器資料可能遺失');$('screen').innerHTML=sharedPetNote(currentPet())+({home,diary,health,fund,walk,gallery,calendar:calendarMemory}[meta.tab]||home)();applyControlColors();if(completedOpen&&document.querySelector('#screen [data-completed]'))document.querySelector('#screen [data-completed]').open=true;document.querySelectorAll('#screen [data-collapse-key]').forEach(n=>n.open=openGroups.has(n.dataset.collapseKey));$('screen').dataset.focusScope=taskViewKey();$('screen').dataset.focusTab=meta.tab;restoreTaskControl(savedFocus);}
/* PD-02-06: native date pickers open on sensible years; past-only facts cannot be picked in the future. */
const DATE_MIN='1990-01-01',PAST_ONLY_DATES=new Set(['birthday','stopped_on','doc_date','joined_on','estimated_on','done_on']);
function dateBounds(name,extra){let out='';if(!/\bmin=/.test(extra))out+=' min="'+DATE_MIN+'"';if(PAST_ONLY_DATES.has(name)&&!/\bmax=/.test(extra))out+=' max="'+localDate()+'"';return out}
function field(label,name,type='text',extra=''){return `<label class="field" for="field-${name}">${label}</label><input class="input" id="field-${name}" name="${name}" type="${type}" ${extra}${type==='date'?dateBounds(name,extra):''}>`}
/* ================= V2.5: pet avatar, medication schedule, vet visits, activities, iPhone calendar, prep pack ================= */
// Columns added by supabase/patches/v25-features-approval-required.sql. Until the cloud database has them,
// cloud writes omit them and the related cloud inputs stay hidden; guest (local) mode always has them.
const V25_FIELDS={
 pets:['breed','sex','neutered','microchip_no','allergies','care_notes','avatar_media_id'],
 health_records:['next_visit_at','clinic_name','clinic_phone'],
 medications:['dose','start_on','end_on','repeat_kind','repeat_interval','weekdays','dose_times','alarm_offsets'],
 medication_logs:['dose_time'],
 walk_sessions:['activity_type','entry_mode','note']
};
const WEEKDAY_LABELS=['一','二','三','四','五','六','日']; // ISO 1..7
const ICS_DAYS=['MO','TU','WE','TH','FR','SA','SU'];
const ACTIVITY={walk:['🌳','散步'],play:['🧶','玩耍'],other:['🐾','其他活動']};
const CALENDAR_PATH='pawdays-calendar.ics';
let calendarSeq=0;
function discardCalendarDraft(){
 calendarSeq++;
 navigator.serviceWorker?.controller?.postMessage({type:'calendar-clear'});
}
async function prepareCalendarDraft(payload){
 const worker=navigator.serviceWorker?.controller;
 if(!worker)throw Error('行事曆元件尚未準備好');
 return new Promise((resolve,reject)=>{
  const channel=new MessageChannel();
  const finish=(error,key)=>{clearTimeout(timer);channel.port1.close();error?reject(Error(error)):resolve(key)};
  const timer=setTimeout(()=>finish('行事曆準備逾時，請重新操作'),5000);
  channel.port1.onmessage=({data})=>finish(data?.error||(!/^[a-f0-9-]{36}$/.test(data?.key||'')?'行事曆準備失敗':''),data?.key);
  try{worker.postMessage({type:'calendar-prepare',payload},[channel.port2])}catch{finish('行事曆準備失敗，請重新操作')}
 });
}
const TIME_RE=/^([01][0-9]|2[0-3]):[0-5][0-9]$/;
const DATE_RE=/^\d{4}-\d{2}-\d{2}$/;
function v25Ready(){return meta.mode==='guest'||meta.schemaV25===true}
function cloudSafe(table,values){
 if(table==='medications'&&meta.mode==='cloud'&&!frequencyReady()&&Object.hasOwn(values,'dose_pattern')){if(values.dose_pattern)throw Error('雲端資料庫版本較舊，暫時不能儲存週期用藥');values={...values};delete values.dose_pattern}
 if(table==='care_routines'&&meta.mode==='cloud'&&!frequencyReady()){if(Number(values.repeat_times||1)>1||values.completion_log)throw Error('雲端資料庫版本較舊，暫時不能儲存多次照護');values={...values};delete values.repeat_times;delete values.completion_log}
 if(meta.mode!=='cloud'||meta.schemaV25===true||!V25_FIELDS[table])return values;
 const out={...values};for(const key of V25_FIELDS[table])delete out[key];return out;
}
async function probeSchemaV25(client){
 try{
  const checks=await Promise.all(Object.entries(V25_FIELDS).map(([table,columns])=>client.from(table).select(columns.join(',')).limit(1)));
  return checks.every(r=>!r.error);
 }catch{return false}
}
function cloudUpgradeNote(){return meta.mode==='cloud'&&!v25Ready()?'<p class="smallprint">☁️ 雲端資料庫尚未升級到 V2.5，這項新欄位暫時只在本機試用模式提供。</p>':''}
function isoWeekday(date){const d=new Date(date+'T00:00:00Z').getUTCDay();return d===0?7:d}
function dayNumber(date){return Math.round(Date.parse(date+'T00:00:00Z')/86400000)}
function addDays(date,n){return new Date(Date.parse(date+'T00:00:00Z')+n*86400000).toISOString().slice(0,10)}
function mdText(date){if(!DATE_RE.test(String(date||'')))return '';const [,mo,d]=date.split('-').map(Number);return mo+'/'+d+'（'+WEEKDAY_LABELS[isoWeekday(date)-1]+'）'}
function validDate(date){return DATE_RE.test(date)&&Number.isFinite(Date.parse(date+'T00:00:00Z'))&&new Date(date+'T00:00:00Z').toISOString().slice(0,10)===date}

/* ---------- pet avatar (an album photo of the same pet, so ZIP backup/restore carries it) ---------- */
function petFace(p){
 const url=p?.avatar_media_id&&meta.photoUrls[p.avatar_media_id];
 return url?`<img class="pet-photo" src="${esc(url)}" alt="${esc(p.name)} 的大頭照">`:petEmoji(p);
}
async function loadLocalAvatars(){
 if(meta.mode!=='guest')return;
 const seq=++meta.avatarSeq;let changed=false;
 for(const p of meta.state.pets){
  const id=p.avatar_media_id;if(!id||meta.photoUrls[id])continue;
  let blob=null;try{blob=await idbGet(id)}catch{}
  if(meta.mode!=='guest'||meta.avatarSeq!==seq)return;
  if(blob){meta.photoUrls[id]=URL.createObjectURL(blob);changed=true}
 }
 if(changed)render();
}
async function refreshAvatarUrls(force=false){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready')return;
 const fresh=Date.now()<meta.avatarLinksExpiresAt;
 const need=meta.state.pets.map(p=>p.avatar_media_id&&meta.state.media_assets.find(m=>m.id===p.avatar_media_id&&m.pet_id===p.id))
  .filter(Boolean).filter(m=>force||!fresh||!meta.photoUrls[m.id]);
 if(!need.length)return;
 const userId=meta.user?.id,seq=++meta.avatarSeq,c=await getClient(),urls={};
 for(const m of need){
  const {data,error}=await c.storage.from(BUCKET).createSignedUrl(m.object_path,600);
  if(meta.mode!=='cloud'||meta.user?.id!==userId||meta.avatarSeq!==seq)return;
  if(!error&&data?.signedUrl)urls[m.id]=data.signedUrl;
 }
 meta.avatarLinksExpiresAt=Date.now()+480000;
 meta.photoUrls={...meta.photoUrls,...urls};render();
}
/* ---------- on-device avatar framing: camera/library, pan, pinch and zoom ---------- */
let avatarCropSeq=0;
function discardAvatarCrop(){avatarCropSeq++;meta.avatarCrop=null}
function avatarCropAlive(c){return c&&meta.avatarCrop===c&&c.seq===avatarCropSeq&&meta.modal==='調整大頭照'&&meta.mode===c.mode&&meta.user?.id===c.owner&&currentPet()?.id===c.petId}
async function avatarSource(file){
 if(!file)throw Error('請選擇一張照片');
 if(file.type&&!file.type.startsWith('image/'))throw Error('請選擇照片檔');
 if(file.size>25*1024*1024)throw Error('照片太大，請選 25 MB 以下');
 let image;
 try{image=await createImageBitmap(file,{imageOrientation:'from-image'})}catch{
  image=await new Promise((ok,bad)=>{const img=new Image(),url=URL.createObjectURL(file);
   img.onload=()=>{URL.revokeObjectURL(url);ok(img)};img.onerror=()=>{URL.revokeObjectURL(url);bad(Error('這張照片無法讀取，請改選 JPG 或 PNG'))};img.src=url});
 }
 try{
  const w=image.naturalWidth||image.width,h=image.naturalHeight||image.height;
  if(!w||!h)throw Error('照片尺寸不正確');
  const ratio=Math.min(1,2048/Math.max(w,h)),canvas=document.createElement('canvas');
  canvas.width=Math.max(1,Math.round(w*ratio));canvas.height=Math.max(1,Math.round(h*ratio));
  const ctx=canvas.getContext('2d');ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.drawImage(image,0,0,canvas.width,canvas.height);return canvas;
 }finally{image.close?.()}
}
function avatarJpeg(canvas,name){return new Promise((resolve,reject)=>canvas.toBlob(blob=>blob?resolve(new File([blob],name,{type:'image/jpeg'})):reject(Error('照片轉換失敗，請換一張試試')),'image/jpeg',0.88))}
function clampAvatarCrop(c){
 for(const [key,size] of [['x',c.source.width*c.scale],['y',c.source.height*c.scale]])c[key]=Math.min(Math.max(0,640-size),Math.max(Math.min(0,640-size),c[key]));
}
function paintAvatarCrop(){
 const c=meta.avatarCrop,canvas=$('avatar-crop-canvas');if(!avatarCropAlive(c)||!canvas)return;
 clampAvatarCrop(c);const ctx=canvas.getContext('2d');ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,640,640);
 ctx.drawImage(c.source,c.x,c.y,c.source.width*c.scale,c.source.height*c.scale);
 const zoom=$('avatar-crop-zoom');if(zoom)zoom.value=String(c.scale/c.fit);
 const value=$('avatar-crop-value');if(value)value.textContent=Math.round(c.scale/c.fit*100)+'%';
}
function zoomAvatarCrop(scale,anchor={x:320,y:320}){
 const c=meta.avatarCrop;if(!avatarCropAlive(c)||c.saving)return;
 const next=Math.max(c.fit,Math.min(c.max,scale)),ratio=next/c.scale;
 c.x=anchor.x-(anchor.x-c.x)*ratio;c.y=anchor.y-(anchor.y-c.y)*ratio;c.scale=next;paintAvatarCrop();
}
function fitAvatarCrop(){const c=meta.avatarCrop;if(!avatarCropAlive(c)||c.saving)return;c.scale=c.fit;c.x=(640-c.source.width*c.scale)/2;c.y=(640-c.source.height*c.scale)/2;paintAvatarCrop()}
async function beginAvatarCrop(file,petId,sourceMediaId=null){
 if(!v25Ready())throw Error('雲端尚未準備好，請重新讀取後再試');
 const mode=meta.mode,owner=meta.user?.id;
 discardAvatarCrop();const seq=avatarCropSeq;
 modal('調整大頭照','<div class="card-note">正在讀取照片…</div>');
 let source;try{source=await avatarSource(file)}catch(error){if(seq===avatarCropSeq&&meta.mode===mode&&meta.user?.id===owner&&meta.modal==='調整大頭照')avatarModal();throw error}
 if(seq!==avatarCropSeq||meta.mode!==mode||meta.user?.id!==owner||currentPet()?.id!==petId||meta.modal!=='調整大頭照')return;
 const fit=640/Math.max(source.width,source.height);
 const c={source,fit,scale:fit,max:Math.max(fit*4,640/Math.min(source.width,source.height)*2),x:0,y:0,seq,mode,owner,petId,sourceMediaId,preparedMediaId:null,savedCropSig:'',saving:false,points:new Map()};
 meta.avatarCrop=c;
 modal('調整大頭照','<p id="avatar-crop-help" class="crop-help">拖曳移動照片、雙指縮放，讓毛孩的臉在圓框正中間。首頁會以圓框顯示，圓框內就是首頁看到的樣子。</p>'+
  '<canvas id="avatar-crop-canvas" class="avatar-crop-canvas" width="640" height="640" tabindex="0" role="img" aria-label="大頭照裁切預覽，可用方向鍵移動照片" aria-describedby="avatar-crop-help"></canvas>'+
  '<div class="crop-zoom-label"><label for="avatar-crop-zoom">縮放</label><output id="avatar-crop-value">100%</output></div>'+
  '<input id="avatar-crop-zoom" class="crop-zoom" type="range" min="1" max="'+(c.max/fit)+'" step="0.01" value="1" aria-label="大頭照縮放">'+
  '<button class="button outline wide" type="button" data-action="avatarCropFit">完整入鏡</button>'+
  '<div class="crop-save-actions"><button class="button wide" type="button" data-action="avatarCropSave">使用這個位置</button><button class="button outline wide" type="button" data-action="avatarMenu">取消，不更換</button></div>'+
  '<p class="smallprint">確認後才會保存；新選照片的原比例版本也會保留在相簿，之後可重新裁切。</p>');
 fitAvatarCrop();const canvas=$('avatar-crop-canvas');
 const point=e=>{const r=canvas.getBoundingClientRect();return {x:(e.clientX-r.left)*640/r.width,y:(e.clientY-r.top)*640/r.height}};
 canvas.addEventListener('pointerdown',e=>{if(!avatarCropAlive(c)||c.saving||e.pointerType==='mouse'&&e.button!==0)return;e.preventDefault();c.points.set(e.pointerId,point(e));try{canvas.setPointerCapture?.(e.pointerId)}catch{}});
 canvas.addEventListener('pointermove',e=>{
  if(!avatarCropAlive(c)||c.saving||!c.points.has(e.pointerId))return;e.preventDefault();
  const before=[...c.points.values()];c.points.set(e.pointerId,point(e));const after=[...c.points.values()];
  if(before.length>=2){
   const oldCenter={x:(before[0].x+before[1].x)/2,y:(before[0].y+before[1].y)/2},center={x:(after[0].x+after[1].x)/2,y:(after[0].y+after[1].y)/2};
   const distance=Math.hypot(before[0].x-before[1].x,before[0].y-before[1].y),nextDistance=Math.hypot(after[0].x-after[1].x,after[0].y-after[1].y);
   const scale=Math.max(c.fit,Math.min(c.max,c.scale*(distance?nextDistance/distance:1))),ratio=scale/c.scale;
   c.x=center.x-(oldCenter.x-c.x)*ratio;c.y=center.y-(oldCenter.y-c.y)*ratio;c.scale=scale;
  }else{c.x+=after[0].x-before[0].x;c.y+=after[0].y-before[0].y}
  paintAvatarCrop();
 });
 const release=e=>c.points.delete(e.pointerId);for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,release);
 canvas.addEventListener('wheel',e=>{if(!avatarCropAlive(c)||c.saving)return;e.preventDefault();zoomAvatarCrop(c.scale*Math.exp(-e.deltaY/400),point(e))},{passive:false});
 canvas.addEventListener('keydown',e=>{const move={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,-12],ArrowDown:[0,12]}[e.key];if(!move||c.saving)return;e.preventDefault();c.x+=move[0]*(e.shiftKey?5:1);c.y+=move[1]*(e.shiftKey?5:1);paintAvatarCrop()});
 $('avatar-crop-zoom').addEventListener('input',e=>zoomAvatarCrop(c.fit*Number(e.target.value)));
}
async function openAlbumAvatarCrop(id){
 const pet=currentPet(),media=owned('media_assets').find(m=>m.id===id);if(!pet||!media)throw Error('這張照片不屬於目前毛孩');
 const seq=++avatarCropSeq,mode=meta.mode,owner=meta.user?.id;
 let blob;
 if(mode==='guest')blob=await idbGet(id);
 else{const client=await getClient();if(seq!==avatarCropSeq||meta.mode!==mode||meta.user?.id!==owner)return;const result=await client.storage.from(BUCKET).download(media.object_path);if(result.error)throw Error('照片讀取失敗，請稍後再試');blob=result.data}
 if(seq!==avatarCropSeq||meta.mode!==mode||meta.user?.id!==owner||currentPet()?.id!==pet.id||meta.modal!=='毛孩大頭照')return;
 if(!blob)throw Error('照片檔案找不到，請重新從手機選取');
 return beginAvatarCrop(blob,pet.id,id);
}
async function saveAvatarCrop(){
 const c=meta.avatarCrop;if(!avatarCropAlive(c)||c.saving)return;
 if(meta.busy||meta.exporting||meta.restoring)throw Error('請等目前的資料操作完成');
 c.saving=true;const controls=[...document.querySelectorAll('.modal button:not(.close),.modal input')];for(const el of controls)el.disabled=true;
 let committed=false;
 try{
  const canvas=$('avatar-crop-canvas'),sig=[c.scale,c.x,c.y].join(',');
  const cropped=await avatarJpeg(canvas,'avatar.jpg');
  const original=c.sourceMediaId?null:await avatarJpeg(c.source,'photo.jpg');
  if(!avatarCropAlive(c))return;
  if(original)c.sourceMediaId=await savePhoto(original,null,c.petId);
  if(!avatarCropAlive(c))return;
  if(!c.preparedMediaId||c.savedCropSig!==sig){c.preparedMediaId=await savePhoto(cropped,null,c.petId);c.savedCropSig=sig}
  if(!avatarCropAlive(c))return;
  await write('pets',{avatar_media_id:c.preparedMediaId},'update',c.petId);committed=true;
  if(!avatarCropAlive(c))return;
  if(c.mode==='cloud')await loadCloud();else render();
  if(!avatarCropAlive(c))return;
  close();toast('大頭照已更新，照片保留在相簿');
 }catch(error){
  if(!avatarCropAlive(c))return;
  if(committed){close();toast('大頭照已寫入雲端，但畫面讀取失敗；請稍後重新讀取，不必重複上傳')}
  else toast((c.sourceMediaId?'照片已保留在相簿，大頭照尚未更新：':'大頭照尚未保存：')+(error.message||'請稍後重試'));
 }finally{c.saving=false;for(const el of controls)if(el.isConnected)el.disabled=false}
}
function avatarModal(){
 const pet=currentPet();if(!pet)throw Error('請先建立毛孩');
 if(!v25Ready())return modal('毛孩大頭照','<div class="card-note">☁️ 雲端資料庫尚未升級到 V2.5，暫時無法設定大頭照；本機試用模式可以先使用。</div>');
 const photos=owned('media_assets').slice().sort((a,b)=>String(b.created_at).localeCompare(String(a.created_at))).slice(0,12);
 const picker=(source,label,capture)=>'<form data-form="avatarUpload" data-avatar-source="'+source+'"><input type="hidden" name="petId" value="'+esc(pet.id)+'">'+
  '<label class="button '+(capture?'':'secondary ')+'wide file-button">'+label+'<input type="file" name="photo" accept="image/*"'+(capture?' capture="environment"':'')+' data-autosubmit required aria-label="'+(capture?'現拍毛孩照片':'從手機照片選取')+'"></label></form>';
 modal('毛孩大頭照','<div class="avatar-preview">'+petFace(pet)+'</div>'+picker('camera','📷 現拍照片',true)+picker('library','🖼️ 從照片選取',false)+
  '<p class="smallprint">選好照片後可拖曳、縮放調整位置，確認後才會更換大頭照。</p>'+
  (photos.length?section('或從相簿挑一張')+'<div class="album-pick">'+photos.map(m=>'<button type="button" class="album-thumb'+(m.id===pet.avatar_media_id?' on':'')+'" data-action="avatarPick" data-id="'+esc(m.id)+'" aria-label="裁切這張相簿照片">'+(meta.photoUrls[m.id]?'<img src="'+esc(meta.photoUrls[m.id])+'" alt="">':'📷')+'</button>').join('')+'</div>':'')+
  (pet.avatar_media_id?'<button class="button outline wide" data-action="avatarRemove">改回貓狗圖示</button><p class="smallprint">只取消大頭照，照片仍保留在相簿。</p>':''));
}

/* ---------- pet health profile (feeds the vet prep pack and care handoff card) ---------- */
/* PD-02-03: skipped first-run details are listed only here, as an optional reminder — never a blocking prompt. */
function profileMissing(p){
 const ext=v25Ready(),list=[];
 if(!p.avatar_media_id)list.push('大頭照');
 if(!p.birthday&&!p.profile_details?.age_estimate)list.push('生日或約略年齡');
 if(ext&&!p.breed)list.push('品種');
 if(ext&&!p.sex)list.push('性別');
 if(ext&&p.neutered==null)list.push('結紮');
 if(ext&&!p.allergies)list.push('過敏／不能吃的東西');
 return list;
}
function profileMissingNote(p){const list=profileMissing(p);return list.length?'<p class="card-note profile-missing" data-profile-missing>還沒填：'+esc(list.join('、'))+'。都可以略過，之後想到再回來補；不會再跳出提醒。</p>':''}
function petProfileFields(p){
 if(!v25Ready())return cloudUpgradeNote();
 const tri=(value)=>value===true?'yes':value===false?'no':'';
 return '<details class="visit-extra" open'+'><summary>🩺 健康基本資料與照護備註（可略過）</summary>'+
  '<div class="time-row two"><div><label class="field" for="field-sex">性別</label><select class="input" id="field-sex" name="sex">'+editOptions([['','未填'],['male','公'],['female','母']],p.sex||'')+'</select></div>'+
  '<div><label class="field" for="field-neutered">結紮</label><select class="input" id="field-neutered" name="neutered">'+editOptions([['','未填'],['yes','已結紮'],['no','未結紮']],tri(p.neutered))+'</select></div></div>'+
  field('晶片號碼','microchip_no','text','maxlength="15" inputmode="numeric" pattern="[0-9]{10,15}" value="'+esc(p.microchip_no||'')+'" placeholder="10–15 位數字"')+
  field('過敏／不能吃的東西','allergies','text','maxlength="500" value="'+esc(p.allergies||'')+'"')+
  '<label class="field" for="field-care_notes">照護備註（餵食、習性、注意事項）</label><textarea class="input" id="field-care_notes" name="care_notes" maxlength="2000" placeholder="例如：早晚各半碗乾糧、怕打雷、散步不能放繩">'+esc(p.care_notes||'')+'</textarea>'+
  '<p class="smallprint">這些會自動帶入「看診準備包」和「照護交接卡」。</p></details>';
}
function breedField(p={}){
 if(!v25Ready())return '';
 return field('品種','breed','text','maxlength="80" value="'+esc(p.breed||'')+'" placeholder="請自行輸入，例如：米克斯"');
}
function parsePetProfile(v){
 if(!v25Ready())return {};
 const breed=String(v.breed||'').trim(),chip=String(v.microchip_no||'').replace(/\s/g,''),allergies=String(v.allergies||'').trim(),notes=String(v.care_notes||'').trim();
 if(breed.length>80)throw Error('品種請在 80 字內');
 if(chip&&!/^[0-9]{10,15}$/.test(chip))throw Error('晶片號碼應為 10 到 15 位數字');
 if(allergies.length>500||notes.length>2000)throw Error('過敏或照護備註太長');
 return {...parseProfileExtra(v),breed,sex:['male','female'].includes(v.sex)?v.sex:null,neutered:v.neutered==='yes'?true:v.neutered==='no'?false:null,
  microchip_no:chip||null,allergies,care_notes:notes};
}

/* ---------- medication schedule ---------- */
function frequencyReady(){return meta.mode==='guest'||meta.frequencySchema===true}
function validateDosePattern(p){
 if(p==null)return null;
 if(p.version!==1||!Number.isInteger(p.days)||p.days<1||p.days>30||!Array.isArray(p.slots)||p.slots.length<1||p.slots.length>12||Object.keys(p).some(k=>!['version','days','slots'].includes(k)))throw Error('週期請填 1 至 30 天、每期 1 至 12 次');
 const seen=new Set();for(const s of p.slots){if(!Number.isInteger(s.day)||s.day<0||s.day>=p.days||!TIME_RE.test(s.time||'')||Object.keys(s).some(k=>!['day','time'].includes(k))||seen.has(s.day+'|'+s.time))throw Error('請逐次選擇第幾天及時間；同一天同時間不可重複');seen.add(s.day+'|'+s.time)}return p;
}
function medicationCycleFields(m){const p=m?.dose_pattern||{version:1,days:1,slots:(m?medTimes(m):['20:00']).map(time=>({day:0,time}))};return '<fieldset class="frequency-fields" data-med-cycle'+(m?.dose_pattern?'':' hidden')+'><legend>每幾天、共幾次</legend><div class="time-row two"><div>'+field('一個週期幾天','cycle_days','number','min="1" max="30" step="1" inputmode="numeric" value="'+p.days+'"')+'</div><div>'+field('每個週期幾次','cycle_times','number','min="1" max="12" step="1" inputmode="numeric" value="'+p.slots.length+'"')+'</div></div><div data-cycle-slots data-initial-pattern="'+esc(JSON.stringify(p))+'"></div><p class="caption">例如 1 天 2 次、3 天 4 次。請照獸醫安排逐次選擇日期與時間，不會自動推算用藥間隔。</p></fieldset>'}
function syncMedicationCycle(form){
 if(!form?.elements.repeat_kind)return;const enabled=form.elements.repeat_kind.value==='cycle',box=form.querySelector('[data-med-cycle]');if(!box)return;
 box.hidden=!enabled;form.querySelector('[data-med-standard]').hidden=enabled;form.querySelectorAll('[data-med-standard] input').forEach(i=>i.disabled=enabled);box.querySelectorAll('input,select').forEach(i=>i.disabled=!enabled);
 if(!enabled)return;
 const days=Number(form.elements.cycle_days.value),times=Number(form.elements.cycle_times.value),host=box.querySelector('[data-cycle-slots]');if(!Number.isInteger(days)||days<1||days>30||!Number.isInteger(times)||times<1||times>12)return;
 const shape=days+'|'+times;if(host.dataset.shape===shape)return;host.dataset.shape=shape;
 let existing=[...host.querySelectorAll('[data-cycle-slot]')].map(n=>({day:n.querySelector('select').value,time:n.querySelector('input').value}));if(!existing.length)existing=JSON.parse(host.dataset.initialPattern).slots;
 host.innerHTML=Array.from({length:times},(_,i)=>{const s=existing[i],day=s?.day!=null&&s.day!==''&&Number(s.day)<days?String(s.day):'';return '<div class="cycle-slot" data-cycle-slot="'+i+'"><strong>第 '+(i+1)+' 次</strong><select class="input" name="cycle_day_'+i+'" required aria-label="第 '+(i+1)+' 次在第幾天">'+editOptions([['','請選擇日期'],...Array.from({length:days},(_,d)=>[String(d),'第 '+(d+1)+' 天'])],day)+'</select><input class="input" type="time" name="cycle_time_'+i+'" required aria-label="第 '+(i+1)+' 次的時間" value="'+esc(s?.time||'')+'"></div>'}).join('');
}
function medTimes(m){
 const raw=Array.isArray(m.dose_times)&&m.dose_times.length?m.dose_times:[m.reminder_time];
 return [...new Set(raw.filter(Boolean).map(x=>String(x).slice(0,5)).filter(t=>TIME_RE.test(t)))].sort();
}
function medSlots(m,date=localDate()){if(m.dose_pattern){const p=validateDosePattern(m.dose_pattern),day=((dayNumber(date)-dayNumber(m.start_on))%p.days+p.days)%p.days;return p.slots.filter(s=>s.day===day).map(s=>s.time).sort()}const times=medTimes(m);return v25Ready()&&times.length?times:['']}
async function doseConflictRecord(m,date,slot){
 try{const c=await getClient();const {data,error}=await c.from('medication_logs').select('*').eq('medication_id',m.id).eq('pet_id',m.pet_id).eq('owner_id',petOwnerOf(m.pet_id)).eq('dose_on',date);
  if(error||!Array.isArray(data))return null;return data.find(l=>String(l.dose_time||'').slice(0,5)===String(slot||''))||null}catch{return null}
}
function doseLog(m,date,slot){
 const slots=medSlots(m,date);
 const logs=meta.state.medication_logs.filter(l=>l.medication_id===m.id&&l.pet_id===m.pet_id&&l.dose_on===date);
 return logs.find(l=>String(l.dose_time||'').slice(0,5)===slot)||
  (slots.length===1?logs.find(l=>!l.dose_time):undefined);
}
function medDoseCount(m,date){return medSlots(m,date).filter(slot=>doseLog(m,date,slot)?.status==='taken').length}
function shortMd(d){return Number(d.slice(5,7))+'/'+Number(d.slice(8,10))}
// PD-13-07: a cloud account that is offline, still loading, or was offline since the last read cannot know whether
// someone else already gave the dose, so it must not say "pending".
function doseUnsynced(){return meta.mode==='cloud'&&(navigator.onLine===false||meta.cloudStatus!=='ready'||meta.cloudStale===true)}
function pendingDoseText(){return doseUnsynced()?uiCopy('未同步・無法確認','Not synced · unknown'):uiCopy('待吃藥','Pending dose')}
function doseLabel(slot,taken){return (slot?slot+' ':'')+(taken?uiCopy('已吃藥 ✅','Taken ✅'):pendingDoseText())}
function medNextDue(m,from){const start=m.start_on&&m.start_on>addDays(from,1)?m.start_on:addDays(from,1);for(let i=0;i<400;i++){const d=addDays(start,i);if(m.end_on&&d>m.end_on)return null;if(medDueOn(m,d))return d}return null}
function medLastMissed(m,today){for(let i=1;i<=14;i++){const d=addDays(today,-i);if(medDueOn(m,d)&&medSlots(m,d).some(slot=>doseLog(m,d,slot)?.status!=='taken'))return d}return null}
function medicationActions(m,date){
 const due=medDueOn(m,date),slots=medSlots(m,date);
 const legacy=slots.length>1&&meta.state.medication_logs.some(l=>l.medication_id===m.id&&l.dose_on===date&&!l.dose_time);
 if(!due){
  // Not scheduled today: offer something that actually helps instead of a dead label.
  const next=medNextDue(m,date),missed=medLastMissed(m,date);
  if(!next)return '<div class="med-actions">'+(missed?'<button class="button outline" data-action="doseBackfill" data-id="'+esc(m.id)+'" data-slot="'+esc(missed)+'">補記 '+esc(shortMd(missed))+' 吃藥</button>':'')+
   '<button class="button secondary'+(missed?'':' wide-span')+'" data-action="medFinish" data-id="'+esc(m.id)+'">✔ 結束療程</button></div>';
  return '<div class="med-actions"><button class="button secondary" data-action="medCalendar" data-id="'+esc(m.id)+'">⏰ 提醒</button>'+
   '<button class="button outline" data-action="medReminderEdit" data-id="'+esc(m.id)+'">下次 '+esc(shortMd(next))+' · 調整</button></div>';
 }
 const completed=slots.filter(slot=>doseLog(m,date,slot)?.status==='taken'),pending=slots.filter(slot=>!completed.includes(slot));
 const control=slot=>{const taken=completed.includes(slot),skipped=!taken&&doseLog(m,date,slot)?.status==='skipped';return '<button class="button dose-check '+(taken?'done':skipped?'skipped':'')+'" aria-pressed="'+taken+'" data-action="dose" data-view-day="'+date+'" data-id="'+esc(m.id)+'" data-slot="'+esc(slot)+'" aria-label="'+esc(m.name+' '+slot+(taken?' 取消已吃藥':skipped?' 已略過，改為已吃藥':' 記錄已吃藥'))+'">'+esc(skipped?(slot?slot+' ':'')+'已略過 · 改已吃藥':doseLabel(slot,taken))+'</button>'};
 return '<div class="med-actions"><button class="button secondary'+(!pending.length?' wide-span':'')+'" data-action="medCalendar" data-id="'+esc(m.id)+'">⏰ 提醒</button>'+pending.map(control).join('')+
  (completed.length?'<details class="completed-tasks wide-span" data-collapse-key="'+esc('med:'+m.id)+'"><summary>查看已吃藥 '+completed.length+' 次</summary><p class="caption">誤按時，再點一次可改回待吃藥。</p><div class="routine-checks">'+completed.map(control).join('')+'</div></details>':'')+
  (legacy?'<small class="wide-span">舊版曾記錄今日用藥，未對應時段；不計入各次完成。</small>':'')+'</div>';
}
/* PD-08-05: planned slot vs actual given time; 已給／已略過／未確認; who recorded. Guest stores given_at/note on the log row.
   Cloud columns need the unapplied v36 draft, so cloud may only change the status there. */
function doseDetailReady(){return meta.mode==='guest'}
function hhmm(d){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function doseStatusText(log){return !log?uiCopy('未確認',"Unconfirmed"):log.status==='taken'?uiCopy('已給',"Given"):uiCopy('已略過',"Skipped")}
function doseActualText(log){
 if(!log||log.status!=='taken')return '';
 const iso=log.given_at||log.created_at,d=new Date(iso||NaN);if(!Number.isFinite(d.getTime()))return uiCopy('實際時間未記錄',"Actual time not recorded");
 return (log.given_at?uiCopy('實際給藥 ',"Given at "):uiCopy('記錄於 ',"Recorded at "))+(localDate(d)!==log.dose_on?mdText(localDate(d))+' ':'')+hhmm(d);
}
function doseRecorderText(log){return !log?'':uiCopy('記錄者：',"Recorded by: ")+(meta.mode==='cloud'?uiCopy('本人（雲端帳號）',"You (cloud account)"):uiCopy('本機記錄',"Local user"))}
function doseFingerprint(log){return log?JSON.stringify([log.id,log.status,log.given_at||null,log.note||null]):'none'}
function doseHistoryRows(m,days=14){
 const out=[],today=localDate();
 for(let i=0;i<days;i++){
  const date=addDays(today,-i),slots=medDueOn(m,date)?medSlots(m,date):[],entries=new Map(slots.map(s=>[s,doseLog(m,date,s)]));
  meta.state.medication_logs.filter(l=>l.medication_id===m.id&&l.pet_id===m.pet_id&&l.dose_on===date).forEach(l=>{if([...entries.values()].includes(l))return;const s=String(l.dose_time||'').slice(0,5);if(!entries.has(s))entries.set(s,l)});
  [...entries.entries()].sort((a,b)=>b[0].localeCompare(a[0])).forEach(([slot,log])=>out.push({date,slot,log}));
 }
 return out;
}
function doseEditable(m,date,slot){return !!m.active&&medDueOn(m,date)&&medSlots(m,date).includes(slot)&&date<=localDate()&&dayNumber(localDate())-dayNumber(date)<=14}
function doseHistorySheet(m){
 const rows=doseHistoryRows(m);
 return modal(uiCopy('用藥紀錄明細',"Medication history"),'<p class="caption">'+esc(m.name)+uiCopy(' · 最近 14 天。「預定」來自目前排程；「實際給藥」是你填寫的時間，「記錄於」是按下打卡的時間。</p>'," \u00b7 Past 14 days. Scheduled times follow the current schedule. \u201cGiven at\u201d is the time you entered; \u201cRecorded at\u201d is when the entry was created.</p>")+
  (rows.length?rows.map(({date,slot,log})=>'<div class="entry dose-history '+(log?log.status:'unconfirmed')+'" data-dose-row="'+esc(date+'|'+slot)+'"><div class="entry-text"><strong>'+esc(mdText(date)+uiCopy(' · 預定 '," \u00b7 Scheduled: ")+(slot||uiCopy('未指定時段',"Time not specified"))+' · '+doseStatusText(log))+'</strong><small>'+esc([doseActualText(log),log?.note?uiCopy('備註：',"Note: ")+log.note:'',doseRecorderText(log)].filter(Boolean).join(' · ')||uiCopy('沒有紀錄',"No record"))+'</small></div>'+
   (doseEditable(m,date,slot)?'<button type="button" class="mini-button" data-action="doseDetail" data-id="'+esc(m.id)+'" data-slot="'+esc(date+'|'+slot)+'" aria-label="'+esc(uiCopy('修改 ',"Edit ")+mdText(date)+' '+(slot||'')+uiCopy(' 的用藥狀態'," medication status"))+uiCopy('">修改</button>',"\">Edit</button>"):'')+'</div>').join(''):empty(uiCopy('最近 14 天沒有排定或記錄。',"No scheduled doses or records in the past 14 days.")))+
  uiCopy('<p class="smallprint">「未確認」只代表 PawDays 沒有紀錄，不等於沒有給藥；請先向家人確認，避免重複給藥。PawDays 不提供任何藥物或劑量建議。</p>',"<p class=\"smallprint\">Unconfirmed means there is no entry in PawDays. Check with anyone caring for your pet before giving a dose to avoid giving it twice. PawDays does not provide medication or dosage advice.</p>"));
}
function doseDetailSheet(m,date,slot){
 const log=doseLog(m,date,slot),ready=doseDetailReady(),given=log?.status==='taken'&&log.given_at?new Date(log.given_at):null;
 const day=given&&localDate(given)!==date?'next':'same',time=given?hhmm(given):date===localDate()?hhmm(new Date()):(slot||'');
 const status=log?.status||'unconfirmed',radio=(v,label)=>'<label class="dose-status-choice"><input type="radio" name="dose_status" value="'+v+'"'+(status===v?' checked':'')+'> '+label+'</label>';
 modal(uiCopy('用藥狀態',"Dose status"),'<p class="caption">'+esc(m.name)+' · '+esc(mdText(date))+uiCopy(' · 預定 '," \u00b7 Scheduled: ")+esc(slot||uiCopy('未指定時段',"Time not specified"))+uiCopy('</p><form data-form="doseDetail"><fieldset class="dose-status"><legend>這個時段的狀態</legend>',"</p><form data-form=\"doseDetail\"><fieldset class=\"dose-status\"><legend>Status for this dose</legend>")+radio('taken',uiCopy('已給',"Given"))+radio('skipped',uiCopy('略過（這次不給）',"Skipped (not given)"))+radio('unconfirmed',uiCopy('未確認（清除紀錄）',"Unconfirmed (remove this entry)"))+'</fieldset>'+
  (ready?uiCopy('<div data-dose-given><div class="time-row two"><div><label class="field" for="dose-given-day">給藥日期</label><select class="input" id="dose-given-day" name="given_day">',"<div data-dose-given><div class=\"time-row two\"><div><label class=\"field\" for=\"dose-given-day\">Date given</label><select class=\"input\" id=\"dose-given-day\" name=\"given_day\">")+editOptions([['same',uiCopy('預定當天',"Scheduled date")],['next',uiCopy('隔天（跨過午夜才給）',"Following day (after midnight)")]],day)+'</select></div><div>'+field(uiCopy('實際給藥時間',"Time given"),'given_time','time','value="'+esc(time)+'"')+uiCopy('</div></div></div><label class="field" for="dose-note">備註（可略過，例如略過原因）</label><textarea class="input" id="dose-note" name="dose_note" maxlength="200">',"</div></div></div><label class=\"field\" for=\"dose-note\">Note (optional, e.g. why a dose was skipped)</label><textarea class=\"input\" id=\"dose-note\" name=\"dose_note\" maxlength=\"200\">")+esc(log?.note||'')+'</textarea>':uiCopy('<p class="smallprint">雲端帳號目前只能修改狀態；實際給藥時間與備註需等資料庫升級（v36 草案，尚未套用）。</p>',"<p class=\"smallprint\">Cloud accounts currently support status changes only. Actual administration times and notes require a database update that has not been enabled.</p>"))+
  '<p class="smallprint">'+esc(doseRecorderText(log)||uiCopy('目前沒有紀錄',"No entry yet"))+uiCopy('。只記錄實際發生的事，PawDays 不提供劑量建議。</p><button type="submit" class="button wide">儲存用藥狀態</button></form>',". Record only what happened. PawDays does not provide dosage advice.</p><button type=\"submit\" class=\"button wide\">Save dose status</button></form>"));
 const form=document.querySelector('form[data-form=doseDetail]');
 if(form)form._doseContext={scope:[meta.mode,meta.user?.id||null,m.pet_id],medId:m.id,date,slot,fingerprint:doseFingerprint(log)};
}
async function saveDoseDetail(form,v){
 const c=form._doseContext;
 if(!c||JSON.stringify(c.scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]))throw Error(uiCopy('帳號或毛孩已切換，請重新開啟用藥紀錄，未保存',"The account or pet has changed. Reopen medication history. Nothing was saved."));
 const m=owned('medications').find(x=>x.id===c.medId);
 if(!m||!doseEditable(m,c.date,c.slot))throw Error(uiCopy('這個時段已不在最近 14 天的排程中，請重新開啟',"This dose is no longer in the recent schedule. Reopen medication history."));
 const log=doseLog(m,c.date,c.slot);
 if(doseFingerprint(log)!==c.fingerprint)throw Error(uiCopy('這筆用藥紀錄已在別處變更，請重新開啟後再確認；未覆寫',"This entry changed elsewhere. Reopen it and review the changes. Nothing was overwritten."));
 const status=String(v.dose_status||'');
 if(!['taken','skipped','unconfirmed'].includes(status))throw Error(uiCopy('請選擇已給、略過或未確認',"Choose Given, Skipped or Unconfirmed."));
 const values={status};
 if(doseDetailReady()&&status!=='unconfirmed'){
  const note=String(v.dose_note||'').trim();if(note.length>200||/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(note))throw Error(uiCopy('備註最多 200 字，不能包含控制字元',"Use up to 200 characters for the note. Control characters are not allowed."));
  values.note=note||null;values.given_at=null;
  if(status==='taken'){
   if(!TIME_RE.test(String(v.given_time||'')))throw Error(uiCopy('請填寫實際給藥時間',"Enter the time the dose was given."));
   if(!['same','next'].includes(v.given_day))throw Error(uiCopy('給藥日期選項不正確',"Choose a valid date for this dose."));
   const on=v.given_day==='next'?addDays(c.date,1):c.date,at=new Date(on+'T'+v.given_time+':00');
   if(!Number.isFinite(at.getTime())||localDate(at)!==on||hhmm(at)!==v.given_time)throw Error(uiCopy('這個時間在目前時區不存在，請重新選擇',"This time does not exist in your current time zone. Choose another time."));
   if(at.getTime()>Date.now()+60000)throw Error(uiCopy('實際給藥時間不能晚於現在',"The time given cannot be in the future."));
   values.given_at=at.toISOString();
  }
 }
 if(status==='unconfirmed'&&!log)throw Error(uiCopy('這個時段本來就是未確認，沒有變更',"This dose is already unconfirmed. Nothing has changed."));
 if(log&&status===log.status&&(!doseDetailReady()||(values.given_at??null)===(log.given_at??null)&&(values.note??null)===(log.note??null)))throw Error(uiCopy('內容沒有變更',"No changes to save."));
 const key=JSON.stringify([meta.mode,meta.user?.id||null,m.pet_id,m.id,c.date,c.slot]);
 if(doseActions.has(key))throw Error(uiCopy('這個時段正在保存中，請稍候',"This dose is being saved. Please wait."));
 doseActions.add(key);const scope=c.scope;
 try{
  let saved;
  if(status==='unconfirmed')saved=await write('medication_logs',{},'delete',log.id);
  else if(log)saved=await write('medication_logs',values,'update',log.id);
  else{const row={pet_id:m.pet_id,medication_id:m.id,dose_on:c.date,...(v25Ready()?{dose_time:c.slot||null}:{}),...values};saved=await write('medication_logs',meta.user?{...row,owner_id:meta.user.id}:row)}
  if(meta.mode==='cloud'&&JSON.stringify(scope)===JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id])){
   if(status==='unconfirmed')meta.state.medication_logs=meta.state.medication_logs.filter(r=>r.id!==log.id);
   else if(saved?.id)meta.state.medication_logs=[...meta.state.medication_logs.filter(r=>r.id!==saved.id),saved];
  }
 }finally{doseActions.delete(key)}
 const label=m.name+(c.slot?' · '+c.slot:'')+'（'+mdText(c.date)+'）';
 return afterWrite(status==='taken'?uiCopy('已保存：',"Saved: ")+label+uiCopy(' 已給'," given"):status==='skipped'?uiCopy('已保存：',"Saved: ")+label+uiCopy(' 略過'," skipped"):uiCopy('已清除：',"Entry removed: ")+label+uiCopy('，改回未確認',", now unconfirmed"),null,scope,status==='taken'?'success':'info');
}
function medicationPriority(m,date=localDate()){return !m.active?3:!medDueOn(m,date)?1:medDoseCount(m,date)<medSlots(m,date).length?0:2}

function medRepeat(m){return ['daily','every_n_days','weekly','once'].includes(m.repeat_kind)?m.repeat_kind:'daily'}
function medWeekdays(m){return (Array.isArray(m.weekdays)?m.weekdays:[]).map(Number).filter(n=>n>=1&&n<=7)}
function medDueOn(m,date){
 if(!m.active)return false;
 const start=m.start_on||null;
 if(start&&date<start||m.end_on&&date>m.end_on)return false;
 if(m.dose_pattern)return medSlots(m,date).length>0;
 const kind=medRepeat(m);
 if(kind==='once')return !start||date===start;
 if(kind==='every_n_days')return !start||(dayNumber(date)-dayNumber(start))%(Number(m.repeat_interval)||1)===0;
 if(kind==='weekly'){const w=medWeekdays(m);return !w.length||w.includes(isoWeekday(date))}
 return true;
}
function alarmText(offsets){
 const list=(offsets||[0]).map(Number).sort((a,b)=>a-b);
 return list.map(n=>n===0?'準時':n>=1440&&n%1440===0?'提前 '+n/1440+' 天':n>=60&&n%60===0?'提前 '+n/60+' 小時':'提前 '+n+' 分鐘').join('＋');
}
function medScheduleText(m){
 if(m.dose_pattern){const p=validateDosePattern(m.dose_pattern);return '每 '+p.days+' 天 '+p.slots.length+' 次 · '+p.slots.map(s=>'第 '+(s.day+1)+' 天 '+s.time).join('、')+(m.start_on?' · '+mdText(m.start_on)+' 起':'')}
 const kind=medRepeat(m),times=medTimes(m).join('、')||'未設定時間';
 if(kind==='once')return '只吃一次 · '+(m.start_on?mdText(m.start_on)+' ':'')+times;
 const every=kind==='every_n_days'?'每 '+(Number(m.repeat_interval)||1)+' 天':kind==='weekly'?'每週'+(medWeekdays(m).map(d=>WEEKDAY_LABELS[d-1]).join('、')||'？'):'每天';
 const span=m.start_on?' · '+mdText(m.start_on)+' 起'+(m.end_on?'至 '+mdText(m.end_on):'（長期）'):'';
 return every+' '+times+span;
}
function medForm(m){
 const editing=Boolean(m),ready=v25Ready(),kind=m?.dose_pattern?'cycle':m?medRepeat(m):'daily',times=m?medTimes(m):['20:00'];
 const timeInput=(name,i,label)=>'<input class="input time-input" type="time" name="'+name+'" aria-label="'+label+'" value="'+esc(times[i]||'')+'"'+(i===0&&ready?' required':'')+'>';
 let html='<form data-form="'+(editing?'medicationEdit':'medication')+'" data-had-cycle="'+Boolean(m?.dose_pattern)+'">'+(editing?'<input type="hidden" name="recordId" value="'+esc(m.id)+'">':'')+
  field('藥物名稱','name','text','maxlength="200" required value="'+esc(m?.name||'')+'" placeholder="照藥袋上的名稱"');
 if(ready)html+=field('每次份量（可略過）','dose','text','maxlength="100" value="'+esc(m?.dose||'')+'" placeholder="照處方填寫，例如：1 顆、0.5 ml"');
 html+='<div data-med-standard'+(kind==='cycle'?' hidden':'')+'><label class="field">'+(ready?'每天幾點吃（最多 3 個時間）':'每日時間')+'</label><div class="time-row">'+timeInput('reminder_time',0,'第 1 個時間')+(ready?timeInput('time2',1,'第 2 個時間')+timeInput('time3',2,'第 3 個時間'):'')+'</div></div>';
 if(ready){
  const weekdays=m?medWeekdays(m):[];
  html+='<label class="field" for="field-repeat_kind">多久吃一次</label><select class="input" id="field-repeat_kind" name="repeat_kind" data-repeat-select>'+
   editOptions([['daily','每天'],['every_n_days','每隔幾天'],['weekly','每週固定幾天'],['once','只有一次'],...(frequencyReady()||m?.dose_pattern?[['cycle','每幾天、共幾次（可跨天安排）']]:[])],kind)+'</select>'+(frequencyReady()||m?.dose_pattern?medicationCycleFields(m):'')+
   '<div data-show-for="every_n_days"'+(kind==='every_n_days'?'':' hidden')+'>'+field('每幾天一次','repeat_interval','number','min="2" max="30" step="1" inputmode="numeric" value="'+esc(kind==='every_n_days'?m.repeat_interval:2)+'"')+'</div>'+
   '<div data-show-for="weekly"'+(kind==='weekly'?'':' hidden')+'><label class="field">星期幾</label><div class="chip-row">'+
   WEEKDAY_LABELS.map((label,i)=>'<label class="chip"><input type="checkbox" name="weekday" value="'+(i+1)+'"'+(weekdays.includes(i+1)?' checked':'')+'><span>'+label+'</span></label>').join('')+'</div></div>'+
   field(kind==='once'?'日期':'開始日期','start_on','date','required value="'+esc(m?.start_on||localDate())+'"')+
   '<div data-show-for="daily every_n_days weekly cycle"'+(kind==='once'?' hidden':'')+'>'+field('結束日期（可留白＝長期使用）','end_on','date','value="'+esc(m?.end_on||'')+'"')+'</div>'+
   '<label class="field" for="field-alarm">手機提醒</label><select class="input" id="field-alarm" name="alarm">'+
   editOptions([['0','準時提醒'],['0,10','準時＋提前 10 分鐘'],['10','提前 10 分鐘'],['30','提前 30 分鐘']],(m?.alarm_offsets||[0]).map(Number).sort((a,b)=>a-b).join(','))+'</select>';
 }
 if(editing)html+='<label class="field">目前狀態</label><select name="active" class="input">'+editOptions([['yes','使用中'],['no','✔ 療程已結束（保留紀錄）']],m.active?'yes':'no')+'</select>';
 html+='<label class="field">獸醫指示（可略過）</label><textarea name="instructions" class="input" maxlength="2000" placeholder="請依正式處方填寫">'+esc(m?.instructions||'')+'</textarea>'+cloudUpgradeNote()+
  '<div class="med-save-actions"><button class="button wide" type="submit" name="save_intent" value="calendar" data-med-calendar'+(editing&&!m.active?' disabled':'')+'>⏰ 儲存並設定提醒</button>'+
  '<button class="button outline wide" type="submit" name="save_intent" value="save">僅儲存用藥</button></div>'+
  '<p class="smallprint">「僅儲存」只保存紀錄，不設定手機通知。選擇行事曆後會直接開啟行程預覽，仍須在系統確認加入；修改或停用用藥後，請同步處理行事曆舊行程。PawDays 不提供劑量建議，請依獸醫處方。</p></form>';
 return html;
}
function parseMedForm(v,form){
 if(v.repeat_kind==='cycle'){
  if(!frequencyReady())throw Error('雲端資料庫版本較舊，請重新讀取雲端紀錄後再試');
  const count=Number(v.cycle_times);if(!Number.isInteger(count)||count<1||count>12)throw Error('每個週期請填 1 至 12 次');
  const p=validateDosePattern({version:1,days:Number(v.cycle_days),slots:Array.from({length:count},(_,i)=>({day:v['cycle_day_'+i]===''?-1:Number(v['cycle_day_'+i]),time:String(v['cycle_time_'+i]||'')}))});
  const base=parseMedForm({...v,repeat_kind:'daily',reminder_time:p.slots[0].time,time2:'',time3:''},form);return {...base,dose_pattern:p,dose_times:[...new Set(p.slots.map(s=>s.time))].slice(0,3)};
 }
 const name=String(v.name||'').trim(),instructions=String(v.instructions||'').trim();
 if(!name||name.length>200||instructions.length>2000)throw Error('請填寫藥物名稱（200 字內）與獸醫指示（2000 字內）');
 const times=[...new Set([v.reminder_time,v.time2,v.time3].map(x=>String(x||'').trim()).filter(Boolean))];
 if(times.some(t=>!TIME_RE.test(t)))throw Error('用藥時間格式不正確');
 times.sort();
 const out={name,instructions,reminder_time:times[0]||null};
 if(!v25Ready())return out;
 if(!times.length)throw Error('請至少設定一個用藥時間');
 const dose=String(v.dose||'').trim();if(dose.length>100)throw Error('份量請在 100 字內');
 const kind=['daily','every_n_days','weekly','once'].includes(v.repeat_kind)?v.repeat_kind:'daily';
 const start=String(v.start_on||'').trim();
 if(!validDate(start))throw Error('請選擇正確的開始日期');
 const end=kind==='once'?null:(String(v.end_on||'').trim()||null);
 if(end&&(!validDate(end)||end<start))throw Error('最後一天不可早於開始日期');
 const interval=kind==='every_n_days'?Number(v.repeat_interval):1;
 if(!Number.isInteger(interval)||interval<1||interval>30||kind==='every_n_days'&&interval<2)throw Error('「每幾天一次」請填 2 到 30');
 const weekdays=kind==='weekly'?[...form.querySelectorAll('[name=weekday]:checked')].map(x=>Number(x.value)).filter(n=>n>=1&&n<=7):null;
 if(kind==='weekly'&&!weekdays.length)throw Error('請至少選一個星期');
 const alarms=String(v.alarm||'0').split(',').map(Number);
 if(!alarms.length||alarms.length>2||alarms.some(a=>!Number.isInteger(a)||a<0||a>10080))throw Error('提醒設定不正確');
 return {...out,dose,repeat_kind:kind,repeat_interval:interval,weekdays,start_on:start,end_on:end,dose_times:times,alarm_offsets:alarms,...(form?.dataset.hadCycle==='true'?{dose_pattern:null}:{})};
}

async function afterMedicationWrite(id,withCalendar,origin){
 const same=()=>meta.mode===origin.mode&&meta.user?.id===origin.owner&&currentPet()?.id===origin.petId;
 const alive=()=>same()&&calendarSeq===origin.intent;
 if(!alive())return;
 if(meta.mode==='cloud'){
  try{await loadCloud()}catch{if(alive()){close();toast('用藥已寫入雲端，但重新讀取失敗；請勿重複新增，稍後重新讀取')}return}
 }else render();
 if(!alive())return;
 const med=owned('medications').find(m=>m.id===id);
 if(!withCalendar||!med?.active){close();toast(med?.active===false?'用藥已停用；請在行事曆自行取消舊提醒':'用藥已保存；未新增行事曆提醒');return}
 modal('用藥已保存','<div class="card-note">✅ 用藥已保存，正在準備行事曆提醒…</div>');
 const preparingSeq=calendarSeq;
 try{await openCalendarConfirm('med',id,true)}catch{
  if(same()&&meta.modal==='用藥已保存'&&calendarSeq>=preparingSeq){modal('用藥已保存','<div class="card-note">用藥已保存，但行事曆暫時無法準備。請關閉此視窗，稍後從用藥紀錄重新加入；不必再次新增用藥。</div>');toast('用藥已保存；行事曆尚未加入')}
 }
}

/* ---------- vet visits ---------- */
function visitParts(iso){
 const d=new Date(iso);if(!iso||!Number.isFinite(d.getTime()))return {date:'',time:''};
 const t=new Date(d.getTime()+8*3600000).toISOString(); // Taipei wall clock (UTC+8, no DST)
 return {date:t.slice(0,10),time:t.slice(11,16)};
}
function visitFields(h){
 if(!v25Ready())return cloudUpgradeNote();
 const at=visitParts(h?.next_visit_at);
 return '<details class="visit-extra"'+(h?.next_visit_at||h?.clinic_name?' open':'')+'><summary>📅 下次回診與診所（可略過）</summary>'+
  '<div class="time-row two"><div>'+field('下次回診日期','next_visit_date','date','value="'+esc(at.date)+'"')+'</div><div>'+field('時間','next_visit_time','time','value="'+esc(at.time)+'"')+'</div></div>'+
  field('診所名稱','clinic_name','text','maxlength="100" value="'+esc(h?.clinic_name||'')+'" placeholder="例如：好朋友動物醫院"')+
  field('診所電話','clinic_phone','tel','maxlength="30" inputmode="tel" value="'+esc(h?.clinic_phone||'')+'"')+'</details>';
}
function parseVisit(v){
 if(!v25Ready())return {};
 const date=String(v.next_visit_date||'').trim(),time=String(v.next_visit_time||'').trim();
 const clinic=String(v.clinic_name||'').trim(),phone=String(v.clinic_phone||'').trim();
 if(clinic.length>100)throw Error('診所名稱請在 100 字內');
 if(phone&&!/^[0-9+()#* -]{3,30}$/.test(phone))throw Error('診所電話只能包含數字與 + ( ) # * -');
 let next=null;
 if(date||time){
  if(!validDate(date)||!TIME_RE.test(time))throw Error('下次回診請同時填寫日期和時間');
  next=date+'T'+time+':00+08:00';
 }
 return {next_visit_at:next,clinic_name:clinic||null,clinic_phone:phone||null};
}
function upcomingVisits(pet=currentPet()){
 if(!pet)return [];
 const from=Date.now()-3*3600000;
 return meta.state.health_records.filter(h=>h.pet_id===pet.id&&h.next_visit_at&&Date.parse(h.next_visit_at)>=from)
  .sort((a,b)=>Date.parse(a.next_visit_at)-Date.parse(b.next_visit_at));
}
function latestClinic(pet){
 return meta.state.health_records.filter(h=>h.pet_id===pet.id&&(h.clinic_name||h.clinic_phone))
  .sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)))[0]||null;
}
function telHref(phone){return 'tel:'+String(phone).replace(/[^0-9+#*]/g,'')}
function visitCard(h){
 const {date,time}=visitParts(h.next_visit_at);
 return '<div class="visit-card"><div class="visit-when"><span class="visit-badge">下次回診</span><strong>'+esc(mdText(date)+' '+time)+'</strong><small>'+esc(h.clinic_name||'未填寫診所')+'</small></div>'+
  '<div class="visit-actions">'+(h.clinic_phone?'<a class="button outline" href="'+esc(telHref(h.clinic_phone))+'">📞 撥打</a>':'')+
  '<button class="button secondary" data-action="calendarVisit" data-id="'+esc(h.id)+'">⏰ 提醒</button>'+
  (meta.tab==='health'?'':'<button class="button outline" data-action="vetSummary">🩺 看診準備包</button>')+'</div></div>';
}

/* ---------- activities (walk / play) ---------- */
function activityDefault(p=currentPet()){return p?.species==='cat'?'play':'walk'}
function activityOf(row){return ACTIVITY[row.activity_type]?row.activity_type:'walk'}
function currentActivityType(){
 if(!v25Ready())return 'walk';
 return ACTIVITY[meta.activityType]?meta.activityType:activityDefault();
}
function activityModal(){
 const pet=currentPet();if(!pet)throw Error('請先建立毛孩');
 if(!v25Ready())return modal('補登活動','<div class="card-note">☁️ 雲端資料庫尚未升級到 V2.5，暫時無法補登；可以用計時器記錄。</div>');
 const now=new Date(),hh=String(now.getHours()).padStart(2,'0'),mm=String(now.getMinutes()).padStart(2,'0');
 modal('補登一筆活動','<form data-form="activityManual">'+
  '<label class="field" for="field-activity_type">活動</label><select class="input" id="field-activity_type" name="activity_type">'+
  editOptions(Object.entries(ACTIVITY).map(([k,[em,label]])=>[k,em+' '+label]),activityDefault(pet))+'</select>'+
  '<div class="time-row two"><div>'+field('日期','occurred_on','date','required value="'+localDate()+'" max="'+localDate()+'"')+'</div><div>'+field('開始時間','start_time','time','required value="'+hh+':'+mm+'"')+'</div></div>'+
  field('多久（分鐘）','minutes','number','required min="1" max="600" step="1" inputmode="numeric" value="20"')+
  '<div class="quick-minutes" role="group" aria-label="快速選擇分鐘">'+[10,20,30,45,60].map(n=>'<button type="button" class="chip-button" data-action="pickMinutes" data-id="'+n+'">'+n+' 分</button>').join('')+'</div>'+
  field('備註（可略過）','note','text','maxlength="500" placeholder="例如：公園繞一圈、逗貓棒"')+
  '<button class="button wide" type="submit">保存活動</button></form>');
}

/* ---------- iPhone calendar (.ics generated by sw.js on the phone) ---------- */
function calendarSig(value){
 let h=0x811c9dc5;const s=JSON.stringify(value);
 for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0}
 return h.toString(36);
}
function safeUid(id){return String(id).replace(/[^A-Za-z0-9-]/g,'').slice(0,60)||'x'}
function calendarEventsForMed(m,pet){
 if(m.dose_pattern){const p=validateDosePattern(m.dose_pattern),sig=calendarSig([m.name,m.dose,m.start_on,m.end_on,p,m.alarm_offsets]);return p.slots.map((s,i)=>({uid:'med-'+safeUid(m.id)+'-'+sig+'-'+i,title:('💊 '+pet.name+'｜'+m.name).slice(0,120),start:addDays(m.start_on,s.day)+'T'+s.time,durationMin:10,alarmsMin:(m.alarm_offsets||[0]).slice(0,2),repeat:{freq:'DAILY',interval:p.days,...(m.end_on?{until:m.end_on}:{})},description:'依使用者設定的週期與時段安排；變更後請移除舊行程。'})).filter(e=>!m.end_on||e.start.slice(0,10)<=m.end_on)}
 const times=medTimes(m);if(!times.length)throw Error('請先在用藥設定填寫時間');
 const kind=medRepeat(m),weekdays=medWeekdays(m);
 let start=m.start_on||localDate();
 // RFC 5545 counts DTSTART itself; move it to the first selected weekday so no extra reminder appears.
 if(kind==='weekly'&&weekdays.length)for(let i=0;i<7&&!weekdays.includes(isoWeekday(start));i++)start=addDays(start,1);
 if(m.end_on&&start>m.end_on)throw Error('這個用藥排程在結束日前沒有任何一天需要吃藥');
 const repeat=kind==='once'?undefined:{freq:kind==='weekly'?'WEEKLY':'DAILY',interval:kind==='every_n_days'?(Number(m.repeat_interval)||1):1,
  ...(kind==='weekly'&&weekdays.length?{byDay:weekdays.map(n=>ICS_DAYS[n-1])}:{}),...(m.end_on?{until:m.end_on}:{})};
 const alarms=(Array.isArray(m.alarm_offsets)&&m.alarm_offsets.length?m.alarm_offsets:[0]).map(Number).slice(0,2);
 const sig=calendarSig([m.name,m.dose,times,kind,m.repeat_interval,weekdays,start,m.end_on,alarms]);
 return times.map((t,i)=>({uid:'med-'+safeUid(m.id)+'-'+sig+'-'+i,title:('💊 '+pet.name+'｜'+m.name+(m.dose?' '+m.dose:'')).slice(0,120),
  start:start+'T'+t,durationMin:10,alarmsMin:alarms,
  description:((m.instructions?'獸醫指示：'+m.instructions+'\n':'')+'由 PawDays 建立。餵完藥記得回 App 按「吃藥」。').slice(0,1000),...(repeat?{repeat}:{})}));
}
function calendarEventForVisit(h,pet){
 const {date,time}=visitParts(h.next_visit_at);if(!date)throw Error('回診時間不正確');
 return {uid:'visit-'+safeUid(h.id)+'-'+calendarSig([h.next_visit_at,h.clinic_name,h.clinic_phone]),
  title:('🩺 '+pet.name+' 回診'+(h.clinic_name?'｜'+h.clinic_name:'')).slice(0,120),start:date+'T'+time,durationMin:60,alarmsMin:[1440,120],
  ...(h.clinic_name?{location:h.clinic_name.slice(0,200)}:{}),
  description:((h.clinic_phone?'診所電話：'+h.clinic_phone+'\n':'')+'出門前打開 PawDays「健康 → 看診準備包」，把狀況整理給獸醫。').slice(0,1000)};
}
async function calendarRouteReady(){
 try{
  if(!navigator.serviceWorker?.controller)return false;
  const r=await fetch('./'+CALENDAR_PATH+'?probe=1',{cache:'no-store'});
  return r.status===204&&r.headers.get('X-PawDays-Calendar')==='2';
 }catch{return false}
}
function launchCalendarDraft(href){location.assign(href)}
async function openCalendarConfirm(kind,id,saved=false){
 const pet=currentPet();if(!pet)throw Error('請先選擇毛孩');
 if(isMemorialPet(pet)&&['daily','med','routine','visit'].includes(kind))throw Error('紀念模式中不再加入新的照護提醒到行事曆；紀念日提醒仍可加入');
 discardCalendarDraft();
 const seq=calendarSeq,mode=meta.mode,owner=meta.user?.id;
 const alive=()=>seq===calendarSeq&&mode===meta.mode&&owner===meta.user?.id&&currentPet()?.id===pet.id;
 let events,summary;
 if(kind==='anniversary-birthday'||kind==='anniversary-joined'){
  const type=kind.slice(12),n=anniversarySchedule(type);if(!n)throw Error('請先填寫紀念日日期');const pref=anniversaryPrefs(type);
  events=[{uid:'anniversary-'+calendarSig([meta.mode,meta.user?.id||'guest',pet.id,type,n.date,pref.time,pref.ahead]),title:'PawDays｜毛孩紀念日',start:n.date+'T'+pref.time,durationMin:10,alarmsMin:[pref.ahead*1440],description:'只提醒下一次紀念日。修改或停用需自行刪除舊行程。'}];
  summary=[['紀念日',n.label+' · '+n.date],['提示時間',n.remindOn+' '+pref.time],['提醒限制','只匯入下一次；已過時間不會補響，實際聲音須於 iPhone 確認']];
 }else if(kind==='daily'){
  const pref=dailyReminderSettings(),start=localDate(),end=addDays(start,29);if(!pref.kinds.length)throw Error('請先選擇至少一個提醒項目');
  events=[{uid:'daily-'+calendarSig([meta.mode,meta.user?.id||'guest',pet.id,pref.time,start,pref.kinds]),title:'PawDays｜今日毛孩觀察',start:start+'T'+pref.time,durationMin:5,alarmsMin:[0],repeat:{freq:'DAILY',interval:1,until:end},description:'打開 PawDays 查看今日待觀察項目。已填完仍會提醒；修改或停用請自行刪除行事曆舊行程。'}];
  summary=[['提醒','每日 '+pref.time+'，共 30 天'],['範圍',start+' ～ '+end],['注意','不會依填報自動取消；內容不含毛孩名字或健康資料']];
 }else if(kind==='routine'){
  const r=routineRows().find(x=>x.id===id&&!x.paused);if(!r)throw Error('找不到這個例行照護');
  events=calendarEventsForRoutine(r,pet);if(!events.length)throw Error('這個照護排程沒有可匯入的日期');
  summary=[['照護',r.title],['日期',mdText(events[0].start.slice(0,10))+' '+String(r.reminder_time).slice(0,5)],['重複',r.anchor==='fixed'&&r.repeat_unit!=='once'?routineEveryText(r)+(['month','year'].includes(r.repeat_unit)?'，此次 '+events.length+' 次，至 '+events.at(-1).start.slice(0,10):'（固定日期）'):'只加入下一次；完成後再加入新日期']];
 }else if(kind==='med'){
  const m=owned('medications').find(x=>x.id===id&&x.active);if(!m)throw Error('找不到目前使用中的用藥');
  events=calendarEventsForMed(m,pet);
  summary=[['用藥',m.name+(m.dose?'（'+m.dose+'）':'')],['時間',medScheduleText(m)],['提醒',alarmText(m.alarm_offsets)]];
 }else{
  const h=owned('health_records').find(x=>x.id===id&&x.next_visit_at);if(!h)throw Error('找不到這次回診');
  events=[calendarEventForVisit(h,pet)];const p=visitParts(h.next_visit_at);
  summary=[['回診',mdText(p.date)+' '+p.time],['診所',h.clinic_name||'未填寫'],['提醒','前一天＋前 2 小時']];
 }
 const inApp=/\bLine\/|FBAN|FBAV|Instagram|MicroMessenger/i.test(navigator.userAgent||'');
 const ready=!inApp&&await calendarRouteReady();
 if(!alive())return;
 const key=ready?await prepareCalendarDraft({calName:'PawDays',events}):null;
 if(!alive()){navigator.serviceWorker?.controller?.postMessage({type:'calendar-clear'});return}
 const href='./'+CALENDAR_PATH+'?key='+key;
 modal('加入 iPhone 行事曆',
  (saved?'<div class="card-note">✅ '+(kind==='routine'?'例行照護':'用藥')+'已保存，正在開啟行事曆；若沒有出現行程預覽，請點下方按鈕繼續。</div>':'')+
  '<div class="calendar-summary">'+summary.map(([k,v])=>'<div class="entry"><div class="entry-text"><small>'+esc(k)+'</small><strong>'+esc(v)+'</strong></div></div>').join('')+'</div>'+
  (inApp?'<div class="card-note">⚠️ 目前在 LINE／Facebook 等 App 的內建瀏覽器裡，無法加入行事曆。請點右上角選單，選「用 Safari 開啟」。</div>'
   :ready?'<a class="button wide calendar-go" rel="noreferrer" href="'+esc(href)+'">⏰ 加入 iPhone 行事曆提醒</a>'+
     '<ol class="steps"><li>點上方按鈕，iPhone 會顯示行程預覽</li><li>按「加入」'+(events.length>1?'（'+events.length+' 個時間會顯示「全部加入」）':'')+'</li><li>打開行事曆裡的行程，確認「提醒」欄位有時間</li></ol>'
   :'<div class="card-note">⚠️ App 的行事曆元件還沒準備好。請保持連線，完全關閉 PawDays 後重新開啟，再試一次。</div>')+
  '<p class="smallprint">檔案在此裝置產生，連結 5 分鐘後失效；請先在 iPhone 確認可開啟並保留提醒。若行事曆使用 iCloud 等同步，加入的內容會依你的行事曆設定同步。之後修改或停用這項安排，仍須自行刪除舊行程再重新加入，避免重複或過期提醒。</p>');
 if(saved&&ready){try{launchCalendarDraft(href)}catch{toast((kind==='routine'?'例行照護':'用藥')+'已保存，請點下方按鈕開啟行事曆')}}
}

/* ---------- vet prep pack & care handoff text ---------- */
function petAgeText(p){
 if(!p.birthday||!validDate(p.birthday)){const a=p.profile_details?.age_estimate;if(!a)return '';try{validateAgeEstimate(a,p.profile_details?.stopped_on)}catch{return ''}const end=p.profile_details?.stopped_on||localDate(),[y,m,d]=end.split('-').map(Number),[ay,am,ad]=a.as_of.split('-').map(Number),months=Math.max(0,a.months+(y-ay)*12+m-am-(d<ad?1:0));return a.precision==='year'?(months<12?'約不到 1 歲':'約 '+Math.floor(months/12)+' 歲'):'約 '+(months>=12?Math.floor(months/12)+' 歲'+(months%12?' '+months%12+' 個月':''):months+' 個月')}
 const [by,bm,bd]=p.birthday.split('-').map(Number),n=p.profile_details?.stopped_on?new Date(p.profile_details.stopped_on+'T12:00:00'):new Date();
 let months=(n.getFullYear()-by)*12+(n.getMonth()+1-bm);if(n.getDate()<bd)months--;
 if(months<0)return '';
 return months>=12?Math.floor(months/12)+' 歲'+(months%12?' '+months%12+' 個月':''):months+' 個月';
}
function profileLines(p){
 const tags=[p.species==='cat'?'貓':'狗',p.breed||'',p.sex==='male'?'公':p.sex==='female'?'母':'',p.neutered===true?'已結紮':p.neutered===false?'未結紮':''].filter(Boolean);
 const lines=['毛孩：'+p.name+'（'+tags.join('・')+'）'];
 const age=petAgeText(p);if(age)lines.push('年齡：'+age+(p.birthday?'（生日 '+p.birthday+'）':'（估計於 '+p.profile_details.age_estimate.as_of+'）'));
 if(p.microchip_no)lines.push('晶片號碼：'+p.microchip_no);
 if(p.allergies)lines.push('過敏／不能吃：'+p.allergies);
 return lines;
}
function weightLines(p){
 const ws=meta.state.health_records.filter(h=>h.pet_id===p.id&&h.weight_kg).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))).slice(-5);
 if(!ws.length)return ['尚無體重紀錄。'];
 const lines=ws.map(h=>'• '+h.occurred_on+'：'+Number(h.weight_kg)+' kg');
 if(ws.length>1){const d=Number(ws.at(-1).weight_kg)-Number(ws[0].weight_kg);lines.push('變化：'+(d>0?'+':'')+d.toFixed(2)+' kg（自 '+ws[0].occurred_on+'）')}
 return lines;
}
function adherenceText(m){
 const due=[];for(let i=6;i>=0;i--){const d=localDate(new Date(Date.now()-i*86400000));if(medDueOn(m,d))due.push(d)}
 if(!due.length)return '';
 const taken=due.reduce((sum,d)=>sum+medDoseCount(m,d),0),total=due.reduce((sum,d)=>sum+medSlots(m,d).length,0);
 return '近 7 天有吃 '+taken+'/'+total+(medSlots(m).length>1?' 次':' 天');
}
function medLine(m,withAdherence){
 const extra=withAdherence?adherenceText(m):'';
 return '• '+m.name+(m.dose?'｜'+m.dose:'')+'｜'+medScheduleText(m)+(m.instructions?'｜'+m.instructions:'')+(extra?'｜'+extra:'');
}
function nextVisitLine(pet){
 const h=upcomingVisits(pet)[0];if(!h)return '';
 const p=visitParts(h.next_visit_at);return '下次回診：'+mdText(p.date)+' '+p.time+(h.clinic_name?' '+h.clinic_name:'');
}
function shareTextModal(title,text,note){
 return modal(title,'<p class="smallprint">'+note+'</p><textarea id="care-handoff-text" class="input" rows="14" aria-label="'+esc(title)+'內容">'+esc(text)+'</textarea>'+
  '<div class="two-buttons"><button type="button" class="button" data-action="shareCareText">📤 分享（LINE 等）</button><button type="button" class="button secondary" data-action="copyCareHandoff">複製文字</button></div>');
}
function clearCareDocument(sheet=document.querySelector('.modal')){if(sheet?._careDocURL){URL.revokeObjectURL(sheet._careDocURL);sheet._careDocURL=null}sheet?.querySelector('[data-care-document]')?.replaceChildren()}
function shareSheetAlive(sheet){return sheet?._share&&JSON.stringify(sheet._share.scope)===JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id])}
function assertShareSheet(){const sheet=document.querySelector('.modal');if(!shareSheetAlive(sheet))throw Error('帳號或毛孩已切換，請重新開啟要分享的內容');if(sheet._share.pending)throw Error('請先套用篩選或保留手動修改，再檢查預覽');return sheet}
function shareSelection(sheet){return [...sheet.querySelectorAll('[data-share-part]')].filter(c=>c.checked).map(c=>c.dataset.sharePart)}
function lockShareButtons(sheet,locked){sheet.querySelectorAll('[data-action=shareCareText],[data-action=copyCareHandoff],[data-action=prepareCareDocument]').forEach(b=>b.disabled=locked)}
function applyShareSelection(sheet){
 if(!shareSheetAlive(sheet))throw Error('帳號或毛孩已切換');const state=sheet._share,chosen=shareSelection(sheet),parts=state.parts.filter((p,i)=>chosen.includes(String(i))).map(p=>p.lines.join('\n'));
 let text=parts.join('\n');if(!chosen.includes('chip'))text=text.split('\n').filter(l=>!/^晶片號碼[：:]/.test(l)).join('\n');
 sheet.querySelector('#care-handoff-text').value=text;fitSharePreview(sheet);state.generated=text;state.applied=chosen;state.pending=false;sheet.querySelector('[data-share-warning]')?.remove();lockShareButtons(sheet,!text.trim());clearCareDocument(sheet);
}
function changeShareSelection(sheet){
 if(!shareSheetAlive(sheet))throw Error('帳號或毛孩已切換');clearCareDocument(sheet);const state=sheet._share,box=sheet.querySelector('#care-handoff-text'),chosen=shareSelection(sheet);
 if(JSON.stringify(chosen)===JSON.stringify(state.applied)){state.pending=false;sheet.querySelector('[data-share-warning]')?.remove();lockShareButtons(sheet,!box.value.trim());return}
 if(box.value===state.generated)return applyShareSelection(sheet);
 state.pending=true;lockShareButtons(sheet,true);
 if(!sheet.querySelector('[data-share-warning]')){const warning=document.createElement('div');warning.dataset.shareWarning='';warning.className='card-note';warning.setAttribute('role','alert');warning.innerHTML='<p>預覽有手動修改，篩選尚未套用。請選擇如何保留內容，再分享。</p><button type="button" class="button outline wide" data-action="keepShareEdits">保留手動內容與原分享項目</button><button type="button" class="button wide" data-action="applyShareFilter">重新產生預覽（取代手動修改）</button>';box.before(warning)}
}
function fitSharePreview(sheet){
 const box=sheet?.querySelector('#care-handoff-text');if(!box)return;
 if(!box.getClientRects().length)return;
 const scroll=sheet.scrollTop;
 box.style.height='auto';box.style.height=Math.max(280,box.scrollHeight+2)+'px';
 box.style.overflowY='hidden';box.style.resize='none';
 // Measuring the shorter auto height must not move the sheet while typing.
 sheet.scrollTop=scroll;
}
function enhanceShareSheet(sheet){
 const box=sheet.querySelector('#care-handoff-text');if(!box)return;const lines=box.value.split('\n'),parts=[];
 for(const line of lines){if(/^【.*】$/.test(line)||!parts.length)parts.push({title:/^【.*】$/.test(line)?line.slice(1,-1):'內容',lines:[]});parts.at(-1).lines.push(line)}
 const containsChip=lines.some(l=>/^晶片號碼[：:]/.test(l)),options=document.createElement('details');options.className='share-options';options.innerHTML='<summary>選擇分享內容</summary><p class="caption">'+esc(currentPet()?.name||'')+' · 勾選要保留的段落，確認下方預覽再分享。</p><fieldset><legend>分享哪些資訊</legend>'+parts.map((part,i)=>'<label><input type="checkbox" data-share-part="'+i+'" checked> '+esc(part.title)+'</label>').join('')+(containsChip?'<label><input type="checkbox" data-share-part="chip" checked> 包含晶片號碼（敏感資訊）</label>':'')+'</fieldset>';
 box.before(options);const tools=document.createElement('div');tools.innerHTML='<button type="button" class="button outline wide" data-action="prepareCareDocument">準備列印／文件</button><div data-care-document></div>';const after=box.nextElementSibling;after?.matches('.two-buttons')?after.after(tools):box.after(tools);
 sheet._share={scope:[meta.mode,meta.user?.id||null,currentPet()?.id],parts,generated:box.value,applied:shareSelection(sheet),pending:false};if(after?.matches('.two-buttons'))after.classList.add('share-savebar');fitSharePreview(sheet);
}
function prepareCareDocument(){
 const sheet=assertShareSheet(),text=sheet.querySelector('#care-handoff-text').value;if(!text.trim())throw Error('請保留至少一段要輸出的內容');clearCareDocument(sheet);
 const html='\ufeff<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(meta.modal||'PawDays 照護資料')+'</title><style>body{font-family:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC",sans-serif;color:#173326;background:#fff;max-width:780px;margin:24px auto;padding:20px;line-height:1.7}pre{font:inherit;white-space:pre-wrap;overflow-wrap:anywhere}small{color:#42594b}@page{size:A4;margin:18mm}@media print{body{max-width:none;margin:0;padding:0}pre{page-break-inside:auto}}</style><h1>'+esc(meta.modal||'PawDays 照護資料')+'</h1><small>由飼主記錄整理 · '+esc(new Date().toLocaleString('zh-TW'))+'</small><pre>'+esc(text)+'</pre></html>';
 const url=URL.createObjectURL(new Blob([html],{type:'text/html;charset=utf-8'}));sheet._careDocURL=url;
 sheet.querySelector('[data-care-document]').innerHTML='<p class="smallprint">只含目前預覽的文字，沒有上傳到公開網址。列印時可使用瀏覽器的分享／列印功能。</p><div class="two-buttons"><a class="button wide" download="PawDays_care_'+localDate()+'.html" href="'+url+'">下載可列印文件</a><a class="button outline wide" target="_blank" rel="noopener noreferrer" href="'+url+'">開啟列印預覽</a></div>';
}

function discardPreparedBackup(){
 if(meta.preparedBackup?.url)URL.revokeObjectURL(meta.preparedBackup.url);
 meta.preparedBackup=null;
}
function numericFieldVisible(input){return input?.isConnected&&!input.matches(':disabled')&&input.getClientRects().length>0}
function enhanceNumericInputs(sheet){
 if(!sheet)return;
 // Existing native fund inputs remain native. Every other numeric control uses
 // the system keyboard at the focused field; text preserves caret and partial decimals.
 sheet.querySelectorAll('.numpad').forEach(pad=>pad.remove());
 for(const input of sheet.querySelectorAll('input[type=number]:not([data-native-keypad="1"]),input[data-numeric-input="1"],input[data-numpad="1"]')){
  const step=input.getAttribute('step')||'1',decimal=step==='any'||Number(step)<1||step.includes('.');
  input.type='text';input.dataset.numericInput='1';input.dataset.nativeKeypad='1';input.dataset.numStep=step;
  delete input.dataset.numpad;input.classList.remove('numpad-target');
  input.inputMode=decimal?'decimal':'numeric';input.enterKeyHint='done';input.autocomplete='off';
  input.setAttribute('autocorrect','off');input.spellcheck=false;
 }
}
function refreshNumericInputs(sheet){enhanceNumericInputs(sheet)}
function validateNumericFields(form){
 if(form.noValidate||form.dataset.form==='quickWeight')return;
 for(const input of form.querySelectorAll('[data-numeric-input="1"]')){
  if(!numericFieldVisible(input)||!input.value.trim())continue;
  const invalid=()=>{input.focus();throw Error(t('number.invalid',{field:input.labels?.[0]?.textContent.trim()||input.name,min:input.min||'−∞',max:input.max||'∞',step:input.getAttribute('step')||'1'}))};
  if(!/^\d+(?:\.\d+)?$/.test(input.value))invalid();
  const probe=document.createElement('input');probe.type='number';
  for(const name of ['min','max','step'])if(input.hasAttribute(name))probe.setAttribute(name,input.getAttribute(name));
  probe.value=input.value;if(!probe.value||!probe.checkValidity())invalid();
 }
}
function syncUsableViewport(){
 const viewport=window.visualViewport,height=viewport?.height||window.innerHeight;
 document.documentElement.style.setProperty('--usable-viewport-height',Math.max(120,Math.round(height))+'px');
 document.documentElement.style.setProperty('--usable-viewport-top',Math.max(0,Math.round(viewport?.offsetTop||0))+'px');
 const sheet=document.querySelector('.modal');if(sheet)fitSharePreview(sheet);
}
function resumeDraftEditing(source){
 const sheet=source?.closest('.modal');if(!sheet?.querySelector('[data-draft-warning]'))return;
 sheet._pendingAction=null;sheet.querySelector('[data-draft-warning]').remove();
}
function startFormProgress(form,button){
 const original=button?.textContent;
 const label=form.dataset.form==='verifyBackup'?'檢查中…':form.dataset.form==='restoreGuest'?'還原中…':
  ['login','verifyEmailOtp','verifyMagicLink','avatarUpload'].includes(form.dataset.form)?'處理中…':'儲存中…';
 if(button)button.textContent=label;
 let status=form.querySelector('[data-observation-feedback]'),created=false;
 if(!status){
  status=document.createElement('p');status.className='smallprint form-progress';status.dataset.formProgress='';status.setAttribute('role','status');
  status.textContent=label;button?.before(status);created=true;
 }
 const timer=setTimeout(()=>{if(status?.isConnected&&form.dataset.saving==='true')status.textContent='仍在處理，請先保留這個畫面。';},8000);
 return ()=>{clearTimeout(timer);if(created)status?.remove();if(button?.isConnected&&button.textContent===label)button.textContent=original;};
}
let modalReturnFocus=null;
function modal(title,content){meta.customViewSeq=(meta.customViewSeq||0)+1;const customURL=document.querySelector('.modal')?._customExportURL;if(customURL)URL.revokeObjectURL(customURL);
 clearCareDocument();
 if(title==='帳號與資料安全')content='<h3 class="settings-group" data-settings-group>顯示與偏好</h3><button type="button" class="button outline wide" data-action="language">'+esc(t('nav.language'))+'</button><button type="button" class="button outline wide" data-action="appearance">'+esc(t('nav.appearance'))+'</button><button type="button" class="button outline wide" data-action="retentionSettings">完成紀錄保留設定（目前關閉）</button>'+content;
 clearTimeout(toast.t);$('toast')?.classList.remove('show');
 if(!meta.modal)modalReturnFocus=document.activeElement;
 if(title!=='調整大頭照')discardAvatarCrop();
 if(title!=='加入 iPhone 行事曆')discardCalendarDraft();
 if(!['完整備份已準備好','救援本機原始資料',uiCopy('加密備份已準備好','Encrypted backup ready')].includes(title))discardPreparedBackup();
 meta.modal=title;$('overlay').innerHTML=`<div class="modal-backdrop" data-action="backdrop"><div class="modal" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="modal-top"><h3>${esc(title)}</h3><button type="button" class="close" data-action="close" aria-label="${esc(uiCopy('關閉','Close'))}">✕</button></div>${content}</div></div>`;
 const sheet=$('overlay').querySelector('.modal');sheet.tabIndex=-1;
 sheet.querySelectorAll('label.field:not([for])').forEach((label,i)=>{let input=label.nextElementSibling;if(!input?.matches('input,select,textarea'))input=input?.querySelector('input,select,textarea');if(input){if(!input.id)input.id='sheet-field-'+i;label.htmlFor=input.id}});
 enhanceShareSheet(sheet);sheet.querySelectorAll('form[data-form=medication],form[data-form=medicationEdit]').forEach(syncMedicationCycle);sheet.querySelectorAll('form[data-form=weightAxis]').forEach(syncWeightAxis);applyControlColors(sheet);enhanceNumericInputs(sheet);sheet._initial=modalDraftSnapshot(sheet);document.querySelector('.app-layout').inert=true;sheet.querySelector('.close').focus({preventScroll:true});
}
function modalDraftSnapshot(sheet){return JSON.stringify([...sheet.querySelectorAll('input,select,textarea')].map(e=>[e.name,e.type==='checkbox'||e.type==='radio'?e.checked:e.type==='file'?[...e.files].map(f=>[f.name,f.size,f.lastModified]):e.value]))}
function sheetHasUnsavedChanges(sheet){if(sheet?._share&&sheet.querySelector('#care-handoff-text').value!==sheet._share.generated)return true;const form=sheet?.querySelector('form');return form&&['pet','petEdit','diary','diaryEdit','health','healthEdit','medication','medicationEdit','fund','fundEdit','goal','quickWeight','observation','observationBatch','routine','routineDone','doseDetail','activityManual','trackerSettings','customDefinition','customRecord','dailyReminder','anniversaryReminder','weightAxis','appearance','locale','retention'].includes(form.dataset.form)&&sheet._initial!==modalDraftSnapshot(sheet)}
function requestModalClose(pendingAction=null){
 const sheet=$('overlay').querySelector('.modal');if(!sheet)return;
 if(meta.busy||sheet.querySelector('form[data-saving=true]')||sheet.querySelector('form')?._batchSaving){toast('正在儲存，請稍候再關閉');return}
 if(sheetHasUnsavedChanges(sheet)){
  sheet._pendingAction=pendingAction;
  if(!sheet.querySelector('[data-draft-warning]')){const warning=document.createElement('div');warning.dataset.draftWarning='';warning.className='card-note draft-warning';warning.setAttribute('role','alert');warning.innerHTML='<strong>還有未儲存的修改</strong><div class="two-buttons"><button type="button" class="button" data-action="keepDraft">繼續編輯</button><button type="button" class="button outline" data-action="discardDraft">放棄修改</button></div>';sheet.querySelector('.modal-top').after(warning)}
  sheet.querySelector('[data-action=keepDraft]').focus();sheet.scrollTop=0;return;
 }close();
}
function close(){meta.customViewSeq=(meta.customViewSeq||0)+1;const customURL=document.querySelector('.modal')?._customExportURL;if(customURL)URL.revokeObjectURL(customURL);clearCareDocument();document.querySelector('.app-layout').inert=false;const focus=modalReturnFocus;modalReturnFocus=null;discardAvatarCrop();discardCalendarDraft();discardPreparedBackup();googleIntentSeq++;if(googleFlow)googleFlow.rawNonce=null;googleFlow=null;meta.modal='';$('overlay').innerHTML='';if(focus?.isConnected)focus.focus({preventScroll:true})}
function openModal(action,id){const p=currentPet();if(action==='pets')return modal('管理毛孩',`${meta.state.pets.map(x=>`<div class="pet-card"><div class="entry-emoji pet-face">${petFace(x)}</div><div class="pet-meta"><strong>${esc(x.name)}</strong><small>${isMemorialPet(x)?'🌈 紀念模式 · 相伴 '+memorialDays(x)+' 天':'相伴第 '+daysTogether(x.joined_on)+' 天'}</small></div><button class="mini-button" data-action="editPet" data-id="${x.id}">編輯</button><button class="mini-button" data-action="choosePet" data-id="${x.id}">切換</button>${meta.mode==='cloud'?`<button class="mini-button" data-action="family" data-id="${x.id}">${isSharedPet(x)?'👨‍👩‍👧 '+esc(uiCopy('共享','Shared')):esc(uiCopy('家人','Family'))}</button>`:''}</div>`).join('')}${meta.state.pets.length?'<div class="line"></div>':''}<button class="button secondary wide" data-action="addPet">＋ 新增毛孩</button><button class="button outline wide" data-action="export">匯出文字紀錄 JSON</button><button class="button outline wide" data-action="csvExport">匯出目前毛孩 CSV（可選類別）</button><button class="button secondary wide" data-action="exportFull">備份全部資料（含照片，單次最多 50 MB）</button>${petGroupsSection()}`);
if(action==='verifyBackup')return modal('檢查已下載的 ZIP 備份',
 '<div class="card-note">此功能只在手機本機讀取 ZIP，檢查紀錄、照片、大小與完整性；不會上傳、還原或覆寫目前任何資料。請選擇 PawDays 原始 ZIP，不要選解壓縮後的資料夾。</div>'+
 '<form data-form="verifyBackup"><label class="field" for="verify-archive">從 iPhone「檔案」選取 ZIP</label>'+
 '<input class="input" id="verify-archive" type="file" name="archive" accept=".zip,application/zip" required>'+backupPasswordField('verify')+
 '<button class="button wide" type="submit">只檢查，不還原資料</button></form>');
if(action==='storageCheck')return storageCheckSheet();
if(action==='eraseGuest')return eraseGuestSheet();
if(action==='orphanClean')return cleanOrphans(document.querySelector('.modal [data-action=orphanClean]'));
if(action==='restoreGuest'){
 if(meta.mode!=='guest')throw Error('雲端帳號不支援直接匯入');
 if(TABLES.some(t=>meta.state[t].length))return modal('還原本機備份','<div class="card-note">⚠️ 目前已有本機資料。為防止覆寫，請在全新的空白本機試用環境操作。請先下載備份，勿清除原始資料。</div>');
 return modal('還原本機 ZIP 備份',
 '<div class="card-note">僅支援 PawDays 本機試用完整 ZIP。會先檢查所有資料和照片，只能匯入空白本機。雲端帳號及資料完全不會變更。</div>'+
 '<form data-form="restoreGuest"><label class="field" for="restore-archive">選擇之前下載的 ZIP</label>'+
 '<input class="input" id="restore-archive" type="file" name="archive" accept=".zip,application/zip" required>'+backupPasswordField('restore')+
 '<label class="field"><input type="checkbox" name="accept" value="yes" required> 我確認本機沒有要保留的紀錄，並已自行安全保存此 ZIP。</label>'+
 '<button class="button wide" type="submit">驗證並還原本機資料</button></form>');
}

if(action==='editPet'){
 const e=meta.state.pets.find(x=>x.id===id);
 if(!e)return toast('找不到這隻毛孩，請重新開啟檔案');
 return modal('編輯毛孩檔案',
 '<div class="profile-photo"><button type="button" class="avatar avatar-button" data-action="avatarMenu" aria-label="更換毛孩照片">'+petFace(e)+'</button><p>點照片更換大頭照；請先儲存其他修改。</p></div>'+profileMissingNote(e)+'<form class="pet-detail-form" data-form="petEdit" novalidate><input type="hidden" name="petId" value="'+esc(e.id)+'">'+
 field('毛孩名字','name','text','maxlength="60" required value="'+esc(e.name)+'"')+
 '<label class="field">種類</label><select class="input" name="species">'+
 '<option value="dog"'+(e.species==='dog'?' selected':'')+'>🐕 狗狗</option>'+
 '<option value="cat"'+(e.species==='cat'?' selected':'')+'>🐈 貓咪</option></select>'+
 petJoinedDateField(e)+
 field('生日（可略過）','birthday','date','value="'+esc(e.birthday||'')+'" max="'+localDate()+'"')+
 ageEstimateFields(e)+breedField(e)+petProfileFields(e)+profileExtraFields(e)+
 '<button class="button wide" type="submit">儲存修改</button>'+
 '<p class="smallprint">只更新這隻毛孩的基本資料，原有日記、健康及基金紀錄都會保留。</p></form>'+
 (meta.mode==='guest'?'<div class="line"></div><button type="button" class="button danger wide" data-action="deletePetStart" data-id="'+esc(e.id)+'">刪除這隻毛孩…</button>':'<p class="smallprint">雲端帳號刪除毛孩尚未開通：需要先完成照片清理與資料庫刪除流程（PD-21-04）。</p>'));
}
if(action==='addPet')return modal('新增毛孩',`<form data-form="pet">${field('毛孩名字','name','text','maxlength="60" required placeholder="例如：麻糬"')}<label class="field">種類</label><select class="input" name="species"><option value="dog">🐕 狗狗</option><option value="cat">🐈 貓咪</option></select>${breedField({species:'dog'})}${field('收編日','joined_on','date',`value="${localDate()}" required`)}${field('生日（可略過）','birthday','date')}${ageEstimateFields({})}<button class="button wide" type="submit">建立毛孩檔案</button><p class="smallprint">免費測試版最多先建立兩隻；正式付費權限尚未開通。</p></form>`);
if(action==='editDiary'){
 const d=meta.state.diary_entries.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!d)throw Error('日記不存在或不屬於目前毛孩');
 return modal('編輯生活日記','<form data-form="diaryEdit"><input type="hidden" name="recordId" value="'+esc(d.id)+'">'+
 field('日期','occurred_on','date','value="'+esc(d.occurred_on)+'" required')+
 '<label class="field">當天心情</label><select class="input" name="mood">'+
 editOptions([['happy','🥰 開心'],['calm','🌿 平靜'],['playful','🎾 活潑'],['tired','😴 疲累'],['other','💛 其他']],d.mood)+'</select>'+
 '<label class="field">今天發生的故事</label><textarea class="input" name="note" maxlength="5000">'+esc(d.note)+'</textarea>'+
 diaryPhotoSection(d)+'<label class="button secondary wide file-button diary-photo">📷 再加入一張照片（可略過）<input type="file" name="photo" accept="image/jpeg,image/png,image/webp" data-file-label></label>'+
 '<p class="smallprint">原照片不會被改動；移出日記的照片仍保留在相簿。</p><button class="button wide" type="submit">儲存修改</button></form>'+
 '<button type="button" class="button danger wide" data-action="diaryDelete" data-id="'+esc(d.id)+'">刪除這篇日記…</button><p class="smallprint">刪除日記不會刪除照片；附在這篇的照片會留在相簿。</p>');
}
if(action==='editHealth'){
 const h=meta.state.health_records.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!h)throw Error('健康紀錄不存在或不屬於目前毛孩');
 return modal('編輯健康紀錄','<form data-form="healthEdit"><input type="hidden" name="recordId" value="'+esc(h.id)+'">'+
 '<label class="field">紀錄類型</label><select class="input" name="kind">'+editOptions([['visit','就醫'],['weight','體重'],['vaccine','疫苗'],['test','檢查'],['other','其他']],h.kind)+'</select>'+
 field('日期','occurred_on','date','value="'+esc(h.occurred_on)+'" required')+
 field('體重 kg（可略過）','weight_kg','number','min="0.01" max="499.99" step="0.01" value="'+esc(h.weight_kg||'')+'"')+
 '<label class="field">紀錄內容</label><textarea class="input" name="note" maxlength="5000">'+esc(h.note)+'</textarea>'+
 visitFields(h)+'<button class="button wide" type="submit">儲存修改</button></form>'+recordDeleteButton('health_records',h.id,true));
}
if(action==='editMedication'){
 const m=meta.state.medications.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!m)throw Error('用藥備忘不存在或不屬於目前毛孩');
 return modal('編輯用藥',medForm(m));
}
if(action==='editFund'){
 const t=meta.state.fund_transactions.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!t)throw Error('基金紀錄不屬於目前毛孩');
 const fractional=Number(t.amount_minor)%100!==0;
 return modal('編輯基金紀錄','<form data-form="fundEdit"><input type="hidden" name="recordId" value="'+esc(t.id)+'">'+
 '<label class="field">交易類型</label><select name="kind" class="input">'+editOptions([['deposit','存入'],['expense','支出']],t.kind)+'</select>'+
 field('金額 NT$','amount','number','min="'+(fractional?'0.01':'1')+'" max="999999999" step="'+(fractional?'0.01':'1')+'" inputmode="'+(fractional?'decimal':'numeric')+'" enterkeyhint="done" data-native-keypad="1" required value="'+esc(Number(t.amount_minor)/100)+'"')+
 (t.kind==='expense'?fundCatChips(fundParts(t).cat):'')+field('備註（可略過）','note','text','maxlength="250" value="'+esc(fundParts(t).note)+'"')+
 field('日期','occurred_on','date','required value="'+esc(t.occurred_on)+'"')+
 '<button class="button wide" type="submit">儲存修改</button></form>'+recordDeleteButton('fund_transactions',t.id,true));
}
if(action==='addDiary')return modal('新增生活日記',`<form data-form="diary">${field('日期','occurred_on','date',`value="${localDate()}" required`)}<label class="field">今天的心情</label><select class="input" name="mood"><option value="happy">🥰 開心</option><option value="calm">🌿 平靜</option><option value="playful">🎾 活潑</option><option value="tired">😴 疲累</option><option value="other">💛 其他</option></select><label class="field">今天發生的故事（可略過）</label><textarea class="input" maxlength="5000" name="note" placeholder="今天和毛孩做了什麼？"></textarea><label class="button secondary wide file-button diary-photo">📷 加入照片（可略過）<input type="file" name="photo" accept="image/jpeg,image/png,image/webp" data-file-label></label><button class="button wide" type="submit">保存日記</button><p class="smallprint">照片只有你看得到。</p></form>`);
if(action==='addHealth')return modal('新增健康紀錄',`<form data-form="health"><label class="field">紀錄類型</label><select class="input" name="kind"><option value="visit">就醫</option><option value="weight">體重</option><option value="vaccine">疫苗</option><option value="test">檢查</option><option value="other">其他</option></select>${field('日期','occurred_on','date',`value="${localDate()}" required`)}${field('體重 kg（可略過）','weight_kg','number','min="0.01" max="499.99" step="0.01"')}<label class="field">紀錄內容（可略過）</label><textarea class="input" name="note" maxlength="5000" placeholder="實際看診情況、檢查項目、獸醫說明……"></textarea>${visitFields(null)}<button class="button wide">保存健康紀錄</button></form>`);
if(action==='addMedication')return modal('新增用藥',medForm(null));
if(action==='fundDeposit'||action==='fundExpense')return modal(action==='fundDeposit'?'存入基金':'基金支出',`<form data-form="fund"><input type="hidden" name="kind" value="${action==='fundDeposit'?'deposit':'expense'}">${field('金額 NT$','amount','number','min="1" max="999999999" step="1" inputmode="numeric" enterkeyhint="done" data-native-keypad="1" required')}${action==='fundExpense'?fundCatChips('醫療'):''}${field('備註（可略過）','note','text','maxlength="250" placeholder="'+(action==='fundExpense'?'例如：回診、飼料':'例如：每月存入')+'"')}${field('日期','occurred_on','date',`value="${localDate()}" required`)}<button class="button wide">保存基金紀錄</button></form>`);
if(action==='fundGoal')return modal('儲蓄目標',`<form data-form="goal">${field('醫療預備金目標 NT$','goal','number',`min="0" max="999999999" step="1" inputmode="numeric" enterkeyhint="done" data-native-keypad="1" value="${Math.round(Number(p.fund_target_minor||0)/100)}" required`)}<button class="button wide">更新目標</button></form>`);
if(action==='account')return modal('帳號與資料安全',`${meta.mode==='cloud'?`<h3 class="settings-group" data-settings-group>登入與帳號</h3><div class="card-note">☁️ 已登入 ${esc(meta.user?.email||'雲端帳號')}。資料會儲存在你的 Supabase 專案中；這不是已由開發團隊營運的正式雲端服務。</div><button class="button secondary wide" data-action="syncNow">立即重新讀取雲端紀錄</button><button class="button outline wide" data-action="family" data-id="${esc(currentPet()?.id||'')}">👨‍👩‍👧 ${esc(uiCopy('家人共享（目前毛孩）','Family sharing (current pet)'))}</button>${googleLinkEnabled?`<button class="button outline wide" data-action="googleLinkConfirm">綁定 Google 帳號至目前的雲端帳號</button>`:`<p class="smallprint">其他登入方式的綁定尚未開通；不同 Email 或 Apple 隱藏信箱不可自動視為同一個帳號。</p>`}<button class="button outline wide" data-action="pushSettings">🔔 背景通知（App 關閉也提醒）</button><button class="button secondary wide" data-action="diagnostics">執行雲端連線診斷</button><button class="button danger wide" data-action="logout">登出雲端帳號</button><button class="button danger wide" data-action="deleteAccountStart">刪除雲端帳號…</button><h3 class="settings-group" data-settings-group>資料備份與匯出</h3><button class="button outline wide" data-action="export">匯出文字紀錄 JSON</button><button class="button outline wide" data-action="csvExport">匯出目前毛孩 CSV（可選類別）</button><button class="button secondary wide" data-action="exportFull">備份全部資料（含照片）</button>`:`${meta.guestError?'<div class="card-note"><strong>⚠️ 本機資料讀取異常</strong>。為保護原本的紀錄，App 已暫停本機寫入及一般備份。請勿清除瀏覽器資料。<button class="button outline wide" data-action="rescueGuest">下載原始資料以供救援</button></div>':''}<h3 class="settings-group" data-settings-group>資料備份與匯出</h3><div class="login-note">你正在本機試用。登入雲端前請先匯出備份，本機紀錄不會自動轉移到雲端。</div><button class="button outline wide" data-action="export">匯出本機文字紀錄 JSON</button><button class="button outline wide" data-action="csvExport">匯出目前毛孩 CSV（可選類別）</button><button class="button secondary wide" data-action="exportFull">備份全部資料（含照片）</button><button class="button outline wide" data-action="verifyBackup">🔍 檢查已下載 ZIP（不改動資料）</button><button class="button outline wide" data-action="restoreGuest">從備份檔還原（只限空白本機）</button><button class="button outline wide" data-action="storageCheck">🧹 本機空間檢查（不改動資料）</button><button class="button danger wide" data-action="eraseGuest">🗑️ 刪除這台裝置上的全部資料</button><h3 class="settings-group" data-settings-group>登入與帳號</h3>${googleLoginEnabled?`<div class="card-note"><strong>Google 帳號登入</strong>｜免收驗證信，可在原本的 PawDays App 完成驗證，不自動合併本機紀錄。</div><button class="button wide" data-action="googleSignin">使用 Google 帳號登入／註冊</button>`:`<div class="card-note">Google 登入準備中：需要 Google Cloud 網頁用戶端 ID，以及 Supabase 啟用 Google Provider。目前尚不能按下登入。</div>`}${configured?emailOtpEnabled?`<div class="card-note">✉️ 使用 Email 六位數驗證碼，不需要在 Gmail 點擊登入連結。請在同一個 PawDays App 輸入收到的六位數字。</div><form data-form="login">${field('Email','email','email','required autocomplete="email" placeholder="name@example.com"')}<button class="button wide">寄送六位數驗證碼</button></form><div class="line"></div>${emailCodeForm(meta.pendingOtpEmail)}<p class="smallprint">驗證碼只會送至你的 Email，通常只能使用一次。請勿把驗證碼傳給其他人；本機毛孩紀錄不會自動搬入雲端。</p>`:`<div class="card-note"><strong>六位數驗證碼登入尚未開通。</strong>目前 Supabase 免費專案使用預設寄信服務，無法修改登入信成驗證碼。需要先啟用自訂 SMTP 並設定六位數 OTP 郵件範本；完成前不會誤稱已寄出驗證碼。</div><details><summary>開發備援：使用舊式登入連結（不建議 iPhone）</summary><form data-form="login">${field('Email','email','email','required autocomplete="email" placeholder="name@example.com"')}<button class="button outline wide">寄送舊式登入連結</button></form><button class="button outline wide" data-action="verifyMagicHelp">在此 App 驗證登入連結（開發備援）</button><p class="smallprint">舊式連結預覽可能消耗一次性憑證。請勿反覆嘗試，避免寄信限制。</p></details>`:`<div class="card-note">🔒 尚未設定 Supabase。請先閱讀 README，建立自己的 Supabase 專案並填入 config.js 的公開金鑰。現在可以繼續免費本機試用。</div>`}`}<h3 class="settings-group" data-settings-group>離線與安裝</h3><button class="button secondary wide" data-action="offlineCheck">📴 檢查並準備離線使用</button><button class="button outline wide" data-action="installHelp">📲 如何在 iPhone 加入主畫面</button><h3 class="settings-group" data-settings-group>方案說明</h3><button class="button secondary wide" data-action="premium">查看免費／終身版規劃</button><p class="smallprint" data-app-version>${esc(uiCopy('版本 ','Version ')+appVersion())}</p>`);
if(action==='installHelp')return modal('在 iPhone 加入主畫面',
 '<div class="card-note"><strong>這是 PawDays 測試版 Web App，還不是 App Store 的原生 App。</strong>加入主畫面可以像 App 一樣開啟，但仍依賴瀏覽器及網路服務，沒有保證離線運作。</div>'+
 '<div class="entry"><strong>① 用 Safari 開啟 PawDays 網址</strong></div>'+
 '<div class="entry"><strong>② 點 Safari 的分享按鈕</strong></div>'+
 '<div class="entry"><strong>③ 選「加入主畫面」，確認以 Web App 開啟，再點「新增」</strong></div>'+
 '<p class="smallprint"><strong>重要：</strong>Safari、Brave 與主畫面 Web App 的本機資料可能彼此隔離，換瀏覽器或安裝捷徑不代表資料會搬過去。請先在原本有毛孩資料的頁面做完整備份並確認已存入 iPhone「檔案」。</p>'+
 '<p class="smallprint">首次連線開啟後，公開 App 畫面會儲存在手機快取；部分裝置可在斷網時開啟本機試用，但瀏覽器可能清除快取，無法保證永遠離線可用。<strong>雲端紀錄不會在離線時自動同步</strong>。目前測試網址也不能保證長期不變；正式 App 上架時會另行提供安裝方式。</p>');
if(action==='premium')return modal('會員方案｜規劃中',`<p class="caption">目前只展示產品商業模式，沒有付款按鈕、購買驗證或付費功能解鎖。</p><div class="pricing-row"><small>自由試用 · 永久免費方案規劃</small><br><strong>NT$0</strong><p>核心健康、日記、基金與散步記錄</p></div><div class="pricing-row"><small>創始會員 · 一次買斷測試價</small><br><strong>NT$490</strong><p>規劃：進階統計、多寵管理、回憶匯出</p></div><p class="smallprint">NT$1,980 尚未成為真實成交原價，不能以虛構折扣促銷。終身版不承諾無限雲端容量；需等 Apple 正式內購驗證後才開放。</p>`);
if(action==='viewPhoto')return;
}
function enterCloudUser(user){
 if(meta.mode==='cloud'&&meta.user?.id===user.id)return false;
 // A photo viewer or ZIP link may still contain the previous account's private
 // signed URL. Close it before switching accounts (including guest -> cloud).
 close();
 meta.cloudReadSeq++;meta.photoReadSeq++;meta.photoLinksExpiresAt=0;
 // Never display guest data or a previous account's private records while cloud data loads.
 for(const url of Object.values(meta.photoUrls))if(url?.startsWith('blob:'))URL.revokeObjectURL(url);
 meta.state=fresh();meta.currentPet=null;meta.photoUrls={};meta.sharing=null;meta.inviteLink=null;
 meta.memoryDate=null;meta.memoryMonth=null;meta.quickWeightUndo=null;meta.observationUndo=null;meta.observationSchema=null;meta.profileSchema=false;meta.observationKindFilter=null;meta.observationLimit=20;meta.activeWalk=null;meta.walkSeconds=0;meta.walkScope=null;meta.walkSaveAttempt=null;meta.tab='home';meta.schemaV25=null;meta.frequencySchema=null;meta.obsPhotoSchema=null;meta.activityType=null;meta.avatarSeq++;meta.avatarLinksExpiresAt=0;
 meta.mode='cloud';meta.user=user;meta.cloudStatus='loading';meta.cloudError='';
 render();return true;
}
function returnToGuest(){
 // Sign-out also happens asynchronously in another tab or after session
 // expiry; it must invalidate private viewers and in-flight network reads.
 close();meta.cloudReadSeq++;meta.photoReadSeq++;meta.photoLinksExpiresAt=0;
 for(const url of Object.values(meta.photoUrls))if(url?.startsWith('blob:'))URL.revokeObjectURL(url);
 meta.state=fresh();meta.currentPet=null;meta.photoUrls={};meta.sharing=null;meta.inviteLink=null;
 meta.memoryDate=null;meta.memoryMonth=null;meta.quickWeightUndo=null;meta.observationUndo=null;meta.observationSchema=null;meta.profileSchema=false;meta.observationKindFilter=null;meta.observationLimit=20;meta.activeWalk=null;meta.walkSeconds=0;meta.walkScope=null;meta.walkSaveAttempt=null;meta.tab='home';meta.schemaV25=null;meta.frequencySchema=null;meta.obsPhotoSchema=null;meta.activityType=null;meta.avatarSeq++;meta.avatarLinksExpiresAt=0;
 meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudError='';
 loadGuest();render();loadLocalAvatars();
}
async function getClient(){if(meta.client)return meta.client;if(!configured)throw Error('請先在 config.js 設定 Supabase 公開專案資訊');const module=await import('https://esm.sh/@supabase/supabase-js@2.118.0');meta.client=module.createClient(config.supabaseUrl,config.supabasePublishableKey,{auth:{persistSession:true,detectSessionInUrl:true}});meta.client.auth.onAuthStateChange((event,session)=>{if(session?.user){if(enterCloudUser(session.user))setTimeout(()=>loadCloud().catch(error=>toast('雲端讀取失敗：'+error.message)),0)}else if(event==='SIGNED_OUT'&&meta.mode==='cloud')returnToGuest()});return meta.client}
async function initializeCloud(){if(!configured)return;try{const c=await getClient();const {data,error}=await c.auth.getSession();if(error)throw error;if(data.session?.user&&enterCloudUser(data.session.user))await loadCloud()}catch(e){toast('雲端尚未連線，本機試用可繼續：'+e.message)}}
async function readCloudTable(client,table){
 const rows=[],batch=500,max=10000;
 for(let offset=0;offset<=max;offset+=batch){
  const response=await client.from(table).select('*').order('id',{ascending:true}).range(offset,offset+batch-1);
  if(response.error)throw Error(table+'：'+response.error.message);
  const page=response.data||[];
  rows.push(...page);
  if(rows.length>max)throw Error(table+' 紀錄量超出目前安全讀取上限，已停止同步以避免備份缺漏');
  if(page.length<batch)return rows;
 }
 throw Error(table+' 分頁讀取未正常結束');
}

// v29 封存長期庫（record_archive）只存在雲端。完整 ZIP 必須一起帶走，否則已封存紀錄會從備份消失。
// 表不存在＝尚未安裝（正式庫未套用 v29），明確標示；其他錯誤一律停止備份，不產生缺漏的 ZIP。
const ARCHIVE_SOURCES=['medication_logs','health_records'];
function validateArchiveRow(row,petIds){
 const ok=row&&typeof row==='object'&&!Array.isArray(row)&&ARCHIVE_SOURCES.includes(row.source_table)
  &&typeof row.id==='string'&&/^[a-zA-Z0-9_-]{1,128}$/.test(row.id)&&petIds.has(row.pet_id)
  &&typeof row.record_on==='string'&&validDate(row.record_on)
  &&row.row_data&&typeof row.row_data==='object'&&!Array.isArray(row.row_data)
  &&row.row_data.id===row.id&&row.row_data.pet_id===row.pet_id&&row.row_data.owner_id===row.owner_id
  &&(row.restored_at==null||typeof row.restored_at==='string')&&(row.purge_after==null||typeof row.purge_after==='string')
  &&!(row.restored_at!=null&&row.purge_after!=null);
 if(!ok)throw Error('封存區資料格式不正確，已停止備份');
 return row;
}
async function readArchiveForBackup(client,petIds){
 const rows=[],batch=500,max=10000;
 for(let offset=0;offset<=max;offset+=batch){
  const r=await client.from('record_archive').select('*').order('source_table',{ascending:true}).order('id',{ascending:true}).range(offset,offset+batch-1);
  if(r.error){
   if(offset===0&&['42P01','PGRST205'].includes(r.error.code))return {status:'not_installed',rows:[]};
   throw Error('封存區讀取失敗，已停止備份以免漏掉封存紀錄：'+r.error.message);
  }
  const page=r.data||[];rows.push(...page.map(row=>validateArchiveRow(row,petIds)));
  if(rows.length>max)throw Error('封存紀錄超出目前單次備份上限，已停止備份以避免缺漏');
  if(page.length<batch)return {status:'included',rows};
 }
 throw Error('封存區分頁讀取未正常結束');
}

// 一致備份快照（待核准 supabase/patches/v40-backup-snapshot-approval-required.sql）。
// 回傳 null＝伺服器尚未提供此函式；其他錯誤一律停止備份。
const SNAPSHOT_ERRORS={SNAPSHOT_LOGIN_REQUIRED:'請先登入再備份',SNAPSHOT_PET_DENIED:'找不到這隻毛孩，或你沒有權限',SNAPSHOT_TABLE_TOO_LARGE:'有一類紀錄超過單次備份上限，請先匯出純文字 JSON',SNAPSHOT_ARCHIVE_TOO_LARGE:'封存紀錄超過單次備份上限',SNAPSHOT_TOO_LARGE:'文字紀錄超過單次 ZIP 的 2 MB 上限，請先匯出純文字 JSON',SNAPSHOT_INCONSISTENT:'資料正在變動，請稍後再試'};
async function readBackupSnapshot(client,ownerId){
 if(typeof client.rpc!=='function')return null;
 const r=await client.rpc('pawdays_backup_snapshot',{p_pet_id:null});
 if(r.error){
  if(['PGRST202','42883'].includes(r.error.code))return null;
  const key=Object.keys(SNAPSHOT_ERRORS).find(k=>String(r.error.message||'').includes(k));
  throw Error(key?SNAPSHOT_ERRORS[key]:'雲端備份快照讀取失敗，已停止備份：'+(r.error.message||''));
 }
 const d=r.data;
 if(!d||d.format!=='pawdays-backup-snapshot'||d.version!==1||d.owner_id!==ownerId||!d.tables||typeof d.tables!=='object'||!d.archive||!Array.isArray(d.archive.rows)||!['included','not_installed'].includes(d.archive.status))throw Error('雲端備份快照格式不正確，已停止備份');
 const tables=fresh();
 for(const t of TABLES){
  const rows=d.tables[t]??[];
  if(!Array.isArray(rows)||rows.length>10000||rows.some(row=>!row||typeof row!=='object'||typeof row.id!=='string'||row.owner_id!==ownerId))throw Error('雲端備份快照資料不正確，已停止備份');
  tables[t]=rows.map(row=>({...row}));
 }
 const petIds=new Set(tables.pets.map(p=>p.id));
 return {tables,archive:{status:d.archive.status,rows:d.archive.rows.map(row=>validateArchiveRow(row,petIds))},takenAt:d.taken_at};
}
async function retentionEverEnabled(client){
 const r=await client.from('completed_record_retention').select('pet_id').eq('enabled',true).limit(1);
 if(r.error){if(['42P01','PGRST205'].includes(r.error.code))return false;throw Error('保留設定讀取失敗，已停止備份')}
 return (r.data||[]).length>0;
}

async function refreshGalleryPhotos(){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready'||meta.tab!=='gallery')return;
 if(Date.now()<meta.photoLinksExpiresAt&&galleryVisible().every(m=>Boolean(meta.photoUrls[m.id])))return;
 const userId=meta.user?.id,petId=currentPet()?.id,seq=++meta.photoReadSeq;
 if(!userId||!petId)return;
 const assets=galleryVisible();
 if(!assets.length){meta.photoLinksExpiresAt=Date.now()+480000;return}
 const c=await getClient(),urls={},failures=[];
 let cursor=0;
 async function worker(){
  while(cursor<assets.length){
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   const asset=assets[cursor++];
   const {data,error}=await c.storage.from(BUCKET).createSignedUrl(asset.object_path,600);
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   if(error||!data?.signedUrl)failures.push(asset.id);
   else urls[asset.id]=data.signedUrl;
  }
 }
 await Promise.all(Array.from({length:Math.min(4,assets.length)},()=>worker()));
 if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
 if(failures.length){meta.photoLinksExpiresAt=0;toast('有 '+failures.length+' 張照片未成功載入，可重新開啟相簿重試')}
 else meta.photoLinksExpiresAt=Date.now()+480000;
 meta.photoUrls={...meta.photoUrls,...urls};render();
}

async function readObservationCloud(client,required=false){
 const rows=[],batch=500;
 for(let offset=0;offset<=10000;offset+=batch){
  const result=await client.from('health_observations').select(OBS_COLUMNS.join(',')).order('id',{ascending:true}).range(offset,offset+batch-1);
  // Only a positively identified missing table means "not installed". Permission,
  // timeout and partial-schema failures must block sync/backup instead of losing data.
  if(result.error){if(!required&&offset===0&&['42P01','PGRST205'].includes(result.error.code))return {available:false,rows:[]};throw Error('日常觀察讀取失敗，請重新讀取雲端')}
  const page=result.data||[];page.forEach(validateObservation);rows.push(...page);
  if(rows.length>10000)throw Error('日常觀察超出安全讀取上限，已停止以避免備份缺漏');
  if(page.length<batch)return {available:true,rows};
 }
 throw Error('日常觀察讀取不完整');
}
async function readRoutineCloud(client,required=false){
 const result=await client.from('care_routines').select('*').order('id',{ascending:true}).range(0,999);
 // Only a positively missing table means "not installed"; other errors block sync instead of hiding data.
 if(result.error){if(!required&&['42P01','PGRST205'].includes(result.error.code))return {available:false,rows:[]};throw Error('例行照護讀取失敗，請重新讀取雲端')}
 const rows=result.data||[];if(rows.length>=1000)throw Error('例行照護超出安全讀取上限');
 rows.forEach(r=>validateRoutine({...r,reminder_time:String(r.reminder_time||'').slice(0,5)}));
 return {available:true,rows:rows.map(r=>({...r,reminder_time:String(r.reminder_time).slice(0,5)}))};
}
// ---- PD-13 家人共享（v28）：主照顧者逐項開放權限、移除家人、移交主照顧者 ----
const SHARE_AREAS=[['can_diary','diary','寫日記（含照片）','Diary & photos'],['can_observe','observe','健康觀察','Health observations'],['can_dose','dose','吃藥打勾','Medicine ticks'],['can_health','health','體重與健康紀錄','Weight & health records'],['can_activity','activity','散步與活動','Walks & activity']];
const SHARE_TABLE_AREA={diary_entries:'diary',media_assets:'diary',health_observations:'observe',medication_logs:'dose',health_records:'health',walk_sessions:'activity'};
const SHARE_MAX=15,JOIN_KEY='pawdays-join',INVITE_DAYS=7;
function shareAreaLabel(area){const a=SHARE_AREAS.find(x=>x[1]===area);return a?uiCopy(a[2],a[3]):area}
// 只有讀到家人共享資料後，才把別人的毛孩視為共享；沒有 v28 時資料庫只會回傳自己的毛孩
function isSharedPet(pet){return meta.mode==='cloud'&&meta.sharing?.available===true&&!!pet&&!!meta.user&&!!pet.owner_id&&pet.owner_id!==meta.user.id}
function petOwnerOf(petId){return meta.state.pets.find(p=>p.id===petId)?.owner_id||meta.user?.id}
function petMembers(petId){return (meta.sharing?.rows||[]).filter(m=>m.pet_id===petId)}
function myMembership(petId){return petMembers(petId).find(m=>m.member_id===meta.user?.id)||null}
function sharedCan(petId,area){const pet=meta.state.pets.find(p=>p.id===petId);if(!isSharedPet(pet))return true;const m=myMembership(petId),a=SHARE_AREAS.find(x=>x[1]===area);return !!(m&&a&&m[a[0]]===true)}
function sharedAreas(petId){return SHARE_AREAS.filter(a=>sharedCan(petId,a[1])).map(a=>a[1])}
// 共享毛孩的寫入檢查：只有對應權限打開才可新增，只能改自己記的；其他資料只有主照顧者能改
function sharedGuard(table,mode,petId,row){
 const pet=meta.state.pets.find(p=>p.id===petId);if(!isSharedPet(pet))return null;
 const area=SHARE_TABLE_AREA[table];
 if(!area)throw Error(uiCopy('這項資料只有主照顧者可以修改','Only the primary caregiver can change this'));
 if(!sharedCan(pet.id,area))throw Error(uiCopy('主照顧者尚未開放「'+shareAreaLabel(area)+'」權限給你','The primary caregiver has not turned on “'+shareAreaLabel(area)+'” for you'));
 if(mode!=='insert'&&row?.recorded_by!==meta.user.id)throw Error(uiCopy('家人只能修改或刪除自己記錄的紀錄','Family members can only change entries they recorded'));
 return pet}
function sharedScope(table,mode,values,matchId){
 if(meta.mode!=='cloud'||!meta.user)return values;
 const row=mode==='insert'?null:meta.state[table]?.find(x=>x.id===matchId);
 const petId=table==='pets'?(row?.id||null):(values?.pet_id||row?.pet_id);
 const pet=sharedGuard(table,mode,petId,row);if(!pet||mode==='delete')return values;
 const out={...values};if(mode==='insert'||Object.hasOwn(out,'owner_id'))out.owner_id=pet.owner_id;
 if(mode==='insert')out.recorded_by=meta.user.id;else delete out.recorded_by;return out}
function recorderName(row){
 if(meta.mode!=='cloud'||!row?.recorded_by)return '';const pet=meta.state.pets.find(p=>p.id===row.pet_id);if(!pet)return '';
 const members=petMembers(pet.id);if(!isSharedPet(pet)&&!members.length)return '';
 if(row.recorded_by===meta.user?.id)return uiCopy('我','Me');if(row.recorded_by===pet.owner_id)return uiCopy('主照顧者','Primary caregiver');
 return members.find(x=>x.member_id===row.recorded_by)?.display_name||uiCopy('家人','Family member')}
// 備份只包含自己擁有的毛孩；共享給我的毛孩由主照顧者備份
function ownedSnapshot(tables,ownerId){if(meta.mode!=='cloud'||!ownerId)return tables;const own=new Set((tables.pets||[]).filter(p=>!p.owner_id||p.owner_id===ownerId).map(p=>p.id));const out={};for(const [t,rows] of Object.entries(tables))out[t]=!Array.isArray(rows)?rows:t==='pets'?rows.filter(p=>own.has(p.id)):rows.filter(r=>!r||!('pet_id' in r)||own.has(r.pet_id));return out}
function recorderSuffix(row){const n=recorderName(row);return n?' · '+uiCopy('記錄：','by ')+n:''}
function sharedPetNote(pet){
 if(!isSharedPet(pet))return '';const areas=sharedAreas(pet.id);
 return '<p class="card-note shared-pet-note" data-shared-pet>👨‍👩‍👧 '+esc(uiCopy('家人共享的毛孩。你可以','Shared with you. You can')+' '+(areas.length?areas.map(shareAreaLabel).join(uiCopy('、',', ')):uiCopy('查看紀錄（主照顧者尚未開放新增）','view records (no write access yet)')))+'</p>'}
async function readSharingCloud(c){
 try{const r=await c.from('pet_members').select('pet_id,owner_id,member_id,display_name,can_diary,can_observe,can_dose,can_health,can_activity,created_at').order('created_at',{ascending:true});
  if(r?.error||!Array.isArray(r?.data))return {available:false,rows:[]};return {available:true,rows:r.data}}catch{return {available:false,rows:[]}}}
function randomInviteCode(){const abc='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789',out=[],buf=new Uint8Array(64);crypto.getRandomValues(buf);for(const b of buf){if(b<abc.length*4)out.push(abc[b%abc.length]);if(out.length===28)break}if(out.length<28)return randomInviteCode();return out.join('')}
async function sha256Hex(text){const d=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));return [...new Uint8Array(d)].map(b=>b.toString(16).padStart(2,'0')).join('')}
function captureJoinCode(){try{const m=/^#join=([A-Za-z0-9]{24,64})$/.exec(location.hash||'');if(!m)return;sessionStorage.setItem(JOIN_KEY,m[1]);history.replaceState(null,'',location.pathname+location.search)}catch{}}
function pendingJoinCode(){try{const c=sessionStorage.getItem(JOIN_KEY);return /^[A-Za-z0-9]{24,64}$/.test(c||'')?c:null}catch{return null}}
function clearJoinCode(){try{sessionStorage.removeItem(JOIN_KEY)}catch{}}
function sharingContext(){if(meta.mode!=='cloud'||!meta.user)throw Error(uiCopy('家人共享需要登入雲端帳號','Family sharing needs a cloud account'));if(meta.cloudStatus!=='ready'||navigator.onLine===false)throw Error(uiCopy('請連線並重新讀取雲端紀錄後再試','Go online and refresh first'));if(!meta.sharing?.available)throw Error(uiCopy('目前讀不到家人共享資料，請重新讀取雲端紀錄後再試','Family sharing data could not be read; refresh and try again'));return {user:meta.user.id}}
function sharingAlive(ctx){return meta.mode==='cloud'&&meta.user?.id===ctx.user}
function familySheet(petId){
 const p=meta.state.pets.find(x=>x.id===petId)||currentPet();if(!p)throw Error('請先建立毛孩');
 const title=uiCopy('家人共享','Family sharing')+'：'+p.name;
 if(meta.mode!=='cloud')return modal(title,'<div class="card-note">'+esc(uiCopy('家人共享需要登入雲端帳號。本機試用的資料只存在這台裝置，無法分享給家人。','Family sharing needs a cloud account. Trial data stays on this device only.'))+'</div>');
 if(!meta.sharing?.available)return modal(title,'<div class="card-note" data-family-unavailable>'+esc(uiCopy('目前讀不到家人共享資料。請到「帳號與資料安全」按「立即重新讀取雲端紀錄」後再試。','Family sharing data could not be read. Refresh cloud records and try again.'))+'</div>');
 const members=petMembers(p.id);
 if(isSharedPet(p)){const me=myMembership(p.id);
  return modal(title,'<div class="card-note">'+esc(uiCopy('這隻毛孩由主照顧者管理。你可以查看全部紀錄與照片。','The primary caregiver manages this pet. You can view every record and photo.'))+'</div><h3 class="settings-group">'+esc(uiCopy('主照顧者開放給你的權限','What you can add'))+'</h3><ul class="family-perms-view" data-family-mine>'+SHARE_AREAS.map(a=>'<li>'+(me?.[a[0]]?'✅ ':'— ')+esc(uiCopy(a[2],a[3]))+'</li>').join('')+'</ul><p class="smallprint">'+esc(uiCopy('你只能修改或刪除自己記錄的紀錄。毛孩資料、藥品清單、例行照護和基金只有主照顧者能改。','You can only change entries you recorded.'))+'</p><button class="button danger wide" data-action="familyLeave" data-id="'+esc(p.id)+'">'+esc(uiCopy('退出這隻毛孩的家人共享','Leave this shared pet'))+'</button>')}
 const rows=members.map(m=>'<form class="family-member" data-form="familyPerms" data-member="'+esc(m.member_id)+'"><input type="hidden" name="pet_id" value="'+esc(p.id)+'"><input type="hidden" name="member_id" value="'+esc(m.member_id)+'">'+field(uiCopy('稱呼','Name'),'display_name','text','maxlength="40" value="'+esc(m.display_name||'')+'" placeholder="'+esc(uiCopy('例如：媽媽','e.g. Mum'))+'"')+'<div class="family-toggles">'+SHARE_AREAS.map(a=>'<label class="retention-check"><input type="checkbox" name="'+a[0]+'" value="1"'+(m[a[0]]?' checked':'')+'><span>'+esc(uiCopy(a[2],a[3]))+'</span></label>').join('')+'</div><button class="button secondary wide" type="submit">'+esc(uiCopy('儲存權限','Save permissions'))+'</button><button type="button" class="button outline wide" data-action="familyTransferAsk" data-id="'+esc(p.id)+'" data-slot="'+esc(m.member_id)+'">'+esc(uiCopy('把主照顧者移交給這位家人','Hand over to this member'))+'</button><button type="button" class="button danger wide" data-action="familyRemove" data-id="'+esc(p.id)+'" data-slot="'+esc(m.member_id)+'">'+esc(uiCopy('移除這位家人','Remove this member'))+'</button></form>').join('<div class="line"></div>');
 return modal(title,'<div class="card-note">'+esc(uiCopy('你是主照顧者。家人加入後預設只能看；下面逐項開放可以新增的內容。家人只能修改自己記的紀錄，毛孩資料、藥品清單、例行照護和基金只有你能改。','You are the primary caregiver. New family members can only view until you turn areas on.'))+'</div>'+
  (members.length<SHARE_MAX?'<button class="button wide" data-action="familyInvite" data-id="'+esc(p.id)+'">'+esc(uiCopy('＋ 邀請家人','+ Invite family'))+'</button>':'<p class="smallprint">'+esc(uiCopy('每隻毛孩最多 15 位家人。','Up to 15 family members per pet.'))+'</p>')+
  '<h3 class="settings-group">'+esc(uiCopy('家人','Family'))+'（'+members.length+'/'+SHARE_MAX+'）</h3>'+(rows||'<p class="smallprint" data-family-empty>'+esc(uiCopy('還沒有家人加入。','No family members yet.'))+'</p>'))}
async function refreshSharing(){const c=await getClient();const s=await readSharingCloud(c);if(meta.mode==='cloud')meta.sharing=s;return s}
async function familyInvite(petId){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===petId);if(!p||isSharedPet(p))throw Error(uiCopy('只有主照顧者可以邀請家人','Only the primary caregiver can invite'));
 if(petMembers(p.id).length>=SHARE_MAX)throw Error(uiCopy('每隻毛孩最多 15 位家人','Up to 15 family members'));
 const code=randomInviteCode(),hash=await sha256Hex(code),expires=new Date(Date.now()+INVITE_DAYS*864e5-6e4).toISOString();
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換，未建立邀請');
 const {error}=await c.from('pet_invites').insert({pet_id:p.id,code_hash:hash,expires_at:expires});if(error)throw Error(uiCopy('邀請建立失敗，請稍後再試','Could not create the invite'));
 if(!sharingAlive(ctx))return;
 const link=location.origin+location.pathname+'#join='+code;meta.inviteLink=link;
 return modal(uiCopy('邀請家人','Invite family')+'：'+p.name,'<div class="card-note">'+esc(uiCopy('把這個連結傳給家人（例如用 LINE）。7 天內有效，只能使用一次。家人要先登入 PawDays 雲端帳號，再打開連結。','Send this link to a family member. Valid for 7 days, one use only.'))+'</div><input class="input" readonly data-invite-link value="'+esc(link)+'" aria-label="'+esc(uiCopy('邀請連結','Invite link'))+'"><button class="button wide" data-action="familyInviteCopy">'+esc(uiCopy('複製連結','Copy link'))+'</button>'+(navigator.share?'<button class="button secondary wide" data-action="familyInviteShare">'+esc(uiCopy('分享…','Share…'))+'</button>':'')+'<p class="smallprint">'+esc(uiCopy('連結就是鑰匙，請只傳給家人。加入後預設只能看，你可以再到「家人共享」開放權限。','Anyone with the link can join once; only send it to family.'))+'</p><button class="button outline wide" data-action="family" data-id="'+esc(p.id)+'">'+esc(uiCopy('回家人共享','Back'))+'</button>')}
async function familySavePerms(form,v){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===v.pet_id);if(!p||isSharedPet(p))throw Error(uiCopy('只有主照顧者可以修改權限','Only the primary caregiver can change permissions'));
 const m=petMembers(p.id).find(x=>x.member_id===v.member_id);if(!m)throw Error(uiCopy('找不到這位家人，可能已退出','Member not found'));
 const name=String(v.display_name||'').trim();if(name.length>40)throw Error('稱呼最多 40 字');
 const changes={display_name:name};for(const a of SHARE_AREAS)changes[a[0]]=v[a[0]]==='1';
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換，未儲存');
 const {data,error}=await c.from('pet_members').update(changes).eq('pet_id',p.id).eq('member_id',m.member_id).select().single();
 if(error||!data)throw Error(uiCopy('權限未儲存，請重新讀取後再試','Permissions were not saved'));
 if(!sharingAlive(ctx))return;Object.assign(m,data);familySheet(p.id);toast(uiCopy('已更新「'+(name||'家人')+'」的權限','Permissions updated'),'success')}
async function familyRemove(petId,memberId,button){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===petId),m=petMembers(petId).find(x=>x.member_id===memberId);
 if(!p||isSharedPet(p)||!m)throw Error(uiCopy('找不到這位家人','Member not found'));
 if(button&&button.dataset.confirm!=='1'){button.dataset.confirm='1';button.textContent=uiCopy('再按一次確認移除「'+(m.display_name||'家人')+'」','Tap again to remove');return}
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換');
 const {data,error}=await c.from('pet_members').delete().eq('pet_id',p.id).eq('member_id',m.member_id).select();
 if(error||!data?.length)throw Error(uiCopy('移除失敗，請重新讀取後再試','Could not remove'));
 if(!sharingAlive(ctx))return;meta.sharing.rows=meta.sharing.rows.filter(x=>!(x.pet_id===p.id&&x.member_id===m.member_id));familySheet(p.id);toast(uiCopy('已移除，對方立即看不到這隻毛孩；對方以前記的紀錄會保留','Removed. Their past entries are kept'),'success')}
function familyTransferAsk(petId,memberId){
 sharingContext();const p=meta.state.pets.find(x=>x.id===petId),m=petMembers(petId).find(x=>x.member_id===memberId);if(!p||isSharedPet(p)||!m)throw Error(uiCopy('找不到這位家人','Member not found'));
 const docs=typeof readDocs==='function'?readDocs().filter(d=>d.pet_id===p.id).length:0;
 return modal(uiCopy('移交主照顧者','Hand over'),'<div class="card-note" role="alert">'+esc(uiCopy('移交後，「'+p.name+'」的所有雲端紀錄、照片和封存資料都會改由「'+(m.display_name||'這位家人')+'」管理。你會自動變成家人並保留全部新增權限，但之後由對方決定是否調整或移除你。','After the hand-over the new primary caregiver manages every record. You stay as a family member with every area on.'))+'</div><ul class="smallprint"><li>'+esc(uiCopy('尚未使用的邀請連結會全部作廢。','Unused invite links stop working.'))+'</li><li>'+esc(uiCopy('自訂追蹤、文件和寵物群組存在這台裝置，不會移交。','Custom trackers, documents and pet groups on this device are not handed over.'))+(docs?' '+esc(uiCopy('（這隻毛孩有 '+docs+' 份本機文件）','('+docs+' local documents)')):'')+'</li><li>'+esc(uiCopy('建議先下載完整備份。','Download a full backup first.'))+'</li></ul><form data-form="familyTransfer"><input type="hidden" name="pet_id" value="'+esc(p.id)+'"><input type="hidden" name="member_id" value="'+esc(m.member_id)+'">'+field(uiCopy('請輸入毛孩名字「'+p.name+'」確認','Type the pet name “'+p.name+'” to confirm'),'confirm_name','text','maxlength="60" autocomplete="off" required')+'<button class="button danger wide" type="submit">'+esc(uiCopy('確認移交','Hand over'))+'</button><button type="button" class="button outline wide" data-action="family" data-id="'+esc(p.id)+'">'+esc(uiCopy('取消','Cancel'))+'</button></form>')}
async function familyTransfer(form,v){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===v.pet_id),m=petMembers(v.pet_id).find(x=>x.member_id===v.member_id);
 if(!p||isSharedPet(p)||!m)throw Error(uiCopy('找不到這位家人','Member not found'));
 if(String(v.confirm_name||'').trim()!==p.name)throw Error(uiCopy('毛孩名字不一致，未移交','Name does not match'));
 if(meta.activeWalk)throw Error(uiCopy('活動計時中，請先結束再移交','Finish the running timer first'));
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換，未移交');
 const {error}=await c.rpc('pawdays_transfer_pet',{target_pet:p.id,new_owner:m.member_id});
 if(error)throw Error(/document/i.test(error.message||'')?uiCopy('這隻毛孩有雲端文件，暫時無法移交','This pet has cloud documents and cannot be handed over yet'):uiCopy('移交失敗，資料沒有改變。請重新讀取後再試','Hand-over failed; nothing changed'));
 if(!sharingAlive(ctx))return;close();await loadCloud();toast(uiCopy('已移交給「'+(m.display_name||'家人')+'」，你現在是家人','Handed over; you are now a family member'),'success')}
async function familyLeave(petId,button){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===petId);if(!p||!isSharedPet(p))throw Error(uiCopy('找不到共享的毛孩','Shared pet not found'));
 if(button&&button.dataset.confirm!=='1'){button.dataset.confirm='1';button.textContent=uiCopy('再按一次確認退出「'+p.name+'」','Tap again to leave');return}
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換');
 const {data,error}=await c.from('pet_members').delete().eq('pet_id',p.id).eq('member_id',meta.user.id).select();
 if(error||!data?.length)throw Error(uiCopy('退出失敗，請稍後再試','Could not leave'));
 if(!sharingAlive(ctx))return;close();await loadCloud();toast(uiCopy('已退出，不會再看到「'+p.name+'」','You left '+p.name),'success')}
function familyJoinSheet(){const code=pendingJoinCode();if(!code)return;
 if(meta.mode!=='cloud')return modal(uiCopy('家人邀請','Family invite'),'<div class="card-note" data-join-needs-login>'+esc(uiCopy('你收到一個家人共享邀請。請先在「帳號與資料安全」登入雲端帳號，登入後會再詢問是否加入。','Sign in to a cloud account first; you will be asked again after signing in.'))+'</div><button class="button wide" data-action="account">'+esc(uiCopy('前往登入','Sign in'))+'</button><button class="button outline wide" data-action="familyJoinDismiss">'+esc(uiCopy('不加入','Ignore'))+'</button>');
 if(!meta.sharing?.available)return modal(uiCopy('家人邀請','Family invite'),'<div class="card-note">'+esc(uiCopy('目前讀不到家人共享資料，暫時無法加入。請重新讀取雲端紀錄後再打開邀請連結。','Family sharing data could not be read; refresh and open the invite link again.'))+'</div><button class="button outline wide" data-action="familyJoinDismiss">'+esc(uiCopy('關閉','Close'))+'</button>');
 return modal(uiCopy('加入家人共享','Join family sharing'),'<div class="card-note">'+esc(uiCopy('加入後你可以查看這隻毛孩的紀錄與照片。能新增哪些內容由主照顧者決定，預設只能看。','After joining you can view this pet. The primary caregiver decides what you can add.'))+'</div><form data-form="familyJoin">'+field(uiCopy('主照顧者看到的你的稱呼','Your name shown to the caregiver'),'display_name','text','maxlength="40" required placeholder="'+esc(uiCopy('例如：媽媽','e.g. Mum'))+'"')+'<button class="button wide" type="submit">'+esc(uiCopy('加入','Join'))+'</button><button type="button" class="button outline wide" data-action="familyJoinDismiss">'+esc(uiCopy('不加入','Ignore'))+'</button></form>')}
async function familyJoin(form,v){
 const ctx=sharingContext(),code=pendingJoinCode();if(!code)throw Error(uiCopy('找不到邀請，請重新打開邀請連結','Invite not found'));
 const name=String(v.display_name||'').trim();if(!name||name.length>40)throw Error('請填寫 1–40 字的稱呼');
 const c=await getClient();if(!sharingAlive(ctx))throw Error('帳號已切換，未加入');
 const {data,error}=await c.rpc('pawdays_accept_invite',{invite_code:code,member_name:name});
 if(error){if(/limit/i.test(error.message||''))throw Error(uiCopy('這隻毛孩的家人已滿 15 位','This pet already has 15 family members'));if(/own pet/i.test(error.message||'')){clearJoinCode();throw Error(uiCopy('這是你自己的毛孩，不需要加入','This is your own pet'))}clearJoinCode();throw Error(uiCopy('邀請已過期、已被使用或不正確，請請主照顧者重新邀請','The invite has expired or was already used'))}
 clearJoinCode();if(!sharingAlive(ctx))return;close();await loadCloud();if(typeof data==='string'&&meta.state.pets.some(p=>p.id===data)){meta.currentPet=data;render()}
 toast(uiCopy('已加入家人共享','Joined'),'success')}
async function loadCloud(){
 if(meta.mode!=='cloud')return;
 const requestUserId=meta.user?.id,requestSeq=++meta.cloudReadSeq;
 meta.cloudStatus='loading';meta.cloudError='';render();
 try{
  const c=await getClient();const data=fresh();
  for(const table of CORE_TABLES){
   if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
   data[table]=await readCloudTable(c,table)
  }
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  const observations=await readObservationCloud(c,meta.observationSchema===true||meta.state.health_observations.length>0);
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  data.health_observations=observations.rows;
  const routines=await readRoutineCloud(c,meta.routineSchema===true||(meta.state.care_routines||[]).length>0);
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  data.care_routines=routines.rows;
  const sharing=await readSharingCloud(c);
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  let profileSchema=false;try{profileSchema=!(await c.from('pets').select('profile_details').limit(1)).error}catch{}
  let obsPhotoSchema=false;try{obsPhotoSchema=!(await c.from('media_assets').select('observation_id').limit(1)).error}catch{}
  const schemaV25=await probeSchemaV25(c);const frequencyChecks=await Promise.all([c.from('medications').select('dose_pattern').limit(1),c.from('care_routines').select('repeat_times,completion_log').limit(1)]);const frequencySchema=frequencyChecks.every(r=>!r.error);
  if(frequencyChecks.some(r=>r.error&&!['42703','PGRST204','42P01','PGRST205'].includes(r.error.code))||!frequencySchema&&(data.medications.some(m=>m.dose_pattern)||data.care_routines.some(r=>Number(r.repeat_times||1)>1||r.completion_log)))throw Error('週期欄位未能完整讀取，請重新同步後再試');
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  meta.frequencySchema=frequencySchema;meta.profileSchema=profileSchema;meta.obsPhotoSchema=obsPhotoSchema;meta.schemaV25=schemaV25;meta.observationSchema=observations.available;meta.routineSchema=routines.available;meta.avatarLinksExpiresAt=0;
  meta.sharing=sharing;meta.state=data;chooseValidPet();meta.photoUrls={};meta.photoLinksExpiresAt=0;meta.photoReadSeq++;meta.cloudStatus='ready';meta.cloudStale=false;render();
  if(pendingJoinCode()&&!meta.modal)familyJoinSheet();
  if(meta.tab==='gallery')await refreshGalleryPhotos();
  try{await refreshAvatarUrls(true)}catch(error){console.warn('Avatar links unavailable',error)}
  pushSchedule();retentionAutoRun();
 }catch(e){if(meta.mode==='cloud'&&meta.user?.id===requestUserId&&meta.cloudReadSeq===requestSeq){meta.cloudStatus='error';meta.cloudError=e.message||'雲端錯誤';render();throw e}}
}
async function write(table,values,mode='insert',matchId){
 if(!TABLES.includes(table)||!['insert','update','delete'].includes(mode))throw Error('資料操作類型不正確');
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端尚未讀取成功，請先重新讀取紀錄');
 if(meta.mode==='cloud'&&navigator.onLine===false)throw Error('裝置目前離線，雲端資料尚未儲存，請連線後再試');
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 meta.busy=true;
 const startMode=meta.mode,startUser=meta.user?.id;
 try{
  if(meta.mode==='guest'){
   const previous=meta.state[table].map(row=>({...row}));
   let result=true;
   try{
    if(mode==='insert'){
     result={...values,id:values.id||uuid(),created_at:new Date().toISOString()};
     meta.state[table].push(result);
    }else if(mode==='update'){
     const row=meta.state[table].find(x=>x.id===matchId);
     if(!row)throw Error('找不到要修改的紀錄');
     Object.assign(row,values);
    }else meta.state[table]=meta.state[table].filter(x=>x.id!==matchId);
    saveGuest();
   }catch(e){meta.state[table]=previous;throw e}
   return result;
  }
  values=cloudSafe(table,sharedScope(table,mode,values,matchId));
  const c=await getClient();
  if(meta.mode!==startMode||meta.user?.id!==startUser)throw Error('登入帳號已變更，這次未送出資料');
  let q=c.from(table);
  if(mode==='insert')q=q.insert(values).select().single();
  else if(mode==='update')q=q.update(values).eq('id',matchId).select().single();
  else q=q.delete().eq('id',matchId).select().single();
  const {data,error}=await q;
  if(error)throw error;
  if(meta.mode!==startMode||meta.user?.id!==startUser)throw Error('登入帳號已變更，請重新登入後檢查該筆紀錄是否保存');
  return data;
 }finally{meta.busy=false}
}
async function afterWrite(success='已保存',taskSheet=null,scope=null,successTone='success'){
 const finish=(message,tone=successTone)=>{if(scope&&JSON.stringify(scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]))return;if(taskSheetIsCurrent(taskSheet))refreshTodayTasksModal();else if(!taskSheet)close();toast(message,tone)};
 if(meta.mode==='cloud'){try{await loadCloud()}catch(e){finish('已寫入雲端，但畫面重新讀取失敗；請勿重複新增，稍後重新同步','warning');return}}else render();finish(success);
}
async function verifyImageHeader(file){
 const data=new Uint8Array(await file.slice(0,12).arrayBuffer());
 const png=data.length>=8&&[137,80,78,71,13,10,26,10].every((v,i)=>data[i]===v);
 const jpg=data.length>=3&&data[0]===255&&data[1]===216&&data[2]===255;
 const webp=data.length>=12&&String.fromCharCode(...data.slice(0,4))==='RIFF'&&String.fromCharCode(...data.slice(8,12))==='WEBP';
 if(!(file.type==='image/png'&&png||file.type==='image/jpeg'&&jpg||file.type==='image/webp'&&webp))throw Error('照片檔案內容與格式不符，請使用真正的 JPG、PNG 或 WebP');
}
/* PD-10-02/10-03: diary photos can be added later or moved out of a diary; deleting a diary or an avatar never deletes album originals. */
function diaryPhotos(d){return meta.state.media_assets.filter(m=>m.diary_id===d.id&&m.pet_id===d.pet_id)}
function diaryPhotoSection(d){
 const list=diaryPhotos(d);if(!list.length)return '';
 return '<div class="diary-photo-list" aria-label="這篇日記的照片">'+list.map(m=>'<div class="diary-photo-item"><span class="diary-photo-thumb">'+(meta.photoUrls[m.id]?'<img src="'+esc(meta.photoUrls[m.id])+'" alt="日記照片">':'📷')+'</span><button type="button" class="mini-button" data-action="diaryPhotoDetach" data-id="'+esc(m.id)+'">移出日記（保留在相簿）</button></div>').join('')+'</div>';
}
async function detachDiaryPhotos(list){for(const m of list){await write('media_assets',{diary_id:null},'update',m.id);if(meta.mode==='guest')m.diary_id=null}}
async function deleteGuestPhoto(id){
 if(meta.mode!=='guest'||meta.user)throw Error('雲端照片刪除尚未開通；需先完成安全刪除升級');
 const p=currentPet(),m=meta.state.media_assets.find(x=>x.id===id&&x.pet_id===p?.id);if(!m)throw Error('找不到這張照片');
 if(meta.state.pets.some(x=>x.avatar_media_id===id))throw Error('這張照片正在當大頭照；請先更換大頭照或改回貓狗圖示，再刪除');
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 const previous=meta.state.media_assets.slice();
 meta.state.media_assets=previous.filter(x=>x.id!==id);
 try{saveGuest()}catch(e){meta.state.media_assets=previous;throw e}
 let warn='';try{await idbDelete(id)}catch{warn='；照片紀錄已移除，但瀏覽器暫存檔未確認清除'}
 const url=meta.photoUrls[id];if(url){URL.revokeObjectURL(url);delete meta.photoUrls[id]}
 return warn;
}
async function savePhoto(file,diaryId,petId,link=null){
 if(!file)return;
 if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5*1024*1024)throw Error('請選擇 JPG、PNG 或 WebP，且檔案不超過 5 MB');
 const originMode=meta.mode,originUser=meta.user?.id||null;
 await verifyImageHeader(file);
 if(meta.mode!==originMode||(meta.user?.id||null)!==originUser)throw Error('照片驗證期間登入狀態已改變，未執行上傳');
 const id=uuid();
 if(originMode==='guest'){
  await idbPut(id,file);
  if(meta.mode!=='guest'||(meta.user?.id||null)!==originUser){
   await idbDelete(id);
   throw Error('照片上傳期間已切換登入帳號，未儲存資料');
  }
  meta.state.media_assets.push({id,pet_id:petId,diary_id:diaryId,...(link?.observation_id?{observation_id:link.observation_id}:{}),object_path:`local:${id}`,mime_type:file.type,size_bytes:file.size,created_at:new Date().toISOString()});
  try{saveGuest()}catch(error){meta.state.media_assets=meta.state.media_assets.filter(x=>x.id!==id);await idbDelete(id);throw error}
  meta.photoUrls[id]=URL.createObjectURL(file);
  return id;
 }
 if(originMode!=='cloud'||!originUser)throw Error('無有效雲端登入狀態');
 if(link&&(meta.obsPhotoSchema!==true||typeof link.observation_id!=='string'))throw Error('雲端資料庫版本較舊，觀察照片請稍後再試');
 sharedGuard('media_assets','insert',petId,null);const photoOwner=petOwnerOf(petId),photoShared=photoOwner!==originUser;
 const c=await getClient();
 if(meta.mode!=='cloud'||meta.user?.id!==originUser)throw Error('登入帳號已變更，停止照片上傳');
 const ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[file.type];
 const path=`${originUser}/${petId}/${id}.${ext}`;
 const put=await c.storage.from(BUCKET).upload(path,file,{contentType:file.type,upsert:false});
 if(put.error)throw put.error;
 try{
  if(meta.mode!=='cloud'||meta.user?.id!==originUser)throw Error('照片上傳期間登入帳號已變更，未建立照片索引');
  const {error}=await c.from('media_assets').insert({id,pet_id:petId,owner_id:photoOwner,...(photoShared?{recorded_by:originUser}:{}),diary_id:diaryId,...(link?{observation_id:link.observation_id}:{}),object_path:path,mime_type:file.type,size_bytes:file.size});
  if(error)throw error;
 }catch(error){
  try{await c.storage.from(BUCKET).remove([path])}catch(cleanupError){console.warn('Uploaded file cleanup could not complete; manual orphan review may be needed',cleanupError)}
  throw error;
 }
 return id;
}

async function imageForStorage(blob){
 if(!blob||typeof blob.arrayBuffer!=='function')throw Error('照片資料無法轉換');
 return {version:1,mime_type:blob.type||'application/octet-stream',bytes:new Uint8Array(await blob.arrayBuffer())};
}
function imageFromStorage(value){
 if(value instanceof Blob)return value; // existing guest photos remain readable
 if(value?.version===1&&value.bytes&&typeof value.mime_type==='string'){
  return new Blob([value.bytes],{type:value.mime_type});
 }
 return null;
}
async function idbPut(id,blob){
 const image=await imageForStorage(blob),db=await idb();
 return new Promise((resolve,reject)=>{
  const tx=db.transaction('images','readwrite');
  tx.objectStore('images').put(image,id);
  tx.oncomplete=()=>{db.close();resolve()};
  tx.onabort=()=>{const error=tx.error;db.close();reject(error||Error('照片未能寫入本機資料庫'))};
  tx.onerror=()=>{};
 });
}
async function idbDelete(id){
 const db=await idb();
 return new Promise((resolve,reject)=>{
  const tx=db.transaction('images','readwrite');
  tx.objectStore('images').delete(id);
  tx.oncomplete=()=>{db.close();resolve()};
  tx.onabort=()=>{const error=tx.error;db.close();reject(error||Error('照片刪除未完成'))};
  tx.onerror=()=>{};
 });
}
async function idbGet(id){
 const db=await idb();
 return new Promise((resolve,reject)=>{
  const q=db.transaction('images','readonly').objectStore('images').get(id);
  q.onsuccess=()=>{const image=imageFromStorage(q.result);db.close();resolve(image)};
  q.onerror=()=>{const error=q.error;db.close();reject(error||Error('無法讀取本機照片'))};
 });
}
function idb(){
 return new Promise((resolve,reject)=>{
  if(!('indexedDB' in window))return reject(Error('目前環境不支援 IndexedDB'));
  const req=indexedDB.open('pawdays-v2-photos',1);
  req.onupgradeneeded=()=>req.result.createObjectStore('images');
  req.onsuccess=()=>resolve(req.result);
  req.onerror=()=>reject(req.error||Error('無法開啟本機照片資料庫'));
 });
}

/* Portable per-pet CSV. This is a convenience export, not a restorable ZIP backup. */
const CSV_SCHEMAS={
 diary_entries:['id','pet_id','occurred_on','mood','note','created_at'],
 health_records:['id','pet_id','occurred_on','kind','weight_kg','next_visit_at','clinic_name','note'],
 fund_transactions:['id','pet_id','occurred_on','kind','amount_minor','note','category','memo'],
 walk_sessions:['id','pet_id','started_at','duration_seconds','activity_type','entry_mode','note'],
 health_observations:['id','pet_id','occurred_on','occurred_at','utc_offset_minutes','kind','status','food_type','amount','unit','event_count','note','food_brand','note_text'],
 care_routines:['id','pet_id','kind','title','next_due_on','last_done_on','note'],
 medications:['id','pet_id','name','active','dose','start_on','end_on','dose_times','note'],
 medication_logs:['id','pet_id','medication_id','dose_on','dose_time','status','note','given_at','created_at']
};
const CSV_NAMES={diary_entries:'日記',health_records:'健康與就醫',fund_transactions:'基金流水帳',
 walk_sessions:'活動',health_observations:'日常觀察',care_routines:'例行照護',medications:'用藥',
 medication_logs:'用藥執行'};
function csvName(table){return uiCopy(CSV_NAMES[table],{"diary_entries": "Diary", "health_records": "Health and vet visits", "fund_transactions": "Fund transactions", "walk_sessions": "Activities", "health_observations": "Daily observations", "care_routines": "Routine care", "medications": "Medications", "medication_logs": "Medication administration"}[table])}
function csvExportScope(){return [meta.mode,meta.user?.id||null,currentPet()?.id||null]}
function csvExportReady(){
 if(!currentPet())throw Error(uiCopy("請先選擇一隻毛孩","Select a pet first."));
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error(uiCopy("雲端紀錄尚未完整讀取，請先重新同步","Cloud records are not fully loaded. Sync again before exporting."));
 if(meta.mode==='guest'&&meta.guestError)throw Error(uiCopy("本機資料讀取異常，請先救援原始紀錄","Local records could not be read. Save the original recovery data first."));
 if(meta.exporting||meta.restoring)throw Error(uiCopy("備份或還原進行中，請稍後再試","A backup or restore is in progress. Try again when it finishes."));
}
function csvRowsForTable(table){
 if(!Object.hasOwn(CSV_SCHEMAS,table))throw Error(uiCopy("CSV 資料類型不正確","Invalid CSV record type."));
 return owned(table).map(r=>CSV_SCHEMAS[table].map(key=>csvRowCell(table,r,key)));
}
// Extra CSV columns are derived at export-time; original notes are preserved.
function csvRowCell(table,r,key){
 if(table==='fund_transactions'&&(key==='category'||key==='memo')){
  const parts=fundParts(r);return key==='category'?parts.cat:parts.note;
 }
 if(table==='health_observations'&&(key==='food_brand'||key==='note_text')){
  const parts=foodBrandParts(r);
  return key==='food_brand'?parts.brand:observationAttributes({...r,note:parts.note}).note;
 }
 return r[key]??'';
}
function csvSafeCell(value){
 const raw=typeof value==='object'?JSON.stringify(value):String(value??'');
 // Quoting alone does not prevent spreadsheet formula execution.
 // Prefix an apostrophe even when dangerous leaders are hidden after whitespace.
 const safe=/^[\u0000-\u0020\uFEFF]*[=+\-@]/u.test(raw)?"'"+raw:raw;
 return '"'+safe.replace(/"/g,'""')+'"';
}
function csvGenerate(table,rows){
 const lines=[CSV_SCHEMAS[table],...rows].map(r=>r.map(csvSafeCell).join(','));
 const csv='\ufeff'+lines.join('\r\n')+'\r\n';
 if(new TextEncoder().encode(csv).byteLength>2*1024*1024)throw Error(uiCopy("CSV 超過 2 MB，請分批整理後再匯出；原始資料未受影響","The CSV exceeds 2 MB. Reduce the export size and try again. Your records are unchanged."));
 return csv;
}
function csvExportModal(table=''){
 csvExportReady();
 const choices=Object.keys(CSV_SCHEMAS),selected=choices.includes(table)?table:'';
 const records=selected?csvRowsForTable(selected):null;
 const csv=selected?csvGenerate(selected,records):null;
 const preview=selected?(records.length?records.slice(0,3).map(r=>r.map(v=>String(v??'').slice(0,80)).join(' | ')).join('\n'):uiCopy("目前沒有這類紀錄","No records of this type yet.")):'';
 modal(uiCopy("匯出 CSV（目前毛孩）","Export CSV for this pet"),
  '<p class="smallprint">'+uiCopy('僅匯出「','Export text records for “')+esc(currentPet().name)+uiCopy('」的指定類別文字資料，不含照片。CSV 可用試算表開啟，但不可取代完整 ZIP 備份。請妥善保管私人資料。','” in the selected category. Photos are excluded. Open CSV files in a spreadsheet; keep a complete ZIP backup as well. Store private records securely.')+'</p>'+
  '<label class="field" for="csv-table">'+uiCopy('資料類型','Record type')+'</label><select class="input" id="csv-table" data-csv-table>'+
   editOptions([['',uiCopy('請選擇','Choose a type')],...choices.map(key=>[key,csvName(key)])],selected)+'</select>'+
  '<button type="button" class="button outline wide" data-action="csvReview">'+uiCopy("檢查匯出預覽","Review export preview")+'</button>'+
  (selected?'<p class="smallprint">'+(selected==='medication_logs'?uiCopy('dose_time 是預定時段；given_at 是實際給藥時間，保留原時區偏移。舊紀錄未填時留白；created_at 僅為建立紀錄時間，不會推算為給藥時間。','dose_time is the scheduled time. given_at is the actual administration timestamp with its recorded offset. Missing actual times stay blank. created_at is the record creation timestamp; it is never substituted for the actual time.'):'')+'</p><div class="card-note" data-csv-preview><strong>'+esc(csvName(selected))+' · '+records.length+uiCopy(' 筆',' records')+'</strong><p class="caption">'+uiCopy('欄位：','Columns: ')+esc(CSV_SCHEMAS[selected].join(currentLocale()==='en'?', ':'、'))+'</p><pre style="white-space:pre-wrap;overflow-wrap:anywhere;max-height:180px;overflow:auto">'+esc(preview)+'</pre><p class="caption">'+uiCopy('預覽前三筆；下載包含此毛孩的全部 ','Preview of the first three records. Download includes all ')+records.length+uiCopy(' 筆。遇到公式文字會安全轉為一般文字。',' records for this pet. Formula-like text is exported safely as plain text.')+'</p></div>'+
  '<button type="button" class="button wide" data-action="csvDownload">'+uiCopy("下載此份 CSV","Download this CSV")+'</button>'+
  (typeof navigator.share==='function'&&typeof File!=='undefined'?'<button type="button" class="button outline wide" data-action="csvShare">'+uiCopy("使用手機分享 CSV","Share CSV")+'</button>':''):''));
 if(selected){const sheet=document.querySelector('.modal');sheet._csv={scope:csvExportScope(),table,rowsJson:JSON.stringify(records),csv};}
}
function checkedCsvSheet(){
 const sheet=document.querySelector('.modal'),job=sheet?._csv;
 csvExportReady();
 if(!job||JSON.stringify(job.scope)!==JSON.stringify(csvExportScope()))throw Error(uiCopy("帳號或毛孩已變更，請重新預覽","The account or pet has changed. Review a new preview."));
 if(job.table!==sheet.querySelector('[data-csv-table]')?.value)throw Error(uiCopy("請重新確認所選匯出類型","Review the selected record type again."));
 if(JSON.stringify(csvRowsForTable(job.table))!==job.rowsJson)throw Error(uiCopy("紀錄已變更，請重新檢查 CSV 預覽","Records have changed. Review a new CSV preview."));
 return job;
}
function csvExportBlob(job){return new Blob([job.csv],{type:'text/csv;charset=utf-8'})}
function csvFilename(job){return 'PawDays_'+job.table+'_'+localDate()+'.csv'}

/* ZIP v8: only portable preferences, never credentials or operation/retention consent. */
const BACKUP_PREF_MAX_BYTES=512*1024;
function backupPrefObject(value,allowed,required=[]){
 if(!value||Array.isArray(value)||typeof value!=='object'||Object.keys(value).some(k=>!allowed.includes(k))||required.some(k=>!Object.hasOwn(value,k)))throw Error('備份中的本機偏好欄位不正確');
}
function backupPrefList(value,allowed){return Array.isArray(value)&&new Set(value).size===value.length&&value.every(v=>allowed.includes(v))}
function validateBackupPreferences(value,pets){
 let json;try{json=JSON.stringify(value,(key,v)=>{if(typeof v==='number'&&!Number.isFinite(v))throw Error();return v})}catch{throw Error('本機偏好含有無效數值或無法序列化')}
 if(!json||new TextEncoder().encode(json).length>BACKUP_PREF_MAX_BYTES)throw Error('本機偏好超過 512 KB，請先整理範本後再備份');
 const p=JSON.parse(json),kinds=Object.keys(OBSERVATIONS),petIds=new Set(pets.map(p=>p.id));
 backupPrefObject(p,['schema','version','app','pets'],['schema','version','app','pets']);
 if(p.schema!=='pawdays-local-preferences'||p.version!==1)throw Error('不支援這個本機偏好版本');
 backupPrefObject(p.app,['appearance','locale']);
 if(p.app.appearance!==undefined){
  const a=p.app.appearance;backupPrefObject(a,['mode','accent','surface'],['mode','accent']);
  if(!APPEARANCE_MODES.includes(a.mode)||!ACCENTS.some(([id])=>id===a.accent)||a.surface!==undefined&&!SURFACES.some(([id])=>id===a.surface))throw Error('備份的外觀設定不正確');
  if(a.surface===undefined)a.surface='soft';
 }
 if(p.app.locale!==undefined&&(typeof p.app.locale!=='string'||!Object.hasOwn(LOCALES,p.app.locale)))throw Error('備份的語言設定不正確');
 if(!Array.isArray(p.pets)||p.pets.length!==petIds.size)throw Error('本機偏好的毛孩清單與備份不一致');
 const seen=new Set();let configured=Object.keys(p.app).length>0;
 for(const row of p.pets){
  backupPrefObject(row,['pet_id','fund_categories','observation_templates','trackers','weight_axis','daily_reminder','anniversaries'],['pet_id']);
  if(typeof row.pet_id!=='string'||!petIds.has(row.pet_id)||seen.has(row.pet_id))throw Error('本機偏好有重複或不屬於備份的毛孩');
  seen.add(row.pet_id);if(Object.keys(row).length>1)configured=true;
  if(row.fund_categories!==undefined){
   if(!Array.isArray(row.fund_categories)||row.fund_categories.length>50)throw Error('自訂支出分類數量不正確');
   const names=new Set(FUND_CATS.map(([name])=>fundCategoryName(name).toLowerCase()));
   for(const c of row.fund_categories){
    backupPrefObject(c,['name','active'],['name','active']);
    if(typeof c.name!=='string'||typeof c.active!=='boolean'||fundCategoryName(c.name)!==c.name||names.has(c.name.toLowerCase()))throw Error('備份的自訂支出分類重複或格式不正確');
    names.add(c.name.toLowerCase());
   }
  }
  if(row.observation_templates!==undefined){
   if(!Array.isArray(row.observation_templates)||row.observation_templates.length>20)throw Error('常用觀察範本數量不正確');
   const ids=new Set();
   for(const item of row.observation_templates){
    backupPrefObject(item,['id','label','values'],['id','label','values']);
    if(typeof item.id!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(item.id)||ids.has(item.id)||typeof item.label!=='string'||!item.label.trim()||item.label.length>60||/[\u0000-\u001f\u007f]/u.test(item.label))throw Error('備份的觀察範本 ID 或名稱不正確');
    ids.add(item.id);const v=item.values;
    backupPrefObject(v,['kind','status','food_type','amount','unit','event_count','note'],['kind','status','food_type','amount','unit','event_count','note']);
    if(v.amount!==null&&typeof v.amount!=='number'&&!(typeof v.amount==='string'&&/^\d+(?:\.\d+)?$/.test(v.amount)))throw Error('範本份量必須是純十進位數字');
    const now=new Date();validateObservation({...v,pet_id:row.pet_id,occurred_on:localDate(now),occurred_at:now.toISOString(),utc_offset_minutes:-now.getTimezoneOffset(),revision:1});
   }
  }
  if(row.trackers!==undefined){
   const t=row.trackers;backupPrefObject(t,['order','hidden'],['order','hidden']);
   if(!backupPrefList(t.order,kinds)||t.order.length!==kinds.length||!backupPrefList(t.hidden,kinds))throw Error('備份的觀察卡片順序或顯示設定不正確');
  }
  if(row.weight_axis!==undefined){
   const w=row.weight_axis;backupPrefObject(w,['mode','low','high'],['mode']);
   if(!['auto','custom'].includes(w.mode)||w.mode==='auto'&&(w.low!==undefined||w.high!==undefined)||w.mode==='custom'&&(!Number.isFinite(w.low)||!Number.isFinite(w.high)||w.low<0||w.high>500||w.high<=w.low))throw Error('備份的體重圖表界線不正確');
  }
  if(row.daily_reminder!==undefined){
   const d=row.daily_reminder;backupPrefObject(d,['enabled','time','kinds'],['enabled','time','kinds']);
   if(typeof d.enabled!=='boolean'||typeof d.time!=='string'||!TIME_RE.test(d.time)||!backupPrefList(d.kinds,kinds))throw Error('備份的今日記錄提醒不正確');
  }
  if(row.anniversaries!==undefined){
   const a=row.anniversaries;backupPrefObject(a,['display','birthday','joined']);
   if(!Object.keys(a).length||a.display!==undefined&&!['show','hide'].includes(a.display))throw Error('備份的紀念日顯示設定不正確');
   for(const kind of ['birthday','joined'])if(a[kind]!==undefined){
    const n=a[kind];backupPrefObject(n,['enabled','time','ahead'],['enabled','time','ahead']);
    if(typeof n.enabled!=='boolean'||typeof n.time!=='string'||!TIME_RE.test(n.time)||![0,1,3,7].includes(n.ahead))throw Error('備份的紀念日提醒不正確');
   }
  }
 }
 if(!configured)throw Error('備份的偏好區塊沒有任何設定');
 return p;
}
function backupPreferenceKeys(mode,ownerId,petIds){
 const app=JSON.stringify([mode,ownerId||null]);
 return {app:{appearance:'pawdays-appearance:'+app,locale:'pawdays-locale:'+app},pets:petIds.map(pet_id=>{
  const scope=JSON.stringify([mode,ownerId||'guest',pet_id]);
  return {pet_id,fund_categories:'pawdays-fund-cats:'+scope,observation_templates:'pawdays-observation-templates:'+scope,
   trackers:'pawdays-trackers:'+scope,weight_axis:'pawdays-weight-axis:pawdays-trackers:'+scope,daily_reminder:'pawdays-daily-reminder:'+scope,
   anniversaries:{display:'pawdays-anniversary:'+scope,birthday:'pawdays-anniversary:'+scope+':birthday',joined:'pawdays-anniversary:'+scope+':joined'}};
 })};
}
function captureBackupPreferences(mode,ownerId,pets){
 const keys=backupPreferenceKeys(mode,ownerId,pets.map(p=>p.id)),result={schema:'pawdays-local-preferences',version:1,app:{},pets:[]};let configured=false;
 const read=(key,raw=false)=>{const text=localStorage.getItem(key);if(text===null)return undefined;if(raw)return text;try{return JSON.parse(text)}catch{throw Error('本機偏好設定無法讀取，請先檢查分類、範本或顯示設定；原始紀錄未更動')}};
 for(const [name,key]of Object.entries(keys.app)){const value=read(key,name==='locale');if(value!==undefined){result.app[name]=value;configured=true}}
 for(const entry of keys.pets){
  const row={pet_id:entry.pet_id};
  for(const name of ['fund_categories','observation_templates','trackers','weight_axis','daily_reminder']){const value=read(entry[name]);if(value!==undefined){row[name]=value;configured=true}}
  const a={};for(const [name,key]of Object.entries(entry.anniversaries)){const value=read(key,name==='display');if(value!==undefined){a[name]=value;configured=true}}
  if(Object.keys(a).length)row.anniversaries=a;result.pets.push(row);
 }
 return configured?validateBackupPreferences(result,pets):null;
}
function backupPreferenceWrites(preferences,pets){
 const p=validateBackupPreferences(preferences,pets),keys=backupPreferenceKeys('guest',null,pets.map(p=>p.id)),writes=new Map();
 const encode=(value,raw=false)=>value===undefined?null:raw?value:JSON.stringify(value);
 for(const [name,key]of Object.entries(keys.app))writes.set(key,encode(p.app[name],name==='locale'));
 const byPet=new Map(p.pets.map(r=>[r.pet_id,r]));
 for(const entry of keys.pets){const row=byPet.get(entry.pet_id);
  for(const name of ['fund_categories','observation_templates','trackers','weight_axis','daily_reminder'])writes.set(entry[name],encode(row[name]));
  for(const [name,key]of Object.entries(entry.anniversaries))writes.set(key,encode(row.anniversaries?.[name],name==='display'));
 }
 return writes;
}
function customBackupSummary(value){if(!value)return '';const definitions=value.pets.reduce((n,p)=>n+p.definitions.length,0),records=value.pets.reduce((n,p)=>n+p.records.length,0);return '<p class="card-note" data-backup-custom-trackers>自訂追蹤：'+definitions+' 個項目、'+records+' 筆紀錄（含已撤回）；保留定義版本、單位與原事件時區。</p>'}
function backupRecordCount(data,custom=null){return TABLES.filter(t=>!['pets','media_assets'].includes(t)).reduce((n,t)=>n+data[t].length,0)+(custom?.pets.reduce((n,p)=>n+p.records.length,0)||0)}
function backupPreferencesSummary(p,pets){
 if(!p)return '<p class="smallprint" data-backup-preferences>這份備份沒有本機偏好區塊，還原不會變更目前裝置設定。</p>';
 const counts=p.pets.reduce((a,r)=>({cats:a.cats+(r.fund_categories?.length||0),templates:a.templates+(r.observation_templates?.length||0)}),{cats:0,templates:0});
 const lines=p.pets.map(r=>{const labels=[];if(r.fund_categories!==undefined)labels.push('自訂分類 '+r.fund_categories.length+' 個（含停用）');if(r.observation_templates!==undefined)labels.push('觀察範本 '+r.observation_templates.length+' 個');if(r.trackers)labels.push('卡片順序與顯示');if(r.weight_axis)labels.push('體重圖表界線');if(r.daily_reminder)labels.push('今日記錄 App 內提醒');if(r.anniversaries)labels.push('紀念日顯示／App 內提醒');return '<li>'+esc(pets.find(x=>x.id===r.pet_id)?.name||'毛孩')+'：'+esc(labels.length?labels.join('、'):'使用預設設定')+'</li>'}).join('');
 return '<div class="card-note backup-preferences-summary" data-backup-preferences><strong>本機偏好：'+counts.cats+' 個自訂分類、'+counts.templates+' 個觀察範本</strong><ul>'+lines+'</ul><p>'+[p.app.appearance?'包含外觀設定':'',p.app.locale?'包含介面語言：'+esc(LOCALES[p.app.locale].autonym):''].filter(Boolean).join('；')+'</p><p class="caption">僅本機設定，不含登入憑證、未確認操作、活動計時或資料刪除同意。App 內提醒不會自動加入系統行事曆。</p></div>';
}
function backupStorageSnapshot(keys){return new Map([...keys].map(key=>[key,localStorage.getItem(key)]))}
function backupStorageMatches(snapshot){return [...snapshot].every(([key,value])=>localStorage.getItem(key)===value)}
function resetRestoreReview(form){
 if(!form)return;delete form._restoreReview;form.querySelector('[data-restore-review]')?.remove();
 const button=form.querySelector('button[type=submit]');if(button)button.textContent='驗證並還原本機資料';
}
function showRestoreReview(form,file,checked,customRaw=null,customEpoch=0){
 const preferences=checked.preferences,keys=[STORE_KEY,PET_GROUP_KEY,DOC_KEY,...(preferences?backupPreferenceWrites(preferences,checked.data.pets).keys():[])];
 const review=document.createElement('section');review.dataset.restoreReview='';review.setAttribute('aria-live','polite');
 const count=backupRecordCount(checked.data,checked.customTrackers);
 review.innerHTML='<h4>先確認這次還原內容</h4><p>'+checked.data.pets.length+' 隻毛孩、'+count+' 筆紀錄、'+checked.restorePhotos.length+' 張照片、'+checked.restoreDocs.length+' 份文件、'+checked.groups.length+' 個群組。</p>'+customBackupSummary(checked.customTrackers)+backupPreferencesSummary(preferences,checked.data.pets)+(preferences?'<label class="restore-preference-choice"><input type="checkbox" name="restore_preferences" value="yes"> 一併還原上述本機偏好</label><p class="smallprint">勾選後，以備份中的設定取代這些毛孩及本機的相關偏好；未設定的項目恢復預設。未勾選會保留目前裝置偏好，仍可還原紀錄與附件。系統行事曆及通知不會自動建立。</p>':'<p class="smallprint">自訂追蹤項目與歷史是紀錄的一部分，確認後會一起還原。這份備份沒有本機偏好。</p>');
 form.querySelector('[data-restore-review]')?.remove();form.querySelector('button[type=submit]').before(review);
 form._restoreReview={file,customRaw,customEpoch,scope:JSON.stringify([meta.mode,meta.user?.id||null]),storage:backupStorageSnapshot(keys)};
 form.querySelector('button[type=submit]').textContent='還原已確認的資料';review.scrollIntoView({block:'nearest'});
}

async function exportPhotosAndRecords(){
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端紀錄尚未讀取完整，請先重新同步');
 if(meta.mode==='guest'&&meta.guestError)throw Error('本機資料無法正常讀取；請先救援原始紀錄，避免匯出空白備份');
 if(meta.exporting)throw Error('備份正在製作中，請不要重複點擊');
 if(meta.busy||meta.restoring)throw Error('目前有資料正在保存或還原，請完成後再備份');
 meta.exporting=true;
 toast('正在整理紀錄與照片，請保留此頁面開啟…');
 const trigger=document.querySelector('[data-action=exportFull]');if(trigger)trigger.disabled=true;
 try{
  const encoder=new TextEncoder(),photoFiles=[],entries=[],limit=50*1024*1024;
  let total=0;
  const sourceMode=meta.mode,ownerId=meta.user?.id||null;
  // Freeze the exported data before asynchronous photo reads. A cloud refresh,
  // login change or other update must not silently mix two points in time.
  let snapshot=ownedSnapshot(JSON.parse(JSON.stringify(Object.fromEntries(TABLES.map(table=>[table,meta.state[table]])))),meta.user?.id||null);
  if(sourceMode==='guest'&&(snapshot.pets.length>2||TABLES.some(t=>snapshot[t].length>5000)||TABLES.reduce((n,t)=>n+snapshot[t].length,0)>10000))throw Error('紀錄筆數超過目前 ZIP 還原上限，請先匯出純文字 JSON');
  const stillOriginal=()=>meta.mode===sourceMode&&(meta.user?.id||null)===ownerId;
  const docSnapshot=sourceMode==='guest'?readDocs().filter(d=>snapshot.pets.some(x=>x.id===d.pet_id)).map(d=>({...d})):[];
  const groupSnapshot=sourceMode==='guest'?readPetGroups().groups.filter(g=>g.members.length>=2).map(g=>({id:g.id,name:g.name,members:[...g.members]})):[];
  const guestPreferences=sourceMode==='guest'?captureBackupPreferences(sourceMode,ownerId,snapshot.pets):null;let customTrackers=null;
  if(sourceMode==='guest'){
   await withCustomTrackerLock(async()=>{const canonical=await customStoredState();if(canonical.deleted.some(id=>snapshot.pets.some(p=>p.id===id)))throw Error('毛孩資料已在其他分頁刪除，請重新載入後再備份');try{customCache(CUSTOM_GUEST_KEY,canonical.raw,canonical.epoch)}catch{throw Error('本機自訂追蹤無法讀取，請先到「自訂追蹤」下載原始資料救援；原資料未更動')}});
   if(!stillOriginal())throw Error('帳號在讀取追蹤資料時已切換，已停止備份');customTrackers=captureCustomTrackers(sourceMode,ownerId,snapshot.pets);
  }
  const c=sourceMode==='cloud'?await getClient():null;
  if(!stillOriginal())throw Error('帳號已切換，已停止備份');
  // 雲端：優先用一致快照（主表＋封存區同一時間點，見 docs/CLAUDE_ARCHIVE_SNAPSHOT_PLAN_20261030.md）。
  // 快照函式尚未套用時，只有在不可能發生封存搬移的情況下才沿用舊讀法，否則停止，避免漏資料。
  let archived=null;
  if(sourceMode==='cloud'){
   const cloudSnap=await readBackupSnapshot(c,ownerId);
   if(!stillOriginal())throw Error('讀取雲端快照期間帳號已切換，已停止備份');
   if(cloudSnap){snapshot=cloudSnap.tables;archived=cloudSnap.archive}
   else{
    // 封存區在照片之前讀取：失敗就不浪費時間下載照片。
    archived=await readArchiveForBackup(c,new Set(snapshot.pets.map(p=>p.id)));
    if(!stillOriginal())throw Error('封存區讀取期間帳號已切換，已停止備份');
    if(archived.status==='included'&&(archived.rows.length||await retentionEverEnabled(c)))throw Error('雲端已有封存資料，但伺服器尚未提供一致備份功能；為避免漏掉紀錄已停止備份，請稍後更新後再試');
   }
  }
  if(archived){
   // 快照較舊時，同一筆可能同時在主表與封存區；這種備份還原時會衝突，要求先重新讀取雲端。
   const live=new Set(ARCHIVE_SOURCES.flatMap(t=>snapshot[t].map(r=>t+':'+r.id)));
   if(archived.rows.some(a=>a.restored_at==null&&live.has(a.source_table+':'+a.id)))throw Error('畫面上的紀錄比封存區舊，請先「立即重新讀取雲端紀錄」再備份');
  }
  // Device preferences are frozen before asynchronous attachment reads.
  const preferences=sourceMode==='guest'?guestPreferences:captureBackupPreferences(sourceMode,ownerId,snapshot.pets);
  for(const m of snapshot.media_assets){
   if(!stillOriginal())throw Error('登入帳號或模式已改變，請重新開始備份');
   let blob;
   if(sourceMode==='guest')blob=await idbGet(m.id);
   else{
    const {data,error}=await c.storage.from(BUCKET).download(m.object_path);
    if(error)throw Error('照片下載失敗：'+error.message);
    blob=data;
   }
   if(!stillOriginal())throw Error('備份照片讀取期間帳號已切換，已停止備份');
   if(!blob)throw Error('有照片檔案遺失，備份未完成；可先匯出純文字 JSON');
   if(!['image/jpeg','image/png','image/webp'].includes(m.mime_type))throw Error('不支援的照片格式，無法備份');
   total+=blob.size;
   if(total>limit)throw Error('照片總量超過單次 50 MB 上限，請先使用純文字 JSON 匯出');
   const ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[m.mime_type];
   const filename='photos/'+String(m.id).replace(/[^a-zA-Z0-9-]/g,'')+'.'+ext;
   photoFiles.push({media_id:m.id,file:filename,mime_type:m.mime_type,size_bytes:blob.size});
   entries.push({name:filename,data:new Uint8Array(await blob.arrayBuffer())});
  }
  if(!stillOriginal())throw Error('帳號已切換，已停止備份');
  // 文件（本機）：中繼資料在開始時就凍結；原檔讀不到就停止，避免做出缺檔的備份。
  const docFiles=[];
  for(const d of docSnapshot){
   let blob;try{blob=await docGet(d.id)}catch{blob=null}
   if(!stillOriginal())throw Error('備份文件讀取期間帳號已切換，已停止備份');
   if(!blob||blob.size!==d.size_bytes)throw Error('文件「'+d.title+'」的原檔遺失或大小不符，備份未完成；可先刪除該文件或重新加入');
   total+=blob.size;if(total>limit)throw Error('照片與文件總量超過單次 50 MB 上限，請先刪除或另存部分文件');
   const file='documents/'+d.id+'.'+DOC_MIMES[d.mime_type];
   docFiles.push(file);entries.push({name:file,data:new Uint8Array(await blob.arrayBuffer())});
  }
  if(!stillOriginal())throw Error('帳號已切換，已停止備份');
  const baseVersion=snapshot.medications.some(m=>m.dose_pattern)||snapshot.care_routines.some(r=>r.completion_log||Number(r.repeat_times||1)>1)?4:3;
  // 有封存紀錄才升到 v5：舊版 App 會拒絕 v5，而不是靜默丟掉封存資料。
  const manifest={schema:'pawdays-v2-full-backup',version:customTrackers?9:preferences?8:docSnapshot.length?7:groupSnapshot.length?6:archived?.rows.length?5:baseVersion,created_at:new Date().toISOString(),mode:sourceMode,notes:'私人資料與照片請安全保管。本機 ZIP 僅能還原至空白本機；雲端 ZIP 目前不支援匯入。',tables:snapshot,photos:photoFiles};
  if(preferences)manifest.preferences=preferences;
  if(customTrackers)manifest.custom_trackers=customTrackers;
  if(archived)manifest.archive={status:archived.status,rows:archived.rows};
  if(groupSnapshot.length){if(archived?.rows.length)throw Error('封存區與群組無法放在同一份備份');manifest.groups=groupSnapshot}
  // v7＝含文件（群組可有可無）；舊版 App 只認到 v6，會拒絕而不是默默丟掉文件。
  if(docSnapshot.length){if(archived?.rows.length)throw Error('封存區與文件無法放在同一份備份');manifest.documents=docSnapshot}
  const recordBytes=encoder.encode(JSON.stringify(manifest,null,2));
  if(recordBytes.length>2*1024*1024)throw Error('文字紀錄超過目前 ZIP 還原的 2 MB 上限，未產生無法還原的備份；請先匯出純文字 JSON');
  entries.unshift({name:'records.json',data:recordBytes});
  if(!stillOriginal())throw Error('帳號在準備備份時已改變，請重新執行');
  const archive=window.PawDaysBackup.zip(entries);
  const filename='pawdays-full-'+localDate()+'.zip';
  discardPreparedBackup();
  const url=URL.createObjectURL(archive);
  const file=typeof File!=='undefined'?new File([archive],filename,{type:'application/zip'}):null;
  let shareable=false;
  try{shareable=Boolean(file&&navigator.canShare?.({files:[file]})&&typeof navigator.share==='function')}catch{}
  meta.preparedBackup={url,file,filename,shareable,ownerId,mode:sourceMode};
  const size=(archive.size/1024/1024).toFixed(2);
  modal('完整備份已準備好',
   '<div class="card-note">✅ 毛孩紀錄與 '+photoFiles.length+' 張照片已打包完成（'+size+' MB）。請點下方按鈕，將檔案存到手機。</div>'+
   customBackupSummary(customTrackers)+
   (preferences?backupPreferencesSummary(preferences,snapshot.pets):'<p class="smallprint" data-backup-preferences>尚未自訂本機偏好；紀錄與附件已包含。</p>')+
   (archived?'<p class="smallprint" data-archive-backup="'+archived.status+'">'+(archived.status==='included'?'封存區：已包含 '+archived.rows.length+' 筆封存紀錄。':'封存區：此帳號的雲端尚未啟用封存功能，沒有封存紀錄可備份。')+'</p>':'')+
   (shareable?'<button class="button wide" data-action="sharePreparedBackup">📱 用 iPhone 分享功能儲存到「檔案」</button>':'')+
   '<a class="button wide backup-save-link" href="'+esc(url)+'" download="'+esc(filename)+'">⬇️ 下載完整備份 ZIP</a>'+backupEncryptSection()+
   '<p class="smallprint">iPhone 可用內建「檔案」App 查看 ZIP。需要還原時，直接在 PawDays 選取 ZIP，不必先解壓縮。<strong>請確認檔案確實出現在「檔案」或下載項目，備份才算完成。</strong></p>'+
   '<p class="smallprint">備份含私人日記與照片，請勿公開分享；目前只支援還原到沒有任何紀錄的本機試用模式，雲端帳號暫不支援匯入。</p>');
  toast('備份已準備好，請點選儲存按鈕');
 }finally{meta.exporting=false;if(trigger?.isConnected)trigger.disabled=false}
}

function inspectGuestArchive(files){
 const bytes=files.get('records.json');
 if(!bytes)throw Error('備份缺少 records.json');
 let manifest;
 try{manifest=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes))}catch{throw Error('無法讀取備份紀錄 JSON')}
 if(!manifest||manifest.schema!=='pawdays-v2-full-backup'||![1,2,3,4,5,6,7,8,9].includes(manifest.version)||manifest.mode!=='guest')throw Error('目前只能還原 PawDays 本機試用模式的完整 ZIP 備份');
 if(manifest.archive!==undefined){
  const a=manifest.archive;
  if(!a||typeof a!=='object'||!['included','not_installed'].includes(a.status)||!Array.isArray(a.rows)||a.rows.length>10000||a.status==='not_installed'&&a.rows.length)throw Error('備份的封存區格式不正確');
  // 本機試用沒有封存區；寧可拒絕，也不默默丟掉封存紀錄。
  if(a.rows.length)throw Error('此備份含 '+a.rows.length+' 筆封存紀錄，本機試用目前無法還原封存區。請保留這個 ZIP，不要刪除。');
 }
 if(manifest.version===5&&!manifest.archive?.rows?.length)throw Error('備份版本與封存區內容不一致');
 if(manifest.groups!==undefined&&manifest.version<6||manifest.version===6&&manifest.groups===undefined)throw Error('備份版本與寵物群組內容不一致');
 if(manifest.version===7&&manifest.documents===undefined||manifest.documents!==undefined&&manifest.version<7)throw Error('備份版本與文件內容不一致');
 if(manifest.version===8&&manifest.preferences===undefined||manifest.preferences!==undefined&&manifest.version<8)throw Error('備份版本與本機偏好內容不一致');
 if((manifest.version===9)!==(manifest.custom_trackers!==undefined))throw Error('備份版本與自訂追蹤內容不一致');
 if(!manifest.tables||typeof manifest.tables!=='object'||!Array.isArray(manifest.photos))throw Error('備份內容結構不正確');
 const data=fresh(),ids=new Set();
 let total=0;
 for(const table of TABLES){
  const rows=manifest.tables[table]===undefined&&(table==='health_observations'&&manifest.version===1||table==='care_routines'&&manifest.version<3)?[]:manifest.tables[table];
  if(!Array.isArray(rows)||rows.length>5000)throw Error(table+' 紀錄數量或格式不正確');
  if(table==='pets'&&rows.length>2)throw Error('目前最多支援兩隻毛孩');
  total+=rows.length;
  if(total>10000)throw Error('備份紀錄過多，無法安全還原');
  data[table]=rows.map(row=>{
   if(!row||Array.isArray(row)||typeof row!=='object'||typeof row.id!=='string'||! /^[a-zA-Z0-9_-]{1,128}$/.test(row.id)||ids.has(row.id)||Object.hasOwn(row,'owner_id'))throw Error('備份 ID、帳號欄位或紀錄格式不正確');
   ids.add(row.id);
   return row;
  });
 }
 const petIds=new Set(data.pets.map(p=>p.id));
 const diaryOwners=new Map(data.diary_entries.map(row=>[row.id,row.pet_id]));
 const medicationOwners=new Map(data.medications.map(row=>[row.id,row.pet_id]));
 const observationOwners=new Map((data.health_observations||[]).map(row=>[row.id,row.pet_id]));
 for(const pet of data.pets){
  if(typeof pet.name!=='string'||!pet.name.trim()||pet.name.length>60||!['cat','dog'].includes(pet.species)||typeof pet.joined_on!=='string'||!/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(pet.joined_on))throw Error('毛孩基本資料不正確');
 }
 for(const table of TABLES.filter(t=>t!=='pets')){
  for(const row of data[table]){
   if(!petIds.has(row.pet_id))throw Error(table+' 有找不到所屬毛孩的紀錄');
   // Existence alone is insufficient: a malicious or damaged backup could
   // attach a pet's medication log or photo to another pet's records.
   if(table==='medication_logs'&&medicationOwners.get(row.medication_id)!==row.pet_id)throw Error('用藥紀錄和原本毛孩的關聯不一致');
   if(table==='media_assets'&&row.diary_id!=null&&diaryOwners.get(row.diary_id)!==row.pet_id)throw Error('照片與所屬日記的毛孩不一致');
   if(table==='media_assets'&&row.observation_id!=null&&(typeof row.observation_id!=='string'||observationOwners.get(row.observation_id)!==row.pet_id))throw Error('照片與所屬觀察的毛孩不一致');
  }
 }
 for(const r of data.care_routines){validateRoutine(r);if(r.owner_id!=null)throw Error('例行照護格式不正確')}
 for(const r of data.health_observations){validateObservation(r);if(r.recorded_by!=null)throw Error('本機觀察不可夾帶雲端記錄者');}
 for(const key of Object.keys(manifest.tables))if(!TABLES.includes(key))throw Error('備份含此版本不支援的資料表，請先更新 App');
 // Validate V2.5 additions before committing any restored records or photo bytes.
 for(const p of data.pets){
  for(const [key,max] of [['breed',80],['allergies',500],['care_notes',2000]])if(p[key]!=null&&(typeof p[key]!=='string'||p[key].length>max))throw Error('毛孩健康欄位格式不正確');
  if(p.profile_details!=null){const d=p.profile_details;validateAgeEstimate(d.age_estimate,d.stopped_on);validateMemorialWords(d.memorial_words);validateEmergency(d.emergency);parseProfileExtra({profile_color:d.color,joined_label:d.joined_label,profile_memo:d.memo,stopped_on:d.stopped_on||'',joined_on:p.joined_on,birthday:p.birthday});}
  if(p.sex!=null&&!['male','female'].includes(p.sex)||p.neutered!=null&&typeof p.neutered!=='boolean')throw Error('毛孩健康欄位格式不正確');
 }
 for(const m of data.medications){
  if(m.repeat_kind!=null&&!['daily','every_n_days','weekly','once'].includes(m.repeat_kind))throw Error('用藥排程格式不正確');
  for(const key of ['start_on','end_on'])if(m[key]!=null&&!validDate(m[key]))throw Error('用藥日期格式不正確');
  if(m.start_on&&m.end_on&&m.end_on<m.start_on)throw Error('用藥最後一天早於開始日期');
  if(m.dose_pattern!=null){validateDosePattern(m.dose_pattern);if(!validDate(m.start_on))throw Error('週期用藥需要開始日期');}
  if(m.dose_times!=null&&(!Array.isArray(m.dose_times)||!m.dose_times.length||m.dose_times.length>3||m.dose_times.some(t=>typeof t!=='string'||!TIME_RE.test(t))))throw Error('用藥時段格式不正確');
  if(m.alarm_offsets!=null&&(!Array.isArray(m.alarm_offsets)||!m.alarm_offsets.length||m.alarm_offsets.length>2||m.alarm_offsets.some(n=>!Number.isInteger(n)||n<0||n>10080)))throw Error('用藥提醒格式不正確');
 }
 const doseKeys=new Set();
 for(const l of data.medication_logs){
  if(!validDate(l.dose_on)||!['taken','skipped'].includes(l.status)||l.dose_time!=null&&(typeof l.dose_time!=='string'||!TIME_RE.test(l.dose_time)))throw Error('用藥打卡格式不正確');
  if(l.note!=null&&(typeof l.note!=='string'||l.note.length>200))throw Error('用藥紀錄備註格式不正確');
  if(l.given_at!=null){const at=typeof l.given_at==='string'?Date.parse(l.given_at):NaN,base=Date.parse(l.dose_on+'T00:00:00Z');if(l.status!=='taken'||!Number.isFinite(at)||at<base-86400000||at>base+3*86400000)throw Error('用藥實際給藥時間格式不正確')}
  const key=JSON.stringify([l.medication_id,l.dose_on,l.dose_time||'']);
  if(doseKeys.has(key))throw Error('同一用藥時段有重複打卡');
  doseKeys.add(key);
 }
 const mediaOwners=new Map(data.media_assets.map(row=>[row.id,row.pet_id]));
 for(const pet of data.pets)if(pet.avatar_media_id!=null&&mediaOwners.get(pet.avatar_media_id)!==pet.id)throw Error('毛孩大頭照與照片紀錄不一致');
 if(manifest.photos.length!==data.media_assets.length||manifest.photos.length>500)throw Error('照片清單與紀錄數量不符');
 const photoMap=new Map(),used=new Set();
 for(const photo of manifest.photos){
  if(!photo||typeof photo!=='object'||typeof photo.media_id!=='string'||used.has(photo.media_id))throw Error('照片備份清單重複或格式錯誤');
  used.add(photo.media_id);photoMap.set(photo.media_id,photo);
 }
 const restorePhotos=[];
 for(const m of data.media_assets){
  const p=photoMap.get(m.id);
  const types={'image/jpeg':['jpg'],'image/png':['png'],'image/webp':['webp']};
  if(!p||!Object.hasOwn(types,m.mime_type)||p.mime_type!==m.mime_type||!Number.isSafeInteger(p.size_bytes)||p.size_bytes>5242880||p.size_bytes<1||m.size_bytes!==p.size_bytes||m.object_path!=='local:'+m.id)throw Error('照片資訊無法通過檢查');
  const expected='photos/'+m.id+'.'+types[m.mime_type][0];
  if(p.file!==expected||!files.has(expected))throw Error('ZIP 中缺少預期的照片檔案');
  const b=files.get(expected);
  if(b.length!==p.size_bytes)throw Error('照片大小與紀錄不符');
  const png=b.length>=8&&[137,80,78,71,13,10,26,10].every((x,i)=>b[i]===x);
  const jpeg=b.length>=3&&b[0]===255&&b[1]===216&&b[2]===255;
  const webp=b.length>=12&&String.fromCharCode(...b.subarray(0,4))==='RIFF'&&String.fromCharCode(...b.subarray(8,12))==='WEBP';
  if(!(m.mime_type==='image/png'&&png||m.mime_type==='image/jpeg'&&jpeg||m.mime_type==='image/webp'&&webp))throw Error('照片格式與副檔名不符');
  restorePhotos.push({id:m.id,blob:new Blob([b],{type:m.mime_type})});
 }
 const restoreDocs=[];
 if(manifest.documents!==undefined){
  const ds=manifest.documents,seen=new Set(),perPet=new Map();
  if(!Array.isArray(ds)||!ds.length||ds.length>100)throw Error('備份的文件清單格式不正確');
  for(const d of ds){
   if(!validDocMeta(d)||!petIds.has(d.pet_id)||seen.has(d.id)||ids.has(d.id))throw Error('備份的文件資訊不正確或不屬於備份裡的毛孩');
   seen.add(d.id);perPet.set(d.pet_id,(perPet.get(d.pet_id)||0)+1);if(perPet.get(d.pet_id)>DOC_MAX_PER_PET)throw Error('備份的文件數量超過上限');
   const name='documents/'+d.id+'.'+DOC_MIMES[d.mime_type],b=files.get(name);
   if(!b||b.length!==d.size_bytes)throw Error('ZIP 中缺少文件原檔，或大小與紀錄不符');
   if(sniffDocMime(b)!==d.mime_type)throw Error('文件內容與格式不符');
   restoreDocs.push({meta:{...d},id:d.id,mime:d.mime_type,bytes:b});
  }
 }
 if(files.size!==restorePhotos.length+restoreDocs.length+1)throw Error('ZIP 包含多餘的非備份檔案');
 const groups=manifest.groups===undefined?[]:validateBackupGroups(manifest.groups,petIds);
 const preferences=manifest.preferences===undefined?null:validateBackupPreferences(manifest.preferences,data.pets);
 const customTrackers=manifest.custom_trackers===undefined?null:CT.toPortable(CT.fromPortable(manifest.custom_trackers,data.pets.map(p=>p.id)),data.pets.map(p=>p.id));
 if(customTrackers&&!customTrackers.pets.length)throw Error('自訂追蹤備份區塊沒有項目或紀錄');
 return {data,restorePhotos,groups,restoreDocs,preferences,customTrackers};

}

async function photosTransaction(photos,method){
 const rows=method==='add'
  ?await Promise.all(photos.map(async photo=>({id:photo.id,image:await imageForStorage(photo.blob)})))
  :photos;
 const db=await idb();
 return new Promise((resolve,reject)=>{
  const tx=db.transaction('images','readwrite'),store=tx.objectStore('images');
  for(const row of rows){
   if(method==='add')store.add(row.image,row.id);
   else store.delete(row.id);
  }
  tx.oncomplete=()=>{db.close();resolve()};
  tx.onabort=()=>{const error=tx.error;db.close();reject(error||Error('照片還原交易失敗，未保存任何新照片'))};
  tx.onerror=()=>{};
 });
}

// PD-20-09: optional password encryption for full backups. AES-256-GCM, key from PBKDF2-SHA256 (600,000 rounds,
// random 16-byte salt, random 12-byte IV). The password is never stored in the file, the app or any storage;
// a lost password cannot be recovered. The outer file stays a ZIP so the Files app shows a README.
const BACKUP_ENC_SCHEMA='pawdays-encrypted-backup',BACKUP_KDF_ROUNDS=600000,backupPasswords=new WeakMap();
const b64=bytes=>{let s='';for(let i=0;i<bytes.length;i++)s+=String.fromCharCode(bytes[i]);return btoa(s)},unb64=text=>Uint8Array.from(atob(String(text)),c=>c.charCodeAt(0));
function checkBackupPassword(pw){pw=String(pw||'');if(pw.length<8||pw.length>128)throw Error(uiCopy('備份密碼需要 8 到 128 個字元','Backup password must be 8 to 128 characters.'));return pw}
async function backupKey(pw,salt,rounds,usage){
 if(!globalThis.crypto?.subtle)throw Error(uiCopy('這個瀏覽器不支援加密，請改用 iPhone Safari 或新版瀏覽器','This browser cannot encrypt; please use Safari on iPhone or a current browser.'));
 const base=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 return crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',salt,iterations:rounds},base,{name:'AES-GCM',length:256},false,[usage]);
}
async function encryptBackupBlob(blob,password){
 const pw=checkBackupPassword(password),salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
 const key=await backupKey(pw,salt,BACKUP_KDF_ROUNDS,'encrypt');
 const payload=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},key,new Uint8Array(await blob.arrayBuffer())));
 const header={schema:BACKUP_ENC_SCHEMA,version:1,cipher:'AES-256-GCM',kdf:'PBKDF2-SHA256',iterations:BACKUP_KDF_ROUNDS,salt:b64(salt),iv:b64(iv),created_at:new Date().toISOString()};
 const e=new TextEncoder();
 return window.PawDaysBackup.zip([{name:'pawdays-encrypted.json',data:e.encode(JSON.stringify(header,null,2))},
  {name:'README.txt',data:e.encode('這是 PawDays 加密備份。請在 PawDays「還原本機 ZIP 備份」選取這個檔案並輸入備份密碼。\n密碼沒有存在任何地方，遺失就無法還原。\nThis is an encrypted PawDays backup. Restore it in PawDays with its password. The password is not stored anywhere; if it is lost, the backup cannot be opened.\n')},
  {name:'payload.bin',data:payload}]);
}
async function decryptBackupFiles(files,password){
 let header;try{header=JSON.parse(new TextDecoder().decode(files.get('pawdays-encrypted.json')))}catch{throw Error(uiCopy('加密備份的說明資料損毀','The encrypted backup header is damaged.'))}
 if(header?.schema!==BACKUP_ENC_SCHEMA||header.version!==1||header.cipher!=='AES-256-GCM'||header.kdf!=='PBKDF2-SHA256'||!Number.isInteger(header.iterations)||header.iterations<100000||header.iterations>5000000)throw Error(uiCopy('不支援這個加密備份版本','This encrypted backup version is not supported.'));
 const payload=files.get('payload.bin');if(!payload)throw Error(uiCopy('加密備份缺少資料','The encrypted backup has no data.'));
 if(!password)throw Error(uiCopy('這份備份已加密，請輸入備份密碼','This backup is encrypted. Please enter its password.'));
 let salt=null,iv=null;try{salt=unb64(header.salt);iv=unb64(header.iv)}catch{}
 if(salt?.length!==16||iv?.length!==12)throw Error(uiCopy('加密備份的說明資料損毀','The encrypted backup header is damaged.'));
 const key=await backupKey(String(password),salt,header.iterations,'decrypt');
 try{return new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv},key,payload))}
 catch{throw Error(uiCopy('密碼不正確，或檔案已損毀；沒有讀取任何資料','Wrong password or damaged file. Nothing was read.'))}
}
function backupPasswordField(kind){return '<label class="field" for="'+kind+'-password">'+esc(uiCopy('備份密碼（只有加密備份需要）','Backup password (encrypted backups only)'))+'</label><input class="input" id="'+kind+'-password" type="password" name="archive_password" autocomplete="off" maxlength="128">'}
function backupEncryptSection(){
 return '<p class="smallprint" data-backup-unencrypted>'+esc(uiCopy('🔓 這份備份沒有加密：任何拿到檔案的人都能看到日記與照片。','🔓 This backup is not encrypted: anyone with the file can read the diary and photos.'))+'</p>'+
  '<details class="backup-encrypt"><summary>'+esc(uiCopy('🔒 改存成加密備份（需要設定密碼）','🔒 Save an encrypted copy instead (needs a password)'))+'</summary>'+
  '<form data-form="encryptBackup"><p class="smallprint">'+esc(uiCopy('密碼不會存在 App、檔案或任何地方。忘記密碼就無法還原，PawDays 也救不回來。','The password is not stored in the app, the file or anywhere else. If you forget it, the backup cannot be restored, not even by PawDays.'))+'</p>'+
  '<label class="field" for="encrypt-password">'+esc(uiCopy('備份密碼（8 字元以上）','Backup password (8+ characters)'))+'</label><input class="input" id="encrypt-password" type="password" name="password" autocomplete="new-password" minlength="8" maxlength="128" required>'+
  '<label class="field" for="encrypt-confirm">'+esc(uiCopy('再輸入一次','Enter it again'))+'</label><input class="input" id="encrypt-confirm" type="password" name="confirm" autocomplete="new-password" minlength="8" maxlength="128" required>'+
  '<button class="button wide" type="submit">'+esc(uiCopy('建立加密備份','Create encrypted backup'))+'</button></form></details>';
}
async function encryptPreparedBackup(v){
 const prepared=meta.preparedBackup;if(!prepared?.url)throw Error(uiCopy('請先重新建立完整備份','Please create the full backup again first.'));
 if(String(v.password||'')!==String(v.confirm||''))throw Error(uiCopy('兩次輸入的密碼不一樣','The two passwords do not match.'));
 checkBackupPassword(v.password);
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 meta.exporting=true;
 try{
  const source=prepared.file||await (await fetch(prepared.url)).blob();
  const encrypted=await encryptBackupBlob(source,v.password);
  if(meta.preparedBackup!==prepared)throw Error(uiCopy('備份已改變，請重新建立','The backup changed; please create it again.'));
  const filename=prepared.filename.replace(/\.zip$/i,'')+'-encrypted.zip';
  discardPreparedBackup();
  const url=URL.createObjectURL(encrypted),file=typeof File!=='undefined'?new File([encrypted],filename,{type:'application/zip'}):null;
  let shareable=false;try{shareable=Boolean(file&&navigator.canShare?.({files:[file]})&&typeof navigator.share==='function')}catch{}
  meta.preparedBackup={url,file,filename,shareable,ownerId:prepared.ownerId,mode:prepared.mode,encrypted:true};
  modal(uiCopy('加密備份已準備好','Encrypted backup ready'),
   '<div class="card-note" data-backup-encrypted>'+esc(uiCopy('🔒 已用你的密碼加密（AES-256）。還原時需要同一個密碼；密碼遺失就無法打開。','🔒 Encrypted with your password (AES-256). Restoring needs the same password; if it is lost, the file cannot be opened.'))+'</div>'+
   (shareable?'<button class="button wide" data-action="sharePreparedBackup">📱 '+esc(uiCopy('用 iPhone 分享功能儲存到「檔案」','Save to Files with iPhone Share'))+'</button>':'')+
   '<a class="button wide backup-save-link" href="'+esc(url)+'" download="'+esc(filename)+'">⬇️ '+esc(uiCopy('下載加密備份','Download encrypted backup'))+'</a>'+
   '<p class="smallprint">'+esc(uiCopy('建議另外把密碼記在安全的地方（例如密碼管理 App）。','Keep the password somewhere safe, such as a password manager.'))+'</p>');
  toast(uiCopy('加密備份已準備好，請點選儲存按鈕','Encrypted backup ready; tap the save button.'),'success');
 }finally{meta.exporting=false}
}
async function readGuestBackupFile(file){
 if(!file||typeof file.arrayBuffer!=='function'||file.size>60*1024*1024||file.size<22||!/\.zip$/i.test(file.name))throw Error('請選擇 60 MB 以下的 PawDays 原始 ZIP 備份');
 let files=window.PawDaysBackup.readZip(new Uint8Array(await file.arrayBuffer()));
 if(files.has('pawdays-encrypted.json')){
  files=window.PawDaysBackup.readZip(await decryptBackupFiles(files,backupPasswords.get(file)));
  if(files.has('pawdays-encrypted.json'))throw Error(uiCopy('備份不可重複加密','A backup cannot be encrypted twice.'));
 }else if(files.has('payload.bin')||files.has('README.txt'))throw Error(uiCopy('備份檔案格式不正確','The backup file format is not valid.'));
 return inspectGuestArchive(files);
}

function restoreDocumentFiles(rows){
 // Restore inserts only: a leftover file with the same ID must not be overwritten.
 return docTx('readwrite',store=>{for(const row of rows)store.add({type:row.mime,bytes:row.bytes},row.id)});
}

async function restoreGuestArchive(file,options={}){return withCustomTrackerLock(()=>restoreGuestArchiveLocked(file,options))}
async function restoreGuestArchiveLocked(file,options={}){
 if(meta.mode!=='guest'||meta.user)throw Error('只能在本機試用模式匯入；雲端帳號不會受到影響');
 if(meta.restoring)throw Error('正在執行備份還原');
 await refreshCustomTrackers('guest',null);
 if(meta.mode!=='guest'||meta.user)throw Error('帳號已切換，已停止還原');
 const customState=await customStoredState(),customBefore=customState.raw,empty=()=>TABLES.every(t=>!meta.state[t].length)&&!meta.activeWalk&&!meta.walkSeconds;
 if(!empty()||customHasData())throw Error('為保護現有紀錄，只能還原到沒有任何紀錄的空白本機試用環境');
 const initial=backupStorageSnapshot([STORE_KEY,PET_GROUP_KEY,DOC_KEY]),previous=initial.get(STORE_KEY);
 if(options.initial&&!backupStorageMatches(options.initial)||options.customInitial!==undefined&&options.customInitial!==customBefore||options.customInitialEpoch!==undefined&&options.customInitialEpoch!==customState.epoch)throw Error('檢查備份期間本機資料已變更，請重新確認');
 meta.restoring=true;
 try{
  if(previous){let old;try{old=JSON.parse(previous)}catch{throw Error('本機已經有其他資料，拒絕覆蓋')}
   if(!old||!old.state||TABLES.some(t=>['health_observations','care_routines'].includes(t)&&old.state[t]===undefined?false:!Array.isArray(old.state[t])||old.state[t].length))throw Error('已有本機資料，拒絕覆蓋');
  }
  const {data,restorePhotos,groups,restoreDocs,preferences,customTrackers}=await readGuestBackupFile(file),customAfter=customTrackers?JSON.stringify(CT.fromPortable(customTrackers,data.pets.map(p=>p.id))):null;
  const guardsAfter=customState.deleted.filter(id=>!data.pets.some(p=>p.id===id));
  const content=JSON.stringify({state:data,currentPet:data.pets[0]?.id||null});if(content.length>2*1024*1024)throw Error('紀錄過大，無法安全還原');
  const writes=new Map([[STORE_KEY,content],[PET_GROUP_KEY,groups.length?JSON.stringify({version:1,groups,batches:[]}):null],[DOC_KEY,restoreDocs.length?JSON.stringify({version:1,docs:restoreDocs.map(d=>d.meta)}):null]]);
  if(options.applyPreferences){if(!preferences)throw Error('這份備份沒有可套用的本機偏好');for(const [key,value]of backupPreferenceWrites(preferences,data.pets))writes.set(key,value)}
  const before=backupStorageSnapshot(writes.keys()),scopeAlive=()=>meta.mode==='guest'&&!meta.user&&empty();
  if(!scopeAlive()||!backupStorageMatches(initial)||await customStoredRaw()!==customBefore)throw Error('本機資料或帳號已變更，為避免覆蓋而停止匯入');
  if(options.review){const review=options.review;if(review.file!==file||review.scope!==JSON.stringify([meta.mode,meta.user?.id||null])||review.customRaw!==customBefore||review.customEpoch!==customState.epoch||[...before].some(([key,value])=>!review.storage.has(key)||review.storage.get(key)!==value))throw Error('預覽後本機資料或偏好已變更，請重新檢查備份')}
  let photosSaved=false,docsSaved=false,customSaved=false;const applied=new Map();
  const store=(key,value)=>{if(value===null)localStorage.removeItem(key);else localStorage.setItem(key,value)};
  const assertUnchanged=async()=>{if(!scopeAlive()||!backupStorageMatches(before)||await customStoredRaw()!==customBefore)throw Error('還原期間本機資料、偏好或帳號已改變，已停止匯入');if(!scopeAlive()||!backupStorageMatches(before))throw Error('還原期間帳號或本機資料已改變')};
  try{
   await assertUnchanged();if(restorePhotos.length){await photosTransaction(restorePhotos,'add');photosSaved=true}
   await assertUnchanged();if(restoreDocs.length){await restoreDocumentFiles(restoreDocs);docsSaved=true}
   await assertUnchanged();
   if(location.origin!=='null'){await replaceCustomSnapshot(customAfter,customBefore,{before:customState.deleted,after:guardsAfter,epochBefore:customState.epoch,epochAfter:customState.epoch+1});customSaved=true}
   if(!scopeAlive()||!backupStorageMatches(before))throw Error('保存前本機資料或帳號已變更');
   for(const [key,value]of writes){if(before.get(key)===value)continue;applied.set(key,value);store(key,value)}
   if(!scopeAlive()||!backupStorageMatches(writes)||await customStoredRaw()!==customAfter)throw Error('保存期間本機資料或偏好已被其他操作變更');
   if(!scopeAlive()||!backupStorageMatches(writes))throw Error('保存期間帳號或本機資料已變更');
  }catch(error){
   let rollbackFailed=false;
   for(const [key,value]of [...applied].reverse())try{if(localStorage.getItem(key)===value)store(key,before.get(key));else if(localStorage.getItem(key)!==before.get(key))rollbackFailed=true}catch{rollbackFailed=true}
   if(customSaved)try{await replaceCustomSnapshot(customBefore,customAfter,{before:guardsAfter,after:customState.deleted,epochBefore:customState.epoch+1,epochAfter:customState.epoch})}catch{rollbackFailed=true}
   if(docsSaved)try{await docDeleteMany(restoreDocs.map(d=>d.id))}catch{rollbackFailed=true}
   if(photosSaved)try{await photosTransaction(restorePhotos,'delete')}catch{rollbackFailed=true}
   if(rollbackFailed)throw Error('還原中斷，部分本機資料未能復原或已被其他操作更改。請保留 ZIP，勿清除原始資料。');
   const message=error.name==='ConstraintError'?'本機已有同編號的附件，為避免覆蓋已停止。請保留 ZIP，改用另一個全新的本機環境':error.name==='QuotaExceededError'?'本機儲存空間不足，請保留 ZIP 並先整理裝置空間':error.message||'本機保存失敗';
   throw Error(message+'；整份備份未還原');
  }
  meta.state=data;meta.currentPet=data.pets[0]?.id||null;meta.tab='home';close();render();loadLocalAvatars();
  toast('本機紀錄和 '+restorePhotos.length+' 張照片'+(restoreDocs.length?'、'+restoreDocs.length+' 份文件':'')+(groups.length?'、'+groups.length+' 個寵物群組':'')+(customTrackers?'、自訂追蹤項目與歷史':'')+'已還原'+(preferences?(options.applyPreferences?'，本機偏好已套用':'；已保留目前裝置偏好'):''));
 }finally{meta.restoring=false}
}

async function renderLocalPhotos(){
 if(meta.mode!=='guest')return;
 const petId=currentPet()?.id,seq=++meta.photoReadSeq,assets=meta.tab==='gallery'?galleryVisible():[...owned('media_assets')];
 for(const m of assets){
  if(meta.mode!=='guest'||meta.photoReadSeq!==seq||currentPet()?.id!==petId)return;
  if(meta.photoUrls[m.id])continue;
  let blob;
  try{blob=await idbGet(m.id)}catch{continue}
  // IndexedDB reads may resolve after a sign-in, pet change, or second gallery visit.
  // Never surface the previous guest's private photo in the new account.
  if(meta.mode!=='guest'||meta.photoReadSeq!==seq||currentPet()?.id!==petId)return;
  if(blob)meta.photoUrls[m.id]=URL.createObjectURL(blob);
 }
 if(meta.mode==='guest'&&meta.photoReadSeq===seq&&meta.tab==='gallery'&&currentPet()?.id===petId)render();
}
/* PD-21-04: find photo/document bytes left behind when an earlier deletion could not finish.
   Guest only; a key is removed only if it was unreferenced in two separate scans and nothing else is running. */
function idbKeys(dbName,store){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return resolve([]);const req=indexedDB.open(dbName,1);req.onupgradeneeded=()=>req.result.createObjectStore(store);req.onerror=()=>reject(req.error||Error(uiCopy('無法開啟本機資料庫','Could not open on-device storage')));req.onsuccess=()=>{const db=req.result;try{const q=db.transaction(store,'readonly').objectStore(store).getAllKeys();q.onsuccess=()=>{db.close();resolve(q.result.map(String))};q.onerror=()=>{db.close();reject(q.error)}}catch(e){db.close();reject(e)}}})}
async function scanOrphans(){
 if(meta.mode!=='guest'||meta.user)throw Error(uiCopy('只能檢查本機試用資料','Only on-device trial data can be checked'));
 const photoRefs=new Set(meta.state.media_assets.map(m=>m.id)),docRefs=new Set(readDocs().map(d=>d.id));
 const [photos,docs]=await Promise.all([idbKeys('pawdays-v2-photos','images'),idbKeys(DOC_DB,'files')]);
 return {photos:photos.filter(k=>!photoRefs.has(k)),docs:docs.filter(k=>!docRefs.has(k)),totalPhotos:photos.length,totalDocs:docs.length,state:meta.state};
}
async function storageCheckSheet(){
 const r=await scanOrphans();meta.orphanScan={photos:r.photos,docs:r.docs,at:Date.now()};
 const n=r.photos.length+r.docs.length;
 return modal(uiCopy('本機空間檢查','On-device storage check'),'<p class="caption">'+esc(uiCopy('照片原檔 '+r.totalPhotos+' 個、文件原檔 '+r.totalDocs+' 個。只檢查，不會改動任何紀錄。','Photo files: '+r.totalPhotos+'. Document files: '+r.totalDocs+'. This check does not change any record.'))+'</p>'+
  (n?'<div class="card-note" data-orphans="'+n+'">'+esc(uiCopy('找到 '+r.photos.length+' 張照片、'+r.docs.length+' 份文件原檔，沒有任何紀錄在使用（通常是之前刪除時沒清乾淨）。','Found '+r.photos.length+' photo and '+r.docs.length+' document files that no record uses (usually left over from an earlier deletion).'))+'</div><button type="button" class="button danger wide" data-action="orphanClean">'+esc(uiCopy('清除這些未使用的原檔…','Remove these unused files…'))+'</button><p class="smallprint">'+esc(uiCopy('清除前會再檢查一次；正在使用中的照片與文件不會被刪除。建議先做一次完整備份。','The check runs again before removing anything; files still in use are never removed. Make a full backup first.'))+'</p>'
   :'<div class="card-note" data-orphans="0">'+esc(uiCopy('沒有找到未使用的原檔。','No unused files found.'))+'</div>'));
}
async function cleanOrphans(btn){
 if(meta.busy||meta.restoring||meta.exporting)throw Error(uiCopy('目前有其他資料操作進行中，請稍後再試','Another data task is running. Try again later.'));
 const first=meta.orphanScan;if(!first||Date.now()-first.at>10*60000)throw Error(uiCopy('檢查結果已過期，請重新檢查','This check has expired. Run it again.'));
 if(btn&&btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent=uiCopy('再按一次確認清除','Tap again to confirm');return}
 const again=await scanOrphans(),photos=again.photos.filter(k=>first.photos.includes(k)),docs=again.docs.filter(k=>first.docs.includes(k));
 if(meta.busy||meta.restoring||meta.state!==again.state)throw Error(uiCopy('資料在檢查期間有變動，未刪除任何檔案','Data changed during the check. Nothing was removed.'));
 let left=0;for(const id of photos)try{await idbDelete(id)}catch{left++}
 if(docs.length)try{await docDeleteMany(docs)}catch{left+=docs.length}
 meta.orphanScan=null;close();toast(uiCopy('已清除 '+(photos.length+docs.length-left)+' 個未使用的原檔'+(left?'；'+left+' 個未能清除':''),'Removed '+(photos.length+docs.length-left)+' unused files'+(left?'; '+left+' could not be removed':'')),left?'warning':'success');
}
/* PD-21-03: guest "delete everything on this device". Preview counts, recommend a backup first, typed confirmation
   plus a checkbox, refuse while anything is running. Cloud accounts are untouched (account deletion is a separate,
   not-yet-approved server change). */
const ERASE_PHRASE='刪除全部資料';
function guestEraseCounts(){const s=meta.state,records=TABLES.filter(t=>t!=='pets'&&t!=='media_assets').reduce((n,t)=>n+(s[t]||[]).length,0);let docs=0;try{docs=readDocs().length}catch{}
 let keys=0;try{for(let i=0;i<localStorage.length;i++)if(String(localStorage.key(i)||'').startsWith('pawdays'))keys++}catch{}
 return {pets:s.pets.length,records,photos:s.media_assets.length,docs,keys}}
function eraseGuestSheet(){
 if(meta.mode!=='guest'||meta.user)return modal(uiCopy('刪除本機資料','Delete on-device data'),'<div class="card-note" data-erase-cloud>'+esc(uiCopy('你目前登入雲端帳號。這裡只能刪除「本機試用」資料；要刪除雲端帳號，請到「帳號與資料安全」→「刪除雲端帳號」。','You are signed in to a cloud account. Only on-device trial data can be deleted here; to delete your cloud account use Account & data → Delete cloud account.'))+'</div>');
 const c=guestEraseCounts();
 return modal(uiCopy('刪除本機全部資料','Delete all on-device data'),'<p class="caption" data-erase-counts>'+esc(uiCopy('這台裝置上目前有：毛孩 '+c.pets+' 隻、紀錄 '+c.records+' 筆、照片 '+c.photos+' 張、文件 '+c.docs+' 份。',`This device has: ${c.pets} pets, ${c.records} records, ${c.photos} photos, ${c.docs} documents.`))+'</p>'+
  '<div class="card-note">'+esc(uiCopy('刪除後無法復原。建議先下載完整備份，並確認備份檔能打開。雲端帳號（如果有）不受影響。','This cannot be undone. Download a full backup first and check that it opens. Any cloud account is not affected.'))+'</div>'+
  '<button class="button outline wide" type="button" data-action="exportFull">'+esc(uiCopy('先下載完整備份','Download a full backup first'))+'</button>'+
  '<form data-form="eraseGuest"><label class="retention-check"><input type="checkbox" name="understand" value="yes" required><span>'+esc(uiCopy('我了解刪除後無法復原','I understand this cannot be undone'))+'</span></label>'+
  '<label class="field" for="erase-confirm">'+esc(uiCopy('請輸入「'+ERASE_PHRASE+'」確認','Type “'+ERASE_PHRASE+'” to confirm'))+'</label><input class="input" id="erase-confirm" name="confirm_phrase" autocomplete="off" autocapitalize="off" spellcheck="false" required>'+
  '<input type="hidden" name="fingerprint" value="'+esc(eraseFingerprint())+'">'+
  '<button class="button danger wide" type="submit">'+esc(uiCopy('刪除這台裝置上的全部資料','Delete all data on this device'))+'</button></form>');
}
function eraseFingerprint(){const c=guestEraseCounts();return [c.pets,c.records,c.photos,c.docs,(meta.state.pets.map(p=>p.id).join('.'))].join(':')}
function idbClearStore(dbName,store){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return resolve();const req=indexedDB.open(dbName,1);
 req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains(store))req.result.createObjectStore(store)};req.onerror=()=>reject(req.error);
 req.onsuccess=()=>{const db=req.result;if(!db.objectStoreNames.contains(store)){db.close();return resolve()}const tx=db.transaction(store,'readwrite');tx.objectStore(store).clear();tx.oncomplete=()=>{db.close();resolve()};tx.onerror=tx.onabort=()=>{db.close();reject(tx.error||Error('IndexedDB clear failed'))}}})}
async function eraseGuestAll(form,v){return withCustomTrackerLock(async()=>{
 if(meta.mode!=='guest'||meta.user)throw Error(uiCopy('雲端帳號不能在這裡刪除，只能刪除本機試用資料','A cloud account cannot be deleted here.'));
 if(meta.busy||meta.restoring||meta.exporting)throw Error(uiCopy('目前有其他資料操作進行中，請稍後再試','Another data task is running. Try again later.'));
 if(meta.activeWalk||meta.walkSeconds>0||meta.walkSaveAttempt)throw Error(uiCopy('有進行中的活動計時，請先完成或取消','An activity timer is running. Finish or cancel it first.'));
 if(v.understand!=='yes'||String(v.confirm_phrase||'').trim()!==ERASE_PHRASE)throw Error(uiCopy('確認文字不相符，未刪除任何資料','The confirmation text does not match. Nothing was deleted.'));
 if(!form.isConnected||v.fingerprint!==eraseFingerprint())throw Error(uiCopy('資料在確認期間有變動，未刪除任何資料，請重新開啟','Data changed while confirming. Nothing was deleted.'));
 meta.busy=true;const failed=[];
 try{
  for(const [db,store] of [['pawdays-v2-photos','images'],[DOC_DB,'files'],['pawdays-custom-tracker-data-v1','scopes']])try{await idbClearStore(db,store)}catch{failed.push(db)}
  const keys=[];for(let i=0;i<localStorage.length;i++){const k=String(localStorage.key(i)||'');if(k.startsWith('pawdays'))keys.push(k)}
  for(const k of keys)try{localStorage.removeItem(k)}catch{failed.push(k)}
  for(const u of Object.values(meta.photoUrls||{}))try{URL.revokeObjectURL(u)}catch{}
  meta.photoUrls={};meta.guestsPhotos=new Map();meta.state=fresh();meta.currentPet=null;meta.tab='home';
 }finally{meta.busy=false}
 if(failed.length)throw Error(uiCopy('部分資料未能刪除（'+failed.length+' 項），請重新整理後再試一次','Some data could not be deleted ('+failed.length+'). Reload and try again.'));
 try{sessionStorage.setItem('pawdays-erased','1')}catch{}
 close();location.reload();
},true)}
async function deleteGuestPetWithCustomData(form,v){return withCustomTrackerLock(async()=>{
 if(meta.mode!=='guest'||meta.user)throw Error('雲端帳號刪除毛孩尚未開通');
 if(!form.isConnected)throw Error('刪除畫面已關閉，請重新確認');if(meta.guestError)throw Error(meta.guestError);
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 await refreshCustomTrackers('guest',null);const customState=await customStoredState();
 if(meta.mode!=='guest'||meta.user||!form.isConnected)throw Error('帳號或刪除畫面已變更，請重新確認');
 const id=v.petId,pet=meta.state.pets.find(x=>x.id===id);if(!pet)throw Error('找不到這隻毛孩，可能已被刪除');
 if(String(v.confirm_name||'')!==pet.name)throw Error('名字不相符，未刪除任何資料');
 if(v.fingerprint!==petDeletionFingerprint(id))throw Error('紀錄在確認期間有變動，請重新開啟刪除畫面核對');
 if(petHasRunningActivity(id))throw Error('這隻毛孩有進行中或未保存的活動計時，請先完成或取消');
 const originalState=meta.state,originalText=JSON.stringify(meta.state),originalPet=meta.currentPet,photoIds=meta.state.media_assets.filter(m=>m.pet_id===id).map(m=>m.id),docIds=petDocs(id).map(d=>d.id),previousDocs=readDocs();
 const before=backupStorageSnapshot([STORE_KEY,DOC_KEY]),nextState=Object.fromEntries(TABLES.map(t=>[t,meta.state[t].filter(r=>t==='pets'?r.id!==id:r.pet_id!==id)])),nextPet=nextState.pets.some(p=>p.id===originalPet)?originalPet:nextState.pets[0]?.id||null;
 const custom=readCustomTrackers('guest',null);custom.pets=custom.pets.filter(p=>p.pet_id!==id);const customAfter=custom.pets.length?JSON.stringify(CT.validate(custom)):null,deletedAfter=[...new Set([...customState.deleted,id])];
 const applied=new Map(),store=(key,value)=>{applied.set(key,value);if(value===null)localStorage.removeItem(key);else localStorage.setItem(key,value)};
 const alive=()=>meta.mode==='guest'&&!meta.user&&meta.state===originalState&&JSON.stringify(meta.state)===originalText&&meta.currentPet===originalPet;
 let customSaved=false;meta.busy=true;
 try{
  if(location.origin!=='null'){await replaceCustomSnapshot(customAfter,customState.raw,{before:customState.deleted,after:deletedAfter,epochBefore:customState.epoch,epochAfter:customState.epoch+1});customSaved=true}
  if(!alive()||!form.isConnected||!backupStorageMatches(before))throw Error('刪除期間毛孩、帳號或本機資料已改變');
  store(STORE_KEY,JSON.stringify({state:nextState,currentPet:nextPet}));
  if(docIds.length)store(DOC_KEY,JSON.stringify({version:1,docs:previousDocs.filter(d=>d.pet_id!==id)}));
  if(!alive()||!backupStorageMatches(new Map([...before,...applied])))throw Error('刪除期間本機資料已被其他操作更改');
  meta.state=nextState;meta.currentPet=nextPet;
 }catch(error){
  let failed=false;
  for(const [key,value]of [...applied].reverse())try{if(localStorage.getItem(key)===value){const prior=before.get(key);if(prior===null)localStorage.removeItem(key);else localStorage.setItem(key,prior)}else if(localStorage.getItem(key)!==before.get(key))failed=true}catch{failed=true}
  if(customSaved)try{await replaceCustomSnapshot(customState.raw,customAfter,{before:deletedAfter,after:customState.deleted,epochBefore:customState.epoch+1,epochAfter:customState.epoch})}catch{failed=true}
  throw Error(failed?'刪除中斷，部分資料未能復原，請保留原始資料與 ZIP，不要清除瀏覽器':'刪除未完成，原有紀錄已保留：'+(error.message||error));
 }finally{meta.busy=false}
 let leftover=0;for(const mid of photoIds)try{await idbDelete(mid)}catch{leftover++}
 let docLeft=0;if(docIds.length)try{await docDeleteMany(docIds)}catch{docLeft=docIds.length}
 try{localStorage.removeItem('pawdays-retention-plan:'+JSON.stringify(['guest',null,id]))}catch{}
 if(meta.mode==='guest'&&!meta.user){if(form.isConnected)close();meta.tab='home';render();toast('已刪除「'+pet.name+'」'+(leftover?'；有 '+leftover+' 張照片檔未能清除，不影響其他資料':'')+(docLeft?'；有 '+docLeft+' 份文件原檔未能清除，不會再顯示':''),leftover||docLeft?'warning':'success')}
});}

async function handleSubmit(form,submitter=null){const v=Object.fromEntries(new FormData(form));const type=form.dataset.form,p=currentPet();const clean=(k)=>String(v[k]||'').trim();const owner_id=meta.user?.id;const inject=(r)=>owner_id?{...r,owner_id}:r;
if(['customDefinition','customRecord','customState','customHistory','customDay'].includes(type))return handleCustomSubmit(form,v);
const saveCalendar=submitter?.name==='save_intent'&&submitter.value==='calendar';
const saveOrigin={mode:meta.mode,owner:meta.user?.id,petId:p?.id,intent:calendarSeq};
if(type==='retention')return reviewRetentionPlan(form);
if(type==='retentionCloud')return retentionCloudReview(form);
if(type==='retentionRestore')return retentionRestore(form);
if(type==='deleteAccount')return deleteCloudAccount(form);
if(type==='pushPrefs')return pushSavePrefs(form);
if(type==='lostPoster')return lostPoster(form);
if(type==='memorialShare')return memorialShare(form);
if(type==='quickWeight'){
 if(!p||v.petId!==p.id)throw Error(uiCopy("毛孩已切換，請重新開啟體重輸入","The pet has changed. Reopen the weight form."));
 if(!validRecordDate(v.occurred_on))throw Error(uiCopy("請輸入今天或之前的有效日期","Enter a valid date that is today or earlier."));
 const kg=parseWeight(clean('weight_value'),v.weight_unit);
 confirmWeightDifference(form,kg,v.occurred_on);
 const origin={mode:meta.mode,owner:meta.user?.id||null,petId:p.id};
 const row=await write('health_records',inject({pet_id:p.id,kind:'weight',occurred_on:v.occurred_on,note:'體重',weight_kg:kg}));
 if(meta.mode!==origin.mode||(meta.user?.id||null)!==origin.owner||currentPet()?.id!==origin.petId)return;
 meta.quickWeightUndo={...origin,row:{...row}};
 await afterWrite(uiCopy("體重已記錄，可按「復原這筆體重」撤回","Weight recorded. Choose “Undo this weight” to remove this entry."));return;
}
if(type==='anniversaryReminder'){if(v.scope!==anniversaryKey())throw Error('帳號或毛孩已切換');anniversarySpec(v.kind);const ahead=Number(v.ahead);if(!TIME_RE.test(v.reminder_time)||![0,1,3,7].includes(ahead))throw Error('提醒時間或提前天數無效');if(v.enabled&&!anniversarySchedule(v.kind))throw Error('請先填寫紀念日日期');try{localStorage.setItem(anniversaryKey()+':'+v.kind,JSON.stringify({enabled:v.enabled==='on',time:v.reminder_time,ahead}))}catch{throw Error('提醒設定未能保存')}close();render();toast('此紀念日設定已保存；紀念日只提供 App 內提示與行事曆');return}
if(type==='trackerSettings'){if(v.scope!==trackerKey())throw Error('帳號或毛孩已切換');const order=[...form.querySelectorAll('[data-tracker-row]')].map(r=>r.dataset.trackerRow);if(order.length!==6||new Set(order).size!==6||order.some(k=>!Object.hasOwn(OBSERVATIONS,k)))throw Error('卡片順序無效');try{localStorage.setItem(trackerKey(),JSON.stringify({order,hidden:order.filter(k=>!v['show_'+k])}))}catch{throw Error('卡片設定未能保存')}close();render();toast('已保存卡片顯示與順序，歷史紀錄保留');return}
if(type==='locale'){
 if(v.locale_scope!==appearanceScope())throw Error(t('locale.switched'));if(!Object.hasOwn(LOCALES,v.locale_id))throw Error(t('locale.invalid'));
 try{localStorage.setItem('pawdays-locale:'+appearanceScope(),v.locale_id)}catch{throw Error(t('appearance.quota'))}
 close();render();toast(t('locale.saved'));return;
}
if(type==='appearance'){
 if(v.appearance_scope!==appearanceScope())throw Error(t('appearance.scope'));if(!APPEARANCE_MODES.includes(v.appearance_mode)||!ACCENTS.some(([k])=>k===v.appearance_accent)||!SURFACES.some(([k])=>k===v.appearance_surface))throw Error(t('appearance.invalid'));try{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:v.appearance_mode,accent:v.appearance_accent,surface:v.appearance_surface}))}catch{throw Error(t('appearance.quota'))};close();render();toast(t('appearance.saved'));return;
}
if(type==='weightAxis'){
 if(v.scope!==trackerKey())throw Error(uiCopy('帳號或毛孩已切換','The account or pet has changed. Reopen the chart settings.'));
 const prefs=parseWeightAxis(v);
 try{localStorage.setItem('pawdays-weight-axis:'+trackerKey(),JSON.stringify(prefs))}catch{throw Error(uiCopy('圖表設定未能保存，請確認裝置空間','Chart settings could not be saved. Check the available storage on this device.'))};close();render();toast(uiCopy('圖表設定已保存','Chart settings saved.'));return;
}
if(type==='observationTrends'){if(v.scope!==trackerKey())throw Error('帳號或毛孩已切換');return openObservationTrends(v.trend_from,v.trend_to,v.trend_kind,v.trend_metric)}
if(type==='activityPeriod'){if(v.scope!==trackerKey())throw Error('帳號或毛孩已切換');return activityPeriodSummary(v.period_from,v.period_to,v.activity_type)}
if(type==='fundPeriod'){if(v.scope!==trackerKey())throw Error('帳號或毛孩已切換');return fundPeriodSummary(v.period_from,v.period_to)}
if(type==='recordSearch'){if(v.scope!==JSON.stringify([meta.mode,meta.user?.id||'guest']))throw Error('帳號已切換，請重新搜尋');form._searchRows=recordSearchRows(v);form._searchLimit=20;renderRecordSearchResults(form);return}
if(type==='dailyReminder'){
 if(v.reminder_key!==dailyReminderKey())throw Error(uiCopy("帳號或毛孩已切換，請重新開啟提醒設定","The account or pet has changed. Reopen the reminder settings."));
 if(!currentPet()||!TIME_RE.test(v.reminder_time||''))throw Error(uiCopy("請選擇有效提醒時間","Choose a valid reminder time."));
 const kinds=Object.keys(OBSERVATIONS).filter(k=>v['remind_'+k]==='on');if((v.enabled==='on'||submitter?.dataset.withCalendar==='1')&&!kinds.length)throw Error(uiCopy("請至少勾選一個要提醒的項目，或關閉提醒","Select at least one item, or turn off reminders."));
 try{localStorage.setItem(dailyReminderKey(),JSON.stringify({enabled:v.enabled==='on',time:v.reminder_time,kinds}))}catch{throw Error(uiCopy("裝置無法保存提醒設定，設定未套用","This device could not save the reminder settings. No changes were applied."))}
 close();render();pushSchedule(300);toast(uiCopy('提醒設定已保存；','Reminder settings saved. ')+pushStatusText().replace(/。$/,''));if(submitter?.dataset.withCalendar==='1'){try{await openCalendarConfirm('daily')}catch{toast(uiCopy("提醒設定已保存，但行事曆未準備完成；請重新開啟提醒設定再試","Reminder settings saved, but calendar events could not be prepared. Reopen the reminder settings to try again."))}}return;
}
if(type==='observationBatch')return handleAction('observationBatchSave');
if(type==='routine'){if(form._routineScope&&JSON.stringify(form._routineScope)!==JSON.stringify([meta.mode,meta.user?.id||null,p?.id]))throw Error('帳號或毛孩已切換，請重新開啟照護設定');if(!p)throw Error('請先建立毛孩');if(!routinesReady())throw Error('雲端例行照護尚待資料庫升級開通');const id=form.dataset.id||'',original=id?routineRows().find(r=>r.id===id):null;if(id&&!original)throw Error('找不到這個例行照護');const r=parseRoutineForm(v,original);const row=original?await write('care_routines',r,'update',id):await write('care_routines',inject({pet_id:p.id,...r}));await afterWrite(original?'例行照護已更新':'已排程：'+r.title+'，下次 '+mdText(r.next_due_on));if(submitter?.dataset.withCalendar==='1'&&!r.paused){const saved=routineRows().find(x=>x.id===(row?.id||id));if(saved){try{await openCalendarConfirm('routine',saved.id,true)}catch{toast('例行照護已保存，但行事曆未準備完成；請從該項目的提醒按鈕重試')}}}return}
if(type==='doseDetail')return saveDoseDetail(form,v);
if(type==='routineDone'){
 const c=form._routineContext,sheet=form.closest('.modal'),saved=await commitRoutineCompletion(c,String(v.done_on||''),clean('note'));
 await showRoutineCompletion(c,saved,sheet);return;
}
if(type==='observation'||type==='observationDelete'){
 const c=form._observationContext;
 if(!observationContextAlive(c))throw Error('帳號或毛孩已切換，請重新開啟觀察');
 observationFeedback(form,'儲存中，請稍候…');
 const operation=type==='observationDelete'?'delete':c.original?'update':'insert';
 const values=operation==='delete'?{}:parseObservationForm(form,c);
 const photoPlan=operation==='delete'?{files:[],detach:[]}:observationPhotoPlan(form,c);
 const row=await writeObservation(c,values,operation);
 if(!observationContextAlive(c))return;
 const photoWarn=operation==='delete'?'':await applyObservationPhotos(c,row,photoPlan);
 if(!observationContextAlive(c))return;
 if(operation==='insert')meta.observationUndo={...c,original:{...row}};
 else if(meta.observationUndo?.id===c.id)meta.observationUndo=null;
 await afterObservationWrite(c,form,(operation==='delete'?'已撤回這筆觀察':operation==='update'?'觀察已更新':'觀察已記錄，可復原這筆觀察')+photoWarn);return;
}
if(type==='avatarUpload'){
 const pet=meta.state.pets.find(x=>x.id===v.petId);if(!pet||pet.id!==p?.id)throw Error('找不到目前毛孩');
 return beginAvatarCrop(form.querySelector('[name=photo]')?.files?.[0],pet.id);
}
if(type==='activityManual'){
 if(!p)throw Error('請先建立毛孩');if(!v25Ready())throw Error('雲端資料庫尚未升級到 V2.5');
 const kind=Object.hasOwn(ACTIVITY,v.activity_type)?v.activity_type:'walk',minutes=Number(v.minutes),note=clean('note');
 if(!validRecordDate(v.occurred_on)||!TIME_RE.test(v.start_time||''))throw Error('請填寫正確的日期與開始時間');
 if(!Number.isInteger(minutes)||minutes<1||minutes>600)throw Error('時間請填 1 到 600 分鐘');
 if(note.length>500)throw Error('備註請在 500 字內');
 const start=new Date(v.occurred_on+'T'+v.start_time+':00');
 if(!Number.isFinite(start.getTime())||start.getTime()>Date.now())throw Error('開始時間不可晚於現在');
 const end=new Date(start.getTime()+minutes*60000);
 await write('walk_sessions',inject({pet_id:p.id,started_at:start.toISOString(),ended_at:end.toISOString(),duration_seconds:minutes*60,activity_type:kind,entry_mode:'manual',note}));
 await afterWrite(ACTIVITY[kind][1]+'紀錄已補登');return;
}
if(type==='encryptBackup')return encryptPreparedBackup(v);
if(type==='eraseGuest')return eraseGuestAll(form,v);
if(type==='familyPerms')return familySavePerms(form,v);
if(type==='familyTransfer')return familyTransfer(form,v);
if(type==='familyJoin')return familyJoin(form,v);
if(type==='verifyBackup'){
  if(meta.mode!=='guest'||meta.user)throw Error('僅限本機試用模式檢查這類備份');
  if(v.archive_password)backupPasswords.set(v.archive,String(v.archive_password));
  const {data,restorePhotos,groups,restoreDocs,preferences,customTrackers}=await readGuestBackupFile(v.archive);
  if(meta.mode!=='guest'||meta.user)throw Error('帳號已切換，請重新檢查備份');
  const count=backupRecordCount(data,customTrackers);
  modal('備份檔案檢查通過',
   '<div class="card-note">✅ ZIP 結構、CRC、毛孩紀錄關聯、照片檔頭和大小均通過檢查。全程在本機進行，沒有改動目前資料。</div>'+
   '<div class="entry"><strong>毛孩：'+data.pets.length+' 隻</strong></div>'+
   '<div class="entry"><strong>紀錄：'+count+' 筆（日記、健康、記帳等）</strong></div>'+
   '<div class="entry"><strong>照片：'+restorePhotos.length+' 張</strong></div>'+
   (restoreDocs.length?'<div class="entry"><strong>文件：'+restoreDocs.length+' 份</strong></div>':'')+
   (groups.length?'<div class="entry"><strong>寵物群組：'+groups.length+' 個</strong></div>':'')+
   customBackupSummary(customTrackers)+backupPreferencesSummary(preferences,data.pets)+
   '<p class="smallprint">檢查通過不等於已經成功還原，也無法保證檔案永久安全保存。請保留原始 ZIP，實際還原必須在沒有任何紀錄的本機試用環境進行。</p>');
  return;
 }
if(type==='restoreGuest'){
 if(meta.mode!=='guest'||v.accept!=='yes')throw Error('還原前請確認本機試用及資料保護條件');
 const file=form.elements.archive.files[0]||v.archive,initial=backupStorageSnapshot([STORE_KEY,PET_GROUP_KEY,DOC_KEY]),customInitialState=await customStoredState(),customInitial=customInitialState.raw;
 if(v.archive_password&&file)backupPasswords.set(file,String(v.archive_password));
 if(!form._restoreReview){
  const checked=await readGuestBackupFile(file);
  if(meta.mode!=='guest'||meta.user||!form.isConnected||form.elements.archive.files[0]!==file||!backupStorageMatches(initial)||await customStoredRaw()!==customInitial)throw Error('選取的備份、帳號或本機資料已改變，請重新確認');
  if(checked.preferences||checked.customTrackers){showRestoreReview(form,file,checked,customInitial,customInitialState.epoch);return}
 }
 try{await restoreGuestArchive(file,{applyPreferences:v.restore_preferences==='yes',review:form._restoreReview,initial,customInitial,customInitialEpoch:customInitialState.epoch})}
 catch(error){resetRestoreReview(form);throw error}
 return;
}
if(type==='diaryEdit'||type==='healthEdit'){
 const table=type==='diaryEdit'?'diary_entries':'health_records';
 const row=meta.state[table].find(x=>x.id===v.recordId&&x.pet_id===p?.id);
 if(!row)throw Error('找不到目前毛孩的紀錄');
 const note=clean('note')||(type==='diaryEdit'?row.note:(labelKind[v.kind]||'健康紀錄'));
 if(!note||note.length>5000||!validRecordDate(v.occurred_on))throw Error('紀錄內容或日期不正確');
 let update;
 if(type==='diaryEdit'){
  if(!['happy','calm','playful','tired','other'].includes(v.mood))throw Error('日記心情不正確');
  update={occurred_on:v.occurred_on,mood:v.mood,note};
  const file=form.querySelector('[name=photo]')?.files?.[0];
  if(file&&(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5242880))throw Error('照片需為 JPG、PNG 或 WebP 且小於 5 MB');
  await write(table,update,'update',row.id);
  let warn='';if(file)try{await savePhoto(file,row.id,p.id)}catch(e){warn='；照片未成功保存，可重新開啟這篇日記再加入：'+(e?.message||'裝置拒絕保存此圖片')}
  await afterWrite('日記已更新'+warn);return;
 }else{
  const kg=clean('weight_kg')?parseWeight(clean('weight_kg')):null;
  if(!['visit','weight','vaccine','test','other'].includes(v.kind)||kg!==null&&(!Number.isFinite(kg)||kg<=0||kg>=500))throw Error('健康紀錄種類或體重不正確');
  if(v.kind==='weight'&&kg===null)throw Error('體重紀錄需要填寫體重');
  if(kg!==null)confirmWeightDifference(form,kg,v.occurred_on,row.id);
  update={kind:v.kind,occurred_on:v.occurred_on,note,weight_kg:kg,...parseVisit(v)};
 }
 await write(table,update,'update',row.id);await afterWrite('紀錄已更新');return;
}
if(type==='fundEdit'||type==='medicationEdit'){
 const table=type==='fundEdit'?'fund_transactions':'medications';
 const row=meta.state[table].find(x=>x.id===v.recordId&&x.pet_id===p?.id);
 if(!row)throw Error('找不到目前毛孩的紀錄');
 let update;
 if(type==='fundEdit'){
  const amountMinor=fundEditAmountMinor(v.amount,row),note=fundNote(v.kind,v.category||'',v.note);
  if(!Number.isSafeInteger(amountMinor)||amountMinor<1||amountMinor>99999999900||!note||note.length>300||!['deposit','expense'].includes(v.kind)||!validRecordDate(v.occurred_on))throw Error('基金金額、類型或日期不正確');
  update={kind:v.kind,amount_minor:amountMinor,note,occurred_on:v.occurred_on};
 }else{
  if(!['yes','no'].includes(v.active))throw Error('用藥狀態不正確');
  update={...parseMedForm(v,form),active:v.active==='yes'};
 }
 await write(table,update,'update',row.id);if(type==='medicationEdit')await afterMedicationWrite(row.id,saveCalendar,saveOrigin);else await afterWrite('紀錄已更新');return;
}
if(type==='docAdd'||type==='docEdit'){
 if(meta.mode!=='guest')throw Error('雲端帳號的文件保存尚未開通');
 const pet=currentPet(),title=clean('doc_title'),note=clean('doc_note'),date=clean('doc_date'),cat=String(v.doc_category||'');
 if(!pet)throw Error('請先建立毛孩');
 if(!DOC_TYPES.some(([k])=>k===cat))throw Error('請選擇文件類型');
 if(!title||title.length>60)throw Error('文件名稱需為 1～60 字');
 if(note.length>500)throw Error('備註最多 500 字');
 if(date&&!validRecordDate(date))throw Error('文件日期不正確或晚於今天');
 const now=new Date().toISOString();
 if(type==='docEdit'){
  const list=readDocs(),d=list.find(x=>x.id===v.doc_id&&x.pet_id===pet.id);if(!d)throw Error('找不到這份文件，可能已被刪除');
  if((d.updated_at||d.created_at)!==v.doc_rev)throw Error('這份文件剛被修改過，請重新開啟後再編輯');
  Object.assign(d,{category:cat,title,doc_date:date,note,updated_at:now});saveDocs(list);await handleAction('petDocuments');toast('文件資訊已更新');return}
 if(v.pet_id!==pet.id)throw Error('目前毛孩已切換，請重新開啟');
 const file=form.querySelector('[name=doc_file]')?.files?.[0];if(!file)throw Error('請選擇要保存的檔案');
 if(file.size<1||file.size>DOC_MAX_BYTES)throw Error('檔案需小於 10 MB（這份是 '+docSizeText(file.size)+'）；可先壓縮或分成多份');
 const bytes=new Uint8Array(await file.arrayBuffer()),mime=sniffDocMime(bytes);
 if(!mime)throw Error('只支援 PDF、JPG、PNG 或 WebP；這個檔案的內容不是這些格式');
 if(petDocs(pet.id).length>=DOC_MAX_PER_PET)throw Error('這隻毛孩的文件已達上限');
 const d={id:uuid(),pet_id:pet.id,category:cat,title,doc_date:date,note,mime_type:mime,size_bytes:bytes.length,file_name:String(file.name||'').slice(0,120),created_at:now};
 if(mime==='application/pdf'){const n=pdfPageCount(bytes);if(n)d.pages=n}
 await docPutMany([{id:d.id,mime,bytes}]);
 try{const list=readDocs();if(currentPet()?.id!==pet.id||meta.mode!=='guest')throw Error('毛孩或模式已切換，文件未保存');list.push(d);saveDocs(list)}
 catch(e){try{await docDeleteMany([d.id])}catch{}throw e}
 await handleAction('petDocuments');toast('文件已保存');return}
if(type==='petGroup'){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 const d=readPetGroups(),name=clean('group_name'),pets=new Set(meta.state.pets.map(x=>x.id)),members=[...new Set(new FormData(form).getAll('member'))].filter(x=>pets.has(x));
 if(!name||name.length>40)throw Error('群組名稱需為 1～40 字');
 if(members.length<2||members.length>PET_GROUP_MAX_MEMBERS)throw Error('請選 2～10 隻毛孩');
 const gid=clean('group_id');let g=gid?d.groups.find(x=>x.id===gid):null;if(gid&&!g)throw Error('找不到這個群組，可能已被刪除');
 const ordered=meta.state.pets.map(x=>x.id).filter(x=>members.includes(x));if(gid&&readGroupWalk(gid)&&ordered.join(',')!==g.members.join(','))throw Error('這個群組正在計時，計時結束前不能更改成員');
 if(d.groups.some(x=>x.id!==gid&&x.name===name))throw Error('已經有同名的群組');
 if(!g){if(d.groups.length>=PET_GROUP_MAX_GROUPS)throw Error('最多 20 個群組');g={id:uuid()};d.groups.push(g)}
 g.name=name;g.members=ordered;savePetGroups(d);openModal('pets');toast('群組已儲存');return}
if(type==='petGroupDiary'||type==='petGroupFund'||type==='petGroupObs'){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 const d=readPetGroups(),g=d.groups.find(x=>x.id===clean('group_id')),ps=groupPets(g),batch=clean('batch_id');
 if(!g)throw Error('找不到這個群組，可能已被刪除');
 if(g.members.join(',')!==clean('members_sig'))throw Error('群組成員已變動，請關閉後重新開啟再記錄');
 if(!batch||d.batches.includes(batch))throw Error('這批紀錄已經保存過了，不會重複新增');
 if(!validRecordDate(v.occurred_on))throw Error('日期不正確');
 let table,rows;
 if(type==='petGroupObs'){
  const kind=v.kind,spec=Object.hasOwn(OBSERVATIONS,kind)?OBSERVATIONS[kind]:null;if(!spec)throw Error('觀察類型不正確');
  if(!spec.choices.some(([x])=>x===v.status))throw Error('請選擇'+spec.label+'狀態');
  if(!TIME_RE.test(v.event_time||''))throw Error('請填寫事件時間');
  const at=groupObsTime(v.occurred_on,v.event_time);if(!at||at.getTime()>Date.now()+5*60000)throw Error('事件時間不能晚於現在');
  const rawCount=clean('event_count');let count=null;
  if(spec.count){if(v.status==='none')count=0;else if(rawCount){if(!/^\d+$/.test(rawCount)||Number(rawCount)<1||Number(rawCount)>100)throw Error('次數請填 1 至 100 的整數');if(['unobserved','unknown'].includes(v.status))throw Error('未觀察或不確定時不要填次數');count=Number(rawCount)}}
  table='health_observations';const stamp=new Date().toISOString();
  rows=ps.map(x=>validateObservation({pet_id:x.id,kind,status:v.status,occurred_at:at.toISOString(),occurred_on:v.occurred_on,utc_offset_minutes:-at.getTimezoneOffset(),amount:null,unit:null,event_count:count,food_type:'',note:clean('note'),recorded_by:null,revision:1,updated_at:stamp}));
 }else if(type==='petGroupDiary'){
  if(!['happy','calm','playful','tired','other'].includes(v.mood)||!clean('note')||clean('note').length>5000)throw Error('請填寫心情和內容');
  table='diary_entries';rows=ps.map(x=>({pet_id:x.id,occurred_on:v.occurred_on,mood:v.mood,note:clean('note')}));
 }else{
  fundWholeAmount(v.amount);const {split,shares}=groupFundShares(form);if(!['even','first'].includes(split))throw Error('請選擇平均分攤或整筆記在第一隻');
  if(!shares)throw Error('請填寫正確金額；平均分攤時總額不能少於每隻 0.01 元');
  // fundNote() 會把超過 300 字的備註截斷；群組支出先自行檢查，超長就拒絕並保留表單，不靜默存一半。
  const body='群組「'+g.name+'」共同支出 '+formatMoney(Number(v.amount)*100)+(clean('note')?'・'+clean('note'):''),note=fundNote('expense',v.category||'',body);
  if(clean('note').length>200||!note.endsWith(body))throw Error('備註太長，加上群組名稱和分類後超過 300 字；請縮短備註再保存');
  table='fund_transactions';rows=ps.map((x,i)=>({pet_id:x.id,kind:'expense',amount_minor:shares[i],note,occurred_on:v.occurred_on})).filter(r=>r.amount_minor>0);
 }
 const previous=meta.state[table].map(r=>({...r})),now=new Date().toISOString();
 meta.busy=true;try{
  for(const r of rows)meta.state[table].push({...r,id:uuid(),created_at:now});
  saveGuest();
 }catch(e){meta.state[table]=previous;throw Error((e.message||'未能保存')+'；這批紀錄全部未寫入')}finally{meta.busy=false}
 try{savePetGroups({...d,batches:[...d.batches,batch]})}catch{}
 render();close();const savedFor=ps.filter(x=>rows.some(r=>r.pet_id===x.id)).map(x=>x.name);toast(savedFor.length===1?'已記在「'+savedFor[0]+'」':'已為 '+savedFor.join('、')+' 各記一筆');return}
if(type==='petDelete')return deleteGuestPetWithCustomData(form,v);
if(type==='petEdit'){
 const editing=meta.state.pets.find(x=>x.id===v.petId);
 if(!editing)throw Error('找不到要編輯的毛孩');
 const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;
 if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');
 if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');
 if(!validRecordDate(joined))throw Error('收編日不可晚於今天');
 if(birthday&&(!validRecordDate(birthday)||birthday>joined))throw Error('生日不能晚於收編日');
 await write('pets',{name,species:v.species,joined_on:joined,birthday,...parsePetProfile(v)},'update',editing.id);
 await afterWrite('毛孩檔案已更新');return;
}
if(type==='pet'){if(meta.state.pets.length>=2){toast('測試版目前最多建立兩隻毛孩');return}const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');if(!validRecordDate(joined))throw Error('收編日不可晚於今天');if(birthday&&(!validRecordDate(birthday)||birthday>joined))throw Error('生日不能晚於收編日');const row=await write('pets',inject({name,species:v.species,joined_on:joined,birthday,fund_target_minor:1000000,...parsePetProfile(v)}));if(row){meta.currentPet=row.id;await afterWrite('毛孩檔案已建立')}return}
function pawDaysMagicToken(link){
 // Paste-only workaround for Supabase's redirect allowlist or cross-browser iOS
 // handoff. The pasted secret never goes into a URL, storage, log or analytics.
 if(typeof link!=='string'||link.length>4096)throw Error('請貼上登入信的原始安全連結');
 let url,project;
 try{url=new URL(link.trim());project=new URL(config.supabaseUrl)}catch{throw Error('連結格式不正確，請長按郵件中的 Sign in 並選擇複製連結')}
 if(url.protocol!=='https:'||url.origin!==project.origin||url.pathname!=='/auth/v1/verify'||
  url.username||url.password||url.hash)throw Error('這不是目前 PawDays Supabase 專案寄出的驗證連結');
 const tokens=url.searchParams.getAll('token'),types=url.searchParams.getAll('type');
 if(tokens.length!==1||types.length!==1||types[0]!=='magiclink'||
  !/^[a-zA-Z0-9_-]{20,512}$/.test(tokens[0]))throw Error('只接受 PawDays 的 Email Magic Link 一次性登入網址');
 return tokens[0];
}
if(type==='verifyMagicLink'){
 if(meta.mode!=='guest'||!configured)throw Error('目前無法在這個模式驗證登入信');
 if(location.protocol!=='https:'&&location.hostname!=='localhost')throw Error('雲端登入必須透過 HTTPS');
 if(navigator.onLine===false)throw Error('驗證登入信需要網路，請先恢復連線');
 const tokenHash=pawDaysMagicToken(v.magic_link);
 const c=await getClient();
 // Supabase confirms the link server-side and creates a session on THIS origin;
 // never navigate to the old Site URL or trust the unverified redirect_to value.
 let result;
 try{result=await c.auth.verifyOtp({token_hash:tokenHash,type:'magiclink'})}
 catch{throw Error('伺服器無法驗證此一次性連結，可能已過期或被使用')}
 if(result?.error||!result?.data?.session||!result?.data?.user)
  throw Error('驗證未成功。連結可能已使用或過期，請勿反覆點擊舊連結');
 const changed=enterCloudUser(result.data.user);
 if(changed){
  try{await loadCloud()}catch{
   // The one-time link is already consumed; do not misreport a successful
   // authentication as a failed link or invite a duplicate email request.
   close();toast('已成功登入，但雲端紀錄暫時無法讀取；請稍後按「立即重新讀取」');
   return;
  }
 }
 close();toast('已在目前的 PawDays App 完成登入；請確認雲端紀錄');
 return;
}
if(type==='login'){
 if(location.protocol!=='https:'&&location.hostname!=='localhost')throw Error('雲端 Email 登入需透過 HTTPS 網址開啟');
 if(navigator.onLine===false)throw Error('寄送 Email 需要網路');
 if(Date.now()<meta.emailCooldownUntil)throw Error('為避免重複耗用寄信額度，請等待約 '+Math.ceil((meta.emailCooldownUntil-Date.now())/60000)+' 分鐘再重試');
 const address=clean('email').trim();
 if(address.length>254||!address.includes('@'))throw Error('請輸入正確的 Email');
 const c=await getClient();
 const {error}=await c.auth.signInWithOtp({email:address,options:{emailRedirectTo:location.href.split('#')[0].split('?')[0]}});
 if(error){
  if(error.status===429||error.code==='over_email_send_rate_limit'){meta.emailCooldownUntil=Date.now()+10*60*1000;throw Error('Supabase 暫時達到寄送 Email 的額度上限；請稍後再試，不要連續點擊')}
  throw Error('無法寄送 Email，請檢查網路或稍後再試');
 }
 meta.emailCooldownUntil=Date.now()+60000;
 if(emailOtpEnabled){
  meta.pendingOtpEmail=address;
  modal('請輸入六位數驗證碼','<div class="card-note">已送出驗證碼寄送請求，請打開 Email 查看六位數字。<strong>無須點擊任何登入連結。</strong>寄送請求成功不代表信件一定送達。</div>'+emailCodeForm(address));
 }else {close();toast('舊式登入連結已申請；不代表郵件已成功送達')}
 return;
}
if(type==='verifyEmailOtp'){
 if(!emailOtpEnabled||meta.mode!=='guest'||!configured)throw Error('六位數驗證碼尚未啟用，無法驗證');
 if(location.protocol!=='https:'&&location.hostname!=='localhost')throw Error('登入必須使用 HTTPS 網站');
 if(navigator.onLine===false)throw Error('驗證碼登入需要網路連線');
 if(Date.now()<meta.otpPauseUntil)throw Error('輸入次數過多，請稍候再試');
 const address=clean('otp_email').trim(),code=clean('otp_code');
 if(!/^[0-9]{6}$/.test(code)||!address.includes('@')||address.length>254)throw Error('請輸入 Email 與六位數字驗證碼');
 if(meta.pendingOtpEmail&&address.toLowerCase()!==meta.pendingOtpEmail.toLowerCase())throw Error('請使用剛才接收驗證碼的 Email');
 const c=await getClient();
 let result;
 try{result=await c.auth.verifyOtp({email:address,token:code,type:'email'})}catch{throw Error('驗證暫時無法完成，請確認連線並稍後再試')}
 if(result?.error||!result?.data?.session||!result?.data?.user){
  meta.otpFailures++;
  if(meta.otpFailures>=5){meta.otpFailures=0;meta.otpPauseUntil=Date.now()+2*60*1000;throw Error('驗證次數過多，請兩分鐘後再試')}
  throw Error('驗證碼不正確、已使用或已過期。請確認最新郵件中的六位數字');
 }
 meta.pendingOtpEmail='';meta.otpFailures=0;meta.otpPauseUntil=0;
 const changed=enterCloudUser(result.data.user);
 if(changed){
  try{await loadCloud()}catch{close();toast('已成功登入，但雲端紀錄暫時無法讀取；請稍後再試');return}
 }
 close();toast('六位數驗證成功，已登入目前 PawDays App');
 return;
}
if(!p)throw Error('請先建立毛孩檔案');
if(type==='diary'){if(!clean('note'))v.note=(form.querySelector('[name=photo]')?.files?.[0]?'📷 照片回憶':({happy:'今天很開心',calm:'平靜的一天',playful:'活力滿滿的一天',tired:'有點累的一天',other:'今天的小日子'})[v.mood]||'今天的小日子');if(!validRecordDate(v.occurred_on)||!['happy','calm','playful','tired','other'].includes(v.mood)||!clean('note')||clean('note').length>5000)throw Error('請填寫有效的日記日期、心情和內容');const file=form.querySelector('[name=photo]').files[0];if(file&&(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5242880))throw Error('照片需為 JPG、PNG 或 WebP 且小於 5 MB');const row=await write('diary_entries',inject({pet_id:p.id,occurred_on:v.occurred_on,mood:v.mood,note:clean('note')}));if(!row)return;let warn='';if(file)try{await savePhoto(file,row.id,p.id)}catch(e){warn='；照片未成功保存：'+(e?.message||'裝置拒絕保存此圖片，請確認手機儲存空間')}await afterWrite('日記已儲存'+warn);return}
if(type==='health'){if(!clean('note'))v.note=labelKind[v.kind]||'健康紀錄';if(!validRecordDate(v.occurred_on)||!['visit','weight','vaccine','test','other'].includes(v.kind)||!clean('note')||clean('note').length>5000)throw Error('健康紀錄日期、類型或說明不正確');const w=clean('weight_kg')?parseWeight(clean('weight_kg')):null;if(v.kind==='weight'&&w===null)throw Error('體重紀錄需要填寫體重');if(w!==null)confirmWeightDifference(form,w,v.occurred_on);await write('health_records',inject({pet_id:p.id,kind:v.kind,occurred_on:v.occurred_on,note:clean('note'),weight_kg:w,...parseVisit(v)}));await afterWrite(v.kind==='weight'?'體重已保存':'健康紀錄已保存');return}
if(type==='medication'){const med=parseMedForm(v,form);const row=await write('medications',inject({pet_id:p.id,...med,active:true}));if(!row)return;await afterMedicationWrite(row.id,saveCalendar,saveOrigin);return}
if(type==='fundCategoryAdd'||type==='fundCategoryRename'){
 if(v.scope!==fundCategoryKey())throw Error('帳號或毛孩已切換，請重新開啟分類管理');
 if(type==='fundCategoryAdd')addFundCategory(v.category_name);
 else renameFundCategory(Number(v.index),v.old_name,v.category_name);
 fundCategoryManage();return;
}
if(type==='fund'){v.note=fundNote(v.kind,v.category||'',v.note);if(!['deposit','expense'].includes(v.kind)||!validRecordDate(v.occurred_on)||!clean('note')||clean('note').length>300)throw Error('基金紀錄日期、類型或備註不正確');const amt=fundWholeAmount(v.amount);await write('fund_transactions',inject({pet_id:p.id,kind:v.kind,amount_minor:amt*100,note:clean('note'),occurred_on:v.occurred_on}));await afterWrite((v.kind==='deposit'?'已存入 NT$':'已記錄支出 NT$')+amt.toLocaleString('zh-TW'));return}
if(type==='memorialWord'){
 if(!p||!isMemorialPet(p))throw Error('只有紀念模式的毛孩可以留言');if(!memorialWordsEditable(p))throw Error(isSharedPet(p)?'只有主照顧者可以留言':'雲端資料庫版本較舊，暫時不能保存');
 const text=String(v.text||'').replace(/\r\n?/g,'\n').trim();if(!text)throw Error('請先寫下想說的話');if(text.length>MEMORIAL_WORD_MAX)throw Error('每則最多 '+MEMORIAL_WORD_MAX+' 字');
 const list=memorialWords(p);if(list.length>=MEMORIAL_WORDS_MAX)throw Error('留言已達 '+MEMORIAL_WORDS_MAX+' 則，請先刪除較舊的留言');
 const words=[...list,{id:uuid(),text,on:localDate()}];validateMemorialWords(words);
 await write('pets',{profile_details:{...(p.profile_details||{}),memorial_words:words}},'update',p.id);await afterWrite('已留下這句話');return}
if(type==='goal'){const amt=fundWholeAmount(v.goal,true);await write('pets',{fund_target_minor:amt*100},'update',p.id);await afterWrite('儲蓄目標已更新');return}}
/* User-initiated, non-destructive offline preparation. Caches only public App shell, NEVER
   account data, images, Supabase endpoints, URL query parameters or private ZIPs. */
/* PD-23-07: one version string. The offline cache name is the source; sw.js must match (scripts/check_release_consistency.cjs). */
function appVersion(){return OFFLINE_SHELL_CACHE.replace(/^pawdays-app-shell-/,'')}
const OFFLINE_SHELL_CACHE='pawdays-app-shell-v2.6.8-dev-claude-batch8-20261105';
const OFFLINE_PUBLIC_FILES=['index.html','app.js','backup.js','style.css','config.js',
 'manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png'];
async function checkOfflineShell(){
 const tests=[],add=(name,ok,detail='')=>tests.push([name,ok,detail]);
 const safeOrigin=location.protocol==='https:'||['localhost','127.0.0.1'].includes(location.hostname);
 add('HTTPS 安全來源',safeOrigin,safeOrigin?'':'請用原本 HTTPS 測試網址開啟');
 if(!safeOrigin)return tests;
 if(!navigator.onLine){add('目前有網路可準備檔案',false,'請先恢復網路，才能下載缺少的公開程式檔');return tests}
 // A query in the page URL never enters the public cache. The worker stores
 // only hardcoded clean shell URLs, and serves that clean shell on offline navigation.
 // Continue checking even if Safari or a preview URL supplies parameters.
 if(!('serviceWorker' in navigator)){add('瀏覽器支援離線控制',false,'此瀏覽器沒有啟用 Service Worker');return tests}
 if(!('caches' in window)){add('瀏覽器支援離線快取',false,'瀏覽器未提供 Cache Storage');return tests}
 let reg;
 try{
  reg=await navigator.serviceWorker.register('./sw.js',{scope:'./'});
  await Promise.race([
   navigator.serviceWorker.ready,
   new Promise((_,reject)=>setTimeout(()=>reject(Error('註冊逾時')),10000))
  ]);
  add('離線控制程式已安裝',Boolean(reg.active),reg.active?'':'尚未啟用，請在連線狀態重新整理並再試一次');
 }catch(e){add('離線控制程式已安裝',false,'Safari 無法啟用：'+(e?.message||'未知錯誤'));return tests}
 let count=0,errors=[];
 const base=new URL('./',location.href);
 try{
  const cache=await caches.open(OFFLINE_SHELL_CACHE);
  for(const file of OFFLINE_PUBLIC_FILES){
   const url=new URL(file,base).href;
   try{
    if(!(await cache.match(url)))await cache.add(new Request(url,{credentials:'same-origin',cache:'reload'}));
    if(await cache.match(url))count++;
   }catch(e){errors.push(file+': '+(e?.message||'讀取失敗'))}
  }
  add('公開程式檔快取 '+count+'/'+OFFLINE_PUBLIC_FILES.length,count===OFFLINE_PUBLIC_FILES.length,
   errors.length?errors.slice(0,2).join('；'):'');
 }catch(e){add('公開程式檔快取',false,'瀏覽器無法使用儲存空間：'+(e?.message||'未知錯誤'))}
 const controlled=Boolean(navigator.serviceWorker.controller);
 add('目前頁面已受離線控制',controlled,controlled?'':'首次安裝可能需連線重新整理一次，再回來檢查');
 return tests;
}
async function handleAction(action,id,slot,viewDay){
if(viewDay&&viewDay!==localDate()&&['dose','routineDone'].includes(action)){render();if(meta.modal==='今日待辦')refreshTodayTasksModal();toast('日期已改變，已更新今天的待辦；請核對後再操作');return}
if(['shareCareText','copyCareHandoff','prepareCareDocument'].includes(action))assertShareSheet();
if(action==='prepareCareDocument')return prepareCareDocument();
if(action==='applyShareFilter')return applyShareSelection(document.querySelector('.modal'));
if(action==='keepShareEdits'){const sheet=document.querySelector('.modal');if(!shareSheetAlive(sheet))throw Error('毛孩或帳號已切換');sheet.querySelectorAll('[data-share-part]').forEach(c=>c.checked=sheet._share.applied.includes(c.dataset.sharePart));sheet._share.pending=false;sheet.querySelector('[data-share-warning]')?.remove();lockShareButtons(sheet,!sheet.querySelector('#care-handoff-text').value.trim());return}

if(action==='editProfileColor')return openProfileEditor('color');
if(action==='editJoinedLabel')return openProfileEditor('label');
if(action==='cancelProfileEditor')return closeProfileEditor();
if(action==='applyProfileEditor')return applyProfileEditor();
if(action==='profileColorPreset')return syncProfileColor(id);
if(action==='clearRainbowDate'){const input=document.querySelector('form[data-form=petEdit] [name=stopped_on]');if(input){input.value='';input.dispatchEvent(new Event('input',{bubbles:true}));toast('已清除日期，請儲存修改')}return}
if(action==='healthAssessment')return openHealthAssessment();
if(action==='observationTrends')return openObservationTrends();
if(action==='observationTrendRange'){const f=document.querySelector('form[data-form=observationTrends]');if(!['7','30'].includes(id)||f?.elements.scope.value!==trackerKey())throw Error('請重新開啟趨勢');return openObservationTrends(addDays(localDate(),1-Number(id)),localDate(),f.elements.trend_kind.value,f.elements.trend_metric.value)}
if(action==='weightAxis')return weightAxisModal();
if(action==='language')return languageModal();
if(action==='appearance')return appearanceModal();
if(action==='retentionSettings')return retentionModal();
if(action==='confirmRetentionPlan')return confirmRetentionPlan();
if(action==='editRetentionPlan'){const form=document.querySelector('form[data-form=retention],form[data-form=retentionCloud]');if(form){syncRetentionForm(form,true);form.elements.method.focus()}return}
if(action==='assessmentFilter')return openHealthAssessment(document.querySelector('[name=assessment_from]')?.value,document.querySelector('[name=assessment_to]')?.value);
if(action==='dailyReminder')return dailyReminderModal();
if(action==='dailyMissing')return dailyMissingModal();
if(action==='dailyReminderCalendar')return openCalendarConfirm('daily');
if(action==='recordSearch')return recordSearchModal();
if(action==='searchMore'){const form=document.querySelector('form[data-form=recordSearch]');if(form){form._searchLimit=(form._searchLimit||20)+20;renderRecordSearchResults(form)}return}
if(action==='searchOpen'){const form=document.querySelector('form[data-form=recordSearch]'),r=form?._searchRows?.[Number(id)];if(!r||form.elements.scope.value!==JSON.stringify([meta.mode,meta.user?.id||'guest']))throw Error('帳號已切換，請重新搜尋');changePet(r.petId);if(currentPet()?.id!==r.petId)throw Error('請先完成或取消活動，再切換毛孩');if(r.action)return r.action==='editObservation'?observationForm(meta.state.health_observations.find(x=>x.id===r.id).kind,r.id):openModal(r.action,r.id);close();meta.tab=r.type==='photo'?'gallery':'walk';render();if(r.type==='photo'){if(meta.mode==='guest')await renderLocalPhotos();else await refreshGalleryPhotos()}return}
if(action==='anniversarySettings')return anniversarySettings(id);
if(action==='anniversaryCalendar'){anniversarySpec(id);return openCalendarConfirm('anniversary-'+id)}
if(action.startsWith('custom'))return customAction(action,id);
if(action==='trackerSettings')return trackerSettings();
if(action==='trackerMoveUp'||action==='trackerMoveDown'){const form=document.querySelector('form[data-form=trackerSettings]'),row=form?.querySelector('[data-tracker-row="'+id+'"]');if(!row)return;if(action==='trackerMoveUp'&&row.previousElementSibling?.dataset.trackerRow)row.previousElementSibling.before(row);else if(action==='trackerMoveDown'&&row.nextElementSibling?.dataset.trackerRow)row.nextElementSibling.after(row);return}
if(action==='fundCategoryManage')return fundCategoryManage();
if(action==='fundCategoryRename')return fundCategoryRenameModal(Number(id));
if(action==='fundCategoryToggle'){
 const index=Number(id),cats=customFundCategories();if(!Number.isSafeInteger(index)||!cats[index])throw Error('分類已變更，請重新開啟管理');
 cats[index].active=!cats[index].active;saveFundCategories(cats);return fundCategoryManage();
}
if(action==='fundPeriod')return fundPeriodSummary();
if(action==='fundMore'){if(meta.tab!=='fund'||!currentPet())return;meta.fundPageLimit=fundPageLimit()+20;render();return}
if(action==='anniversaryToggle'){const key=anniversaryKey();try{localStorage.setItem(key,localStorage.getItem(key)==='hide'?'show':'hide')}catch{throw Error('裝置無法保存顯示設定')}render();return}
if(action==='petProfile')return openModal('editPet',id);
if(action==='memoryDay'){if(!validDate(id))throw Error('日期格式不正確');meta.memoryDate=id;meta.memoryMonth=id.slice(0,7);render();return}
if(action==='memoryMonth'){if(!['-1','1'].includes(id))throw Error('月份操作不正確');return changeMemoryMonth(Number(id))}
if(action==='memoryToday'){meta.memoryDate=localDate();meta.memoryMonth=localDate().slice(0,7);render();return}
if(action==='quickWeight')return quickWeightForm();
if(action==='weightRange'){if(!['7','30','all'].includes(id))throw Error('日期範圍不正確');meta.weightRange=id;render();return}
if(action==='weightRepeat'){
 const form=document.querySelector('form[data-form=quickWeight]'),last=weightRecords().at(-1);
 if(!form||!last||form.elements.petId.value!==currentPet()?.id)throw Error('找不到上次體重');
 const kg=Number(last.weight_kg);form.elements.weight_value.value=form.elements.weight_unit.value==='g'?String(Math.round(kg*1000)):String(kg);syncWeightPreview(form);
 form.querySelector('[data-weight-confirmation]')?.remove();return;
}
if(action==='weightUndo')return undoQuickWeight();
if(action==='observationGroup')return groupedObservationMenu(id);
if(action==='observationBatchRepeat')return observationBatchRepeat();
if(action==='observationBatchSave'){
 // Explicit button (not native submit): saving never depends on browser form-validation quirks.
 const form=document.querySelector('form[data-form=observationBatch]'),btn=form?.querySelector('[data-batch-submit]');if(!form||form.dataset.saving==='true')return;
 form.dataset.saving='true';if(btn)btn.disabled=true;const stopProgress=startFormProgress(form,btn);
 try{await saveObservationBatch(form)}finally{stopProgress();if(form.isConnected){form.dataset.saving='false';if(btn)btn.disabled=false;syncObservationBatch(form)}}
 return;
}
if(action==='foodObservation'){if(!['乾糧','罐頭','零食','其他食物'].includes(id))throw Error('食物分類不正確');return observationForm('appetite','',id)}
if(action==='medicalMenu')return modal('用藥／醫療','<button class="button outline wide" data-action="addMedication">💊 用藥／驅蟲備忘</button><button class="button outline wide" data-action="addHealth">🩺 看診／疫苗／檢查紀錄</button><p class="smallprint">依獸醫指示自行填寫，不提供用藥或疫苗療程建議。</p>');
if(action==='recordRecommendations')return recordRecommendations();
if(action==='groomingMenu')return modal('美容／護理','<p class="smallprint">以生活日記保存，不建立醫療或固定排程。</p>'+['洗澡','剪指甲','刷牙','梳毛'].map(label=>'<button type="button" class="button outline wide" data-action="groomingDiary" data-id="'+label+'">'+label+'</button>').join(''));
if(action==='groomingDiary'){if(!['洗澡','剪指甲','刷牙','梳毛'].includes(id))throw Error('護理項目不正確');openModal('addDiary');document.querySelector('form[data-form=diary] [name=note]').value='美容／護理｜'+id+'\n';return}
if(action==='moodDiary'){openModal('addDiary');document.querySelector('form[data-form=diary] [name=note]').value='心情／睡眠｜\n';return}
if(action==='observation')return observationForm(id);
if(action==='editObservation'){
 const row=observationRows().find(r=>r.id===id);if(!row)throw Error('找不到目前毛孩的觀察');
 return observationForm(row.kind,id);
}
if(action==='observationHistoryMode'){
 if(!['all','day','hour'].includes(id))throw Error('瀏覽方式不正確');
 observationHistoryContext();meta.observationHistoryMode=id;meta.observationHistoryHour='';meta.observationLimit=20;render();return
}
if(action==='observationTemplateManage')return observationTemplateManage();
if(action==='observationTemplateSave')return observationTemplateSave(id);
if(action==='observationTemplateRemove'){
 const current=observationTemplates(),next=current.filter(t=>t.id!==id);
 if(next.length===current.length)throw Error('範本已不存在，請重新整理');
 saveObservationTemplates(next);return observationTemplateManage();
}
if(action==='observationTemplateRepeat'){
 const selected=observationTemplates().find(t=>t.id===id);
 if(!selected)throw Error('範本已不存在，請重新整理');
 return observationQuickRecord(selected.values,'template:'+id);
}
if(action==='observationQuickRepeat'){
 const selected=observationRows().find(r=>r.id===id);
 if(!selected)throw Error('原紀錄已不存在或毛孩已切換');
 return observationQuickRecord(observationTemplateValues(selected),'history:'+id);
}
if(action==='observationMore'){meta.observationLimit=(meta.observationLimit||20)+20;render();return}
if(action==='observationRepeat'){
 const form=document.querySelector('form[data-form=observation]'),c=form?._observationContext;
 if(!observationContextAlive(c))throw Error('毛孩或帳號已切換');
 const last=observationRows(c.kind)[0];if(!last)return;
 form.elements.status.value=last.status;syncObservationInputs(form);
 for(const k of ['amount','event_count','food_type'])if(form.elements[k]&&!form.elements[k].disabled&&!(k==='food_type'&&form.elements[k].value))form.elements[k].value=last[k]??'';
 const decoded=observationAttributes({...last,note:foodBrandParts(last).note});form.elements.note.value=decoded.note;if(form.elements.food_brand&&!form.elements.food_brand.value)form.elements.food_brand.value=foodBrandParts(last).brand;(OBS_ATTRIBUTES[c.kind]||[]).forEach(([key])=>{if(form.elements[key]&&!form.elements[key].disabled)form.elements[key].value=decoded.attrs[key]||''});
 observationFeedback(form,'已帶入上次內容，事件日期與時間仍為本次；請核對後儲存。');return;
}
if(action==='memorialComfortNext'){meta.comfortShift=((meta.comfortShift||0)+1)%MEMORIAL_COMFORT.length;const p=currentPet(),el=document.querySelector('[data-memorial-comfort]');if(p&&el)el.textContent='「'+memorialComfort(p)+'」';else render();return}
if(action==='memorialWordsAll'){const p=currentPet();meta.memorialWordsAll=meta.memorialWordsAll===p?.id?null:p?.id||null;render();return}
if(action==='memorialWordDelete'){
 const p=currentPet();if(!p||!memorialWordsEditable(p))throw Error('目前不能修改想說的話');
 if(meta.memorialWordArm!==id){meta.memorialWordArm=id;render();setTimeout(()=>{if(meta.memorialWordArm===id){meta.memorialWordArm=null;if(meta.tab==='home')render()}},5000);return}
 meta.memorialWordArm=null;const list=memorialWords(p);if(!list.some(w=>w.id===id))throw Error('找不到這則留言，請重新讀取');
 await write('pets',{profile_details:{...(p.profile_details||{}),memorial_words:list.filter(w=>w.id!==id)}},'update',p.id);await afterWrite('已刪除這則留言');return}
if(action==='fundChart'){if(!['bar','pie'].includes(id))throw Error('圖表樣式不正確');meta.fundChartPref=id;let kept=true;try{localStorage.setItem(FUND_CHART_KEY,id)}catch{kept=false}render();if(!kept)toast('這台裝置無法記住圖表樣式，這次仍會切換');return}
if(action==='observationPhotoDetach'){
 const form=document.querySelector('form[data-form=observation]'),c=form?._observationContext;
 if(!observationContextAlive(c)||!observationPhotos(c.original).some(m=>m.id===id))throw Error('找不到這張觀察照片，請重新開啟');
 form._obsDetach.add(id);form.querySelector('[data-obs-photo="'+CSS.escape(id)+'"]')?.remove();
 const n=form.querySelector('[data-obs-photo-count]');if(n)n.textContent='儲存後移出 '+form._obsDetach.size+' 張（照片仍留在相簿）';return;
}
if(action==='observationDelete'){
 const prior=document.querySelector('form[data-form=observation]')?._observationContext;
 if(!observationContextAlive(prior)||prior.id!==id||!prior.original)throw Error('請重新開啟要撤回的觀察');
 const c={...prior,original:{...prior.original}},r=c.original;
 modal('確認撤回觀察','<p>'+esc(currentPet().name)+' · '+esc(OBSERVATIONS[r.kind].label)+' · '+esc(r.occurred_on+' '+observationTime(r))+'</p><p>'+esc(observationDetail(r))+'</p><p class="smallprint">撤回會移除這一筆紀錄並更新今日摘要、月曆與看診包。請先確認內容。</p><form data-form="observationDelete"><p data-observation-feedback role="status" aria-live="polite"></p><button type="submit" class="button danger wide">確認撤回這一筆</button><button type="button" class="button secondary wide" data-action="close">取消</button></form>');
 document.querySelector('form[data-form=observationDelete]')._observationContext=c;return;
}
if(action==='observationUndo'){
 const c=meta.observationUndo;if(!observationContextAlive(c))throw Error('帳號或毛孩已切換');
 const list=c.batch||[c];let undone=0;const keptPhotos=list.reduce((n,one)=>n+meta.state.media_assets.filter(m=>m.observation_id===one.id).length,0);
 for(const one of list.slice().reverse()){if(!observationRows().some(r=>r.id===one.id))continue;await writeObservation(one,{},'delete');undone++;if(!observationContextAlive(c))return}
 meta.observationUndo=null;await afterObservationWrite(c,null,(list.length>1?'已復原這次 '+undone+' 項觀察':'已復原這筆觀察')+(keptPhotos?'；'+keptPhotos+' 張照片仍保留在相簿':''));return;
}

if(action==='vetSummary'||action==='vetSummaryFilter'){
 const from=action==='vetSummaryFilter'?$('vet-from')?.value||'':'';
 const to=action==='vetSummaryFilter'?$('vet-to')?.value||'':'';
 if(from&&!validRecordDate(from)||to&&!validRecordDate(to))throw Error('請填寫今天或之前的有效日期');
 if(from&&to&&from>to)throw Error('開始日期不可晚於結束日期');
 const pet=currentPet();if(!pet)throw Error('請先選擇毛孩');
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端資料尚未讀取完成');
 const records=owned('health_records').filter(h=>(!from||h.occurred_on>=from)&&(!to||h.occurred_on<=to)).slice().sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));
 const meds=owned('medications').filter(m=>m.active),visit=nextVisitLine(pet);
 const lines=['【看診準備包】',...profileLines(pet),...(visit?[visit]:[]),'','【這次的狀況】','• 主要狀況：','• 從什麼時候開始：'];
 const observationTo=to||localDate(),observationFrom=from||addDays(observationTo,-6);
 const vetPhotos=vetObservationPhotos(observationFrom,observationTo);
 lines.push('',...observationBriefLines(observationFrom,observationTo),...(vetPhotos.length?['• 觀察照片 '+vetPhotos.length+' 張（在 PawDays 看診準備包下方，可直接給獸醫看）']:[]),'',...activitySummaryLines(observationFrom,observationTo),'','【體重】',...weightLines(pet),'','【目前用藥】');
 if(!meds.length)lines.push('尚無使用中的用藥。');
 meds.forEach(m=>lines.push(medLine(m,true)));
 const shown=from||to?records:records.slice(0,5);
 lines.push('','【'+(from||to?'健康紀錄（'+(from||'最早')+' ～ '+(to||'今天')+'）':'最近健康紀錄')+'】');
 if(!records.length)lines.push('所選期間沒有健康紀錄。');
 if(shown.length<records.length)lines.push('（顯示最近 '+shown.length+' 筆，共 '+records.length+' 筆；可用上方日期篩選）');
 shown.forEach(h=>lines.push('• '+h.occurred_on+'｜'+(labelKind[h.kind]||'其他')+'｜'+h.note+(h.weight_kg?'｜'+h.weight_kg+' kg':'')+(h.clinic_name?'｜'+h.clinic_name:'')));
 lines.push('','【想問獸醫的問題】','• 需要回診嗎？什麼時候？','• 藥要吃到什麼時候？吃完要再檢查嗎？','• 飲食或活動需要調整嗎？','• 出現哪些狀況要馬上回來？','','此摘要由飼主自行紀錄，請與獸醫確認。');
 const vetModal=modal('看診準備包','<details class="batch-more"'+(from||to?' open':'')+'><summary>指定日期範圍（可略過）</summary><label class="field" for="vet-from">從</label><input class="input" id="vet-from" type="date" value="'+esc(from)+'"><label class="field" for="vet-to">到</label><input class="input" id="vet-to" type="date" value="'+esc(to)+'"><button type="button" class="button secondary wide" data-action="vetSummaryFilter">依日期重新整理</button></details><p class="smallprint">補上「這次的狀況」後分享，或直接拿手機給獸醫看。日常觀察只列統計（預設最近 7 天）。</p><textarea id="care-handoff-text" class="input" rows="14" aria-label="看診準備包內容">'+esc(lines.join('\n'))+'</textarea>'+vetPhotoSection(vetPhotos)+'<div class="two-buttons"><button type="button" class="button" data-action="shareCareText">📤 分享（LINE 等）</button><button type="button" class="button secondary" data-action="copyCareHandoff">複製文字</button></div>');if(vetPhotos.length)loadVetPhotos();return vetModal;
}
if(action==='careHandoff'){
 const pet=currentPet();if(!pet)throw Error('請先選擇毛孩');
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端資料尚未讀取完成');
 const meds=owned('medications').filter(m=>m.active),clinic=latestClinic(pet),visit=nextVisitLine(pet);
 const lines=['【毛孩照護交接卡】',...profileLines(pet),'','【餵食與日常習性】',pet.care_notes||'（尚未填寫：可在「編輯毛孩檔案 → 照護備註」填寫，之後會自動帶入）','','【用藥】'];
 if(!meds.length)lines.push('目前沒有使用中的用藥。');
 else meds.forEach(m=>lines.push(medLine(m,false)));
 lines.push('','【獸醫診所】',clinic?(clinic.clinic_name||'')+(clinic.clinic_phone?' '+clinic.clinic_phone:''):'（請補充診所名稱與電話）');
 if(visit)lines.push(visit);
 lines.push('','【緊急聯絡人】','• 飼主：','• 備用聯絡人：','','請依獸醫指示照護；本卡不會自動提醒或同步更新。');
 return shareTextModal('照護交接卡',lines.join('\n'),'先檢查並修改內容，再分享給照顧者；卡片不會自動更新。');
}
if(action==='shareCareText'){
 const box=$('care-handoff-text');if(!box)throw Error('請重新開啟內容');
 if(typeof navigator.share==='function'){
  try{await navigator.share({title:meta.modal||'PawDays',text:box.value});return}
  catch(error){if(error?.name==='AbortError')return}
 }
 return handleAction('copyCareHandoff');
}
if(action==='avatarMenu')return avatarModal();
if(action==='avatarCropFit')return fitAvatarCrop();
if(action==='avatarCropSave')return saveAvatarCrop();
if(action==='avatarPick')return openAlbumAvatarCrop(id);
if(action==='diaryPhotoDetach'){
 const m=meta.state.media_assets.find(x=>x.id===id&&x.pet_id===currentPet()?.id);if(!m||!m.diary_id)throw Error('這張照片已不在日記中');
 const diaryId=m.diary_id;await detachDiaryPhotos([m]);
 if(meta.mode==='cloud'){try{await loadCloud()}catch{return toast('已移出日記，但畫面重新讀取失敗；請稍後重新同步','warning')}}else render();
 toast('照片已移出日記，仍保留在相簿','success');return handleAction('editDiary',diaryId);
}
if(action==='recordDelete'){
 const p=currentPet(),table=Object.keys(RECORD_DELETE_TABLES).find(t=>meta.state[t].some(x=>x.id===id&&x.pet_id===p?.id));
 if(!table)throw Error(uiCopy('紀錄不存在或不屬於目前毛孩','This record was not found for the current pet'));
 const r=meta.state[table].find(x=>x.id===id),why=recordDeleteBlocked(table,r);if(why)throw Error(why);
 const btn=document.querySelector('[data-action=recordDelete][data-id="'+CSS.escape(id)+'"]');if(!btn)return;
 const groupShare=table==='fund_transactions'&&String(r.note||'').includes('群組「');
 if(btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent=uiCopy('再按一次確認刪除'+(groupShare?'（只刪這隻的分攤）':'')+'，無法復原','Tap again to delete'+(groupShare?' (this pet’s share only)':'')+' — cannot be undone');return}
 await write(table,{},'delete',r.id);
 return afterWrite(uiCopy('已刪除這筆'+RECORD_DELETE_TABLES[table][0]+(groupShare?'；其他毛孩的分攤保留':''),'Deleted this '+RECORD_DELETE_TABLES[table][1]+(groupShare?'; other pets’ shares are kept':'')));
}
if(action==='diaryDelete'){
 const p=currentPet(),d=meta.state.diary_entries.find(x=>x.id===id&&x.pet_id===p?.id);if(!d)throw Error('日記不存在或不屬於目前毛孩');
 const btn=document.querySelector('[data-action=diaryDelete][data-id="'+CSS.escape(id)+'"]');
 if(btn&&btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent='再按一次確認刪除日記（照片保留）';return}
 const photos=diaryPhotos(d);
 try{await detachDiaryPhotos(photos)}catch(e){throw Error('照片尚未移出日記，日記未刪除：'+(e.message||'請稍後重試'))}
 await write('diary_entries',{},'delete',d.id);
 return afterWrite('日記已刪除'+(photos.length?'；'+photos.length+' 張照片保留在相簿':''));
}
if(action==='photoDelete'){
 const btn=document.querySelector('[data-action=photoDelete][data-id="'+CSS.escape(id)+'"]');
 if(btn&&btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent='再按一次確認永久刪除這張照片';return}
 const warn=await deleteGuestPhoto(id);close();render();toast('照片已刪除'+warn,warn?'warning':'success');return;
}
if(action==='photoReload'){
 if(meta.mode==='cloud'){meta.photoLinksExpiresAt=0;await refreshGalleryPhotos();render()}else await renderLocalPhotos();
 const missing=owned('media_assets').filter(m=>!meta.photoUrls[m.id]).length;
 return toast(missing?missing+' 張照片仍無法載入；原始資料沒有被刪除，請稍後再試或從備份還原':'照片已重新載入',missing?'warning':'success');
}
if(action==='avatarRemove'){
 const pet=currentPet();if(!pet)throw Error('請先選擇毛孩');
 if(!v25Ready())throw Error('雲端資料庫尚未升級到 V2.5');
 await write('pets',{avatar_media_id:null},'update',pet.id);
 return afterWrite('已改回貓狗圖示');
}
if(action==='calendarVisit')return openCalendarConfirm('visit',id);
if(action==='activityType'){
 if(!Object.hasOwn(ACTIVITY,id))return;
 if(!meta.activeWalk&&!meta.walkSeconds&&readWalkDraft()){toast('請先恢復或取消未結束的活動，再切換活動類型');return}
 if((meta.activeWalk||meta.walkSeconds>0)&&id!==currentActivityType()){toast('計時進行中，請先完成或取消，再切換活動');return}
 meta.activityType=id;render();return;
}
if(action==='addActivity')return activityModal();
if(action==='copyCareHandoff'){
 const field=$('care-handoff-text');if(!field)throw Error('請重新開啟交接卡');
 try{if(!navigator.clipboard?.writeText)throw Error('clipboard unavailable');await navigator.clipboard.writeText(field.value);toast('內容已複製')}catch{field.focus();field.select();toast('請長按選取內容，使用手機的複製功能')}
 return;
}
if(action==='offlineCheck'){
 // Render status after finishing; never read, delete, import or modify guest records.
 modal('準備 iPhone 離線使用','<div class="card-note">正在檢查及準備公開程式檔… 不會刪除或上傳毛孩資料。</div>');
 const results=await checkOfflineShell();
 const ready=results.length===4&&results.every(item=>item[1]);
 modal('iPhone 離線準備結果',
  '<div class="card-note">'+(ready
    ?'✅ 已備妥公開 App 畫面及離線控制。可接著以飛航模式驗收，但 Safari 仍可能因儲存政策清除快取。'
    :'⚠️ 離線準備尚未完全成功。請依下列原因檢查；此狀態不表示毛孩紀錄已遺失。')+
  '</div>'+results.map(([name,ok,detail])=>
   '<div class="entry"><span>'+(ok?'✅':'⚠️')+'</span><div class="entry-text"><strong>'+esc(name)+'</strong>'+
   (detail?'<small>'+esc(detail)+'</small>':'')+'</div></div>').join('')+
  (location.search?'<p class="smallprint">此頁帶有網址參數：參數和目前頁面的回應都不會儲存到離線快取；斷網時只使用不含參數的公開 App 畫面。登入程序仍需要網路。</p>':'')+
  '<p class="smallprint">這只檢查此瀏覽器的公開程式檔，不會上傳任何本機資料，也不會把雲端帳號資料離線同步。請保留原始 ZIP 備份。</p>'+
  '<button class="button secondary wide" data-action="offlineCheck">再次檢查與準備</button>');
 return;
}
if(action==='googleSignin')return mountGoogleButton('signin');
if(action==='googleRetry'){
 const flow=googleFlow;
 if(!flow||!googleFlowAlive(flow)||flow.processing)throw Error('請重新開啟 Google 登入');
 return mountGoogleButton(flow.purpose);
}
if(action==='googleLinkConfirm'){
 if(!googleLinkEnabled||meta.mode!=='cloud'||!meta.user?.id)throw Error('Google 綁定尚未啟用');
 return modal('確認 Google 帳號綁定','<div class="card-note">只有目前登入的帳號可以綁定 Google。綁定不會合併另一個帳號或把不同信箱下的毛孩紀錄轉移到這裡。</div><button class="button wide" data-action="googleLinkNow">確認綁定 Google</button><button class="button outline wide" data-action="close">取消</button>');
}
if(action==='googleLinkNow')return mountGoogleButton('link');
if(action==='verifyMagicHelp'){
 if(meta.mode!=='guest'||!configured)throw Error('請先進入本機試用的雲端登入畫面');
 return modal('在目前 App 驗證登入信',
  '<div class="card-note"><strong>不需要開啟舊網站。</strong>在 Gmail 登入信的「Sign in」文字上<strong>長按</strong>，選「複製連結」，再回來貼到下方。連結只會在此 App 傳送至你設定的 Supabase 驗證伺服器；不會保存在日記、照片或 ZIP。</div>'+
  '<form data-form="verifyMagicLink"><label>貼上一次性登入連結</label><input name="magic_link" type="password" required maxlength="4096" autocapitalize="off" autocorrect="off" autocomplete="off" spellcheck="false" placeholder="請貼上剛從 Sign in 複製的完整連結"><button class="button wide" type="submit">在此 App 驗證並登入</button></form>'+
  '<p class="smallprint">只接受目前 PawDays 專案寄出的 HTTPS Magic Link。登入連結用過一次就會失效；請勿截圖或分享完整連結。登入不會自動搬移原本的本機毛孩紀錄。</p>');
}
if(action==='rescueGuest'){
 if(meta.mode!=='guest'||!meta.guestError)throw Error('沒有需要救援的本機紀錄');
 const raw=localStorage.getItem(STORE_KEY);
 if(!raw)throw Error('無法讀取原始紀錄；請勿清除瀏覽器資料');
 discardPreparedBackup();
 const filename='pawdays-raw-recovery-'+localDate()+'.txt';
 const url=URL.createObjectURL(new Blob([raw],{type:'text/plain;charset=utf-8'}));
 meta.preparedBackup={url,filename,mode:'guest',ownerId:null};
 modal('救援本機原始資料',
  '<div class="card-note">本機紀錄無法解析。為避免覆寫，請先把原始資料儲存在 iPhone「檔案」App 中。此檔案不是可直接還原的 ZIP，也不能保證資料一定能修復。</div>'+
  '<a class="button wide backup-save-link" href="'+esc(url)+'" download="'+esc(filename)+'">⬇️ 儲存原始救援檔案</a>'+
  '<p class="smallprint">內含私人毛孩紀錄，請勿公開分享。確認下載成功後，請保留原本瀏覽器資料供後續診斷。</p>');
 return;
}
if(action==='syncNow'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 await loadCloud();close();toast('雲端資料已重新讀取');return;
}
if(action==='diagnostics'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 const c=await getClient(),results=[];
 const session=await c.auth.getUser();results.push(['登入身分',Boolean(session.data?.user)&&!session.error,session.error?.message]);
 for(const table of TABLES){const out=await c.from(table).select('id').limit(1);results.push([table,!out.error,out.error?.message]);}
 const files=await c.storage.from(BUCKET).list('',{limit:1});results.push(['私人相簿 bucket',!files.error,files.error?.message]);
 const ok=results.filter(x=>x[1]).length;
 modal('雲端連線診斷',`<div class="card-note">通過 ${ok}/${results.length} 項。這僅確認目前帳號能存取端點，不能取代兩帳號 RLS 安全測試。</div>${results.map(([label,passed,error])=>`<div class="entry"><span>${passed?'✅':'⚠️'}</span><div class="entry-text"><strong>${esc(label)}</strong>${error?`<small>${esc(error)}</small>`:''}</div></div>`).join('')}<button class="button wide" data-action="syncNow">重新讀取紀錄</button>`);
 return;
}
if(action==='activityPeriod')return activityPeriodSummary();
if(action==='activityPeriodRange'){if(!['7','30'].includes(id))return;const form=document.querySelector('form[data-form=activityPeriod]');if(form?.elements.scope.value!==trackerKey())throw Error('帳號或毛孩已切換');return activityPeriodSummary(addDays(localDate(),-(Number(id)-1)),localDate(),form.elements.activity_type.value)}
if(action==='activityPeriodMore'){const sheet=document.querySelector('.modal');if(sheet?._activityReport)sheet._activityReport.limit+=20;return renderActivityReportRows(sheet)}
if(action==='todayTasks')return todayTasksModal();
if(action==='todayTaskOpen'){const task=todayTasks().find(t=>t.id===id);if(!task)throw Error('待辦狀態已變更，請重新開啟清單');if(task.action==='dose'){close();meta.tab='health';render();document.querySelector('[data-action=dose][data-id="'+CSS.escape(task.recordId)+'"][data-slot="'+CSS.escape(task.slot)+'"]')?.scrollIntoView({block:'center'});return}if(task.action==='observation'&&task.state==='done'){close();meta.tab='health';meta.observationKindFilter=task.recordId;render();document.querySelector('.observation-history')?.scrollIntoView({block:'start'});return}return handleAction(task.action,task.recordId)}
if(action==='discardDraft'){if(meta.busy||document.querySelector('.modal form[data-saving=true]')){toast('正在儲存，請稍候再關閉');return}const next=document.querySelector('.modal')?._pendingAction;close();if(next)return handleAction(...next);return}
if(action==='keepDraft'){const sheet=document.querySelector('.modal');if(sheet)sheet._pendingAction=null;sheet?.querySelector('[data-draft-warning]')?.remove();return}
if(action==='close'){
 if(googleFlow?.processing&&googleFlowAlive(googleFlow)){
  if(Date.now()-googleFlow.processingSince<15000){toast('正在安全驗證，請稍候；超過 15 秒可關閉視窗');return}
  close();toast('驗證可能仍在進行，請留意登入狀態');return;
 }
 return requestModalClose();
}if(action==='backdrop'){return}if(action==='account'||action==='premium'||action==='installHelp'||action==='pets'||action==='addPet'||action==='addDiary'||action==='addHealth'||action==='addMedication'||action==='fundDeposit'||action==='fundExpense'||action==='fundGoal')return openModal(action);
if(action==='choosePet'){close();return changePet(id)}
if(action==='editPet')return openModal('editPet',id);
if(action==='petGroupEdit'){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 const g=id?petGroup(id):null;if(id&&!g)throw Error('找不到這個群組');const chosen=new Set(g?.members||[]);
 return modal(g?'編輯群組':'新增群組','<form data-form="petGroup"><input type="hidden" name="group_id" value="'+esc(g?.id||'')+'">'+field('群組名稱','group_name','text','required maxlength="40" value="'+esc(g?.name||'')+'" placeholder="例如：家裡的貓"')+
  '<label class="field">成員（2～10 隻）</label><div class="batch-chips">'+meta.state.pets.map(x=>'<label><input type="checkbox" name="member" value="'+esc(x.id)+'"'+(chosen.has(x.id)?' checked':'')+'><span>'+esc(x.name)+'</span></label>').join('')+'</div>'+
  '<button type="submit" class="button wide">儲存群組</button>'+(g?'<button type="button" class="button danger wide" data-action="petGroupDelete" data-id="'+esc(g.id)+'">刪除群組（紀錄會保留）</button>':'')+'</form>')}
if(action==='groupObsKind'){if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');if(!Object.hasOwn(OBSERVATIONS,slot))throw Error('觀察類型不正確');meta.groupObsKind=slot;return handleAction('petGroupObs',id)}
if(['groupWalkStart','groupWalkPause','groupWalkResume','groupWalkCancel','groupWalkSave'].includes(action)){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 const g=petGroup(id);if(!g&&action!=='groupWalkCancel')throw Error('找不到這個群組');
 const d=readGroupWalk(id),now=Date.now();
 if(action==='groupWalkStart'){
  if(d)throw Error('這個群組已經在計時中');const ps=groupPets(g);if(ps.length<2)throw Error('群組至少要有兩隻毛孩');
  const gone=ps.find(isMemorialPet);if(gone)throw Error('「'+gone.name+'」在紀念模式中，請先把牠移出群組再開始計時');
  const busy=ps.find(x=>petHasRunningActivity(x.id));if(busy)throw Error('「'+busy.name+'」已有進行中的活動計時，請先結束或取消，避免同一段時間重複記錄');
  const type=document.querySelector('.modal [name=group_walk_type]:checked')?.value||'walk';if(!Object.hasOwn(ACTIVITY,type))throw Error('活動類型不正確');
  writeGroupWalk(id,{v:1,group_id:id,members:[...g.members],row_ids:g.members.map(()=>uuid()),type,started_at:now,run_since:now,accum:0,clock:'device'});
  return handleAction('petGroupWalk',id)}
 if(!d)throw Error('沒有進行中的群組計時');
 if(action==='groupWalkCancel'){writeGroupWalk(id,null);close();toast('已取消這次群組計時，沒有保存任何紀錄');return}
 if(d.invalid)throw Error('計時暫存無法讀取，請取消後重新開始');
 if(action==='groupWalkPause'){if(d.run_since!=null)writeGroupWalk(id,{...d,accum:groupWalkSeconds(d,now),run_since:null});return handleAction('petGroupWalk',id)}
 if(action==='groupWalkResume'){if(d.run_since==null)writeGroupWalk(id,{...d,run_since:now});return handleAction('petGroupWalk',id)}
 // 結束並保存：成員在計時期間被改動、或有毛孩已被刪除，就不自動猜測該記給誰。
 if(meta.busy||meta.restoring||meta.exporting)throw Error('目前有其他資料操作進行中，請稍後再試');
 const seconds=groupWalkSeconds(d,now);if(seconds<1)throw Error('請先開始計時');if(seconds>86400)throw Error('活動超過 24 小時，請取消後到各自毛孩頁補登');
 if(g.members.join(',')!==d.members.join(','))throw Error('計時期間群組成員已變動，為避免記錯毛孩，請取消後重新開始');
 const ended=new Date(now).toISOString(),started=new Date(d.started_at).toISOString(),existing=new Set(meta.state.walk_sessions.map(r=>r.id));
 const rows=d.members.map((pid,i)=>({id:d.row_ids[i],pet_id:pid,started_at:started,ended_at:ended,duration_seconds:seconds,activity_type:d.type,entry_mode:'timer',created_at:ended})).filter(r=>!existing.has(r.id));
 const previous=meta.state.walk_sessions.map(r=>({...r}));meta.busy=true;
 try{meta.state.walk_sessions.push(...rows);saveGuest()}catch(e){meta.state.walk_sessions=previous;throw Error((e.message||'未能保存')+'；這次群組活動全部未寫入，計時仍保留')}finally{meta.busy=false}
 try{writeGroupWalk(id,null)}catch{}
 render();close();toast('已為 '+d.members.map(id=>meta.state.pets.find(x=>x.id===id)?.name||id).join('、')+' 各記一筆'+ACTIVITY[d.type][1]+'（'+timerString(seconds)+'）');return}
if(action==='petGroupDelete'){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 const d=readPetGroups(),g=d.groups.find(x=>x.id===id);if(!g)throw Error('找不到這個群組');
 if(readGroupWalk(id))throw Error('這個群組正在計時，請先結束或取消計時再刪除');
 savePetGroups({...d,groups:d.groups.filter(x=>x.id!==id)});openModal('pets');toast('已刪除群組「'+g.name+'」；各毛孩的紀錄都保留');return}
if(['petDocuments','docAdd','docOpen','docEdit','docDeleteAsk','docDeleteNow'].includes(action)){
 if(action==='petDocuments')revokeDocUrl();
 const pet=currentPet();if(!pet)throw Error('請先建立毛孩');
 if(meta.mode!=='guest')return modal('毛孩文件','<p class="card-note">雲端帳號的文件保存尚未開通：需要先完成私有檔案權限與資料庫設定。目前可在本機試用模式保存，或先把文件存在 iPhone「檔案」。</p>');
 if(action==='petDocuments'){const list=petDocs(pet.id);
  return modal(pet.name+' 的文件','<p class="smallprint">疫苗證明、晶片登記、保險單、健檢報告等，PDF 或照片都可以。每份 10 MB 以內，每隻最多 '+DOC_MAX_PER_PET+' 份。</p>'+(list.length<DOC_MAX_PER_PET?'<button class="button wide" data-action="docAdd">＋ 新增文件</button>':'<p class="card-note">已達 '+DOC_MAX_PER_PET+' 份上限，請先刪除不需要的文件。</p>')+
   (list.length?DOC_TYPES.map(([k,e,l])=>{const rs=list.filter(d=>d.category===k);return rs.length?section(e+' '+l)+rs.map(d=>'<div class="entry" data-doc="'+esc(d.id)+'"><div class="entry-emoji">'+(d.mime_type==='application/pdf'?'📄':'🖼️')+'</div><div class="entry-text"><strong>'+esc(d.title)+'</strong><small>'+esc([d.doc_date||'未填日期',d.mime_type==='application/pdf'?'PDF'+(d.pages?' · '+d.pages+' 頁':''):'照片',docSizeText(d.size_bytes)].join(' · '))+(d.note?' · '+esc(d.note):'')+'</small></div><button class="mini-button" data-action="docOpen" data-id="'+esc(d.id)+'">開啟</button><button class="mini-button" data-action="docEdit" data-id="'+esc(d.id)+'">編輯</button></div>').join(''):''}).join(''):empty('還沒有文件。<br>先存一份疫苗證明，看診或寄宿時就能直接拿出來。')))}
 if(action==='docAdd'){if(petDocs(pet.id).length>=DOC_MAX_PER_PET)throw Error('這隻毛孩的文件已達上限');return modal('新增文件：'+pet.name,docForm(null,pet.id))}
 const d=readDocs().find(x=>x.id===id&&x.pet_id===pet.id);if(!d)throw Error('找不到這份文件，可能已被刪除');
 if(action==='docEdit')return modal('編輯文件',docForm(d,pet.id));
 if(action==='docDeleteAsk')return modal('刪除文件','<div class="card-note" role="alert">確定刪除「'+esc(d.title)+'」？檔案會從這台裝置移除，無法復原。建議先做完整備份。</div><button class="button danger wide" data-action="docDeleteNow" data-id="'+esc(d.id)+'">刪除</button><button class="button outline wide" data-action="docEdit" data-id="'+esc(d.id)+'">取消</button>');
 if(action==='docDeleteNow'){
  const list=readDocs();if(!list.some(x=>x.id===d.id))throw Error('這份文件已被刪除');
  saveDocs(list.filter(x=>x.id!==d.id));let warn='';try{await docDeleteMany([d.id])}catch{warn='；原檔清理未完成，不會再顯示'}
  await handleAction('petDocuments');toast('已刪除「'+d.title+'」'+warn,warn?'warning':'success');return}
 // 開啟：在本機產生暫時網址，只在這個頁面有效；PDF 交給系統檢視器（iPhone 可多頁捲動）。
 let blob;try{blob=await docGet(d.id)}catch{blob=null}
 if(!blob)return modal(d.title,'<p class="card-note">這份文件的原檔讀不到（可能被瀏覽器清除）。請從備份還原，或刪除後重新加入。</p><button class="button outline wide" data-action="docEdit" data-id="'+esc(d.id)+'">編輯／刪除</button><button class="button outline wide" data-action="petDocuments">回文件列表</button>');
 revokeDocUrl();meta.docUrl=URL.createObjectURL(blob);const fname=(d.title.replace(/[\\/:*?"<>|]/g,'_')||'document')+'.'+DOC_MIMES[d.mime_type];
 return modal(d.title,'<p class="smallprint">'+esc(docType(d.category)[2]+' · '+(d.doc_date||'未填日期')+' · '+docSizeText(d.size_bytes))+'</p>'+
  (d.mime_type==='application/pdf'?'<iframe class="doc-preview" title="'+esc(d.title)+' 預覽" src="'+esc(meta.docUrl)+'" style="width:100%;height:60vh;border:0;border-radius:12px;background:#fff"></iframe><p class="smallprint">'+(d.pages?'共 '+d.pages+' 頁。':'')+'預覽不完整時，請用下方按鈕開啟。</p>':'<img class="doc-preview" alt="'+esc(d.title)+'" src="'+esc(meta.docUrl)+'" style="width:100%;border-radius:12px">')+
  '<a class="button wide" href="'+esc(meta.docUrl)+'" target="_blank" rel="noopener">開啟完整文件</a><a class="button outline wide" href="'+esc(meta.docUrl)+'" download="'+esc(fname)+'">⬇️ 下載到裝置</a><button class="button outline wide" data-action="petDocuments">回文件列表</button>')}
if(['petGroupRecord','petGroupDiary','petGroupFund','petGroupWalk','petGroupObs'].includes(action)){
 if(meta.mode!=='guest')throw Error('雲端帳號的寵物群組尚未開通');
 const g=petGroup(id),ps=groupPets(g);if(!g)throw Error('找不到這個群組');if(ps.length<2)throw Error('群組至少要有兩隻毛孩');
 const who='<p class="card-note" data-group-who>將為 '+ps.length+' 隻各記一筆：'+esc(ps.map(x=>x.name).join('、'))+'</p>',hidden='<input type="hidden" name="group_id" value="'+esc(g.id)+'"><input type="hidden" name="batch_id" value="'+esc(uuid())+'"><input type="hidden" name="members_sig" value="'+esc(g.members.join(','))+'">';
 if(action==='petGroupRecord')return modal('「'+g.name+'」一起記錄',who+'<button class="button wide" data-action="petGroupDiary" data-id="'+esc(g.id)+'">📔 共同日記</button><button class="button secondary wide" data-action="petGroupFund" data-id="'+esc(g.id)+'">🧾 共同支出</button><button class="button secondary wide" data-action="petGroupWalk" data-id="'+esc(g.id)+'">🌳 共同散步／玩耍'+(readGroupWalk(g.id)?'（計時中）':'')+'</button><button class="button secondary wide" data-action="petGroupObs" data-id="'+esc(g.id)+'">👀 共同觀察</button><p class="smallprint">用藥與醫療每隻情況不同，不提供群組一鍵記錄，請在各自的毛孩頁記錄。</p>');
 if(action==='petGroupWalk'){
  const d=readGroupWalk(g.id);
  if(d?.invalid)return modal('共同散步：'+g.name,'<p class="card-note">這個群組的計時暫存無法讀取，為避免記錯時間，請取消後重新開始。</p><button class="button danger wide" data-action="groupWalkCancel" data-id="'+esc(g.id)+'">取消這次計時</button>');
  if(!d)return modal('共同散步：'+g.name,who+'<label class="field">活動類型</label><div class="batch-chips">'+Object.entries(ACTIVITY).map(([k,[e,l]],i)=>'<label><input type="radio" name="group_walk_type" value="'+k+'"'+(i?'':' checked')+'><span>'+e+' '+esc(l)+'</span></label>').join('')+'</div><p class="smallprint">時間以這台裝置的時鐘計算；暫停的時間不算進活動時間。重新整理頁面不會中斷計時。</p><button class="button wide" data-action="groupWalkStart" data-id="'+esc(g.id)+'">▶️ 開始計時</button>');
  const names=d.members.map(id=>meta.state.pets.find(x=>x.id===id)?.name||'（已刪除的毛孩）');
  return modal('共同'+ACTIVITY[d.type][1]+'：'+g.name,'<p class="card-note" data-group-who>計時中，結束時將為 '+d.members.length+' 隻各記一筆：'+esc(names.join('、'))+'</p><div class="timer" data-group-timer="'+esc(g.id)+'">'+timerString(groupWalkSeconds(d))+'</div><p class="smallprint">開始於 '+esc(new Date(d.started_at).toLocaleTimeString('zh-TW',{hour:'2-digit',minute:'2-digit'}))+(d.run_since==null?'・已暫停':'')+'</p>'+
   (d.run_since==null?'<button class="button secondary wide" data-action="groupWalkResume" data-id="'+esc(g.id)+'">▶️ 繼續</button>':'<button class="button secondary wide" data-action="groupWalkPause" data-id="'+esc(g.id)+'">⏸️ 暫停</button>')+
   '<button class="button wide" data-action="groupWalkSave" data-id="'+esc(g.id)+'">✅ 結束並保存</button><button class="button outline wide" data-action="groupWalkCancel" data-id="'+esc(g.id)+'">取消這次計時（不保存）</button>')}
 if(action==='petGroupObs'){
  const kind=Object.hasOwn(OBSERVATIONS,meta.groupObsKind)?meta.groupObsKind:null;meta.groupObsKind=null;
  if(!kind)return modal('共同觀察：'+g.name,who+'<div class="batch-chips">'+Object.entries(OBSERVATIONS).map(([k,o])=>'<button type="button" class="mini-button" data-action="groupObsKind" data-id="'+esc(g.id)+'" data-slot="'+k+'">'+o.emoji+' '+esc(o.label)+'</button>').join('')+'</div><p class="smallprint">每隻各記一筆相同狀態。份量每隻不同，群組不代填克數或毫升；需要時請到各自毛孩頁補上。</p>');
  const spec=OBSERVATIONS[kind],now=new Date();
  return modal('共同觀察：'+spec.label,'<form data-form="petGroupObs">'+hidden+'<input type="hidden" name="kind" value="'+kind+'">'+who+field('事件日期','occurred_on','date','required value="'+localDate()+'"')+field('事件時間','event_time','time','required value="'+String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0')+'"')+
   '<fieldset class="observation-choices"><legend>'+esc(spec.label)+'狀態（請選一項）</legend>'+spec.choices.map(([val,l])=>'<label><input type="radio" name="status" value="'+val+'" required><span>'+esc(l)+'</span></label>').join('')+'</fieldset>'+
   (spec.count?field('次數（可略過；選「沒有」會記為 0 次）','event_count','number','min="1" max="100" step="1" inputmode="numeric"'):'')+
   '<label class="field">備註（可略過）</label><textarea class="input" name="note" maxlength="2000"></textarea><button class="button wide" type="submit">為每隻各記一筆</button></form>')}
 if(action==='petGroupDiary')return modal('共同日記：'+g.name,'<form data-form="petGroupDiary">'+hidden+who+field('日期','occurred_on','date','value="'+localDate()+'" required')+'<label class="field">心情</label><select class="input" name="mood"><option value="happy">🥰 開心</option><option value="calm">🌿 平靜</option><option value="playful">🎾 活潑</option><option value="tired">😴 疲累</option><option value="other">💛 其他</option></select><label class="field">一起做了什麼</label><textarea class="input" maxlength="5000" name="note" required placeholder="例如：一起去公園"></textarea><button class="button wide" type="submit">為每隻各存一篇</button></form>');
 return modal('共同支出：'+g.name,'<form data-form="petGroupFund">'+hidden+who+field('總金額 NT$','amount','number','min="1" max="999999999" step="1" inputmode="numeric" enterkeyhint="done" data-native-keypad="1" required')+fundCatChips('')+
  '<label class="field">怎麼記</label><div class="batch-chips"><label><input type="radio" name="split" value="even" required><span>平均分攤</span></label><label><input type="radio" name="split" value="first"><span>整筆記在「'+esc(ps[0].name)+'」</span></label></div><p class="card-note" data-group-fund-preview aria-live="polite">請先選擇分攤方式</p>'+
  field('備註（可略過）','note','text','maxlength="200" placeholder="例如：一起買的飼料"')+field('日期','occurred_on','date','value="'+localDate()+'" required')+'<button class="button wide" type="submit">保存共同支出</button></form>')}
if(action==='deletePetStart'){
 const deleteMode=meta.mode,deleteOwner=meta.user?.id||null;if(deleteMode==='guest')await refreshCustomTrackers('guest',null);if(meta.mode!==deleteMode||(meta.user?.id||null)!==deleteOwner)throw Error('帳號已切換，請重新確認刪除');

 if(meta.mode!=='guest')throw Error('雲端帳號刪除毛孩尚未開通');
 const pet=meta.state.pets.find(x=>x.id===id);if(!pet)throw Error('找不到這隻毛孩');
 const c={...petDeletionCounts(id),pet_documents:petDocs(id).length},labels={pet_documents:'文件',diary_entries:'日記',health_records:'健康與照護紀錄',medications:'用藥',medication_logs:'吃藥紀錄',fund_transactions:'基金收支',walk_sessions:'活動',media_assets:'照片',health_observations:'日常觀察',care_routines:'例行照護'};
 const custom=CT.pet(readCustomTrackers('guest',null),id);
 const rows=(Object.entries(c).filter(([,n])=>n).map(([t,n])=>'<li>'+esc(labels[t]||t)+'：'+n+' 筆</li>').join('')+(custom.definitions.length||custom.records.length?'<li>自訂追蹤：'+custom.definitions.length+' 個項目、'+custom.records.length+' 筆紀錄（含已撤回）</li>':''))||'<li>沒有其他紀錄</li>';
 return modal('刪除毛孩',
  '<div class="card-note" role="alert"><strong>這個動作無法復原。</strong>會刪除「'+esc(pet.name)+'」以及下列所有紀錄與這台裝置上的照片：<ul>'+rows+'</ul>其他毛孩不受影響。</div>'+
  '<p class="smallprint">建議先到「帳號與資料安全」按「備份全部資料」下載 ZIP。</p>'+
  '<form data-form="petDelete" novalidate><input type="hidden" name="petId" value="'+esc(id)+'"><input type="hidden" name="fingerprint" value="'+esc(petDeletionFingerprint(id))+'">'+
  field('請輸入毛孩名字「'+pet.name+'」確認','confirm_name','text','maxlength="60" autocomplete="off" required')+
  '<button class="button danger wide" type="submit">永久刪除這隻毛孩</button><button type="button" class="button outline wide" data-action="close">取消</button></form>');
}
if(['editDiary','editHealth','editMedication','editFund'].includes(action))return openModal(action,id);
if(action==='family'){if(id&&meta.state.pets.some(x=>x.id===id))meta.currentPet=id;return familySheet(id)}
if(action==='familyInvite')return familyInvite(id);
if(action==='familyInviteCopy'){const link=document.querySelector('[data-invite-link]')?.value||'';try{await navigator.clipboard.writeText(link);toast(uiCopy('已複製邀請連結','Link copied'),'success')}catch{document.querySelector('[data-invite-link]')?.select();toast(uiCopy('請長按連結手動複製','Long-press to copy'))}return}
if(action==='familyInviteShare'){const link=document.querySelector('[data-invite-link]')?.value||'';try{await navigator.share({title:'PawDays',text:uiCopy('邀請你一起照顧毛孩','Join me on PawDays'),url:link})}catch{}return}
if(action==='familyRemove')return familyRemove(id,slot,document.querySelector('[data-action=familyRemove][data-slot="'+CSS.escape(slot||'')+'"]'));
if(action==='familyTransferAsk')return familyTransferAsk(id,slot);
if(action==='familyLeave')return familyLeave(id,document.querySelector('[data-action=familyLeave]'));
if(action==='familyJoinDismiss'){clearJoinCode();close();return}
if(action==='restoreGuest'||action==='verifyBackup'||action==='storageCheck'||action==='orphanClean'||action==='eraseGuest')return openModal(action);
if(action==='medCalendar')return openCalendarConfirm('med',id);
if(action==='pickMinutes'){const input=document.querySelector('form[data-form=activityManual] [name=minutes]');if(input){input.value=String(Number(id));document.querySelectorAll('[data-action=pickMinutes]').forEach(b=>b.classList.toggle('on',b.dataset.id===id))}return}
if(action==='addRoutine')return routineForm();
if(action==='editRoutine'){const r=routineRows().find(x=>x.id===id);if(!r)throw Error('找不到這個例行照護');return routineForm(r)}
if(action==='routinePreset'){const form=document.querySelector('form[data-form=routine]');const k=ROUTINE_KINDS[id];if(!form||!k)return;resumeDraftEditing(form);form.elements.kind.value=id;form.elements.title.value=k[1];form.elements.repeat_every.value=k[2];form.elements.repeat_unit.value=k[3];form.querySelectorAll('[data-action=routinePreset]').forEach(b=>b.classList.toggle('on',b.dataset.id===id));if(id==='custom'){form.elements.title.value='';form.elements.title.focus()}syncRoutineForm(form);return}
if(action==='routineDone')return completeRoutineToday(id,Number(slot||0));
if(action==='routineBackfill'){const r=routineRows().find(x=>x.id===id&&!x.paused);if(!r)throw Error('請先恢復這個照護排程再補記');if(routineQuickAttempts.has(routineQuickKey(r)))throw Error('這個照護的完成結果尚待確認，請先重試原本的完成紀錄');return routineDoneModal(r)}
if(action==='careSchedules'){close();meta.tab='health';render();document.querySelector('.care-routines')?.scrollIntoView({block:'start'});return}
if(action==='routineCalendar')return openCalendarConfirm('routine',id);
if(action==='routineUndo'){
 const u=meta.routineUndo;if(!u||!routineContextAlive(u))throw Error('找不到可復原的完成紀錄');
 await writeRoutineTransaction({...u,original:u.after},{last_done_on:u.before.last_done_on||null,next_due_on:u.before.next_due_on,paused:Boolean(u.before.paused),schedule_anchor_on:u.before.schedule_anchor_on||null,completion_log:u.before.completion_log||null},u.record,'undo');
 if(!routineContextAlive(u))return;meta.routineUndo=null;await afterWrite('已復原：'+u.title+' 回到原本的下次日期');return;
}
if(action==='routineDelete'){const r=routineRows().find(x=>x.id===id);if(!r)throw Error('找不到這個例行照護');const btn=document.querySelector('[data-action=routineDelete]');if(btn&&btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent='再按一次確認刪除「'+r.title+'」';return}await write('care_routines',{},'delete',r.id);await afterWrite('已刪除例行照護；完成紀錄保留');return}
if(action==='medReminders'){
 const meds=owned('medications').filter(m=>m.active);if(!meds.length)throw Error('還沒有使用中的用藥');
 // One sheet to rename, change times and the alert, then save straight into the iPhone calendar.
 if(meds.length===1)return modal('吃藥提醒',medForm(meds[0]));
 return modal('吃藥提醒','<p class="smallprint">選一個用藥，可修改名稱、時間與提醒，再加入 iPhone 行事曆。</p>'+meds.map(m=>'<div class="entry"><div class="entry-emoji">💊</div><div class="entry-text"><strong>'+esc(m.name)+(m.dose?' <span class="dose">'+esc(m.dose)+'</span>':'')+'</strong><small>'+esc(medScheduleText(m))+' · '+esc(alarmText(m.alarm_offsets))+'</small></div><button type="button" class="mini-button" data-action="medReminderEdit" data-id="'+esc(m.id)+'">⏰ 提醒</button></div>').join(''));
}
if(action==='medReminderEdit'){const m=owned('medications').find(x=>x.id===id&&x.active);if(!m)throw Error('找不到這個用藥');return modal('吃藥提醒',medForm(m))}

if(action==='medDoseHistory'){const m=owned('medications').find(x=>x.id===id);if(!m)throw Error('找不到這個用藥');return doseHistorySheet(m)}
if(action==='emptyAdd'){if(!['addDiary','addHealth','addMedication','addActivity','fundDeposit'].includes(id))return;return handleAction(id)}
if(action==='listMore'){if(!['diary','health','gallery'].includes(id))return;const k=id+':'+(currentPet()?.id||'');meta.listLimits={...(meta.listLimits||{}),[k]:listLimit(id)+(PAGE_SIZES[id]||LIST_PAGE)};const y=scrollY;render();scrollTo(0,y);if(id==='gallery'){if(meta.mode==='guest')await renderLocalPhotos();else await refreshGalleryPhotos()}return}
if(action==='doseDetail'){const m=owned('medications').find(x=>x.id===id),parts=String(slot||'').split('|'),date=parts[0],s=parts[1]??'';if(!m||!validDate(date)||!doseEditable(m,date,s))throw Error('只能修改最近 14 天內排定的用藥時段');return doseDetailSheet(m,date,s)}
if(action==='doseBackfill'){
 const m=owned('medications').find(x=>x.id===id),date=String(slot||'');
 if(!m?.active||!validDate(date)||date>=localDate()||dayNumber(localDate())-dayNumber(date)>14||!medDueOn(m,date))throw Error('只能補記最近 14 天內排定的用藥');
 const slots=medSlots(m,date),open=slots.filter(t=>doseLog(m,date,t)?.status!=='taken');
 if(!open.length)throw Error('這天已經記錄過了');
 return modal('補記吃藥','<p class="smallprint">'+esc(m.name)+' · '+esc(mdText(date))+'。只補記確定有吃的時段。</p>'+open.map(t=>'<button type="button" class="button dose-check wide" data-action="doseOn" data-id="'+esc(m.id)+'" data-slot="'+esc(date+'|'+t)+'">'+esc((t?t+' ':'')+'補記已吃藥')+'</button>').join(''));
}
if(action==='medFinish'){
 const m=owned('medications').find(x=>x.id===id&&x.active);if(!m)throw Error('找不到這個用藥');
 const btn=document.querySelector('[data-action=medFinish][data-id="'+CSS.escape(id)+'"]');
 if(btn&&btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent='再按一次確認';return}
 await write('medications',{active:false},'update',m.id);
 return afterWrite('✔「'+m.name+'」療程已結束；紀錄保留');
}
if(action==='dose'||action==='doseOn'){
 if(meta.busy)return;
 let date=localDate();if(action==='doseOn'){const parts=String(slot||'').split('|');date=parts[0];slot=parts[1]??'';if(!validDate(date)||date>localDate()||dayNumber(localDate())-dayNumber(date)>14)throw Error('補記日期不正確')}
 const m=owned('medications').find(x=>x.id===id);
 if(!m?.active||!medDueOn(m,date))throw Error(action==='doseOn'?'那天沒有排定這項用藥':'今天沒有排定這項用藥，未變更打卡');
 const slots=medSlots(m,date);if(slot===undefined&&slots.length===1)slot=slots[0];
 if(!slots.includes(slot))throw Error('請選擇正確的用藥時段');
 const actionKey=JSON.stringify([meta.mode,meta.user?.id||null,m.pet_id,m.id,date,slot]);if(doseActions.has(actionKey))return;doseActions.add(actionKey);
 const record=doseLog(m,date,slot),cancel=record?.status==='taken',scope=[meta.mode,meta.user?.id||null,m.pet_id],taskSheet=meta.modal==='今日待辦'?document.querySelector('.modal'):null;
 const buttons=[...document.querySelectorAll('[data-action=dose],[data-action=doseOn]')].filter(b=>b.dataset.id===id&&(action==='doseOn'?b.dataset.slot===date+'|'+slot:b.dataset.slot===slot)),previous=buttons.map(b=>[b,b.disabled,b.textContent]);
 buttons.forEach(b=>{b.disabled=true;b.setAttribute('aria-busy','true');b.textContent='儲存中…'});
 try{
  let saved;
  if(cancel)saved=await write('medication_logs',{},'delete',record.id);
  else if(record)saved=await write('medication_logs',doseDetailReady()?{status:'taken',given_at:action==='dose'?new Date().toISOString():null}:{status:'taken'},'update',record.id);
  else{
   const values={pet_id:m.pet_id,medication_id:m.id,dose_on:date,status:'taken',...(v25Ready()?{dose_time:slot||null}:{})};
   try{saved=await write('medication_logs',meta.user?{...values,owner_id:meta.user.id}:values)}
   catch(error){
    // PD-13-06: the server allows one log per medicine, day and time slot. Another device or family member
    // got there first: show their record instead of a database error, and never add a second dose.
    if(meta.mode!=='cloud'||error?.code!=='23505')throw error;
    const existing=await doseConflictRecord(m,date,slot);
    if(JSON.stringify(scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]))return;
    if(existing)meta.state.medication_logs=[...meta.state.medication_logs.filter(r=>r.id!==existing.id),existing];
    render();if(taskSheetIsCurrent(taskSheet))refreshTodayTasksModal();
    const who=existing?.status==='taken'?uiCopy('已記錄為已吃藥','already marked as taken'):existing?uiCopy('已有其他狀態的紀錄','already has another status'):uiCopy('已有紀錄','already has a record');
    toast(uiCopy('這個時段在其他裝置或由家人'+who+'，沒有重複新增。請確認後再決定是否修改。','This dose was '+who+' on another device or by a family member. Nothing was added twice; please check before changing it.'),'info');
    return;
   }
  }
  if(JSON.stringify(scope)!==JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]))return;
  if(meta.mode==='cloud'){
   if(cancel)meta.state.medication_logs=meta.state.medication_logs.filter(r=>r.id!==record.id);
   else if(saved?.id)meta.state.medication_logs=[...meta.state.medication_logs.filter(r=>r.id!==saved.id),saved];
   render();if(taskSheetIsCurrent(taskSheet))refreshTodayTasksModal();
  }
  const label=m.name+(slot?' · '+slot:'');
  return await afterWrite(cancel?'已還原：'+label+'，待吃藥':action==='doseOn'?'已補記：'+label+'（'+mdText(date)+'）已吃藥 ✅':'已記錄：'+label+' 已吃藥 ✅',taskSheet?document.querySelector('.modal'):null,scope,cancel?'info':'success');
 }finally{doseActions.delete(actionKey);previous.forEach(([b,disabled,label])=>{if(b.isConnected){b.disabled=disabled;b.removeAttribute('aria-busy');b.textContent=label}});if(JSON.stringify(scope)===JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id])){render();if(taskSheetIsCurrent(taskSheet))refreshTodayTasksModal()}}
}
if(action==='resumeWalkDraft')return restoreWalkDraft();
if(action==='discardWalkDraft'){if(meta.activeWalk||meta.walkSeconds)throw Error('請先取消目前計時');clearWalkDraft();render();return}
if(action==='walkToggle'&&!meta.activeWalk&&isMemorialPet(currentPet()))throw Error('紀念模式中不開始新的計時；過去的活動可以用「補記活動」加入');
if(action==='walkToggle'){if(!meta.activeWalk&&!meta.walkSeconds&&meta.mode==='guest'&&currentPet()){const gw=petInRunningGroupWalk(currentPet().id);if(gw)throw Error('「'+currentPet().name+'」正在群組「'+gw.name+'」的共同活動計時中，請先在群組結束或取消')}if(!meta.activeWalk&&!meta.walkSeconds&&readWalkDraft())throw Error('請先恢復或取消未結束的活動，原計時已保留');if(meta.walkSaveAttempt)throw Error('上一筆保存結果尚待確認，請先重試保存');if(meta.activeWalk){meta.walkSeconds=walkElapsed();meta.activeWalk=null}else meta.activeWalk=Date.now();checkpointWalk();render();return}
if(action==='walkReset'){if(!meta.activeWalk&&!meta.walkSeconds&&readWalkDraft())throw Error('請先恢復活動，或使用上方取消這次活動');if(meta.walkSaveAttempt)throw Error('上一筆保存結果尚待確認，請先重試保存');meta.activeWalk=null;meta.walkSeconds=0;clearWalkDraft();render();toast('已取消未儲存的活動計時');return}
if(action==='walkSave')return saveCurrentWalk();
if(action==='viewPhoto'){const ownerId=meta.user?.id,petId=currentPet()?.id;if(meta.mode==='cloud'&&(Date.now()>=meta.photoLinksExpiresAt||!meta.photoUrls[id])){await refreshGalleryPhotos();if(meta.mode!=='cloud'||meta.user?.id!==ownerId||currentPet()?.id!==petId||meta.tab!=='gallery')return;if(Date.now()>=meta.photoLinksExpiresAt)return toast('照片連結更新失敗，請稍後重試')}const media=meta.state.media_assets.find(x=>x.id===id),url=meta.photoUrls[id];if(!media||!url)return toast('照片尚未載入，請重新開啟相簿');return modal('照片回憶',`<img style="width:100%;max-height:60dvh;object-fit:contain;border-radius:13px" alt="毛孩照片" src="${esc(url)}"><p class="smallprint">${esc(new Date(media.created_at).toLocaleString('zh-TW'))} · 私人照片${media.diary_id?' · 附在日記中':''}${observationForPhoto(media)?' · 附在健康觀察：'+esc(observationPhotoCaption(observationForPhoto(media))):''}</p><a class="button wide" style="text-decoration:none;display:block;text-align:center" href="${esc(url)}" download="pawdays-photo">查看／儲存照片</a>${meta.mode==='guest'?(meta.state.pets.some(x=>x.avatar_media_id===media.id)?'<p class="smallprint">這張是大頭照；要刪除請先更換大頭照或改回貓狗圖示。</p>':`<button type="button" class="button danger wide" data-action="photoDelete" data-id="${esc(media.id)}">刪除這張照片…</button><p class="smallprint">刪除後無法復原，建議先做完整備份。附在日記的文字會保留。</p>`):'<p class="smallprint">雲端照片刪除尚未開通，需先完成安全刪除升級。</p>'}`)}
if(action==='sharePreparedBackup'){
 const backup=meta.preparedBackup;
 if(!backup?.shareable||!backup.file)throw Error('尚未準備好手機備份，請重新執行');
 if(meta.mode!==backup.mode||(meta.user?.id||null)!==backup.ownerId){discardPreparedBackup();throw Error('帳號已變更，請重新準備備份')}
 try{
  await navigator.share({title:'PawDays 毛孩日子｜完整私人備份',files:[backup.file]});
  toast('已開啟手機分享流程；請確認 ZIP 確實儲存在「檔案」');
 }catch(error){
  if(error?.name!=='AbortError')toast('分享選單無法完成，請改用下方「下載完整備份 ZIP」');
 }
 return;
}
if(action==='csvExport')return csvExportModal();
if(action==='csvReview'){const table=document.querySelector('.modal [data-csv-table]')?.value;return csvExportModal(table)}
if(action==='csvDownload'){
 const job=checkedCsvSheet(),blob=csvExportBlob(job),url=URL.createObjectURL(blob);
 const link=document.createElement('a');link.href=url;link.download=csvFilename(job);document.body.append(link);
 try{link.click()}finally{link.remove();setTimeout(()=>URL.revokeObjectURL(url),60000)}
 toast(uiCopy("已準備 CSV 下載；請確認儲存在 iPhone「檔案」或下載項目","CSV download prepared. Check Files or Downloads to confirm it was saved."));
 return;
}
if(action==='csvShare'){
 const job=checkedCsvSheet();if(typeof navigator.share!=='function'||typeof File==='undefined')throw Error(uiCopy("此裝置不支援檔案分享","File sharing is not supported on this device."));
 const file=new File([job.csv],csvFilename(job),{type:'text/csv;charset=utf-8'});
 if(navigator.canShare&&!navigator.canShare({files:[file]}))throw Error(uiCopy("此裝置無法直接分享 CSV，請改用下載","This device cannot share CSV files. Use Download instead."));
 try{await navigator.share({title:uiCopy("PawDays 私人紀錄 CSV","PawDays private records CSV"),files:[file]})}
 catch(error){if(error?.name!=='AbortError')throw Error(uiCopy("分享未完成，請使用下載 CSV","Sharing did not finish. Use Download CSV."))}
 return;
}
if(action==='exportFull')return exportPhotosAndRecords();
if(action==='export'){const exportMode=meta.mode,exportOwner=meta.user?.id||null;if(exportMode==='guest')await refreshCustomTrackers('guest',null);if(meta.mode!==exportMode||(meta.user?.id||null)!==exportOwner)throw Error('帳號已切換，已停止匯出');if(meta.mode==='guest'&&meta.guestError)throw Error('本機資料已鎖定，請先救援原始紀錄');if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端資料尚未讀取完成，不能匯出不完整的備份');const backup={schema:'pawdays-v2',created_at:new Date().toISOString(),mode:meta.mode,warning:'包含私人紀錄，不含照片檔案；請安全保管。',tables:ownedSnapshot(meta.state,meta.user?.id||null)};const customTrackers=captureCustomTrackers(meta.mode,meta.user?.id||null,backup.tables.pets);if(customTrackers)backup.custom_trackers=customTrackers;const blob=new Blob([JSON.stringify(backup,null,2)],{type:'application/json'});const link=document.createElement('a'),url=URL.createObjectURL(blob);link.href=url;link.download=`pawdays-records-${localDate()}.json`;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return toast('已匯出文字紀錄 JSON（不含照片）')}
if(action==='logout')return modal('確認登出雲端帳號','<div class="card-note">登出不會刪除雲端毛孩與照片。下次請使用已連結至此帳號的登入方式；使用 Email 登入時，寄信額度可能暫時不足。</div><button class="button outline wide" data-action="close">取消，保持登入</button><button class="button danger wide" data-action="confirmLogout">我確認要登出</button>');
if(action==='deleteAccountStart')return deleteAccountSheet();
if(action==='pushSettings')return pushSettingsSheet();
if(action==='emergencySheet')return emergencySheet();
if(action==='emergencyCard')return emergencyCard();
if(action==='lostPoster')return lostPosterForm();
if(action==='cardShare')return cardShare();
if(action==='visitOverview')return visitOverview();
if(action==='weeklyReview')return weeklyReview();
if(action==='memorialShare')return memorialShareForm();
if(action==='pushMute'){const on=!pushMuteToggle(id);toast(on?'已恢復這隻毛孩的背景通知':'已暫停這隻毛孩的背景通知');return}
if(action==='retentionCloudConfirm')return retentionCloudConfirm();
if(action==='retentionArchive')return retentionArchiveSheet();
if(action==='retentionArchiveMore')return retentionArchiveSheet((meta.retentionArchiveLimit||50)+50);
if(action==='pushEnable')return pushEnable();
if(action==='pushDisable')return pushDisable();
if(action==='pushTest')return pushTest();
if(action==='pushResync'){if(meta.mode!=='cloud'||!pushLocal())throw Error('這台裝置尚未開啟背景通知');const n=await pushSync();toast('已重新排定 '+(n||0)+' 則未來 7 天的提醒','success');return pushSettingsSheet()}
if(action==='confirmLogout'){const c=await getClient();const local=pushLocal();if(local){try{await c.from('push_subscriptions').delete().eq('endpoint',local.endpoint)}catch{};try{const sub=await pushSubscription();if(sub)await sub.unsubscribe()}catch{};try{localStorage.removeItem(pushKey())}catch{}}const {error}=await c.auth.signOut();if(error)throw error;if(meta.mode==='cloud')returnToGuest();toast('已登出雲端帳號；已切回本機資料')}}
document.addEventListener('keydown',event=>{
 const sheet=$('overlay').querySelector('.modal');if(!sheet||document.querySelector('dialog[open]'))return;
 if(event.key==='Enter'&&event.target.matches?.('[data-native-keypad="1"]')){event.preventDefault();event.target.blur();return;}
 if(event.key==='Escape'){event.preventDefault();handleAction('close').catch(e=>toast(e.message));return}
 if(event.key!=='Tab')return;
 const nodes=[...sheet.querySelectorAll('button:not(:disabled),input:not(:disabled):not([type=hidden]),select:not(:disabled),textarea:not(:disabled),a[href],[tabindex="0"]')].filter(e=>e.getClientRects().length);
 const first=nodes[0],last=nodes.at(-1);if(!first){event.preventDefault();sheet.focus();return}
 if(event.shiftKey&&(document.activeElement===first||!sheet.contains(document.activeElement))){event.preventDefault();last.focus()}else if(!event.shiftKey&&(document.activeElement===last||!sheet.contains(document.activeElement))){event.preventDefault();first.focus()}
});
document.addEventListener('focusin',event=>{const sheet=event.target.closest?.('.modal');if(sheet)enhanceNumericInputs(sheet)});
document.addEventListener('click',async event=>{const t=event.target.closest('[data-action],[data-tab]');if(!t)return;if(t.dataset.tab){meta.tab=t.dataset.tab;$('screen').scrollTop=0;render();if(meta.tab==='gallery'){if(meta.mode==='guest')await renderLocalPhotos();else await refreshGalleryPhotos()}else if(meta.mode==='cloud')refreshAvatarUrls().catch(()=>{});return}if(t.dataset.action==='backdrop'&&event.target!==t)return;const savedFocus=rememberTaskControl(),taskRoot=document.querySelector('.modal .all-tasks'),savedSheetFocus=taskRoot?rememberTaskControl(taskRoot,taskViewKey(),meta.tab):null;try{const sheet=document.querySelector('.modal');if(sheetHasUnsavedChanges(sheet)&&['observation','foodObservation','observationGroup','addDiary','addHealth','addMedication','quickWeight','addActivity','fundExpense','fundDeposit','pets','editPet','editHealth','editMedication','editFund','editDiary','addRoutine','editRoutine','routineBackfill','recordSearch','retentionSettings','appearance','language'].includes(t.dataset.action)){requestModalClose([t.dataset.action,t.dataset.id,t.dataset.slot]);return}await handleAction(t.dataset.action,t.dataset.id,t.dataset.slot,t.dataset.viewDay)}catch(e){console.error(e);toast('操作失敗：'+(e.message||'未知錯誤'),'error')}finally{restoreTaskControl(savedFocus);const taskRoot=document.querySelector('.modal .all-tasks');if(taskRoot)restoreTaskControl(savedSheetFocus,taskRoot)}});
document.addEventListener('input',event=>{const input=event.target;if(input.form?.dataset.form==='quickWeight'&&input.name==='weight_value')syncWeightPreview(input.form);resumeDraftEditing(input.form||input);if(input.matches?.('[data-retention-choice]')&&input.form?.dataset.form==='retention')syncRetentionForm(input.form);if(input.id==='care-handoff-text'){const sheet=input.closest('.modal');fitSharePreview(sheet);clearCareDocument(sheet);if(sheet?._share)lockShareButtons(sheet,sheet._share.pending||!input.value.trim())}if(input.form?.dataset.form==='routine')syncRoutineForm(input.form);if(input.form?.dataset.form==='petGroupFund')syncGroupFundPreview(input.form);const dialog=input.closest?.('dialog[data-profile-editor=color]');if(!dialog)return;if(input.matches('[data-profile-rgb]')){syncProfileColor('#'+[...dialog.querySelectorAll('[data-profile-rgb]')].map(i=>Number(i.value).toString(16).padStart(2,'0')).join(''))}else if(input.id==='profile-color-hex'&&/^#[0-9a-f]{6}$/i.test(input.value))syncProfileColor(input.value)});
document.addEventListener('click',event=>{const t=event.target;if(!t?.matches?.('input[data-batch-chip]'))return;const form=t.form,b=form?._batch;if(!b)return;
 // Tapping the selected chip again clears that item, so one sheet can be corrected without reopening.
 if(b.chips[t.name]===t.value){t.checked=false;b.chips[t.name]=''}else b.chips[t.name]=t.value;syncObservationBatch(form)});
document.addEventListener('change',event=>{const t=event.target;resumeDraftEditing(t.form||t);if(t.matches('[data-retention-choice]')&&['retention','retentionCloud'].includes(t.form?.dataset.form))syncRetentionForm(t.form);if(t.matches('[data-share-part]')){try{changeShareSelection(t.closest('.modal'))}catch(e){toast(e.message)}return}
if(t.form?.matches('form[data-form=medication],form[data-form=medicationEdit]')&&(t.matches('[data-repeat-select]')||['cycle_days','cycle_times'].includes(t.name)))syncMedicationCycle(t.form);
if(t.form?.dataset.form==='weightAxis'&&t.name==='axis_mode')syncWeightAxis(t.form);
if(t.form?.dataset.form==='observationTrends'&&t.name==='trend_kind'){const select=t.form.elements.trend_metric,options=trendMetrics(t.value);select.innerHTML=editOptions(options,options.some(([k])=>k===select.value)?select.value:'records')}
if(t.form?.dataset.form==='routine'){if(t.matches('[data-routine-kind]'))handleAction('routinePreset',t.value);else syncRoutineForm(t.form)}
if(t.form?.dataset.form==='restoreGuest'&&t.name==='archive')resetRestoreReview(t.form);
if(t.form?.dataset.form==='customDefinition')syncCustomDefinition(t.form);
if(t?.matches?.('[data-file-label]')){const f=t.files?.[0],lab=t.closest('label');if(lab&&lab.firstChild?.nodeType===3)lab.firstChild.textContent=f?'📷 已選：'+(f.name.length>18?f.name.slice(0,16)+'…':f.name):'📷 加入照片（可略過）'}
if(t?.matches?.('[data-batch-chip],[name^=amt_],[name^=cnt_]'))syncObservationBatch(t.form);
if(t?.matches?.('[data-memory-type]')){meta.memoryType=t.value;render();return}
if(t?.matches?.('[data-memory-state]')){meta.memoryState=t.value;render();return}
if(t?.matches?.('[data-memory-month]')){
 const date=t.value+'-01';if(!validDate(date)||date<'1900-01-01'||date>'2199-12-31'){toast('請選擇 1900 至 2199 年的有效月份');return}
 meta.memoryMonth=t.value;meta.memoryDate=date;render();return;
}
if(t?.matches?.('[data-weight-unit]')){
 const input=t.form?.elements.weight_value;
 if(input){const toGrams=t.value==='g',before=Number(input.value);if(input.value&&Number.isFinite(before))input.value=convertWeightUnit(input.value,toGrams);const step=toGrams?'10':'0.01';input.dataset.numStep=step;input.setAttribute('min',toGrams?'10':'0.01');input.setAttribute('max',toGrams?'499990':'499.99');input.setAttribute('step',step);input.placeholder=toGrams?tr('weight.placeholder.g'):tr('weight.placeholder.kg')}
 t.form?.querySelector('[data-weight-confirmation]')?.remove();if(t.form)syncWeightPreview(t.form);refreshNumericInputs(t.form?.closest('.modal'));
}
if(t?.matches?.('[data-observation-filter]')){meta.observationKindFilter=t.value;meta.observationLimit=20;render()}
 if(t?.matches?.('[data-observation-date]')){if(!validDate(t.value)||t.value>localDate())throw Error('請選擇有效的觀察日期');observationHistoryContext();meta.observationHistoryDate=t.value;meta.observationHistoryHour='';meta.observationLimit=20;render()}
 if(t?.matches?.('[data-observation-hour]')){if(t.value!==''&&!/^(?:[01][0-9]|2[0-3])$/.test(t.value))throw Error('時段不正確');observationHistoryContext();meta.observationHistoryHour=t.value;meta.observationLimit=20;render()}
if(t?.matches?.('input[name=status]')&&t.form?.dataset.form==='observation')syncObservationInputs(t.form);
if(t?.matches?.('select[name=active]')){const button=t.form?.querySelector('[data-med-calendar]');if(button)button.disabled=t.value!=='yes'}if(t?.matches?.('[data-repeat-select]')){const form=t.closest('form');syncMedicationCycle(form);form?.querySelectorAll('[data-show-for]').forEach(el=>{el.hidden=!el.dataset.showFor.split(' ').includes(t.value)});const label=form?.querySelector('label[for=field-start_on]');if(label)label.textContent=t.value==='once'?'日期':'開始日期'}refreshNumericInputs(t.closest?.('.modal'));if(t?.matches?.('[data-autosubmit]')&&t.files?.length)t.form?.requestSubmit()});
/* PD-22-03: tie the visible error to the form and to the first invalid field, so VoiceOver reads it with the field. */
let formErrorSeq=0;
function linkFormError(form,feedback){
 feedback.id='form-error-'+(++formErrorSeq);
 form.setAttribute('aria-describedby',[form.getAttribute('aria-describedby'),feedback.id].filter(Boolean).join(' '));
 const field=[...form.querySelectorAll('input,select,textarea')].find(n=>n.type!=='hidden'&&!n.disabled&&n.willValidate&&!n.checkValidity());
 if(field){field.setAttribute('aria-invalid','true');field.setAttribute('aria-describedby',[field.getAttribute('aria-describedby'),feedback.id].filter(Boolean).join(' '))}
}
function validateDateFields(form){
 for(const el of form.querySelectorAll('input[type=date]')){
  if(el.disabled||!el.value)continue;const label=(form.querySelector('label[for="'+el.id+'"]')?.textContent||uiCopy('日期','Date')).replace(/（.*?）/g,'').trim();
  const fail=msg=>{el.setCustomValidity(msg);el.addEventListener('input',()=>el.setCustomValidity(''),{once:true});throw Error(msg)};
  if(!validDate(el.value))fail(uiCopy(label+'不是有效的日期',label+' is not a valid date.'));
  if(el.min&&el.value<el.min)fail(uiCopy(label+'不能早於 '+el.min,label+' cannot be before '+el.min+'.'));
  if(el.max&&el.value>el.max)fail(el.max===localDate()?uiCopy(label+'不能晚於今天（'+el.max+'）',label+' cannot be later than today ('+el.max+').'):uiCopy(label+'不能晚於 '+el.max,label+' cannot be after '+el.max+'.'));
 }
}
function clearFormErrorLinks(form){
 form.querySelectorAll('[data-form-error]').forEach(n=>{const id=n.id;n.remove();if(!id)return;for(const el of [form,...form.querySelectorAll('[aria-describedby]')]){const rest=(el.getAttribute('aria-describedby')||'').split(/\s+/).filter(x=>x&&x!==id);if(rest.length)el.setAttribute('aria-describedby',rest.join(' '));else el.removeAttribute('aria-describedby')}});
 form.querySelectorAll('[aria-invalid]').forEach(n=>n.removeAttribute('aria-invalid'));
}
document.addEventListener('submit',async event=>{
 const form=event.target.closest('form[data-form]');if(!form)return;event.preventDefault();
 if(meta.busy||form.dataset.saving==='true')return;
 clearFormErrorLinks(form);form.setAttribute('aria-busy','true');
 form.dataset.saving='true';const submitter=event.submitter,buttons=[...form.querySelectorAll('button[type=submit],button:not([type])')],disabled=buttons.map(b=>b.disabled);
 buttons.forEach(b=>b.disabled=true);const stopProgress=startFormProgress(form,submitter||buttons.find((b,i)=>!disabled[i]));refreshNumericInputs(form.closest('.modal'));
 try{validateNumericFields(form);validateDateFields(form);await handleSubmit(form,submitter)}catch(error){
  if(form.isConnected){const feedback=document.createElement('p');feedback.dataset.formError='';feedback.className='card-note form-error';feedback.setAttribute('role','alert');feedback.textContent=error.message||'這次尚未確認保存，請檢查輸入後重試';const save=form.querySelector('button[type=submit],button:not([type])');if(save)save.before(feedback);else form.append(feedback);linkFormError(form,feedback);feedback.scrollIntoView({block:'nearest'})}

  if(['observation','observationDelete'].includes(form.dataset.form)){if(observationContextAlive(form._observationContext)){observationFeedback(form,'未能儲存：'+(error.message||'請稍後重試')+'。輸入已保留。');toast(error.message||'未能儲存，請重試','error')}}
  else if(['verifyMagicLink','verifyEmailOtp'].includes(form.dataset.form))toast('登入未完成：'+(error.message||'驗證失敗'),'error');
  else{console.error(error);toast((form.dataset.form==='verifyBackup'?'檢查失敗：':form.dataset.form==='avatarUpload'?'照片無法開啟：':'未能儲存：')+(error.message||'未知錯誤'),'error')}
 }finally{stopProgress();form.removeAttribute('aria-busy');delete form.dataset.saving;buttons.forEach((button,i)=>{if(button.isConnected)button.disabled=disabled[i]});refreshNumericInputs(form.closest('.modal'))}
});
window.visualViewport?.addEventListener('resize',syncUsableViewport);window.visualViewport?.addEventListener('scroll',syncUsableViewport);window.addEventListener('resize',syncUsableViewport);syncUsableViewport();
document.addEventListener('toggle',event=>{if(event.target.matches?.('details[open]'))fitSharePreview(event.target.closest('.modal'));},true);
let renderedLocalDay=localDate();
setInterval(()=>{const day=localDate();if(day!==renderedLocalDay&&!meta.modal){renderedLocalDay=day;render()}const n=$('timer');if(n)n.textContent=timerString(walkElapsed())},500);
window.addEventListener('offline',()=>{if(meta.mode==='cloud'){meta.cloudStale=true;render()}updateConnectionUI();toast('目前離線；雲端資料不會自動保存')});
window.addEventListener('online',()=>{if(meta.mode==='cloud')render();updateConnectionUI();toast('連線已恢復；雲端帳號請按「立即重新讀取」確認資料')});
window.matchMedia?.('(prefers-color-scheme: dark)').addEventListener?.('change',()=>{if(appearancePrefs().mode==='system')applyAppearance()});
window.addEventListener('pagehide',checkpointWalk);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')checkpointWalk()});setInterval(()=>{if(meta.activeWalk)checkpointWalk()},10000);
captureJoinCode();loadGuest();render();loadLocalAvatars();if(configured)initializeCloud();
if(pendingJoinCode()&&!configured)setTimeout(()=>{if(!meta.modal)familyJoinSheet()},400);else if(pendingJoinCode())setTimeout(()=>{if(meta.mode==='guest'&&!meta.modal)familyJoinSheet()},2500);
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'||location.hostname==='127.0.0.1')){
 navigator.serviceWorker.register('./sw.js',{scope:'./'}).catch(error=>console.warn('Offline app shell unavailable',error));
}
/* Tapping a background notification while PawDays is already open (sw.js posts push-open): show today's tasks.
   An open sheet may hold unsaved input, so it is left alone and only a hint is shown. */
function pushOpened(){
 if(meta.modal){toast('有新的照護提醒；完成目前的視窗後可到首頁查看今日待辦');return 'hint'}
 const p=currentPet();if(!p||isMemorialPet(p)){meta.tab='home';render();return 'home'}
 meta.tab='home';render();todayTasksModal();return 'tasks';
}
if('serviceWorker' in navigator)navigator.serviceWorker.addEventListener?.('message',event=>{if(event.data?.type==='push-open')pushOpened()});


let dailyReminderView='';setInterval(()=>{if(document.visibilityState!=='visible'||meta.modal||!currentPet()||!['home','health'].includes(meta.tab))return;const key=dailyReminderKey()+localDate()+dailyReminderDue()+new Date().getHours()+':'+new Date().getMinutes();if(key!==dailyReminderView){dailyReminderView=key;render()}},30000);
try{if(sessionStorage.getItem('pawdays-erased')){sessionStorage.removeItem('pawdays-erased');setTimeout(()=>toast(uiCopy('這台裝置上的 PawDays 資料已全部刪除','All PawDays data on this device was deleted')),300)}}catch{}
/* Observation form: tap or Enter on a photo thumbnail toggles a larger in-place view (no modal switch, form edits kept). */
function toggleObsThumb(img){const big=img.classList.toggle('obs-thumb-big');img.setAttribute('aria-pressed',String(big))}
document.addEventListener('click',event=>{const img=event.target?.closest?.('img[data-obs-thumb]');if(img)toggleObsThumb(img)});
document.addEventListener('keydown',event=>{const img=event.target?.closest?.('img[data-obs-thumb]');if(img&&(event.key==='Enter'||event.key===' ')){event.preventDefault();toggleObsThumb(img)}});
/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */
/* Claude batch 10 (2026-11-05): insights and entry shortcuts.
   Everything here is computed from records already on this device/account, or from two per-pet device
   preferences (monthly budget, weekly activity goal) kept in localStorage under a "pawdays-" key, so
   "delete all data on this device" clears them. No new tables, no cloud schema, no health judgement.
   Hooked in by wrapping render/handleAction/handleSubmit, so no existing app.js line changes.
   The browser copy is the generated block at the end of app.js (node scripts/sync_claude_insights.cjs). */
const INSIGHT_KINDS=[['visit','🩺','就醫','Vet visit'],['vaccine','💉','疫苗','Vaccine'],['test','🔬','檢查','Test'],['weight','⚖️','體重','Weight'],['other','📝','其他','Other']];
const INSIGHT_DATE_FIELDS=new Set(['occurred_on','done_on','lost_on','doc_date','custom_day']);
function insightPrefKey(p=currentPet()){return 'pawdays-insights:'+JSON.stringify([meta.mode,meta.user?.id||'guest',p?.id||''])}
function insightPrefs(p=currentPet()){
 try{const v=JSON.parse(localStorage.getItem(insightPrefKey(p))||'null')||{};
  const budget=Number.isSafeInteger(v.budget_minor)&&v.budget_minor>0&&v.budget_minor<=999999900?v.budget_minor:0;
  const goal=Number.isSafeInteger(v.weekly_goal_min)&&v.weekly_goal_min>0&&v.weekly_goal_min<=5000?v.weekly_goal_min:0;
  return {budget_minor:budget,weekly_goal_min:goal}}catch{return {budget_minor:0,weekly_goal_min:0}}
}
function saveInsightPrefs(patch){
 const next={...insightPrefs(),...patch};
 try{if(!next.budget_minor&&!next.weekly_goal_min)localStorage.removeItem(insightPrefKey());else localStorage.setItem(insightPrefKey(),JSON.stringify(next))}
 catch{throw Error(uiCopy('這台裝置無法保存設定（瀏覽器儲存空間不可用）','This device could not save the setting (browser storage unavailable)'))}
}
function insightDaysAgo(date){const n=dayNumber(localDate())-dayNumber(date);return n<=0?uiCopy('今天','today'):n===1?uiCopy('昨天','yesterday'):uiCopy(n+' 天前',n+' days ago')}
function insightMonthKey(date){return String(date).slice(0,7)}
function insightExpenses(){return owned('fund_transactions').filter(r=>r.kind==='expense'&&validDate(String(r.occurred_on)))}
function insightMinutes(sec){return Math.round(Number(sec||0)/60)}
function insightSessions(){return owned('walk_sessions').filter(x=>x.started_at&&Number.isFinite(Date.parse(x.started_at))).map(x=>({...x,day:localDate(new Date(x.started_at)),hour:new Date(x.started_at).getHours()}))}
function insightBar(pct,label){pct=Math.max(0,Math.min(100,pct));return '<div class="progress" role="img" aria-label="'+esc(label)+'"><span style="width:'+pct.toFixed(1)+'%"></span></div>'}

/* 1. Monthly budget (device preference) + panel on the fund tab. */
function insightBudgetLine(){
 const b=insightPrefs().budget_minor;if(!b)return '';
 const month=insightMonthKey(localDate()),used=insightExpenses().filter(r=>insightMonthKey(r.occurred_on)===month).reduce((s,r)=>s+Number(r.amount_minor||0),0),pct=used/b*100;
 const text=used>b?uiCopy('本月支出已超過預算 '+formatMoney(used-b),'This month is '+formatMoney(used-b)+' over budget'):uiCopy('本月已用 '+pct.toFixed(0)+'%，還剩 '+formatMoney(b-used),pct.toFixed(0)+'% used this month, '+formatMoney(b-used)+' left');
 return '<div data-insight-budget'+(used>b?' data-over="1"':'')+'><div class="stat"><small>'+esc(uiCopy('本月預算 ','Monthly budget ')+formatMoney(b))+'</small><small>'+esc(formatMoney(used))+'</small></div>'+insightBar(pct,text)+'<p class="caption"'+(used>b?' role="status"':'')+'>'+(used>b?'⚠️ ':'')+esc(text)+'</p></div>';
}
function insightFundPanel(){
 const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
 return '<div class="panel insight-panel" data-insight-panel="fund"><h3 class="insight-title">📊 '+esc(uiCopy('花費洞察','Spending insights'))+'</h3>'+insightBudgetLine()+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightFundYear">'+esc(uiCopy('年度花費','Yearly spending'))+'</button><button type="button" class="button outline" data-action="insightFundTop">'+esc(uiCopy('最大筆支出','Largest expenses'))+'</button><button type="button" class="button outline" data-action="insightBudget">'+esc(insightPrefs().budget_minor?uiCopy('調整月預算','Edit budget'):uiCopy('設定月預算','Set budget'))+'</button>'+
  (last?'<button type="button" class="button outline" data-action="insightRepeatExpense">'+esc(uiCopy('再記一筆同上次','Repeat last expense'))+'</button>':'')+'</div></div>';
}
function insightBudgetSheet(){
 const b=insightPrefs().budget_minor;
 return modal(uiCopy('每月支出預算','Monthly budget'),'<form data-form="insightBudget"><p class="caption">'+esc(uiCopy('只用來顯示本月已用多少，不會阻擋記帳。設定只存在這台裝置、這隻毛孩；填 0 可取消。','Only shows how much of this month is used; it never blocks entries. Saved on this device for this pet only; enter 0 to remove it.'))+'</p>'+
  field(uiCopy('每月預算 NT$','Monthly budget NT$'),'budget','number','min="0" max="9999999" step="1" inputmode="numeric" enterkeyhint="done" data-native-keypad="1" required value="'+(b?Math.round(b/100):'')+'"')+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存預算','Save budget'))+'</button></form>');
}
/* 2. Yearly spending: per-month bars, total, monthly average and category split. */
function insightFundYear(year){
 const thisYear=Number(localDate().slice(0,4));year=Number(year)||thisYear;if(year<1990||year>thisYear)year=thisYear;
 const rows=insightExpenses().filter(r=>String(r.occurred_on).startsWith(year+'-')),deposits=owned('fund_transactions').filter(r=>r.kind==='deposit'&&String(r.occurred_on).startsWith(year+'-')).reduce((s,r)=>s+Number(r.amount_minor||0),0);
 const months=Array.from({length:12},(_,i)=>rows.filter(r=>Number(r.occurred_on.slice(5,7))===i+1).reduce((s,r)=>s+Number(r.amount_minor||0),0));
 const total=months.reduce((a,b)=>a+b,0),elapsed=year===thisYear?Number(localDate().slice(5,7)):12,max=Math.max(...months,1);
 const cats={};for(const r of rows){const c=fundParts(r).cat||uiCopy('未分類','Uncategorised');cats[c]=(cats[c]||0)+Number(r.amount_minor||0)}
 const catRows=Object.entries(cats).sort((a,b)=>b[1]-a[1]);
 const years=[...new Set(owned('fund_transactions').map(r=>Number(String(r.occurred_on).slice(0,4))).filter(y=>y>=1990&&y<=thisYear))];
 const nav='<div class="two-buttons">'+(years.some(y=>y<year)?'<button type="button" class="button outline" data-action="insightFundYear" data-id="'+(year-1)+'">← '+(year-1)+'</button>':'<span></span>')+(year<thisYear?'<button type="button" class="button outline" data-action="insightFundYear" data-id="'+(year+1)+'">'+(year+1)+' →</button>':'<span></span>')+'</div>';
 return modal(uiCopy(year+' 年花費',year+' spending'),'<div data-insight-year="'+year+'">'+
  '<div class="grid2"><div class="panel"><span class="desc">'+esc(uiCopy('全年支出','Total spent'))+'</span><strong data-insight-total>'+esc(formatMoney(total))+'</strong></div><div class="panel"><span class="desc">'+esc(uiCopy('每月平均（'+elapsed+' 個月）','Monthly average ('+elapsed+' months)'))+'</span><strong>'+esc(formatMoney(Math.round(total/elapsed)))+'</strong></div></div>'+
  '<p class="caption">'+esc(uiCopy('同年存入 '+formatMoney(deposits)+'；共 '+rows.length+' 筆支出。','Deposited '+formatMoney(deposits)+' this year; '+rows.length+' expenses.'))+'</p>'+
  (total?'<ol class="insight-bars">'+months.map((m,i)=>'<li><span class="insight-bar-label">'+esc(uiCopy((i+1)+' 月','M'+(i+1)))+'</span>'+insightBar(m/max*100,uiCopy((i+1)+' 月 ','Month '+(i+1)+' ')+formatMoney(m))+'<span class="insight-bar-value">'+esc(formatMoney(m))+'</span></li>').join('')+'</ol>'+
   '<h4>'+esc(uiCopy('依分類','By category'))+'</h4>'+catRows.map(([c,v])=>row(fundCatEmoji(c),c,(v/total*100).toFixed(0)+'%',esc(formatMoney(v)))).join(''):empty(esc(uiCopy('這一年還沒有支出紀錄','No expenses recorded this year'))))+
  nav+'<p class="smallprint">'+esc(uiCopy('只計算目前毛孩的支出；群組共同支出以這隻的分攤金額計。','Counts this pet only; shared group expenses use this pet\'s share.'))+'</p></div>');
}
/* 3. Largest expenses this year (tap to edit). */
function insightFundTop(){
 const year=localDate().slice(0,4),rows=insightExpenses().filter(r=>r.occurred_on.startsWith(year+'-')).sort((a,b)=>Number(b.amount_minor)-Number(a.amount_minor)||String(b.occurred_on).localeCompare(String(a.occurred_on))).slice(0,5);
 return modal(uiCopy('今年最大筆支出','Largest expenses this year'),'<div data-insight-top>'+(rows.length?rows.map((r,i)=>row(['🥇','🥈','🥉','4️⃣','5️⃣'][i],fundText(r),r.occurred_on,'<span class="fund-amount expense">−'+esc(formatMoney(r.amount_minor))+'</span>'+editButton('editFund',r.id))).join(''):empty(esc(uiCopy('今年還沒有支出紀錄','No expenses this year'))))+'</div>');
}
/* 4. Repeat the last expense: opens the normal expense sheet with amount/category/note filled in, date today. */
async function insightRepeatExpense(){
 const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
 if(!last)throw Error(uiCopy('還沒有可參考的支出','No earlier expense to copy'));
 await insightBaseAction('fundExpense');insightFillExpense(last);
}
function insightFillExpense(last){
 const form=document.querySelector('.modal form[data-form=fund]');if(!form)return;
 const f=fundParts(last),amount=Number(last.amount_minor)/100;
 if(Number.isInteger(amount))form.elements.amount.value=String(amount);
 const radio=[...form.querySelectorAll('input[name=category]')].find(x=>x.value===f.cat);if(radio)radio.checked=true;
 if(f.note)form.elements.note.value=f.note.slice(0,250);
 form.querySelector('[data-insight-repeat-note]')?.remove();
 const note=document.createElement('p');note.className='caption';note.dataset.insightRepeatNote='';note.textContent=uiCopy('已帶入上一筆（'+last.occurred_on+'），日期為今天，請確認後保存。','Filled from the last expense ('+last.occurred_on+'); the date is today. Check, then save.');form.prepend(note);
 form.elements.amount.dispatchEvent(new Event('input',{bubbles:true}));
}

/* 5–8. Health tab: days since last of each kind, browse by kind, weight change, copy as template. */
function insightLastByKind(){
 const rs=owned('health_records'),out=[];
 for(const [kind,emoji,zh,en] of INSIGHT_KINDS.slice(0,4)){
  const list=rs.filter(r=>kind==='weight'?Number(r.weight_kg)>0||r.kind==='weight':r.kind===kind).map(r=>String(r.occurred_on)).filter(validDate).sort();
  if(list.length)out.push([kind,emoji,uiCopy(zh,en),list.at(-1)]);
 }
 return out;
}
function insightHealthPanel(){
 const last=insightLastByKind();
 return '<div class="panel insight-panel" data-insight-panel="health"><h3 class="insight-title">🗓 '+esc(uiCopy('距離上次','Since last'))+'</h3>'+
  (last.length?'<ul class="insight-since">'+last.map(([k,e,l,d])=>'<li data-since="'+k+'">'+e+' '+esc(l)+'：<strong>'+esc(insightDaysAgo(d))+'</strong> <small>'+esc(d)+'</small></li>').join('')+'</ul>':'<p class="caption">'+esc(uiCopy('新增健康紀錄後，這裡會顯示距離上次就醫、疫苗、檢查與量體重的天數。','After you add health records, days since the last visit, vaccine, test and weigh-in appear here.'))+'</p>')+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightHealthKind" data-id="visit">'+esc(uiCopy('依類型瀏覽','Browse by type'))+'</button><button type="button" class="button outline" data-action="insightWeight">'+esc(uiCopy('體重變化','Weight change'))+'</button></div></div>';
}
function insightHealthKind(kind){
 if(!INSIGHT_KINDS.some(k=>k[0]===kind))kind='visit';
 const rs=owned('health_records').filter(r=>r.kind===kind).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));
 const counts=Object.fromEntries(INSIGHT_KINDS.map(([k])=>[k,owned('health_records').filter(r=>r.kind===k).length]));
 const tabs='<div class="segmented insight-kinds" role="radiogroup" aria-label="'+esc(uiCopy('紀錄類型','Record type'))+'">'+INSIGHT_KINDS.map(([k,e,zh,en])=>'<button type="button" role="radio" aria-checked="'+(k===kind)+'" class="'+(k===kind?'on':'')+'" data-action="insightHealthKind" data-id="'+k+'">'+e+' '+esc(uiCopy(zh,en))+' '+counts[k]+'</button>').join('')+'</div>';
 const shown=rs.slice(0,100);
 return modal(uiCopy('依類型瀏覽健康紀錄','Health records by type'),tabs+'<div data-insight-kind="'+kind+'">'+(shown.length?shown.map(r=>row(INSIGHT_KINDS.find(k=>k[0]===kind)[1],String(r.note||'').split('\n')[0].slice(0,40)||uiCopy('（沒有內容）','(no notes)'),r.occurred_on+(Number(r.weight_kg)>0?' · '+Number(r.weight_kg)+' kg':''),editButton('editHealth',r.id))).join('')+(rs.length>shown.length?'<p class="caption">'+esc(uiCopy('只顯示最近 100 筆，共 '+rs.length+' 筆。','Showing the latest 100 of '+rs.length+'.'))+'</p>':''):empty(esc(uiCopy('這個類型還沒有紀錄','No records of this type yet'))))+'</div>');
}
function insightWeightSeries(){
 const byDay=new Map();for(const r of owned('health_records')){const w=Number(r.weight_kg),d=String(r.occurred_on);if(w>0&&validDate(d))byDay.set(d,w)}
 return [...byDay.entries()].sort((a,b)=>a[0].localeCompare(b[0]));
}
function insightWeight(){
 const s=insightWeightSeries();
 if(!s.length)return modal(uiCopy('體重變化','Weight change'),empty(esc(uiCopy('還沒有體重紀錄','No weight records yet'))));
 const [lastDay,lastW]=s.at(-1);
 const rows=[[30,'30 天','30 days'],[90,'90 天','90 days'],[365,'一年','1 year']].map(([n,zh,en])=>{
  const cutoff=addDays(lastDay,-n),past=s.filter(([d])=>d<=cutoff).at(-1);
  if(!past)return '<li data-weight-span="'+n+'">'+esc(uiCopy(zh+'前：沒有足夠早的紀錄',en+' ago: no record that early'))+'</li>';
  const diff=Math.round((lastW-past[1])*100)/100,pct=past[1]?diff/past[1]*100:0,sign=diff>0?'+':diff<0?'−':'±';
  return '<li data-weight-span="'+n+'">'+esc(uiCopy('與 '+zh+'前（'+past[0]+'，'+past[1]+' kg）相比：','Versus '+en+' ago ('+past[0]+', '+past[1]+' kg): '))+'<strong>'+sign+Math.abs(diff).toFixed(2)+' kg（'+sign+Math.abs(pct).toFixed(1)+'%）</strong></li>';
 }).join('');
 return modal(uiCopy('體重變化','Weight change'),'<div data-insight-weight><p>'+esc(uiCopy('最新：'+lastW+' kg（'+lastDay+'）','Latest: '+lastW+' kg ('+lastDay+')'))+'</p><ul class="insight-since">'+rows+'</ul><p class="smallprint">'+esc(uiCopy('只是把你記錄的數字相減，不代表健康判斷；體重變化有疑問請詢問獸醫。','This only subtracts the numbers you recorded and is not a health judgement; ask your vet about any concern.'))+'</p></div>');
}
async function insightHealthCopy(id){
 const p=currentPet(),h=meta.state.health_records.find(x=>x.id===id&&x.pet_id===p?.id);if(!h)throw Error(uiCopy('健康紀錄不存在或不屬於目前毛孩','Health record not found for this pet'));
 const sheet=document.querySelector('.modal');if(sheet&&sheetHasUnsavedChanges(sheet))throw Error(uiCopy('請先儲存或取消目前的修改，再用它當範本','Save or discard your edits before using this as a template'));
 await insightBaseAction('addHealth');
 const form=document.querySelector('.modal form[data-form=health]');if(!form)return;
 form.elements.kind.value=h.kind;form.elements.note.value=String(h.note||'').slice(0,5000);
 const note=document.createElement('p');note.className='caption';note.dataset.insightTemplateNote='';note.textContent=uiCopy('已帶入「'+h.occurred_on+'」那筆的類型與內容；日期為今天，體重請重新量。','Copied the type and notes from '+h.occurred_on+'; the date is today and weight is left blank.');form.prepend(note);
 form.elements.note.dispatchEvent(new Event('input',{bubbles:true}));
}

/* 9–12. Activity: weekly goal, streaks, last 4 weeks, time of day. */
function insightStreaks(){
 const days=[...new Set(insightSessions().map(x=>x.day))].sort();if(!days.length)return {current:0,best:0};
 let best=1,run=1;for(let i=1;i<days.length;i++){run=dayNumber(days[i])-dayNumber(days[i-1])===1?run+1:1;best=Math.max(best,run)}
 const set=new Set(days),today=localDate();let start=set.has(today)?today:set.has(addDays(today,-1))?addDays(today,-1):null,current=0;
 while(start&&set.has(start)){current++;start=addDays(start,-1)}
 return {current,best};
}
function insightWalkPanel(){
 const pet=currentPet();if(isMemorialPet(pet))return '';
 const goal=insightPrefs().weekly_goal_min,from=addDays(localDate(),-6),mins=insightMinutes(insightSessions().filter(x=>x.day>=from&&x.day<=localDate()).reduce((s,x)=>s+Number(x.duration_seconds||0),0)),st=insightStreaks();
 const goalText=goal?(mins>=goal?uiCopy('最近 7 天 '+mins+' 分，已達成每週 '+goal+' 分目標 🎉','Last 7 days: '+mins+' min, weekly goal of '+goal+' min reached 🎉'):uiCopy('最近 7 天 '+mins+' / '+goal+' 分，還差 '+(goal-mins)+' 分','Last 7 days: '+mins+' / '+goal+' min, '+(goal-mins)+' min to go')):'';
 return '<div class="panel insight-panel" data-insight-panel="walk"><h3 class="insight-title">🔥 '+esc(uiCopy('活動節奏','Activity rhythm'))+'</h3>'+
  (goal?'<div data-insight-goal>'+insightBar(mins/goal*100,goalText)+'<p class="caption">'+esc(goalText)+'</p></div>':'')+
  '<p data-insight-streak>'+esc(st.current?uiCopy('已連續 '+st.current+' 天有活動','Active '+st.current+' days in a row'):uiCopy('今天還沒有活動紀錄','No activity logged today yet'))+(st.best>1?' · '+esc(uiCopy('最長 '+st.best+' 天','best '+st.best+' days')):'')+'</p>'+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightActivityWeeks">'+esc(uiCopy('近 4 週','Last 4 weeks'))+'</button><button type="button" class="button outline" data-action="insightActivityHours">'+esc(uiCopy('活動時段','Time of day'))+'</button><button type="button" class="button outline" data-action="insightGoal">'+esc(goal?uiCopy('調整每週目標','Edit weekly goal'):uiCopy('設定每週目標','Set weekly goal'))+'</button></div></div>';
}
function insightGoalSheet(){
 const g=insightPrefs().weekly_goal_min;
 return modal(uiCopy('每週活動目標','Weekly activity goal'),'<form data-form="insightGoal"><p class="caption">'+esc(uiCopy('依最近 7 天的散步與玩耍分鐘數顯示進度。目標由你決定，只存在這台裝置；填 0 可取消。','Progress uses walk and play minutes from the last 7 days. You choose the goal; it is saved on this device only. Enter 0 to remove it.'))+'</p>'+
  field(uiCopy('每週目標（分鐘）','Weekly goal (minutes)'),'weekly_goal','number','min="0" max="5000" step="1" inputmode="numeric" enterkeyhint="done" required value="'+(g||'')+'"')+
  '<div class="batch-chips insight-goal-presets">'+[60,150,210,300].map(n=>'<button type="button" class="mini-button" data-insight-goal-preset="'+n+'">'+n+' '+esc(uiCopy('分','min'))+'</button>').join('')+'</div>'+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存目標','Save goal'))+'</button></form>');
}
function insightActivityWeeks(){
 const today=localDate(),ss=insightSessions(),weeks=[0,1,2,3].map(i=>{const end=addDays(today,-7*i),start=addDays(end,-6),rows=ss.filter(x=>x.day>=start&&x.day<=end);return {start,end,count:rows.length,min:insightMinutes(rows.reduce((s,x)=>s+Number(x.duration_seconds||0),0))}});
 const max=Math.max(...weeks.map(w=>w.min),1),goal=insightPrefs().weekly_goal_min;
 return modal(uiCopy('近 4 週活動','Last 4 weeks'),'<ol class="insight-bars" data-insight-weeks>'+weeks.map((w,i)=>'<li><span class="insight-bar-label">'+esc(i?uiCopy(i+' 週前',i+'w ago'):uiCopy('最近 7 天','Last 7 days'))+'<small>'+esc(w.start.slice(5)+'–'+w.end.slice(5))+'</small></span>'+insightBar(w.min/max*100,w.min+' '+uiCopy('分','min'))+'<span class="insight-bar-value">'+esc(uiCopy(w.min+' 分・'+w.count+' 次',w.min+' min · '+w.count))+(goal&&w.min>=goal?' ✅':'')+'</span></li>').join('')+'</ol>'+(goal?'<p class="caption">'+esc(uiCopy('✅ 代表達成每週 '+goal+' 分目標','✅ means the '+goal+'-minute weekly goal was met'))+'</p>':''));
}
function insightActivityHours(){
 const from=addDays(localDate(),-89),ss=insightSessions().filter(x=>x.day>=from),slots=[['🌅','清晨 5–9 點','Early 5–9',h=>h>=5&&h<9],['☀️','白天 9–17 點','Daytime 9–17',h=>h>=9&&h<17],['🌇','傍晚 17–21 點','Evening 17–21',h=>h>=17&&h<21],['🌙','夜間 21–5 點','Night 21–5',h=>h>=21||h<5]];
 const counts=slots.map(s=>ss.filter(x=>s[3](x.hour)).length),max=Math.max(...counts,1);
 return modal(uiCopy('活動時段（近 90 天）','Time of day (last 90 days)'),ss.length?'<ol class="insight-bars" data-insight-hours>'+slots.map((s,i)=>'<li><span class="insight-bar-label">'+s[0]+' '+esc(uiCopy(s[1],s[2]))+'</span>'+insightBar(counts[i]/max*100,counts[i]+'')+'<span class="insight-bar-value">'+esc(uiCopy(counts[i]+' 次',counts[i]+' times'))+'</span></li>').join('')+'</ol><p class="caption">'+esc(uiCopy('依開始時間計算，共 '+ss.length+' 次。','By start time; '+ss.length+' sessions.'))+'</p>':empty(esc(uiCopy('近 90 天還沒有活動紀錄','No activity in the last 90 days'))));
}

/* 13. Record overview for the current pet (home tab). */
function insightOverview(){
 const p=currentPet();if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 const tables=[['health_records','🩺','健康紀錄','Health records'],['medications','💊','用藥','Medications'],['diary_entries','📔','日記','Diary entries'],['fund_transactions','💰','基金收支','Fund entries'],['walk_sessions','🌳','活動','Activities']];
 const counts=tables.map(([t,e,zh,en])=>[e,uiCopy(zh,en),Array.isArray(meta.state[t])?meta.state[t].filter(r=>r.pet_id===p.id).length:0]);
 const dates=[...owned('health_records').map(r=>r.occurred_on),...(meta.state.diary_entries||[]).filter(r=>r.pet_id===p.id).map(r=>r.occurred_on),...owned('fund_transactions').map(r=>r.occurred_on),...insightSessions().map(x=>x.day)].map(String).filter(validDate).sort();
 const together=p.joined_on&&validDate(p.joined_on)?dayNumber(isMemorialPet(p)?p.profile_details.stopped_on:localDate())-dayNumber(p.joined_on)+1:0;
 return modal(uiCopy(p.name+' 的紀錄總覽',p.name+' — record overview'),'<div data-insight-overview>'+counts.map(([e,l,n])=>row(e,l,uiCopy(n+' 筆',n+' entries'))).join('')+
  '<p class="caption">'+esc(dates.length?uiCopy('第一筆紀錄 '+dates[0]+'，最近一筆 '+dates.at(-1)+'。','First record '+dates[0]+', latest '+dates.at(-1)+'.'):uiCopy('還沒有任何紀錄。','No records yet.'))+(together>0?' '+esc(uiCopy('一起生活第 '+together+' 天。','Day '+together+' together.')):'')+'</p></div>');
}
function insightHomeButton(){return '<button type="button" class="button outline wide" data-action="insightOverview" data-insight-panel="home">📋 '+esc(uiCopy('紀錄總覽','Record overview'))+'</button>'}

/* 14–16. Field shortcuts inside sheets: today/yesterday chips, amount chips, live character counts. */
/* In-form shortcuts are role=button spans, not <button>: forms keep exactly their own buttons (submit
   detection, draft checks and existing "form X button" selectors stay unchanged). Enter/Space activate them. */
function insightChip(text,label,key,value){const b=document.createElement('span');b.className='mini-button insight-chip';b.setAttribute('role','button');b.tabIndex=0;b.dataset[key]=value;b.textContent=text;if(label)b.setAttribute('aria-label',label);return b}
document.addEventListener('keydown',event=>{const t=event.target;if(t?.classList?.contains('insight-chip')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
function insightEnhanceSheet(sheet){
 if(!sheet||sheet.dataset.insightEnhanced)return;sheet.dataset.insightEnhanced='1';
 for(const input of sheet.querySelectorAll('input[type=date]')){
  if(!INSIGHT_DATE_FIELDS.has(input.name)||input.disabled||input.readOnly||input.nextElementSibling?.matches?.('[data-insight-dates]'))continue;
  const box=document.createElement('div');box.className='insight-chips';box.dataset.insightDates='';
  for(const [offset,zh,en] of [[0,'今天','Today'],[-1,'昨天','Yesterday']]){
   const value=addDays(localDate(),offset);if(input.min&&value<input.min||input.max&&value>input.max)continue;
   box.append(insightChip(uiCopy(zh,en),uiCopy('日期設為'+zh,'Set date to '+en.toLowerCase()),'insightDate',String(offset)));
  }
  if(box.children.length)input.after(box);
 }
 // Amount chips moved to batch 15 (b15Quick): ±100/300/500/800/1000 plus the owner's own quick amounts, on every money field.
 for(const area of sheet.querySelectorAll('textarea[maxlength]')){
  if(area.readOnly||area.nextElementSibling?.matches?.('[data-insight-count]'))continue;
  const max=Number(area.getAttribute('maxlength'));if(!(max>0))continue;
  const out=document.createElement('small');out.className='insight-count';out.dataset.insightCount='';out.setAttribute('aria-hidden','true');area.after(out);insightCount(area);
 }
 // Field polish: numeric fields the app turns into text inputs get a length cap (validation still decides),
 // and the lost-poster phone (the owner's own number) can be filled from the device contact card.
 for(const input of sheet.querySelectorAll('input[data-numeric-input="1"]:not([maxlength])'))input.maxLength=12;
 const phone=sheet.querySelector('form[data-form=lostPoster] input[name=lost_phone]');if(phone&&!phone.autocomplete)phone.autocomplete='tel';
 const edit=sheet.querySelector('form[data-form=healthEdit] input[name=recordId]');
 if(edit&&!sheet.querySelector('[data-action=insightHealthCopy]')){const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.action='insightHealthCopy';b.dataset.id=edit.value;b.textContent=uiCopy('📋 以這筆為範本新增','📋 New record from this one');sheet.querySelector('form[data-form=healthEdit]').after(b)}
 const expense=sheet.querySelector('form[data-form=fund] input[name=kind][value=expense]');
 if(expense&&insightExpenses().length&&!sheet.querySelector('[data-insight-fill-last]')){const b=insightChip(uiCopy('↺ 帶入上一筆支出','↺ Fill from last expense'),'','insightFillLast','');b.className='mini-link insight-fill-last';expense.form.prepend(b)}
}
function insightCount(area){const out=area.nextElementSibling;if(!out?.matches?.('[data-insight-count]'))return;const max=Number(area.getAttribute('maxlength')),n=area.value.length;out.textContent=n+' / '+max;out.classList.toggle('near',n>=max*0.9)}
document.addEventListener('input',event=>{const t=event.target;if(t?.matches?.('textarea[maxlength]'))insightCount(t)});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-insight-date],[data-insight-amount],[data-insight-goal-preset],[data-insight-fill-last]');if(!t)return;
 if(t.dataset.insightFillLast!==undefined){const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];if(last)insightFillExpense(last);return}
 const form=t.closest('form');if(!form)return;let input;
 if(t.dataset.insightDate!==undefined){input=t.parentElement.previousElementSibling;if(!input?.matches('input[type=date]'))return;input.value=addDays(localDate(),Number(t.dataset.insightDate))}
 else if(t.dataset.insightAmount!==undefined){input=form.elements[t.closest('[data-quick-for]')?.dataset.quickFor||'amount'];if(!input)return;const n=Number(t.dataset.insightAmount),cur=Number(b12Digits(input.value))||0,next=Math.round((cur+n)*100)/100;input.value=n&&next>0?String(Math.min(Number(input.max)||999999999,next)):''}
 else{input=form.elements.weekly_goal;if(!input)return;input.value=t.dataset.insightGoalPreset}
 input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
function insightStyles(){
 if(document.getElementById('insight-styles'))return;const s=document.createElement('style');s.id='insight-styles';
 s.textContent='.insight-panel{margin-top:12px}.insight-title{margin:0 0 8px;font-size:1rem}.insight-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.insight-actions .button{flex:1 1 140px;min-height:44px}'+
  '.insight-since{list-style:none;padding:0;margin:0;display:grid;gap:6px}.insight-since small{opacity:.7}.insight-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}.insight-chip{display:inline-flex;align-items:center;justify-content:center;min-height:36px;min-width:44px;cursor:pointer;user-select:none}.insight-chip:focus-visible{outline:3px solid #416b54;outline-offset:2px}.insight-fill-last{min-height:32px;margin-bottom:6px}'+
  '.insight-count{display:block;text-align:right;font-size:.8rem;opacity:.7;margin-top:2px}.insight-count.near{opacity:1;font-weight:700;color:#9a503f}'+
  '.insight-bars{list-style:none;padding:0;margin:8px 0;display:grid;gap:8px}.insight-bars li{display:grid;grid-template-columns:minmax(4.5em,auto) 1fr auto;gap:8px;align-items:center}.insight-bars .progress{margin:0}.insight-bar-label small{display:block;opacity:.65;font-size:.75rem}.insight-bar-value{font-variant-numeric:tabular-nums;font-size:.85rem;white-space:nowrap}'+
  '[data-insight-budget][data-over] .progress span{background:#b4412f}.insight-kinds{flex-wrap:wrap}';
 document.head.append(s);
}
/* Hooks: decorate after each render and after each sheet opens; route the new actions and forms. */
function insightDecorate(){
 const screen=$('screen'),p=currentPet();if(!screen||!p)return;
 const head=screen.querySelector('.heading');if(!head||screen.querySelector('[data-insight-panel]'))return;
 const html=meta.tab==='fund'?insightFundPanel():meta.tab==='health'?insightHealthPanel():meta.tab==='walk'?insightWalkPanel():meta.tab==='home'?insightHomeButton():'';
 if(html)head.insertAdjacentHTML('afterend',html);
}
const insightBaseRender=render,insightBaseAction=handleAction,insightBaseSubmit=handleSubmit;
const INSIGHT_ACTIONS={insightFundYear:insightFundYear,insightFundTop:insightFundTop,insightBudget:insightBudgetSheet,insightRepeatExpense:insightRepeatExpense,insightHealthKind:insightHealthKind,insightWeight:insightWeight,insightHealthCopy:insightHealthCopy,insightGoal:insightGoalSheet,insightActivityWeeks:insightActivityWeeks,insightActivityHours:insightActivityHours,insightOverview:insightOverview};
/* An insight decoration failure must never break the page; rethrow outside so it still shows in dev tools/tests (no console call: see tests/audit_frontend_privacy.cjs). */
function insightReport(e){setTimeout(()=>{throw e},0)}
render=function(...args){const r=insightBaseRender.apply(this,args);try{insightStyles();insightDecorate()}catch(e){insightReport(e)}return r};
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(INSIGHT_ACTIONS,action)){const r=await INSIGHT_ACTIONS[action](id);insightEnhanceSheet(document.querySelector('.modal'));return r}
 const r=await insightBaseAction(action,id,...rest);try{insightEnhanceSheet(document.querySelector('.modal'))}catch(e){insightReport(e)}return r;
};
handleSubmit=async function(form,submitter){
 const type=form.dataset.form;
 if(type==='insightBudget'){const v=String(form.elements.budget.value).trim();if(!/^\d{1,7}$/.test(v))throw Error(uiCopy('預算請填 0 到 9,999,999 的整數','Enter a whole number from 0 to 9,999,999'));saveInsightPrefs({budget_minor:Number(v)*100});close();render();toast(Number(v)?uiCopy('已設定每月預算 '+formatMoney(Number(v)*100),'Monthly budget set to '+formatMoney(Number(v)*100)):uiCopy('已取消每月預算','Monthly budget removed'),'success');return}
 if(type==='insightGoal'){const v=String(form.elements.weekly_goal.value).trim();if(!/^\d{1,4}$/.test(v)||Number(v)>5000)throw Error(uiCopy('目標請填 0 到 5000 分鐘的整數','Enter a whole number of minutes from 0 to 5000'));saveInsightPrefs({weekly_goal_min:Number(v)});close();render();toast(Number(v)?uiCopy('已設定每週目標 '+v+' 分','Weekly goal set to '+v+' min'):uiCopy('已取消每週目標','Weekly goal removed'),'success');return}
 return insightBaseSubmit(form,submitter);
};

/* ======================= Claude batch 11 (2026-11-05) =======================
   ① savings-goal celebration ② tidy vet-prep and handoff cards ③ home order + open-app prompt ④ pet voice clips.
   Same rules as above: wraps existing functions, no existing line changed, device-only preferences under "pawdays-". */
function b11Scope(){return JSON.stringify([meta.mode,meta.user?.id||'guest'])}
function b11Read(key,fallback){try{const v=JSON.parse(localStorage.getItem(key)||'null');return v??fallback}catch{return fallback}}
function b11Write(key,value){try{if(value==null)localStorage.removeItem(key);else localStorage.setItem(key,JSON.stringify(value))}catch{throw Error(uiCopy('這台裝置無法保存設定（瀏覽器儲存空間不可用）','This device could not save the setting'))}}
function b11Stamp(iso){const d=new Date(iso);return d.getFullYear()+'/'+(d.getMonth()+1)+'/'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function b11Md(date){const [y,m,d]=String(date).split('-').map(Number);return (y===Number(localDate().slice(0,4))?'':y+'/')+m+'/'+d}

/* ① Savings goal reached: congratulate, record date+time (device), offer a new goal or a diary note. */
function goalKey(p=currentPet()){return 'pawdays-fund-goals:'+JSON.stringify([meta.mode,meta.user?.id||'guest',p?.id||''])}
function goalHistory(p=currentPet()){const v=b11Read(goalKey(p),[]);return Array.isArray(v)?v.filter(x=>Number.isSafeInteger(x?.goal_minor)&&x.goal_minor>0&&Number.isFinite(Date.parse(x?.achieved_at))):[]}
function goalSnapshot(){const p=currentPet();return p?{pet:p.id,goal:Number(p.fund_target_minor||0),balance:moneyBalance()}:null}
function goalCheck(before){
 const p=currentPet(),now=goalSnapshot();if(!p||!now||!before||before.pet!==now.pet||!(now.goal>0)||now.balance<now.goal)return false;
 if(before.goal===now.goal&&before.balance>=before.goal)return false;
 const list=goalHistory(p);if(list.some(x=>x.goal_minor===now.goal))return false;
 const entry={goal_minor:now.goal,balance_minor:now.balance,achieved_at:new Date().toISOString()};
 try{b11Write(goalKey(p),[...list,entry].slice(-50))}catch{}
 goalCelebrate(p,entry);return true;
}
function goalCelebrate(p,e){
 modal(uiCopy('🎉 恭喜達成儲蓄目標！','🎉 Savings goal reached!'),'<div data-goal-celebrate><p class="goal-big">'+esc(uiCopy(p.name+' 的醫療預備金已存到 '+formatMoney(e.balance_minor),p.name+'\'s fund reached '+formatMoney(e.balance_minor)))+'</p>'+
  '<p>'+esc(uiCopy('目標 '+formatMoney(e.goal_minor)+' 已達成','Goal of '+formatMoney(e.goal_minor)+' reached'))+'</p><p class="caption" data-goal-time>'+esc(uiCopy('達成時間：','Reached: ')+b11Stamp(e.achieved_at))+'</p>'+
  '<p>'+esc(uiCopy('要設定新的儲蓄目標嗎？','Set a new savings goal?'))+'</p>'+
  '<button type="button" class="button wide" data-action="fundGoal">'+esc(uiCopy('設定新的儲蓄目標','Set a new goal'))+'</button>'+
  '<button type="button" class="button outline wide" data-action="goalDiary" data-id="'+esc(e.achieved_at)+'">'+esc(uiCopy('📔 寫進日記留念','📔 Save to diary'))+'</button>'+
  '<button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('先不用','Not now'))+'</button>'+
  '<p class="smallprint">'+esc(uiCopy('達成紀錄保存在這台裝置；寫進日記才會跟著帳號同步與備份。','The record is kept on this device; saving to the diary syncs and backs it up with your account.'))+'</p></div>');
}
async function goalDiary(at){
 const p=currentPet(),e=goalHistory(p).find(x=>x.achieved_at===at);if(!p||!e)throw Error(uiCopy('找不到這次達成紀錄','Achievement not found'));
 const note=uiCopy('🎉 基金達成儲蓄目標 '+formatMoney(e.goal_minor)+'（'+b11Stamp(e.achieved_at)+'，當時餘額 '+formatMoney(e.balance_minor)+'）','🎉 Fund goal of '+formatMoney(e.goal_minor)+' reached ('+b11Stamp(e.achieved_at)+', balance '+formatMoney(e.balance_minor)+')');
 const row={pet_id:p.id,occurred_on:localDate(new Date(e.achieved_at)),mood:'happy',note};if(meta.user?.id)row.owner_id=meta.user.id;
 const saved=await write('diary_entries',row);if(!saved)return;await afterWrite(uiCopy('已寫進日記','Saved to diary'));
}
function goalHistoryLine(){
 const list=goalHistory();if(!list.length)return '';
 return '<details class="goal-history" data-goal-history><summary>🏆 '+esc(uiCopy('達成紀錄 '+list.length+' 次','Goals reached: '+list.length))+'</summary><ul class="insight-since">'+list.slice().reverse().slice(0,10).map(x=>'<li>'+esc(formatMoney(x.goal_minor))+' · <small>'+esc(b11Stamp(x.achieved_at))+'</small></li>').join('')+'</ul></details>';
}

/* ② Tidy vet-prep and handoff text. Works on the app's own output section by section, so every 【】 header and
   every fact other features add (observations, photos, activity, adherence) stays; only the noisy parts change:
   this year's dates lose the year, health rows name the usual clinic once and skip weight-only rows (weight has
   its own section), the weight section is one latest/change line, an empty activity section is one line, and the
   handoff card fills clinic phone, backup contact and chip from the pet's emergency info.
   Only the Chinese text is changed; other languages keep the original output. */
function tidySections(text){const out=[];let cur={head:'',body:[]};String(text).split('\n').forEach(l=>{if(/^【.+】$/.test(l)){out.push(cur);cur={head:l,body:[]}}else cur.body.push(l)});out.push(cur);return out.filter(s=>s.head||s.body.length)}
function tidyJoin(secs){return secs.map(s=>(s.head?[s.head,...s.body]:s.body).join('\n')).join('\n')}
function tidySet(s,lines){s.body=[...lines,...(s.body.at(-1)===''?['']:[])]}
function tidyYear(text){const y=String(new Date().getFullYear());return text.replace(new RegExp('\\b'+y+'-(\\d\\d)-(\\d\\d)\\b','g'),(m,a,b)=>Number(a)+'/'+Number(b))}
function tidyChip(secs){const p=currentPet(),chip=p?.profile_details?.emergency?.chip;const first=secs.find(s=>s.head);if(!first||!chip||secs.some(s=>s.body.some(l=>l.startsWith('晶片號碼：'))))return;const i=first.body.findIndex(l=>l.startsWith('毛孩：'));first.body.splice(i+1,0,'晶片號碼：'+chip)}
function tidyVetText(text,from,to){
 const p=currentPet(),secs=tidySections(text);tidyChip(secs);
 secs.forEach(s=>{
  if(s.head==='【體重】'){const ws=owned('health_records').filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on)));if(!ws.length)return;
   const last=ws.at(-1),first=ws.length>1?ws[Math.max(0,ws.length-5)]:null,d=first?Number(last.weight_kg)-Number(first.weight_kg):0;
   tidySet(s,['最新 '+Number(last.weight_kg)+' kg（'+b11Md(last.occurred_on)+'）'+(first?'｜比 '+b11Md(first.occurred_on)+' '+(d>0?'+':d<0?'−':'±')+Math.abs(d).toFixed(2)+' kg':''),...(ws.length>2?['近期：'+ws.slice(-5).map(h=>b11Md(h.occurred_on)+' '+Number(h.weight_kg)).join('・')]:[])])}
  else if(s.head==='【活動統計】'){if(s.body.some(l=>l.includes('這段期間尚無活動紀錄')))tidySet(s,['未記錄（沒有紀錄不代表沒有活動）']);else s.body=s.body.filter(l=>!/^\d{4}-\d\d-\d\d ～ /.test(l)&&!l.startsWith('依活動開始'))}
  else if(/^【(最近健康紀錄|健康紀錄（)/.test(s.head)){
   const all=owned('health_records').filter(h=>(!from||h.occurred_on>=from)&&(!to||h.occurred_on<=to)).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));if(!all.length)return;
   const rows=all.filter(h=>!(h.kind==='weight'&&!String(h.note||'').trim())),shown=from||to?rows:rows.slice(0,5);
   const count=new Map();shown.forEach(h=>h.clinic_name&&count.set(h.clinic_name,(count.get(h.clinic_name)||0)+1));const main=[...count].sort((a,b)=>b[1]-a[1])[0]?.[0]||'';
   const L=[];if(main)L.push('醫院：'+main);if(!rows.length)L.push('只有體重紀錄（見上方體重）');
   shown.forEach(h=>L.push('• '+b11Md(h.occurred_on)+'｜'+(labelKind[h.kind]||'其他')+'｜'+(String(h.note||'').replace(/\s*\n\s*/g,'；').trim()||'（未填內容）')+(Number(h.weight_kg)>0?'｜'+Number(h.weight_kg)+' kg':'')+(h.clinic_name&&h.clinic_name!==main?'（'+h.clinic_name+'）':'')));
   if(shown.length<rows.length)L.push('另有 '+(rows.length-shown.length)+' 筆較早的紀錄，可用上方日期篩選');
   tidySet(s,L)}
 });
 return tidyYear(tidyJoin(secs));
}
function tidyHandoffText(text){
 const p=currentPet(),e=p.profile_details?.emergency||{},clinic=latestClinic(p),secs=tidySections(text);tidyChip(secs);
 secs.forEach(s=>{
  if(s.head==='【獸醫診所】'){const name=clinic?.clinic_name||e.clinic||'',phone=clinic?.clinic_phone||e.clinic_phone||'';if(name||phone)s.body[0]=[name,phone].filter(Boolean).join(' ')}
  else if(s.head==='【緊急聯絡人】'){const who=[e.contact_name,e.contact_phone].filter(Boolean).join(' ');if(who)s.body=s.body.map(l=>l==='• 備用聯絡人：'?l+who:l)}
 });
 return tidyYear(tidyJoin(secs));
}
function tidyGlance(kind){
 const p=currentPet(),meds=owned('medications').filter(m=>m.active),ws=owned('health_records').filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))),lastVisit=owned('health_records').filter(h=>h.kind==='visit').map(h=>h.occurred_on).sort().at(-1),e=p.profile_details?.emergency||{};
 const cell=(icon,label,value)=>'<div class="glance-cell"><span>'+icon+' '+esc(label)+'</span><strong>'+esc(value)+'</strong></div>';
 const cells=kind==='vet'?[cell('🩺','上次就醫',lastVisit?b11Md(lastVisit)+'・'+insightDaysAgo(lastVisit):'無紀錄'),cell('💊','使用中用藥',meds.length+' 項'),cell('⚖️','最新體重',ws.length?Number(ws.at(-1).weight_kg)+' kg':'無紀錄'),cell('⚠️','過敏',p.allergies?'有，見內容':'未填')]
  :[cell('💊','使用中用藥',meds.length+' 項'),cell('🏥','醫院電話',e.clinic_phone||latestClinic(p)?.clinic_phone||'未填'),cell('📞','緊急聯絡人',e.contact_name||e.contact_phone?[e.contact_name,e.contact_phone].filter(Boolean).join(' '):'未填'),cell('⚠️','過敏',p.allergies?'有，見內容':'未填')];
 return '<div class="glance" data-glance="'+kind+'" aria-label="重點一覽">'+cells.join('')+'</div>';
}
function tidyApply(kind,from,to){
 const sheet=document.querySelector('.modal'),box=sheet?.querySelector('#care-handoff-text');if(!box||currentLocale()!=='zh-TW'||!currentPet())return;
 const text=kind==='vet'?tidyVetText(box.value,from,to):tidyHandoffText(box.value);
 sheet.querySelector('.share-options')?.remove();const tools=sheet.querySelector('[data-action=prepareCareDocument]')?.parentElement;if(tools&&tools.querySelector('[data-care-document]'))tools.remove();
 sheet.querySelector('.share-savebar')?.classList.remove('share-savebar');sheet.querySelector('[data-glance]')?.remove();
 box.value=text;box.rows=Math.min(24,Math.max(12,text.split('\n').length));enhanceShareSheet(sheet);
 box.closest('.modal').querySelector('.share-options')?.insertAdjacentHTML('beforebegin',tidyGlance(kind));
 sheet._initial=modalDraftSnapshot(sheet);
}

/* ③ Home: user order of the four home blocks + optional open-app prompt (start walk/play, due meds/routines). */
const HOME_BLOCKS=[['summary','今天的摘要','Today'],['routines','例行照護','Care routines'],['observations','日常觀察','Daily observations'],['quick','快速記錄','Quick entry']];
function homeLayoutKey(){return 'pawdays-home-layout:'+b11Scope()}
function homeLayout(){const v=b11Read(homeLayoutKey(),{}),keys=HOME_BLOCKS.map(b=>b[0]),order=Array.isArray(v.order)&&v.order.length===keys.length&&keys.every(k=>v.order.includes(k))?v.order:keys;
 const launch=v.launch&&typeof v.launch==='object'?v.launch:{};return {order,launch:{walk:launch.walk===true,play:launch.play===true,meds:launch.meds===true,routines:launch.routines===true}}}
const b11BaseHome=home;
home=function(...args){
 const html=b11BaseHome.apply(this,args),p=currentPet();if(!p||isMemorialPet(p))return html;
 const order=homeLayout().order;if(order.join()===HOME_BLOCKS.map(b=>b[0]).join())return html;
 try{
  const visit=upcomingVisits()[0],parts={summary:section('今天的摘要')+todayTaskOverview()+(visit?visitCard(visit):''),routines:routineToday(),observations:observationToday(),quick:homeGroupStrip()+section('快速記錄')+homeRecordShortcuts()};
  const joined=HOME_BLOCKS.map(b=>parts[b[0]]).join(''),at=html.indexOf(joined);if(at<0){meta.homeOrderUnavailable=true;return html}
  return html.slice(0,at)+order.map(k=>parts[k]).join('')+html.slice(at+joined.length);
 }catch(e){insightReport(e);return html}
};
function homeLayoutSheet(){
 const l=homeLayout(),names=Object.fromEntries(HOME_BLOCKS.map(([k,zh,en])=>[k,uiCopy(zh,en)]));
 const list='<ol class="home-order" data-home-order>'+l.order.map((k,i)=>'<li data-block="'+k+'"><span>'+esc(names[k])+'</span><span class="home-order-btns"><button type="button" class="mini-button" data-action="homeOrderMove" data-id="'+k+'|up"'+(i?'':' disabled')+' aria-label="'+esc(uiCopy(names[k]+'往上移',names[k]+' up'))+'">↑</button><button type="button" class="mini-button" data-action="homeOrderMove" data-id="'+k+'|down"'+(i<l.order.length-1?'':' disabled')+' aria-label="'+esc(uiCopy(names[k]+'往下移',names[k]+' down'))+'">↓</button></span></li>').join('')+'</ol>';
 const opt=(k,zh,en)=>'<label class="check-row"><input type="checkbox" name="'+k+'"'+(l.launch[k]?' checked':'')+'> '+esc(uiCopy(zh,en))+'</label>';
 return modal(uiCopy('首頁排序與開啟提示','Home order & open-app prompt'),'<h4>'+esc(uiCopy('首頁區塊順序','Home block order'))+'</h4>'+list+(meta.homeOrderUnavailable?'<p class="card-note">'+esc(uiCopy('目前版本的首頁無法套用排序，已保持原順序。','This home layout cannot be reordered right now; the default order is kept.'))+'</p>':'')+
  '<button type="button" class="button secondary wide" data-action="homeOrderReset">'+esc(uiCopy('恢復預設順序','Reset order'))+'</button>'+
  '<form data-form="homeLaunch"><h4>'+esc(uiCopy('打開 App 時先問我','When I open the app, ask me about'))+'</h4>'+opt('walk','開始散步','Starting a walk')+opt('play','開始玩耍','Starting play time')+opt('meds','今天還沒吃的藥','Medicine still due today')+opt('routines','今天到期的例行照護（洗澡、驅蟲等）','Care routines due today (bath, deworming…)')+
  '<p class="caption">'+esc(uiCopy('每次打開 App 只問一次，只有在有事可做時才出現；設定只存在這台裝置。','Asked once per app open and only when there is something to do. Saved on this device.'))+'</p><button class="button wide" type="submit">'+esc(uiCopy('儲存開啟提示','Save prompt'))+'</button></form>');
}
function homeOrderMove(spec){
 const [k,dir]=String(spec||'').split('|'),l=homeLayout(),i=l.order.indexOf(k),j=dir==='up'?i-1:i+1;if(i<0||j<0||j>=l.order.length)return;
 const order=l.order.slice();[order[i],order[j]]=[order[j],order[i]];b11Write(homeLayoutKey(),{...l,order});render();homeLayoutSheet();
 document.querySelector('.modal [data-home-order] li[data-block="'+k+'"] [data-id="'+k+'|'+dir+'"]:not([disabled])')?.focus();
}
function launchItems(){
 const p=currentPet(),l=homeLayout().launch;if(!p||isMemorialPet(p))return [];
 const items=[],running=meta.activeWalk||meta.walkSeconds>0||meta.walkSaveAttempt;
 if(!running&&l.walk)items.push({kind:'start',type:'walk',html:'<button type="button" class="button wide" data-action="launchStart" data-id="walk">🌳 '+esc(uiCopy('開始散步','Start a walk'))+'</button>'});
 if(!running&&l.play&&v25Ready())items.push({kind:'start',type:'play',html:'<button type="button" class="button outline wide" data-action="launchStart" data-id="play">🧶 '+esc(uiCopy('開始玩耍','Start play time'))+'</button>'});
 let tasks=[];try{tasks=todayTasks()}catch{}
 const due=t=>t.state==='pending'||t.state==='overdue';
 if(l.meds)for(const t of tasks.filter(t=>t.id.startsWith('med:')&&due(t)))items.push({kind:'task',html:'<li>💊 '+esc(t.label)+' · '+esc(t.detail)+(t.state==='overdue'?' · <strong>'+esc(uiCopy('已過時間','overdue'))+'</strong>':'')+'</li>'});
 if(l.routines)for(const t of tasks.filter(t=>t.id.startsWith('routine:')&&due(t)))items.push({kind:'task',html:'<li>🛁 '+esc(t.label)+' · '+esc(t.detail)+'</li>'});
 return items;
}
function launchPrompt(){
 const p=currentPet(),items=launchItems();if(!items.length||meta.modal)return false;
 const tasks=items.filter(i=>i.kind==='task'),starts=items.filter(i=>i.kind==='start');
 modal(uiCopy('嗨，'+p.name+' 在等你','Hi, '+p.name+' is waiting'),'<div data-launch-prompt>'+(tasks.length?'<h4>'+esc(uiCopy('今天還沒完成','Still to do today'))+'</h4><ul class="launch-tasks">'+tasks.map(i=>i.html).join('')+'</ul><button type="button" class="button wide" data-action="todayTasks">'+esc(uiCopy('打開今日待辦','Open today\'s tasks'))+'</button>':'')+starts.map(i=>i.html).join('')+'<button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('稍後再說','Later'))+'</button><p class="smallprint">'+esc(uiCopy('可在首頁「⇅ 首頁排序與開啟提示」關閉。','Turn this off in Home → Home order & open-app prompt.'))+'</p></div>');
 return true;
}
async function launchStart(type){
 if(!['walk','play'].includes(type))return;close();meta.tab='walk';render();
 if(v25Ready())await b11BaseAction('activityType',type);
 await b11BaseAction('walkToggle');
}

/* ④ Pet voice: record up to 10 s (or pick an audio file), trim, name, save as WAV in IndexedDB "pawdays-voice".
   Free plan keeps 1 clip per account on this device; the paid limit is only reserved (payments are not enabled).
   Optional: play the chosen clip when the app opens, before the home screen. */
const VOICE_DB='pawdays-voice',VOICE_MAX=10,VOICE_MIN=0.5,VOICE_PLANS={free:{limit:1},plus:{limit:10}};
function voicePlan(){return 'free'}/* No purchase flow exists (PD-22-06/07 undecided); never unlock without one. */
function voiceLimit(){return VOICE_PLANS[voicePlan()].limit}
function voicePrefsKey(){return 'pawdays-voice:'+b11Scope()}
function voicePrefs(){const v=b11Read(voicePrefsKey(),{});return {launch_id:typeof v.launch_id==='string'?v.launch_id:'',play_on_open:v.play_on_open===true}}
function voiceDb(){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return reject(Error(uiCopy('這個瀏覽器不支援本機儲存錄音','This browser cannot store recordings')));const r=indexedDB.open(VOICE_DB,1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains('clips'))r.result.createObjectStore('clips',{keyPath:'id'})};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
async function voiceTx(mode,work){const db=await voiceDb();try{return await new Promise((resolve,reject)=>{const tx=db.transaction('clips',mode),st=tx.objectStore('clips');let out;Promise.resolve(work(st)).then(v=>out=v,reject);tx.oncomplete=()=>resolve(out);tx.onerror=tx.onabort=()=>reject(tx.error||Error('IndexedDB'))})}finally{db.close()}}
function voiceReq(req){return new Promise((resolve,reject)=>{req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error)})}
async function voiceList(){const all=await voiceTx('readonly',st=>voiceReq(st.getAll()));return (all||[]).filter(c=>c.scope===b11Scope()).sort((a,b)=>String(a.created_at).localeCompare(String(b.created_at)))}
async function voiceMarkerSync(){
 /* "Delete all data on this device" removes every pawdays* localStorage key but only the IndexedDB stores it knows.
    A missing marker with clips present means the device data was wiped, so the clips go too. */
 let marker=null;try{marker=localStorage.getItem('pawdays-voice-present')}catch{return}
 if(marker||location.origin==='null')return;/* opaque pages (file/about:blank) cannot use IndexedDB; Chromium even reports a stray rejection */
 /* Never create the database just to look: only open it if it already exists. */
 try{const dbs=await indexedDB.databases?.();if(!dbs?.some(d=>d.name===VOICE_DB))return;const all=await voiceTx('readonly',st=>voiceReq(st.getAll()));if(all?.length)await voiceTx('readwrite',st=>voiceReq(st.clear()))}catch{}
}
function voiceMark(){try{localStorage.setItem('pawdays-voice-present','1')}catch{}}
function voiceCtx(){const C=window.AudioContext||window.webkitAudioContext;if(!C)throw Error(uiCopy('這個瀏覽器不支援剪輯錄音','This browser cannot edit audio'));meta.voiceCtx=meta.voiceCtx||new C();return meta.voiceCtx}
function voiceDecode(buf){const ctx=voiceCtx();return new Promise((resolve,reject)=>{const p=ctx.decodeAudioData(buf,resolve,()=>reject(Error(uiCopy('無法讀取這段聲音，請換一個檔案或重新錄','Could not read this audio; try another file or record again'))));p?.catch?.(()=>{})})}
function voiceWav(buffer,start,end,rate=22050){
 const sr=buffer.sampleRate,from=Math.max(0,Math.floor(start*sr)),to=Math.min(buffer.length,Math.floor(end*sr)),n=Math.max(1,Math.floor((to-from)*rate/sr)),ch=buffer.numberOfChannels,data=[...Array(ch)].map((_,i)=>buffer.getChannelData(i));
 const out=new DataView(new ArrayBuffer(44+n*2)),w=(o,s)=>[...s].forEach((c,i)=>out.setUint8(o+i,c.charCodeAt(0)));
 w(0,'RIFF');out.setUint32(4,36+n*2,true);w(8,'WAVE');w(12,'fmt ');out.setUint32(16,16,true);out.setUint16(20,1,true);out.setUint16(22,1,true);out.setUint32(24,rate,true);out.setUint32(28,rate*2,true);out.setUint16(32,2,true);out.setUint16(34,16,true);w(36,'data');out.setUint32(40,n*2,true);
 for(let i=0;i<n;i++){const pos=from+i*sr/rate,a=Math.floor(pos),f=pos-a;let v=0;for(const d of data){const x=d[Math.min(to-1,a)]||0,y=d[Math.min(to-1,a+1)]||0;v+=x+(y-x)*f}v/=ch;out.setInt16(44+i*2,Math.max(-1,Math.min(1,v))*32767,true)}
 return new Blob([out],{type:'audio/wav'});
}
function voiceStop(){const r=meta.voiceRec;if(!r)return;clearInterval(r.timer);clearTimeout(r.limit);try{if(r.recorder.state!=='inactive')r.recorder.stop()}catch{}r.stream.getTracks().forEach(t=>t.stop())}
async function voiceManage(){
 const sheetTitle=uiCopy('毛孩的聲音','Pet voice');let list=[];try{await voiceMarkerSync();list=await voiceList()}catch(e){return modal(sheetTitle,'<p class="card-note">'+esc(e.message||String(e))+'</p>')}
 const pr=voicePrefs(),limit=voiceLimit(),pets=Object.fromEntries(meta.state.pets.map(p=>[p.id,p.name]));
 const rows=list.map(c=>'<div class="entry voice-row" data-voice-id="'+esc(c.id)+'"><div class="entry-emoji">🎙</div><div class="entry-text"><strong>'+esc(c.name)+'</strong><small>'+esc((pets[c.pet_id]||'')+' · '+Number(c.duration).toFixed(1)+uiCopy(' 秒',' s'))+(pr.launch_id===c.id?' · '+esc(uiCopy('開場聲音','Opening sound')):'')+'</small></div><div class="voice-btns"><button type="button" class="mini-button" data-action="voicePlay" data-id="'+esc(c.id)+'" aria-label="'+esc(uiCopy('播放 '+c.name,'Play '+c.name))+'">▶</button><button type="button" class="mini-button" data-action="voiceEdit" data-id="'+esc(c.id)+'">'+esc(uiCopy('剪輯','Trim'))+'</button>'+(pr.launch_id===c.id?'':'<button type="button" class="mini-button" data-action="voiceLaunch" data-id="'+esc(c.id)+'">'+esc(uiCopy('設為開場','Use on open'))+'</button>')+'<button type="button" class="mini-button record-delete" data-action="voiceDelete" data-id="'+esc(c.id)+'">'+esc(uiCopy('刪除','Delete'))+'</button></div></div>').join('');
 return modal(sheetTitle,'<div data-voice-manage><p class="caption" data-voice-plan>'+esc(uiCopy('免費方案可保存 '+limit+' 段錄音（目前 '+list.length+' 段）。付費方案預計可保存 '+VOICE_PLANS.plus.limit+' 段，尚未開通，不會收費。','Free plan keeps '+limit+' clip ('+list.length+' saved). A paid plan is planned for '+VOICE_PLANS.plus.limit+' clips; it is not available and nothing is charged.'))+'</p>'+
  (rows||empty(esc(uiCopy('還沒有錄音。錄下牠的叫聲，打開 App 時就能先聽到。','No clips yet. Record a bark or meow to hear it when the app opens.'))))+
  (list.length<limit?'<button type="button" class="button wide" data-action="voiceRecord">🎙 '+esc(uiCopy('錄一段（最長 10 秒）','Record (up to 10 s)'))+'</button>':'<p class="card-note" data-voice-full>'+esc(uiCopy('已達免費上限。要換一段聲音，可以「剪輯」現有錄音，或先刪除再錄。','Free limit reached. Trim the existing clip, or delete it and record again.'))+'</p>')+
  (list.length?'<label class="check-row"><input type="checkbox" data-voice-open'+(pr.play_on_open?' checked':'')+'> '+esc(uiCopy('打開 App 時先播放開場聲音','Play the opening sound when the app opens'))+'</label>':'')+
  '<p class="smallprint">'+esc(uiCopy('錄音只存在這台裝置，不會上傳，也不在備份 ZIP 裡。','Clips stay on this device; they are not uploaded or included in the backup ZIP.'))+'</p></div>');
}
/* The trim form stays hidden until the clip is decoded (voiceTrimUi), also when editing: otherwise a trim made
   while a slow decoder (WebKit) is still working would be reset to the full length when decoding finishes. */
function voiceEditor(clip=null){
 const p=currentPet();if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 return modal(clip?uiCopy('剪輯錄音','Trim clip'):uiCopy('錄下毛孩的聲音','Record your pet'),'<div data-voice-editor>'+(clip?'':'<div data-voice-stage="record"><button type="button" class="button wide" data-action="voiceRecStart">🎙 '+esc(uiCopy('開始錄音','Start recording'))+'</button><p class="caption" data-voice-timer aria-live="polite">'+esc(uiCopy('最長 10 秒，會自動停止。','Up to 10 seconds; stops automatically.'))+'</p><label class="button secondary wide file-button">📁 '+esc(uiCopy('或從檔案選取','Or pick an audio file'))+'<input type="file" accept="audio/*" data-voice-file></label></div>')+
  '<form data-form="voiceSave" data-voice-stage="trim" hidden><input type="hidden" name="clip_id" value="'+esc(clip?.id||'')+'"><p data-voice-length class="caption"></p>'+
  '<label class="field" for="voice-start">'+esc(uiCopy('從第幾秒開始','Start (s)'))+' <output data-voice-start-out>0.0</output></label><input class="input" id="voice-start" name="start" type="range" min="0" max="10" step="0.1" value="0">'+
  '<label class="field" for="voice-end">'+esc(uiCopy('到第幾秒結束','End (s)'))+' <output data-voice-end-out>0.0</output></label><input class="input" id="voice-end" name="end" type="range" min="0" max="10" step="0.1" value="0">'+
  '<p class="caption" data-voice-cut></p><button type="button" class="button outline wide" data-action="voicePreview">▶ '+esc(uiCopy('試聽剪輯後','Preview trim'))+'</button>'+
  field(uiCopy('名稱','Name'),'voice_name','text','maxlength="20" required value="'+esc(clip?.name||uiCopy(p.name+'的聲音',p.name+'\'s voice'))+'"')+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存錄音','Save clip'))+'</button></form></div>');
}
function voiceTrimUi(buffer){
 const sheet=document.querySelector('.modal [data-voice-editor]');if(!sheet)return;const form=sheet.querySelector('form[data-form=voiceSave]'),dur=Math.round(buffer.duration*10)/10;/* round: Safari resamples, so a 3 s file can decode as 2.9999 s */
 sheet._buffer=buffer;sheet.querySelector('[data-voice-stage=record]')?.setAttribute('hidden','');form.hidden=false;
 for(const n of ['start','end']){form.elements[n].max=String(dur)}form.elements.start.value='0';form.elements.end.value=String(Math.min(dur,VOICE_MAX));
 form.querySelector('[data-voice-length]').textContent=uiCopy('原始長度 '+dur.toFixed(1)+' 秒；剪輯後最長 10 秒。','Original '+dur.toFixed(1)+' s; up to 10 s after trimming.');voiceTrimSync(form);
}
function voiceTrimSync(form,changed){
 let s=Number(form.elements.start.value),e=Number(form.elements.end.value);const max=Number(form.elements.end.max);
 if(changed==='start'){if(e-s>VOICE_MAX)e=s+VOICE_MAX;if(e-s<VOICE_MIN)e=Math.min(max,s+VOICE_MIN)}else{if(e-s>VOICE_MAX)s=e-VOICE_MAX;if(e-s<VOICE_MIN)s=Math.max(0,e-VOICE_MIN)}
 form.elements.start.value=String(Math.round(s*10)/10);form.elements.end.value=String(Math.round(e*10)/10);s=Number(form.elements.start.value);e=Number(form.elements.end.value);
 form.querySelector('[data-voice-start-out]').textContent=s.toFixed(1);form.querySelector('[data-voice-end-out]').textContent=e.toFixed(1);
 form.querySelector('[data-voice-cut]').textContent=uiCopy('剪輯後 '+(e-s).toFixed(1)+' 秒','Trimmed: '+(e-s).toFixed(1)+' s');
}
async function voiceUseBlob(blob){const buf=await voiceDecode(await blob.arrayBuffer());voiceTrimUi(buf);return buf.duration}
async function voiceRecStart(){
 const sheet=document.querySelector('.modal [data-voice-editor]');if(!sheet)return;
 if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined')throw Error(uiCopy('這個瀏覽器不能直接錄音，請改用「從檔案選取」','This browser cannot record; pick an audio file instead'));
 voiceCtx();let stream;try{stream=await navigator.mediaDevices.getUserMedia({audio:true})}catch{throw Error(uiCopy('沒有麥克風權限，可到系統設定允許，或改用「從檔案選取」','Microphone access was denied; allow it in Settings or pick a file'))}
 const recorder=new MediaRecorder(stream),chunks=[],started=Date.now(),btn=sheet.querySelector('[data-action=voiceRecStart]'),timer=sheet.querySelector('[data-voice-timer]');
 recorder.ondataavailable=e=>e.data?.size&&chunks.push(e.data);
 recorder.onstop=async()=>{meta.voiceRec=null;if(!sheet.isConnected)return;btn.dataset.action='voiceRecStart';btn.textContent='🎙 '+uiCopy('重新錄音','Record again');
  try{await voiceUseBlob(new Blob(chunks,{type:recorder.mimeType||'audio/webm'}))}catch(e){toast(e.message,'error')}};
 meta.voiceRec={recorder,stream,timer:setInterval(()=>{if(timer)timer.textContent=uiCopy('錄音中 ','Recording ')+Math.min(VOICE_MAX,(Date.now()-started)/1000).toFixed(1)+' / 10'+uiCopy(' 秒',' s')},100),limit:setTimeout(voiceStop,VOICE_MAX*1000)};
 recorder.start();btn.dataset.action='voiceRecStop';btn.textContent='■ '+uiCopy('停止','Stop');
}
async function voicePreview(){
 const sheet=document.querySelector('.modal [data-voice-editor]'),b=sheet?._buffer;if(!b)throw Error(uiCopy('請先錄音或選取檔案','Record or pick a file first'));
 const f=sheet.querySelector('form'),s=Number(f.elements.start.value),e=Number(f.elements.end.value),ctx=voiceCtx();await ctx.resume?.();
 const src=ctx.createBufferSource();src.buffer=b;src.connect(ctx.destination);src.start(0,s,e-s);
}
async function voiceSaveForm(form){
 const sheet=form.closest('[data-voice-editor]'),b=sheet?._buffer,p=currentPet();if(!b)throw Error(uiCopy('請先錄音或選取檔案','Record or pick a file first'));if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 const s=Number(form.elements.start.value),e=Number(form.elements.end.value),name=String(form.elements.voice_name.value||'').trim(),id=form.elements.clip_id.value;
 if(!(e-s>=VOICE_MIN-1e-6)||e-s>VOICE_MAX+1e-6)throw Error(uiCopy('剪輯長度需在 0.5 到 10 秒之間','The trimmed clip must be 0.5–10 seconds'));
 if(!name||name.length>20)throw Error(uiCopy('請填寫 20 字內的名稱','Enter a name of up to 20 characters'));
 const list=await voiceList(),old=id?list.find(c=>c.id===id):null;if(id&&!old)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));
 if(!old&&list.length>=voiceLimit())throw Error(uiCopy('免費方案只能保存 '+voiceLimit()+' 段錄音，請先刪除或剪輯現有錄音','The free plan keeps '+voiceLimit()+' clip; delete or trim the existing one first'));
 const now=new Date().toISOString(),clip={id:old?.id||crypto.randomUUID(),scope:b11Scope(),pet_id:old?.pet_id||p.id,name,duration:Math.round((e-s)*10)/10,bytes:new Uint8Array(await voiceWav(b,s,e).arrayBuffer()),mime:'audio/wav',created_at:old?.created_at||now,updated_at:now};
 await voiceTx('readwrite',st=>voiceReq(st.put(clip)));voiceMark();
 const pr=voicePrefs();if(!pr.launch_id)b11Write(voicePrefsKey(),{...pr,launch_id:clip.id});
 await voiceManage();toast(uiCopy('錄音已儲存（'+clip.duration.toFixed(1)+' 秒）','Clip saved ('+clip.duration.toFixed(1)+' s)'),'success');
}
/* Clips are stored as bytes, like album photos (imageForStorage): WebKit refuses Blob values in IndexedDB in some sessions. */
function voiceClipBlob(c){return c?.blob instanceof Blob?c.blob:new Blob([c?.bytes||new Uint8Array()],{type:c?.mime||'audio/wav'})}
async function voiceGet(id){const c=await voiceTx('readonly',st=>voiceReq(st.get(String(id))));return c&&c.scope===b11Scope()?c:null}
function voicePlayBlob(blob){if(meta.voiceAudio){meta.voiceAudio.pause();URL.revokeObjectURL(meta.voiceAudio.src)}const a=new Audio(URL.createObjectURL(blob));meta.voiceAudio=a;a.addEventListener('ended',()=>URL.revokeObjectURL(a.src),{once:true});return a.play().then(()=>a)}
async function voicePlay(id){const c=await voiceGet(id);if(!c)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));await voicePlayBlob(voiceClipBlob(c))}
async function voiceEdit(id){const c=await voiceGet(id);if(!c)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));voiceEditor(c);await voiceUseBlob(voiceClipBlob(c))}
async function voiceDelete(id){
 const btn=document.querySelector('.modal [data-action=voiceDelete][data-id="'+CSS.escape(String(id))+'"]');if(!btn)return;
 if(!btn.dataset.confirm){btn.dataset.confirm='1';btn.textContent=uiCopy('再按一次確認刪除','Tap again to delete');return}
 await voiceTx('readwrite',st=>voiceReq(st.delete(String(id))));const pr=voicePrefs();if(pr.launch_id===id)b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false});
 await voiceManage();toast(uiCopy('已刪除錄音','Clip deleted'),'success');
}
async function voiceLaunch(id){if(!await voiceGet(id))throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));b11Write(voicePrefsKey(),{...voicePrefs(),launch_id:String(id)});await voiceManage()}
async function voiceSplash(){
 const pr=voicePrefs();if(!pr.play_on_open||!pr.launch_id||meta.modal)return;let c=null;try{c=await voiceGet(pr.launch_id)}catch{}if(!c)return;
 const p=meta.state.pets.find(x=>x.id===c.pet_id)||currentPet(),title=uiCopy('🐾 '+(p?.name||'')+' 的聲音','🐾 '+(p?.name||'')+'\'s voice');
 modal(title,'<div data-voice-splash><p class="voice-splash-face">'+(p?petFace(p):'🐾')+'</p><p data-voice-splash-state>'+esc(uiCopy('點一下播放，聽完就進首頁','Tap to play, then continue to Home'))+'</p><button type="button" class="button wide" data-action="voiceSplashPlay">▶ '+esc(uiCopy('聽聽牠的聲音','Play'))+'</button><button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('直接進入','Skip'))+'</button></div>');
 const sheet=document.querySelector('.modal');sheet._voiceBlob=voiceClipBlob(c);
 try{const a=await voicePlayBlob(voiceClipBlob(c));voiceSplashPlaying(sheet,a)}catch{/* iPhone needs a tap first: the button stays. */}
 await new Promise(resolve=>{const t=setInterval(()=>{if(meta.modal!==title){clearInterval(t);resolve()}},250)});
}
function voiceSplashPlaying(sheet,a){const s=sheet.querySelector('[data-voice-splash-state]');if(s)s.textContent=uiCopy('正在播放…','Playing…');a.addEventListener('ended',()=>{if(sheet.isConnected&&document.querySelector('.modal')===sheet)close()},{once:true})}
async function voiceSplashPlay(){const sheet=document.querySelector('.modal');if(!sheet?._voiceBlob)return;voiceSplashPlaying(sheet,await voicePlayBlob(sheet._voiceBlob))}

/* Wiring for batch 11. */
document.addEventListener('input',event=>{const t=event.target,f=t?.form;if(f?.dataset.form==='voiceSave'&&['start','end'].includes(t.name))voiceTrimSync(f,t.name)});
document.addEventListener('change',async event=>{const t=event.target;
 if(t?.matches?.('[data-voice-file]')){const file=t.files?.[0];if(!file)return;try{if(file.size>8*1024*1024)throw Error(uiCopy('檔案太大（上限 8 MB）','File too large (8 MB max)'));await voiceUseBlob(file)}catch(e){toast(e.message||String(e),'error')}}
 if(t?.matches?.('[data-voice-open]')){try{b11Write(voicePrefsKey(),{...voicePrefs(),play_on_open:t.checked});toast(t.checked?uiCopy('打開 App 時會先播放開場聲音','The opening sound will play when the app opens'):uiCopy('已關閉開場聲音','Opening sound turned off'),'success')}catch(e){t.checked=!t.checked;toast(e.message,'error')}}
});
const b11BaseAction=handleAction,b11BaseSubmit=handleSubmit;
const B11_ACTIONS={goalDiary:goalDiary,homeLayout:homeLayoutSheet,homeOrderMove:homeOrderMove,homeOrderReset:()=>{const l=homeLayout();b11Write(homeLayoutKey(),{...l,order:HOME_BLOCKS.map(b=>b[0])});render();homeLayoutSheet()},launchStart:launchStart,
 voiceManage:voiceManage,voiceRecord:()=>voiceEditor(),voiceRecStart:voiceRecStart,voiceRecStop:voiceStop,voicePreview:voicePreview,voicePlay:voicePlay,voiceEdit:voiceEdit,voiceDelete:voiceDelete,voiceLaunch:voiceLaunch,voiceSplashPlay:voiceSplashPlay};
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(B11_ACTIONS,action))return B11_ACTIONS[action](id);
 if(action==='close'||action==='backdrop')voiceStop();
 const r=await b11BaseAction(action,id,...rest);
 if(['vetSummary','vetSummaryFilter'].includes(action))try{tidyApply('vet',$('vet-from')?.value||'',$('vet-to')?.value||'')}catch(e){insightReport(e)}
 if(action==='careHandoff')try{tidyApply('handoff')}catch(e){insightReport(e)}
 return r;
};
handleSubmit=async function(form,submitter){
 const type=form.dataset.form;
 if(type==='voiceSave')return voiceSaveForm(form);
 if(type==='homeLaunch'){const l=homeLayout(),launch=Object.fromEntries(['walk','play','meds','routines'].map(k=>[k,form.elements[k].checked]));b11Write(homeLayoutKey(),{...l,launch});close();toast(Object.values(launch).some(Boolean)?uiCopy('已儲存，下次打開 App 時會先問你','Saved; you will be asked next time you open the app'):uiCopy('已關閉開啟提示','Open-app prompt turned off'),'success');return}
 const before=['fund','fundEdit','goal','petGroupFund'].includes(type)?goalSnapshot():null;
 const r=await b11BaseSubmit(form,submitter);
 if(before)try{goalCheck(before)}catch(e){insightReport(e)}
 return r;
};
const b11InsightPanel=insightFundPanel;insightFundPanel=function(){return b11InsightPanel().replace(/<\/div>$/,goalHistoryLine()+'</div>')};
const b11HomeButton=insightHomeButton;insightHomeButton=function(){return '<div class="insight-actions home-tools" data-insight-panel="home">'+b11HomeButton().replace(' data-insight-panel="home"','')+'<button type="button" class="button outline" data-action="homeLayout">⇅ '+esc(uiCopy('首頁排序與開啟提示','Home order & prompt'))+'</button><button type="button" class="button outline" data-action="voiceManage">🎙 '+esc(uiCopy('毛孩的聲音','Pet voice'))+'</button></div>'};
function b11Styles(){if(document.getElementById('b11-styles'))return;const s=document.createElement('style');s.id='b11-styles';
 s.textContent='.goal-big{font-size:1.25rem;font-weight:800}.goal-history{margin-top:8px}.glance{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}.glance-cell{border:1px solid #d9e2dc;border-radius:12px;padding:8px 10px;display:grid;gap:2px}.glance-cell span{font-size:.8rem;opacity:.75}.glance-cell strong{font-size:.95rem;word-break:break-all}'+
 '.home-order{list-style:none;padding:0;margin:8px 0;display:grid;gap:6px}.home-order li{display:flex;justify-content:space-between;align-items:center;border:1px solid #d9e2dc;border-radius:12px;padding:6px 10px}.home-order-btns{display:flex;gap:6px}.home-order-btns .mini-button{min-width:44px;min-height:40px}'+
 '.check-row{display:flex;gap:8px;align-items:center;min-height:44px}.launch-tasks{padding-left:1.1em}.voice-row .voice-btns{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}.voice-row .mini-button{min-height:40px;min-width:44px}.voice-splash-face{font-size:3rem;text-align:center;margin:8px 0}.home-tools{margin-top:12px}';document.head.append(s)}
/* Startup: optional pet voice first, then the optional open-app prompt. Both are off until the owner turns them on. */
async function b11Startup(){
 b11Styles();try{await voiceMarkerSync()}catch{}const t0=Date.now();
 while(Date.now()-t0<8000&&!(currentPet()&&(meta.mode!=='cloud'||meta.cloudStatus==='ready')))await new Promise(r=>setTimeout(r,250));
 /* The first screen was drawn before this block wrapped home(); redraw once so a custom order shows. */
 if(meta.tab==='home'&&!meta.modal&&homeLayout().order.join()!==HOME_BLOCKS.map(b=>b[0]).join())try{render()}catch{}
 if(!currentPet()||isMemorialPet(currentPet())&&!voicePrefs().play_on_open)return;
 try{await voiceSplash()}catch(e){insightReport(e)}
 try{launchPrompt()}catch(e){insightReport(e)}
}
b11Startup();
/* ── Claude batch 12 (2026-11-05): fixes from the site-wide button/field audit ──
   ① 44 px tap targets for the batch 10/11 chips, links and arrows.
   ② Full-width digits (０-９．) typed on a Chinese keyboard are converted before validation; "4,5" in a decimal
      field and "1,000" in a whole-number field are read as 4.5 and 1000.
   ③ Clear amount messages: negative, more than 9 digits, or zero (instead of "no scientific notation").
   ④ Medication and routine dates more than 5 years ahead are refused as a likely year typo.
   ⑤ Deleting a pet also removes its voice clips and its device-only insight/goal settings, and the opening sound
      never plays a clip whose pet no longer exists (it used to play under another pet's name). */
function b12Styles(){if(document.getElementById('b12-styles'))return;const s=document.createElement('style');s.id='b12-styles';
 /* doubled class: these must win over insight-styles/b11-styles, which may be inserted after this sheet */
 s.textContent='.insight-chip.insight-chip{min-height:44px}.insight-fill-last.insight-fill-last{min-height:44px;display:inline-flex;align-items:center}.home-order-btns.home-order-btns .mini-button,.voice-row.voice-row .mini-button{min-height:44px}';
 document.head.appendChild(s)}
function b12Digits(v){return String(v).replace(/[０-９]/g,c=>String.fromCharCode(c.charCodeAt(0)-0xFEE0)).replace(/[．。]/g,'.').replace(/[，]/g,',').replace(/[－−]/g,'-').trim()}
function b12Normalize(form){
 for(const el of form.querySelectorAll('input')){if(el.disabled||el.type==='number'||el.type==='hidden')continue;
  const mode=el.inputMode||el.getAttribute('inputmode')||'';if(!['numeric','decimal'].includes(mode)&&el.type!=='tel')continue;
  let v=b12Digits(el.value);
  if(mode==='decimal'&&/^\d+,\d{1,2}$/.test(v))v=v.replace(',','.');
  if(mode==='numeric'&&/^\d{1,3}(,\d{3})+$/.test(v))v=v.replace(/,/g,'');
  if(v!==el.value)el.value=v}
}
function b12Amount(form,type){
 const el=type==='goal'?form.elements.goal:form.elements.amount;if(!el||el.disabled)return;const v=String(el.value||'').trim();if(!v)return;
 if(/^-/.test(v))throw Error(uiCopy('金額不能是負數；支出請改用「基金支出」','The amount cannot be negative; record spending as an expense'));
 if(/^\d+$/.test(v)&&v.replace(/^0+/,'').length>9)throw Error(uiCopy('金額最多 999,999,999 元','The amount can be at most 999,999,999'));
 if(type!=='goal'&&/^0+(\.0*)?$/.test(v))throw Error(uiCopy('金額需大於 0','The amount must be more than 0'));
}
function b12FarDates(form){
 const limit=addDays(localDate(),5*365);
 for(const el of form.querySelectorAll('input[type=date]'))if(!el.disabled&&el.value&&el.value>limit)throw Error(uiCopy('日期在 5 年以後（'+el.value+'），請確認年份','The date '+el.value+' is more than 5 years away; check the year'));
}
/* Only touch the voice store when this device has saved a clip; never open IndexedDB on an opaque (file/about:blank) page. */
function b12VoiceUsed(){if(location.origin==='null')return false;try{return !!localStorage.getItem('pawdays-voice-present')}catch{return false}}
function b12PetsLoaded(){return meta.state.pets.length>0&&(meta.mode!=='cloud'||meta.cloudStatus==='ready')}
function b12PurgePetPrefs(){
 try{const ids=new Set(meta.state.pets.map(p=>p.id)),drop=[];
  for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!/^pawdays-(insights|fund-goals):/.test(k||''))continue;
   try{const [mode,user,pet]=JSON.parse(k.slice(k.indexOf(':')+1));if(mode===meta.mode&&user===(meta.user?.id||'guest')&&pet&&!ids.has(pet))drop.push(k)}catch{}}
  drop.forEach(k=>localStorage.removeItem(k))}catch{}
}
const b12VoiceList=voiceList;
voiceList=async function(){
 const all=await b12VoiceList();if(!b12PetsLoaded())return all;
 const ids=new Set(meta.state.pets.map(p=>p.id)),orphans=all.filter(c=>c.pet_id&&!ids.has(c.pet_id));if(!orphans.length)return all;
 await voiceTx('readwrite',st=>Promise.all(orphans.map(c=>voiceReq(st.delete(String(c.id))))));
 const pr=voicePrefs();if(orphans.some(c=>c.id===pr.launch_id))b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false});
 return all.filter(c=>!orphans.includes(c));
};
const b12Splash=voiceSplash;
voiceSplash=async function(){try{if(voicePrefs().launch_id&&b12VoiceUsed())await voiceList()}catch(e){insightReport(e)}return b12Splash()};
/* The submit listener runs validateNumericFields before handleSubmit, so conversion and amount messages go there first. */
const b12BaseNumeric=validateNumericFields;
validateNumericFields=function(form,...rest){const type=form?.dataset?.form;if(form)b12Normalize(form);if(['fund','fundEdit','goal'].includes(type))b12Amount(form,type);return b12BaseNumeric(form,...rest)};
const b12BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 const type=form?.dataset?.form;
 if(form)b12Normalize(form);
 if(['fund','fundEdit','goal'].includes(type))b12Amount(form,type);
 if(['medication','medicationEdit','routine'].includes(type))b12FarDates(form);
 const r=await b12BaseSubmit(form,submitter);
 if(type==='petDelete'&&b12PetsLoaded()){b12PurgePetPrefs();if(b12VoiceUsed())try{await voiceList()}catch(e){insightReport(e)}}
 return r;
};
b12Styles();
/* ---- Batch 13: money colours — negative/expense red, positive/deposit green. Signs (+ − -) stay as the non-colour cue. ---- */
function b13Styles(){if(document.getElementById('b13-styles'))return;const s=document.createElement('style');s.id='b13-styles';
 s.textContent=':root{--money-pos:#1d7a3a;--money-neg:#c0392b}[data-theme=dark]{--money-pos:#8fe0a6;--money-neg:#ff9e94}'+
 '.fund-amount.deposit.deposit,.money-pos.money-pos{color:var(--money-pos)}.fund-amount.expense.expense,.money-neg.money-neg{color:var(--money-neg)}';
 document.head.appendChild(s)}
function b13Sign(text){const t=String(text||'').replace(/\s+/g,' ').trim();
 if(/^(存入 ?|\+ ?|Deposit(ed)? )NT\$/i.test(t))return 1;
 if(/^(支出 ?|− ?|- ?|Expense )NT\$/i.test(t))return -1;
 const m=t.match(/^(-?)NT\$(-?)([\d,.]+)/);if(!m)return 0;if(m[1]||m[2])return Number(m[3].replace(/,/g,''))>0?-1:0;return Number(m[3].replace(/,/g,''))>0?1:0}
function b13Mark(el,sign){if(!el)return;el.classList.toggle('money-pos',sign>0);el.classList.toggle('money-neg',sign<0)}
function b13Paint(root){
 if(!root||!root.querySelectorAll)return;
 root.querySelectorAll('.figure').forEach(el=>{if(/NT\$/.test(el.textContent))b13Mark(el,b13Sign(el.textContent))});
 root.querySelectorAll('.fund-month-total,[data-insight-total]').forEach(el=>b13Mark(el,b13Sign(el.textContent)?-1:0));
 root.querySelectorAll('.fund-diff').forEach(el=>{const t=el.textContent;b13Mark(el,/比上月多|more than last/i.test(t)&&!/多 NT\$0$/.test(t)?-1:/比上月少|less than last/i.test(t)?1:0)});
 root.querySelectorAll('.fund-period-summary .entry').forEach(e=>{const label=e.querySelector('.entry-text')?.textContent||'',v=e.lastElementChild;if(!v||v===e.querySelector('.entry-text'))return;const n=b13Sign(v.textContent);b13Mark(v,!n?0:/存入|deposit/i.test(label)?1:/支出|expense/i.test(label)?-1:n)});
 root.querySelectorAll('[data-insight-budget] .caption').forEach(el=>b13Mark(el,el.closest('[data-insight-budget]').dataset.over?-1:1));
 root.querySelectorAll('.modal').forEach(m=>{if(!m.querySelector('form[data-form=fundPeriod]'))return;m.querySelectorAll('.entry').forEach(e=>{const k=e.querySelector('.entry-emoji')?.textContent.trim(),sm=e.querySelector('.entry-text small');if(sm&&/NT\$/.test(sm.textContent))b13Mark(sm,k==='＋'?1:k==='−'?-1:0)})});
 root.querySelectorAll('.entry-end,.entry-end span,.entry-end strong,.entry-end small,.entry-end b').forEach(el=>{if(el.classList.contains('fund-amount'))return;const first=[...el.childNodes].find(n=>n.nodeType===3&&n.textContent.trim()||n.nodeType===1);if(!first||first.nodeType!==3)return;const n=b13Sign(first.textContent);if(n)b13Mark(el,n)});
}
let b13Queued=false,b13Watching=false;
function b13Schedule(){if(b13Queued)return;b13Queued=true;Promise.resolve().then(()=>{b13Queued=false;try{b13Paint(document.body)}catch(e){insightReport(e)}})}
function b13Start(){try{b13Styles();b13Paint(document.body);if(typeof MutationObserver==='function'&&document.body&&!b13Watching){b13Watching=true;new MutationObserver(b13Schedule).observe(document.body,{childList:true,subtree:true})}}catch(e){insightReport(e)}}
/* ---- Batch 14 (PD-18-05 phase 1): system dictation. The app asks for no microphone permission and sends no audio anywhere;
   it only tells people the keyboard's own dictation works in note fields, the text stays editable, and typing always works. ---- */
function b14Dictation(root){
 if(!root||!root.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(f=>{
  const ta=[...f.querySelectorAll('textarea')].find(t=>!t.disabled&&!t.readOnly&&t.type!=='hidden');
  if(!ta||f.querySelector('[data-dictation-hint]'))return;
  const p=document.createElement('p');p.className='caption dictation-hint';p.dataset.dictationHint='1';
  p.textContent=uiCopy('🎤 可用鍵盤上的麥克風聽寫；聽寫後可直接修改文字，不開麥克風也能打字。','🎤 You can use your keyboard\'s dictation mic; edit the text afterwards, or just type.');
  const after=ta.nextElementSibling?.matches?.('[data-insight-count]')?ta.nextElementSibling:ta;after.insertAdjacentElement('afterend',p)})
}
const b14BasePaint=b13Paint;
b13Paint=function(root){b14BasePaint(root);try{b14Dictation(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 15 (2026-11-06) =======================
   Owner: ① warn before an expense takes the fund balance below zero (press save again to keep it);
   ② quick buttons on every number field — money ±100/300/500/800/1000 plus the owner's own quick amounts,
   and unit-appropriate values for weight, minutes, counts and days. Chips are role=button spans (see insightChip). */
const B15_MONEY={fund:'amount',fundEdit:'amount',goal:'goal',petGroupFund:'amount',insightBudget:'budget'};
const B15_SETS={minutes:[10,15,20,30,45,60],event_count:[1,2,3,5,10],repeat_interval:[2,3,7,14,30],cycle_days:[2,3,7,14,30],repeat_times:[1,2,3,4],cycle_times:[1,2,3,4],keep_days:[30,90,180,365,1095,3650]};
const B15_STEPS={weight_kg:[0.1,0.5,1]};
const B15_SKIP=new Set(['weekly_goal','voice_start_exact','voice_end_exact','custom_min','custom_max','microchip_no','otp_code','quick_amounts']);
function b15QuickKey(){return 'pawdays-quick-amounts:'+JSON.stringify([meta.mode,meta.user?.id||null])}
function b15Custom(){try{const v=JSON.parse(localStorage.getItem(b15QuickKey())||'[]');return Array.isArray(v)?v.filter(n=>Number.isInteger(n)&&n>0&&n<=999999).slice(0,5):[]}catch{return []}}
function b15ParseList(text){const out=[];for(const part of b12Digits(text).split(/[,，、\s]+/)){if(!part)continue;if(!/^\d{1,6}$/.test(part)||Number(part)<1)throw Error(uiCopy('快捷金額請填 1 到 999,999 的整數，用逗號分開','Enter whole amounts from 1 to 999,999, separated by commas'));const n=Number(part);if(!out.includes(n))out.push(n)}if(out.length>5)throw Error(uiCopy('最多 5 個快捷金額','Up to 5 quick amounts'));return out}
function b15SaveCustom(list){try{if(list.length)localStorage.setItem(b15QuickKey(),JSON.stringify(list));else localStorage.removeItem(b15QuickKey())}catch{}}
function b15Num(n){return Number(n).toLocaleString('zh-TW',{maximumFractionDigits:2})}
function b15Box(input,rows){const box=document.createElement('div');box.className='insight-chips quick-chips';box.dataset.quickFor=input.name;for(const r of rows)box.append(r);return box}
function b15MoneyBox(input){
 const base=[100,300,500,800,1000],mine=b15Custom().filter(n=>!base.includes(n)),all=[...base,...mine],chips=[];
 for(const n of all)chips.push(insightChip('+'+b15Num(n),uiCopy('金額加 '+b15Num(n)+' 元','Add NT$'+b15Num(n)),'insightAmount',String(n)));
 const br=()=>{const e=document.createElement('span');e.className='quick-break';e.setAttribute('aria-hidden','true');return e};chips.push(br());
 for(const n of all)chips.push(insightChip('−'+b15Num(n),uiCopy('金額減 '+b15Num(n)+' 元','Subtract NT$'+b15Num(n)),'insightAmount',String(-n)));
 chips.push(br());
 chips.push(insightChip(uiCopy('清除','Clear'),uiCopy('清除金額','Clear amount'),'insightAmount','0'));
 const c=insightChip(uiCopy('⚙️ 自訂','⚙️ Custom'),uiCopy('自訂快捷金額','Set your own quick amounts'),'quickCustom','1');chips.push(c);
 const box=b15Box(input,chips);box.dataset.insightAmounts='';return box}
function b15Within(input,n){const min=input.min!==''?Number(input.min):-Infinity,max=input.max!==''?Number(input.max):Infinity;return n>=min&&n<=max}
function b15Enhance(root){
 if(!root?.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(form=>{
  const money=B15_MONEY[form.dataset.form];
  for(const input of form.querySelectorAll('input')){
   if(input.disabled||input.readOnly||input.type==='hidden'||B15_SKIP.has(input.name))continue;
   if(input.nextElementSibling?.matches?.('[data-quick-for]'))continue;
   const numeric=input.type==='number'||['numeric','decimal'].includes(input.inputMode);if(!numeric)continue;
   let box=null;
   if(money&&input.name===money)box=b15MoneyBox(input);
   else if(B15_SETS[input.name]){const vals=B15_SETS[input.name].filter(n=>b15Within(input,n));if(vals.length)box=b15Box(input,vals.map(n=>insightChip(String(n),uiCopy('設為 '+n,'Set to '+n),'quickSet',String(n))))}
   else{const steps=B15_STEPS[input.name]||[1],br=document.createElement('span');br.className='quick-break';br.setAttribute('aria-hidden','true');box=b15Box(input,[...steps.slice().reverse().map(n=>insightChip('−'+n,uiCopy('減 '+n,'Minus '+n),'quickStep',String(-n))),...(steps.length>1?[br]:[]),...steps.map(n=>insightChip('+'+n,uiCopy('加 '+n,'Plus '+n),'quickStep',String(n)))])}
   if(box)input.after(box);
  }
 })}
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-quick-set],[data-quick-step],[data-quick-custom]');if(!t)return;
 const box=t.closest('[data-quick-for]'),form=t.closest('form'),input=form?.elements?.[box?.dataset.quickFor];if(!input)return;
 if(t.dataset.quickCustom!==undefined){
  const text=window.prompt(uiCopy('自訂快捷金額（最多 5 個，用逗號分開，例：1200, 2500）。留空會清除。','Your quick amounts (up to 5, separated by commas, e.g. 1200, 2500). Leave empty to clear.'),b15Custom().join(', '));
  if(text===null)return;
  try{b15SaveCustom(b15ParseList(text))}catch(e){toast(e.message,'error');return}
  box.remove();b15Enhance(document.body);toast(uiCopy('已更新快捷金額','Quick amounts updated'),'success');return}
 if(t.dataset.quickSet!==undefined)input.value=t.dataset.quickSet;
 else{const step=Number(t.dataset.quickStep),dec=(String(t.dataset.quickStep).split('.')[1]||'').length,cur=Number(b12Digits(input.value));
  const min=input.min!==''?Number(input.min):0,has=input.value!==''&&Number.isFinite(cur);
  let next=has?cur+step:(step>0?Math.max(step,min):min);
  next=Math.round(next*Math.pow(10,Math.max(dec,2)))/Math.pow(10,Math.max(dec,2));
  if(input.min!=='')next=Math.max(Number(input.min),next);if(input.max!=='')next=Math.min(Number(input.max),next);input.value=String(next)}
 input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
/* ① Overspend reminder (owner chose "remind", not "block"): saving is never stopped. When a save takes the fund balance
   from zero or above to below zero, the usual saved message gets a warning with the new balance and stays up longer.
   Only on crossing zero, so owners who log expenses without deposits are not warned on every entry. */
const B15_FUND_FORMS=new Set(['fund','fundEdit','petGroupFund']);
function b15OverspendNote(before){
 const after=moneyBalance();if(!(before>=0&&after<0))return;
 const nb=v=>formatMoney(v).replace('-','-⁠'),n=$('toast'),prev=n?.classList.contains('show')?String(n.textContent||'').trim():'';
 toast((prev?prev+' ':'')+uiCopy('⚠️ 支出已超過基金餘額，餘額變成 '+nb(after)+'。需要的話記得補存入。','⚠️ Spending is now more than the fund balance: '+nb(after)+'. Add a deposit if needed.'),'warning');
 clearTimeout(toast.t);toast.t=setTimeout(()=>n?.classList.remove('show'),7000);
}
function quickAmountsSheet(){return modal(uiCopy('自訂快捷金額','Your quick amounts'),'<form data-form="quickAmounts"><p class="caption">'+esc(uiCopy('存入與支出的金額欄會固定有 ±100、300、500、800、1000，另外加上你自訂的金額（最多 5 個）。只存在這台裝置。','Amount fields always offer ±100, 300, 500, 800 and 1000, plus up to 5 amounts of your own. Saved on this device only.'))+'</p>'+field(uiCopy('快捷金額（用逗號分開）','Quick amounts (comma separated)'),'quick_amounts','text','maxlength="60" inputmode="numeric" placeholder="1200, 2500" value="'+esc(b15Custom().join(', '))+'"')+'<button type="submit" class="button wide">'+esc(uiCopy('儲存','Save'))+'</button></form>')}
const B15_ACTIONS={quickAmounts:quickAmountsSheet};
const b15BaseAction=handleAction,b15BaseSubmit=handleSubmit;
handleAction=async function(action,id,...rest){if(Object.hasOwn(B15_ACTIONS,action))return B15_ACTIONS[action](id);return b15BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter){
 if(form.dataset.form==='quickAmounts'){const list=b15ParseList(form.elements.quick_amounts.value);b15SaveCustom(list);close();render();toast(list.length?uiCopy('已儲存快捷金額 '+list.map(b15Num).join('、'),'Quick amounts saved: '+list.map(b15Num).join(', ')):uiCopy('已清除自訂快捷金額','Custom quick amounts cleared'),'success');return}
 const before=B15_FUND_FORMS.has(form.dataset.form)&&currentPet()?moneyBalance():null;
 const r=await b15BaseSubmit(form,submitter);
 if(before!==null)try{b15OverspendNote(before)}catch(e){insightReport(e)}
 return r;
};
const b15InsightPanel=insightFundPanel;insightFundPanel=function(){return b15InsightPanel().replace(/<\/div>$/,'<button type="button" class="button outline wide" data-action="quickAmounts">⚡ '+esc(uiCopy('自訂快捷金額','Your quick amounts'))+'</button></div>')};
function b15Styles(){if(document.getElementById('b15-styles'))return;const s=document.createElement('style');s.id='b15-styles';s.textContent='.quick-chips .quick-break{flex-basis:100%;height:0}.quick-chips.quick-chips [data-insight-amount]:not([data-insight-amount="0"]){color:var(--money-pos)}.quick-chips.quick-chips.quick-chips [data-insight-amount^="-"]{color:var(--money-neg)}.quick-chips.quick-chips{gap:5px}.quick-chips.quick-chips .insight-chip{padding-left:8px;padding-right:8px;min-width:44px}';document.head.appendChild(s)}
b15Styles();
const b15BasePaint=b13Paint;
b13Paint=function(root){b15BasePaint(root);try{b15Enhance(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 16 (2026-11-06) =======================
   Text fields: "recently used" chips (clinic, medicine name, dose, food type/brand, breed, unit, fund note).
   Values come only from records already loaded in this account/mode — nothing new is stored. */
const B16_COLS={clinic_name:['clinic_name'],dose:['dose'],food_type:['food_type','food'],food_brand:['food_brand','brand'],breed:['breed'],custom_unit:['custom_unit','unit']};
const B16_NAME_FORMS=new Set(['medication','medicationEdit']);
function b16Stamp(r){return String(r?.updated_at||r?.created_at||r?.occurred_on||'')}
function b16Values(field,form){
 const out=[],seen=new Set(),rows=[];
 if(field==='name'&&B16_NAME_FORMS.has(form.dataset.form))for(const r of meta.state.medications||[])rows.push([b16Stamp(r),r.name]);
 else if(field==='note'&&(form.dataset.form==='fund'||form.dataset.form==='fundEdit')){const kind=form.elements.kind?.value;for(const r of meta.state.fund_transactions||[])if(!kind||r.kind===kind)rows.push([b16Stamp(r),fundParts(r).note])}
 else if(B16_COLS[field])for(const [k,list] of Object.entries(meta.state||{})){if(!Array.isArray(list)||k==='pets'&&field!=='breed')continue;for(const r of list)for(const c of B16_COLS[field])if(r&&typeof r[c]==='string')rows.push([b16Stamp(r),r[c]])}
 else return out;
 rows.sort((a,b)=>b[0].localeCompare(a[0]));
 for(const [,v] of rows){const t=String(v||'').trim();if(!t||t.length>40||seen.has(t))continue;seen.add(t);out.push(t);if(out.length>=4)break}
 return out}
function b16Enhance(root){
 if(!root?.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(form=>{
  for(const input of form.querySelectorAll('input[type=text],input:not([type])')){
   if(input.disabled||input.readOnly||input.nextElementSibling?.matches?.('[data-recent-for]'))continue;
   const vals=b16Values(input.name,form).filter(v=>v!==input.value.trim());if(!vals.length)continue;
   const box=document.createElement('div');box.className='insight-chips recent-chips';box.dataset.recentFor=input.name;
   const cap=document.createElement('small');cap.className='recent-label';cap.textContent=uiCopy('最近：','Recent:');box.append(cap);
   for(const v of vals)box.append(insightChip(v,uiCopy('填入 '+v,'Fill in '+v),'recentValue',v));
   input.after(box);
  }
 })}
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-recent-value]');if(!t)return;
 const form=t.closest('form'),input=form?.elements?.[t.closest('[data-recent-for]')?.dataset.recentFor];if(!input||input.length&&!input.tagName)return;
 input.value=t.dataset.recentValue;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
function b16Styles(){if(document.getElementById('b16-styles'))return;const s=document.createElement('style');s.id='b16-styles';s.textContent='.recent-chips.recent-chips{align-items:center;gap:5px}.recent-chips .recent-label{opacity:.7;font-size:.8rem}.recent-chips.recent-chips .insight-chip{max-width:12em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:inline-block;line-height:44px;padding-top:0;padding-bottom:0}';document.head.appendChild(s)}
b16Styles();
const b16BasePaint=b13Paint;
b13Paint=function(root){b16BasePaint(root);try{b16Enhance(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 17 (2026-11-06) =======================
   ① Overspend reminder becomes its own small popup: "✕ 關閉" closes it, otherwise it closes itself after 3 seconds.
   The normal "saved" toast is left alone. A "＋ 補存入" shortcut opens the deposit form. */
let b17NoticeTimer=0;
function b17CloseNotice(){clearTimeout(b17NoticeTimer);const n=document.getElementById('fund-notice');if(n)n.remove()}
function b17Notice(title,text,actions=[]){
 b17CloseNotice();const n=document.createElement('div');n.id='fund-notice';n.className='fund-notice';n.setAttribute('role','alert');n.dataset.fundNotice='1';
 const body=document.createElement('div');body.className='fund-notice-text';const st=document.createElement('strong');st.textContent=title;const p=document.createElement('span');p.textContent=text;body.append(st,p);
 const btns=document.createElement('div');btns.className='fund-notice-btns';
 for(const [label,fn,cls] of actions){const b=document.createElement('button');b.type='button';b.className='mini-button '+(cls||'');b.textContent=label;b.addEventListener('click',()=>{b17CloseNotice();fn?.()});btns.append(b)}
 const x=document.createElement('button');x.type='button';x.className='mini-button fund-notice-close';x.dataset.fundNoticeClose='1';x.textContent=uiCopy('✕ 關閉','✕ Close');x.setAttribute('aria-label',uiCopy('關閉提醒','Close reminder'));x.addEventListener('click',b17CloseNotice);btns.append(x);
 n.append(body,btns);document.body.append(n);b17NoticeTimer=setTimeout(b17CloseNotice,3000);return n}
b15OverspendNote=function(before){
 const after=moneyBalance();if(!(before>=0&&after<0))return;
 const nb=v=>formatMoney(v).replace('-','-⁠');
 b17Notice(uiCopy('⚠️ 支出已超過基金餘額','⚠️ Spending is over the fund balance'),uiCopy('餘額變成 '+nb(after)+'。需要的話記得補存入。','The balance is now '+nb(after)+'. Add a deposit if needed.'),[[uiCopy('＋ 補存入','＋ Add deposit'),()=>handleAction('fundDeposit'),'fund-notice-deposit']]);
};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('fund-notice')&&!document.querySelector('.modal'))b17CloseNotice()});
function b17Styles(){if(document.getElementById('b17-styles'))return;const s=document.createElement('style');s.id='b17-styles';
 s.textContent='.fund-notice{position:fixed;z-index:96;left:50%;transform:translateX(-50%);bottom:calc(96px + env(safe-area-inset-bottom));width:min(92vw,420px);background:#fff4dc;color:#5b4413;border:1px solid #e0b85a;border-radius:16px;padding:12px 12px 10px 14px;box-shadow:0 12px 28px #10251f40;display:grid;gap:8px;font-size:14px;line-height:1.5}'+
 '.fund-notice-text{display:grid;gap:2px}.fund-notice-btns{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}.fund-notice .mini-button{min-height:44px;min-width:44px;padding:0 14px;font-size:14px}.fund-notice .fund-notice-close{background:#fff;border:1px solid #e0b85a;color:#5b4413}'+
 '[data-theme=dark] .fund-notice{background:#4a3d1f;color:#ffe6a8;border-color:#a9883c}[data-theme=dark] .fund-notice .fund-notice-close{background:transparent;color:#ffe6a8;border-color:#a9883c}';
 document.head.appendChild(s)}
b17Styles();
/* ② Faster cloud loading: loadCloud reads the 8 core tables one after another (~0.5 s each from Taiwan to the
   Sydney project, 8–12 s for an empty account in tests). When the first table is requested, start all 8 reads at
   once and hand each result to loadCloud when it asks for it. Same queries, same order of use, same error per table;
   each prefetched result is used once and only within the same load (meta.cloudReadSeq). */
const b17BaseRead=readCloudTable;let b17Prefetch=null;
readCloudTable=function(client,table){
 if(table===CORE_TABLES[0]){const map=new Map();for(const t of CORE_TABLES){const pr=b17BaseRead(client,t);pr.catch(()=>{});map.set(t,pr)}b17Prefetch={client,seq:meta.cloudReadSeq,map}}
 const hit=b17Prefetch&&b17Prefetch.client===client&&b17Prefetch.seq===meta.cloudReadSeq?b17Prefetch.map.get(table):null;
 if(hit){b17Prefetch.map.delete(table);return hit}
 return b17BaseRead(client,table)};
/* Batch 17 part 3 (UX): put each tab's main job first. The insight panels moved below the balance/actions (fund),
   the timer (walk), the record buttons (health) and the pet card (home), so daily entry needs no scrolling. */
const B17_AFTER={fund:'.two-buttons',walk:'.walk-circle',health:'.two-buttons',home:'.pet-overview'};
function b17Reorder(){
 const screen=$('screen'),panel=screen?.querySelector(':scope>[data-insight-panel]');if(!panel||panel.dataset.b17Moved)return;
 const sel=B17_AFTER[meta.tab];if(!sel)return;
 let anchor=null;for(const el of screen.querySelectorAll(':scope>'+sel)){if(meta.tab==='health'){if(el.compareDocumentPosition(panel)&Node.DOCUMENT_POSITION_PRECEDING)anchor=el}else{anchor=el;break}}
 if(meta.tab==='health'){let n=anchor?.nextElementSibling;while(n&&(n.matches('.two-buttons')||n.matches('button.wide'))){anchor=n;n=n.nextElementSibling}}
 if(meta.tab==='walk'||meta.tab==='fund')while(anchor?.nextElementSibling?.matches('button.wide'))anchor=anchor.nextElementSibling;
 if(anchor&&anchor!==panel){anchor.after(panel);panel.dataset.b17Moved='1'}
}
const b17BaseRender=render;
render=function(...args){const r=b17BaseRender.apply(this,args);try{b17Reorder()}catch(e){insightReport(e)}return r};
(function(){if(document.getElementById('b17-ux-styles'))return;const s=document.createElement('style');s.id='b17-ux-styles';
 /* Three medication times fit a 390px phone: the picker icon no longer squeezes the time ("08:00 P"). */
 s.textContent='.time-row.time-row .input{padding-left:6px;padding-right:4px;font-variant-numeric:tabular-nums}.time-row.time-row .input::-webkit-calendar-picker-indicator{margin-left:0;padding:0;width:14px}'+
  '.insight-panel.insight-panel[data-b17-moved],.home-tools.home-tools[data-b17-moved]{margin-top:12px;margin-bottom:4px}';
 document.head.append(s)})();
/* Batch 18 (PD-13-03): the primary caregiver sees invites that are still open (not used, not expired) and can cancel one,
   so a link sent to the wrong chat stops working. Uses the existing owner-only policy on pet_invites; no database change. */
let b18Seq=0;
function b18Days(iso){return Math.max(1,Math.ceil((Date.parse(iso)-Date.now())/864e5))}
function b18InviteList(petId,rows){
 if(!rows.length)return '<p class="smallprint" data-invite-none>'+esc(uiCopy('沒有尚未使用的邀請。','No open invites.'))+'</p>';
 return '<ul class="invite-list" data-invite-list>'+rows.map(r=>'<li data-invite-row="'+esc(r.id)+'"><span>'+esc(uiCopy('建立於 '+String(r.created_at).slice(0,10)+'・還有 '+b18Days(r.expires_at)+' 天有效','Created '+String(r.created_at).slice(0,10)+' · '+b18Days(r.expires_at)+' days left'))+'</span><button type="button" class="mini-button" data-action="familyInviteCancel" data-id="'+esc(r.id)+'" data-slot="'+esc(petId)+'">'+esc(uiCopy('取消邀請','Cancel invite'))+'</button></li>').join('')+'</ul>';
}
async function b18LoadInvites(petId){
 const sheet=document.querySelector('.modal'),p=meta.state.pets.find(x=>x.id===petId);
 if(!sheet||!p||isSharedPet(p)||meta.mode!=='cloud'||!meta.user||!meta.sharing?.available)return;
 const anchor=sheet.querySelector('[data-action=familyInvite]')||sheet.querySelector('.card-note');if(!anchor||sheet.querySelector('[data-invite-box]'))return;
 const box=document.createElement('section');box.className='invite-box';box.dataset.inviteBox=petId;
 box.innerHTML='<h3 class="settings-group">'+esc(uiCopy('尚未使用的邀請','Open invites'))+'</h3><p class="smallprint" data-invite-loading>'+esc(uiCopy('讀取中…','Loading…'))+'</p>';
 anchor.after(box);
 const user=meta.user.id,seq=++b18Seq;
 try{
  const c=await getClient();
  const {data,error}=await c.from('pet_invites').select('id,created_at,expires_at').eq('pet_id',petId).is('used_at',null).gt('expires_at',new Date().toISOString()).order('created_at',{ascending:false});
  if(seq!==b18Seq||meta.user?.id!==user||!box.isConnected)return;
  if(error)throw error;
  box.querySelector('[data-invite-loading]')?.remove();box.insertAdjacentHTML('beforeend',b18InviteList(petId,Array.isArray(data)?data:[]));
 }catch(e){const l=box.isConnected&&seq===b18Seq?box.querySelector('[data-invite-loading]'):null;if(l){l.textContent=uiCopy('暫時讀不到邀請清單，稍後再開一次。','Could not load invites; try again later.');l.removeAttribute('data-invite-loading');l.dataset.inviteError='1'}}
}
async function b18CancelInvite(id,petId,button){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===petId);
 if(!id||!p||isSharedPet(p))throw Error(uiCopy('只有主照顧者可以取消邀請','Only the primary caregiver can cancel invites'));
 if(button&&button.dataset.confirm!=='1'){button.dataset.confirm='1';button.textContent=uiCopy('再按一次確認取消','Tap again to cancel');return}
 const c=await getClient();if(!sharingAlive(ctx))throw Error(uiCopy('帳號已切換，未取消邀請','Account changed; nothing cancelled'));
 const {data,error}=await c.from('pet_invites').delete().eq('id',id).eq('pet_id',p.id).is('used_at',null).select('id');
 if(error)throw Error(uiCopy('取消失敗，請稍後再試','Could not cancel the invite'));
 if(!sharingAlive(ctx))return;
 const gone=Array.isArray(data)&&data.length>0;
 document.querySelector('.modal [data-invite-row="'+CSS.escape(id)+'"]')?.remove();
 const list=document.querySelector('.modal [data-invite-list]');if(list&&!list.children.length)list.outerHTML=b18InviteList(p.id,[]);
 if(gone){toast(uiCopy('已取消邀請，那個連結不能再用了','Invite cancelled; that link no longer works'),'success');return}
 /* Nothing deleted: the link was used in the meantime (someone joined) or already expired. Show the current family. */
 toast(uiCopy('這個邀請剛好已被使用或過期，已重新整理家人名單','That invite was already used or expired; family list refreshed'),'warning');
 try{await refreshSharing();if(sharingAlive(ctx)&&document.querySelector('.modal'))familySheet(p.id)}catch(e){}
}
const b18BaseFamily=familySheet;
familySheet=function(petId,...rest){
 const r=b18BaseFamily.call(this,petId,...rest);
 try{const p=meta.state.pets.find(x=>x.id===petId)||currentPet();if(p)b18LoadInvites(p.id)}catch(e){insightReport(e)}
 return r};
const b18BaseAction=handleAction;
handleAction=async function(action,id,slot,...rest){
 if(action==='familyInviteCancel')return b18CancelInvite(id,slot,document.querySelector('.modal [data-action=familyInviteCancel][data-id="'+CSS.escape(id||'')+'"]'));
 return b18BaseAction.call(this,action,id,slot,...rest)};
(function(){if(document.getElementById('b18-styles'))return;const s=document.createElement('style');s.id='b18-styles';
 s.textContent='.invite-list.invite-list{list-style:none;padding:0;margin:6px 0 10px;display:grid;gap:8px}.invite-list.invite-list li{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}.invite-list.invite-list .mini-button{min-height:44px;min-width:44px}';
 document.head.append(s)})();
/* ===== Batch 19 (owner standing rule: 15+ features, fake-data checks, friendlier buttons/fields/colours, bug fixes). =====
   F1 next-visit date chips  F2 next-visit time chips  F3 activity start "just now / … ago"  F4 medication common times
   F5 medication course length  F6 routine next-due chips  F7 diary mood buttons  F8 health type buttons
   F9 weight vs last entry  F10 birthday countdown  F11 this month vs last month spending  F12 diary mood colours
   F13 health type colours  F14 remember last expense category  F15 back-to-top button  F16 call the clinic
   Bug fixes: B1 browser-only validation (silent / English) now shows a Chinese message in the form; B2 next visit earlier
   than the record date was accepted; B3 future diary / fund dates got a vague message. */
const B19_MOODS={'🥰':'happy','🌿':'calm','🎾':'playful','😴':'tired','💛':'other'};
const B19_KINDS={'就醫':'visit','體重':'weight','疫苗':'vaccine','檢查':'test','其他':'other',Visit:'visit',Weight:'weight',Vaccine:'vaccine',Test:'test',Other:'other'};
function b19Hm(d){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function b19Ymd(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function b19AddMonths(ymd,n){const [y,m,d]=ymd.split('-').map(Number),t=new Date(Date.UTC(y,m-1+n,1)),last=new Date(Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,0)).getUTCDate();t.setUTCDate(Math.min(d,last));return t.toISOString().slice(0,10)}
function b19Box(input,cls,chips){
 if(!input||input.disabled||input.readOnly||input.parentElement?.querySelector(':scope>[data-b19-for="'+input.name+'"]'))return null;
 const box=document.createElement('div');box.className='insight-chips b19-chips '+(cls||'');box.dataset.b19For=input.name;
 for(const [text,value,label] of chips){const c=insightChip(text,label||'','b19Value',value);box.append(c)}
 (input.nextElementSibling?.matches?.('[data-insight-dates]')?input.nextElementSibling:input).after(box);return box}
function b19Set(input,value){if(!input)return;input.value=value;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');b19ClearInvalid(input)}
function b19Enhance(root){
 const sheet=root?.querySelector?.('.modal')||(root?.matches?.('.modal')?root:null);if(!sheet)return;
 for(const form of sheet.querySelectorAll('form')){
  const el=form.elements;
  if(el.next_visit_date){ /* F1 + F2 */
   b19Box(el.next_visit_date,'',[['+2 週','w2'],['+1 個月','m1'],['+3 個月','m3'],['+6 個月','m6'],['+1 年','m12']].map(([t,v])=>[uiCopy(t,t.replace('週','wk').replace('個月','mo').replace('年','yr')),v,uiCopy('下次回診設為記錄日期'+t,'Next visit '+t)]));
   if(el.next_visit_time)b19Box(el.next_visit_time,'',['09:00','10:30','14:00','16:00','19:00'].map(t=>[t,t,uiCopy('時間設為 '+t,'Time '+t)]));
  }
  if(el.start_time&&form.dataset.form==='activityManual')b19Box(el.start_time,'',[[uiCopy('剛剛','Just now'),'0'],[uiCopy('30 分鐘前','30 min ago'),'30'],[uiCopy('1 小時前','1 hr ago'),'60'],[uiCopy('2 小時前','2 hr ago'),'120']].map(([t,v])=>[t,'ago'+v,uiCopy('開始時間設為'+t,'Start '+t)])); /* F3 */
  if(form.dataset.form==='medication'&&el.reminder_time){ /* F4 + F5 */
   const row=el.reminder_time.closest('.time-row');
   if(row&&!row.parentElement.querySelector(':scope>[data-b19-for=med_times]')){const box=document.createElement('div');box.className='insight-chips b19-chips';box.dataset.b19For='med_times';
    for(const [t,v] of [['早 08:00','08:00'],['中 12:00','12:00'],['晚 19:00','19:00'],['睡前 22:00','22:00']])box.append(insightChip(uiCopy(t,v),uiCopy('加入時間 '+v,'Add time '+v),'b19MedTime',v));
    row.after(box)}
   if(el.end_on&&el.start_on)b19Box(el.end_on,'',[[uiCopy('吃 7 天','7 days'),'d7'],[uiCopy('吃 14 天','14 days'),'d14'],[uiCopy('吃 30 天','30 days'),'d30'],[uiCopy('長期（不設結束）','Ongoing'),'clear']]);
  }
  if(form.dataset.form==='routine'&&el.next_due_on)b19Box(el.next_due_on,'',[[uiCopy('今天','Today'),'t0'],[uiCopy('明天','Tomorrow'),'t1'],[uiCopy('下週','Next week'),'t7'],[uiCopy('下個月','Next month'),'tm1']]); /* F6 */
  if(form.dataset.form==='diary'&&el.mood&&el.mood.tagName==='SELECT'&&!form.querySelector('[data-b19-moods]')){ /* F7 */
   const box=document.createElement('div');box.className='b19-seg b19-moods';box.dataset.b19Moods='';box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('今天的心情','Mood'));
   for(const o of el.mood.options){const b=document.createElement('span');b.setAttribute('role','button');b.tabIndex=0;b.className='b19-seg-btn';b.dataset.b19Pick='mood';b.dataset.value=o.value;b.dataset.mood=o.value;b.textContent=o.text;b.setAttribute('aria-pressed',String(o.value===el.mood.value));box.append(b)}
   el.mood.before(box);el.mood.classList.add('b19-synced');el.mood.setAttribute('aria-hidden','true');el.mood.tabIndex=-1}
  if(['health','healthEdit'].includes(form.dataset.form)&&el.kind&&el.kind.tagName==='SELECT'&&!form.querySelector('[data-b19-kinds]')){ /* F8 */
   const box=document.createElement('div');box.className='b19-seg b19-kinds';box.dataset.b19Kinds='';box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('紀錄類型','Record type'));
   for(const o of el.kind.options){const b=document.createElement('span');b.setAttribute('role','button');b.tabIndex=0;b.className='b19-seg-btn';b.dataset.b19Pick='kind';b.dataset.value=o.value;b.dataset.kind=o.value;b.textContent=o.text;b.setAttribute('aria-pressed',String(o.value===el.kind.value));box.append(b)}
   el.kind.before(box);el.kind.classList.add('b19-synced');el.kind.setAttribute('aria-hidden','true');el.kind.tabIndex=-1}
  if(form.dataset.form==='quickWeight'&&el.weight_value&&!form.querySelector('[data-b19-weight]')){ /* F9 */
   const out=document.createElement('p');out.className='caption b19-weight';out.dataset.b19Weight='';out.setAttribute('aria-live','polite');
   (el.weight_value.parentElement.querySelector(':scope>[data-quick-for]')||el.weight_value).after(out);b19WeightNote(form)}
  if(el.clinic_phone&&!form.querySelector('[data-b19-call]')){ /* F16 */
   const a=document.createElement('a');a.className='mini-button b19-call';a.dataset.b19Call='';a.hidden=true;a.textContent=uiCopy('📞 撥打這個電話','📞 Call');el.clinic_phone.after(a);b19CallLink(el.clinic_phone)}
  if(form.dataset.form==='fund'&&el.kind?.value==='expense'&&!form.dataset.b19Cat){ /* F14 */
   form.dataset.b19Cat='1';const last=b19LastCategory();
   if(last){const r=[...form.querySelectorAll('input[name=category]')].find(r=>r.value===last);if(r){r.checked=true;r.dispatchEvent(new Event('change',{bubbles:true}))}}
  }
 }
}
function b19WeightNote(form){
 const out=form.querySelector('[data-b19-weight]');if(!out)return;
 const rows=weightRecords(),last=rows[rows.length-1];
 if(!last){out.textContent=uiCopy('這是第一筆體重紀錄。','This is the first weight entry.');out.dataset.trend='';return}
 let now=null;try{const v=String(form.elements.weight_value.value||'').trim();if(v)now=parseWeight(b12Digits(v),form.elements.weight_unit?.value||'kg')}catch(e){now=null}
 const base=uiCopy('上次 '+weightNumber(last.weight_kg)+' kg（'+last.occurred_on+'）','Last '+weightNumber(last.weight_kg)+' kg ('+last.occurred_on+')');
 if(!(now>0)){out.textContent=base;out.dataset.trend='';return}
 const diff=Math.round((now-Number(last.weight_kg))*100)/100;
 out.dataset.trend=diff>0?'up':diff<0?'down':'same';
 out.textContent=base+uiCopy(diff===0?'，和上次一樣':'，這次 '+(diff>0?'+':'−')+weightNumber(Math.abs(diff))+' kg',diff===0?', same as last time':', '+(diff>0?'+':'−')+weightNumber(Math.abs(diff))+' kg');
}
function b19CallLink(input){const a=input.parentElement?.querySelector(':scope>[data-b19-call]');if(!a)return;const n=String(input.value||'').replace(/[^\d+#*]/g,'');const ok=n.replace(/\D/g,'').length>=6;a.hidden=!ok;if(ok)a.href='tel:'+n;else a.removeAttribute('href')}
function b19CatKey(){return 'pawdays-last-category:'+JSON.stringify([meta.mode,meta.user?.id||'',currentPet()?.id||''])}
function b19LastCategory(){try{return localStorage.getItem(b19CatKey())||''}catch(e){return ''}}
document.addEventListener('input',event=>{const t=event.target;if(t?.name==='weight_value'||t?.name==='weight_unit'){const f=t.closest('form[data-form=quickWeight]');if(f)b19WeightNote(f)}if(t?.name==='clinic_phone')b19CallLink(t);if(t?.matches?.('.b19-invalid'))b19ClearInvalid(t)});
document.addEventListener('change',event=>{const t=event.target;if(t?.name==='weight_unit'){const f=t.closest('form[data-form=quickWeight]');if(f)b19WeightNote(f)}
 if(t?.matches?.('select.b19-synced')){const box=t.form?.querySelector(t.name==='mood'?'[data-b19-moods]':'[data-b19-kinds]');box?.querySelectorAll('[data-b19-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===t.value)))}
 if(t?.matches?.('.b19-invalid'))b19ClearInvalid(t)});
document.addEventListener('keydown',event=>{const t=event.target;if(t?.classList?.contains('b19-seg-btn')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-b19-value],[data-b19-med-time],[data-b19-pick],[data-b19-top]');if(!t)return;
 if(t.dataset.b19Top!==undefined){$('screen')?.scrollTo?.({top:0,behavior:'smooth'});window.scrollTo?.({top:0,behavior:'smooth'});return}
 const form=t.closest('form');if(!form)return;const el=form.elements;
 if(t.dataset.b19Pick){const sel=el[t.dataset.b19Pick];if(sel){b19Set(sel,t.dataset.value)}return}
 if(t.dataset.b19MedTime!==undefined){const v=t.dataset.b19MedTime,slots=['reminder_time','time2','time3'].map(n=>el[n]).filter(Boolean);
  if(slots.some(s=>s.value===v)){toast(uiCopy(v+' 已經在時間裡了',v+' is already set'));return}
  const empty=slots.find(s=>!s.value);if(!empty){toast(uiCopy('最多 3 個時間；請先清掉一個','Up to 3 times; clear one first'),'warning');return}
  b19Set(empty,v);return}
 const name=t.closest('[data-b19-for]')?.dataset.b19For,input=name&&el[name],v=t.dataset.b19Value;if(!input)return;
 if(name==='next_visit_date'){const base=validDate(el.occurred_on?.value||'')?el.occurred_on.value:localDate();b19Set(input,v==='w2'?addDays(base,14):b19AddMonths(base,Number(v.slice(1))));return}
 if(name==='end_on'){if(v==='clear'){b19Set(input,'');return}const start=validDate(el.start_on?.value||'')?el.start_on.value:localDate();b19Set(input,addDays(start,Number(v.slice(1))-1));return}
 if(name==='next_due_on'){const today=localDate();b19Set(input,v==='tm1'?b19AddMonths(today,1):addDays(today,Number(v.slice(1))));return}
 if(name==='start_time'&&v.startsWith('ago')){const d=new Date(Date.now()-Number(v.slice(3))*60000);b19Set(input,b19Hm(d));if(el.occurred_on&&!el.occurred_on.readOnly)b19Set(el.occurred_on,b19Ymd(d));return}
 b19Set(input,v)});
/* B1: when the browser blocks a submit for a min/max/step/required rule, say why in Chinese inside the form and mark the field. */
function b19ClearInvalid(input){input.classList.remove('b19-invalid');input.removeAttribute('aria-invalid')}
function b19Reason(e){
 const label=(e.labels?.[0]?.textContent||e.getAttribute('aria-label')||e.name||'').replace(/（.*?）/g,'').trim(),v=e.validity,date=e.type==='date';
 if(v.valueMissing)return uiCopy('請填寫「'+label+'」','Please fill in "'+label+'"');
 if(v.rangeOverflow)return date?uiCopy('「'+label+'」'+(e.max===localDate()?'不能晚於今天（'+e.max+'）':'不能晚於 '+e.max),'"'+label+'" cannot be after '+e.max):uiCopy('「'+label+'」最多 '+e.max,'"'+label+'" is at most '+e.max);
 if(v.rangeUnderflow)return date?uiCopy('「'+label+'」不能早於 '+e.min,'"'+label+'" cannot be before '+e.min):uiCopy('「'+label+'」至少要 '+e.min,'"'+label+'" must be at least '+e.min);
 if(v.stepMismatch)return uiCopy('「'+label+'」請輸入'+(Number(e.step||1)>=1?'整數':'有效的數值'),'"'+label+'" needs a whole number');
 if(v.badInput||v.typeMismatch||v.patternMismatch)return uiCopy('「'+label+'」的格式不正確','"'+label+'" has the wrong format');
 return e.validationMessage||uiCopy('請檢查這個欄位','Please check this field')}
document.addEventListener('invalid',event=>{
 const e=event.target,form=e?.form;if(!form||!form.closest('.modal'))return;
 e.classList.add('b19-invalid');e.setAttribute('aria-invalid','true');
 if(form.dataset.b19InvalidShown==='1')return;form.dataset.b19InvalidShown='1';queueMicrotask(()=>{delete form.dataset.b19InvalidShown});
 const before=form.querySelector('[data-form-error]')?.textContent||'';
 setTimeout(()=>{if(!form.isConnected)return;let box=form.querySelector('[data-form-error]');const now=box?.textContent.trim()||'';
  if(now&&now!==before.trim())return; /* the app already explained it */
  if(now&&box.dataset.b19Msg!==now)return;
  if(!box){box=document.createElement('p');box.className='form-error b19-form-error';box.dataset.formError='';box.setAttribute('role','alert');form.append(box)}
  const msg=b19Reason(e);box.textContent=msg;box.dataset.b19Msg=msg;box.hidden=false;e.scrollIntoView?.({block:'center'})},0)},true);
/* B2 + B3: clear messages for dates the app would refuse or should not accept. */
const b19BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 const el=form.elements,kind=form.dataset.form,today=localDate();
 if(['health','healthEdit'].includes(kind)&&el.next_visit_date?.value&&validDate(el.occurred_on?.value||'')&&el.next_visit_date.value<el.occurred_on.value){el.next_visit_date.focus();throw Error(uiCopy('下次回診日期不能早於這次紀錄的日期（'+el.occurred_on.value+'）','Next visit cannot be before this record ('+el.occurred_on.value+')'))}
 if(['diary','diaryEdit','fund','fundEdit'].includes(kind)&&validDate(el.occurred_on?.value||'')&&el.occurred_on.value>today){el.occurred_on.focus();throw Error(uiCopy('日期不能是未來的日子（最晚 '+today+'）','The date cannot be in the future (latest '+today+')'))}
 const cat=kind==='fund'&&el.kind?.value==='expense'?[...form.querySelectorAll('input[name=category]')].find(r=>r.checked)?.value:'';
 const r=await b19BaseSubmit.call(this,form,submitter);
 if(cat&&!document.body.contains(form))try{localStorage.setItem(b19CatKey(),cat)}catch(e){}
 return r};
/* F10 birthday countdown, F11 month vs last month, F12/F13 colours, F15 back to top. */
function b19Birthday(p){
 if(!p?.birthday||!validDate(p.birthday))return null;const today=localDate(),[,m,d]=p.birthday.split('-');let y=Number(today.slice(0,4));
 let next=y+'-'+m+'-'+(m==='02'&&d==='29'&&!(y%4===0&&(y%100!==0||y%400===0))?'28':d);if(next<today){y++;next=y+'-'+m+'-'+(m==='02'&&d==='29'&&!(y%4===0&&(y%100!==0||y%400===0))?'28':d)}
 return Math.round((Date.parse(next+'T00:00:00Z')-Date.parse(today+'T00:00:00Z'))/864e5)}
function b19Screen(){
 const screen=$('screen');if(!screen)return;const p=currentPet();
 if(meta.tab==='home'&&p){const card=screen.querySelector('.pet-overview .hero > div');const n=b19Birthday(p);
  if(card&&n!==null&&n<=30&&!card.querySelector('[data-b19-birthday]')){const b=document.createElement('p');b.className='b19-birthday';b.dataset.b19Birthday=String(n);b.textContent=n===0?uiCopy('🎂 今天是 '+p.name+' 的生日！','🎂 Happy birthday, '+p.name+'!'):uiCopy('🎂 再 '+n+' 天就是 '+p.name+' 的生日','🎂 '+n+' days to '+p.name+"'s birthday");card.querySelector('h2')?.after(b)}}
 if(meta.tab==='diary')for(const e of screen.querySelectorAll('.entry:not([data-b19-mood])')){const em=e.querySelector('.entry-emoji')?.textContent.trim();const m=B19_MOODS[em];if(m)e.dataset.b19Mood=m}
 if(meta.tab==='health')for(const e of screen.querySelectorAll('.entry:not([data-b19-kind])')){const t=e.querySelector('.entry-text strong')?.textContent||'';const k=B19_KINDS[t.split(' · ')[0].trim()];if(k)e.dataset.b19Kind=k}
 if(!document.querySelector('[data-b19-top]')){const b=document.createElement('button');b.type='button';b.className='b19-top';b.dataset.b19Top='';b.hidden=true;b.setAttribute('aria-label',uiCopy('回到最上面','Back to top'));b.textContent='↑';document.body.append(b)}
}
/* A short timer, not requestAnimationFrame, so this never competes with other code that schedules animation frames. */
let b19TopTimer=0;function b19TopCheck(){clearTimeout(b19TopTimer);b19TopTimer=setTimeout(()=>{const b=document.querySelector('[data-b19-top]');if(!b)return;const sc=$('screen'),y=Math.max(sc?.scrollTop||0,window.scrollY||0);const hide=!(y>1200)||!!document.querySelector('.modal');if(b.hidden!==hide)b.hidden=hide},60)}
document.addEventListener('scroll',b19TopCheck,true);
function b19MonthLine(){
 const now=localDate(),cur=now.slice(0,7),prev=b19AddMonths(now.slice(0,8)+'01',-1).slice(0,7),sum=k=>insightExpenses().filter(r=>String(r.occurred_on).slice(0,7)===k).reduce((s,r)=>s+Number(r.amount_minor||0),0);
 const a=sum(cur),b=sum(prev);if(!a&&!b)return '';
 const diff=a-b,tone=diff>0?'up':diff<0?'down':'same';
 const tail=!b?uiCopy('（上月沒有支出）','(no spending last month)'):diff===0?uiCopy('，和上月一樣',' — same as last month'):uiCopy('，比上月'+(diff>0?'多 ':'少 ')+formatMoney(Math.abs(diff)),' — '+formatMoney(Math.abs(diff))+(diff>0?' more':' less')+' than last month');
 return '<p class="b19-month" data-b19-month data-trend="'+tone+'">'+(diff>0?'↑ ':diff<0?'↓ ':'＝ ')+esc(uiCopy('本月支出 '+formatMoney(a)+'・上月 '+formatMoney(b),'This month '+formatMoney(a)+' · last month '+formatMoney(b))+tail)+'</p>'}
const b19FundPanel=insightFundPanel;insightFundPanel=function(){const h=b19FundPanel();try{const line=b19MonthLine();return line?h.replace('</h3>','</h3>'+line):h}catch(e){insightReport(e);return h}};
const b19BasePaint=b13Paint;
b13Paint=function(root){b19BasePaint(root);try{b19Enhance(document.body);b19Screen();if(!!document.querySelector('.modal')!==b19ModalOpen){b19ModalOpen=!b19ModalOpen;b19TopCheck()}}catch(e){insightReport(e)}};
let b19ModalOpen=false;
(function(){if(document.getElementById('b19-styles'))return;const s=document.createElement('style');s.id='b19-styles';
 s.textContent=':root{--b19-happy:#d9467a;--b19-calm:#3f8a5a;--b19-playful:#d27a1e;--b19-tired:#5a72a3;--b19-other:#b8901a;--b19-visit:#c0563f;--b19-weight:#3a74b3;--b19-vaccine:#2f8a5f;--b19-test:#7d52b5;--b19-ok:#2f7d4f;--b19-up:#b5651d;--b19-down:#2e6aa8;--b19-bad:#c0392b}'+
  '[data-theme=dark]{--b19-happy:#ff8fb5;--b19-calm:#8fd3a5;--b19-playful:#ffb46b;--b19-tired:#a9bbe6;--b19-other:#f0cd63;--b19-visit:#ff9f8a;--b19-weight:#8fbff0;--b19-vaccine:#86dcae;--b19-test:#c8a6f5;--b19-up:#ffb874;--b19-down:#8fbff0;--b19-bad:#ff9e94}'+
  'select.b19-synced.b19-synced{position:absolute!important;width:1px!important;height:1px!important;min-height:0!important;padding:0!important;margin:-1px!important;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);border:0!important;white-space:nowrap}'+
  '.b19-seg.b19-seg{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px}.b19-seg-btn.b19-seg-btn{min-height:44px;min-width:44px;padding:6px 12px;border-radius:999px;border:1.5px solid var(--line,#d8d2c4);background:var(--surface,#fff);color:inherit;font:inherit;font-size:.95rem;cursor:pointer}'+
  '.b19-seg-btn.b19-seg-btn[aria-pressed=true]{border-color:currentColor;font-weight:700;box-shadow:inset 0 0 0 1.5px currentColor}'+
  '.b19-seg-btn[data-mood=happy]{color:var(--b19-happy)}.b19-seg-btn[data-mood=calm]{color:var(--b19-calm)}.b19-seg-btn[data-mood=playful]{color:var(--b19-playful)}.b19-seg-btn[data-mood=tired]{color:var(--b19-tired)}.b19-seg-btn[data-mood=other]{color:var(--b19-other)}'+
  '.b19-seg-btn[data-kind=visit]{color:var(--b19-visit)}.b19-seg-btn[data-kind=weight]{color:var(--b19-weight)}.b19-seg-btn[data-kind=vaccine]{color:var(--b19-vaccine)}.b19-seg-btn[data-kind=test]{color:var(--b19-test)}'+
  '.entry.entry[data-b19-mood],.entry.entry[data-b19-kind]{border-left:4px solid var(--b19-c,transparent);padding-left:10px}'+
  '.entry[data-b19-mood=happy]{--b19-c:var(--b19-happy)}.entry[data-b19-mood=calm]{--b19-c:var(--b19-calm)}.entry[data-b19-mood=playful]{--b19-c:var(--b19-playful)}.entry[data-b19-mood=tired]{--b19-c:var(--b19-tired)}.entry[data-b19-mood=other]{--b19-c:var(--b19-other)}'+
  '.entry[data-b19-kind=visit]{--b19-c:var(--b19-visit)}.entry[data-b19-kind=weight]{--b19-c:var(--b19-weight)}.entry[data-b19-kind=vaccine]{--b19-c:var(--b19-vaccine)}.entry[data-b19-kind=test]{--b19-c:var(--b19-test)}.entry[data-b19-kind=other]{--b19-c:#9a958a}'+
  '.b19-weight[data-trend=up],.b19-month[data-trend=up]{color:var(--b19-up)}.b19-weight[data-trend=down],.b19-month[data-trend=down]{color:var(--b19-down)}.b19-month.b19-month{margin:0 0 8px;font-weight:600;font-variant-numeric:tabular-nums}'+
  '.b19-birthday.b19-birthday{margin:2px 0 6px;font-weight:700;color:var(--b19-happy)}'+
  '.b19-call.b19-call{display:inline-flex;align-items:center;min-height:44px;margin:6px 0;text-decoration:none}.b19-call[hidden]{display:none}'+
  '.b19-invalid.b19-invalid{border-color:var(--b19-bad)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--b19-bad) 30%,transparent)}.b19-form-error.b19-form-error{color:var(--b19-bad);font-weight:600;margin:8px 0 0}'+
  '.b19-top.b19-top{position:fixed;left:16px;bottom:calc(96px + env(safe-area-inset-bottom,0px));width:48px;height:48px;border-radius:50%;border:0;background:#416b54;color:#fff;font-size:1.3rem;box-shadow:0 4px 14px rgba(0,0,0,.2);z-index:40;cursor:pointer}.b19-top[hidden]{display:none}';
 document.head.append(s)})();
/* Claude batch 20 (2026-11-07, owner feedback round):
   F1 lost poster: main photo = profile photo / album photo / phone photo
   F2 lost poster: up to 4 feature photos (album or phone)   F3 a short caption per feature photo
   F4 lost poster: five header colours                        F5 feature quick words
   F6 lost poster: choose whether the chip number is printed
   F7 vet pack: observations listed per day as 週幾 日期（狀態）次數、外觀
   F8 vet pack: quick words for 主要狀況                       F9 vet pack: quick picks for 從什麼時候開始
   F10 vet pack: 近 3／7／14 天 range picks                    F11 appearance: live preview, restored on cancel
   F12 appearance: 加強對比 option (device only)               F13 remaining-character counters on long single-line fields
   F14 phone fields tidy into 0912-345-678 / 02-1234-5678 on leaving the field
   F15 required fields marked 「必填」 (CSS only, label text unchanged)                        F16 lost poster: contact-name quick picks (emergency contact／主人／家人)
   B1 batch-19 colour buttons were unreadable in dark mode (light text on a white pill) and too faint in light mode
   B2 「編輯毛孩資料」/「緊急／走失」 blended into the pet card in every theme
   B3 outline / secondary / small buttons, ✕ and input borders nearly invisible in several of the 20 theme combinations
   B4 two text lines (month comparison, walk greeting) under 4.5:1 contrast
   Photos picked for the poster stay in memory only: nothing is saved or uploaded. */
const B20_POSTER_COLORS=[['red','#b4412f','紅'],['orange','#a34a0c','橘'],['blue','#1d4f91','藍'],['green','#2f6b45','綠'],['ink','#26382e','深灰']];
const B20_FEATURE_WORDS=['有戴項圈','有晶片','已結紮','怕生，請勿追趕','請勿餵食','親人','膽小會躲起來'];
const b20Poster={main:'avatar',mainMedia:null,mainFile:null,feats:[],color:'red',chip:true,petId:null};
function b20PosterReset(p){for(const f of b20Poster.feats)if(f.url&&f.file)try{URL.revokeObjectURL(f.url)}catch(e){}if(b20Poster.mainFile?.url)try{URL.revokeObjectURL(b20Poster.mainFile.url)}catch(e){}Object.assign(b20Poster,{main:'avatar',mainMedia:null,mainFile:null,feats:[],color:'red',chip:true,petId:p?.id||null})}
function b20AlbumPhotos(){const p=currentPet();return galleryAssets().filter(m=>m.pet_id===p?.id&&meta.photoUrls?.[m.id]).slice(0,12)}
function b20Span(text,data,cls='mini-button b20-pick'){const b=document.createElement('span');b.className=cls;b.setAttribute('role','button');b.tabIndex=0;Object.entries(data).forEach(([k,v])=>b.dataset[k]=v);b.textContent=text;return b}
function b20PosterUi(form){
 if(form.querySelector('[data-b20-poster]'))return;const p=currentPet();if(b20Poster.petId!==p?.id)b20PosterReset(p);
 const box=document.createElement('section');box.className='b20-poster';box.dataset.b20Poster='';
 const chip=p?.profile_details?.emergency?.chip;
 box.innerHTML='<p class="field">'+esc(uiCopy('主照片','Main photo'))+'</p><div class="b20-seg" role="group" data-b20-main-group></div><div class="b20-album" data-b20-album hidden></div><input type="file" accept="image/*" data-b20-main-file hidden>'+
  '<p class="field">'+esc(uiCopy('特徵照片（最多 4 張，可留空）','Feature photos (up to 4, optional)'))+'</p><div class="b20-feats" data-b20-feats></div><div class="b20-row"><input type="file" accept="image/*" multiple data-b20-feat-file hidden></div>'+
  '<p class="field">'+esc(uiCopy('海報顏色','Poster colour'))+'</p><div class="b20-seg" role="group" data-b20-colors></div>'+
  (chip?'<label class="b20-check"><input type="checkbox" data-b20-chip'+(b20Poster.chip?' checked':'')+'> '+esc(uiCopy('海報上顯示晶片號碼','Show chip number'))+'</label>':'')+
  '<p class="smallprint">'+esc(uiCopy('照片只用來產生這張海報，不會保存或上傳。','Photos are only used for this poster; nothing is saved or uploaded.'))+'</p>';
 const main=box.querySelector('[data-b20-main-group]');
 [['avatar',uiCopy('大頭照','Profile')],['album',uiCopy('從相簿選','From album')],['phone',uiCopy('從手機選','From phone')]].forEach(([k,t])=>main.append(b20Span(t,{b20Main:k},'b20-opt')));
 const colors=box.querySelector('[data-b20-colors]');B20_POSTER_COLORS.forEach(([k,c,t])=>{const s=b20Span(t,{b20Color:k},'b20-opt b20-color');s.style.setProperty('--b20-swatch',c);colors.append(s)});
 const feats=form.querySelector('[name=lost_features]');
 if(feats){const words=document.createElement('div');words.className='insight-chips b20-words';words.dataset.b20Words='';B20_FEATURE_WORDS.forEach(w=>words.append(b20Span(w,{b20Word:w})));feats.after(words)}
 const nm=form.querySelector('[name=lost_name]'),who=String(p?.profile_details?.emergency?.contact_name||'').trim();
 if(nm&&!form.querySelector('[data-b20-names]')){const n=document.createElement('div');n.className='insight-chips';n.dataset.b20Names='';[...new Set([who,uiCopy('主人','Owner'),uiCopy('家人','Family')].filter(x=>x&&x.length<=20))].forEach(x=>n.append(b20Span(x,{b20Name:x})));nm.after(n)}
 form.querySelector('button[type=submit]')?.before(box);b20PosterPaint(form)}
function b20PosterPaint(form){
 const box=form.querySelector('[data-b20-poster]');if(!box)return;
 box.querySelectorAll('[data-b20-main]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.b20Main===b20Poster.main)));
 box.querySelectorAll('[data-b20-color]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.b20Color===b20Poster.color)));
 const album=box.querySelector('[data-b20-album]'),mode=box.dataset.albumFor||'';
 album.hidden=!mode;album.innerHTML='';
 if(mode){const list=b20AlbumPhotos();if(!list.length)album.innerHTML='<p class="caption">'+esc(uiCopy('相簿裡還沒有已載入的照片，可改用「從手機選」。','No album photos loaded yet — use "From phone".'))+'</p>';
  for(const m of list){const on=mode==='main'?b20Poster.mainMedia===m.id:b20Poster.feats.some(f=>f.media===m.id);const b=b20Span('',{b20Album:m.id},'b20-thumb');b.setAttribute('aria-pressed',String(on));b.setAttribute('aria-label',uiCopy('照片 '+(m.taken_on||String(m.created_at||'').slice(0,10)),'Photo'));const img=document.createElement('img');img.src=meta.photoUrls[m.id];img.alt='';b.append(img);album.append(b)}
  const done=b20Span(uiCopy('完成','Done'),{b20AlbumDone:'1'});album.append(done)}
 const feats=box.querySelector('[data-b20-feats]');feats.innerHTML='';
 b20Poster.feats.forEach((f,i)=>{const row=document.createElement('div');row.className='b20-feat';row.innerHTML='<img alt="" src="'+esc(f.url)+'"><input class="input" maxlength="12" data-b20-caption="'+i+'" placeholder="'+esc(uiCopy('說明，例如：右耳缺口','Caption, e.g. notch in right ear'))+'" value="'+esc(f.caption||'')+'" aria-label="'+esc(uiCopy('特徵照片 '+(i+1)+' 說明','Feature photo '+(i+1)+' caption'))+'">';row.append(b20Span(uiCopy('移除','Remove'),{b20Remove:String(i)},'mini-button b20-remove'));feats.append(row)});
 if(b20Poster.feats.length<4){const add=document.createElement('div');add.className='b20-row';add.append(b20Span(uiCopy('＋ 從手機加入','＋ From phone'),{b20FeatPhone:'1'}),b20Span(uiCopy('＋ 從相簿加入','＋ From album'),{b20FeatAlbum:'1'}));feats.append(add)}
 const st=box.querySelector('[data-b20-main-status]')||Object.assign(document.createElement('p'),{className:'caption'});st.dataset.b20MainStatus='';
 st.textContent=b20Poster.main==='album'&&b20Poster.mainMedia?uiCopy('已選相簿照片','Album photo selected'):b20Poster.main==='phone'&&b20Poster.mainFile?uiCopy('已選手機照片：'+b20Poster.mainFile.name,'Phone photo: '+b20Poster.mainFile.name):b20Poster.main==='avatar'?uiCopy('使用大頭照','Using profile photo'):uiCopy('還沒選照片，會先用大頭照','No photo yet — the profile photo is used');
 box.querySelector('[data-b20-main-group]').after(st)}
function b20AddFeatFiles(files,form){for(const f of [...files]){if(b20Poster.feats.length>=4)break;if(!String(f.type||'').startsWith('image/'))continue;b20Poster.feats.push({file:f,url:URL.createObjectURL(f),caption:''})}b20PosterPaint(form)}
document.addEventListener('click',event=>{
 const t=event.target.closest?.('[data-b20-main],[data-b20-color],[data-b20-word],[data-b20-name],[data-b20-album],[data-b20-album-done],[data-b20-remove],[data-b20-feat-phone],[data-b20-feat-album]');if(!t)return;
 const form=t.closest('form[data-form=lostPoster]');if(!form)return;const box=form.querySelector('[data-b20-poster]');event.preventDefault();
 if(t.dataset.b20Main){b20Poster.main=t.dataset.b20Main;box.dataset.albumFor=t.dataset.b20Main==='album'?'main':'';if(t.dataset.b20Main==='phone')box.querySelector('[data-b20-main-file]').click()}
 else if(t.dataset.b20Color)b20Poster.color=t.dataset.b20Color;
 else if(t.dataset.b20Word){const ta=form.querySelector('[name=lost_features]');const cur=ta.value.trim();if(!cur.includes(t.dataset.b20Word)){const next=cur?cur+'、'+t.dataset.b20Word:t.dataset.b20Word;if(next.length<=120){ta.value=next;ta.dispatchEvent(new Event('input',{bubbles:true}))}}return}
 else if(t.dataset.b20Name){const nm=form.querySelector('[name=lost_name]');nm.value=t.dataset.b20Name;nm.dispatchEvent(new Event('input',{bubbles:true}));return}
 else if(t.dataset.b20Album){const id=t.dataset.b20Album;if(box.dataset.albumFor==='main'){b20Poster.mainMedia=id;b20Poster.main='album'}else{const i=b20Poster.feats.findIndex(f=>f.media===id);if(i>=0)b20Poster.feats.splice(i,1);else if(b20Poster.feats.length<4)b20Poster.feats.push({media:id,url:meta.photoUrls[id],caption:''})}}
 else if(t.dataset.b20AlbumDone)box.dataset.albumFor='';
 else if(t.dataset.b20Remove){const [f]=b20Poster.feats.splice(Number(t.dataset.b20Remove),1);if(f?.file)try{URL.revokeObjectURL(f.url)}catch(e){}}
 else if(t.dataset.b20FeatPhone){box.querySelector('[data-b20-feat-file]').click();return}
 else if(t.dataset.b20FeatAlbum)box.dataset.albumFor='feat';
 b20PosterPaint(form)});
document.addEventListener('change',event=>{const t=event.target,form=t.closest?.('form[data-form=lostPoster]');if(!form)return;
 if(t.matches('[data-b20-main-file]')){const f=t.files?.[0];if(f&&String(f.type||'').startsWith('image/')){if(b20Poster.mainFile?.url)try{URL.revokeObjectURL(b20Poster.mainFile.url)}catch(e){}b20Poster.mainFile={file:f,name:f.name,url:URL.createObjectURL(f)};b20Poster.main='phone'}t.value='';b20PosterPaint(form)}
 else if(t.matches('[data-b20-feat-file]')){b20AddFeatFiles(t.files||[],form);t.value=''}
 else if(t.matches('[data-b20-chip]'))b20Poster.chip=t.checked});
document.addEventListener('input',event=>{const t=event.target;if(t.matches?.('[data-b20-caption]')){const f=b20Poster.feats[Number(t.dataset.b20Caption)];if(f)f.caption=t.value.slice(0,12)}});
async function b20LoadImage(item){
 const race=work=>Promise.race([work.catch(()=>null),new Promise(r=>setTimeout(()=>r(null),6000))]);
 if(item?.file)return race(cardDecode(item.file));if(item?.media)return race(cardPhoto({avatar_media_id:item.media}));return null}
const b20BasePosterForm=lostPosterForm;
lostPosterForm=function(){const r=b20BasePosterForm.apply(this,arguments);const p=currentPet();if(b20Poster.petId!==p?.id)b20PosterReset(p);const f=document.querySelector('form[data-form=lostPoster]');if(f){const n=f.querySelector('.smallprint');if(n)n.innerHTML=esc(uiCopy('以下內容只用來產生這張海報，','These details are only used for this poster and are '))+'<strong>'+esc(uiCopy('不會保存','not saved'))+'</strong>'+esc(uiCopy('。照片可用大頭照、相簿或手機照片。','. Use the profile photo, an album photo or one from your phone.'));b20PosterUi(f)}return r};
const b20BasePoster=lostPoster;
lostPoster=function(form){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');const v=lostPosterValues(Object.fromEntries(new FormData(form)));
 const chip=b20Poster.chip!==false?p.profile_details?.emergency?.chip:'',color=(B20_POSTER_COLORS.find(c=>c[0]===b20Poster.color)||B20_POSTER_COLORS[0])[1];
 const feats=b20Poster.feats.slice(0,4).map(f=>({...f})),mainItem=b20Poster.main==='album'&&b20Poster.mainMedia?{media:b20Poster.mainMedia}:b20Poster.main==='phone'&&b20Poster.mainFile?{file:b20Poster.mainFile.file}:null;
 return cardShow('走失協尋海報',async withPhoto=>{
  let img=null;if(withPhoto){img=mainItem?await b20LoadImage(mainItem):null;if(!img)img=await cardPhoto(p)}
  const pics=withPhoto?await Promise.all(feats.map(b20LoadImage)):[],has=feats.length>0;
  const c=document.createElement('canvas');c.width=1080;c.height=2200;const ctx=c.getContext('2d');
  ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,1080,2200);ctx.fillStyle=color;ctx.fillRect(0,0,1080,190);
  cardText(ctx,'協尋毛孩',540,34,{size:96,weight:900,color:'#fff',align:'center'});
  const size=has?500:600,top=has?220:230;cardDrawPhoto(ctx,img,p,(1080-size)/2,top,size,false);
  let y=top+size+30;
  if(has){const n=feats.length,w=n>3?230:260,gap=20,x0=(1080-(n*w+(n-1)*gap))/2;
   feats.forEach((f,i)=>{const x=x0+i*(w+gap),pic=pics[i];ctx.save();cardRound(ctx,x,y,w,w,w*.1);ctx.fillStyle='#e8f0e8';ctx.fill();ctx.clip();const iw=pic?(pic.naturalWidth||pic.width||0):0,ih=pic?(pic.naturalHeight||pic.height||0):0;if(iw&&ih){const s=Math.min(iw,ih);ctx.drawImage(pic,(iw-s)/2,(ih-s)/2,s,s,x,y,w,w)}ctx.restore();
    ctx.strokeStyle=color;ctx.lineWidth=5;cardRound(ctx,x,y,w,w,w*.1);ctx.stroke();
    if(f.caption)cardText(ctx,f.caption,x+w/2,y+w+8,{size:28,weight:700,align:'center',max:w+gap-4})});
   y+=w+(feats.some(f=>f.caption)?78:24)}
  y=cardText(ctx,p.name,540,y,{size:has?76:84,weight:900,align:'center',max:980});
  y=cardText(ctx,petLine(p),540,y+4,{size:34,weight:500,color:'#4d5f53',align:'center',max:980,lines:2});
  y=cardText(ctx,v.date+' 走失　'+v.place,540,y+16,{size:38,weight:700,align:'center',max:980,lines:2});
  if(v.features)y=cardText(ctx,v.features,540,y+10,{size:34,weight:500,align:'center',max:960,lines:has?2:3});
  if(chip)y=cardText(ctx,'晶片 '+chip,540,y+8,{size:32,weight:600,color:'#4d5f53',align:'center'});
  const H=Math.max(1440,Math.ceil(y)+70+190),out=document.createElement('canvas');out.width=1080;out.height=H;const o=out.getContext('2d');o.fillStyle='#fffdfa';o.fillRect(0,0,1080,H);o.drawImage(c,0,0,1080,H-190,0,0,1080,H-190);
  o.fillStyle='#26382e';o.fillRect(0,H-190,1080,190);
  cardText(o,(v.name?v.name+'　':'')+b20Phone(v.phone),540,H-168,{size:72,weight:900,color:'#fff',align:'center',max:1020});
  cardText(o,v.reward||'看到請來電，請勿追趕，謝謝您',540,H-70,{size:34,weight:600,color:'#ffffffd9',align:'center',max:1020});
  return out;
 },'pawdays-lost-'+v.date+'.png','電話與照片只出現在這張圖片，不會保存。張貼前請確認公開電話沒有問題。');
};
/* F7 vet pack: one line per day — 週幾 日期（狀態）次數、外觀. */
function b20Weekday(d){return '週'+WEEKDAY_LABELS[isoWeekday(d)-1]}
function b20DayLine(kind,rows){
 const spec=OBSERVATIONS[kind],d=rows[0].occurred_on;
 const states=[...new Set(rows.map(r=>kind==='appetite'&&r.food_type?r.food_type+' '+observationStatus(r):observationStatus(r)))];
 const known=rows.filter(observationKnown);let tail='';
 if(spec.count){const withCount=known.filter(r=>r.event_count!=null&&r.event_count!=='');const n=withCount.length?withCount.reduce((s,r)=>s+Number(r.event_count||0),0):known.filter(r=>!['none'].includes(r.status)).length;tail=n+' 次'}
 if(spec.unit){const a=known.filter(r=>r.amount!=null&&r.amount!=='');if(a.length)tail=Number(a.reduce((s,r)=>s+Number(r.amount),0).toFixed(2))+' '+spec.unit}
 const all=known.flatMap(r=>Object.values(observationAttributes(r).attrs)).filter(x=>x&&x!=='不確定'),looks=[...new Set(all)].map(x=>rows.length>1?x+' '+all.filter(y=>y===x).length:x);
 return '　'+b20Weekday(d)+' '+shortMd(d)+'（'+states.join('、')+'）'+[tail,...looks].filter(Boolean).join('、')}
const b20BaseBrief=observationBriefLines;
observationBriefLines=function(from=addDays(localDate(),-6),to=localDate()){
 const base=b20BaseBrief(from,to);if(!observationsReady())return base;
 try{
  const total=dayNumber(to)-dayNumber(from)+1,all=observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to);
  const out=[base[0]];
  Object.entries(OBSERVATIONS).forEach(([kind,spec])=>{const rows=all.filter(r=>r.kind===kind);if(!rows.length)return;
   const days=[...new Set(rows.map(r=>r.occurred_on))].sort();
   const known=rows.filter(observationKnown),cnt=spec.count?known.filter(r=>r.event_count!=null&&r.event_count!==''):[];
   out.push('• '+spec.label+'（'+uiCopy(total+' 天中 '+days.length+' 天有記錄',days.length+' of '+total+' days recorded')+(cnt.length?'，共 '+cnt.reduce((s,r)=>s+Number(r.event_count||0),0)+' 次':'')+'）');
   days.forEach(d=>out.push(b20DayLine(kind,rows.filter(r=>r.occurred_on===d))))});
  /* keep the original summary lines that follow the per-item lines (empty items, changed days, notes, footer) */
  base.slice(1).filter(l=>!/^• (食慾|喝水|便便|尿尿|嘔吐|精神)：/.test(l)).forEach(l=>out.push(l));
  return out}catch(e){insightReport(e);return base}};
/* F8–F10 vet pack quick picks. */
const B20_VET_WORDS=['食慾變差','嘔吐','拉肚子','便秘','精神差','咳嗽','皮膚癢','走路怪怪的','喝水變多','體重變化'];
function b20VetUi(modalEl){
 const ta=modalEl.querySelector('#care-handoff-text');if(!ta||modalEl.querySelector('[data-b20-vet]'))return;
 const box=document.createElement('div');box.className='b20-vet';box.dataset.b20Vet='';
 const w=document.createElement('div');w.className='insight-chips';B20_VET_WORDS.forEach(x=>w.append(b20Span(x,{b20Vet:'word',value:x})));
 const s=document.createElement('div');s.className='insight-chips';[['0','今天'],['1','昨天'],['3','3 天前'],['7','1 週前']].forEach(([n,t])=>s.append(b20Span(t,{b20Vet:'since',value:n})));
 box.innerHTML='<p class="field">'+esc(uiCopy('主要狀況（點一下加入）','Main concern (tap to add)'))+'</p>';box.append(w);
 const l=document.createElement('p');l.className='field';l.textContent=uiCopy('從什麼時候開始','Since when');box.append(l,s);ta.before(box);
 const more=modalEl.querySelector('details.batch-more');if(more&&!more.querySelector('[data-b20-range]')){const r=document.createElement('div');r.className='insight-chips';r.dataset.b20Range='';[['3','近 3 天'],['7','近 7 天'],['14','近 14 天']].forEach(([n,t])=>r.append(b20Span(t,{b20Vet:'range',value:n})));more.querySelector('summary')?.after(r)}}
function b20SetLine(ta,prefix,text,mode){const lines=ta.value.split('\n'),i=lines.findIndex(l=>l.startsWith(prefix));if(i<0)return false;const cur=lines[i].slice(prefix.length).trim();
 if(mode==='add'){if(cur.split('、').includes(text))return true;lines[i]=prefix+(cur?cur+'、'+text:text)}else lines[i]=prefix+text;ta.value=lines.join('\n');ta.dispatchEvent(new Event('input',{bubbles:true}));return true}
document.addEventListener('click',event=>{const t=event.target.closest?.('[data-b20-vet]');if(!t||!t.dataset.value)return;const m=t.closest('.modal');const ta=m?.querySelector('#care-handoff-text');if(!ta)return;event.preventDefault();
 if(t.dataset.b20Vet==='word'){b20SetLine(ta,'• 主要狀況：',t.dataset.value,'add');toast(uiCopy('已加入「'+t.dataset.value+'」到主要狀況','Added to main concern'))}
 else if(t.dataset.b20Vet==='since'){const n=Number(t.dataset.value),d=addDays(localDate(),-n);b20SetLine(ta,'• 從什麼時候開始：',b20Weekday(d)+' '+shortMd(d)+(n?' 起，約 '+(n===7?'1 週':n+' 天'):'（今天）'),'set');toast(uiCopy('已填入「從什麼時候開始」','Start date added'))}
 else if(t.dataset.b20Vet==='range'){const to=localDate(),from=addDays(to,-(Number(t.dataset.value)-1));const f=m.querySelector('#vet-from'),e=m.querySelector('#vet-to');if(f&&e){f.value=from;e.value=to;Promise.resolve(handleAction('vetSummaryFilter')).catch(err=>toast(err.message||String(err)))}}});
/* F11 + F12 appearance live preview and stronger contrast. */
function b20ContrastKey(){return 'pawdays-contrast:'+appearanceScope()}
function b20Contrast(){try{return localStorage.getItem(b20ContrastKey())==='high'}catch(e){return false}}
const b20BaseApply=applyAppearance;
applyAppearance=function(){const r=b20BaseApply.apply(this,arguments);if(b20Contrast())document.documentElement.dataset.contrast='high';else delete document.documentElement.dataset.contrast;return r};
let b20Previewing=false;
function b20Preview(form){const mode=form.querySelector('[name=appearance_mode]')?.value,acc=form.querySelector('[name=appearance_accent]:checked')?.value,surf=form.querySelector('[name=appearance_surface]:checked')?.value,hi=form.querySelector('[data-b20-contrast]')?.checked;
 const dark=mode==='dark'||mode==='system'&&window.matchMedia?.('(prefers-color-scheme: dark)').matches,h=document.documentElement;b20Previewing=true;
 h.dataset.theme=dark?'dark':'light';if(acc)h.dataset.accent=acc;if(surf)h.dataset.surface=surf;h.style.colorScheme=dark?'dark':'light';if(hi)h.dataset.contrast='high';else delete h.dataset.contrast}
function b20AppearanceUi(form){if(form.querySelector('[data-b20-contrast]'))return;
 const l=document.createElement('label');l.className='b20-check';l.innerHTML='<input type="checkbox" data-b20-contrast'+(b20Contrast()?' checked':'')+'> '+esc(uiCopy('加強對比（文字更深、外框更明顯）','Stronger contrast (darker text, clearer outlines)'));
 const sample=document.createElement('div');sample.className='b20-sample';sample.dataset.b20Sample='';sample.setAttribute('aria-hidden','true');
 sample.innerHTML='<strong>'+esc(uiCopy('預覽','Preview'))+'</strong><span class="b20-sample-row"><span class="button">'+esc(uiCopy('主要按鈕','Primary'))+'</span><span class="button secondary">'+esc(uiCopy('次要','Secondary'))+'</span><span class="mini-button">'+esc(uiCopy('編輯','Edit'))+'</span></span><span class="caption">'+esc(uiCopy('選了就會先套用；按「取消」或關閉會還原。','Changes preview right away; closing without saving restores them.'))+'</span>';
 const submit=form.querySelector('button[type=submit]');submit?.before(l,sample)}
document.addEventListener('change',event=>{const f=event.target.closest?.('form[data-form=appearance]');if(f)b20Preview(f)});
const b20BaseClose=close;
close=function(){const r=b20BaseClose.apply(this,arguments);if(b20Previewing){b20Previewing=false;applyAppearance()}return r};
const b20BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 if(form?.dataset?.form==='appearance'){const hi=form.querySelector('[data-b20-contrast]')?.checked,key=b20ContrastKey();const r=await b20BaseSubmit.call(this,form,submitter);try{if(hi)localStorage.setItem(key,'high');else localStorage.removeItem(key)}catch(e){}b20Previewing=false;applyAppearance();return r}
 return b20BaseSubmit.call(this,form,submitter)};
/* F13–F16 field helpers. */
function b20Phone(v){const raw=String(v||'').trim();if(!/^\d+$/.test(raw))return raw; /* only digits-only input; keep what the owner typed otherwise */const d=raw.replace(/\D/g,'');
 if(/^09\d{8}$/.test(d))return d.slice(0,4)+'-'+d.slice(4,7)+'-'+d.slice(7);if(/^0[2-8]\d{7,8}$/.test(d)){const a=d.startsWith('037')||d.startsWith('049')||d.startsWith('082')||d.startsWith('089')?3:2;return d.slice(0,a)+'-'+d.slice(a,d.length-4)+'-'+d.slice(-4)}return raw}
document.addEventListener('blur',event=>{const t=event.target;if(t?.matches?.('input[type=tel]')){const n=b20Phone(t.value);if(n!==t.value){t.value=n;t.dispatchEvent(new Event('input',{bubbles:true}))}}},true);
function b20Count(el){const c=el._b20Count;if(!c)return;const n=[...el.value].length,max=Number(el.maxLength);c.textContent=n+' / '+max;c.dataset.near=String(n>=max*.9)}
document.addEventListener('input',event=>{const t=event.target;if(t?.matches?.('[data-b20-counted]'))b20Count(t)});
function b20Fields(root){
 const modalEl=root.querySelector?.('.modal');if(!modalEl)return;
 for(const el of modalEl.querySelectorAll('input[type=text][maxlength]')){if(el.dataset.b20Counted!==undefined||Number(el.maxLength)<40||el.closest('[data-b20-poster]')||el.nextElementSibling?.matches?.('[data-insight-count],[data-b20-count]'))continue;el.dataset.b20Counted='';const c=document.createElement('span');c.className='b20-count';c.dataset.b20Count='';c.setAttribute('aria-hidden','true');let at=el;while(at.nextElementSibling?.matches?.('[data-recent-for]'))at=at.nextElementSibling;at.after(c);el._b20Count=c;b20Count(el)} /* placed after other helpers' chips so their "right after the field" checks still hold */
 for(const el of modalEl.querySelectorAll('input[required],select[required],textarea[required]')){const id=el.id,lab=id?modalEl.querySelector('label[for="'+CSS.escape(id)+'"]'):null;const word=uiCopy('必填','Required');if(lab&&lab.dataset.b20Req!==word)lab.dataset.b20Req=word}
 const vet=modalEl.querySelector('#care-handoff-text');if(vet&&meta.modal==='看診準備包')b20VetUi(modalEl);
 const pf=modalEl.querySelector('form[data-form=lostPoster]');if(pf)b20PosterUi(pf);
 const af=modalEl.querySelector('form[data-form=appearance]');if(af)b20AppearanceUi(af)}
document.addEventListener('keydown',event=>{const t=event.target;if(t?.matches?.('.b20-opt,.b20-pick,.b20-thumb,.b20-remove,[data-b20-vet]')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
const b20BasePaint=b13Paint;
b13Paint=function(root){b20BasePaint(root);try{b20Fields(document.body)}catch(e){insightReport(e)}};
(function(){if(document.getElementById('b20-styles'))return;const s=document.createElement('style');s.id='b20-styles';
 s.textContent=
  /* B1 readable batch-19 colour buttons in light and dark */
  ':root{--b19-happy:#b02f5c;--b19-calm:#2d6a43;--b19-playful:#94500f;--b19-tired:#455b8a;--b19-other:#78600c;--b19-visit:#a3402b;--b19-weight:#2b5f97;--b19-vaccine:#226d49;--b19-test:#673e9e;--b19-up:#94500f;--b19-down:#2b5f97;--b19-bad:#ad2f1f;--b20-edge:color-mix(in srgb,var(--green) 42%,var(--paper));--b20-field:color-mix(in srgb,var(--muted) 62%,var(--paper))}'+
  '[data-theme=dark]{--b19-happy:#ffbdd3;--b19-calm:#9fdcb3;--b19-playful:#ffc38a;--b19-tired:#bccbf0;--b19-other:#f3d77f;--b19-visit:#ffc6ba;--b19-weight:#a7cdf3;--b19-vaccine:#9be4bd;--b19-test:#d6bdf8;--b19-up:#ffc38a;--b19-down:#a7cdf3;--b19-bad:#ffaea6;--b20-edge:color-mix(in srgb,var(--green) 60%,var(--paper));--b20-field:color-mix(in srgb,var(--muted) 70%,var(--paper))}'+
  '[data-theme=dark] .quick-chips.quick-chips.quick-chips.quick-chips [data-insight-amount^="-"]{color:#ffc0b8}'+
  '.b19-seg-btn.b19-seg-btn{background:var(--paper);border-color:var(--b20-edge)}.b19-seg-btn.b19-seg-btn[aria-pressed=true]{background:color-mix(in srgb,currentColor 12%,var(--paper))}'+
  /* B2 pet card buttons stand out on every hero background */
  '.pet-overview .hero .mini-button.mini-button{background:var(--paper);color:var(--green);border:1.5px solid var(--green);box-shadow:none;font-weight:700;padding:9px 13px;margin:2px 4px 2px 0}'+
  /* B3 consistent, visible edges for every button style and field */
  '.button.outline.button.outline,.pet-switch.pet-switch,.account-ctl.account-ctl{border:1.5px solid var(--b20-edge)}'+
  '.button.secondary.button.secondary,.mini-button.mini-button{box-shadow:inset 0 0 0 1px var(--b20-edge)}'+
  '.panel-button.panel-button{border-color:var(--b20-edge)}'+
  '.close.close{box-shadow:inset 0 0 0 1.5px var(--b20-edge)}'+
  '.button.danger.button.danger{box-shadow:inset 0 0 0 1.5px color-mix(in srgb,var(--danger) 55%,var(--paper))}[data-theme=dark] .button.danger.button.danger{box-shadow:inset 0 0 0 1.5px #e8a18a}'+
  '.input.input{border-color:var(--b20-field)}'+
  /* B4 text contrast */
  '.eyeline.eyeline{color:color-mix(in srgb,var(--muted) 75%,var(--ink))}'+
  /* F12 stronger contrast */
  '[data-contrast=high]{--muted:color-mix(in srgb,var(--ink) 82%,var(--paper));--line:color-mix(in srgb,var(--ink) 45%,var(--paper));--b20-edge:var(--green);--b20-field:color-mix(in srgb,var(--ink) 65%,var(--paper))}'+
  '[data-contrast=high] .caption,[data-contrast=high] .smallprint{font-size:12px}'+
  /* poster, vet and field helpers */
  '.b20-seg.b20-seg{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0}.b20-opt.b20-opt{display:inline-flex;align-items:center;gap:6px;min-height:44px;min-width:44px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--b20-edge);background:var(--paper);color:var(--ink);font-weight:600;cursor:pointer}'+
  '.b20-opt[aria-pressed=true]{background:var(--action-bg,var(--green));color:var(--action-ink,#fff);border-color:var(--action-bg,var(--green))}'+
  '.b20-color.b20-color::before{content:"";width:18px;height:18px;border-radius:50%;background:var(--b20-swatch);box-shadow:0 0 0 2px var(--paper)}'+
  '.b20-album.b20-album{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:6px 0}.b20-thumb.b20-thumb{display:block;aspect-ratio:1;border-radius:12px;overflow:hidden;border:3px solid transparent;cursor:pointer;min-height:44px}.b20-thumb img{width:100%;height:100%;object-fit:cover;display:block}.b20-thumb[aria-pressed=true]{border-color:var(--green)}'+
  '.b20-album>.b20-pick{grid-column:1/-1;text-align:center}'+
  '.b20-feat.b20-feat{display:flex;align-items:center;gap:8px;margin:6px 0}.b20-feat img{width:56px;height:56px;border-radius:10px;object-fit:cover;flex-shrink:0}.b20-feat .input{flex:1;min-width:0}'+
  '.b20-row.b20-row{display:flex;flex-wrap:wrap;gap:6px}.b20-pick.b20-pick,.b20-remove.b20-remove{display:inline-flex;align-items:center;justify-content:center;min-height:44px;cursor:pointer}'+
  '.b20-check.b20-check{display:flex;align-items:center;gap:8px;min-height:44px;margin:8px 0;font-size:14px}.b20-check input{width:22px;height:22px}'+
  '.b20-count.b20-count{display:block;text-align:right;font-size:11px;color:var(--muted);margin-top:3px;font-variant-numeric:tabular-nums}.b20-count[data-near=true]{color:var(--b19-bad);font-weight:700}'+
  'label[data-b20-req]::after{content:attr(data-b20-req);display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;font-size:10px;font-weight:700;color:var(--danger);border:1px solid currentColor;vertical-align:1px}'+
  '.b20-vet.b20-vet{margin:6px 0 10px}.b20-sample.b20-sample{display:grid;gap:8px;margin:12px 0;padding:12px;border-radius:14px;background:var(--bg);border:1px solid var(--line)}.b20-sample-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.b20-sample .button{margin:0!important;pointer-events:none}.b20-sample .mini-button{pointer-events:none;display:inline-flex;align-items:center}';
 document.head.append(s)})();
b13Start();
/* Keep the block's completion value non-callable: some test harnesses evaluate app.js as one expression. */
void 0;
/* END GENERATED CLAUDE INSIGHTS */


/* RECORD_REVIEW_GENERATED_BEGIN */
/* PD-05-08, PD-06-04, PD-06-08, PD-08-05, PD-14-04, PD-15-05,
   PD-16-01, PD-16-02, PD-16-03, PD-16-04, PD-16-06,
   PD-12-05, PD-12-06, PD-22-01, PD-22-02, PD-22-03, PD-22-05.
   Read-only record review. No database writes, uploads, clinical assessment or restore. */
const PawDaysRecordReview = (() => {
  'use strict';
  const SOURCES = [
    ['observations', 'health_observations', '日常觀察', 'Observations'],
    ['health', 'health_records', '健康與體重', 'Health and weight'],
    ['medication', 'medication_logs', '實際用藥紀錄', 'Medication logs'],
    ['activity', 'walk_sessions', '活動', 'Activities'],
    ['fund', 'fund_transactions', '基金收支', 'Fund transactions'],
    ['diary', 'diary_entries', '日記', 'Diary']
  ];
  const KINDS = [['appetite','食慾','Appetite'],['water','喝水','Water'],['stool','便便','Stool'],['urine','尿尿','Urine'],['vomit','嘔吐','Vomiting'],['energy','精神','Energy']];
  const KNOWN_STATUS={appetite:['finished','left','refused'],water:['usual','less','more','none'],stool:['formed','soft','liquid','hard','none'],urine:['usual','less','more','none'],vomit:['happened','none'],energy:['usual','lively','tired']};
  const MAX_ROWS = 10000, MAX_DAYS = 366, MAX_BYTES = 2 * 1024 * 1024, PAGE = 20;
  const cv = (zh,en) => typeof uiCopy === 'function' ? uiCopy(zh,en) : zh;
  const text = value => value == null || typeof value === 'object' || typeof value === 'function' ? '' : String(value);
  const escHTML = value => text(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const sourceName = key => { const s=SOURCES.find(s=>s[0]===key); return s?cv(s[2],s[3]):cv('其他','Other'); };
  const kindName = key => { const k=KINDS.find(k=>k[0]===key);return k?cv(k[1],k[2]):cv('其他','Other'); };
  const numberText = n => Number.isFinite(n)?n.toLocaleString('en-US',{maximumFractionDigits:6}):cv('未提供','Not provided');
  function validDay(value){
    if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return false;
    const d=new Date(value+'T12:00:00Z');return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===value&&value>='1900-01-01'&&value<='2199-12-31';
  }
  const dayNumber = day => Date.parse(day+'T12:00:00Z')/86400000;
  const shift = (day,n) => new Date(Date.parse(day+'T12:00:00Z')+n*86400000).toISOString().slice(0,10);
  const localDay = () => typeof localDate==='function'?localDate():new Date().toISOString().slice(0,10);
  function invalid(zh,en,fields){const error=Error(cv(zh,en));error.reviewFields=fields;return error;}
  function decimal(value,integer=false){
    if(typeof value!=='number'&&typeof value!=='string')return null;
    const raw=String(value).trim();if(!/^\d+(?:\.\d+)?$/.test(raw))return null;
    const n=Number(raw),fraction=(raw.split('.')[1]||'').replace(/0+$/,'');
    return Number.isFinite(n)&&n>=0&&n<=Number.MAX_SAFE_INTEGER&&!(n===0&&/[1-9]/.test(raw))&&fraction.length<=6&&(!integer||Number.isSafeInteger(n))?n:null;
  }
  function filters(value){
    const from=text(value.from),to=text(value.to),sources=Array.isArray(value.sources)?[...new Set(value.sources)]:[];
    if(!validDay(from)||!validDay(to)||from<'1990-01-01'||to>localDay()||from>to)throw invalid('請填入 1990 年起、今天以前且先後正確的起訖日期。','Enter a valid date range from 1990 through today, with the start before the end.',['review_from','review_to']);
    if(dayNumber(to)-dayNumber(from)+1>MAX_DAYS)throw invalid('一次最多整理 366 天，請縮短日期範圍。','Review up to 366 days at a time. Choose a shorter range.',['review_from','review_to']);
    if(!sources.length||sources.some(k=>!SOURCES.some(s=>s[0]===k)))throw invalid('請至少選取一種可整理的紀錄。','Select at least one record type.',['review_source']);
    return {from,to,sources:SOURCES.map(s=>s[0]).filter(k=>sources.includes(k))};
  }
  function identity(){
    if(typeof meta==='undefined'||typeof currentPet!=='function')throw Error(cv('請先開啟毛孩紀錄。','Open a pet’s records first.'));
    const p=currentPet();if(!p)throw Error(cv('請先選擇毛孩。','Select a pet first.'));
    return JSON.stringify([meta.mode,meta.user?.id||null,p.id,p.owner_id||null]);
  }
  function snapshot(){
    if(typeof csvExportReady==='function')csvExportReady();
    if(meta.busy)throw Error(cv('目前仍在儲存資料，請完成後更新預覽。','Records are still being saved. Update the preview after saving finishes.'));
    const scope=identity(),p=currentPet(),owner=meta.mode==='cloud'?meta.user?.id:null;
    if(meta.mode==='cloud'&&(!owner||p.owner_id&&p.owner_id!==owner))throw Error(cv('這份整理報告目前限主照顧者產生；共享紀錄仍可由原入口查看。','Only the primary carer can create this report. Shared records remain available in their usual views.'));
    const rows=[],issues=[],seen=new Map(),meds=new Map();
    if(meta.state.medications!=null&&!Array.isArray(meta.state.medications))throw Error(cv('用藥來源格式需要核對，請先保存完整備份或原始資料救援檔。','The medication source has an invalid format. Save a full backup or the original recovery file first.'));
    for(const m of meta.state.medications||[])if(m&&m.pet_id===p.id&&(!owner||!m.owner_id||m.owner_id===owner))meds.set(m.id,m);
    const issue=(code,type,day,key='')=>issues.push({code,type,day:validDay(day)?day:'',key});
    for(const [type,table] of SOURCES){
      if(meta.state[table]!=null&&!Array.isArray(meta.state[table]))throw Error(cv('紀錄來源格式需要核對，沒有產生檔案；請先保存原始資料救援檔。','A record source has an invalid format. No file was created. Save the original recovery file first.'));
      for(const [index,raw] of (meta.state[table]||[]).entries()){
        if(!raw||typeof raw!=='object')continue;
        const med=type==='medication'?meds.get(raw.medication_id):null;
        if(raw.pet_id!==p.id&&!(type==='medication'&&!raw.pet_id&&med))continue;
        if(owner&&raw.owner_id&&raw.owner_id!==owner){issue('scope',type,'');continue;}
        const id=text(raw.id)||'missing-'+index,base=type+':'+id,n=seen.get(base)||0;seen.set(base,n+1);
        const key=base+':'+n;
        if(!raw.id)issue('missing-id',type,raw.occurred_on,key);
        if(n)issue('duplicate',type,raw.occurred_on,key);
        let day=text(type==='medication'?raw.dose_on:raw.occurred_on);
        if(type==='activity'&&!validDay(day)&&Number.isFinite(Date.parse(raw.started_at)))day=localDate(new Date(raw.started_at));
        if(!validDay(day))issue('date',type,day,key);
        let note=text(raw.note),category='',brand='';
        if(type==='fund'&&typeof fundParts==='function'){const f=fundParts(raw);category=text(f.cat);note=text(f.note);}
        if(type==='observations'&&typeof foodBrandParts==='function'){const f=foodBrandParts(raw);brand=text(f.brand);note=text(f.note);}
        const row={key,type,day:validDay(day)?day:'',kind:text(raw.kind),status:text(raw.status),note,category,brand,food:text(raw.food_type),
          unit:text(raw.unit),quantity:decimal(raw.amount),quantityRaw:text(raw.amount),events:decimal(raw.event_count,true),eventsRaw:text(raw.event_count),
          weight:null,minor:null,currency:text(raw.currency||raw.currency_code||'TWD').toUpperCase(),duration:null,
          scheduled:text(raw.dose_time),given:text(raw.given_at),started:text(raw.started_at),created:text(raw.created_at),
          clinic:text(raw.clinic_name),name:type==='medication'?text(med?.name):'',
          recorder:text(raw.recorded_by_name||raw.recorder_name)||(owner&&raw.recorded_by===owner?cv('本人','You'):''),
          version:text(raw.revision||raw.updated_at)};
        if(type==='health'&&(raw.kind==='weight'||raw.weight_kg!=null)){
          const value=raw.weight_kg??raw.value,v=decimal(value),fraction=(String(value).split('.')[1]||'').slice(2).replace(/0/g,'');
          if(v==null||v<=0||v>=500||fraction)issue('weight',type,day,key);else row.weight=v;
        }
        if(type==='activity'){row.duration=decimal(raw.duration_seconds,true);if(row.duration==null)issue('duration',type,day,key);row.kind=raw.activity_type==='play'?'play':'walk';}
        if(type==='fund'){row.minor=decimal(raw.amount_minor,true);if(row.minor==null||!['deposit','expense'].includes(row.kind))issue('money',type,day,key);if(!/^[A-Z]{3}$/.test(row.currency))issue('currency',type,day,key);}
        if(type==='medication'){
          if(!med)issue('medication-parent',type,day,key);
          if(row.given&&!Number.isFinite(Date.parse(row.given)))issue('actual-time',type,day,key);
        }
        if(type==='observations'){
          if(!KINDS.some(k=>k[0]===row.kind))issue('observation-kind',type,day,key);
          if(![...(KNOWN_STATUS[row.kind]||[]),'unknown','unobserved'].includes(row.status))issue('observation-status',type,day,key);
          if(raw.amount!=null&&(row.quantity==null||!row.unit))issue('quantity',type,day,key);
          if(raw.event_count!=null&&row.events==null)issue('event-count',type,day,key);
        }
        rows.push(row);
        if(rows.length>MAX_ROWS)throw Error(cv('這隻毛孩的紀錄超過本次整理上限，請使用原有分類匯出或完整備份。','This pet has more records than this review supports. Use the existing category export or full backup.'));
      }
    }
    rows.sort((a,b)=>b.day.localeCompare(a.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key));
    const result={scope,pet:{name:text(p.name),species:text(p.species)},rows,issues,observationsAvailable:typeof observationsReady==='function'?observationsReady():true};
    result.fingerprint=JSON.stringify(result);return result;
  }
  const within = (rows,from,to,sources) => rows.filter(r=>r.day&&r.day>=from&&r.day<=to&&sources.includes(r.type));
  const known = row => (KNOWN_STATUS[row.kind]||[]).includes(row.status);
  function coverage(rows,from,to){
    const map=new Map();for(const r of rows.filter(r=>r.type==='observations')){const key=r.day+':'+r.kind,list=map.get(key)||[];list.push(r);map.set(key,list);}
    const days=[];
    for(let d=from;d<=to;d=shift(d,1)){
      const kinds=KINDS.map(([kind])=>{const values=map.get(d+':'+kind)||[];return {kind,known:values.filter(known).length,uncertain:values.filter(r=>!known(r)).length};});
      days.push({day:d,kinds,missing:kinds.filter(k=>!k.known).map(k=>k.kind)});
    }
    return days;
  }
  function weightStats(rows){
    const values=rows.filter(r=>r.type==='health'&&r.weight!=null).slice().sort((a,b)=>a.day.localeCompare(b.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key));
    return {count:values.length,first:values[0]||null,last:values.at(-1)||null,min:values.length?Math.min(...values.map(r=>r.weight)):null,max:values.length?Math.max(...values.map(r=>r.weight)):null};
  }
  function activityStats(rows){
    return ['walk','play'].map(kind=>{const rs=rows.filter(r=>r.type==='activity'&&r.kind===kind),valid=rs.filter(r=>r.duration!=null);return {kind,count:rs.length,unknown:rs.length-valid.length,seconds:valid.reduce((n,r)=>n+BigInt(r.duration),0n).toString()};});
  }
  function fundStats(rows){
    const rs=rows.filter(r=>r.type==='fund'),good=rs.filter(r=>r.currency==='TWD'&&r.minor!=null&&['deposit','expense'].includes(r.kind));
    const sum=kind=>good.filter(r=>r.kind===kind).reduce((n,r)=>n+BigInt(r.minor),0n);
    return {deposit:sum('deposit').toString(),expense:sum('expense').toString(),net:(sum('deposit')-sum('expense')).toString(),unknown:rs.filter(r=>r.minor==null||!['deposit','expense'].includes(r.kind)).length,otherCurrency:rs.filter(r=>r.currency!=='TWD').length};
  }
  function categoryStats(rows){
    const groups=new Map();for(const r of rows.filter(r=>r.type==='fund'&&r.kind==='expense'&&r.currency==='TWD'&&r.minor!=null)){
      const key=r.category||cv('未分類','Uncategorised'),g=groups.get(key)||{category:key,minor:0n,count:0};g.minor+=BigInt(r.minor);g.count++;groups.set(key,g);
    }
    return [...groups.values()].map(g=>({...g,minor:g.minor.toString()})).sort((a,b)=>BigInt(a.minor)>BigInt(b.minor)?-1:BigInt(a.minor)<BigInt(b.minor)?1:a.category.localeCompare(b.category));
  }
  function observationStats(rows){
    const rs=rows.filter(r=>r.type==='observations');
    return KINDS.map(([kind])=>{const list=rs.filter(r=>r.kind===kind),quantities=new Map();for(const r of list.filter(known)){
      if(r.quantity==null||!r.unit)continue;const key=JSON.stringify([r.unit,r.food,r.brand]),q=quantities.get(key)||{unit:r.unit,food:r.food,brand:r.brand,amount:0,count:0};q.amount+=r.quantity;q.count++;quantities.set(key,q);
    }return {kind,records:list.length,known:list.filter(known).length,uncertain:list.filter(r=>!known(r)).length,days:new Set(list.filter(known).map(r=>r.day)).size,quantities:[...quantities.values()]};});
  }
  function analyze(s,f){
    f=filters(f);
    if(s.observationsAvailable===false&&f.sources.includes('observations'))throw Error(cv('日常觀察來源尚未完整提供，請先重新同步或取消這個來源。','Observation data is unavailable. Sync again or deselect that source.'));
    const n=dayNumber(f.to)-dayNumber(f.from)+1,previous={from:shift(f.from,-n),to:shift(f.from,-1)},rows=within(s.rows,f.from,f.to,f.sources),prior=within(s.rows,previous.from,previous.to,f.sources);
    return {filters:f,previous,rows,prior,coverage:coverage(rows,f.from,f.to),observations:[observationStats(rows),observationStats(prior)],weights:[weightStats(rows),weightStats(prior)],activities:[activityStats(rows),activityStats(prior)],funds:[fundStats(rows),fundStats(prior)],categories:[categoryStats(rows),categoryStats(prior)]};
  }
  function money(value){const n=BigInt(value),abs=n<0n?-n:n;return (n<0n?'−':'')+'NT$'+(abs/100n).toLocaleString('en-US')+'.'+String(abs%100n).padStart(2,'0');}
  function duration(value){const n=BigInt(value);return String(n/60n)+cv(' 分 ',' min ')+String(n%60n)+cv(' 秒',' sec');}
  function statusName(row){
    if(row.type==='medication')return row.status==='taken'?cv('已給','Given'):row.status==='skipped'?cv('略過','Skipped'):cv('未確認','Unconfirmed');
    if(row.type==='fund')return row.kind==='deposit'?cv('存入','Deposit'):row.kind==='expense'?cv('支出','Expense'):cv('未確認','Unconfirmed');
    if(row.type==='observations'){
      const en={finished:'Finished',left:'Some left',refused:'Did not eat',usual:'As usual',less:'Less than usual',more:'More than usual',none:'Explicitly none',unobserved:'Not observed',unknown:'Uncertain',formed:'Formed',soft:'Soft',liquid:'Liquid',hard:'Hard',happened:'Observed',lively:'Lively',tired:'Tired'};
      const zh=typeof OBSERVATIONS!=='undefined'?OBSERVATIONS[row.kind]?.choices.find(c=>c[0]===row.status)?.[1]:null;
      return cv(zh||'未確認',en[row.status]||'Unconfirmed');
    }
    return '';
  }
  const privacyDefaults=()=>({notes:false,names:false,clinic:false,recorder:false});
  function project(row,privacy){
    const value=row.type==='activity'?row.duration:row.type==='health'?row.weight:row.quantity??row.events;
    return {type:sourceName(row.type),date:row.day,item:row.type==='observations'?kindName(row.kind):row.type==='medication'?(privacy.names&&row.name?row.name:cv('用藥紀錄','Medication log')):row.type==='activity'?(row.kind==='play'?cv('玩耍','Play'):cv('散步','Walk')):row.type==='fund'?(row.kind==='deposit'?cv('基金存入','Fund deposit'):row.category||cv('未分類','Uncategorised')):sourceName(row.type),
      status:statusName(row),value:value??'',unit:row.type==='activity'?cv('秒','seconds'):row.type==='health'&&row.weight!=null?'kg':row.quantity!=null?row.unit:row.events!=null?cv('次','events'):'',amount_minor:row.type==='fund'?(row.minor??''):'',currency:row.type==='fund'?row.currency:'',scheduled_time:row.scheduled,actual_time:row.given,original_time:row.started,
      note:privacy.notes?row.note:'',clinic:privacy.clinic?row.clinic:'',recorder:privacy.recorder?row.recorder:'',original_kind:row.kind,original_status:row.status,food_type:row.food,food_brand:row.brand};
  }
  function csvCell(value){
    let raw=text(value);if(typeof value!=='number'&&/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(raw))raw="'"+raw;
    return '"'+raw.replace(/"/g,'""')+'"';
  }
  function csv(rows,privacy){
    const headers=[['類別','Type'],['日期','Date'],['項目','Item'],['狀態','Status'],['數值','Value'],['單位','Unit'],['金額最小單位','Amount in minor units'],['幣別','Currency'],['預定時段','Scheduled slot'],['實際給藥時間','Actual medication time'],['原始活動時間','Original activity time'],['備註','Note'],['院所','Clinic'],['記錄者','Recorder'],['原始類型','Original kind'],['原始狀態','Original status'],['食物','Food'],['品牌','Brand']].map(([zh,en])=>cv(zh,en));
    return '\ufeff'+[headers,...rows.map(r=>Object.values(project(r,privacy)))].map(row=>row.map(csvCell).join(',')).join('\r\n')+'\r\n';
  }
  function json(s,f,rows,privacy){return JSON.stringify({schema:'pawdays-record-review',version:1,generated_at:new Date().toISOString(),pet:s.pet,period:{from:f.from,to:f.to},included_sources:f.sources,privacy,notice:cv('這是選取紀錄的整理檔，不含照片或文件原檔，也不能用於還原。','Selected records only. Photo and document files are not included. This file cannot restore a backup.'),records:rows.map(r=>project(r,privacy))},null,2);}
  function presetKey(){return 'pawdays-record-review-presets:'+identity();}
  function readPresets(){
    const raw=localStorage.getItem(presetKey());if(raw==null)return {raw:null,items:[]};
    let data;try{data=JSON.parse(raw)}catch{throw Error(cv('範本資料讀取異常，原始範本保留，請先重新開啟。','The saved presets could not be read. They have been kept unchanged. Reopen this view.'));}
    const object=v=>v&&typeof v==='object'&&!Array.isArray(v);
    if(!object(data)||data.version!==1||Object.keys(data).some(k=>!['version','items'].includes(k))||!Array.isArray(data.items)||data.items.length>8)throw Error(cv('範本格式不相容，沒有覆寫。','The preset format is incompatible and was not overwritten.'));
    const names=new Set();
    for(const p of data.items){
      if(!object(p)||Object.keys(p).some(k=>!['name','range','from','to','sources','privacy'].includes(k))||typeof p.name!=='string'||!p.name.trim()||p.name.length>40||!['7','30','custom'].includes(p.range)||!validDay(p.from)||!validDay(p.to)||p.from>p.to||dayNumber(p.to)-dayNumber(p.from)>=MAX_DAYS||!Array.isArray(p.sources)||!p.sources.length||p.sources.length>6||new Set(p.sources).size!==p.sources.length||p.sources.some(k=>!SOURCES.some(s=>s[0]===k))||!object(p.privacy)||Object.keys(p.privacy).some(k=>!Object.hasOwn(privacyDefaults(),k))||Object.keys(privacyDefaults()).some(k=>typeof p.privacy[k]!=='boolean'))throw Error(cv('範本內容不完整，沒有覆寫。','A saved preset is incomplete and was not overwritten.'));
      const name=p.name.normalize('NFKC').toLowerCase();if(names.has(name))throw Error(cv('範本名稱重複，沒有覆寫。','Duplicate preset names were not overwritten.'));names.add(name);
    }
    return {raw,items:data.items};
  }
  // UI is installed from the same exact source block embedded by sync_record_review.cjs.
  let ui=null,observer=null,installed=false;
  const STYLES=`.record-review-entry{display:block;width:100%;min-height:48px;margin:16px 0}.record-review-root{min-width:0;color:var(--ink)}.record-review-root *{min-width:0;box-sizing:border-box}.review-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.review-check{display:flex;align-items:center;gap:10px;min-height:44px;line-height:1.45;overflow-wrap:anywhere}.review-check input{flex:0 0 22px;width:22px;height:22px}.review-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.record-review-root button,.record-review-root a.button{min-height:44px;white-space:normal;overflow-wrap:anywhere;touch-action:manipulation}.record-review-root .review-actions .button{flex:1 1 130px;margin:0}.review-tabs{display:flex;overflow-x:auto;gap:7px;margin:16px 0;padding:3px}.review-tabs button{flex:0 0 auto;min-height:44px}.review-tabs [aria-selected=true]{outline:2px solid var(--green);outline-offset:-2px;font-weight:750}.review-scroll{max-width:100%;overflow-x:auto;margin:12px 0}.review-table{border-collapse:collapse;min-width:100%;font-size:.875em}.review-table th,.review-table td{border-bottom:1px solid var(--line);padding:10px;text-align:left;overflow-wrap:anywhere}.review-table th{white-space:nowrap}.review-entry{border-bottom:1px solid var(--line);padding:12px 0;overflow-wrap:anywhere}.review-detail summary{min-height:44px;padding:10px 0;cursor:pointer}.review-detail dd{margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere}.review-detail dt{font-weight:700}.review-entry small{display:block;line-height:1.6}.review-error{color:var(--danger);margin:12px 0;line-height:1.6}.review-results:focus{outline:none}.review-ready:empty{display:none}.review-ready{border:1px solid var(--line);padding:12px;border-radius:12px;margin:12px 0}.review-ready a{display:block;margin:8px 0}.review-presets input{width:100%}.review-stats p{line-height:1.7;margin:10px 0}.record-review-root .field{font-size:.875em}.record-review-root .input{font-size:1em}.record-review-root button,.record-review-root a.button{font-size:.9em}.record-review-root .caption,.record-review-root .smallprint{font-size:.875em}.record-review-root fieldset{border:1px solid var(--line);border-radius:12px;margin:14px 0;padding:12px}.record-review-root legend{padding:0 6px;font-weight:700}.record-review-root .caption,.record-review-root .smallprint{color:var(--ink)}@media(max-width:420px){.review-grid{grid-template-columns:minmax(0,1fr)}.record-review-root input[type=date]{width:100%;max-width:100%}}`;
  const ISSUE_TEXT={scope:['不同擁有者的紀錄已排除','Records with a different owner were excluded'],date:['日期無法辨識，未納入期間統計','Unrecognised dates were excluded from period statistics'],duplicate:['有重複的紀錄編號，請到原紀錄核對','Duplicate record IDs; check the original records'], 'missing-id':['有紀錄缺少編號','A record ID is missing'],weight:['有體重數值無法統計','A weight cannot be summarised'],duration:['有活動時長無法統計','An activity duration cannot be summarised'],money:['有金額或收支類型無法統計','An amount or transaction type cannot be summarised'],currency:['有幣別無法辨識','A currency is unrecognised'],'medication-parent':['有用藥紀錄找不到目前毛孩的藥品','A medication log has no matching medication for this pet'],'actual-time':['有實際給藥時間無法辨識','An actual medication time is unrecognised'],'observation-kind':['有觀察類型無法辨識','An observation type is unrecognised'],'observation-status':['有觀察狀態無法辨識，未算入已確認','An unrecognised observation status was not counted as confirmed'],quantity:['有觀察數量或單位不完整','An observation amount or unit is incomplete'],'event-count':['有觀察次數無法統計','An observation count cannot be summarised']};
  const button=(action,label,extra='')=>'<button type="button" class="button outline" data-review-action="'+action+'" '+extra+'>'+escHTML(label)+'</button>';
  const table=(heads,rows)=>'<div class="review-scroll" role="region" tabindex="0" aria-label="'+escHTML(cv('可左右捲動的資料表','Scrollable data table'))+'"><table class="review-table"><thead><tr>'+heads.map(h=>'<th scope="col">'+escHTML(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map((v,i)=>'<'+(i?'td':'th scope="row"')+'>'+escHTML(v)+'</'+(i?'td':'th')+'>').join('')+'</tr>').join('')+'</tbody></table></div>';
  function revoke(){if(!ui)return;for(const url of ui.urls)URL.revokeObjectURL(url);ui.urls=[];ui.root.querySelector('[data-review-ready]')?.replaceChildren();}
  function dispose(){if(ui){revoke();ui.seq++;ui=null;}}
  function freshness(){
    if(!ui||!ui.root.isConnected)throw Error(cv('請重新開啟紀錄整理。','Reopen the record review.'));
    if(identity()!==ui.scope){dispose();if(typeof close==='function')close();throw Error(cv('帳號或毛孩已切換，請重新開啟整理。','The account or pet changed. Reopen the review.'));}
    const fresh=snapshot();if(fresh.fingerprint!==ui.snapshot.fingerprint)throw Error(cv('紀錄已變更，請按「更新預覽」後再輸出。','Records changed. Choose “Update preview” before exporting.'));
    filters(ui.filters);
    if(ui.dirty)throw Error(cv('篩選尚未套用，請先按「更新預覽」。','Apply the changed filters with “Update preview” first.'));
    return fresh;
  }
  function errorMessage(error){
    if(!ui){if(typeof toast==='function')toast(error.message);return;}
    revoke();const el=ui.root.querySelector('[data-review-error]');el.textContent=error.message;el.hidden=false;el.focus({preventScroll:false});
    for(const input of ui.root.querySelectorAll('input')){
      input.removeAttribute('aria-invalid');
      if(Array.isArray(error.reviewFields)&&error.reviewFields.includes(input.name)){input.setAttribute('aria-describedby','record-review-error');input.setAttribute('aria-invalid','true');}
    }
  }
  function clearError(){if(ui){const e=ui.root.querySelector('[data-review-error]');e.textContent='';e.hidden=true;for(const input of ui.root.querySelectorAll('[aria-invalid]')){input.removeAttribute('aria-invalid');input.removeAttribute('aria-describedby');}}}
  function open(){
    const s=snapshot();dispose();
    const f={from:shift(localDay(),-6),to:localDay(),sources:SOURCES.map(s=>s[0]).filter(k=>k!=='observations'||s.observationsAvailable)};
    modal(cv('紀錄整理與比較','Record review and comparison'),'<div class="record-review-root" data-record-review-root></div>');
    ui={root:document.querySelector('[data-record-review-root]'),scope:s.scope,snapshot:s,filters:f,analysis:analyze(s,f),privacy:privacyDefaults(),selected:new Set(),view:'records',page:0,coveragePage:0,urls:[],seq:0,busy:false,dirty:false,range:'7',query:'',order:'newest',onlySelected:false};
    ui.selected=new Set(ui.analysis.rows.map(r=>r.key));render();
  }
  function render(){
    if(!ui)return;const u=ui;
    u.root.innerHTML='<p class="smallprint">'+escHTML(u.snapshot.pet.name)+' · '+escHTML(cv('只整理目前載入的紀錄，不會修改原始資料。活動日期採目前裝置時區；觀察保留原記錄日期。','Reviews currently loaded records without changing them. Activities use this device’s time zone; observations retain their recorded dates.'))+'</p>'+
      '<form data-record-review-filters><div class="review-grid"><label class="field">'+escHTML(cv('開始日期','Start date'))+'<input class="input" type="date" name="review_from" min="1990-01-01" max="'+localDay()+'" required value="'+u.filters.from+'"></label><label class="field">'+escHTML(cv('結束日期','End date'))+'<input class="input" type="date" name="review_to" min="1990-01-01" max="'+localDay()+'" required value="'+u.filters.to+'"></label></div><div class="review-actions">'+button('range',cv('最近 7 天','Last 7 days'),'data-review-range="7"')+button('range',cv('最近 30 天','Last 30 days'),'data-review-range="30"')+button('range',cv('今天','Today'),'data-review-range="today"')+button('range',cv('本月','This month'),'data-review-range="month"')+button('period',cv('前一期間','Previous period'),'data-review-direction="-1"'+(shift(u.filters.from,-(dayNumber(u.filters.to)-dayNumber(u.filters.from)+1))<'1990-01-01'?' disabled':''))+button('period',cv('後一期間','Next period'),'data-review-direction="1"'+(shift(u.filters.to,dayNumber(u.filters.to)-dayNumber(u.filters.from)+1)>localDay()?' disabled':''))+'</div><fieldset><legend>'+escHTML(cv('整理哪些紀錄','Record types'))+'</legend><div class="review-grid">'+SOURCES.map(([k,,zh,en])=>'<label class="review-check"><input type="checkbox" name="review_source" value="'+k+'"'+(u.filters.sources.includes(k)?' checked':'')+(k==='observations'&&!u.snapshot.observationsAvailable?' disabled':'')+'>'+escHTML(cv(zh,en))+'</label>').join('')+'</div></fieldset><button type="submit" class="button wide">'+escHTML(cv('更新預覽','Update preview'))+'</button></form>'+
      '<fieldset><legend>'+escHTML(cv('輸出前審閱欄位','Review fields before exporting'))+'</legend><p class="caption">'+escHTML(cv('檔案會包含目前毛孩名稱。下列敏感欄位預設不帶出；選取後才顯示與輸出。','Files include this pet’s name. The sensitive fields below are omitted unless selected.'))+'</p><div class="review-grid">'+[['notes','備註','Notes'],['names','藥品名稱','Medication names'],['clinic','院所名稱','Clinic names'],['recorder','記錄者稱呼','Recorder names']].map(([k,zh,en])=>'<label class="review-check"><input type="checkbox" data-review-privacy="'+k+'"'+(u.privacy[k]?' checked':'')+'>'+escHTML(cv(zh,en))+'</label>').join('')+'</div></fieldset>'+
      '<p id="record-review-error" data-review-error class="review-error" role="alert" tabindex="-1" hidden></p><p class="caption" data-review-selection></p><div class="review-actions">'+button('prepare',cv('準備勾選紀錄 CSV','Prepare selected CSV'),'data-review-export="csv"')+button('prepare',cv('準備勾選紀錄 JSON','Prepare selected JSON'),'data-review-export="json"')+button('prepare',cv('準備期間列印版','Prepare period printout'),'data-review-export="html"')+'</div><p class="smallprint">'+escHTML(cv('CSV／JSON 只含勾選明細；期間統計比較使用全部篩選結果。輸出不含照片或文件原檔，不能還原備份；不會自動上傳。','CSV/JSON contain selected details. Period comparisons use all filtered records. Files exclude photo and document originals, cannot restore backups, and are not uploaded automatically.'))+'</p><div data-review-ready class="review-ready" role="status"></div>'+
      '<div class="review-tabs" role="tablist" aria-label="'+escHTML(cv('整理工具','Review tools'))+'">'+[['records','勾選明細','Select records'],['coverage','觀察覆蓋與待補日期','Observation coverage'],['compare','前後期間比較','Compare periods'],['medication','用藥清冊','Medication list'],['quality','完整性檢查','Integrity checks'],['presets','範本','Presets']].map(([k,zh,en])=>button('tab',cv(zh,en),'id="review-tab-'+k+'" role="tab" aria-controls="review-panel" tabindex="'+(u.view===k?'0':'-1')+'" aria-selected="'+(u.view===k)+'" data-review-tab="'+k+'"')).join('')+'</div><div class="review-results" id="review-panel" role="tabpanel" data-review-panel tabindex="-1"></div>';
    renderPanel();selectionCount();
  }
  function selectionCount(){if(ui){ui.root.querySelector('[data-review-selection]').textContent=cv('篩選 '+ui.analysis.rows.length+' 筆；勾選 '+ui.selected.size+' 筆。','Filtered: '+ui.analysis.rows.length+'; selected: '+ui.selected.size+'.');}}
  function rowValue(r){if(r.type==='fund')return r.minor==null?cv('金額未確認','Amount unconfirmed'):r.currency==='TWD'?money(r.minor):r.currency+' '+r.minor+' '+cv('最小單位','minor units');if(r.type==='health'&&r.weight!=null)return numberText(r.weight)+' kg';if(r.type==='activity')return r.duration==null?cv('時長未確認','Duration unconfirmed'):duration(r.duration);if(r.type==='observations')return (r.quantity!=null?numberText(r.quantity)+' '+r.unit+' · ':r.events!=null?numberText(r.events)+cv(' 次 · ',' events · '):'')+statusName(r);return statusName(r);}
  // Display search is deliberately based on the same privacy projection as exports.
  const searchText=value=>text(value).normalize('NFKC').toLocaleLowerCase('en-US');
  function displayRows(){
    const q=searchText(ui.query).trim();
    return ui.analysis.rows.filter(r=>(!ui.onlySelected||ui.selected.has(r.key))&&(!q||Object.values(project(r,ui.privacy)).some(v=>searchText(v).includes(q))))
      .slice().sort((a,b)=>{const n=a.day.localeCompare(b.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key);return ui.order==='oldest'?n:-n;});
  }
  function pageRows(){const rows=displayRows();ui.page=Math.max(0,Math.min(Math.max(0,Math.ceil(rows.length/PAGE)-1),ui.page));return {rows,start:ui.page*PAGE,shown:rows.slice(ui.page*PAGE,(ui.page+1)*PAGE)};}
  function detailMarkup(p){
    const fields=[['date','日期','Date'],['item','項目','Item'],['status','狀態','Status'],['value','數值','Value'],['unit','單位','Unit'],['amount_minor','金額最小單位','Amount in minor units'],['currency','幣別','Currency'],['scheduled_time','預定時段','Scheduled slot'],['actual_time','實際給藥時間','Actual medication time'],['original_time','原始活動時間','Original activity time'],['note','完整備註','Full note'],['clinic','院所','Clinic'],['recorder','記錄者','Recorder'],['food_type','食物','Food'],['food_brand','品牌','Brand']];
    return '<details class="review-detail" data-review-detail><summary>'+escHTML(cv('展開完整明細','Show full details'))+'</summary><dl>'+fields.filter(([key])=>p[key]!==''&&p[key]!=null).map(([key,zh,en])=>'<dt>'+escHTML(cv(zh,en))+'</dt><dd>'+escHTML(p[key])+'</dd>').join('')+'</dl></details>';
  }
  function recordsPanel(){
    const {rows,start,shown}=pageRows();
    const tools='<div class="review-grid"><label class="field">'+escHTML(cv('搜尋目前可見欄位','Search visible fields'))+'<input class="input" type="search" maxlength="120" data-review-query value="'+escHTML(ui.query)+'" placeholder="'+escHTML(cv('日期、項目或已允許的備註','Date, item or allowed notes'))+'"></label><label class="field">'+escHTML(cv('日期排序','Date order'))+'<select class="input" data-review-order><option value="newest"'+(ui.order==='newest'?' selected':'')+'>'+escHTML(cv('新到舊','Newest first'))+'</option><option value="oldest"'+(ui.order==='oldest'?' selected':'')+'>'+escHTML(cv('舊到新','Oldest first'))+'</option></select></label></div><label class="review-check"><input type="checkbox" data-review-only-selected'+(ui.onlySelected?' checked':'')+'>'+escHTML(cv('只看已勾選','Show selected only'))+'</label><p class="caption" role="status" data-review-matches>'+escHTML(cv('顯示符合 '+rows.length+' 筆；搜尋只檢查已允許顯示的欄位。','Matching: '+rows.length+'. Search only checks fields you allow to be shown.'))+'</p><p class="smallprint">'+escHTML(cv('搜尋與排序只改畫面；CSV／JSON 仍輸出全部已勾選明細，包含其他頁與搜尋隱藏的勾選。期間比較不受影響。','Search and order change this view only. CSV/JSON still include all selected details, including other pages and records hidden by search. Period comparisons are unchanged.'))+'</p>';
    return '<h4>'+escHTML(cv('篩選明細','Filtered records'))+'</h4>'+tools+'<div class="review-actions">'+button('select-page',cv('勾選本頁','Select this page'),shown.length?'':'disabled')+button('clear-page',cv('清除本頁勾選','Clear this page'),shown.length?'':'disabled')+button('invert-results',cv('反選搜尋結果','Invert matching records'),rows.length?'':'disabled')+button('select-all',cv('勾選全部篩選結果','Select all filtered'))+button('select-none',cv('清除勾選','Clear selection'))+'</div>'+(rows.length?shown.map(r=>{const p=project(r,ui.privacy);return '<div class="review-entry" data-review-row="'+escHTML(r.key)+'"><label class="review-check"><input type="checkbox" data-review-item="'+escHTML(r.key)+'"'+(ui.selected.has(r.key)?' checked':'')+'><span><strong>'+escHTML(p.item)+'</strong><small>'+escHTML(r.day+' · '+sourceName(r.type)+' · '+rowValue(r))+'</small>'+(p.note?'<small>'+escHTML(p.note.length>120?p.note.slice(0,120)+'…':p.note)+'</small>':'')+(p.clinic?'<small>'+escHTML(p.clinic)+'</small>':'')+(p.recorder?'<small>'+escHTML(p.recorder)+'</small>':'')+'</span></label>'+detailMarkup(p)+'</div>';}).join('')+'<p class="caption" data-review-page-count>'+(start+1)+'–'+(start+shown.length)+' / '+rows.length+'</p><div class="review-actions">'+button('page',cv('上一頁','Previous page'),'data-review-delta="-1"'+(!ui.page?' disabled':''))+button('page',cv('下一頁','Next page'),'data-review-delta="1"'+(start+PAGE>=rows.length?' disabled':''))+'</div>':'<div class="card-note">'+escHTML(cv('沒有符合的明細。可清除搜尋、取消「只看已勾選」，或調整日期與類別。','No matching details. Clear search, turn off selected-only, or change the dates and record types.'))+'</div>');
  }
  function coveragePanel(){
    if(!ui.filters.sources.includes('observations'))return '<p>'+escHTML(cv('請先勾選日常觀察來源並更新預覽。','Select observations as a source and update the preview.'))+'</p>';
    if(!ui.snapshot.observationsAvailable)return '<p>'+escHTML(cv('日常觀察目前尚未完整提供，無法判定這段期間的紀錄覆蓋。','Observation data is unavailable; coverage cannot be determined.'))+'</p>';
    const days=ui.analysis.coverage,gaps=days.filter(d=>d.missing.length),shown=days.slice(ui.coveragePage*PAGE,(ui.coveragePage+1)*PAGE);
    return '<h4>'+escHTML(cv('每日六類觀察覆蓋','Daily coverage of six observation types'))+'</h4><p class="smallprint">'+escHTML(cv('未記錄、未觀察及不確定不算已確認；缺漏只表示紀錄不完整，不代表健康異常。表格可左右捲動。','No record, not observed and uncertain are not confirmed observations. Gaps indicate incomplete records, not a health problem. The table scrolls horizontally.'))+'</p>'+table([cv('日期','Date'),...KINDS.map(k=>cv(k[1],k[2]))],shown.map(d=>[d.day,...d.kinds.map(k=>k.known?cv('已記錄 ','Recorded ')+k.known+(k.uncertain?' / '+cv('未確認 ','Unconfirmed ')+k.uncertain:''):k.uncertain?cv('未確認 ','Unconfirmed ')+k.uncertain:cv('未記錄','No record'))]))+'<div class="review-actions">'+button('coverage-page',cv('前 20 天','Previous 20 days'),'data-review-delta="-1"'+(!ui.coveragePage?' disabled':''))+button('coverage-page',cv('後 20 天','Next 20 days'),'data-review-delta="1"'+((ui.coveragePage+1)*PAGE>=days.length?' disabled':''))+'</div><h4>'+escHTML(cv('待補記日期','Dates with gaps'))+'</h4><p>'+escHTML(cv(gaps.length+' 天有尚未確認的項目。',gaps.length+' days have unconfirmed items.'))+'</p>'+gaps.slice(ui.coveragePage*PAGE,(ui.coveragePage+1)*PAGE).map(d=>'<div class="review-entry"><strong>'+d.day+'</strong><p>'+escHTML(d.missing.map(kindName).join('、'))+'</p>'+button('day',cv('查看這天的紀錄','View this day’s records'),'data-review-day="'+d.day+'"')+'</div>').join('');
  }
  function comparisonRows(current,prior,make){return current.map((g,i)=>make(g,prior[i]));}
  function comparePanel(){
    const a=ui.analysis;let out='<h4>'+escHTML(cv('相同天數的前後期間比較','Compare equal-length periods'))+'</h4><p class="smallprint">'+escHTML(cv('本期 ','Current ')+ui.filters.from+' ～ '+ui.filters.to+'；'+cv('前期 ','Previous ')+a.previous.from+' ～ '+a.previous.to)+'</p><p class="smallprint">'+escHTML(cv('使用全部篩選結果，不受明細勾選影響；只描述已記錄內容，不作健康判斷。','Uses all filtered records, independently of detail selections. Describes recorded data without assessing health.'))+'</p>';
    if(!ui.filters.sources.includes('observations'))out+='<p class="caption">'+escHTML(cv('本次沒有納入日常觀察來源，未提供該類比較。','Observations are not included in this review. No observation comparison is provided.'))+'</p>';
    else out+='<h4>'+escHTML(cv('觀察紀錄比較','Observation comparison'))+'</h4>'+table([cv('項目','Item'),cv('本期明確／未確認／涵蓋日','Current confirmed / uncertain / days'),cv('前期明確／未確認／涵蓋日','Previous confirmed / uncertain / days')],comparisonRows(...a.observations,(c,p)=>[kindName(c.kind),c.known+' / '+c.uncertain+' / '+c.days,p.known+' / '+p.uncertain+' / '+p.days]));
    for(let period=0;period<2;period++){const groups=a.observations[period].flatMap(g=>g.quantities.map(q=>[kindName(g.kind),q.food,q.brand,numberText(q.amount)+' '+q.unit,String(q.count)]));if(groups.length)out+='<p>'+escHTML(period?cv('前期已填數量（同單位／食物／品牌才合計）','Previous amounts, grouped by unit, food and brand'):cv('本期已填數量（同單位／食物／品牌才合計）','Current amounts, grouped by unit, food and brand'))+'</p>'+table([cv('觀察','Observation'),cv('食物','Food'),cv('品牌','Brand'),cv('數量','Amount'),cv('筆數','Records')],groups);}
    out+='<h4>'+escHTML(cv('體重比較','Weight comparison'))+'</h4>'+table([cv('期間','Period'),cv('筆數','Records'),cv('第一筆 → 最後一筆','First → last'),cv('最小 → 最大 kg','Min → max kg')],a.weights.map((w,i)=>[i?cv('前期','Previous'):cv('本期','Current'),String(w.count),w.count?w.first.day+' '+numberText(w.first.weight)+' → '+w.last.day+' '+numberText(w.last.weight):cv('未提供','Not provided'),w.count?numberText(w.min)+' → '+numberText(w.max):cv('未提供','Not provided')]));
    out+='<p class="caption">'+escHTML(cv('同日多筆全部保留，首末依日期、建立時間與固定順序；不以平均值覆蓋原紀錄。','All same-day records are kept. First and last use date, creation time and a stable order. No averages replace records.'))+'</p>';
    out+='<h4>'+escHTML(cv('活動比較','Activity comparison'))+'</h4>'+table([cv('類型','Type'),cv('本期筆數／已知時間／未知時長','Current records / known duration / unknown'),cv('前期筆數／已知時間／未知時長','Previous records / known duration / unknown')],comparisonRows(...a.activities,(c,p)=>[c.kind==='play'?cv('玩耍','Play'):cv('散步','Walk'),c.count+' / '+duration(c.seconds)+' / '+c.unknown,p.count+' / '+duration(p.seconds)+' / '+p.unknown]));
    out+='<h4>'+escHTML(cv('基金收支比較','Fund cash-flow comparison'))+'</h4>'+table([cv('期間','Period'),cv('存入（不是消費）','Deposits (not spending)'),cv('支出','Expenses'),cv('淨變動','Net change')],a.funds.map((m,i)=>[i?cv('前期','Previous'):cv('本期','Current'),money(m.deposit),money(m.expense),money(m.net)]))+'<p class="caption">'+escHTML(cv('只合計有效的新台幣金額；原有其他幣別不混加，也不換算。','Only valid TWD amounts are summed. Other original currencies are not added or converted.'))+' '+a.funds.map((m,i)=>(i?cv('前期','Previous'):cv('本期','Current'))+': '+cv('無法統計 ','Unusable amounts ')+m.unknown+'；'+cv('其他幣別 ','Other currencies ')+m.otherCurrency).join(' / ')+'</p>';
    const cats=[...new Set(a.categories.flat().map(g=>g.category))];out+='<h4>'+escHTML(cv('支出分類變化','Expense category changes'))+'</h4>'+table([cv('分類','Category'),cv('本期支出','Current expenses'),cv('前期支出','Previous expenses'),cv('差額','Change')],cats.map(cat=>{const c=a.categories[0].find(g=>g.category===cat)?.minor||'0',p=a.categories[1].find(g=>g.category===cat)?.minor||'0';return [cat,money(c),money(p),money((BigInt(c)-BigInt(p)).toString())];}));
    return '<div class="review-stats">'+out+'</div>';
  }
  function medicationPanel(){
    const rows=ui.analysis.rows.filter(r=>r.type==='medication'),missing=rows.filter(r=>!r.given||!Number.isFinite(Date.parse(r.given))).length;
    return '<h4>'+escHTML(cv('實際給藥紀錄清冊','Actual medication log'))+'</h4><p class="smallprint">'+escHTML(cv('只列實際存在的紀錄；沒有打卡不推斷已給、略過或尚未給藥。未填實際時間不從建立時間猜測。','Lists existing logs only. Missing logs do not establish whether medication was given, skipped or is pending. Missing actual times are never inferred from creation times.'))+'</p><p>'+escHTML(cv('已給 ','Given ')+rows.filter(r=>r.status==='taken').length+' / '+cv('略過 ','Skipped ')+rows.filter(r=>r.status==='skipped').length+' / '+cv('未確認 ','Unconfirmed ')+rows.filter(r=>!['taken','skipped'].includes(r.status)).length+' / '+cv('實際時間未提供或無效 ','Actual time missing or invalid ')+missing)+'</p>'+table([cv('日期／項目','Date / item'),cv('狀態','Status'),cv('預定時段','Scheduled slot'),cv('實際時間（原值）','Actual time (original)')],rows.slice(ui.page*PAGE,(ui.page+1)*PAGE).map(r=>[r.day+' '+project(r,ui.privacy).item,statusName(r),r.scheduled||cv('未提供','Not provided'),r.given||cv('未提供','Not provided')]))+'<div class="review-actions">'+button('page',cv('上一頁','Previous page'),'data-review-delta="-1"'+(!ui.page?' disabled':''))+button('page',cv('下一頁','Next page'),'data-review-delta="1"'+((ui.page+1)*PAGE>=rows.length?' disabled':''))+'</div>';
  }
  function qualityPanel(){
    const groups=new Map();for(const i of ui.snapshot.issues){const k=i.code+':'+i.type,g=groups.get(k)||{...i,count:0};g.count++;groups.set(k,g);}
    return '<h4>'+escHTML(cv('唯讀完整性檢查','Read-only integrity checks'))+'</h4><p class="smallprint">'+escHTML(cv('不修復、不刪除、不覆寫任何紀錄。日期不明的資料不會出現在期間表；無效數值不補成零。請由原本編輯入口核對，或先保存完整備份。','Does not repair, delete or overwrite records. Undated data is excluded from period tables; invalid values are never replaced with zero. Check original records or save a full backup first.'))+'</p>'+(groups.size?table([cv('來源','Source'),cv('需核對事項','Check'),cv('筆數','Count')],[...groups.values()].map(g=>[sourceName(g.type),cv(...(ISSUE_TEXT[g.code]||['資料需要核對','Review this data'])),String(g.count)])):'<div class="card-note">'+escHTML(cv('目前載入的資料沒有發現上述格式或關聯問題；不代表雲端權限或健康狀況已驗收。','No listed format or relationship issues were found in loaded data. This does not verify cloud permissions or assess health.'))+'</div>');
  }
  function presetsPanel(){
    const presets=readPresets();ui.presetsRaw=presets.raw;ui.presets=presets.items;
    return '<h4>'+escHTML(cv('這台裝置的整理範本','Review presets on this device'))+'</h4><p class="smallprint">'+escHTML(cv('依帳號與毛孩分開；只存篩選與分享欄位，不存紀錄、選取編號或登入資料。最近 7／30 天會隨今天更新，自訂日期則保留原範圍。最多 8 個，未包含於既有 ZIP 偏好備份。','Separate for each account and pet. Stores filters and field choices only, not records, selected IDs or login data. Relative 7/30-day ranges follow today; custom dates stay fixed. Up to 8 presets, not included in existing ZIP preference backups.'))+'</p><form data-record-review-preset class="review-presets"><label class="field">'+escHTML(cv('範本名稱','Preset name'))+'<input class="input" name="review_preset_name" maxlength="40" required autocomplete="off"></label><button type="submit" class="button wide">'+escHTML(cv('保存目前範本','Save current preset'))+'</button></form><div class="review-actions">'+button('presets-reload',cv('重新讀取範本','Reload presets'))+'</div>'+presets.items.map((p,i)=>'<div class="review-entry"><strong>'+escHTML(p.name)+'</strong><div class="review-actions">'+button('preset-load',cv('套用範本','Apply preset'),'data-review-index="'+i+'"')+button('preset-delete',cv('移除範本','Remove preset'),'data-review-index="'+i+'"')+'</div></div>').join('');
  }
  function renderPanel(){
    if(!ui)return;const panel=ui.root.querySelector('[data-review-panel]');
    panel.setAttribute('aria-labelledby','review-tab-'+ui.view);
    try{panel.innerHTML=ui.view==='coverage'?coveragePanel():ui.view==='compare'?comparePanel():ui.view==='medication'?medicationPanel():ui.view==='quality'?qualityPanel():ui.view==='presets'?presetsPanel():recordsPanel();}catch(e){errorMessage(e);}
  }
  function applyFilters(f,range='custom'){
    const s=snapshot(),checked=filters(f);revoke();ui.seq++;ui.snapshot=s;ui.filters=checked;ui.analysis=analyze(s,checked);ui.selected=new Set(ui.analysis.rows.map(r=>r.key));ui.page=0;ui.coveragePage=0;ui.dirty=false;ui.range=range;ui.query='';ui.onlySelected=false;render();
  }
  function printable(s,a,rows,privacy){
    const headings=['type','date','item','status','value','unit','amount_minor','currency','scheduled_time','actual_time','original_time','note','clinic','recorder','original_kind','original_status','food_type','food_brand'];
    const tableRows=rows.map(r=>{const p=project(r,privacy);return '<tr>'+headings.map(k=>'<td>'+escHTML(p[k])+'</td>').join('')+'</tr>';}).join('');
    return '<!doctype html><html lang="'+(typeof currentLocale==='function'&&currentLocale()==='en'?'en':'zh-Hant')+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\';"><title>'+escHTML(s.pet.name+' '+cv('期間整理','Period review'))+'</title><style>body{font:16px/1.6 system-ui,sans-serif;margin:24px;color:#111;background:#fff}table{width:100%;border-collapse:collapse;table-layout:fixed}td,th{border:1px solid #888;padding:6px;vertical-align:top;overflow-wrap:anywhere;white-space:pre-wrap;font-size:10px}h1{font-size:24px}thead{display:table-header-group}tr{break-inside:avoid}@media print{body{margin:8mm}a{color:inherit}}</style><h1>'+escHTML(s.pet.name)+' · '+escHTML(cv('期間整理','Period review'))+'</h1><p>'+a.filters.from+' ～ '+a.filters.to+'<br>'+escHTML(cv('產生時間：','Generated: '))+new Date().toISOString()+'</p><p>'+escHTML(cv('期間統計使用全部篩選結果；明細僅含勾選紀錄。不含照片或文件原檔，不可用於恢復。','Statistics cover all filtered records; details include selected records only. Photo and document originals are excluded. This is not a recovery file.'))+'</p><h2>'+escHTML(cv('篩選紀錄／勾選明細','Filtered / selected records'))+'</h2><p>'+a.rows.length+' / '+rows.length+'</p><h2>'+escHTML(cv('新台幣期間收支','Period cash flow in TWD'))+'</h2><p>'+escHTML(cv('存入 ','Deposits ')+money(a.funds[0].deposit)+'；'+cv('支出 ','Expenses ')+money(a.funds[0].expense)+'；'+cv('淨變動 ','Net change ')+money(a.funds[0].net))+'</p><p>'+escHTML(cv('無法統計金額 ','Unusable amounts ')+a.funds[0].unknown+'；'+cv('未混加其他幣別 ','Other currencies excluded ')+a.funds[0].otherCurrency)+'</p><h2>'+escHTML(cv('勾選明細','Selected details'))+'</h2><table><thead><tr>'+headings.map(h=>'<th>'+escHTML(h)+'</th>').join('')+'</tr></thead><tbody>'+tableRows+'</tbody></table><p>'+escHTML(cv('請使用瀏覽器列印功能；裝置是否已存為 PDF 需自行確認。','Use the browser’s print command. Confirm on your device whether a PDF was saved.'))+'</p></html>';
  }
  async function prepare(kind){
    freshness();if(ui.busy)return;
    const u=ui,seq=++u.seq,rows=u.analysis.rows.filter(r=>u.selected.has(r.key)),privacy={...u.privacy};
    if(!rows.length)throw Error(cv('請先勾選要輸出的紀錄。','Select records to export first.'));
    u.busy=true;revoke();clearError();for(const b of u.root.querySelectorAll('[data-review-export]')){b.disabled=true;b.setAttribute('aria-busy','true');}
    try{
      await new Promise(resolve=>requestAnimationFrame(resolve));
      if(ui!==u||seq!==u.seq)return;freshness();
      const body=kind==='csv'?csv(rows,privacy):kind==='json'?json(u.snapshot,u.filters,rows,privacy):kind==='html'?printable(u.snapshot,u.analysis,rows,privacy):null;
      if(body==null)throw Error(cv('輸出類型不正確。','Invalid export type.'));
      const blob=new Blob([body],{type:kind==='csv'?'text/csv;charset=utf-8':kind==='json'?'application/json;charset=utf-8':'text/html;charset=utf-8'});
      if(blob.size>MAX_BYTES)throw Error(cv('輸出超過 2 MB，請縮短日期或減少勾選，原始紀錄沒有變動。','The export exceeds 2 MB. Shorten the period or select fewer records. Original records are unchanged.'));
      freshness();if(ui!==u||seq!==u.seq)return;
      const url=URL.createObjectURL(blob);u.urls.push(url);
      const filename='PawDays_review_'+u.filters.from+'_'+u.filters.to+'.'+kind;
      const ready=u.root.querySelector('[data-review-ready]');ready.innerHTML='<p>'+escHTML(cv('檔案已準備好，請親自點擊下載，再確認裝置儲存位置。','File ready. Tap the download link, then confirm the saved location on your device.'))+'</p><a class="button wide backup-save-link" data-review-download href="'+url+'" download="'+filename+'">'+escHTML(cv('下載 ','Download ')+kind.toUpperCase())+'</a>'+(kind==='html'?'<a class="button outline wide" data-review-download href="'+url+'" target="_blank" rel="noopener">'+escHTML(cv('開啟列印預覽','Open print preview'))+'</a>':'');
    }finally{if(ui===u){u.busy=false;for(const b of u.root.querySelectorAll('[data-review-export]')){b.disabled=false;b.removeAttribute('aria-busy');}}}
  }
  async function savePreset(name){
    freshness();name=text(name).trim();if(!name||name.length>40||!name.replace(/[\s\u0000-\u001f\u200b-\u200f\ufeff]/g,''))throw Error(cv('請填入 1 到 40 字的範本名稱。','Enter a preset name from 1 to 40 characters.'));
    const u=ui,write=()=>{if(ui!==u||!u.root.isConnected||identity()!==u.scope)throw Error(cv('帳號或毛孩已切換，這次範本沒有保存。','The account or pet changed. This preset was not saved.'));freshness();const p=readPresets();if(p.raw!==u.presetsRaw)throw Error(cv('其他分頁已更新範本，請重新讀取再儲存。','Another tab changed the presets. Reload them before saving.'));if(p.items.length>=8)throw Error(cv('最多保存 8 個範本，請先移除不需要的範本。','Save up to 8 presets. Remove one before adding another.'));if(p.items.some(p=>p.name.normalize('NFKC').toLowerCase()===name.normalize('NFKC').toLowerCase()))throw Error(cv('已有同名範本，請使用不同名稱。','That preset name already exists. Choose a different name.'));const item={name,range:u.range,from:u.filters.from,to:u.filters.to,sources:u.filters.sources.slice(),privacy:{...u.privacy}};try{localStorage.setItem(presetKey(),JSON.stringify({version:1,items:[...p.items,item]}));}catch{throw Error(cv('範本未能保存，請確認裝置空間；輸入仍保留。','The preset could not be saved. Check device storage. Your input is retained.'));}};
    if(navigator.locks?.request)await navigator.locks.request('pawdays-review-presets:'+u.scope,write);else write();if(ui===u){clearError();renderPanel();}
  }
  async function act(action,node){
    if(action==='open'){open();return;}
    if(!ui)return;if(identity()!==ui.scope){freshness();return;}
    if(action==='range'){const key=node.dataset.reviewRange,today=localDay(),n=Number(key);if(![7,30].includes(n)&&!['today','month'].includes(key))return;applyFilters({from:key==='today'?today:key==='month'?today.slice(0,8)+'01':shift(today,1-n),to:today,sources:ui.filters.sources},[7,30].includes(n)?String(n):'custom');return;}
    if(action==='tab'){revoke();ui.seq++;ui.view=node.dataset.reviewTab;ui.page=0;render();ui.root.querySelector('[data-review-panel]').focus({preventScroll:true});return;}
    if(action==='prepare'){await prepare(node.dataset.reviewExport);return;}
    if(action==='presets-reload'){clearError();renderPanel();return;}
    if(action==='preset-load'||action==='preset-delete'){
      const p=readPresets();if(p.raw!==ui.presetsRaw)throw Error(cv('範本已變更，請先重新讀取。','Presets changed. Reload them first.'));const index=Number(node.dataset.reviewIndex),item=p.items[index];if(!Number.isInteger(index)||!item)throw Error(cv('找不到這個範本，請重新讀取。','That preset is missing. Reload presets.'));
      if(action==='preset-load'){ui.privacy={...item.privacy};applyFilters({from:item.range==='custom'?item.from:shift(localDay(),1-Number(item.range)),to:item.range==='custom'?item.to:localDay(),sources:item.sources},item.range);return;}
      const origin=ui,remove=()=>{if(ui!==origin||!origin.root.isConnected||identity()!==origin.scope)throw Error(cv('帳號或毛孩已切換，沒有移除範本。','The account or pet changed. No preset was removed.'));const fresh=readPresets();if(fresh.raw!==origin.presetsRaw)throw Error(cv('範本已變更，請先重新讀取。','Presets changed. Reload them first.'));const items=fresh.items.filter((_,i)=>i!==index);try{localStorage.setItem(presetKey(),JSON.stringify({version:1,items}));}catch{throw Error(cv('範本未能移除，原範本仍保留。','The preset could not be removed. It has been kept.'));}};
      if(navigator.locks?.request)await navigator.locks.request('pawdays-review-presets:'+origin.scope,remove);else remove();if(ui===origin)renderPanel();return;
    }
    freshness();
    if(action==='period'){const n=Number(node.dataset.reviewDirection);if(![-1,1].includes(n))return;const days=dayNumber(ui.filters.to)-dayNumber(ui.filters.from)+1;applyFilters({from:shift(ui.filters.from,n*days),to:shift(ui.filters.to,n*days),sources:ui.filters.sources});return;}
    if(['select-page','clear-page','invert-results'].includes(action)){const {rows,shown}=pageRows();for(const r of action==='invert-results'?rows:shown){if(action==='clear-page'||action==='invert-results'&&ui.selected.has(r.key))ui.selected.delete(r.key);else ui.selected.add(r.key);}revoke();ui.seq++;clearError();renderPanel();selectionCount();return;}
    if(action==='select-all'||action==='select-none'){ui.selected=action==='select-all'?new Set(ui.analysis.rows.map(r=>r.key)):new Set();revoke();ui.seq++;renderPanel();selectionCount();return;}
    if(action==='page'){const count=ui.view==='medication'?ui.analysis.rows.filter(r=>r.type==='medication').length:displayRows().length;ui.page=Math.max(0,Math.min(Math.ceil(count/PAGE)-1,ui.page+Number(node.dataset.reviewDelta)));renderPanel();return;}
    if(action==='coverage-page'){ui.coveragePage=Math.max(0,Math.min(Math.ceil(ui.analysis.coverage.length/PAGE)-1,ui.coveragePage+Number(node.dataset.reviewDelta)));renderPanel();return;}
    if(action==='day'){const day=node.dataset.reviewDay;if(!validDay(day))return;ui.view='records';applyFilters({from:day,to:day,sources:ui.filters.sources});}
  }
  function mountEntry(){
    if(ui&&!ui.root.isConnected)dispose();
    if(ui){let current=false;try{current=identity()===ui.scope;}catch{}if(!current){const root=ui.root;dispose();if(root.isConnected)close();}}
    const screen=document.getElementById('screen');if(!screen||typeof meta==='undefined'||meta.tab!=='health'||!currentPet()||screen.querySelector('[data-record-review-entry]'))return;
    const b=document.createElement('button');b.type='button';b.className='button outline record-review-entry';b.dataset.reviewAction='open';b.dataset.recordReviewEntry='';b.textContent=cv('紀錄整理與比較','Record review and comparison');
    const before=screen.querySelector('.weight-trend');if(before)before.before(b);else screen.append(b);
  }
  function install(){
    if(installed||typeof document==='undefined')return;installed=true;
    const style=document.createElement('style');style.dataset.recordReviewStyle='';style.textContent=STYLES;document.head.append(style);
    document.addEventListener('click',event=>{
      const download=event.target.closest?.('[data-review-download]');if(download){try{freshness();}catch(e){event.preventDefault();errorMessage(e);}return;}
      const node=event.target.closest?.('[data-review-action]');if(!node)return;event.preventDefault();event.stopImmediatePropagation();if(node.disabled)return;const origin=ui,opening=node.dataset.reviewAction==='open';Promise.resolve(act(node.dataset.reviewAction,node)).catch(e=>{if(opening||ui===origin||!ui)errorMessage(e)});
    },true);
    document.addEventListener('keydown',event=>{
      const tab=event.target.closest?.('[data-review-tab]');if(!tab||!ui||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
      event.preventDefault();const tabs=[...ui.root.querySelectorAll('[data-review-tab]')],at=tabs.indexOf(tab),index=event.key==='Home'?0:event.key==='End'?tabs.length-1:(at+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length,key=tabs[index].dataset.reviewTab;
      tabs[index].click();ui?.root.querySelector('[data-review-tab="'+key+'"]').focus({preventScroll:true});
    },true);
    document.addEventListener('submit',event=>{
      const form=event.target;if(!form.matches('[data-record-review-filters],[data-record-review-preset]'))return;event.preventDefault();event.stopImmediatePropagation();
      try{if(form.matches('[data-record-review-preset]')){const origin=ui;Promise.resolve(savePreset(form.elements.review_preset_name.value)).catch(e=>{if(ui===origin)errorMessage(e)});return;}const v=new FormData(form);applyFilters({from:v.get('review_from'),to:v.get('review_to'),sources:v.getAll('review_source')});}catch(e){errorMessage(e);}
    },true);
    document.addEventListener('change',event=>{
      const n=event.target;if(!ui||!ui.root.contains(n))return;
      if(n.matches('[data-review-item]')){if(n.checked)ui.selected.add(n.dataset.reviewItem);else ui.selected.delete(n.dataset.reviewItem);revoke();ui.seq++;if(ui.onlySelected){renderPanel();ui.root.querySelector('[data-review-item],[data-review-only-selected]')?.focus({preventScroll:true});}selectionCount();}
      if(n.matches('[data-review-order],[data-review-only-selected]')){try{freshness();const order=n.matches('[data-review-order]');if(order)ui.order=n.value==='oldest'?'oldest':'newest';else ui.onlySelected=n.checked;ui.page=0;clearError();renderPanel();ui.root.querySelector(order?'[data-review-order]':'[data-review-only-selected]')?.focus({preventScroll:true});}catch(e){errorMessage(e);}}
      if(n.matches('[data-review-privacy]')){ui.privacy[n.dataset.reviewPrivacy]=n.checked;revoke();ui.seq++;ui.page=0;renderPanel();}
    },true);
    document.addEventListener('input',event=>{const n=event.target;if(ui&&ui.root.contains(n)&&n.matches('[data-review-query]')){event.stopImmediatePropagation();if(event.isComposing)return;try{freshness();ui.query=n.value.slice(0,120);ui.page=0;const start=n.selectionStart,end=n.selectionEnd;clearError();renderPanel();const next=ui.root.querySelector('[data-review-query]');next.focus({preventScroll:true});if(start!=null)next.setSelectionRange(start,end);}catch(e){errorMessage(e);}return;}if(ui&&event.target.closest?.('[data-record-review-filters]')){ui.dirty=true;ui.range='custom';ui.seq++;revoke();}},true);
    document.addEventListener('compositionend',event=>{if(ui&&ui.root.contains(event.target)&&event.target.matches('[data-review-query]'))event.target.dispatchEvent(new Event('input',{bubbles:true}));},true);
    observer=new MutationObserver(mountEntry);for(const id of ['screen','overlay']){const root=document.getElementById(id);if(root)observer.observe(root,{childList:true,subtree:true});}mountEntry();
    window.addEventListener('pagehide',()=>{if(ui){ui.seq++;revoke();}});
    window.addEventListener('pageshow',()=>{
      if(!ui||!ui.root.isConnected)return;
      ui.busy=false;for(const b of ui.root.querySelectorAll('[data-review-export]')){b.disabled=false;b.removeAttribute('aria-busy');}
      try{if(identity()!==ui.scope){dispose();close();return;}if(snapshot().fingerprint!==ui.snapshot.fingerprint)throw Error(cv('紀錄已變更，請按「更新預覽」後再輸出。','Records changed. Choose “Update preview” before exporting.'));}catch(e){errorMessage(e);}
    });
  }
  return {install,open,snapshot,analyze,filters,project,csv,json,coverage,weightStats,activityStats,fundStats,categoryStats,observationStats,validDay,shift,MAX_BYTES};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=PawDaysRecordReview;
if(typeof document!=='undefined')PawDaysRecordReview.install();
/* RECORD_REVIEW_GENERATED_END */

/* VOICE_STUDIO_GENERATED_BEGIN */
/* PD-11-08, PD-22-01, PD-22-02, PD-22-03, PD-23-03, PD-23-06.
   Device-only voice workflow. Preserves the Claude voice store and the free one-clip limit.
   This module owns only voice actions, its forms and media resources; other routes delegate. */
const PawDaysVoiceStudio=(()=>{
  'use strict';
  const MAX_FILE=8*1024*1024,MAX_SOURCE=120,MIN=0.5,MAX=10;
  const copy=(zh,en)=>uiCopy(zh,en),html=v=>esc(String(v??''));
  let installed=false,view=null,serial=0,preview=null,previewPending=null,previewSeq=0,player=null,channel=null;
  const action=(name,label,extra='')=>'<button type="button" class="button outline" data-voice-studio-action="'+name+'" '+extra+'>'+html(label)+'</button>';
  const seconds=n=>(Number.isFinite(n)?Math.max(0,n):0).toFixed(1);
  function previewProgress(v,elapsed=0,duration){
    if(!alive(v))return;const box=v.root.querySelector('[data-vs-preview-progress]');if(!box)return;
    if(duration==null)try{const r=selection(v);duration=r.end-r.start}catch{duration=0}
    box.hidden=!v.buffer;const meter=box.querySelector('progress'),out=box.querySelector('output');meter.max=Math.max(MIN,duration||0);meter.value=Math.min(Math.max(0,elapsed),meter.max);
    out.textContent=seconds(elapsed)+' / '+seconds(duration)+copy(' 秒',' s');
  }
  function identity(){
    const pet=currentPet();if(!pet||!['guest','cloud'].includes(meta.mode)||meta.mode==='cloud'&&!meta.user?.id)throw Error(copy('請先選擇毛孩並確認登入狀態。','Select a pet and check your sign-in status.'));
    return JSON.stringify([meta.mode,meta.user?.id||null,pet.id]);
  }
  function alive(v){try{return view===v&&v.root.isConnected&&identity()===v.identity}catch{return false}}
  function requireView(v){if(!alive(v)){if(view===v&&v?.root.isConnected){dispose();close()}throw Error(copy('帳號、毛孩或視窗已切換，這次操作已取消。','The account, pet or view changed. This operation was cancelled.'));}}
  function status(v,message){if(alive(v)){const n=v.root.querySelector('[data-vs-status]');if(n)n.textContent=message}}
  function clearError(v){if(!alive(v))return;const e=v.root.querySelector('[data-vs-error]');if(e){e.hidden=true;e.textContent=''}for(const n of v.root.querySelectorAll('[aria-invalid]')){n.removeAttribute('aria-invalid');n.removeAttribute('aria-describedby')}}
  function fail(v,error,fields=[]){
    if(!alive(v))return;revoke(v);const e=v.root.querySelector('[data-vs-error]');if(!e)return;
    e.hidden=false;e.textContent=error.name==='QuotaExceededError'?copy('儲存空間不足，音檔與輸入仍保留。可先下載 WAV，再釋放空間後重試。','Storage is full. Your audio and entries remain. Download WAV, free some space, and retry.'):(error.message||String(error));e.focus({preventScroll:false});
    for(const name of fields){const n=v.root.querySelector('[name="'+name+'"]');if(n){n.setAttribute('aria-invalid','true');n.setAttribute('aria-describedby','voice-studio-error')}}
  }
  function revoke(v){for(const url of v?.urls||[])URL.revokeObjectURL(url);if(v){v.urls.clear();v.root.querySelectorAll('[data-vs-ready]').forEach(n=>n.replaceChildren())}}
  function stopPreview(){
    const p=preview,pending=previewPending;preview=null;previewPending=null;previewSeq++;
    if(p){cancelAnimationFrame(p.frame);try{p.source.stop()}catch{}try{p.source.disconnect()}catch{}}
    for(const v of new Set([p?.view,pending?.view]))if(v&&alive(v)){const b=v.root.querySelector('[data-action=voicePreview]');if(b){b.textContent='▶ '+copy('試聽剪輯後','Preview trim');b.setAttribute('aria-pressed','false');b.removeAttribute('aria-busy')}previewProgress(v)}
  }
  function stopPlayer(intentional=true){const p=player;player=null;if(!p)return;p.cancelled=p.cancelled||intentional;for(const [name,fn] of p.transportListeners||[])p.audio.removeEventListener(name,fn);try{p.audio.pause()}catch{}URL.revokeObjectURL(p.url);if(meta.voiceAudio===p.audio)meta.voiceAudio=null;if(p.button?.isConnected){p.button.textContent=p.resetLabel||'▶';p.button.setAttribute('aria-pressed','false');p.button.removeAttribute('aria-busy');if(p.resetAria!=null)p.button.setAttribute('aria-label',p.resetAria)}resetTransport(p)}
  function stopCapture(v,keep=false){
    const r=v?.capture;if(!r)return;v.capture=null;clearInterval(r.timer);clearTimeout(r.limit);r.keep=keep;
    for(const [track,fn] of r.trackListeners||[])track.removeEventListener?.('ended',fn);
    if(!keep){r.cancelled=true;if(typeof r.audioChangedBefore==='boolean')v.audioChanged=r.audioChangedBefore}
    try{if(r.recorder?.state!=='inactive')r.recorder?.stop()}catch{}
    r.stream?.getTracks().forEach(t=>t.stop());if(meta.voiceRec===r)meta.voiceRec=null;
  }
  function dispose(){const old=view;view=null;serial++;if(old){old.seq++;old.loadSeq++;clearTimeout(old.decodeTimer);stopCapture(old);for(const tx of old.transactions)try{tx.abort()}catch{}revoke(old)}stopPreview();stopPlayer()}
  function shell(){return '<p data-vs-status role="status" aria-live="polite" class="caption"></p><p id="voice-studio-error" data-vs-error role="alert" tabindex="-1" class="vs-error" hidden></p>';}
  function bind(root,kind,clip=null){
    dispose();const v={root,kind,clip,identity:identity(),scope:b11Scope(),pet:currentPet().id,seq:0,loadSeq:0,id:++serial,urls:new Set(),transactions:new Set(),phase:'ready',capture:null,busy:false,audioChanged:false,repeat:false};
    view=v;root.dataset.voiceStudio='';root.insertAdjacentHTML('afterbegin',shell());return v;
  }
  function markInitial(v){const sheet=v.root.closest('.modal');if(sheet&&typeof modalDraftSnapshot==='function')sheet._initial=modalDraftSnapshot(sheet)}
  async function readAll(v){
    const rows=await voiceTx('readonly',st=>voiceReq(st.getAll()));requireView(v);let own=(rows||[]).filter(c=>c.scope===v.scope);
    // Preserve Claude batch 12's deleted-pet cleanup, with this view's captured scope rechecked in the write transaction.
    if(typeof b12PetsLoaded==='function'&&b12PetsLoaded()){
      const ids=new Set(meta.state.pets.map(p=>p.id));
      if(own.some(c=>c.pet_id&&!ids.has(c.pet_id))){
        const result=await transaction(v,(store,current)=>{if(!b12PetsLoaded())return {keep:current,removed:[]};const pets=new Set(meta.state.pets.map(p=>p.id)),drop=current.filter(c=>c.pet_id&&!pets.has(c.pet_id));for(const c of drop)store.delete(c.id);return {keep:current.filter(c=>!drop.includes(c)),removed:drop.map(c=>c.id)}},false);
        own=result.keep;requireView(v);if(result.removed.length){try{const pr=voicePrefs();if(result.removed.includes(pr.launch_id))b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false})}catch{}broadcast(v)}
      }
    }
    return own.sort((a,b)=>String(a.created_at).localeCompare(String(b.created_at)));
  }
  async function getClip(v,id){const c=await voiceTx('readonly',st=>voiceReq(st.get(String(id))));requireView(v);if(!c||c.scope!==v.scope)throw Error(copy('找不到這段錄音，請重新讀取清單。','This clip is missing. Reload the list.'));return c}
  function stamp(c){return JSON.stringify([c.id,c.scope,c.pet_id,c.name,c.duration,c.created_at,c.updated_at,c.revision||0,c.bytes?.byteLength??c.blob?.size??null])}
  function sameClip(a,b){if(!a||!b||stamp(a)!==stamp(b))return false;if(a.bytes instanceof Uint8Array||b.bytes instanceof Uint8Array)return a.bytes instanceof Uint8Array&&b.bytes instanceof Uint8Array&&a.bytes.length===b.bytes.length&&a.bytes.every((x,i)=>x===b.bytes[i]);return true}
  function prepareMarker(){try{localStorage.setItem('pawdays-voice-present','1')}catch{throw Error(copy('這台裝置無法確認錄音保存狀態；音檔與輸入仍保留，可先下載 WAV 或釋放空間後重試。','This device could not confirm storage. Your audio and entries remain available; download WAV or free space and retry.'))}}
  async function transaction(v,work,mark=true){
    requireView(v);if(mark)prepareMarker();
    const execute=async()=>{
      requireView(v);const db=await voiceDb();try{
        requireView(v);return await new Promise((resolve,reject)=>{
          const tx=db.transaction('clips','readwrite'),store=tx.objectStore('clips');v.transactions.add(tx);let result,error;
          tx.oncomplete=()=>{v.transactions.delete(tx);resolve(result)};
          tx.onerror=tx.onabort=()=>{v.transactions.delete(tx);reject(error||tx.error||Error(copy('沒有保存，請保留音檔並重試。','Nothing was saved. Keep the audio and retry.')))};
          const req=store.getAll();req.onsuccess=()=>{try{requireView(v);result=work(store,(req.result||[]).filter(c=>c.scope===v.scope))}catch(e){error=e;tx.abort()}};
          req.onerror=()=>{error=req.error;tx.abort()};
        });
      }finally{db.close()}
    };
    return navigator.locks?.request?await navigator.locks.request('pawdays-voice-write:'+v.scope,execute):await execute();
  }
  function broadcast(v){try{channel?.postMessage({type:'changed',scope:v.scope})}catch{}}
  function compareOld(v,rows){const row=rows.find(c=>c.id===v.clip?.id);if(!sameClip(row,v.clip))throw Error(copy('這段錄音已在其他視窗修改或刪除；這裡的音檔與輸入仍保留，可先下載，再重新開啟清單。','This clip changed or was deleted in another window. Your audio and entries remain; download them before reopening the list.'));return row}
  function busy(v,enabled){
    if(!alive(v))return;v.busy=enabled;v.root.setAttribute('aria-busy',String(enabled));
    for(const n of v.root.querySelectorAll('button,input')){if(enabled){n.dataset.vsWasDisabled=String(n.disabled);n.disabled=true}else if(Object.hasOwn(n.dataset,'vsWasDisabled')){n.disabled=n.dataset.vsWasDisabled==='true';delete n.dataset.vsWasDisabled}}
  }
  async function manage(){
    dispose();modal(copy('毛孩的聲音','Pet voice'),'<div data-voice-manage></div>');const v=bind(document.querySelector('[data-voice-manage]'),'manage');
    status(v,copy('正在讀取這台裝置的錄音…','Loading clips from this device…'));
    try{
      await voiceMarkerSync();requireView(v);const list=await readAll(v);v.rows=new Map(list.map(c=>[c.id,c]));const pr=voicePrefs(),limit=voiceLimit(),pets=new Map(meta.state.pets.map(p=>[p.id,p.name]));
      const rows=list.map(c=>'<div class="entry voice-row" data-voice-id="'+html(c.id)+'"><div class="entry-text"><strong>'+html(c.name)+'</strong><small>'+html((pets.get(c.pet_id)||copy('原毛孩','Original pet'))+' · '+Number(c.duration).toFixed(1)+copy(' 秒',' s'))+(pr.launch_id===c.id?' · '+html(copy('開場聲音','Opening sound')):'')+'</small><div class="voice-btns">'+
        '<button type="button" class="mini-button" data-action="voicePlay" data-id="'+html(c.id)+'" aria-label="'+html(copy('播放 '+c.name,'Play '+c.name))+'" aria-pressed="false">▶</button><button type="button" class="mini-button" data-action="voiceEdit" data-id="'+html(c.id)+'">'+html(copy('剪輯','Trim'))+'</button>'+action('rename',copy('改名','Rename'),'data-clip="'+html(c.id)+'"')+action('download',copy('準備 WAV 下載','Prepare WAV download'),'data-clip="'+html(c.id)+'"')+
        (pr.launch_id===c.id?'':'<button type="button" class="mini-button" data-action="voiceLaunch" data-id="'+html(c.id)+'">'+html(copy('設為開場','Use on open'))+'</button>')+'<button type="button" class="mini-button record-delete" data-action="voiceDelete" data-id="'+html(c.id)+'">'+html(copy('刪除','Delete'))+'</button></div>'+transportMarkup(c)+'<div data-vs-ready data-vs-clip="'+html(c.id)+'"></div></div></div>').join('');
      v.root.insertAdjacentHTML('beforeend','<p class="caption" data-voice-plan>'+html(copy('免費方案可保存 '+limit+' 段錄音（目前 '+list.length+' 段）。','Free plan keeps '+limit+' clip ('+list.length+' saved).'))+'</p>'+rows+
        (list.length<limit?'<button type="button" class="button wide" data-action="voiceRecord">🎙 '+html(copy('錄一段（最長 10 秒）','Record (up to 10 s)'))+'</button>':'<p class="card-note" data-voice-full>'+html(copy('已達免費上限。可改名、剪輯或下載現有錄音；要換一段也可在剪輯裡重新錄製。','Free limit reached. Rename, trim or download the clip. You can also replace its audio in the editor.'))+'</p>')+
        (list.length?'<label class="check-row"><input type="checkbox" data-voice-open'+(pr.play_on_open?' checked':'')+'> '+html(copy('打開 App 時先播放開場聲音','Play the opening sound when the app opens'))+'</label>':'<p>'+html(copy('還沒有錄音。可以使用麥克風或選取音檔。','No clips yet. Use the microphone or pick an audio file.'))+'</p>')+
        action('reload',copy('重新讀取清單','Reload list'))+'<p class="smallprint">'+html(copy('錄音只存在這台裝置，不會上傳，也不在備份 ZIP 裡。下載 WAV 後請確認檔案已存妥。付費錄音上限尚未開通，不會收費。','Clips stay on this device and are not uploaded or included in the backup ZIP. Check that downloaded WAV files are saved. The paid clip limit is not available; nothing is charged.'))+'</p>');
      status(v,'');markInitial(v);
    }catch(e){if(alive(v)){status(v,'');fail(v,e);v.root.insertAdjacentHTML('beforeend',action('reload',copy('重試讀取','Retry loading'))+'<button type="button" class="button outline" data-action="voiceRecord">'+html(copy('先錄製並下載','Record and download first'))+'</button>')}}
  }
  function openEditor(clip=null){
    identity();dispose();voiceEditor(clip);const root=document.querySelector('[data-voice-editor]'),v=bind(root,'editor',clip),form=root.querySelector('form[data-form=voiceSave]');
    v.form=form;v.seq=0;form.noValidate=true;
    root.querySelector('[data-voice-stage=record]')?.insertAdjacentHTML('beforeend',action('cancel-capture',copy('取消錄音','Cancel recording'),'hidden data-vs-cancel'));
    if(clip)root.insertAdjacentHTML('afterbegin','<div data-vs-replacement hidden><button type="button" class="button wide" data-action="voiceRecStart">🎙 '+html(copy('開始錄音','Start recording'))+'</button><p data-voice-timer class="caption"></p>'+action('cancel-capture',copy('取消錄音','Cancel recording'),'data-vs-cancel')+'</div>');
    form.querySelector('[data-voice-length]').insertAdjacentHTML('afterend','<svg class="vs-wave" data-vs-wave viewBox="0 0 288 80" role="img" aria-label="'+html(copy('聲音波形與剪輯範圍','Audio waveform and selected range'))+'"><path data-vs-wave-path></path><rect data-vs-wave-range y="0" height="80"></rect></svg>');
    form.querySelector('[data-voice-cut]').insertAdjacentHTML('beforebegin','<div class="vs-grid"><label class="field">'+html(copy('精確開始秒數','Exact start in seconds'))+'<input class="input" type="text" inputmode="decimal" autocomplete="off" maxlength="5" name="voice_start_exact" step="0.1" min="0" required></label><label class="field">'+html(copy('精確結束秒數','Exact end in seconds'))+'<input class="input" type="text" inputmode="decimal" autocomplete="off" maxlength="5" name="voice_end_exact" step="0.1" min="0" required></label></div>');
    form.querySelector('[data-action=voicePreview]').setAttribute('aria-pressed','false');
    form.querySelector('[data-action=voicePreview]').insertAdjacentHTML('afterend',action('repeat',copy('循環試聽：關','Repeat preview: off'),'aria-pressed="false" data-vs-repeat')+'<div class="vs-progress" data-vs-preview-progress hidden><span>'+html(copy('試聽進度','Preview progress'))+'</span><progress max="10" value="0" aria-label="'+html(copy('剪輯試聽進度','Trim preview progress'))+'"></progress><output aria-live="off">0.0 / 0.0</output></div>'+fineControls());
    form.insertAdjacentHTML('beforeend','<div class="vs-actions">'+action('reset',copy('重設剪輯','Reset trim'))+action('record-again',copy('重新錄音','Record again'))+action('pick-file',copy('更換音檔','Replace audio file'))+action('download-draft',copy('準備這段 WAV 下載','Prepare this trim as WAV'))+'</div><div data-vs-ready></div><p class="caption" data-vs-name-count></p><p class="smallprint">'+html(copy('音檔上限 8 MB、原始長度最長 120 秒；保存與下載只取選定的 0.5～10 秒。更換音檔後須按「儲存錄音」才會取代原錄音。','Files: up to 8 MB and 120 seconds. Save or download a selected 0.5–10 seconds. Replacement audio only overwrites the saved clip when you choose Save clip.'))+'</p>');
    root.insertAdjacentHTML('beforeend',action('cancel-capture',copy('取消讀取音檔','Cancel loading audio'),'hidden data-vs-cancel-load')+(clip?'<div data-vs-recovery hidden>'+action('retry-source',copy('重試讀取原錄音','Retry loading the saved clip'))+action('pick-file',copy('改選其他音檔','Choose another audio file'))+action('record-again',copy('重新錄音','Record again'))+'</div>':''));
    // A single picker keeps the existing file-input contract, including old tests and Safari.
    if(!root.querySelector('[data-voice-file]'))root.insertAdjacentHTML('beforeend','<input type="file" accept="audio/*" data-voice-file hidden>');
    form.querySelector('.vs-actions').insertAdjacentHTML('afterbegin',action('undo',copy('復原剪輯','Undo trim'),'data-vs-history="undo" disabled')+action('redo',copy('重做剪輯','Redo trim'),'data-vs-history="redo" disabled'));
    form.querySelector('.vs-actions').insertAdjacentHTML('afterend','<p class="caption">'+html(copy('復原／重做只在這個視窗保留最多 20 步；更換音檔會重新開始，不會復原已保存的錄音。','Undo/redo keeps up to 20 steps in this view. Loading another file resets it; it does not undo saved audio.'))+'</p>');
    v.history=[];v.historyIndex=-1;updateName(v);markInitial(v);return v;
  }
  async function edit(id){
    const old=view,origin={identity:identity(),scope:b11Scope(),root:document.querySelector('.modal')},token=++serial;if(old){if(old.busy)return;busy(old,true)}
    try{const c=await voiceTx('readonly',st=>voiceReq(st.get(String(id))));if(identity()!==origin.identity||serial!==token||document.querySelector('.modal')!==origin.root)return;if(!c||c.scope!==origin.scope)throw Error(copy('找不到這段錄音，請重新讀取清單。','This clip is missing. Reload the list.'));const v=openEditor(c);await useBlob(v,voiceClipBlob(c),true)}finally{if(old&&alive(old))busy(old,false)}
  }
  function updateName(v){const name=v.form?.elements.voice_name;if(name){v.root.querySelector('[data-vs-name-count]').textContent=copy('名稱 ','Name ')+name.value.length+' / 20';}}
  function fineControls(){
    const n=(kind,delta,label)=>action('nudge',label,'data-vs-nudge="'+kind+'" data-vs-delta="'+delta+'"');
    return '<details class="vs-fine"><summary>'+html(copy('微調剪輯區段','Fine-tune the trim'))+'</summary><p class="caption">'+html(copy('每次移動 0.1 秒；區段長度維持 0.5～10 秒。','Move by 0.1 seconds; trims stay within 0.5–10 seconds.'))+'</p><div class="vs-fine-grid">'+
      n('start',-1,copy('開始 −0.1 秒','Start −0.1 s'))+n('start',1,copy('開始 +0.1 秒','Start +0.1 s'))+n('end',-1,copy('結束 −0.1 秒','End −0.1 s'))+n('end',1,copy('結束 +0.1 秒','End +0.1 s'))+n('span',-1,copy('整段往前 0.1 秒','Move trim back 0.1 s'))+n('span',1,copy('整段往後 0.1 秒','Move trim forward 0.1 s'))+
      action('edge',copy('選最前面 10 秒','First 10 seconds'),'data-vs-edge="first"')+action('edge',copy('選最後面 10 秒','Last 10 seconds'),'data-vs-edge="last"')+'</div></details>';
  }
  function shifted(v,range,kind,delta){
    if(!['start','end','span'].includes(kind)||![-1,1].includes(delta))return null;
    const s=Math.round(range.start*10)+(kind==='end'?0:delta),e=Math.round(range.end*10)+(kind==='start'?0:delta),max=Math.round(v.max*10);
    return s>=0&&e<=max&&e-s>=MIN*10&&e-s<=MAX*10?{start:s/10,end:e/10}:null;
  }
  function fineState(v){
    let range;try{range=selection(v)}catch{}
    for(const b of v.root.querySelectorAll('[data-vs-nudge]'))b.disabled=v.busy||!range||!shifted(v,range,b.dataset.vsNudge,Number(b.dataset.vsDelta));
    for(const b of v.root.querySelectorAll('[data-vs-edge]'))b.disabled=v.busy||!v.buffer;
    for(const b of v.root.querySelectorAll('[data-vs-history]'))b.disabled=v.busy||(b.dataset.vsHistory==='undo'?v.historyIndex<=0:v.historyIndex>=v.history.length-1);
  }
  function rememberRange(v,range){
    if(v.restoringHistory)return;const previous=v.history[v.historyIndex];if(previous&&previous.start===range.start&&previous.end===range.end)return;
    v.history.splice(v.historyIndex+1);v.history.push(range);if(v.history.length>21)v.history.shift();v.historyIndex=v.history.length-1;
  }
  function applyRange(v,range){
    v.form.elements.voice_start_exact.value=String(range.start);v.form.elements.voice_end_exact.value=String(range.end);sync(v,'end',true);
  }
  function wavePath(buffer){
    const bins=72,paths=[];for(let bin=0;bin<bins;bin++){let peak=0;const start=Math.floor(bin*buffer.length/bins),end=Math.floor((bin+1)*buffer.length/bins),step=Math.max(1,Math.floor((end-start)/256));
      for(let n=start;n<end;n+=step){let x=0;for(let c=0;c<buffer.numberOfChannels;c++)x+=buffer.getChannelData(c)[n]||0;peak=Math.max(peak,Math.abs(x/buffer.numberOfChannels))}const h=Math.max(1,Math.min(36,peak*36));paths.push('M'+(bin*4+2)+' '+(40-h).toFixed(1)+'V'+(40+h).toFixed(1));}
    return paths.join('');
  }
  function sync(v,changed='end',fromNumbers=false){
    if(!alive(v)||!v.buffer)return;stopPreview();revoke(v);v.seq++;const f=v.form,max=v.max;
    if(fromNumbers){
      try{const r=selection(v);f.elements.start.value=String(r.start);f.elements.end.value=String(r.end);clearError(v)}catch(e){fail(v,e,['voice_start_exact','voice_end_exact']);fineState(v);return}
    }else{
      let s=Number(f.elements.start.value),e=Number(f.elements.end.value);
      if(changed==='start'){if(e-s>MAX)e=s+MAX;if(e-s<MIN)e=Math.min(max,s+MIN);if(e-s<MIN)s=Math.max(0,e-MIN)}else{if(e-s>MAX)s=e-MAX;if(e-s<MIN)s=Math.max(0,e-MIN);if(e-s<MIN)e=Math.min(max,s+MIN)}
      f.elements.start.value=String(Math.round(s*10)/10);f.elements.end.value=String(Math.round(e*10)/10);
      f.elements.voice_start_exact.value=f.elements.start.value;f.elements.voice_end_exact.value=f.elements.end.value;clearError(v);
    }
    const s=Number(f.elements.start.value),e=Number(f.elements.end.value);
    f.querySelector('[data-voice-start-out]').textContent=s.toFixed(1);f.querySelector('[data-voice-end-out]').textContent=e.toFixed(1);f.querySelector('[data-voice-cut]').textContent=copy('剪輯後 '+(e-s).toFixed(1)+' 秒','Trimmed: '+(e-s).toFixed(1)+' s');
    for(const [name,value] of [['start',s],['end',e]])f.elements[name].setAttribute('aria-valuetext',value.toFixed(1)+copy(' 秒',' seconds'));
    const rect=f.querySelector('[data-vs-wave-range]');rect.setAttribute('x',String(288*s/max));rect.setAttribute('width',String(288*(e-s)/max));
    rememberRange(v,{start:s,end:e});fineState(v);previewProgress(v,0,e-s);
  }
  function selection(v){
    const f=v.form,parse=n=>{let value=typeof b12Digits==='function'?b12Digits(n.value):n.value.trim();if(/^\d+,\d$/.test(value))value=value.replace(',','.');return /^\d{1,3}(?:\.\d)?$/.test(value)?Number(value):NaN},start=parse(f.elements.voice_start_exact),end=parse(f.elements.voice_end_exact);
    if(!f.elements.voice_start_exact.value||!f.elements.voice_end_exact.value||!Number.isFinite(start)||!Number.isFinite(end)||start<0||end>v.max+1e-6||end-start<MIN-1e-6||end-start>MAX+1e-6){const error=Error(copy('請輸入音檔範圍內、先後正確的秒數；剪輯長度需為 0.5～10 秒。','Enter start and end times within this audio, in order, for a 0.5–10 second trim.'));error.voiceFields=['voice_start_exact','voice_end_exact'];throw error}
    return {start,end};
  }
  function ready(v){
    if(!alive(v))return;v.phase='ready';const rec=v.root.querySelector('[data-voice-stage=record]'),replacement=v.root.querySelector('[data-vs-replacement]');
    if(rec)rec.hidden=!!v.buffer;if(replacement)replacement.hidden=true;if(v.form)v.form.hidden=!v.buffer;
    const loading=v.root.querySelector('[data-vs-cancel-load]'),recovery=v.root.querySelector('[data-vs-recovery]');if(loading)loading.hidden=true;if(recovery)recovery.hidden=!!v.buffer;
    for(const b of v.root.querySelectorAll('[data-action=voiceRecStart],[data-action=voiceRecStop]')){b.disabled=false;b.dataset.action='voiceRecStart';b.textContent='🎙 '+copy('開始錄音','Start recording')}
    v.root.querySelectorAll('[data-vs-cancel]').forEach(b=>b.hidden=true);status(v,'');
  }
  async function useBlob(v,blob,initial=false){
    requireView(v);if(v.busy)throw Error(copy('正在保存，請完成後再更換音檔。','Finish saving before replacing the audio.'));
    stopCapture(v);stopPreview();stopPlayer();revoke(v);clearError(v);clearTimeout(v.decodeTimer);v.seq++;const seq=++v.loadSeq;ready(v);
    if(!blob?.size||blob.size>MAX_FILE)throw Error(copy('請選擇非空白、8 MB 以內的音檔。','Choose a nonempty audio file up to 8 MB.'));
    v.phase='decoding';v.form.hidden=true;v.root.querySelector('[data-vs-cancel-load]').hidden=false;const recovery=v.root.querySelector('[data-vs-recovery]');if(recovery)recovery.hidden=true;status(v,copy('正在讀取音檔，完成前不會更動剪輯…','Reading audio; your trim stays unchanged until it is ready…'));
    const timeout=setTimeout(()=>{if(alive(v)&&seq===v.loadSeq){cancelCapture(v);fail(v,Error(copy('音檔讀取時間過長，尚未更動原錄音。請重試或選擇其他音檔。','Audio loading took too long. The saved clip is unchanged. Retry or choose another file.')))}},15000);v.decodeTimer=timeout;
    const submit=v.form.querySelector('button[type=submit]');submit.disabled=true;
    try{
      const bytes=await blob.arrayBuffer();requireView(v);if(seq!==v.loadSeq)return;
      const buffer=await voiceDecode(bytes);requireView(v);if(seq!==v.loadSeq)return;
      // WebKit's PCM resampler can discard a few samples; allow eight, never a whole tenth.
      const tolerance=Math.max(0.0001,8/buffer.sampleRate);
      if(!Number.isFinite(buffer.duration)||buffer.duration<MIN-tolerance||buffer.duration>MAX_SOURCE+tolerance||!buffer.length||buffer.numberOfChannels>8)throw Error(copy('原始音檔需為 0.5～120 秒且最多 8 聲道；請先縮短音檔再選取。','Source audio must be 0.5–120 seconds with up to 8 channels. Shorten the file and try again.'));
      v.buffer=buffer;v.root._buffer=buffer;v.max=Math.floor((buffer.duration+tolerance)*10)/10;v.phase='ready';v.audioChanged=!initial;v.history=[];v.historyIndex=-1;
      for(const name of ['start','end','voice_start_exact','voice_end_exact'])v.form.elements[name].max=String(v.max);
      v.form.elements.start.value='0';v.form.elements.end.value=String(Math.min(v.max,MAX));
      const originalSeconds=Math.abs(buffer.duration-Math.round(buffer.duration*10)/10)<=tolerance?buffer.duration.toFixed(1):buffer.duration.toFixed(2);
      v.form.querySelector('[data-voice-length]').textContent=copy('原始長度 '+originalSeconds+' 秒；以 0.1 秒剪輯，可選至 '+v.max.toFixed(1)+' 秒。','Original '+originalSeconds+' s; trim in 0.1-second steps up to '+v.max.toFixed(1)+' s.');
      v.form.querySelector('[data-vs-wave-path]').setAttribute('d',wavePath(buffer));sync(v);ready(v);status(v,copy('音檔已準備，可以剪輯、試聽或下載；按儲存後才會更新錄音。','Audio is ready to trim, preview or download. Choose Save clip to update the saved recording.'));if(initial)markInitial(v);
    }catch(e){if(alive(v)&&seq===v.loadSeq){ready(v);fail(v,e)}}finally{clearTimeout(timeout);if(alive(v)&&v.phase!=='decoding')submit.disabled=false}
  }
  function cancelCapture(v){if(!alive(v))return;v.seq++;v.loadSeq++;clearTimeout(v.decodeTimer);stopCapture(v);stopPreview();ready(v);status(v,copy('已取消；尚未保存的音檔仍保留。','Cancelled. Any previous unsaved audio is still available.'));v.form.querySelector('button[type=submit]').disabled=false;}
  async function record(v){
    requireView(v);if(v.busy||['permission','recording','decoding'].includes(v.phase))return;
    if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined')throw Error(copy('這個瀏覽器不能直接錄音，請改用「從檔案選取」。','This browser cannot record. Pick an audio file instead.'));
    voiceCtx();clearError(v);stopPreview();stopPlayer();revoke(v);const seq=++v.seq;v.phase='permission';
    const stage=v.root.querySelector('[data-voice-stage=record]')||v.root.querySelector('[data-vs-replacement]');stage.hidden=false;v.form.hidden=true;
    const btn=stage.querySelector('[data-action=voiceRecStart]'),timer=stage.querySelector('[data-voice-timer]');btn.disabled=true;
    stage.querySelector('[data-vs-cancel]').hidden=false;status(v,copy('請允許麥克風；也可取消後改用音檔。','Allow microphone access, or cancel and choose an audio file.'));
    let stream,rec;
    try{
      stream=await navigator.mediaDevices.getUserMedia({audio:true});
      if(!alive(v)||seq!==v.seq||document.visibilityState==='hidden'){stream.getTracks().forEach(t=>t.stop());if(alive(v)&&seq===v.seq)ready(v);return}
      const recorder=new MediaRecorder(stream),chunks=[],started=performance.now();rec={stream,recorder,seq,keep:false,cancelled:false,audioChangedBefore:v.audioChanged,trackListeners:[]};v.capture=rec;meta.voiceRec=rec;
      const interrupted=()=>{if(!alive(v)||v.capture!==rec||seq!==v.seq)return;stopCapture(v);ready(v);fail(v,Error(copy('麥克風已中斷，這次錄音尚未保存；原音檔與名稱仍保留，可重錄或選取音檔。','The microphone was interrupted. This recording was not saved; the previous audio and name are kept. Record again or choose a file.')))};
      for(const track of stream.getTracks()){track.addEventListener?.('ended',interrupted);rec.trackListeners.push([track,interrupted])}
      recorder.ondataavailable=e=>{if(e.data?.size)chunks.push(e.data)};
      recorder.onerror=()=>{if(alive(v)&&v.capture===rec){stopCapture(v);ready(v);fail(v,Error(copy('錄音中斷，尚未保存。請重新錄製或選取音檔。','Recording was interrupted and was not saved. Record again or choose a file.')))}};
      recorder.onstop=async()=>{
        clearInterval(rec.timer);clearTimeout(rec.limit);for(const [track,fn] of rec.trackListeners)track.removeEventListener?.('ended',fn);stream.getTracks().forEach(t=>t.stop());if(meta.voiceRec===rec)meta.voiceRec=null;if(v.capture===rec)v.capture=null;
        if(rec.cancelled||!alive(v)||seq!==v.seq)return;
        if(!rec.keep){v.audioChanged=rec.audioChangedBefore;ready(v);fail(v,Error(copy('錄音意外停止，尚未保存；原音檔與名稱仍保留，可重錄或選取音檔。','Recording stopped unexpectedly and was not saved. The previous audio and name are kept. Record again or choose a file.')));return;}
        ready(v);await useBlob(v,new Blob(chunks,{type:recorder.mimeType||'audio/webm'}));
      };
      recorder.start();v.phase='recording';v.audioChanged=true;btn.disabled=false;btn.dataset.action='voiceRecStop';btn.textContent='■ '+copy('停止錄音','Stop recording');if(timer){timer.setAttribute('role','timer');timer.setAttribute('aria-live','off')}status(v,copy('正在錄音；最長 10 秒會自動停止。','Recording; stops automatically after 10 seconds.'));
      rec.timer=setInterval(()=>{if(!alive(v)){stopCapture(v);return}if(timer)timer.textContent=Math.min(MAX,(performance.now()-started)/1000).toFixed(1)+' / 10'+copy(' 秒',' s')},100);
      rec.limit=setTimeout(()=>{if(alive(v)&&v.capture===rec)stopCapture(v,true)},MAX*1000);
    }catch(e){stream?.getTracks().forEach(t=>t.stop());if(rec)stopCapture(v);if(alive(v)&&seq===v.seq){ready(v);throw Error(copy(e?.name==='NotAllowedError'?'沒有麥克風權限；可到系統設定允許，或改用「從檔案選取」。':'麥克風無法開始錄音；請確認沒有被其他 App 使用，或改用音檔。',e?.name==='NotAllowedError'?'Microphone access was denied. Allow it in Settings or pick an audio file.':'Recording could not start. Check whether another app is using the microphone, or choose an audio file.'))}}
  }
  async function previewTrim(v){
    requireView(v);if(preview?.view===v||previewPending?.view===v){stopPreview();return}if(!v.buffer||v.phase!=='ready')throw Error(copy('請等音檔讀取完成再試聽。','Wait for the audio to finish loading.'));
    const range=selection(v);stopPreview();stopPlayer();const token=previewSeq,ctx=voiceCtx(),b=v.root.querySelector('[data-action=voicePreview]');previewPending={view:v,token};
    b.textContent='■ '+copy('取消試聽','Cancel preview');b.setAttribute('aria-pressed','true');b.setAttribute('aria-busy','true');
    try{
      await ctx.resume?.();requireView(v);if(token!==previewSeq)return;previewPending=null;
      const source=ctx.createBufferSource();source.buffer=v.buffer;source.connect(ctx.destination);const end=Math.min(range.end,v.buffer.duration),duration=end-range.start,p={view:v,source,ctx,started:ctx.currentTime,duration,loop:v.repeat,frame:0};preview=p;
      b.textContent='■ '+copy('停止試聽','Stop preview');b.removeAttribute('aria-busy');source.onended=()=>{if(preview===p)stopPreview()};
      source.loop=p.loop;if(p.loop){source.loopStart=range.start;source.loopEnd=end;source.start(0,range.start)}else source.start(0,range.start,duration);
      const frame=()=>{if(preview!==p||!alive(v))return;const elapsed=Math.max(0,ctx.currentTime-p.started);previewProgress(v,p.loop?elapsed%duration:Math.min(duration,elapsed),duration);p.frame=requestAnimationFrame(frame)};frame();
    }catch(e){if(token!==previewSeq)return;stopPreview();throw e}
  }
  async function safePlayBlob(blob){
    const scope=identity(),root=document.querySelector('.modal');stopPlayer();stopPreview();const url=URL.createObjectURL(blob),audio=new Audio(url),p={url,audio,scope,root,cancelled:false};player=p;meta.voiceAudio=audio;
    const cleanup=()=>{if(player===p)stopPlayer(false)};audio.addEventListener('ended',cleanup,{once:true});audio.addEventListener('error',cleanup,{once:true});
    const cancelled=()=>{const e=Error(copy('播放已取消。','Playback cancelled.'));e.voiceCancelled=true;return e};
    try{await audio.play();if(p.cancelled||identity()!==scope||root&&!root.isConnected){cleanup();throw cancelled()}return audio}catch(e){const wasCancelled=p.cancelled;cleanup();if(wasCancelled)throw cancelled();throw e}
  }
  async function play(id){
    const v=view;requireView(v);if(player?.clip===id){stopPlayer();return}const c=v.rows?.get(id);if(!c||c.scope!==v.scope||v.changed)throw Error(copy('錄音清單已變更，請重新讀取後播放。','The clip list changed. Reload it before playing.'));
    // The clip was already loaded for this list: initiate play inside the actual tap, before any IndexedDB await.
    clearError(v);const task=safePlayBlob(voiceClipBlob(c)),p=player;
    if(p){p.clip=id;const b=[...v.root.querySelectorAll('[data-action=voicePlay]')].find(b=>b.dataset.id===id);p.button=b;if(b){p.resetAria=b.getAttribute('aria-label');b.textContent='■';b.setAttribute('aria-pressed','true');b.setAttribute('aria-busy','true');b.setAttribute('aria-label',copy('停止播放 '+c.name,'Stop playing '+c.name))}attachTransport(p,v,c)}
    try{await task;if(player===p){p.pending=false;p?.button?.removeAttribute('aria-busy');refreshTransport(p)}}catch(e){if(!e.voiceCancelled)throw e}
  }
  function transportMarkup(c){
    const duration=Number.isFinite(Number(c.duration))&&Number(c.duration)>0?Math.min(MAX_SOURCE,Number(c.duration)):0;
    return '<div class="vs-transport" data-vs-transport><label class="field">'+html(copy('播放位置','Playback position'))+'<input type="range" min="0" max="'+duration+'" step="0.1" value="0" data-vs-seek disabled aria-valuetext="'+html('0.0 / '+seconds(duration)+copy(' 秒',' s'))+'"></label><output data-vs-play-time aria-live="off">0.0 / '+seconds(duration)+html(copy(' 秒',' s'))+'</output>'+action('pause',copy('暫停播放','Pause playback'),'data-clip="'+html(c.id)+'" data-vs-pause disabled aria-pressed="false"')+'<p class="caption" data-vs-transport-status>'+html(copy('播放後可暫停、繼續或移動位置。','Play the clip to pause, resume or seek.'))+'</p></div>';
  }
  function resetTransport(p){
    const root=p?.transport;if(!root?.isConnected)return;const seek=root.querySelector('[data-vs-seek]'),pause=root.querySelector('[data-vs-pause]');
    seek.value='0';seek.disabled=true;seek.setAttribute('aria-valuetext','0.0 / '+seconds(Number(seek.max))+copy(' 秒',' s'));root.querySelector('[data-vs-play-time]').textContent='0.0 / '+seconds(Number(seek.max))+copy(' 秒',' s');pause.disabled=true;pause.textContent=copy('暫停播放','Pause playback');pause.setAttribute('aria-pressed','false');root.querySelector('[data-vs-transport-status]').textContent=copy('已停止；下次播放會從頭開始。','Stopped. The next playback starts from the beginning.');
  }
  function refreshTransport(p){
    if(player!==p||!p.transport?.isConnected||!alive(p.view))return;
    const a=p.audio,known=a.readyState>=1&&Number.isFinite(a.duration)&&a.duration>0&&a.duration<=MAX_SOURCE,duration=known?a.duration:p.duration,time=known&&Number.isFinite(a.currentTime)?Math.max(0,Math.min(duration,a.currentTime)):0;
    const seek=p.transport.querySelector('[data-vs-seek]'),pause=p.transport.querySelector('[data-vs-pause]');seek.max=String(duration);seek.value=String(time);seek.disabled=p.pending||!known;seek.setAttribute('aria-valuetext',seconds(time)+' / '+seconds(duration)+copy(' 秒',' s'));
    p.transport.querySelector('[data-vs-play-time]').textContent=seconds(time)+' / '+seconds(duration)+copy(' 秒',' s');pause.disabled=!!p.pending;pause.textContent=a.paused?copy('繼續播放','Resume playback'):copy('暫停播放','Pause playback');pause.setAttribute('aria-pressed',String(!!a.paused));
    p.transport.querySelector('[data-vs-transport-status]').textContent=p.pending?copy('正在等候播放回應…','Waiting for playback…'):a.paused?copy('已暫停，可繼續或移動播放位置。','Paused. Resume or move the playback position.'):known?copy('播放中','Playing'):copy('播放中；這個瀏覽器尚未提供可定位的時間資訊。','Playing. This browser has not provided seekable timing information.');
    if(p.button){if(p.pending)p.button.setAttribute('aria-busy','true');else p.button.removeAttribute('aria-busy')}
  }
  function attachTransport(p,v,c){
    p.view=v;p.duration=Number.isFinite(Number(c.duration))?Math.max(0,Math.min(MAX_SOURCE,Number(c.duration))):0;p.pending=true;
    p.transport=[...v.root.querySelectorAll('.voice-row')].find(row=>row.dataset.voiceId===c.id)?.querySelector('[data-vs-transport]');p.transportListeners=[];
    for(const name of ['loadedmetadata','durationchange','timeupdate','seeking','seeked','pause','playing']){const fn=()=>refreshTransport(p);p.audio.addEventListener(name,fn);p.transportListeners.push([name,fn])}refreshTransport(p);
  }
  async function pausePlayback(v,id){
    requireView(v);const p=player;if(!p||p.view!==v||p.clip!==id||p.pending)return;clearError(v);
    if(!p.audio.paused){p.audio.pause();refreshTransport(p);return}
    p.pending=true;refreshTransport(p);
    try{await p.audio.play();requireView(v);if(player===p){p.pending=false;refreshTransport(p)}}catch(e){if(p.cancelled||!alive(v))return;if(player===p)stopPlayer(false);throw e}
  }
  function seekPlayback(v,n){
    requireView(v);const p=player;if(!p||p.view!==v||p.pending||n.disabled||!p.transport?.contains(n))return;
    const duration=p.audio.duration,value=Number(n.value);if(p.audio.readyState<1||!Number.isFinite(duration)||duration<=0||duration>MAX_SOURCE||!Number.isFinite(value))return;
    clearError(v);try{p.audio.currentTime=Math.max(0,Math.min(duration,value));refreshTransport(p)}catch{refreshTransport(p);throw Error(copy('這個瀏覽器目前無法移動播放位置，可繼續播放或停止後重試。','This browser cannot seek right now. Continue playing, or stop and retry.'))}
  }
  async function openingPlay(){
    const sheet=document.querySelector('.modal');if(!sheet?._voiceBlob)return;const b=sheet.querySelector('[data-action=voiceSplashPlay]');
    if(player?.root===sheet){stopPlayer();if(b){b.textContent='▶ '+copy('聽聽牠的聲音','Play');b.setAttribute('aria-pressed','false');b.removeAttribute('aria-busy')}const s=sheet.querySelector('[data-voice-splash-state]');if(s)s.textContent=copy('已停止播放，可再點播放或直接進入首頁。','Playback stopped. Play again or continue to Home.');return}
    const task=safePlayBlob(sheet._voiceBlob),p=player;if(p&&b){p.button=b;p.resetLabel='▶ '+copy('聽聽牠的聲音','Play');b.textContent='■ '+copy('停止播放','Stop playback');b.setAttribute('aria-pressed','true');b.setAttribute('aria-busy','true')}
    try{const audio=await task;if(player===p&&sheet.isConnected){b?.removeAttribute('aria-busy');voiceSplashPlaying(sheet,audio)}}catch(e){if(!e.voiceCancelled)throw e}
  }
  async function save(v){
    requireView(v);if(v.busy)return;if(v.phase!=='ready'||!v.buffer)throw Error(copy('請先完成錄音或音檔讀取。','Finish recording or loading the audio first.'));
    const range=selection(v),name=v.form.elements.voice_name.value.trim();if(!name||name.length>20){const error=Error(copy('請填寫 20 字內的名稱。','Enter a name of up to 20 characters.'));error.voiceFields=['voice_name'];throw error}
    busy(v,true);stopPreview();revoke(v);status(v,copy('正在保存錄音，請稍候…','Saving the clip…'));const seq=v.seq;
    try{
      const bytes=new Uint8Array(await voiceWav(v.buffer,range.start,range.end).arrayBuffer());requireView(v);if(seq!==v.seq)throw Error(copy('剪輯內容已變更，請重新保存。','The trim changed. Save it again.'));
      const now=new Date().toISOString();await transaction(v,(store,rows)=>{
        const old=v.clip?compareOld(v,rows):null;if(!old&&rows.length>=voiceLimit())throw Error(copy('已達免費 1 段上限；音檔與輸入仍保留，可先下載或回清單編輯現有錄音。','The free one-clip limit has been reached. Your audio and entries remain; download them or edit the saved clip.'));
        const c={id:old?.id||crypto.randomUUID(),scope:v.scope,pet_id:old?.pet_id||v.pet,name,duration:Math.round((range.end-range.start)*10)/10,bytes,mime:'audio/wav',created_at:old?.created_at||now,updated_at:now,revision:(old?.revision||0)+1};store.put(c);return c;
      });
      broadcast(v);if(!alive(v))return;status(v,copy('錄音已保存。','Clip saved.'));
      // Preference failure cannot turn a confirmed audio write into a false "not saved" result.
      let preferenceWarning=false;try{const pr=voicePrefs();if(!pr.launch_id)b11Write(voicePrefsKey(),{...pr,launch_id:(await readAll(v))[0]?.id||''})}catch{preferenceWarning=true}
      if(!alive(v))return;await manage();if(view)status(view,preferenceWarning?copy('錄音已保存；開場設定尚未保存，可在清單重新設定。','Clip saved. The opening-sound setting was not saved; set it again in this list.'):copy('錄音已儲存（'+(range.end-range.start).toFixed(1)+' 秒）。','Clip saved ('+(range.end-range.start).toFixed(1)+' s).'));
    }finally{if(alive(v))busy(v,false)}
  }
  async function rename(id){
    const old=view;requireView(old);const clip=await getClip(old,id);requireView(old);
    modal(copy('錄音改名','Rename clip'),'<div data-vs-rename><form data-form="voiceStudioRename" novalidate><label class="field">'+html(copy('名稱（最多 20 字）','Name (up to 20 characters)'))+'<input class="input" name="voice_name" maxlength="20" required value="'+html(clip.name)+'"></label><button type="submit" class="button wide">'+html(copy('保存名稱','Save name'))+'</button></form></div>');
    const v=bind(document.querySelector('[data-vs-rename]'),'rename',clip);v.form=v.root.querySelector('form');markInitial(v);
  }
  async function saveRename(v){
    requireView(v);if(v.busy)return;const name=v.form.elements.voice_name.value.trim();if(!name||name.length>20)throw Error(copy('請填寫 20 字內的名稱。','Enter a name of up to 20 characters.'));
    busy(v,true);try{
      // Migrate legacy Blob storage without decoding or changing a single audio byte.
      const legacyBytes=v.clip.blob instanceof Blob?new Uint8Array(await v.clip.blob.arrayBuffer()):null;requireView(v);
      await transaction(v,(store,rows)=>{const old=compareOld(v,rows),updated={...old,name,updated_at:new Date().toISOString(),revision:(old.revision||0)+1};if(legacyBytes){updated.bytes=legacyBytes;delete updated.blob}store.put(updated)});
      broadcast(v);if(alive(v)){await manage();status(view,copy('名稱已更新，聲音內容保持原樣。','Name updated. The audio is unchanged.'))}
    }finally{if(alive(v))busy(v,false)}
  }
  async function remove(id){
    const v=view;requireView(v);if(v.busy||v.kind!=='manage')return;const btn=[...v.root.querySelectorAll('[data-action=voiceDelete]')].find(b=>b.dataset.id===id);if(!btn)return;
    if(btn.dataset.confirm!=='1'){btn.dataset.confirm='1';btn.textContent=copy('再按一次確認刪除','Tap again to delete');return}
    v.clip=v.rows.get(id);if(!v.clip)return;revoke(v);stopPlayer();busy(v,true);try{
      await transaction(v,(store,rows)=>{compareOld(v,rows);store.delete(id)});broadcast(v);let warn=false;
      if(alive(v)){try{const pr=voicePrefs();if(pr.launch_id===id)b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false})}catch{warn=true}await manage();status(view,warn?copy('錄音已刪除；開場設定尚未更新，請在清單檢查。','Clip deleted. Check the opening-sound setting in the list.'):copy('已刪除錄音。','Clip deleted.'))}
    }finally{if(alive(v))busy(v,false)}
  }
  async function launch(id){const v=view;requireView(v);await getClip(v,id);requireView(v);b11Write(voicePrefsKey(),{...voicePrefs(),launch_id:id});await manage()}
  const safeName=name=>'pawdays-voice-'+String(name||'clip').replace(/[\\/:*?"<>|\u0000-\u001f\u007f]/g,'_').slice(0,60).replace(/[. ]+$/g,'')+'.wav';
  async function download(v,id){
    requireView(v);if(v.busy||v.phase!=='ready')throw Error(copy('請先等目前操作完成。','Wait for the current operation to finish.'));stopPreview();revoke(v);const seq=++v.seq;let blob,name,holder;
    if(id){const c=await getClip(v,id);requireView(v);if(!sameClip(c,v.rows.get(id)))throw Error(copy('錄音已變更，請重新讀取清單。','The clip changed. Reload the list.'));blob=voiceClipBlob(c);name=c.name;holder=[...v.root.querySelectorAll('[data-vs-clip]')].find(n=>n.dataset.vsClip===id)}
    else{if(!v.buffer)throw Error(copy('請先選取音檔。','Choose an audio file first.'));const r=selection(v);blob=voiceWav(v.buffer,r.start,r.end);name=v.form.elements.voice_name.value.trim()||currentPet().name;holder=v.root.querySelector('[data-vs-ready]')}
    const bytes=new Uint8Array(await blob.arrayBuffer());requireView(v);if(seq!==v.seq)return;
    if(bytes.length<44||bytes.length>MAX_FILE||String.fromCharCode(...bytes.slice(0,4))!=='RIFF'||String.fromCharCode(...bytes.slice(8,12))!=='WAVE')throw Error(copy('錄音檔格式需要核對，沒有產生下載連結；原錄音仍保留。','The clip format needs checking. No download link was created; the saved clip remains.'));
    const url=URL.createObjectURL(new Blob([bytes],{type:'audio/wav'}));v.urls.add(url);const link=document.createElement('a');link.className='button outline';link.href=url;link.download=safeName(name);link.dataset.vsDownload='';link.textContent=copy('點此下載 WAV 音檔','Tap to download WAV');holder.replaceChildren(link);status(v,copy('已準備好，請親自點下載並確認檔案已存妥。','Ready. Tap the download link and check that the file is saved.'));
  }
  async function ownAction(name,node){
    const v=view;if(name==='reload')return manage();requireView(v);if(v.busy)return;
    if(name==='cancel-capture')return cancelCapture(v);
    if(name==='undo'||name==='redo'){const index=v.historyIndex+(name==='undo'?-1:1);if(v.kind!=='editor'||v.phase!=='ready'||index<0||index>=v.history.length)return;v.historyIndex=index;v.restoringHistory=true;try{applyRange(v,v.history[index])}finally{v.restoringHistory=false;}return;}
    if(name==='nudge'){const next=shifted(v,selection(v),node.dataset.vsNudge,Number(node.dataset.vsDelta));if(next)applyRange(v,next);return}
    if(name==='edge'){if(v.buffer){const end=node.dataset.vsEdge==='last'?v.max:Math.min(MAX,v.max);applyRange(v,{start:node.dataset.vsEdge==='last'?Math.max(0,end-MAX):0,end})}return}
    if(name==='repeat'){stopPreview();v.repeat=!v.repeat;node.setAttribute('aria-pressed',String(v.repeat));node.textContent=v.repeat?copy('循環試聽：開','Repeat preview: on'):copy('循環試聽：關','Repeat preview: off');status(v,v.repeat?copy('已開啟循環，請點「試聽剪輯後」開始；會重播到停止或離開視窗。','Repeat enabled. Choose Preview trim to start; it repeats until stopped or you leave the view.'):copy('已關閉循環，重新點試聽可播放一次。','Repeat turned off. Choose Preview trim to play once.'));return}
    if(name==='pause')return pausePlayback(v,node.dataset.clip);
    if(name==='retry-source'&&v.clip)return useBlob(v,voiceClipBlob(v.clip),true);
    if(name==='rename')return rename(node.dataset.clip);
    if(name==='download')return download(v,node.dataset.clip);
    if(name==='download-draft')return download(v);
    if(name==='record-again')return record(v);
    if(name==='pick-file'){v.root.querySelector('[data-voice-file]').click();return}
    if(name==='reset'){if(!v.buffer)return;v.form.elements.start.value='0';v.form.elements.end.value=String(Math.min(MAX,v.max));sync(v);return}
  }
  function install(){
    if(installed||typeof document==='undefined'||typeof voiceEditor!=='function')return;installed=true;
    const style=document.createElement('style');style.dataset.voiceStudioStyle='';style.textContent='[data-voice-studio]{min-width:0}[data-voice-studio] *{min-width:0;box-sizing:border-box}[data-voice-studio] button,[data-voice-studio] a.button,[data-voice-studio] .file-button{min-height:44px;white-space:normal;overflow-wrap:anywhere;touch-action:manipulation}[data-voice-studio] .voice-row{display:block}[data-voice-studio] .voice-btns,.vs-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}[data-voice-studio] .voice-btns>*{flex:1 1 110px}[data-voice-studio] .vs-actions>*{flex:1 1 140px}[data-voice-studio] .input{max-width:100%;font-size:1em}[data-voice-studio] input[type=range]{min-height:44px;width:100%;touch-action:pan-y}[data-voice-studio] .vs-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.vs-wave{display:block;width:100%;height:96px;background:var(--paper,#fff);border:1px solid var(--line);border-radius:12px}.vs-wave path{stroke:var(--green,#375d47);stroke-width:2}.vs-wave rect{fill:#729b6633;stroke:var(--green,#375d47);stroke-width:1;pointer-events:none}.vs-error{color:var(--danger,#a22);line-height:1.5}[data-vs-ready] a{display:block;margin:12px 0}[data-voice-studio] .caption,[data-voice-studio] .smallprint{font-size:.875em;overflow-wrap:anywhere}[data-voice-studio] [hidden]{display:none!important}@media(max-width:350px){[data-voice-studio] .vs-grid{grid-template-columns:minmax(0,1fr)}}';document.head.append(style);
    const baseAction=handleAction,baseSubmit=handleSubmit;
    const baseDirty=sheetHasUnsavedChanges;
    sheetHasUnsavedChanges=function(sheet){if(view&&alive(view)&&sheet?.contains(view.root)&&['editor','rename'].includes(view.kind))return view.audioChanged||sheet._initial!==modalDraftSnapshot(sheet);return baseDirty(sheet)};
    style.textContent+='[data-voice-studio] .voice-row .mini-button{min-height:44px}[data-voice-studio] .field,[data-voice-studio] .mini-button,[data-voice-studio] .entry-text small{font-size:.875em}[data-voice-studio] .input{font-size:max(16px,1em)}[data-voice-studio] .entry-text strong{overflow-wrap:anywhere}';
    style.textContent+='[data-voice-studio] .vs-fine{margin:12px 0;border:1px solid var(--line);border-radius:12px;padding:8px}[data-voice-studio] .vs-fine summary{min-height:44px;padding:10px;cursor:pointer;font-weight:700}[data-voice-studio] .vs-fine-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}[data-voice-studio] .vs-fine-grid .button{margin:0;font-size:.875em}[data-voice-studio] .vs-progress{display:grid;grid-template-columns:1fr auto;gap:8px;margin:12px 0;font-size:.875em}[data-voice-studio] .vs-progress progress{width:100%;grid-column:1/-1}[data-voice-studio] .vs-transport{border:1px solid var(--line);border-radius:12px;padding:10px;margin:10px 0}[data-voice-studio] .vs-transport output{display:block;font-variant-numeric:tabular-nums}[data-voice-studio] .vs-transport .field{margin-top:0}@media(max-width:350px){[data-voice-studio] .vs-fine-grid{grid-template-columns:minmax(0,1fr)}}';
    const routes={voiceManage:manage,voiceRecord:()=>openEditor(),voiceEdit:edit,voiceRecStart:()=>record(view),voiceRecStop:()=>stopCapture(view,true),voicePreview:()=>previewTrim(view),voicePlay:play,voiceDelete:remove,voiceLaunch:launch,voiceSplashPlay:openingPlay};
    handleAction=async function(name,id,...rest){
      if(Object.hasOwn(routes,name)){const before=view;try{return await routes[name](id)}catch(e){if(view&&(!before||view===before))fail(view,e);else if(!view)toast(e.message||String(e),'error');return}}
      if(['close','backdrop'].includes(name)&&view){if(view.busy){status(view,copy('正在保存，請等完成後再關閉。','Saving is in progress. Wait for it to finish before closing.'));return}if(view.kind==='editor'){if(view.phase==='recording')stopCapture(view,true);else if(['permission','decoding'].includes(view.phase))cancelCapture(view)}stopPreview();stopPlayer();revoke(view)}
      return baseAction(name,id,...rest);
    };
    handleSubmit=async function(form,...rest){
      if(['voiceSave','voiceStudioRename'].includes(form.dataset.form)&&view?.form===form){const v=view;clearError(v);try{return await (form.dataset.form==='voiceSave'?save(v):saveRename(v))}catch(e){fail(v,e,e.voiceFields||(form.dataset.form==='voiceStudioRename'?['voice_name']:[]));return}}
      return baseSubmit(form,...rest);
    };
    // Startup/opening playback also receives scope and resource cleanup protection.
    voicePlayBlob=safePlayBlob;
    document.addEventListener('click',event=>{
      const link=event.target.closest?.('[data-vs-download]');if(link){if(!view||!alive(view)){event.preventDefault();const old=view;dispose();if(old?.root.isConnected)close()}return}
      const node=event.target.closest?.('[data-voice-studio-action]');if(!node)return;event.preventDefault();event.stopImmediatePropagation();if(node.disabled)return;const v=view;Promise.resolve(ownAction(node.dataset.voiceStudioAction,node)).catch(e=>fail(v,e));
    },true);
    document.addEventListener('submit',event=>{if(!view||event.target!==view.form||!['voiceSave','voiceStudioRename'].includes(event.target.dataset.form))return;event.preventDefault();event.stopImmediatePropagation();handleSubmit(event.target,event.submitter)},true);
    document.addEventListener('input',event=>{
      const v=view,n=event.target;if(!v||!v.root.contains(n))return;if(n.matches('[data-vs-seek]')){event.stopImmediatePropagation();try{seekPlayback(v,n)}catch(e){fail(v,e)}return}if(v.kind!=='editor')return;
      if(['start','end','voice_start_exact','voice_end_exact','voice_name'].includes(n.name)){event.stopImmediatePropagation();if(v.busy)return;revoke(v);v.seq++;if(['start','end'].includes(n.name))sync(v,n.name);else if(['voice_start_exact','voice_end_exact'].includes(n.name))sync(v,n.name,true);else updateName(v)}
    },true);
    document.addEventListener('change',event=>{
      const n=event.target,v=view;if(!v||!v.root.contains(n))return;
      if(n.matches('[data-voice-file]')){event.stopImmediatePropagation();const file=n.files?.[0];if(file)Promise.resolve(useBlob(v,file)).catch(e=>fail(v,e));n.value=''}
      if(n.matches('[data-voice-open]')){event.stopImmediatePropagation();try{requireView(v);b11Write(voicePrefsKey(),{...voicePrefs(),play_on_open:n.checked});status(v,n.checked?copy('已開啟開場聲音。','Opening sound enabled.'):copy('已關閉開場聲音。','Opening sound disabled.'))}catch(e){n.checked=!n.checked;fail(v,e)}}
    },true);
    const check=()=>{if(view&&!alive(view)){const old=view;dispose();if(old.root.isConnected)close()}if(player){let valid=false;try{valid=identity()===player.scope&&(!player.root||player.root.isConnected)}catch{}if(!valid)stopPlayer()}};
    const observer=new MutationObserver(check);for(const id of ['overlay','screen']){const root=document.getElementById(id);if(root)observer.observe(root,{childList:true,subtree:true})}
    const suspend=()=>{if(view?.kind==='editor')cancelCapture(view);if(view)revoke(view);stopPreview();stopPlayer()};
    window.addEventListener('pagehide',suspend);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')suspend()});
    window.addEventListener('storage',event=>{if(event.key===null||event.key==='pawdays-voice-present'&&event.newValue===null){const old=view;dispose();if(old?.root.isConnected)close()}});
    try{channel=new BroadcastChannel('pawdays-voice-events');channel.onmessage=event=>{if(view&&event.data?.type==='changed'&&event.data.scope===view.scope){view.changed=true;revoke(view);if(view.kind==='manage')stopPlayer();status(view,copy('其他視窗已更新錄音；請重新讀取清單，編輯中的音檔仍保留。','Another window changed the clips. Reload the list; audio being edited is kept.'))}}}catch{}
  }
  return {install,MAX_FILE,MAX_SOURCE,safeName};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=PawDaysVoiceStudio;
if(typeof document!=='undefined')PawDaysVoiceStudio.install();
/* VOICE_STUDIO_GENERATED_END */

/* DOCUMENT_BROWSER_GENERATED_BEGIN */
/* PD-17-01/02/03/04/05, PD-22-01/02/03/05: read-only local document browsing.
   Inventory files contain metadata, never originals, credentials or a recovery backup. */
const PawDaysDocumentBrowser=(()=>{
  'use strict';
  const PAGE=10,EN_TYPES={vaccine:'Vaccination',microchip:'Microchip',insurance:'Insurance',checkup:'Check-up',other:'Other'};
  const cv=(zh,en)=>uiCopy(zh,en),html=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const button=(key,label,extra='')=>'<button type="button" class="button outline" data-docb-action="'+key+'" '+extra+'>'+html(label)+'</button>';
  const normal=v=>String(v??'').normalize('NFKC').toLocaleLowerCase('en-US');
  const sizeText=n=>n<1024?n+' B':docSizeText(n);
  let view=null,installed=false;
  function scope(){const p=currentPet();if(meta.mode!=='guest'||!p)throw Error(cv('文件盤點限本機試用，請先選擇毛孩。','Document inventory is local-trial only. Select a pet first.'));return JSON.stringify([meta.mode,p.id]);}
  function rows(){const list=petDocs(currentPet().id);if(list.length>DOC_MAX_PER_PET||new Set(list.map(d=>d.id)).size!==list.length)throw Error(cv('文件數量或編號需要核對，請先保留完整備份。','Document counts or IDs need review. Keep a full backup first.'));return list;}
  function revoke(u=view){if(!u)return;for(const url of u.urls)URL.revokeObjectURL(url);u.urls=[];u.root.querySelector('[data-docb-ready]')?.replaceChildren();}
  function cancel(u=view){if(!u)return;u.seq++;u.checking=false;}
  function dispose(){const u=view;view=null;cancel(u);revoke(u);}
  function guard(u=view){
    if(!u||u!==view||!u.root.isConnected)throw Error(cv('請重新開啟文件盤點。','Reopen document inventory.'));
    if(scope()!==u.scope){dispose();if(u.root.isConnected)close();throw Error(cv('毛孩或帳號已切換，請重新開啟。','The pet or account changed. Reopen this tool.'));}
    if(JSON.stringify(rows())!==u.fingerprint)throw Error(cv('文件資訊已變更，請按「重新讀取」；尚未輸出舊清冊。','Document metadata changed. Reload before exporting an inventory.'));
    return u;
  }
  function error(e,u=view){if(!u||u!==view)return;cancel(u);revoke(u);const n=u.root.querySelector('[data-docb-error]');n.hidden=false;n.textContent=e.message||String(e);n.focus();updateStatus(u);}
  function clearError(u=view){const n=u?.root.querySelector('[data-docb-error]');if(n){n.hidden=true;n.textContent='';}}
  function statusName(key){return ({ok:cv('檔頭／大小符合','Header and size match'),missing:cv('缺少原檔','Original missing'),mismatch:cv('格式或大小不符','Format or size mismatch'),error:cv('無法檢查','Could not check')})[key]||cv('尚未檢查','Not checked');}
  function filtered(u=view){
    const q=normal(u.query).trim();return u.rows.filter(d=>(!u.category||d.category===u.category)&&(!u.format||(u.format==='pdf'?d.mime_type==='application/pdf':d.mime_type!=='application/pdf'))&&(!u.date||(u.date==='dated'?!!d.doc_date:!d.doc_date))&&(!u.issues||['missing','mismatch','error'].includes(u.results.get(d.id)))&&(!q||[d.title,d.file_name,d.doc_date,u.notes?d.note:''].some(v=>normal(v).includes(q))))
      .slice().sort((a,b)=>{if(u.order==='title')return normal(a.title).localeCompare(normal(b.title))||a.id.localeCompare(b.id);if(u.order==='size')return b.size_bytes-a.size_bytes||a.id.localeCompare(b.id);const n=(a.doc_date||a.created_at.slice(0,10)).localeCompare(b.doc_date||b.created_at.slice(0,10))||a.created_at.localeCompare(b.created_at)||a.id.localeCompare(b.id);return u.order==='oldest'?n:-n;});
  }
  function select(label,key,options){return '<label class="field">'+html(label)+'<select class="input" data-docb-filter="'+key+'">'+options.map(([value,text])=>'<option value="'+value+'">'+html(text)+'</option>').join('')+'</select></label>';}
  function open(){
    const identity=scope(),list=rows(),pet=currentPet();dispose();modal(cv('文件查找與盤點','Find and check documents'),'<div data-document-browser></div>');
    const u={root:document.querySelector('[data-document-browser]'),scope:identity,pet:pet.name,rows:list,fingerprint:JSON.stringify(list),query:'',category:'',format:'',date:'',order:'newest',notes:false,issues:false,page:0,results:new Map(),checkedAt:'',checking:false,seq:0,urls:[]};view=u;
    const total=list.reduce((n,d)=>n+d.size_bytes,0),undated=list.filter(d=>!d.doc_date).length;
    u.root.innerHTML='<p>'+html(pet.name)+'</p><p class="card-note" data-docb-summary>'+html(cv('這隻共有 '+list.length+' 份有效文件資訊，原檔標示合計 '+sizeText(total)+'；'+undated+' 份未填日期。','This pet has '+list.length+' valid metadata entries, totalling '+sizeText(total)+' as recorded; '+undated+' have no document date.'))+'</p><p class="smallprint">'+html(cv('只讀取這台裝置的文件；不修改、不上傳。清冊不含 PDF／照片原檔，也不能還原。','Reads documents on this device without editing or uploading them. Inventory files contain no PDF/photo originals and cannot restore a backup.'))+'</p>'+
      '<div class="docb-actions"><button type="button" class="button outline" data-action="petDocuments">'+html(cv('回文件列表','Back to documents'))+'</button>'+(list.length<DOC_MAX_PER_PET?'<button type="button" class="button outline" data-action="docAdd">'+html(cv('新增文件','Add document'))+'</button>':'')+'</div><div class="docb-grid"><label class="field">'+html(cv('搜尋名稱、檔名或日期','Search title, filename or date'))+'<input type="search" class="input" maxlength="120" data-docb-query></label>'+select(cv('文件分類','Category'),'category',[['',cv('全部分類','All categories')],...DOC_TYPES.map(([k,,label])=>[k,cv(label,EN_TYPES[k])])])+select(cv('檔案格式','File format'),'format',[['',cv('全部格式','All formats')],['pdf','PDF'],['image',cv('照片','Images')]])+select(cv('日期狀態','Document date'),'date',[['',cv('全部日期','All dates')],['dated',cv('已填日期','With a date')],['undated',cv('未填日期','Without a date')]])+select(cv('排序','Sort'),'order',[['newest',cv('日期新到舊','Newest first')],['oldest',cv('日期舊到新','Oldest first')],['title',cv('依名稱','By title')],['size',cv('原檔標示容量大到小','Recorded size, largest first')]])+'</div>'+
      '<label class="docb-check"><input type="checkbox" data-docb-notes>'+html(cv('顯示、搜尋並在清冊納入備註','Show, search and include notes in inventories'))+'</label><label class="docb-check"><input type="checkbox" data-docb-issues disabled>'+html(cv('只看原檔檢查問題','Only file-check issues'))+'</label><div class="docb-actions">'+button('reset',cv('清除查找條件','Reset filters'))+button('check',cv('檢查這隻的全部原檔','Check all originals for this pet'))+button('cancel',cv('取消檢查','Cancel check'),'hidden')+button('reload',cv('重新讀取','Reload'))+'</div><p data-docb-status role="status" class="caption"></p><p class="smallprint">'+html(cv('檢查只核對當下原檔是否存在、大小與檔頭；不保證內容／PDF每頁都能讀，也不代表已備份。','Checks current presence, size and file signature only. This does not prove that all content or PDF pages can open, or that files are backed up.'))+'</p><p data-docb-error role="alert" tabindex="-1" hidden></p>'+
      '<div class="docb-actions">'+button('export',cv('準備篩選清冊 CSV','Prepare filtered CSV inventory'),'data-docb-kind="csv"')+button('export',cv('準備篩選清冊 JSON','Prepare filtered JSON inventory'),'data-docb-kind="json"')+'</div><p class="smallprint">'+html(cv('清冊包含這隻名稱與全部篩選結果（不限本頁）的文件名稱、檔名及日期；備註依上方勾選。請在下載前確認。','Inventories include this pet’s name, titles, filenames and dates for all matching results, across pages. Notes follow the choice above. Review before downloading.'))+'</p><div data-docb-ready role="status"></div><div data-docb-list></div>';
    renderList(u);updateStatus(u);
  }
  function renderList(u=view){
    if(!u||u!==view)return;const list=filtered(u);u.page=Math.max(0,Math.min(u.page,Math.max(0,Math.ceil(list.length/PAGE)-1)));const start=u.page*PAGE,shown=list.slice(start,start+PAGE);
    u.root.querySelector('[data-docb-list]').innerHTML='<p data-docb-count role="status">'+html(cv('符合 '+list.length+' 份；本頁 '+shown.length+' 份。','Matches: '+list.length+'; on this page: '+shown.length+'.'))+'</p>'+(shown.length?shown.map(d=>'<article class="docb-row" data-docb-id="'+html(d.id)+'"><strong>'+html(d.title)+'</strong><p>'+html([cv(docType(d.category)[2],EN_TYPES[d.category]),d.doc_date||cv('未填日期','No document date'),d.mime_type==='application/pdf'?'PDF':cv('照片','Image'),sizeText(d.size_bytes)].join(' · '))+'</p><p data-docb-result>'+html(statusName(u.results.get(d.id)))+'</p><details><summary>'+html(cv('文件資訊','Document information'))+'</summary><p>'+html(d.file_name)+'</p>'+(u.notes&&d.note?'<p class="docb-note">'+html(d.note)+'</p>':'')+'</details><div class="docb-actions"><button type="button" class="button outline" data-docb-action="original" data-docb-id="'+html(d.id)+'">'+html(cv('準備開啟原檔','Prepare original'))+'</button><button type="button" class="button outline" data-action="docEdit" data-id="'+html(d.id)+'">'+html(cv('編輯資訊','Edit information'))+'</button></div></article>').join('')+'<p class="caption">'+(start+1)+'–'+(start+shown.length)+' / '+list.length+'</p><div class="docb-actions">'+button('page',cv('上一頁','Previous'),'data-docb-delta="-1"'+(!u.page?' disabled':''))+button('page',cv('下一頁','Next'),'data-docb-delta="1"'+(start+PAGE>=list.length?' disabled':''))+'</div>':'<p class="card-note">'+html(cv('沒有符合的文件。可清除條件或回文件列表新增；沒有檢查問題不代表沒有尚未檢查的原檔。','No matching documents. Reset filters or return to add a document. No reported issues does not mean every original has been checked.'))+'</p>');
    for(const b of u.root.querySelectorAll('[data-docb-kind]'))b.disabled=!list.length||u.checking;
  }
  function updateStatus(u=view){if(!u||u!==view)return;u.root.querySelector('[data-docb-action=cancel]').hidden=!u.checking;u.root.querySelector('[data-docb-action=check]').disabled=u.checking||!u.rows.length;u.root.querySelector('[data-docb-issues]').disabled=!u.results.size||u.checking;u.root.querySelector('[data-docb-status]').textContent=u.checking?cv('正在檢查 '+u.results.size+' / '+u.rows.length+'…','Checking '+u.results.size+' / '+u.rows.length+'…'):cv('已檢查 '+u.results.size+' / '+u.rows.length+' 份。','Checked '+u.results.size+' / '+u.rows.length+'.')+(u.checkedAt?' '+u.checkedAt:'');}
  async function check(){
    const u=guard();if(u.checking)return;revoke(u);clearError(u);cancel(u);const seq=u.seq;u.checking=true;u.results.clear();u.checkedAt='';u.issues=false;u.root.querySelector('[data-docb-issues]').checked=false;renderList(u);updateStatus(u);
    for(const d of u.rows){
      let result='error';try{const blob=await docGet(d.id);if(view!==u||seq!==u.seq)return;guard(u);if(!blob)result='missing';else if(blob.size!==d.size_bytes||blob.type!==d.mime_type)result='mismatch';else{const header=new Uint8Array(await blob.slice(0,12).arrayBuffer());if(view!==u||seq!==u.seq)return;guard(u);result=sniffDocMime(header)===d.mime_type?'ok':'mismatch';}}
      catch(e){if(view!==u||seq!==u.seq)return;try{guard(u);}catch(stale){throw stale;}}
      if(view!==u||seq!==u.seq)return;u.results.set(d.id,result);updateStatus(u);
    }
    guard(u);if(seq!==u.seq)return;u.checking=false;u.checkedAt=new Date().toISOString();renderList(u);updateStatus(u);
  }
  const cell=v=>{let s=String(v??'');if(/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
  function prepare(kind){
    const u=guard();if(u.checking)return;const list=filtered(u);if(!list.length)throw Error(cv('請先調整條件，至少有一份文件才能輸出。','Adjust filters to include at least one document.'));
    if(!['csv','json'].includes(kind))return;revoke(u);clearError(u);const data=list.map(d=>({title:d.title,filename:d.file_name,category:d.category,date:d.doc_date,mime_type:d.mime_type,size_bytes:d.size_bytes,note:u.notes?d.note:'',file_check:u.results.get(d.id)||'not_checked',checked_at:u.results.has(d.id)?u.checkedAt:''}));
    const headers=['title','filename','category','date','mime_type','size_bytes','note','file_check','checked_at'];
    const text=kind==='json'?JSON.stringify({schema:'pawdays-document-inventory',version:1,pet:u.pet,generated_at:new Date().toISOString(),includes_notes:u.notes,notice:cv('僅文件資訊清冊，不含原檔，不可還原。','Metadata inventory only. No originals. Cannot restore a backup.'),documents:data},null,2):'\ufeff'+[['pet',...headers],...data.map(d=>[u.pet,...headers.map(k=>d[k])])].map(row=>row.map(cell).join(',')).join('\r\n')+'\r\n';
    const blob=new Blob([text],{type:kind==='csv'?'text/csv;charset=utf-8':'application/json;charset=utf-8'});if(blob.size>1024*1024)throw Error(cv('清冊過大，請縮小條件後再試。','The inventory is too large. Narrow the filters and retry.'));guard(u);const url=URL.createObjectURL(blob);u.urls.push(url);const a=document.createElement('a');a.href=url;a.download='pawdays-document-inventory.'+kind;a.className='button wide';a.dataset.docbDownload='';a.textContent=cv('點此下載 '+kind.toUpperCase()+' 清冊','Download '+kind.toUpperCase()+' inventory');u.root.querySelector('[data-docb-ready]').append(a);
  }
  async function original(id){
    const u=guard(),d=u.rows.find(d=>d.id===id);if(!d)throw Error(cv('找不到這份文件。','Document not found.'));cancel(u);revoke(u);clearError(u);const seq=u.seq;updateStatus(u);renderList(u);u.root.querySelector('[data-docb-status]').textContent=cv('正在準備原檔，完成後請點連結開啟…','Preparing the original. Tap the link when ready…');
    const blob=await docGet(id);if(view!==u||seq!==u.seq)return;guard(u);
    if(!blob||blob.size!==d.size_bytes||blob.type!==d.mime_type)throw Error(cv('原檔缺少或與資訊不符，請先檢查原檔並保留備份。','The original is missing or differs from its metadata. Check originals and keep a backup.'));
    const head=new Uint8Array(await blob.slice(0,12).arrayBuffer());if(view!==u||seq!==u.seq)return;guard(u);if(sniffDocMime(head)!==d.mime_type)throw Error(cv('原檔格式不符，沒有準備開啟連結。','The original has the wrong signature. No open link was prepared.'));
    const url=URL.createObjectURL(blob);u.urls.push(url);const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.className='button wide';a.dataset.docbDownload='';a.textContent=cv('點此開啟：','Open: ')+d.title;const download=document.createElement('a');download.href=url;download.download='pawdays-original.'+DOC_MIMES[d.mime_type];download.className='button wide';download.dataset.docbDownload='';download.textContent=cv('點此下載原檔','Download original');u.root.querySelector('[data-docb-ready]').append(a,download);updateStatus(u);renderList(u);
  }
  function changed(){const u=guard();cancel(u);revoke(u);clearError(u);u.page=0;renderList(u);updateStatus(u);}
  async function act(key,node){
    if(key==='open'||key==='reload'){open();return;}const u=guard();
    if(key==='original')return original(node.dataset.docbId);if(key==='check')return check();if(key==='export')return prepare(node.dataset.docbKind);
    if(key==='cancel'){cancel(u);u.checkedAt='';renderList(u);updateStatus(u);return;}
    if(key==='page'){u.page+=Number(node.dataset.docbDelta);renderList(u);return;}
    if(key==='reset'){u.query='';u.category='';u.format='';u.date='';u.order='newest';u.issues=false;u.root.querySelector('[data-docb-query]').value='';for(const n of u.root.querySelectorAll('[data-docb-filter]'))n.value=u[n.dataset.docbFilter];u.root.querySelector('[data-docb-issues]').checked=false;changed();}
  }
  function install(){
    if(installed)return;installed=true;const baseAction=handleAction;
    handleAction=async function(action,id,...rest){
      if(view&&['docOpen','docEdit','docAdd'].includes(action)){try{guard();}catch(e){error(e);return;}dispose();}
      const result=await baseAction(action,id,...rest);
      if(action==='petDocuments'&&meta.mode==='guest'&&currentPet()){const root=document.querySelector('.modal');if(root&&!root.querySelector('[data-docb-entry]'))root.querySelector('.modal-top')?.insertAdjacentHTML('afterend',button('open',cv('查找、檢查與匯出文件清冊','Find, check and export inventory'),'data-docb-entry'));}
      return result;
    };
    const style=document.createElement('style');style.textContent='[data-document-browser]{min-width:0}[data-document-browser] *{min-width:0;box-sizing:border-box}[data-document-browser] .input{max-width:100%;font-size:1em;min-height:44px}.docb-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.docb-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.docb-actions .button{flex:1 1 135px;margin:0;min-height:44px;font-size:.9em;white-space:normal;overflow-wrap:anywhere}.docb-check{display:flex;align-items:center;gap:10px;min-height:44px}.docb-check input{width:22px;height:22px}.docb-row{border-top:1px solid var(--line);padding:14px 0;overflow-wrap:anywhere}.docb-row p{line-height:1.6}.docb-row summary{min-height:44px;padding:10px 0;cursor:pointer}.docb-note{white-space:pre-wrap}[data-docb-error]{color:var(--danger)}@media(max-width:420px){.docb-grid{grid-template-columns:minmax(0,1fr)}}';document.head.append(style);
    document.addEventListener('click',e=>{const a=e.target.closest?.('[data-docb-download]');if(a){try{guard();}catch(err){e.preventDefault();error(err);}return;}const n=e.target.closest?.('[data-docb-action]');if(!n)return;e.preventDefault();e.stopImmediatePropagation();if(n.disabled)return;const origin=view;Promise.resolve(act(n.dataset.docbAction,n)).catch(err=>{if(view===origin||n.dataset.docbAction==='open')error(err);});},true);
    document.addEventListener('input',e=>{const n=e.target;if(!view||!view.root.contains(n)||!n.matches('[data-docb-query]'))return;e.stopImmediatePropagation();if(e.isComposing)return;try{guard();view.query=n.value.slice(0,120);changed();}catch(err){error(err);}},true);
    document.addEventListener('compositionend',e=>{if(view?.root.contains(e.target)&&e.target.matches('[data-docb-query]'))e.target.dispatchEvent(new Event('input',{bubbles:true}));},true);
    document.addEventListener('change',e=>{const n=e.target;if(!view||!view.root.contains(n))return;try{if(n.matches('[data-docb-filter]')){guard();view[n.dataset.docbFilter]=n.value;changed();}if(n.matches('[data-docb-notes],[data-docb-issues]')){guard();if(n.matches('[data-docb-notes]'))view.notes=n.checked;else view.issues=n.checked;changed();}}catch(err){error(err);}},true);
    const watch=()=>{if(!view)return;if(!view.root.isConnected){dispose();return;}try{if(scope()===view.scope)return;}catch{}const root=view.root;dispose();if(root.isConnected)close();};
    const observer=new MutationObserver(watch);for(const id of ['overlay','screen']){const n=document.getElementById(id);if(n)observer.observe(n,{childList:true,subtree:true});}
    window.addEventListener('pagehide',()=>{cancel();revoke();});window.addEventListener('pageshow',()=>{if(view){try{guard();renderList();updateStatus();}catch(e){error(e);}}});
    window.addEventListener('storage',e=>{if(view&&(e.key===DOC_KEY||e.key===null))error(Error(cv('其他視窗已更新文件，請重新讀取。','Another window updated documents. Reload this tool.')));});
  }
  return {install};
})();
if(typeof document!=='undefined')PawDaysDocumentBrowser.install();
/* DOCUMENT_BROWSER_GENERATED_END */

/* SHARE_REVIEW_GENERATED_BEGIN */
/* PD-16-03/04/06: review and export the current share draft. No record writes or uploads. */
const PawDaysShareReview=(()=>{
  'use strict';
  const cv=(zh,en)=>uiCopy(zh,en),MAX_TEXT=262144,HISTORY_BUDGET=1048576;
  let active=null,installed=false;
  const scope=()=>JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id]);
  function alive(u){return active===u&&u.sheet.isConnected&&u.scope===scope()&&u.box===u.sheet.querySelector('#care-handoff-text');}
  function revoke(u=active){if(!u)return;for(const url of u.urls)URL.revokeObjectURL(url);u.urls=[];u.ready.replaceChildren();}
  function dispose(){const u=active;active=null;if(u){u.op++;revoke(u);}}
  function guard(u=active){const sheet=assertShareSheet();if(!u||!alive(u)||sheet!==u.sheet)throw Error(cv('帳號或毛孩已切換，請重新開啟要分享的內容。','The account or pet changed. Reopen the content to share.'));refresh(u);return u;}
  function message(u,text){if(alive(u))u.status.textContent=text;}
  function outcome(u,text){if(!alive(u))return;message(u,text);if(typeof toast==='function')toast(text);}
  function fail(u,e){if(!u||!alive(u))return;revoke(u);u.status.textContent='';u.error.hidden=false;if(e.reviewLine){const n=u.root.querySelector('[data-sr-line]');n.setAttribute('aria-invalid','true');n.setAttribute('aria-describedby','share-review-error');}u.error.textContent=e.message||String(e);u.error.focus();}
  function clearError(u){u.error.hidden=true;u.error.textContent='';for(const n of u.root.querySelectorAll('[aria-invalid]')){n.removeAttribute('aria-invalid');n.removeAttribute('aria-describedby');}}
  function remember(u,text,reset=false){
    if(text.length>MAX_TEXT){u.history=[];u.index=-1;return;}
    if(reset){u.history=[text];u.index=0;return;}
    if(u.history[u.index]===text)return;u.history.splice(u.index+1);u.history.push(text);
    while(u.history.length>21||u.history.length>1&&u.history.reduce((n,t)=>n+t.length,0)>HISTORY_BUDGET)u.history.shift();u.index=u.history.length-1;
  }
  function refresh(u=active){
    if(!u||!alive(u))return;const text=u.box.value,state=u.sheet._share;if(!state)return;
    const applied=JSON.stringify(state.applied),generation=state.generated!==u.generated||applied!==u.applied;
    if(generation){u.generated=state.generated;u.applied=applied;remember(u,text,true);u.created=new Date().toISOString();}
    else if(text!==u.current&&!u.restoring)remember(u,text);
    if(text!==u.current||generation||state.pending!==u.pending){revoke(u);u.revision++;u.status.textContent='';}
    u.current=text;u.pending=state.pending;let chars=0;for(const _ of text)chars++;
    const lines=text?text.split(/\r\n|\r|\n/).length:0;
    const origin=cv('本次文字版本：','Draft version: ')+new Date(u.created).toLocaleString(typeof currentLocale==='function'&&currentLocale()==='en'?'en':'zh-TW');const originNode=u.root.querySelector('[data-sr-origin]');if(originNode.textContent!==origin)originNode.textContent=origin;
    const count=cv(chars+' 字元 · '+lines+' 行',chars+' characters · '+lines+' lines');if(u.count.textContent!==count)u.count.textContent=count;
    const preview=text.length<=MAX_TEXT?text:cv('內容超出工具預覽上限，請直接檢查下方編輯文字。','This draft exceeds the tool preview limit. Review it in the editor below.');if(u.preview.textContent!==preview)u.preview.textContent=preview;refreshSections(u);
    const blocked=!!state.pending||u.busy,empty=!text.trim();
    for(const b of u.root.querySelectorAll('[data-sr-action]')){const key=b.dataset.srAction;b.disabled=blocked||(key==='undo'?u.index<=0:key==='redo'?u.index<0||u.index>=u.history.length-1:key==='restore'?text===state.generated:empty);}
    for(const b of u.sheet.querySelectorAll('[data-action=shareCareText],[data-action=copyCareHandoff],[data-action=prepareCareDocument]'))b.disabled=blocked||empty;
    refreshFind(u);
  }
  function mount(sheet){
    const box=sheet.querySelector('#care-handoff-text');if(!box||!sheet._share||sheet.querySelector('[data-share-review]'))return;
    dispose();const root=document.createElement('div');root.dataset.shareReview='';root.innerHTML='<details class="sr-tools"><summary></summary><p class="caption" data-sr-notice></p><p class="caption" data-sr-origin></p><div class="sr-actions"></div><details data-sr-preview><summary></summary><pre data-sr-preview-text></pre></details><div data-sr-ready></div></details><p class="caption" data-sr-count aria-live="off"></p><p data-sr-status role="status" aria-live="polite"></p><p data-sr-error role="alert" tabindex="-1" hidden></p>';
    root.querySelector('.sr-tools>summary').textContent=cv('審閱、遮蔽與文字工具','Review, redact and text tools');root.querySelector('[data-sr-notice]').textContent=cv('先在下方文字框選取要遮蔽或複製的文字。復原最多20步，只留在這個視窗；重新產生或套用段落篩選後重新開始，不改原始紀錄。','Select text in the editor below before redacting or copying it. Undo keeps up to 20 steps in this view; generating or filtering sections resets it. Original records are unchanged.');
    for(const [key,zh,en]of [['undo','復原文字','Undo text'],['redo','重做文字','Redo text'],['restore','還原本次產生文字','Restore generated text'],['redact','遮蔽選取文字','Redact selection'],['copy-selection','複製選取文字','Copy selection'],['txt','準備 TXT 下載','Prepare TXT download'],['txt-selection','選取片段 TXT','Selected text as TXT'],['json','準備 JSON 文字稿','Prepare JSON draft'],['normalize','縮減多餘空白行','Reduce extra blank lines']]){const b=document.createElement('button');b.type='button';b.className='button outline';b.dataset.srAction=key;b.textContent=cv(zh,en);root.querySelector('.sr-actions').append(b);}
    const fields=document.createElement('div');fields.className='sr-fields';
    const field=(label,node)=>{const l=document.createElement('label');l.className='field';l.textContent=label;l.append(node);return l;};
    const find=document.createElement('input');find.type='search';find.maxLength=100;find.className='input';find.dataset.srFind='';
    const paragraph=document.createElement('select');paragraph.className='input';paragraph.dataset.srParagraph='';
    const line=document.createElement('input');line.type='text';line.inputMode='numeric';line.maxLength=6;line.className='input';line.dataset.srLine='';
    fields.append(field(cv('逐字搜尋（區分大小寫）','Literal search (case-sensitive)'),find));
    const buttons=document.createElement('div');buttons.className='sr-actions';
    for(const [key,zh,en]of [['find-prev','上一處','Previous match'],['find-next','下一處','Next match']]){const b=document.createElement('button');b.type='button';b.className='button outline';b.dataset.srAction=key;b.textContent=cv(zh,en);buttons.append(b);}
    fields.append(buttons);const result=document.createElement('p');result.className='caption';result.dataset.srFindStatus='';result.setAttribute('role','status');fields.append(result,field(cv('選取目前文字的段落','Select a section of the current text'),paragraph));
    for(const [key,zh,en]of [['section','選取這一段','Select this section'],['line','選取指定行','Select a line']]){if(key==='line')fields.append(field(cv('行號（從1開始）','Line number (starts at 1)'),line));const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.srAction=key;b.textContent=cv(zh,en);fields.append(b);}
    root.querySelector('.sr-actions').after(fields);
    root.querySelector('[data-sr-preview]>summary').textContent=cv('查看目前文字（唯讀）','View current text (read-only)');box.before(root);
    const u={sheet,box,root,scope:scope(),history:[],index:-1,current:box.value,generated:sheet._share.generated,applied:JSON.stringify(sheet._share.applied),pending:sheet._share.pending,created:new Date().toISOString(),urls:[],busy:false,op:0,revision:0};
    for(const [key,sel]of [['ready','ready'],['count','count'],['status','status'],['error','error'],['preview','preview-text']])u[key]=root.querySelector('[data-sr-'+sel+']');u.error.id='share-review-error';active=u;remember(u,box.value,true);refresh(u);
  }
  function edit(u,text,start=0,end=start){
    guard(u);clearError(u);u.box.value=text;u.box.focus({preventScroll:true});u.box.setSelectionRange(start,end);u.box.dispatchEvent(new Event('input',{bubbles:true}));refresh(u);
  }
  function selected(u){const start=u.box.selectionStart,end=u.box.selectionEnd;if(start===end)throw Error(cv('請先在文字框選取要處理的文字。','Select text in the editor first.'));return {start,end,text:u.box.value.slice(start,end)};}
  async function copy(u,selection=false){
    guard(u);if(u.busy)return;const chosen=selection?selected(u):{start:0,end:u.box.value.length,text:u.box.value};if(!chosen.text.trim())throw Error(cv('沒有可複製的文字。','There is no text to copy.'));
    clearError(u);const value=u.box.value,revision=u.revision,op=++u.op;u.busy=true;refresh(u);message(u,cv('正在複製…','Copying…'));
    try{if(!navigator.clipboard?.writeText)throw Error('Clipboard unavailable');await navigator.clipboard.writeText(chosen.text);if(alive(u)&&u.op===op&&u.revision===revision&&u.box.value===value)outcome(u,selection?cv('選取文字已複製。','Selected text copied.'):cv('目前文字已複製。','Current text copied.'));}
    catch{if(alive(u)&&u.op===op&&u.revision===revision&&u.box.value===value){u.box.focus();u.box.setSelectionRange(chosen.start,chosen.end);outcome(u,cv('尚未複製；請長按選取文字，使用手機複製功能。','Not copied. Touch and hold to select and copy the text manually.'));}}
    finally{if(alive(u)&&u.op===op){u.busy=false;if(u.revision!==revision)message(u,u.box.value!==value?cv('文字已更新，請重新確認後再複製。','The text changed. Review it before copying again.'):cv('分享項目已更新，請確認篩選後再複製。','Sharing options changed. Review the filters before copying again.'));refresh(u);}}
  }
  async function share(u){
    guard(u);if(u.busy)return;const value=u.box.value;if(!value.trim())throw Error(cv('請先保留要分享的文字。','Keep some text to share first.'));clearError(u);
    if(typeof navigator.share!=='function'){outcome(u,cv('這個瀏覽器沒有系統分享，請選擇複製、下載或長按選取文字。','System sharing is unavailable. Choose Copy, download, or touch and hold to select text.'));return;}
    const revision=u.revision,op=++u.op;u.busy=true;refresh(u);message(u,cv('正在開啟系統分享…','Opening system sharing…'));
    try{await navigator.share({title:cv('PawDays 文字分享','PawDays text share'),text:value});if(alive(u)&&u.op===op&&u.revision===revision&&u.box.value===value)outcome(u,cv('系統分享流程已結束；請自行確認對方是否收到。','The system sharing flow ended. Confirm with the recipient that it arrived.'));}
    catch(e){if(alive(u)&&u.op===op&&u.revision===revision&&u.box.value===value)outcome(u,e?.name==='AbortError'?cv('已取消分享，文字仍保留。','Sharing cancelled. Your text is kept.'):cv('分享未完成；可重試、複製、下載或長按選取文字。','Sharing did not finish. Retry, copy, download, or touch and hold to select text.'));}
    finally{if(alive(u)&&u.op===op){u.busy=false;if(u.revision!==revision)message(u,u.box.value!==value?cv('文字已更新；請重新確認後再分享。','The text changed. Review it before sharing again.'):cv('分享項目已更新，請確認篩選後再分享。','Sharing options changed. Review the filters before sharing again.'));refresh(u);}}
  }
  function prepareText(u,kind='txt',selection=false){
    guard(u);const value=u.box.value,text=selection?selected(u).text:value;if(!text.trim())throw Error(cv('請先保留要輸出的文字。','Keep some text to export first.'));
    const output=kind==='json'?JSON.stringify({schema:'pawdays-share-text',version:1,title:cv('PawDays 文字稿','PawDays text draft'),generated_at:new Date().toISOString(),draft_version_at:u.created,notice:cv('只有目前文字，不含原始紀錄或照片，不能當作完整備份。','Current text only. No original records or photos. This is not a full backup.'),text},null,2):text;
    const blob=new Blob(kind==='json'?[output]:['\ufeff',output],{type:kind==='json'?'application/json;charset=utf-8':'text/plain;charset=utf-8'});if(blob.size>2*1024*1024)throw Error(cv('文字檔超過2 MB，請縮短內容後重試；文字仍保留。','The text file exceeds 2 MB. Shorten it and retry; your text is kept.'));
    revoke(u);clearError(u);const url=URL.createObjectURL(blob);u.urls.push(url);u.txtValue=value;const a=document.createElement('a');a.href=url;a.download='PawDays_care_'+localDate()+(selection?'_selection':'')+'.'+kind;a.className='button wide';a.dataset.srDownload='';a.textContent=selection?cv('點此下載選取片段 TXT','Download selected text as TXT'):kind==='json'?cv('點此下載 JSON 文字稿','Download JSON draft'):cv('點此下載目前文字 TXT','Download current text as TXT');
    const p=document.createElement('p');p.className='caption';p.textContent=kind==='json'?cv('JSON 只包含目前文字與版本時間，不含原始紀錄、照片或帳號資料，也不是備份；沒有上傳。','JSON includes only the current text and version time. No original records, photos or account data; this is not a backup. Nothing is uploaded.'):selection?cv('只含剛選取的片段；請檢查檔案內容後再下載。','Only the selected excerpt. Check the file contents before downloading.'):cv('只含目前預覽文字，沒有上傳；請確認檔案已保存。','Contains only the current draft. Nothing is uploaded; confirm that the file is saved.');
    const details=document.createElement('details'),summary=document.createElement('summary'),pre=document.createElement('pre');details.dataset.srFilePreview='';summary.textContent=cv('檢查這份檔案內容（唯讀）','Review these file contents (read-only)');pre.className='sr-file-content';pre.textContent=output.length<=MAX_TEXT?output:cv('檔案超出工具預覽上限，下載後請自行核對；沒有截短檔案。','This file exceeds the tool preview limit. Check the downloaded file; the file has not been truncated.');details.append(summary,pre);u.ready.append(p,details,a);
  }
  function refreshSections(u){
    const text=u.box.value;if(u.sectionText===text)return;u.sectionText=text;u.sections=[];const select=u.root.querySelector('[data-sr-paragraph]'),old=select.value;
    if(text.length<=MAX_TEXT&&text){const headings=[...text.matchAll(/^【[^\r\n]*】[ \t]*(?=\r?$)/gm)];if(!headings.length)u.sections=[{label:cv('全文','Full text'),start:0,end:text.length}];else{if(headings[0].index>0)u.sections.push({label:cv('開頭文字','Opening text'),start:0,end:headings[0].index});for(let i=0;i<headings.length;i++)u.sections.push({label:headings[i][0].trim(),start:headings[i].index,end:headings[i+1]?.index??text.length});}}
    const options=u.sections.map((section,i)=>{const n=document.createElement('option');n.value=String(i);n.textContent=section.label;return n;});select.replaceChildren(...options);select.disabled=!options.length;if(options.some(n=>n.value===old))select.value=old;
  }
  function refreshFind(u){
    const query=u.root.querySelector('[data-sr-find]').value,text=u.box.value;
    if(u.findText!==text||u.findQuery!==query){u.findText=text;u.findQuery=query;u.findIndex=-1;u.matches=[];u.findTruncated=false;if(query&&text.length<=MAX_TEXT){let from=0;while(from<=text.length){const at=text.indexOf(query,from);if(at<0)break;if(u.matches.length>=10000){u.findTruncated=true;break;}u.matches.push(at);from=at+query.length;}}}
    let msg=!query?cv('輸入要逐字查找的文字。','Enter the exact text to find.'):text.length>MAX_TEXT?cv('長文超出查找上限，請直接在編輯框內選取。','This draft exceeds the search limit. Select text in the editor.'):u.matches.length?cv('找到 '+(u.findTruncated?'至少 ':'')+u.matches.length+' 處。','Found '+(u.findTruncated?'at least ':'')+u.matches.length+' matches.'):cv('沒有符合的文字。','No matching text.');
    if(u.findIndex>=0){const at=u.matches[u.findIndex],from=Math.max(text.lastIndexOf('\n',at)+1,at-40),end=text.indexOf('\n',at);msg+=cv(' 第 '+(u.findIndex+1)+' 處：',' Match '+(u.findIndex+1)+': ')+text.slice(from,Math.min(end<0?text.length:end,at+query.length+40));}
    const node=u.root.querySelector('[data-sr-find-status]');if(node.textContent!==msg)node.textContent=msg;
    for(const n of u.root.querySelectorAll('[data-sr-action^="find-"]'))n.disabled=u.busy||u.pending||!u.matches.length;
    u.root.querySelector('[data-sr-action=section]').disabled=u.busy||u.pending||!u.sections.length;
  }
  function selectRange(u,start,end){guard(u);clearError(u);u.box.focus({preventScroll:true});u.box.setSelectionRange(start,end);message(u,cv('已選取，可遮蔽、複製或下載這一段文字。','Text selected. Redact, copy or download the excerpt.'));}
  async function act(key){
    const u=guard();if(u.busy)return;if(key==='copy-selection')return copy(u,true);if(key==='txt'||key==='json'||key==='txt-selection')return prepareText(u,key==='json'?'json':'txt',key==='txt-selection');
    if(key==='normalize'){const text=u.box.value.replace(/(?:\r\n|\n|\r)(?:[ \t]*(?:\r\n|\n|\r)){2,}/g,'\n\n');if(text===u.box.value){message(u,cv('沒有多餘的連續空白行。','No extra consecutive blank lines.'));return;}edit(u,text);message(u,cv('已縮減連續空白行，文字內容保留，可用復原取回。','Extra blank lines reduced. Wording is kept; Undo can restore the spacing.'));return;}
    if(key==='section'){const index=Number(u.root.querySelector('[data-sr-paragraph]').value),part=u.sections[index];if(part)selectRange(u,part.start,part.end);return;}
    if(key==='line'){const n=u.root.querySelector('[data-sr-line]'),raw=typeof b12Digits==='function'?b12Digits(n.value):n.value.normalize('NFKC'),starts=[0];for(const match of u.box.value.matchAll(/\r\n|\n|\r/g))starts.push(match.index+match[0].length);const line=Number(raw);if(!/^[1-9]\d{0,5}$/.test(raw)||line>starts.length){const e=Error(cv('請填 1～'+starts.length+' 的整數行號。','Enter a whole line number from 1 to '+starts.length+'.'));e.reviewLine=true;throw e;}const start=starts[line-1],end=(starts[line]??u.box.value.length);selectRange(u,start,end);return;}
    if(key==='find-next'||key==='find-prev'){refreshFind(u);if(!u.matches.length)return;u.findIndex=u.findIndex<0?(key==='find-next'?0:u.matches.length-1):(u.findIndex+(key==='find-next'?1:-1)+u.matches.length)%u.matches.length;const start=u.matches[u.findIndex];selectRange(u,start,start+u.findQuery.length);refreshFind(u);return;}
    if(key==='redact'){const s=selected(u),replacement=cv('[已隱藏]','[redacted]');edit(u,u.box.value.slice(0,s.start)+replacement+u.box.value.slice(s.end),s.start,s.start+replacement.length);message(u,cv('選取文字已遮蔽，可用復原取回；原始紀錄未變。','Selection redacted. Undo can restore it; original records are unchanged.'));return;}
    if(key==='restore'){edit(u,u.sheet._share.generated);message(u,cv('已還原本次產生文字，可用復原取回手動修改。','Generated text restored. Undo can recover your edits.'));return;}
    if(key==='undo'||key==='redo'){const index=u.index+(key==='undo'?-1:1);if(index<0||index>=u.history.length)return;u.index=index;u.restoring=true;try{edit(u,u.history[index]);}finally{u.restoring=false;}refresh(u);}
  }
  function watch(){
    if(active&&!alive(active)){const u=active,connected=u.sheet.isConnected;dispose();if(connected&&u.scope!==scope())close();}
    const sheet=document.querySelector('.modal');if(!sheet?._share)return;if(!active)mount(sheet);else refresh(active);
  }
  function install(){
    if(installed)return;installed=true;const baseAction=handleAction,basePrepare=prepareCareDocument;
    prepareCareDocument=function(...args){const sheet=assertShareSheet(),value=sheet.querySelector('#care-handoff-text').value;const result=basePrepare.apply(this,args);sheet._shareReviewHTML={url:sheet._careDocURL,value,scope:scope()};return result;};
    handleAction=async function(action,id,...rest){if(['shareCareText','copyCareHandoff','prepareCareDocument'].includes(action))watch();if(active&&['shareCareText','copyCareHandoff'].includes(action)){const u=guard();return action==='shareCareText'?share(u):copy(u);}return baseAction(action,id,...rest);};
    const style=document.createElement('style');style.textContent='[data-share-review]{min-width:0;margin:12px 0}[data-share-review] *{min-width:0;box-sizing:border-box}[data-share-review] summary{min-height:44px;padding:12px 0;cursor:pointer;font-weight:700}.sr-tools{border:1px solid var(--line);border-radius:12px;padding:0 10px}.sr-fields{margin:12px 0}.sr-fields .field{display:block;font-size:.875em}.sr-fields .input{width:100%;max-width:100%;min-height:44px;font-size:max(16px,1em)}[data-share-review] .button.wide{min-height:44px;white-space:normal;overflow-wrap:anywhere}.sr-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.sr-actions .button,[data-share-review] a.button{min-height:44px;text-decoration:none;white-space:normal;overflow-wrap:anywhere;font-size:.9em}.sr-actions .button{flex:1 1 135px;margin:0}[data-sr-preview-text],.sr-file-content{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;line-height:1.7;max-width:100%}[data-sr-error]{color:var(--danger)}[data-sr-status]:empty{display:none}';document.head.append(style);
    document.addEventListener('click',e=>{const link=e.target.closest?.('[data-sr-download],[data-care-document] a');if(link){try{const u=guard();if(link.matches('[data-sr-download]')){if(u.box.value!==u.txtValue||!u.urls.includes(link.href))throw Error(cv('文字已變更，請重新準備 TXT。','The text changed. Prepare TXT again.'));}else{const s=u.sheet._shareReviewHTML;if(!s||s.url!==link.href||s.value!==u.box.value||s.scope!==scope())throw Error(cv('文字或分享項目已變更，請重新準備列印文件。','Text or sharing options changed. Prepare the printout again.'));}}catch(err){e.preventDefault();if(active)clearCareDocument(active.sheet);fail(active,err);}return;}const n=e.target.closest?.('[data-sr-action]');if(!n)return;e.preventDefault();e.stopImmediatePropagation();if(n.disabled)return;const u=active;Promise.resolve(act(n.dataset.srAction)).catch(err=>fail(u,err));},true);
    document.addEventListener('input',e=>{if(!active||e.isComposing)return;if(e.target===active.box){clearError(active);refresh();}else if(active.root.contains(e.target)&&e.target.matches('[data-sr-find]')){clearError(active);refreshFind(active);}else if(active.root.contains(e.target)&&e.target.matches('[data-sr-line]'))clearError(active);},true);
    document.addEventListener('compositionend',e=>{if(active&&e.target===active.box)refresh();else if(active?.root.contains(e.target)&&e.target.matches('[data-sr-find]'))refreshFind(active);},true);
    const observer=new MutationObserver(watch);for(const id of ['overlay','screen']){const root=document.getElementById(id);if(root)observer.observe(root,{childList:true,subtree:true});}watch();
    window.addEventListener('pagehide',()=>{if(active){active.op++;active.busy=false;revoke();clearCareDocument(active.sheet);}});
    window.addEventListener('pageshow',()=>{if(active){try{guard();refresh();}catch(e){fail(active,e);}}});
  }
  return {install};
})();
if(typeof document!=='undefined')PawDaysShareReview.install();
/* SHARE_REVIEW_GENERATED_END */
