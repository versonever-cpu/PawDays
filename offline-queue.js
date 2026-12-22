/* PawDays 登入帳號離線佇列（PD-20-02 草案）。
   狀態：獨立模組，**尚未接到 app.js / index.html / sw.js**，畫面行為不變。接線前需持有人核准 v30 SQL。
   設計：docs/OFFLINE_QUEUE_V30.md
   - 每個帳號一個 IndexedDB 資料庫（名稱含帳號 UUID），換帳號不會讀到前一個帳號的待同步資料。
   - 每筆操作在加入佇列時就產生 op_id；重送永遠用同一個 op_id，伺服器 pawdays_apply_op 以此去重。
   - 依加入順序送出；網路錯誤就停在原處，資料保留。伺服器回報 conflict 的操作留在佇列等使用者處理，
     同一筆紀錄後面的操作也暫停（避免在衝突之上繼續改），其他紀錄照常送出。
   - 不會自動丟棄資料；只有使用者明確選擇「放棄這筆」或「清除此帳號佇列」才刪除。 */
(function(){
'use strict';
const PREFIX='pawdays-opqueue-v1:';
const TABLES=['diary_entries','health_records','fund_transactions','walk_sessions','health_observations','medication_logs'];
const OPS=['insert','update','delete'];
const UUID=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const MAX_OPS=2000,MAX_BYTES=20000;
const utf8=new TextEncoder();
function checkPayloadSize(value){
 let json;
 try{json=JSON.stringify(value)}catch{throw Error('離線操作內容無法安全序列化')}
 if(typeof json!=='string')throw Error('離線操作內容無法安全序列化');
 if(utf8.encode(json).byteLength>MAX_BYTES)throw Error('單筆離線操作過大');
}

function ownerDb(owner){if(typeof owner!=='string'||!UUID.test(owner))throw Error('離線佇列需要有效的帳號');return PREFIX+owner.toLowerCase()}
function req(r){return new Promise((ok,no)=>{r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error||Error('離線佇列存取失敗'))})}
function done(tx){return new Promise((ok,no)=>{tx.oncomplete=()=>ok();tx.onabort=tx.onerror=()=>no(tx.error||Error('離線佇列交易失敗'))})}
function open(owner){
 const name=ownerDb(owner);
 return new Promise((ok,no)=>{
  let r;try{r=indexedDB.open(name,1)}catch(e){no(Error('此瀏覽器無法使用離線佇列'));return}
  r.onupgradeneeded=()=>{const s=r.result.createObjectStore('ops',{keyPath:'seq',autoIncrement:true});s.createIndex('op_id','op_id',{unique:true})};
  r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error||Error('離線佇列無法開啟'));r.onblocked=()=>no(Error('離線佇列被其他分頁占用'));
 });
}
async function withStore(owner,mode,fn){
 const db=await open(owner);
 try{const tx=db.transaction('ops',mode),out=await fn(tx.objectStore('ops'));await done(tx);return out}finally{db.close()}
}
function newId(){if(globalThis.crypto?.randomUUID)return crypto.randomUUID();throw Error('此瀏覽器無法產生安全的操作 ID')}
function validate(op){
 if(!op||!TABLES.includes(op.table)||!OPS.includes(op.op))throw Error('離線佇列不支援這種操作');
 if(!op.row||typeof op.row!=='object'||Array.isArray(op.row)||typeof op.row.id!=='string'||!UUID.test(op.row.id))throw Error('離線操作必須先有固定的紀錄 ID');
 if(op.op!=='insert'&&(!op.base||op.base.id!==op.row.id))throw Error('修改或刪除必須附上最後看到的紀錄');
 if(Object.hasOwn(op.row,'owner_id'))throw Error('離線操作不可指定帳號欄位');
 checkPayloadSize(op.row);
 if(op.base!==undefined&&op.base!==null){
  if(typeof op.base!=='object'||Array.isArray(op.base))throw Error('修改前紀錄格式錯誤');
  checkPayloadSize(op.base);
 }
}
async function list(owner){return withStore(owner,'readonly',s=>req(s.getAll()))}
async function count(owner){const all=await list(owner);return {pending:all.filter(o=>o.state==='pending').length,conflict:all.filter(o=>o.state==='conflict').length,total:all.length}}
async function enqueue(owner,op){
 ownerDb(owner);
 validate(op);
 const item={op_id:newId(),owner_id:owner.toLowerCase(),table:op.table,op:op.op,row:structuredClone(op.row),base:op.base?structuredClone(op.base):null,state:'pending',attempts:0,created_at:new Date().toISOString(),last_error:null,result:null};
 return withStore(owner,'readwrite',async s=>{
  if((await req(s.count()))>=MAX_OPS)throw Error('離線佇列已滿，請先連線同步或匯出備份');
  await req(s.add(item));return item.op_id;
 });
}
async function update(owner,item){return withStore(owner,'readwrite',s=>req(s.put(item)))}
async function remove(owner,seq){return withStore(owner,'readwrite',s=>req(s.delete(seq)))}
/* send(item) 必須呼叫 pawdays_apply_op(item.op_id, item.table, item.op, item.row, item.base)，
   回傳 {status:'applied'|'conflict',...}；網路或伺服器暫時錯誤請 throw。
   stillOwner() 每筆送出前檢查目前登入帳號仍是 owner，帳號一換立即停止。 */
async function flush(owner,send,stillOwner){
 if(typeof send!=='function'||typeof stillOwner!=='function')throw Error('離線佇列送出設定不完整');
 const out={applied:0,conflicts:0,blocked:0,remaining:0,stopped:null};
 const blocked=new Set();
 for(const item of await list(owner)){
  const key=item.table+':'+item.row.id;
  if(item.state==='conflict'){blocked.add(key);out.conflicts++;continue}
  if(blocked.has(key)){out.blocked++;continue}
  if(!stillOwner()){out.stopped='account_changed';break}
  item.attempts++;
  let result;
  try{result=await send(item)}
  catch(e){item.last_error=String(e?.message||e).slice(0,300);await update(owner,item);out.stopped='network';break}
  if(!stillOwner()){out.stopped='account_changed';break}
  if(result?.status==='applied'){await remove(owner,item.seq);out.applied++}
  else if(result?.status==='conflict'){item.state='conflict';item.result=result;item.last_error=null;await update(owner,item);blocked.add(key);out.conflicts++}
  else{item.last_error='伺服器回應格式不正確';await update(owner,item);out.stopped='bad_response';break}
 }
 out.remaining=(await list(owner)).length;
 return out;
}
async function discard(owner,opId){
 return withStore(owner,'readwrite',async s=>{const key=await req(s.index('op_id').getKey(opId));if(key==null)return false;await req(s.delete(key));return true});
}
async function clearAccount(owner){
 const name=ownerDb(owner);
 return new Promise((ok,no)=>{const r=indexedDB.deleteDatabase(name);r.onsuccess=()=>ok(true);r.onerror=()=>no(r.error);r.onblocked=()=>no(Error('請關閉其他 PawDays 分頁後再清除'))});
}
window.PawDaysOfflineQueue=Object.freeze({enqueue,list,count,flush,discard,clearAccount,TABLES:Object.freeze([...TABLES])});
})();
