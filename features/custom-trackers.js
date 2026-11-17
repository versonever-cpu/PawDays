/* Pure custom-tracker contract. The generated copy in app.js is the browser delivery. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysCustomTrackers=api})(globalThis,function(){
'use strict';
const SCHEMA='pawdays-custom-trackers',BACKUP='pawdays-custom-trackers-backup';
const LIMITS=Object.freeze({pets:10,definitions:50,versions:50,records:2000,operations:5000,bytes:512*1024});
const TYPES=Object.freeze({number:'數值',check:'勾選',time:'時間',text:'文字',choice:'選項',form:'組合欄位'});
const own=(o,k)=>Object.hasOwn(o,k),copy=v=>JSON.parse(JSON.stringify(v));
function commandCopy(v){const raw=JSON.stringify(v,(k,value)=>{if(value===undefined||['function','symbol','bigint'].includes(typeof value)||typeof value==='number'&&!Number.isFinite(value))fail('自訂追蹤操作含有不能保存的值');return value});return JSON.parse(raw)}
function fail(message){throw Error(message)}
function object(v,keys,required=keys){if(!v||typeof v!=='object'||Array.isArray(v)||![Object.prototype,null].includes(Object.getPrototypeOf(v))||Object.keys(v).some(k=>!keys.includes(k))||required.some(k=>!own(v,k)))fail('自訂追蹤欄位不完整或含有不支援的內容')}
function id(v){if(typeof v!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(v))fail('自訂追蹤編號不正確');return v}
function integer(v,min=0,max=Number.MAX_SAFE_INTEGER){if(!Number.isSafeInteger(v)||v<min||v>max)fail('自訂追蹤版本或數量不正確');return v}
function text(v,max,required=false){if(typeof v!=='string'||v.length>max||/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(v)||required&&!v.trim())fail('文字內容未填寫、太長或含有控制字元');return v}
function name(v,max){text(v,max,true);if(v!==v.normalize('NFKC').trim()||/[\r\n\t]/.test(v))fail('名稱或單位請勿包含換行或前後空白');return v}
function decimal(v){const s=typeof v==='number'?String(v):v;if(typeof s!=='string'||! /^-?(?:0|[1-9]\d*)(?:\.\d{1,6})?$/.test(s))fail('請輸入一般十進位數字，最多六位小數');const n=Number(s);if(!Number.isFinite(n)||Math.abs(n)>1e9)fail('數值超過可記錄範圍');return Object.is(n,-0)?0:n}
function date(v){if(typeof v!=='string'||!/^\d{4}-\d\d-\d\d$/.test(v)||v<'1900-01-01'||v>'2200-12-31'||!Number.isFinite(Date.parse(v+'T12:00:00Z'))||new Date(v+'T12:00:00Z').toISOString().slice(0,10)!==v)fail('記錄日期不正確');return v}
function stamp(v){if(typeof v!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(v)||!Number.isFinite(Date.parse(v))||new Date(v).toISOString()!==v)fail('記錄時間不正確');return v}
function choiceOptions(value){
 if(!Array.isArray(value)||value.length<2||value.length>20)fail('選項要 2～20 個');
 const ids=new Set(),labels=new Set();let active=0;
 for(const option of value){
  object(option,['id','label','active']);id(option.id);
  if(typeof option.label!=='string'||!option.label.length||option.label.length>20||option.label!==option.label.normalize('NFKC').trim()||/[\u0000-\u001f\u007f]/u.test(option.label))fail('選項文字最多二十個字，不能換行或留前後空白');
  if(typeof option.active!=='boolean')fail('選項啟用狀態不正確');
  const key=option.label.toLowerCase();if(ids.has(option.id)||labels.has(key))fail('選項編號或文字不能重複');
  ids.add(option.id);labels.add(key);if(option.active)active++;
 }
 if(!active)fail('至少要有一個啟用的選項');return value;
}
function definition(v){
 object(v,['name','kind','unit','min','max','options','fields'],['name','kind','unit','min','max']);name(v.name,40);if(!own(TYPES,v.kind))fail('請選擇數值、勾選、時間、文字、選項或組合欄位');
 if(typeof v.unit!=='string'||v.unit.length>16||v.unit!==v.unit.normalize('NFKC').trim()||/[\u0000-\u001f\u007f]/u.test(v.unit))fail('單位最多十六個字，不能包含換行');
 if(v.kind!=='number'&&(v.unit!==''||v.min!==null||v.max!==null))fail('只有數值項目可以設定單位與上下限');
 for(const k of ['min','max'])if(v[k]!==null&&(typeof v[k]!=='number'||decimal(v[k])!==v[k]))fail('上下限必須是有效數字或留空');
 if(v.min!==null&&v.max!==null&&v.min>v.max)fail('下限不能大於上限');
 if(v.kind==='choice')choiceOptions(v.options);else if(v.options!=null)fail('只有選項項目可以設定選項');
 if(v.kind==='form')formFields(v.fields);else if(own(v,'fields'))fail('只有組合項目可以設定欄位');return v;
}
function formFields(fields){
 if(!Array.isArray(fields)||fields.length<2||fields.length>6)fail('組合項目要有 2～6 個欄位');
 const ids=new Set(),names=new Set();let active=0;
 for(const field of fields){
  object(field,['id','name','kind','unit','min','max','active','required','options'],['id','name','kind','unit','min','max','active','required']);id(field.id);
  if(field.kind==='form')fail('組合欄位不能再包含組合項目');
  const {id:fieldId,active:enabled,required,...d}=field;definition(d);
  if(typeof enabled!=='boolean'||typeof required!=='boolean')fail('欄位啟用與必填設定不正確');
  const key=field.name.toLowerCase();if(ids.has(fieldId)||names.has(key))fail('組合欄位編號或名稱不能重複');ids.add(fieldId);names.add(key);if(enabled)active++;
 }
 if(!active)fail('組合項目至少要有一個啟用欄位');return fields;
}
function normalizeDefinition(v){
 object(v,['name','kind','unit','min','max','options','fields'],['name','kind','unit','min','max']);if(typeof v.name!=='string'||typeof v.unit!=='string')fail('名稱與單位必須是文字');
 const d={name:String(v.name).normalize('NFKC').trim(),kind:v.kind,unit:String(v.unit).normalize('NFKC').trim(),min:v.min===''||v.min===null?null:decimal(v.min),max:v.max===''||v.max===null?null:decimal(v.max)};
 if(v.kind==='choice')d.options=Array.isArray(v.options)?v.options.map(o=>{object(o,['id','label','active']);return {...o,label:typeof o.label==='string'?o.label.normalize('NFKC').trim():o.label}}):v.options;
 else if(v.options!=null)fail('只有選項項目可以設定選項');
 if(v.kind==='form')d.fields=Array.isArray(v.fields)?v.fields.map(f=>{object(f,['id','name','kind','unit','min','max','active','required','options'],['id','name','kind','unit','min','max','active','required']);const {id:fieldId,active,required,...base}=f;if(base.kind==='form')fail('組合欄位不能再包含組合項目');return {id:fieldId,...normalizeDefinition(base),active,required}}):v.fields;
 else if(own(v,'fields'))fail('只有組合項目可以設定欄位');
 return copy(definition(d));
}
function canonicalDefinition(v){const {options,fields,...base}=v;return v.kind==='choice'?{...base,options:copy(options)}:v.kind==='form'?{...base,fields:fields.map(f=>{const {id:fieldId,active,required,...d}=f;return {id:fieldId,...canonicalDefinition(d),active,required}})}:base}
function checkValue(value,d){
 if(d.kind==='form'){
  object(value,d.fields.map(f=>f.id),[]);
  for(const field of d.fields){if(own(value,field.id))try{checkValue(value[field.id],field)}catch(e){fail(field.name+'：'+e.message)}else if(field.active&&field.required)fail('請填寫必填欄位：'+field.name)}
 }else if(d.kind==='number'){if(typeof value!=='number'||decimal(value)!==value)fail('數值格式不正確');if(d.min!==null&&value<d.min||d.max!==null&&value>d.max)fail('數值超出這個項目自行設定的上下限')}
 else if(d.kind==='check'){if(typeof value!=='boolean')fail('請明確選擇「有／已完成」或「沒有／未完成」')}
 else if(d.kind==='time'){if(typeof value!=='string'||! /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(value))fail('請輸入有效的時間')}
 else if(d.kind==='choice'){
  object(value,['option_id','label']);id(value.option_id);const option=d.options.find(o=>o.id===value.option_id);
  if(!option)fail('這個版本找不到選取的選項');if(value.label!==option.label)fail('選項文字與定義版本不一致');
 }else text(value,1000,true);return value;
}
function writableValue(value,d,previous=null){
 checkValue(value,d);
 if(d.kind==='form'){
  for(const field of d.fields.filter(f=>own(value,f.id))){if(!field.active&&!(previous&&own(previous,field.id)&&JSON.stringify(previous[field.id])===JSON.stringify(value[field.id])))fail('這個欄位已停用：'+field.name);writableValue(value[field.id],field,previous&&own(previous,field.id)?previous[field.id]:null)}
 }else if(d.kind==='choice'&&!d.options.find(o=>o.id===value.option_id).active&&!(previous&&previous.option_id===value.option_id&&previous.label===value.label))fail('這個選項已停用，請選擇其他選項');return value;
}
function choiceValue(d,optionId,{allowInactive=false}={}){if(d?.kind!=='choice')fail('這個版本找不到選取的選項');choiceOptions(d.options);id(optionId);const option=d.options.find(o=>o.id===optionId);if(!option)fail('這個版本找不到選取的選項');if(!option.active&&!allowInactive)fail('這個選項已停用，請選擇其他選項');return {option_id:option.id,label:option.label}}
function event(v){object(v,['occurred_on','occurred_at','utc_offset_minutes','value','note']);date(v.occurred_on);stamp(v.occurred_at);integer(v.utc_offset_minutes,-840,840);text(v.note,1000);if(new Date(Date.parse(v.occurred_at)+v.utc_offset_minutes*60000).toISOString().slice(0,10)!==v.occurred_on)fail('日期、時間與記錄當時時區不一致');return v}
function record(row,definitions){
 object(row,['id','tracker_id','definition_version','revision','occurred_on','occurred_at','utc_offset_minutes','value','note','withdrawn','created_at','updated_at']);id(row.id);id(row.tracker_id);integer(row.revision,1);integer(row.definition_version,1);
 const d=definitions.find(d=>d.id===row.tracker_id),version=d?.versions.find(v=>v.version===row.definition_version);if(!version)fail('紀錄缺少對應的項目版本');
 event({occurred_on:row.occurred_on,occurred_at:row.occurred_at,utc_offset_minutes:row.utc_offset_minutes,value:row.value,note:row.note});checkValue(row.value,version);
 stamp(row.created_at);stamp(row.updated_at);if(row.updated_at<row.created_at||Date.parse(row.occurred_at)>Date.parse(row.updated_at)+60000||typeof row.withdrawn!=='boolean')fail('紀錄時間或撤回狀態不正確');return row;
}
function empty(){return {schema:SCHEMA,version:1,pets:[]}}
function hasChoices(snapshot){return snapshot.pets.some(p=>p.definitions.some(d=>d.versions.some(v=>v.kind==='choice')))}
function hasForms(snapshot){return snapshot.pets.some(p=>p.definitions.some(d=>d.versions.some(v=>v.kind==='form')))}
function validate(value,allowedPetIds=null,portable=false){
 object(value,['schema','version','pets']);if(value.schema!==(portable?BACKUP:SCHEMA)||![1,2,3].includes(value.version)||!Array.isArray(value.pets)||value.pets.length>LIMITS.pets)fail('自訂追蹤資料版本或毛孩清單不正確');
 const petIds=new Set(),allIds=new Set();let formSeen=false;
 for(const p of value.pets){
  object(p,portable?['pet_id','revision','definitions','records']:['pet_id','revision','definitions','records','operations']);id(p.pet_id);integer(p.revision);if(petIds.has(p.pet_id)||allowedPetIds&&!allowedPetIds.includes(p.pet_id))fail('自訂追蹤含有重複或不屬於這份資料的毛孩');petIds.add(p.pet_id);
  if(!Array.isArray(p.definitions)||p.definitions.length>LIMITS.definitions||!Array.isArray(p.records)||p.records.length>LIMITS.records)fail('自訂追蹤項目或紀錄超過上限');
  const names=new Set();
  for(const d of p.definitions){
   object(d,['id','revision','active','versions']);id(d.id);integer(d.revision,1);if(allIds.has(d.id)||typeof d.active!=='boolean'||!Array.isArray(d.versions)||!d.versions.length||d.versions.length>LIMITS.versions)fail('項目編號、版本或啟用狀態不正確');allIds.add(d.id);
   d.versions.forEach((v,i)=>{object(v,['version','name','kind','unit','min','max','options','fields'],['version','name','kind','unit','min','max']);if(v.version!==i+1)fail('項目版本必須連續且不能覆寫');if(value.version===1&&(v.kind==='choice'||own(v,'options')))fail('v1 自訂追蹤資料不能包含選項');if(value.version<3&&(v.kind==='form'||own(v,'fields')))fail('組合欄位需要 v3 自訂追蹤資料');const {version,...fields}=v;definition(fields);if(v.kind==='form')formSeen=true});
   if(d.revision<d.versions.length)fail('項目版本不正確');const key=d.versions.at(-1).name.toLowerCase();if(names.has(key))fail('同一隻毛孩的項目名稱不能重複');names.add(key);
  }
  for(const r of p.records){if(allIds.has(r.id))fail('自訂追蹤紀錄編號重複');record(r,p.definitions);allIds.add(r.id)}
  if(!portable){
   if(!Array.isArray(p.operations)||p.operations.length>LIMITS.operations)fail('自訂追蹤操作記錄超過上限');const ops=new Set();
   for(const o of p.operations){object(o,['id','request','result']);id(o.id);if(ops.has(o.id)||typeof o.request!=='string'||o.request.length>(value.version===3?64000:5000))fail('自訂追蹤操作編號重複或損壞');ops.add(o.id);object(o.result,['id','revision','entity']);id(o.result.id);integer(o.result.revision,1);if(!['definition','record'].includes(o.result.entity))fail('自訂追蹤操作結果不正確');let q;try{q=JSON.parse(o.request)}catch{fail('自訂追蹤操作內容損壞')}request(q);if(value.version===1&&(q.kind==='rebind'||q.kind==='define'&&own(q.values,'options')||q.kind==='revise'&&own(q.values.definition,'options')))fail('v1 自訂追蹤資料不能包含選項');const d=q.kind==='define'?q.values:q.kind==='revise'?q.values.definition:null;if(d?.kind==='form'){if(value.version<3)fail('組合欄位需要 v3 自訂追蹤資料');formSeen=true}if(q.op_id!==o.id||q.id!==o.result.id)fail('自訂追蹤操作關聯不正確')}
  }
 }
 if(value.version===3&&!formSeen)fail('v3 自訂追蹤資料缺少組合欄位歷史');
 let raw;try{raw=JSON.stringify(value,(k,v)=>{if(typeof v==='number'&&!Number.isFinite(v))fail('自訂追蹤含有無效數值');return v})}catch{fail('自訂追蹤資料無法序列化')}
 if(new TextEncoder().encode(raw).length>LIMITS.bytes)fail('自訂追蹤資料超過 512 KB，請先完整備份並保留原始資料');return copy(value);
}
function request(q){object(q,['op_id','kind','id','base','values']);id(q.op_id);id(q.id);integer(q.base);if(!['define','revise','active','drop','record','edit','rebind','withdraw','restore'].includes(q.kind))fail('自訂追蹤操作不正確');
 if(q.kind==='define')definition(q.values);
 else if(q.kind==='revise'){object(q.values,['definition','confirm_schema_change']);definition(q.values.definition);if(typeof q.values.confirm_schema_change!=='boolean')fail('請確認項目版本變更')}
 else if(q.kind==='active'){object(q.values,['active']);if(typeof q.values.active!=='boolean')fail('項目啟用狀態不正確')}
 else if(q.kind==='record'){object(q.values,['tracker_id','definition_version','event']);id(q.values.tracker_id);integer(q.values.definition_version,1);event(q.values.event)}
 else if(q.kind==='edit')event(q.values);
 else if(q.kind==='rebind'){object(q.values,['definition_version','event','confirm_definition_change']);integer(q.values.definition_version,1);event(q.values.event);if(q.values.confirm_definition_change!==true)fail('改綁版本前請明確確認')}
 else if(q.values!==null)fail('這個操作不接受額外欄位');return q;
}
function pet(snapshot,petId){id(petId);return snapshot.pets.find(p=>p.pet_id===petId)||{pet_id:petId,revision:0,definitions:[],records:[],operations:[]}}
function apply(snapshot,petId,command,now=new Date().toISOString()){
 const next=validate(snapshot);id(petId);request(command);stamp(now);const q=commandCopy(command);
 if(q.kind==='define')q.values=canonicalDefinition(q.values);else if(q.kind==='revise')q.values.definition=canonicalDefinition(q.values.definition);
 const p=pet(next,petId),payload=JSON.stringify(q),receipt=p.operations.find(o=>o.id===q.op_id);
 if(receipt){if(receipt.request!==payload)fail('同一操作編號不能改內容重送，請重新確認');return {snapshot:next,result:{...receipt.result,replayed:true}}}
 if(p.operations.length>=LIMITS.operations)fail('自訂追蹤操作記錄已滿，請先完整備份並保留資料');
 let target,entity;
 if(['define','revise','active','drop'].includes(q.kind)){
  entity='definition';target=p.definitions.find(d=>d.id===q.id);
  if(q.kind==='define'){
   if(target||q.base!==0||next.pets.some(x=>x.definitions.some(d=>d.id===q.id)||x.records.some(r=>r.id===q.id)))fail('項目已存在或編號重複');
   target={id:q.id,revision:1,active:true,versions:[{version:1,...q.values}]};p.definitions.push(target);if(q.values.kind==='choice'||q.values.kind==='form')next.version=Math.max(next.version,q.values.kind==='form'?3:2);
  }else{
   if(!target||target.revision!==q.base)fail('項目已被其他操作修改，請重新開啟');
   if(q.kind==='drop'){if(p.records.some(r=>r.tracker_id===q.id))fail('項目已有歷史紀錄，請改用停用，不能刪除歷史');p.definitions=p.definitions.filter(d=>d.id!==q.id);target={...target,revision:target.revision+1}}
   else if(q.kind==='active'){target.active=q.values.active;target.revision++}
   else{
    const prior=target.versions.at(-1),v=q.values.definition;
    if((prior.kind!==v.kind||prior.unit!==v.unit)&&p.records.some(r=>r.tracker_id===q.id)&&!q.values.confirm_schema_change)fail('變更輸入方式或單位前，請確認會建立新版本；舊紀錄不會換算');
    if(v.kind==='choice'){
     const used=new Set(p.records.filter(r=>r.tracker_id===q.id&&versionFor(p,r)?.kind==='choice').map(r=>r.value.option_id));
     if([...used].some(optionId=>!v.options.some(o=>o.id===optionId)))fail('已有紀錄使用的選項不能刪除，請改成停用');
     next.version=Math.max(next.version,2);
    }
    if(v.kind==='form'){
     const used=new Map();
     for(const r of p.records.filter(r=>r.tracker_id===q.id)){const old=versionFor(p,r);if(old?.kind!=='form')continue;for(const field of old.fields.filter(f=>own(r.value,f.id))){if(!used.has(field.id))used.set(field.id,[]);used.get(field.id).push({field,value:r.value[field.id]})}}
     for(const [fieldId,entries] of used){const field=v.fields.find(f=>f.id===fieldId),before=prior.kind==='form'&&prior.fields.find(f=>f.id===fieldId);if(!field)fail('已有紀錄使用的欄位不能刪除，請改成停用');if(before&&(before.kind!==field.kind||before.unit!==field.unit)&&!q.values.confirm_schema_change)fail('變更欄位輸入方式或單位前，請確認會建立新版本；舊紀錄不會換算');if(field.kind==='choice'&&entries.some(e=>e.field.kind==='choice'&&!field.options.some(o=>o.id===e.value.option_id)))fail('已有紀錄使用的選項不能刪除，請改成停用')}
     next.version=3;
    }
    target.versions.push({version:prior.version+1,...v});target.revision++;
   }
  }
 }else{
  entity='record';target=p.records.find(r=>r.id===q.id);
  if(q.kind==='record'){
   const d=p.definitions.find(d=>d.id===q.values.tracker_id),version=d?.versions.at(-1);
   if(!d||!d.active||d.revision!==q.base||version.version!==q.values.definition_version)fail('項目已停用或版本已改變，請重新開啟記錄');
   if(target||next.pets.some(x=>x.definitions.some(d=>d.id===q.id)||x.records.some(r=>r.id===q.id)))fail('紀錄編號已存在');
   writableValue(q.values.event.value,version);target={id:q.id,tracker_id:d.id,definition_version:version.version,revision:1,...q.values.event,withdrawn:false,created_at:now,updated_at:now};p.records.push(target);
  }else{
   if(!target||target.revision!==q.base)fail('這筆紀錄已被其他操作修改，請重新開啟');
   if(q.kind==='edit'){if(target.withdrawn)fail('請先恢復已撤回的紀錄，再修改');const version=p.definitions.find(d=>d.id===target.tracker_id).versions.find(v=>v.version===target.definition_version);writableValue(q.values.value,version,target.value);Object.assign(target,q.values)}
   else if(q.kind==='rebind'){
    if(target.withdrawn)fail('請先恢復已撤回的紀錄，再修改');
    const d=p.definitions.find(d=>d.id===target.tracker_id),version=d?.versions.at(-1);
    if(!d?.active||!['choice','form'].includes(version.kind)||version.version!==q.values.definition_version)fail('只能改綁到這個項目目前啟用的最新選項或組合版本');
    writableValue(q.values.event.value,version);Object.assign(target,q.values.event);target.definition_version=version.version;
   }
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
function compatibleFormValue(previous,value,current){
 const entries=[];
 for(const field of current.fields.filter(f=>f.active)){const old=previous.fields.find(f=>f.id===field.id);if(!old||!own(value,field.id)||old.kind!==field.kind||old.unit!==field.unit)continue;try{const v=field.kind==='choice'?choiceValue(field,value[field.id].option_id):value[field.id];writableValue(v,field);entries.push([field.id,copy(v)])}catch{}}
 return Object.fromEntries(entries);
}
function lastValue(snapshot,petId,trackerId){const p=pet(validate(snapshot),petId),d=p.definitions.find(d=>d.id===trackerId);if(!d)return null;const current=d.versions.at(-1);for(const r of p.records.filter(r=>r.tracker_id===trackerId&&!r.withdrawn).sort((a,b)=>b.occurred_at.localeCompare(a.occurred_at)||a.id.localeCompare(b.id))){const v=versionFor(p,r);if(v.kind!==current.kind||v.unit!==current.unit)continue;try{const value=current.kind==='form'?compatibleFormValue(v,r.value,current):current.kind==='choice'?choiceValue(current,r.value.option_id):r.value;if(current.kind!=='form')checkValue(value,current);return {value,note:r.note}}catch{}}return null}
function cloneDefinition(source,{name:nextName=source?.name,idFactory=()=>globalThis.crypto.randomUUID()}={}){
 const {version,...base}=source||{},d=normalizeDefinition({...base,name:nextName}),seen=new Set();
 if(d.kind!=='form')fail('請選擇要複製的組合項目');if(typeof idFactory!=='function')fail('複製項目需要新的編號');
 for(const f of d.fields){seen.add(f.id);for(const o of f.options||[])seen.add(o.id)}
 const fresh=()=>{const next=id(idFactory());if(seen.has(next))fail('複製的欄位與選項需要全新且不重複的編號');seen.add(next);return next};
 for(const f of d.fields){f.id=fresh();if(f.kind==='choice')for(const o of f.options)o.id=fresh()}return d;
}
function formRebindPreview(snapshot,petId,recordId){
 const p=pet(validate(snapshot),petId),r=p.records.find(x=>x.id===recordId),d=p.definitions.find(x=>x.id===r?.tracker_id),current=d?.versions.at(-1),previous=r&&versionFor(p,r);
 if(!r||r.withdrawn||!d?.active||previous.kind!=='form'||current.kind!=='form')fail('請選擇可改綁的組合紀錄');
 const value=compatibleFormValue(previous,r.value,current),fields=[];
 for(const f of current.fields){const old=previous.fields.find(x=>x.id===f.id),retained=own(value,f.id);const entry={id:f.id,name:f.name,kind:f.kind,unit:f.unit,active:f.active,required:f.required,status:retained?'retained':!f.active?'omitted':!old?'new':own(r.value,f.id)?'unmapped':'omitted'};if(old){entry.original_name=old.name;entry.original_kind=old.kind;entry.original_unit=old.unit;if(own(r.value,f.id))entry.original_value=copy(r.value[f.id])}if(retained)entry.value=copy(value[f.id]);fields.push(entry)}
 for(const f of previous.fields.filter(f=>!current.fields.some(x=>x.id===f.id))){const entry={id:f.id,name:f.name,kind:f.kind,unit:f.unit,active:false,required:f.required,status:'unmapped',original_name:f.name,original_kind:f.kind,original_unit:f.unit};if(own(r.value,f.id))entry.original_value=copy(r.value[f.id]);fields.push(entry)}
 return {definition_version:current.version,fields,value};
}
function fieldSummary(snapshot,petId,on,trackerId=''){
 date(on);if(trackerId)id(trackerId);const p=pet(validate(snapshot),petId),groups=new Map();
 const group=(d,v,f)=>{const key=JSON.stringify([d.id,f.id,f.kind,f.unit]);let g=groups.get(key);if(!g){g={tracker_id:d.id,field_id:f.id,name:f.name,tracker_name:d.versions.at(-1).name,kind:f.kind,unit:f.unit,count:0,total:null,yes:0,no:0,values:[],versions:[],names:[]};groups.set(key,g)}if(!g.versions.includes(v.version))g.versions.push(v.version);if(!g.names.includes(f.name))g.names.push(f.name);return g};
 for(const r of p.records.filter(r=>!r.withdrawn&&r.occurred_on===on&&(!trackerId||r.tracker_id===trackerId))){const d=p.definitions.find(d=>d.id===r.tracker_id),v=versionFor(p,r);if(v.kind!=='form')continue;for(const f of v.fields.filter(f=>own(r.value,f.id))){const g=group(d,v,f),value=r.value[f.id];g.count++;
  if(f.kind==='number'){const sum=(g._scaled||0)+Math.round(value*1e6);g._scaled=sum;if(!Number.isSafeInteger(sum)){g.overflow=true;g.total=null}else if(!g.overflow)g.total=sum/1e6}
  else if(f.kind==='check'){if(value)g.yes++;else g.no++}
  else if(f.kind==='choice'){g.values.push(value.label);g.choices??=[];let choice=g.choices.find(x=>x.option_id===value.option_id);if(!choice){choice={option_id:value.option_id,label:value.label,count:0,labels:[]};g.choices.push(choice)}choice.count++;if(!choice.labels.includes(value.label))choice.labels.push(value.label)}else g.values.push(value);
 }}
 for(const d of p.definitions.filter(d=>d.active&&(!trackerId||d.id===trackerId))){const v=d.versions.at(-1);if(v.kind==='form')for(const f of v.fields.filter(f=>f.active))group(d,v,f)}
 return [...groups.values()].map(g=>{delete g._scaled;if(g.kind==='choice'&&!g.choices)g.choices=[];return g});
}
function summary(snapshot,petId,on){date(on);const p=pet(validate(snapshot),petId),groups=new Map();
 for(const r of p.records.filter(r=>r.occurred_on===on&&!r.withdrawn)){const d=p.definitions.find(d=>d.id===r.tracker_id),v=versionFor(p,r),key=JSON.stringify([r.tracker_id,v.kind,v.unit]);let g=groups.get(key);if(!g){g={tracker_id:r.tracker_id,name:d.versions.at(-1).name,kind:v.kind,unit:v.unit,count:0,total:null,yes:0,no:0,values:[],versions:[]};groups.set(key,g)}g.count++;if(!g.versions.includes(v.version))g.versions.push(v.version);
  if(v.kind==='number'){const sum=(g._scaled||0)+Math.round(r.value*1e6);g._scaled=sum;if(!Number.isSafeInteger(sum)){g.overflow=true;g.total=null}else if(!g.overflow)g.total=sum/1e6}
  else if(v.kind==='check'){if(r.value)g.yes++;else g.no++}
  else if(v.kind==='choice'){
   g.values.push(r.value.label);g.choices??=[];let choice=g.choices.find(o=>o.option_id===r.value.option_id);
   if(!choice){choice={option_id:r.value.option_id,label:d.versions.at(-1).options?.find(o=>o.id===r.value.option_id)?.label||r.value.label,count:0,labels:[]};g.choices.push(choice)}
   choice.count++;if(!choice.labels.includes(r.value.label))choice.labels.push(r.value.label);
  }else if(v.kind!=='form')g.values.push(r.value);
 }
 for(const d of p.definitions.filter(d=>d.active)){const v=d.versions.at(-1),key=JSON.stringify([d.id,v.kind,v.unit]);if(!groups.has(key))groups.set(key,{tracker_id:d.id,name:v.name,kind:v.kind,unit:v.unit,count:0,total:null,yes:0,no:0,values:[],versions:[v.version]})}
 const formGroups=[...groups.values()].filter(g=>g.kind==='form'),formFields=formGroups.length?fieldSummary(snapshot,petId,on):[];
 return [...groups.values()].map(g=>{delete g._scaled;if(g.kind==='choice'&&!g.choices)g.choices=[];if(g.kind==='form')g.fields=formFields.filter(f=>f.tracker_id===g.tracker_id);return g});
}
function toPortable(snapshot,allowedPetIds=null){
 const s=validate(snapshot,allowedPetIds),version=hasForms(s)?3:hasChoices(s)?2:1,pets=s.pets.filter(p=>p.definitions.length||p.records.length).map(({operations,...p})=>p);
 if(version===1)for(const p of pets)for(const d of p.definitions)d.versions=d.versions.map(({options,...v})=>v);
 return validate({schema:BACKUP,version,pets},allowedPetIds,true);
}
function fromPortable(value,allowedPetIds){const s=validate(value,allowedPetIds,true);return validate({schema:SCHEMA,version:s.version,pets:s.pets.map(p=>({...p,operations:[]}))},allowedPetIds)}
function csvCell(v){if(typeof v==='number'&&Number.isFinite(v))return '"'+String(v)+'"';const s=String(v??''),guard=/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(s)?"'"+s:s;return '"'+guard.replace(/"/g,'""')+'"'}
function exportCsv(snapshot,petId){const p=pet(validate(snapshot),petId),form=p.definitions.some(d=>d.versions.some(v=>v.kind==='form')),choice=form||p.definitions.some(d=>d.versions.some(v=>v.kind==='choice')),headers=['紀錄編號','項目編號','項目名稱','輸入方式','定義版本','單位','日期','原事件時間 UTC','當時時區分鐘','數值或內容','備註','狀態','修改版本'];if(choice)headers.push('選項編號');if(form)headers.push('欄位編號','當時欄位名稱','欄位填寫狀態');const rows=[headers];for(const r of p.records.slice().sort((a,b)=>a.occurred_at.localeCompare(b.occurred_at)||a.id.localeCompare(b.id))){const v=versionFor(p,r);for(const f of v.kind==='form'?v.fields:[v]){const filled=v.kind!=='form'||own(r.value,f.id),value=filled?(v.kind==='form'?r.value[f.id]:r.value):'',line=[r.id,r.tracker_id,v.name,TYPES[f.kind],v.version,f.unit,r.occurred_on,r.occurred_at,r.utc_offset_minutes,filled&&f.kind==='choice'?value.label:value,r.note,r.withdrawn?'已撤回':'有效',r.revision];if(choice)line.push(filled&&f.kind==='choice'?value.option_id:'');if(form)line.push(v.kind==='form'?f.id:'',v.kind==='form'?f.name:'',filled?'已填寫':'未填寫');rows.push(line)}}return '\ufeff'+rows.map(row=>row.map(csvCell).join(',')).join('\r\n')+'\r\n'}
function scopeKey(mode,ownerId){if(!['guest','cloud'].includes(mode)||mode==='guest'&&ownerId!==null||mode==='cloud'&&(typeof ownerId!=='string'||!ownerId))fail('自訂追蹤帳號作用域不正確');if(ownerId!==null)id(ownerId);return 'pawdays-custom-trackers:'+JSON.stringify([mode,ownerId])}
return Object.freeze({TYPES,LIMITS,empty,validate,normalizeDefinition,decimal,apply,pet,history,lastValue,summary,toPortable,fromPortable,exportCsv,scopeKey,choiceOptions,choiceValue,formFields,cloneDefinition,formRebindPreview,fieldSummary});
});
