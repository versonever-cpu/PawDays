/* Cycle 10: bounded, read-only presence/size review of current-pet backup references. */
(()=>{
 'use strict';
 const {cv,html,input,button,select,check,value,checked,picked,csv,guard}=PawDaysWorkbench.helpers;
 const kinds=[['records','文字紀錄','Text records'],['photos','本機照片','Local photos'],['documents','本機文件','Local documents'],['recordings','本機錄音','Local recordings'],['trackers','自訂追蹤','Custom tracking']];
 const label=k=>{const t=kinds.find(t=>t[0]===k);return t?cv(t[1],t[2]):k};
 const maxReferences=500;
 function byteInfo(v,kind){
  if(v==null)return {storage:'missing',bytes:null,mime:null};
  if(v instanceof Blob)return {storage:'legacy_blob',bytes:v.size,mime:v.type||null};
  if(kind==='recordings'&&v.blob instanceof Blob)return {storage:'legacy_blob',bytes:v.blob.size,mime:v.blob.type||v.mime||null};
  if(kind==='photos'&&(v.version!==1||typeof v.mime_type!=='string'))return {storage:'unrecognized',bytes:null,mime:null};
  const bytes=v?.bytes;
  if(bytes instanceof ArrayBuffer||ArrayBuffer.isView(bytes))return {storage:'byte_array',bytes:bytes.byteLength,mime:(kind==='photos'?v.mime_type:v.type||v.mime)||null};
  return {storage:'unrecognized',bytes:null,mime:null};
 }
 function dbRows(name,storeName,accept,wantedKeys=null){
  return new Promise((resolve,reject)=>{
   if(!globalThis.indexedDB){resolve({state:'unavailable',rows:[]});return;}
   let absent=false,done=false,db=null;const timer=setTimeout(()=>finish(null,Error('storage timeout')),15000),open=indexedDB.open(name);
   function finish(result,error){if(done)return;done=true;clearTimeout(timer);try{db?.close()}catch{}if(error)reject(error);else resolve(result)}
   open.onupgradeneeded=()=>{absent=true;try{open.transaction.abort()}catch{}finish({state:'not_found',rows:[]})};
   open.onblocked=()=>finish(null,Error('storage blocked'));
   open.onerror=()=>{if(!absent)finish(null,open.error||Error('storage unavailable'))};
   open.onsuccess=()=>{db=open.result;if(done){db.close();return;}if(!db.objectStoreNames.contains(storeName)){finish({state:'missing_store',rows:[]});return;}
    const tx=db.transaction(storeName,'readonly'),store=tx.objectStore(storeName),rows=[];let scanned=0;
    if(wantedKeys!==null){for(const key of wantedKeys){const request=store.get(key);request.onerror=()=>finish(null,request.error||Error('storage read failed'));request.onsuccess=()=>{try{if(request.result!==undefined&&accept(request.result,key))rows.push([key,request.result])}catch(e){try{tx.abort()}catch{}finish(null,e)}}}}
    else{const request=store.openCursor();request.onerror=()=>finish(null,request.error||Error('storage read failed'));request.onsuccess=()=>{const cursor=request.result;if(!cursor)return;if(++scanned>5000){try{tx.abort()}catch{}finish(null,Error('storage scan limit'));return;}try{if(accept(cursor.value,String(cursor.key)))rows.push([String(cursor.key),cursor.value]);cursor.continue()}catch(e){try{tx.abort()}catch{}finish(null,e)}};}
    tx.oncomplete=()=>finish({state:'read',rows});tx.onerror=tx.onabort=()=>finish(null,tx.error||Error('storage read failed'));
   };
  });
 }
 const unknown=(kind,count,why)=>({kind,count,known_bytes:null,unknown_files:count,checked:false,state:why});
 async function scan(u){
  const selected=new Set(picked(u,'component'));if(!selected.size)throw Error(cv('請至少選擇一種檢查範圍。','Choose at least one component to review.'));
  const id=u.data.pet.id,items=[],sources=[],counts=Object.fromEntries(TABLES.map(k=>[k,Array.isArray(meta.state[k])?meta.state[k].length:0]));
  const recordRows=TABLES.filter(t=>t!=='pets').map(t=>({kind:'records',record_type:t,count:(u.data[t]||[]).length}));
  const recordBytes=new TextEncoder().encode(JSON.stringify({pet:u.data.pet,tables:Object.fromEntries(recordRows.map(r=>[r.record_type,u.data[r.record_type]||[]]))})).length;
  if(selected.has('records'))sources.push({kind:'records',count:recordRows.reduce((n,r)=>n+r.count,0),known_bytes:recordBytes,unknown_files:0,checked:true,state:'snapshot_estimate'});
  async function attachments(kind,metadata,dbName,storeName){
   if(!selected.has(kind))return;
   if(metadata.length>maxReferences){sources.push(unknown(kind,metadata.length,'tool_limit'));return;}
   const ids=new Set(metadata.map(m=>String(m.id)));let found;
   try{found=await dbRows(dbName,storeName,(_v,key)=>ids.has(key),[...ids])}catch{sources.push(unknown(kind,metadata.length,'read_failed'));return;}
   guard(u);const byId=new Map(found.rows);let total=0,missing=0;
   for(let i=0;i<metadata.length;i++){
    const m=metadata[i],info=byteInfo(byId.get(String(m.id)),kind),declared=Number.isSafeInteger(m.size_bytes)&&m.size_bytes>=0?m.size_bytes:null;
    const supported=kind==='photos'?['image/jpeg','image/png','image/webp'].includes(m.mime_type):Object.hasOwn(DOC_MIMES,m.mime_type||'');
    let state=info.storage==='missing'?(found.state==='read'||found.state==='not_found'?'missing':'unknown'):info.bytes===null?'unknown':info.bytes===0?'empty':!supported?'unsupported_declared_type':declared!==null&&declared!==info.bytes?'size_mismatch':info.mime&&m.mime_type&&info.mime!==m.mime_type?'type_mismatch':'present';
    if(info.bytes===null)missing++;else total+=info.bytes;
    items.push({kind,index:i+1,id:String(m.id),title:kind==='photos'?String(m.file_name||''):String(m.title||m.file_name||''),file_name:String(m.file_name||''),mime:m.mime_type||'',declared_bytes:declared,actual_bytes:info.bytes,storage:info.storage,state});
   }
   sources.push({kind,count:metadata.length,known_bytes:missing?null:total,unknown_files:missing,checked:['read','not_found'].includes(found.state),state:found.state});
  }
  await attachments('photos',u.data.media_assets||[],'pawdays-v2-photos','images');
  await attachments('documents',u.data.documents||[],DOC_DB,'files');
  if(selected.has('recordings')){
   let result;try{const scope=b11Scope();result=await dbRows(VOICE_DB,'clips',v=>v?.scope===scope&&v.pet_id===id)}catch{result={state:'read_failed',rows:[]}}
   guard(u);let total=0,missing=0;
   for(let i=0;i<result.rows.length;i++){const [key,r]=result.rows[i],info=byteInfo(r,'recordings');if(info.bytes===null)missing++;else total+=info.bytes;items.push({kind:'recordings',index:i+1,id:key,title:String(r.name||''),file_name:'',mime:r.mime||'',declared_bytes:null,actual_bytes:info.bytes,storage:info.storage,state:'not_in_zip',byte_state:info.bytes===null?'unknown':info.bytes===0?'empty':'present',duration_seconds:typeof r.duration==='number'&&Number.isFinite(r.duration)?r.duration:null});}
   const known=['read','not_found'].includes(result.state);sources.push({kind:'recordings',count:known?result.rows.length:null,known_bytes:known&&!missing?total:null,unknown_files:known?missing:null,checked:known,state:result.state});
  }
  let tracking=null;
  if(selected.has('trackers')){
   try{
    const key=CT.scopeKey('guest',null),wanted=new Set([key,key+'#deleted-pets',key+'#epoch']),result=await dbRows('pawdays-custom-tracker-data-v1','scopes',(_v,k)=>wanted.has(k),[...wanted]);guard(u);
    if(!['read','not_found'].includes(result.state))sources.push(unknown('trackers',null,result.state));
    else{const values=new Map(result.rows),raw=values.get(key)??null,deleted=values.get(key+'#deleted-pets')??[];if(raw!==null&&typeof raw!=='string'||!Array.isArray(deleted))throw Error('invalid stored tracking');
     const data=raw===null?CT.empty():CT.validate(JSON.parse(raw)),p=CT.pet(data,id);if(deleted.includes(id))throw Error('deleted tracking source');
     tracking={definitions:p.definitions.length,records:p.records.length,withdrawn:p.records.filter(r=>r.withdrawn).length,portable_version:9,retry_receipts_exported:false};sources.push({kind:'trackers',count:p.records.length,known_bytes:new TextEncoder().encode(JSON.stringify({definitions:p.definitions,records:p.records})).length,unknown_files:0,checked:true,state:result.state});
    }
   }catch{sources.push(unknown('trackers',null,'read_failed'));}
  }
  guard(u);
  const totalRecords=Object.values(counts).reduce((n,v)=>n+v,0),deviceChecks=[{check:'guest_pet_limit',current:counts.pets,limit:2,state:counts.pets>2?'over_limit':'within_count_limit'},{check:'guest_total_record_limit',current:totalRecords,limit:10000,state:totalRecords>10000?'over_limit':'within_count_limit'},...Object.entries(counts).filter(([,n])=>n>5000).map(([table,n])=>({check:'guest_table_record_limit:'+table,current:n,limit:5000,state:'over_limit'}))];
  const binary=sources.filter(s=>['photos','documents'].includes(s.kind)),completeBinary=selected.has('photos')&&selected.has('documents')&&binary.length===2&&binary.every(s=>s.checked&&s.known_bytes!==null),binaryBytes=completeBinary?binary.reduce((n,s)=>n+s.known_bytes,0):null;
  const result={selected:[...selected],sources,items,record_counts:recordRows,record_snapshot_bytes:recordBytes,tracking,device_count_checks:deviceChecks,checked_pet_binary_bytes:binaryBytes,binary_limit:50*1024*1024,binary_limit_state:binaryBytes===null?'not_determined':binaryBytes>50*1024*1024?'over_limit':'checked_pet_within_limit'};
  return {...result,token:JSON.stringify(result)};
 }
 const stateText=s=>({present:cv('有原檔（未解碼）','Stored file present (not decoded)'),missing:cv('找不到原檔','Stored file missing'),unknown:cv('未能確認','Not determined'),empty:cv('原檔為0位元組','Stored file has zero bytes'),size_mismatch:cv('大小與中繼資料不同','Size differs from metadata'),type_mismatch:cv('儲存類型與中繼資料不同','Stored type differs from metadata'),unsupported_declared_type:cv('宣告類型不在備份支援範圍','Declared type is unsupported by backup'),not_in_zip:cv('錄音不在目前ZIP備份內','Recording is excluded from the current ZIP'),read_failed:cv('讀取失敗，並非0','Read failed; not zero'),not_found:cv('尚無此儲存區','No saved storage found'),read:cv('已讀取','Read'),unavailable:cv('此環境無法讀取','Storage unavailable'),missing_store:cv('儲存格式需核對','Storage layout needs review'),tool_limit:cv('超過此工具上限，未讀原檔','Tool limit reached; files not checked'),snapshot_estimate:cv('目前毛孩文字快照估計','Current-pet text snapshot estimate')})[s]||s;
 const group={id:'coverage',formats:['csv','json'],title:['備份範圍與本機用量檢查','Backup coverage and local footprint'],
  fields(){return '<p>'+html(cv('只檢查這隻毛孩已載入、有效的原檔參照與本機儲存資訊。不是備份或還原，不讀雲端、播放錄音、解碼照片，或清除任何資料。未登記原檔與沒有毛孩歸屬的錄音不會被猜配。','Review this pet’s loaded, valid file references and on-device storage facts. This does not create or restore a backup, read cloud files, play recordings, decode photos or delete data. Unindexed files and recordings without a pet association are not guessed.'))+'</p><fieldset><legend>'+html(cv('選擇檢查範圍','Components to review'))+'</legend>'+kinds.map(([k,z,e])=>check('component',z,e,true,'value="'+k+'"')).join('')+'</fieldset>'+button('scan-coverage','讀取本機用量快照','Read local footprint snapshot')+'<p data-coverage-loaded role="status">'+html(cv('尚未讀取。','Not loaded.'))+'</p>'+select('format','比較哪一種原匯出格式','Compare the existing export format',[['zip','本機完整ZIP','Guest full ZIP'],['json','純文字JSON','Text-only JSON'],['csv','一般CSV','Regular CSV']])+select('kind','原檔篩選','File type filter',[['','全部已檢查原檔','All checked files'],['photos','照片','Photos'],['documents','文件','Documents'],['recordings','錄音','Recordings']])+check('review-only','只列出需核對／不在ZIP的原檔','Show only items needing review or excluded from ZIP')+check('names','顯示、搜尋及輸出原檔名稱','Show, search and export original file names')+check('ids','輸出原檔編號','Include original file IDs')+input('query','搜尋已允許的類型／狀態／名稱','Search allowed types, states and names','','search','maxlength="200"')+select('csv-table','CSV輸出內容','CSV table',[['files','原檔參照','File references'],['counts','紀錄類別筆數','Record counts'],['summary','元件用量摘要','Component footprint'],['format','格式涵蓋範圍','Format coverage'],['limits','整台裝置筆數限制','Device count limits']]);},
  async action(u,key){if(key!=='scan-coverage')return;const seq=u.seq,button=u.form.querySelector('[data-wb-action=scan-coverage]'),token={};u.stash.coverage=null;u.stash.coverageRead=token;button.disabled=true;try{const result=await scan(u);if(seq!==u.seq)return;guard(u);u.stash.coverage=result;u.form.querySelector('[data-coverage-loaded]').textContent=cv('已讀取 '+result.sources.length+' 種元件／'+result.items.length+' 個原檔參照。','Read '+result.sources.length+' components / '+result.items.length+' file references.')}catch(e){if(seq!==u.seq)return;throw e}finally{if(u.stash.coverageRead===token&&u.root.isConnected)button.disabled=false}},
  change(u,node){const button=u.form.querySelector('[data-wb-action=scan-coverage]');if(button)button.disabled=false;if(node.dataset.wbInput==='component'){u.stash.coverage=null;u.form.querySelector('[data-coverage-loaded]').textContent=cv('選擇範圍已變更，請重新讀取。','Components changed. Read a new snapshot.');}},
  async validate(u){if(!u.stash.coverage)throw Error(cv('請先按「讀取本機用量快照」。','Read a local footprint snapshot first.'));const latest=await scan(u);if(latest.token!==u.stash.coverage.token)throw Error(cv('本機原檔或選擇範圍已變更，請重新讀取用量快照。','Local files or selected components changed. Read the footprint snapshot again.'));},
  async build(u){await group.validate(u);const s=u.stash.coverage,format=value(u,'format');if(!['zip','json','csv'].includes(format))throw Error(cv('請選擇提供的格式。','Choose a provided export format.'));
   const coverage=kinds.map(([kind])=>({component:kind,selected:s.selected.includes(kind),included:format==='zip'?kind!=='recordings':kind==='records',notice:kind==='recordings'?cv('錄音不在目前ZIP內，需另外保存WAV。','Recordings are outside the current ZIP; save WAV files separately.'):kind==='trackers'?(format==='zip'?cv('需要備份v9自訂追蹤區塊；重試收據不匯出。','Needs the custom-tracker block in backup v9; retry receipts are excluded.'):cv('一般紀錄CSV或只有表格的JSON不含自訂追蹤。','Not carried by a regular record CSV or text-only tables JSON.')):kind==='photos'||kind==='documents'?(format==='zip'?cv('需要所有參照原檔；存在與大小不等於已通過解碼。','Referenced original files are needed; presence/size is not decode validation.'):cv('不含原檔。','Original files are excluded.')):format==='csv'?cv('只輸出當時選擇的CSV紀錄類別。','Only the selected CSV record category is exported.'):cv('原有匯出含已保存的文字紀錄。','Saved text records are included by the existing export.')}));
   const query=value(u,'query').normalize('NFKC').toLowerCase(),kind=value(u,'kind'),rows=s.items.filter(r=>(!kind||r.kind===kind)&&(!checked(u,'review-only')||r.state!=='present')&&[label(r.kind),stateText(r.state),checked(u,'names')?r.title+'\n'+r.file_name:''].join('\n').normalize('NFKC').toLowerCase().includes(query));
   const fileColumns=['kind','index','declared_bytes','actual_bytes','storage','state',...(checked(u,'names')?['title','file_name']:[]),...(checked(u,'ids')?['id']:[])];
   const files=rows.map(r=>Object.fromEntries(fileColumns.map(k=>[k,r[k]??null]))),summary=s.sources.map(r=>({...r,component:label(r.kind)}));
   const tables={files:{columns:fileColumns,rows:files},counts:{columns:['record_type','count'],rows:s.record_counts},summary:{columns:['kind','count','known_bytes','unknown_files','checked','state'],rows:s.sources},format:{columns:['component','selected','included','notice'],rows:coverage},limits:{columns:['check','current','limit','state'],rows:s.device_count_checks}};
   const chosen=tables[value(u,'csv-table')];if(!chosen)throw Error(cv('請選擇有效的CSV表格。','Choose a valid CSV table.'));
   const report={schema:'pawdays-backup-coverage-review',version:1,created_at:new Date().toISOString(),compared_format:format,selected_components:s.selected,source_scope:'Current pet references only; device checks contain counts, not other pets names or records.',binary_check:'Presence, size and declared type only; no file decoding, signatures or same-length byte-content comparison.',record_snapshot_bytes_estimate:s.record_snapshot_bytes,checked_pet_binary_bytes:s.checked_pet_binary_bytes,binary_limit:s.binary_limit,binary_limit_state:s.binary_limit_state,custom_tracking:s.tracking,components:s.sources,format_coverage:coverage,device_count_checks:s.device_count_checks,record_counts:s.record_counts,files,notice:'Inventory report only, not a restorable backup. A checked pet being below a limit does not prove that a whole-device ZIP will fit or restore. Read failures are unknown, never zero. Recordings are not included in the current ZIP.'};
   const limitName=k=>k==='guest_pet_limit'?cv('本機ZIP可還原的毛孩數','Pet count supported by guest ZIP restore'):k==='guest_total_record_limit'?cv('全裝置文字紀錄總數','Device-wide text record count'):cv('單一紀錄類別筆數','Entries in one record category');
   return {note:cv('這是用量／涵蓋範圍報告，不是已驗證可還原的備份。大小只計已選且能確認的原檔；50 MB核對僅限這隻毛孩照片與文件，不代表全裝置一定可備份。每表預覽最多200筆；未能檢查的來源只列摘要，下載包含全部符合的已檢查列。','This is a footprint and coverage report, not a verified restorable backup. Sizes cover selected files that could be measured. The 50 MB comparison covers only this pet’s photos and documents; it cannot prove whole-device backup readiness. Tables preview up to 200 rows; uninspected sources remain in the summary, and files contain all matching checked rows.'),sections:[[cv('元件讀取與用量','Component reads and footprint'),[cv('元件','Component'),cv('筆數','Count'),cv('已知位元組','Known bytes'),cv('未知原檔數','Unknown file count'),cv('狀態','State')],summary.map(r=>[r.component,r.count??cv('未知','Unknown'),r.known_bytes??cv('未知','Unknown'),r.unknown_files??cv('未知','Unknown'),stateText(r.state)])],[cv('已選毛孩的原檔參照','Current-pet file references'),[cv('類型','Type'),cv('序號','Index'),cv('宣告位元組','Declared bytes'),cv('實際位元組','Stored bytes'),cv('儲存方式','Representation'),cv('狀態','State'),...(checked(u,'names')?[cv('原名稱','Original name'),cv('原檔名','Original filename')]:[])],rows.slice(0,200).map(r=>[label(r.kind),r.index,r.declared_bytes??cv('未知','Unknown'),r.actual_bytes??cv('未知','Unknown'),r.storage,stateText(r.state),...(checked(u,'names')?[r.title,r.file_name]:[])])],[cv('原匯出格式比較','Existing export-format comparison'),[cv('元件','Component'),cv('此格式含原資料','Included by this format'),cv('說明','Notice')],coverage.map(r=>[label(r.component),r.included?cv('包含此類資料','This component is carried'):cv('不包含原檔／此類資料','Original files or component excluded'),r.notice])],[cv('整台裝置的筆數限制（不列其他毛孩內容）','Device count limits (other pets’ content excluded)'),[cv('核對','Check'),cv('目前筆數','Count'),cv('上限','Limit'),cv('狀態','State')],s.device_count_checks.map(r=>[limitName(r.check),r.current,r.limit,r.state==='over_limit'?cv('超過筆數上限','Over the count limit'):cv('僅符合這項筆數限制','Within this count limit only')])]],files:{csv:{type:'text/csv;charset=utf-8',text:csv(chosen.columns,chosen.rows.map(r=>chosen.columns.map(k=>r[k])))},json:{type:'application/json',text:JSON.stringify(report,null,2)}}};}
 };
 PawDaysWorkbench.register(group);
})();
