/* Cycle 1: version-aware, read-only exploration of canonical local tracking data. */
const PawDaysTrackingReview=(()=>{
 'use strict';
 const H=PawDaysWorkbench.helpers,{cv,html,input,select,check,button,value,checked,dates,picked,bad,csv,guard}=H;
 const types=[['number','數量','Number'],['check','開關','Yes or no'],['text','短文','Text'],['time','時間','Time'],['choice','選項','Choice']];
 const kindName=k=>{const t=types.find(t=>t[0]===k);return t?cv(t[1],t[2]):k};
 const sourceError=()=>Error(cv('追蹤來源已變更，請按「重設此工具」後重新讀取。','Tracking sources changed. Reset this tool and load the snapshot again.'));
 function project(state,id){
  if(state.deleted.includes(id))throw Error(cv('這隻毛孩的本機追蹤已刪除，請重新開啟目前資料。','This pet’s local tracking data was deleted. Reopen the current records.'));
  let all;try{all=state.raw===null?CT.empty():CT.validate(JSON.parse(state.raw))}catch{throw Error(cv('追蹤資料無法安全讀取，請保留原資料並使用原始資料救援。','Tracking data could not be read safely. Keep the original data and use data rescue.'))}
  const p=CT.pet(all,id);
  if(p.records.length>5000)throw Error(cv('此工具最多讀取5000筆追蹤；請使用原有歷史與完整備份。','This tool supports up to 5,000 tracking entries. Use the original history and full backup.'));
  const data={revision:p.revision,definitions:p.definitions,records:p.records};
  return {data,token:JSON.stringify([state.epoch,data]),epoch:state.epoch};
 }
 async function read(u){
  let state;try{state=await customStoredState(CT.scopeKey('guest',null))}catch{throw Error(cv('無法讀取本機追蹤資料；原資料未變更，請稍後重試。','Local tracking data could not be read. Original data is unchanged; try again.'))}
  guard(u);return {...project(state,u.data.pet.id),raw:state.raw};
 }
 function cachedGuard(u){
  const source=u.stash.tracking;if(!source)return;
  const cache=meta.customTrackerCache;
  if(cache?.key===CT.scopeKey('guest',null)){
   const current=project({raw:cache.raw,epoch:cache.epoch,deleted:[]},u.data.pet.id);
   if(current.token!==source.token)throw sourceError();
  }
 }
 async function validate(u){
  if(!u.stash.tracking)throw Error(cv('請先按「讀取追蹤快照」。','Load a tracking snapshot first.'));
  const fresh=await read(u);if(fresh.token!==u.stash.tracking.token)throw sourceError();return fresh;
 }
 function baseFields(){return '<p>'+html(cv('只讀取這隻毛孩已保存的追蹤；不會建立、改寫或合併紀錄。匯出是當次快照，之後的修改需重新讀取，並非可還原備份。','Read this pet’s saved tracking entries without creating, editing or merging records. Exports are snapshots; reload to include later edits. They are not restorable backups.'))+'</p>'+button('load-tracking','讀取追蹤快照','Load tracking snapshot')+'<p data-tracking-source role="status">'+html(cv('尚未讀取。','Not loaded.'))+'</p><fieldset data-tracking-picks><legend>'+html(cv('選擇追蹤項目','Choose trackers'))+'</legend></fieldset>'+check('archived','包含已停用項目','Include archived trackers')+'<div class="wb-grid">'+input('from','開始日期','Start date',addDays(localDate(),-29),'date')+input('to','結束日期','End date',localDate(),'date')+'</div><div class="wb-actions">'+button('range7','最近7天','Last 7 days')+button('range30','最近30天','Last 30 days')+button('range90','最近90天','Last 90 days')+'</div>';}
 async function action(u,key){
  if(/^range(7|30|90)$/.test(key)){const n=Number(key.slice(5));u.form.querySelector('[data-wb-input=from]').value=addDays(localDate(),1-n);u.form.querySelector('[data-wb-input=to]').value=localDate();return;}
  if(key!=='load-tracking')return;
  const seq=u.seq,load=u.form.querySelector('[data-wb-action=load-tracking]'),label=u.form.querySelector('[data-tracking-source]');
  u.stash.tracking=null;u.form.querySelector('[data-tracking-picks]').querySelectorAll('label').forEach(n=>n.remove());load.disabled=true;label.textContent=cv('正在讀取已保存的追蹤…','Reading saved tracking entries…');
  try{
   const source=await read(u);if(seq!==u.seq)return;guard(u);
   customCache(CT.scopeKey('guest',null),source.raw,source.epoch);u.stash.tracking=source;
   const fieldset=u.form.querySelector('[data-tracking-picks]');
   fieldset.insertAdjacentHTML('beforeend',source.data.definitions.map(d=>{const v=d.versions.at(-1);return '<label class="wb-check" data-tracking-choice data-archived="'+(!d.active)+'"><input type="checkbox" data-wb-input="tracker" value="'+html(d.id)+'" '+(d.active?'checked':'')+'><span><span data-no-translate>'+html(ownText(v.name))+'</span> · '+html(kindName(v.kind))+(d.active?'':' · '+html(cv('已停用','Archived')))+'</span></label>'}).join(''));
   const count=source.data.definitions.length,records=source.data.records.length;
   label.replaceChildren();const name=document.createElement('span');name.dataset.noTranslate='';name.textContent=u.data.pet.name;label.append(name,document.createTextNode(' · '+cv('已讀取 '+count+' 項／'+records+' 筆。','Loaded '+count+' '+(count===1?'tracker':'trackers')+' / '+records+' '+(records===1?'entry':'entries')+'.')));
   const units=[...new Set(source.data.definitions.flatMap(d=>d.versions.filter(v=>v.kind==='number').map(v=>v.unit)))].sort();
   const unit=u.form.querySelector('[data-wb-input=unit]');if(unit){unit.innerHTML='<option value="all">'+html(cv('全部單位','All units'))+'</option>'+units.map(v=>'<option data-no-translate value="'+html('u:'+v)+'">'+html(v||cv('無單位','No unit'))+'</option>').join('')}
   const version=u.form.querySelector('[data-wb-input=version]');if(version){const max=Math.max(0,...source.data.definitions.map(d=>d.versions.length));version.innerHTML='<option value="all">'+html(cv('全部歷史版本','All historical versions'))+'</option><option value="latest">'+html(cv('僅目前定義版本','Current definition version only'))+'</option>'+Array.from({length:max},(_,i)=>'<option value="v:'+(i+1)+'">'+html(cv('第 '+(i+1)+' 版','Version '+(i+1)))+'</option>').join('')}
   change(u);
  }catch(error){if(seq!==u.seq)return;throw error}finally{if(seq===u.seq&&u.root.isConnected)load.disabled=false;}
 }
 function change(u){for(const label of u.form.querySelectorAll('[data-tracking-choice][data-archived=true]')){const show=checked(u,'archived');label.hidden=!show;const field=label.querySelector('input');field.disabled=!show;if(!show)field.checked=false;}}
 function selected(u){
  if(!u.stash.tracking)throw Error(cv('請先按「讀取追蹤快照」。','Load a tracking snapshot first.'));
  const ids=new Set(picked(u,'tracker')),defs=u.stash.tracking.data.definitions.filter(d=>ids.has(d.id)&&(d.active||checked(u,'archived')));
  if(!defs.length)bad('tracker','請至少選擇一個追蹤項目。','Choose at least one tracker.');return defs;
 }
 function entries(u,defs){
  const byId=new Map(defs.map(d=>[d.id,d]));
  return u.stash.tracking.data.records.filter(r=>byId.has(r.tracker_id)).map(r=>{const d=byId.get(r.tracker_id),v=d.versions.find(v=>v.version===r.definition_version);return {...r,definition:v,tracker:d}});
 }
 function time(r){return new Date(Date.parse(r.occurred_at)+r.utc_offset_minutes*60000).toISOString().slice(11,16)}
 function valueText(r){return r.definition.kind==='check'?(r.value?cv('是','Yes'):cv('否','No')):r.definition.kind==='choice'?r.value.label:String(r.value)}
 function optionalNumber(u,key){const raw=value(u,key).normalize('NFKC').trim();if(!raw)return null;if(!/^-?\d+(?:\.\d{1,6})?$/.test(raw)||!Number.isSafeInteger(Math.round(Number(raw)*1e6)))bad(key,'請填最多六位小數的有效數字。','Enter a valid number with up to six decimal places.');return Number(raw)}
 function commonMeta(u){return {schema:'pawdays-tracking-review',version:1,snapshot_at:new Date().toISOString(),notice:'Read-only local snapshot, not a restorable backup. No health assessment, unit conversion or inferred missing values.',...(checked(u,'pet-name')?{pet_name:u.data.pet.name}:{})};}
 const group={id:'tracking',formats:['csv','json'],title:['自訂追蹤紀錄檢視','Tracking record explorer'],guard:cachedGuard,validate,action,change,
  fields(){return baseFields()+'<div class="wb-grid">'+select('kind','填寫方式','Entry type',[['','全部方式','All entry types'],...types])+select('version','定義版本','Definition version',[['all','先讀取快照','Load a snapshot first']])+select('unit','原始數值單位','Original numeric unit',[['all','全部單位','All units']])+select('boolean','開關內容','Yes / no value',[['','全部內容','Any value'],['yes','僅明確「是」','Explicit yes only'],['no','僅明確「否」','Explicit no only']])+input('minimum','最小數值（可略過）','Minimum value (optional)','','text','inputmode="decimal" maxlength="32"')+input('maximum','最大數值（可略過）','Maximum value (optional)','','text','inputmode="decimal" maxlength="32"')+'</div>'+input('query','搜尋名稱與原值','Search names and original values','','search','maxlength="200"')+check('case-sensitive','區分英文大小寫','Match letter case')+check('notes','搜尋、顯示及輸出原備註','Search, show and export original notes')+check('withdrawn','包含已撤回紀錄','Include withdrawn entries')+check('pet-name','檔案包含毛孩名字','Include the pet’s name in files')+check('identifiers','檔案包含原始紀錄編號','Include original record IDs in files')+select('order','排列方式','Sort order',[['newest','事件時間由新到舊','Event time: newest first'],['oldest','事件時間由舊到新','Event time: oldest first'],['tracker','追蹤名稱、事件時間','Tracker name, then event time'],['date','原記錄日期、事件時間','Original date, then event time']]);},
  async build(u){
   await validate(u);const period=dates(u,366),defs=selected(u);let rows=entries(u,defs).filter(r=>r.occurred_on>=period.from&&r.occurred_on<=period.to&&(checked(u,'withdrawn')||!r.withdrawn));
   const kind=value(u,'kind'),version=value(u,'version'),unit=value(u,'unit'),boolean=value(u,'boolean');
   rows=rows.filter(r=>(!kind||r.definition.kind===kind)&&(version==='all'||version==='latest'&&r.definition_version===r.tracker.versions.at(-1).version||version==='v:'+r.definition_version)&&(unit==='all'||r.definition.kind==='number'&&unit==='u:'+r.definition.unit)&&(!boolean||r.definition.kind==='check'&&r.value===(boolean==='yes')));
   const minimum=optionalNumber(u,'minimum'),maximum=optionalNumber(u,'maximum');if(minimum!==null&&maximum!==null&&minimum>maximum)bad('maximum','最大數值不能小於最小數值。','Maximum value must be at least the minimum.');
   if(minimum!==null||maximum!==null){if(unit==='all'&&new Set(rows.filter(r=>r.definition.kind==='number').map(r=>r.definition.unit)).size>1)bad('unit','請先選一種原始單位再篩選數值，不會換算單位。','Choose one original unit before filtering numbers. Units are never converted.');rows=rows.filter(r=>r.definition.kind==='number'&&(minimum===null||r.value>=minimum)&&(maximum===null||r.value<=maximum));}
   const fold=s=>{s=String(s).normalize('NFKC');return checked(u,'case-sensitive')?s:s.toLowerCase()},query=fold(value(u,'query'));
   rows=rows.filter(r=>fold([r.definition.name,valueText(r),r.definition.kind==='choice'?r.value.option_id:'',checked(u,'notes')?r.note:''].join('\n')).includes(query));
   const order=value(u,'order');rows.sort((a,b)=>(order==='tracker'?a.definition.name.localeCompare(b.definition.name):order==='date'?a.occurred_on.localeCompare(b.occurred_on):0)||(order==='oldest'?a.occurred_at.localeCompare(b.occurred_at):b.occurred_at.localeCompare(a.occurred_at))||a.id.localeCompare(b.id));
   const hasChoices=rows.some(r=>r.definition.kind==='choice');
   const headers=['tracker','definition_version','entry_type','unit','original_date','original_time','utc_offset_minutes','occurred_at','value','withdrawn',...(hasChoices?['option_id','option_label']:[]),...(checked(u,'notes')?['note']:[]),...(checked(u,'identifiers')?['tracker_id','record_id']:[])];
   const data=rows.map(r=>[r.definition.name,r.definition_version,r.definition.kind,r.definition.unit,r.occurred_on,time(r),r.utc_offset_minutes,r.occurred_at,r.value,r.withdrawn,...(hasChoices?[r.definition.kind==='choice'?r.value.option_id:null,r.definition.kind==='choice'?r.value.label:null]:[]),...(checked(u,'notes')?[r.note]:[]),...(checked(u,'identifiers')?[r.tracker_id,r.id]:[])]);
   const report={...commonMeta(u),version:hasChoices?2:1,from:period.from,to:period.to,entries:data.map(row=>Object.fromEntries(headers.map((h,i)=>[h,row[i]])))};
   const csvData=data.map(row=>row.map((cell,i)=>headers[i]==='value'&&cell&&typeof cell==='object'?cell.label:cell)),csvHeaders=checked(u,'pet-name')?['pet_name',...headers]:headers,csvRows=checked(u,'pet-name')?csvData.map(row=>[u.data.pet.name,...row]):csvData;
   return {note:cv('符合 '+rows.length+' 筆；顯示原版本、原日期與時區，空白不代表0或未完成。最多預覽200筆，檔案包含全部符合項。','Matching entries: '+rows.length+'. Original versions, dates and offsets are preserved. Blank does not mean zero or not done. Preview shows up to 200 entries; files include every match.'),sections:[[cv('追蹤紀錄','Tracking entries'),[cv('項目','Tracker'),cv('版本','Version'),cv('填法','Entry type'),cv('單位','Unit'),cv('原日期','Original date'),cv('原時間','Original time'),cv('時差分鐘','UTC offset (minutes)'),cv('原時間戳','Original timestamp'),cv('原值','Original value'),cv('已撤回','Withdrawn'),...(checked(u,'notes')?[cv('原備註','Original note')]:[])],rows.slice(0,200).map(r=>[r.definition.name,r.definition_version,kindName(r.definition.kind),r.definition.unit,r.occurred_on,time(r),r.utc_offset_minutes,r.occurred_at,valueText(r),r.withdrawn?cv('是','Yes'):cv('否','No'),...(checked(u,'notes')?[r.note]:[])])]],files:rows.length?{csv:{type:'text/csv;charset=utf-8',text:csv(csvHeaders,csvRows)},json:{type:'application/json',text:JSON.stringify(report,null,2)}}:{}};
  }};
 PawDaysWorkbench.register(group);
 return {baseFields,action,change,selected,entries,validate,cachedGuard,time,kindName,commonMeta,valueText};
})();
