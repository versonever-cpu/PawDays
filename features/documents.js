/* PawDays documents (PD-17) local-first draft.
   Bytes stay in this browser's IndexedDB. No network, no public URL, no production Storage upload.
   Family sharing is not connected; household visibility is refused until PD-13. */
(function(){
'use strict';
const INDEX_KEY='pawdays-documents-v1';
const DB_NAME='pawdays-v2-documents';
const MAX_DOCS=40;
const KINDS={vaccine:['疫苗證明','💉'],chip:['晶片登記','🔖'],insurance:['保險單','🛡️'],checkup:['健檢','🩺'],other:['其他','📎']};
const EXT={ 'image/jpeg':'jpg','image/png':'png','image/webp':'webp','application/pdf':'pdf','text/plain':'txt' };
const LIMITS={ 'image/jpeg':5*1024*1024,'image/png':5*1024*1024,'image/webp':5*1024*1024,'application/pdf':8*1024*1024,'text/plain':512*1024 };
const META_KEYS=['id','pet_id','category','title','note','document_on','original_name','mime_type','ext','size_bytes','page_count','visibility','created_at','updated_at','storage','object_path'];
let ctx=null,filter='all',indexError='',previewUrl='',installed=false;

function backupNameOk(name){
 return /^documents\/[a-zA-Z0-9_-]{1,128}\.(pdf|jpg|png|webp|txt)$/.test(name);
}
function backupFileCap(name){
 if(!backupNameOk(name))return 0;
 if(name.endsWith('.txt'))return LIMITS['text/plain'];
 if(name.endsWith('.pdf'))return LIMITS['application/pdf'];
 return 5*1024*1024;
}
function acceptsBackupVersion(version){return version===5}
function draftObjectPath(ownerId,petId,id,ext){
 if(!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(ownerId||''))throw Error('雲端草案需要帳號編號');
 if(!/^[A-Za-z0-9_-]{1,128}$/.test(petId||'')||!/^[A-Za-z0-9_-]{1,128}$/.test(id||''))throw Error('草案路徑不正確');
 if(!Object.values(EXT).includes(ext))throw Error('草案副檔名不正確');
 return 'draft:'+ownerId+'/documents/'+petId+'/'+id+'.'+ext;
}
function accessDecision(doc,actor){
 if(!doc||typeof doc!=='object')return {allow:false,reason:'找不到這份文件'};
 if(doc.visibility!=='owner')return {allow:false,reason:'家庭共享尚未接通，僅擁有者可看（PD-13）'};
 if(!actor||actor.ownerKey!==doc.owner_key)return {allow:false,reason:'不是這份文件的擁有者'};
 if(typeof doc.object_path!=='string'||/https?:|\/\//i.test(doc.object_path))return {allow:false,reason:'拒絕公開或可猜連結'};
 if(actor.petId&&doc.pet_id!==actor.petId)return {allow:false,reason:'不是目前毛孩的文件'};
 const local=doc.storage==='local'&&doc.object_path==='local:'+doc.id;
 const draft=doc.storage==='storage-draft'&&actor.ownerKey!=='guest'&&doc.object_path===safeDraft(actor.ownerKey,doc);
 if(!local&&!draft)return {allow:false,reason:'拒絕公開或可猜連結'};
 return {allow:true,reason:'擁有者'};
}
function safeDraft(ownerKey,doc){
 try{return draftObjectPath(ownerKey,doc.pet_id,doc.id,doc.ext)}catch{return ''}
}
function install(next){
 ctx=next;
 if(installed)return;
 installed=true;
 document.addEventListener('change',event=>{
  const target=event.target;
  if(!target?.matches?.('[data-doc-filter]')||!ctx)return;
  filter=Object.hasOwn(KINDS,target.value)?target.value:'all';
  ctx.render();
 });
}
function ownerKey(){
 if(!ctx)throw Error('文件功能尚未載入');
 if(ctx.meta.mode==='cloud'){
  const id=ctx.meta.user?.id;
  if(!id)throw Error('沒有雲端帳號');
  return id;
 }
 return 'guest';
}
function readStore(){
 const raw=localStorage.getItem(INDEX_KEY);
 if(!raw)return {version:1,owners:{}};
 let parsed;
 try{parsed=JSON.parse(raw)}catch{throw Error('本機文件索引無法讀取')}
 if(!parsed||parsed.version!==1||!parsed.owners||typeof parsed.owners!=='object'||Array.isArray(parsed.owners))throw Error('本機文件索引無法讀取');
 return parsed;
}
function loadStore(){
 try{indexError='';return readStore()}
 catch(error){indexError=error.message||'本機文件索引無法讀取；為避免覆蓋，已停止文件新增與修改';return {version:1,owners:{}}}
}
function saveIndex(index){
 if(indexError)throw Error(indexError);
 const text=JSON.stringify(index);
 if(text.length>1500000)throw Error('文件索引過大，未保存');
 try{localStorage.setItem(INDEX_KEY,text)}catch{throw Error('本機儲存空間不足，這次文件修改未保存')}
}
function hasLocalRows(){
 try{return (readStore().owners.guest||[]).length>0}catch{return true}
}
function assertWritable(){
 if(!ctx)throw Error('文件功能尚未載入');
 if(indexError)throw Error(indexError);
 if(ctx.meta.mode==='guest'&&ctx.meta.guestError)throw Error(ctx.meta.guestError);
 if(ctx.meta.mode==='cloud'&&!ctx.meta.user?.id)throw Error('雲端帳號尚未就緒，文件未寫入');
}
function pets(){return (ctx.meta.state?.pets||[]).filter(pet=>pet&&typeof pet.id==='string')}
function currentPet(){return ctx.currentPet?.()||null}
function accountToken(){return JSON.stringify([ctx.meta.mode,ctx.meta.user?.id||null])}
function db(){
 return new Promise((resolve,reject)=>{
  if(!('indexedDB' in window))return reject(Error('這台裝置沒有可用的本機文件庫'));
  const req=indexedDB.open(DB_NAME,1);
  req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains('files'))req.result.createObjectStore('files')};
  req.onsuccess=()=>resolve(req.result);
  req.onerror=()=>reject(req.error||Error('無法開啟本機文件庫'));
 });
}
async function idbPut(id,record){
 const database=await db();
 return new Promise((resolve,reject)=>{
  const tx=database.transaction('files','readwrite');
  tx.objectStore('files').put(record,id);
  tx.oncomplete=()=>{database.close();resolve()};
  tx.onabort=()=>{const error=tx.error;database.close();reject(error||Error('文件未能寫入這台裝置'))};
  tx.onerror=()=>{};
 });
}
async function idbDelete(id){
 const database=await db();
 return new Promise((resolve,reject)=>{
  const tx=database.transaction('files','readwrite');
  tx.objectStore('files').delete(id);
  tx.oncomplete=()=>{database.close();resolve()};
  tx.onabort=()=>{const error=tx.error;database.close();reject(error||Error('文件刪除未完成'))};
  tx.onerror=()=>{};
 });
}
async function idbGet(id,key){
 const database=await db();
 return new Promise((resolve,reject)=>{
  const query=database.transaction('files','readonly').objectStore('files').get(id);
  query.onsuccess=()=>{
   const row=query.result;database.close();
   if(!row||row.version!==1||row.owner_key!==key||!row.bytes)return resolve(null);
   const bytes=row.bytes instanceof Uint8Array?new Uint8Array(row.bytes):new Uint8Array(row.bytes);
   resolve({mime_type:row.mime_type,bytes});
  };
  query.onerror=()=>{const error=query.error;database.close();reject(error||Error('無法讀取本機文件'))};
 });
}
function pdfPageCount(bytes){
 const text=new TextDecoder('latin1').decode(bytes);
 const found=text.match(/\/Type\s*\/Page(?!s)/g);
 return Math.max(1,Math.min(found?.length||1,200));
}
function detect(bytes,ext){
 if(!(bytes instanceof Uint8Array)||bytes.length<1)throw Error('請選擇文件');
 const png=bytes.length>=8&&[137,80,78,71,13,10,26,10].every((v,i)=>bytes[i]===v);
 const jpg=bytes.length>=3&&bytes[0]===255&&bytes[1]===216&&bytes[2]===255;
 const webp=bytes.length>=12&&String.fromCharCode(...bytes.subarray(0,4))==='RIFF'&&String.fromCharCode(...bytes.subarray(8,12))==='WEBP';
 const pdf=bytes.length>=5&&String.fromCharCode(...bytes.subarray(0,5))==='%PDF-';
 let mime='';
 if(png)mime='image/png';
 else if(jpg)mime='image/jpeg';
 else if(webp)mime='image/webp';
 else if(pdf)mime='application/pdf';
 else if(ext==='txt'){
  if(bytes.length>LIMITS['text/plain'])throw Error('純文字超過 512 KB 上限');
  if(bytes.includes(0))throw Error('純文字含有無法預覽的內容');
  try{new TextDecoder('utf-8',{fatal:true}).decode(bytes)}catch{throw Error('純文字須為 UTF-8')}
  mime='text/plain';
 }else throw Error('檔案內容與格式不符。目前接受 PDF、JPG、PNG、WebP 與 UTF-8 純文字；Word 或 Excel 請先另存 PDF');
 if(EXT[mime]!==ext)throw Error('副檔名與檔案內容不符');
 if(bytes.length>LIMITS[mime])throw Error(mime==='application/pdf'?'PDF 超過 8 MB 上限':mime==='text/plain'?'純文字超過 512 KB 上限':'圖片超過 5 MB 上限');
 return {mime,ext,page_count:mime==='application/pdf'?pdfPageCount(bytes):1,size:bytes.length};
}
function extFromName(name){
 const match=/\.([A-Za-z0-9]{1,5})$/.exec(String(name||''));
 const ext=(match?.[1]||'').toLowerCase();
 return ext==='jpeg'?'jpg':ext;
}
function releasePreview(){
 if(previewUrl){URL.revokeObjectURL(previewUrl);previewUrl=''}
}
function holdPreview(url){
 releasePreview();previewUrl=url;
 setTimeout(()=>{if(previewUrl===url)releasePreview()},120000);
 return url;
}
function normDate(value){
 const date=String(value||'').trim();
 if(!date)return null;
 if(!ctx.validDate(date)||date<'1990-01-01'||date>'2100-12-31')throw Error('文件日期請填 1990 到 2100 之間的有效日期，或留空');
 return date;
}
function normText(value,max,label,required){
 const text=String(value||'').trim();
 if(required&&!text)throw Error('請填寫'+label);
 if(text.length>max)throw Error(label+'請在 '+max+' 字以內');
 return text;
}
function ownerRows(){
 const key=ownerKey();
 return (loadStore().owners[key]||[]).filter(row=>row&&row.owner_key===key);
}
function visibleRows(){
 const pet=currentPet();
 if(!pet)return [];
 return ownerRows().filter(row=>accessDecision(row,{ownerKey:ownerKey(),petId:pet.id}).allow)
  .filter(row=>filter==='all'||row.category===filter)
  .sort((a,b)=>String(b.document_on||b.created_at).localeCompare(String(a.document_on||a.created_at))||String(a.id).localeCompare(String(b.id)));
}
function mustGet(id){
 const key=ownerKey();
 const row=ownerRows().find(item=>item.id===id);
 const decision=accessDecision(row,{ownerKey:key});
 if(!decision.allow)throw Error(decision.reason);
 if(!pets().some(pet=>pet.id===row.pet_id))throw Error('文件所屬毛孩不存在');
 return row;
}
function storageFields(id,petId,ext){
 const key=ownerKey();
 if(key==='guest')return {storage:'local',object_path:'local:'+id,owner_key:'guest'};
 return {storage:'storage-draft',object_path:draftObjectPath(key,petId,id,ext),owner_key:key};
}
function privacyNote(){
 const cloud=ctx.meta.mode==='cloud';
 return '<div class="card-note">'+(cloud
  ?'雲端 Storage 只寫了草案，尚未套用到正式 Supabase，也不會建立公開或限時連結。檔案仍只在這台裝置。家庭共享（PD-13）接通前，只有目前登入的擁有者看得到。'
  :'文件存在這台裝置，只有本機持有者看得到，沒有公開連結。清除瀏覽器資料會一併刪除。家庭共享（PD-13）接通後，才會依同一隻毛孩的成員角色開放。')+'</div>';
}
function renderScreen(tab){
 if(tab!=='documents'||!ctx)return '';
 try{return screenHtml()}catch(error){return '<div class="card-note">'+ctx.esc(error.message||'文件頁無法顯示')+'</div>'}
}
function screenHtml(){
 const pet=currentPet();
 const rows=pet?visibleRows():[];
 const all=pet?ownerRows().filter(row=>accessDecision(row,{ownerKey:ownerKey(),petId:pet.id}).allow):[];
 return '<div data-documents-root><style>[data-documents-root] .button{min-height:44px}[data-documents-root] .entry{flex-wrap:wrap;align-items:flex-start}[data-documents-root] .entry-text{flex:1 1 calc(100% - 64px)}[data-documents-root] .entry .two-buttons{flex:1 1 100%;margin-top:8px}</style><div class="heading"><div><h2>文件</h2><p>'+ctx.esc(pet?pet.name+' 的證明、保單與健檢文件':'先建立毛孩，再保存文件')+'</p></div></div>'+
  '<button type="button" class="button outline wide" data-tab="health">← 回到健康</button>'+
  privacyNote()+
  (indexError?'<div class="card-note">'+ctx.esc(indexError)+'</div>':'')+
  '<p class="caption">純文字 JSON 不含文件原檔。有文件時，完整 ZIP 會升為第 5 版並一併打包；仍只能還原到空白的本機試用。</p>'+
  (pet?'<button type="button" class="button wide" data-action="addDocument">＋ 上傳文件</button><button type="button" class="button outline wide" data-action="pets">切換毛孩</button>':'<button type="button" class="button wide" data-action="addPet">＋ 建立毛孩</button>')+
  (all.length?'<label class="field" for="doc-filter">分類</label><select class="input" id="doc-filter" data-doc-filter>'+
    '<option value="all"'+(filter==='all'?' selected':'')+'>全部分類</option>'+
    Object.entries(KINDS).map(([key,label])=>'<option value="'+key+'"'+(filter===key?' selected':'')+'>'+label[0]+'</option>').join('')+
   '</select>':'')+
  (rows.length?rows.map(row=>'<div class="entry" data-doc-id="'+ctx.esc(row.id)+'"><div class="entry-emoji">'+(KINDS[row.category]?.[1]||'📎')+'</div><div class="entry-text"><strong>'+ctx.esc(row.title)+'</strong><small>'+ctx.esc((KINDS[row.category]?.[0]||'其他')+' · '+(row.document_on||'未填日期')+(row.page_count>1?' · '+row.page_count+' 頁':'')+(row.note?' · '+row.note:''))+'</small><small>'+ctx.esc(row.storage==='storage-draft'?'雲端草案，尚未上傳':'僅這台裝置')+'</small></div><div class="two-buttons"><button type="button" class="button" data-action="documentPreview" data-id="'+ctx.esc(row.id)+'">預覽</button><button type="button" class="button outline" data-action="documentEdit" data-id="'+ctx.esc(row.id)+'">編輯</button></div><div class="two-buttons"><button type="button" class="button outline" data-action="documentDownload" data-id="'+ctx.esc(row.id)+'">下載</button><button type="button" class="button outline" data-action="documentDelete" data-id="'+ctx.esc(row.id)+'">刪除</button></div></div>').join('')
   :(pet&&!indexError?'<div class="card-note">'+(filter==='all'?'還沒有文件。可上傳疫苗證明、晶片登記、保險單、健檢或其他文件。':'這個分類還沒有文件。')+'</div>':''))+
  '</div>';
}
function afterRender(){
 if(!ctx||ctx.meta.tab!=='health'||document.querySelector('#screen [data-tab=documents]'))return;
 const heading=document.querySelector('#screen .heading');
 if(!heading)return;
 heading.insertAdjacentHTML('afterend','<button type="button" class="button outline wide" data-tab="documents">📄 文件</button>');
}
function ownsForm(type){return type==='documentUpload'||type==='documentEdit'}
function ownsAction(action){return ['addDocument','documentPreview','documentEdit','documentDownload','documentDelete','documentPage'].includes(action)}
function categoryOptions(selected){
 return Object.entries(KINDS).map(([key,label])=>'<option value="'+key+'"'+(key===selected?' selected':'')+'>'+label[0]+'</option>').join('');
}
function petOptions(selected){
 return pets().map(pet=>'<option value="'+ctx.esc(pet.id)+'"'+(pet.id===selected?' selected':'')+'>'+ctx.esc(pet.name)+'</option>').join('');
}
function openUpload(){
 assertWritable();
 const pet=currentPet();
 if(!pet)throw Error('請先建立毛孩');
 if(ownerRows().length>=MAX_DOCS)throw Error('這台裝置最多先保存 '+MAX_DOCS+' 份文件');
 ctx.modal('上傳文件',
  '<p class="caption">'+ctx.esc(pet.name)+'。PDF、JPG、PNG、WebP 或 UTF-8 純文字。圖片 5 MB、PDF 8 MB、純文字 512 KB。</p>'+
  '<form data-form="documentUpload"><input type="hidden" name="scope" value="'+ctx.esc(accountToken())+'"><input type="hidden" name="pet_id" value="'+ctx.esc(pet.id)+'">'+
  '<label class="field" for="doc-file">選擇檔案</label><input class="input" id="doc-file" name="file" type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,.txt,application/pdf,image/jpeg,image/png,image/webp,text/plain" required>'+
  '<label class="field" for="doc-category">文件類型</label><select class="input" id="doc-category" name="category" required>'+categoryOptions('other')+'</select>'+
  '<label class="field" for="doc-title">名稱</label><input class="input" id="doc-title" name="title" maxlength="80" required placeholder="例如：2026 狂犬病證明">'+
  '<label class="field" for="doc-document_on">文件日期（可留空）</label><input class="input" id="doc-document_on" name="document_on" type="date" value="'+ctx.esc(ctx.localDate())+'">'+
  '<label class="field" for="doc-note">備註（可留空）</label><textarea class="input" id="doc-note" name="note" maxlength="500" placeholder="診所、保單號碼或你自己看得懂的註記"></textarea>'+
  '<button class="button wide" type="submit">保存文件</button>'+
  '<p class="smallprint">這不是醫療診斷。檔案只存在這台裝置，不會變成公開連結。</p></form>');
}
function openEdit(row){
 assertWritable();
 ctx.modal('編輯文件','<form data-form="documentEdit"><input type="hidden" name="scope" value="'+ctx.esc(accountToken())+'"><input type="hidden" name="id" value="'+ctx.esc(row.id)+'">'+
  '<p class="caption">'+ctx.esc(row.original_name||row.title)+' · 更換檔案本體請刪除後重新上傳。</p>'+
  '<label class="field" for="doc-category">文件類型</label><select class="input" id="doc-category" name="category">'+categoryOptions(row.category)+'</select>'+
  '<label class="field" for="doc-title">名稱</label><input class="input" id="doc-title" name="title" maxlength="80" required value="'+ctx.esc(row.title)+'">'+
  '<label class="field" for="doc-document_on">文件日期（可留空）</label><input class="input" id="doc-document_on" name="document_on" type="date" value="'+ctx.esc(row.document_on||'')+'">'+
  '<label class="field" for="doc-note">備註</label><textarea class="input" id="doc-note" name="note" maxlength="500">'+ctx.esc(row.note||'')+'</textarea>'+
  '<label class="field" for="doc-pet_id">所屬毛孩</label><select class="input" id="doc-pet_id" name="pet_id">'+petOptions(row.pet_id)+'</select>'+
  '<button class="button wide" type="submit">保存修改</button></form>');
}
async function readChosen(file){
 if(!file||typeof file.arrayBuffer!=='function')throw Error('請選擇文件');
 if(file.size<1)throw Error('檔案是空的');
 if(file.size>8*1024*1024)throw Error('檔案超過 8 MB 上限，未儲存');
 const ext=extFromName(file.name);
 if(!Object.values(EXT).includes(ext))throw Error('目前接受 PDF、JPG、PNG、WebP 與 UTF-8 純文字。其他格式請先另存 PDF');
 const bytes=new Uint8Array(await file.arrayBuffer());
 const detected=detect(bytes,ext);
 return {bytes,detected,original_name:String(file.name||'').replace(/[\\/:*?"<>|\u0000-\u001f]/g,'').slice(0,120)};
}
async function handleSubmit(form){
 assertWritable();
 const data=new FormData(form);
 if(String(data.get('scope')||'')!==accountToken())throw Error('帳號已切換，請重新開啟文件');
 if(form.dataset.form==='documentUpload'){
  const petId=String(data.get('pet_id')||'');
  if(!currentPet()||currentPet().id!==petId||!pets().some(pet=>pet.id===petId))throw Error('毛孩已切換，請重新上傳');
  if(ownerRows().length>=MAX_DOCS)throw Error('這台裝置最多先保存 '+MAX_DOCS+' 份文件');
  const file=form.querySelector('[name=file]')?.files?.[0];
  const chosen=await readChosen(file);
  const title=normText(data.get('title'),80,'名稱',true);
  const note=normText(data.get('note'),500,'備註',false);
  const date=normDate(data.get('document_on'));
  const category=String(data.get('category')||'');
  if(!Object.hasOwn(KINDS,category))throw Error('請選擇文件類型');
  const id=ctx.uuid();
  const now=new Date().toISOString();
  const place=storageFields(id,petId,chosen.detected.ext);
  const row={id,pet_id:petId,category,title,note,document_on:date,original_name:chosen.original_name,mime_type:chosen.detected.mime,ext:chosen.detected.ext,size_bytes:chosen.detected.size,page_count:chosen.detected.page_count,visibility:'owner',created_at:now,updated_at:now,...place};
  if(!accessDecision(row,{ownerKey:ownerKey(),petId}).allow)throw Error('文件權限不正確，未保存');
  await idbPut(id,{version:1,owner_key:place.owner_key,mime_type:row.mime_type,bytes:chosen.bytes});
  try{
   const index=readStore();
   const key=ownerKey();
   index.owners[key]=index.owners[key]||[];
   if(index.owners[key].some(item=>item.id===id))throw Error('文件編號重複');
   index.owners[key].push(row);
   saveIndex(index);
  }catch(error){await idbDelete(id);throw error}
  ctx.close();ctx.render();ctx.toast('文件已保存');
  return;
 }
 const id=String(data.get('id')||'');
 const existing=mustGet(id);
 const petId=String(data.get('pet_id')||'');
 if(!pets().some(pet=>pet.id===petId))throw Error('請選擇這台裝置上的毛孩');
 const title=normText(data.get('title'),80,'名稱',true);
 const note=normText(data.get('note'),500,'備註',false);
 const date=normDate(data.get('document_on'));
 const category=String(data.get('category')||'');
 if(!Object.hasOwn(KINDS,category))throw Error('請選擇文件類型');
 const place=storageFields(existing.id,petId,existing.ext);
 const next={...existing,pet_id:petId,category,title,note,document_on:date,updated_at:new Date().toISOString(),visibility:'owner',...place};
 if(!accessDecision(next,{ownerKey:ownerKey()}).allow)throw Error('文件權限不正確，未保存');
 const index=readStore();
 const key=ownerKey();
 index.owners[key]=(index.owners[key]||[]).map(item=>item.id===id?next:item);
 saveIndex(index);
 const moved=currentPet()?.id!==petId;
 ctx.close();ctx.render();ctx.toast(moved?'已改掛到另一隻毛孩，請切換後查看':'文件資料已更新');
}
async function showPreview(row,page){
 const stored=await idbGet(row.id,ownerKey());
 if(!stored)throw Error('文件檔案不在這台裝置');
 const detected=detect(stored.bytes,row.ext);
 if(detected.mime!==row.mime_type)throw Error('文件內容與紀錄不符');
 const url=holdPreview(URL.createObjectURL(new Blob([stored.bytes],{type:row.mime_type})));
 const current=Math.min(Math.max(1,page||1),row.page_count||1);
 let body;
 if(row.mime_type==='application/pdf'){
  body='<object data-doc-preview data-doc-id="'+ctx.esc(row.id)+'" data-doc-url="'+ctx.esc(url)+'" data="'+ctx.esc(url)+'#page='+current+'" type="application/pdf" style="width:100%;height:46dvh;border:1px solid var(--line);border-radius:12px;background:#fff" aria-label="'+ctx.esc(row.title)+'">此瀏覽器無法內嵌 PDF，請按下載以原檔開啟。</object>'+
   '<p class="caption" data-doc-page-label>第 '+current+' / '+row.page_count+' 頁</p>'+
   (row.page_count>1?'<div class="two-buttons"><button type="button" class="button outline" data-action="documentPage" data-id="'+ctx.esc(row.id)+'" data-slot="'+(current-1)+'"'+(current<=1?' disabled':'')+'>上一頁</button><button type="button" class="button outline" data-action="documentPage" data-id="'+ctx.esc(row.id)+'" data-slot="'+(current+1)+'"'+(current>=row.page_count?' disabled':'')+'>下一頁</button></div>':'')+
   '<p class="smallprint">多頁預覽使用瀏覽器內建的 PDF 檢視。若畫面是空白，請下載原檔；這不代表檔案遺失。</p>';
 }else if(row.mime_type==='text/plain'){
  const text=new TextDecoder('utf-8',{fatal:true}).decode(stored.bytes);
  const shown=text.length>20000?text.slice(0,20000):text;
  body='<pre class="card-note" data-doc-preview data-doc-id="'+ctx.esc(row.id)+'" style="white-space:pre-wrap;word-break:break-word;max-height:46dvh;overflow:auto">'+ctx.esc(shown)+'</pre>'+(text.length>20000?'<p class="caption">預覽只顯示前段，下載的是完整檔案。</p>':'');
 }else{
  body='<img data-doc-preview data-doc-id="'+ctx.esc(row.id)+'" alt="'+ctx.esc(row.title)+'" src="'+ctx.esc(url)+'" style="width:100%;max-height:46dvh;object-fit:contain;border-radius:12px">';
 }
 ctx.modal('預覽文件',body+'<p class="smallprint">'+ctx.esc((KINDS[row.category]?.[0]||'')+' · '+(row.document_on||'未填日期')+(row.note?' · '+row.note:''))+'</p><button type="button" class="button wide" data-action="documentDownload" data-id="'+ctx.esc(row.id)+'">下載原檔</button>');
}
function downloadName(row){
 const base=String(row.title||'文件').replace(/[\\/:*?"<>|\u0000-\u001f]/g,'').trim().slice(0,40)||'文件';
 return base+'.'+row.ext;
}
async function openDownload(row){
 const stored=await idbGet(row.id,ownerKey());
 if(!stored)throw Error('文件檔案不在這台裝置');
 const url=holdPreview(URL.createObjectURL(new Blob([stored.bytes],{type:row.mime_type})));
 const filename=downloadName(row);
 ctx.modal('儲存文件','<div class="card-note">請再點一次下方按鈕，把原檔存到手機。這個連結只在這台裝置暫時有效，不是公開網址。</div><a class="button wide doc-save-link" href="'+ctx.esc(url)+'" download="'+ctx.esc(filename)+'">⬇️ 儲存「'+ctx.esc(row.title)+'」</a>');
}
async function handleAction(action,id,slot){
 if(action==='addDocument')return openUpload();
 if(action==='documentEdit')return openEdit(mustGet(id));
 if(action==='documentPreview')return showPreview(mustGet(id),1);
 if(action==='documentDownload')return openDownload(mustGet(id));
 if(action==='documentPage'){
  const row=mustGet(id);
  const page=Number(slot);
  if(!Number.isInteger(page)||page<1||page>row.page_count)return;
  return showPreview(row,page);
 }
 if(action==='documentDelete'){
  const row=mustGet(id);
  const button=document.querySelector('[data-action=documentDelete][data-id="'+CSS.escape(id)+'"]');
  if(button&&button.dataset.confirm!=='1'){button.dataset.confirm='1';button.textContent='再按一次刪除';return}
  assertWritable();
  await idbDelete(row.id);
  const index=readStore();
  const key=ownerKey();
  index.owners[key]=(index.owners[key]||[]).filter(item=>item.id!==row.id);
  saveIndex(index);
  if(ctx.meta.modal)ctx.close();
  ctx.render();ctx.toast('已刪除文件');
 }
}
function validateMeta(row,petIds){
 if(!row||typeof row!=='object'||Array.isArray(row))throw Error('文件格式不正確');
 if(Object.keys(row).some(key=>!META_KEYS.includes(key))||Object.hasOwn(row,'owner_id')||Object.hasOwn(row,'owner_key'))throw Error('文件含不支援的欄位');
 if(typeof row.id!=='string'||!/^[A-Za-z0-9_-]{1,128}$/.test(row.id))throw Error('文件編號不正確');
 if(!petIds.has(row.pet_id))throw Error('文件找不到所屬毛孩');
 if(!Object.hasOwn(KINDS,row.category))throw Error('文件類型不正確');
 if(typeof row.title!=='string'||!row.title.trim()||row.title.length>80)throw Error('文件名稱不正確');
 if(typeof row.note!=='string'||row.note.length>500)throw Error('文件備註不正確');
 if(row.document_on!=null&&(typeof row.document_on!=='string'||!ctx.validDate(row.document_on)))throw Error('文件日期不正確');
 if(typeof row.original_name!=='string'||row.original_name.length>120)throw Error('原始檔名不正確');
 if(!Object.hasOwn(EXT,row.mime_type)||row.ext!==EXT[row.mime_type])throw Error('文件格式不正確');
 if(!Number.isSafeInteger(row.size_bytes)||row.size_bytes<1||row.size_bytes>LIMITS[row.mime_type])throw Error('文件大小不正確');
 if(!Number.isInteger(row.page_count)||row.page_count<1||row.page_count>200)throw Error('文件頁數不正確');
 if(row.visibility!=='owner'||row.storage!=='local'||row.object_path!=='local:'+row.id)throw Error('本機文件權限或路徑不正確');
 if(typeof row.created_at!=='string'||typeof row.updated_at!=='string'||row.created_at.length>40||row.updated_at.length>40||/https?:|\/\//i.test(row.object_path+row.original_name))throw Error('文件時間或路徑不正確');
}
function inspectBackup(manifest,files,data){
 const names=[...files.keys()].filter(name=>name.startsWith('documents/'));
 if(!manifest||manifest.version!==5){
  if(manifest?.documents!=null||names.length)throw Error('備份含此版本不支援的文件');
  return [];
 }
 if(!Array.isArray(manifest.documents))throw Error('文件備份格式不正確');
 if(manifest.documents.length!==names.length||manifest.documents.length>MAX_DOCS)throw Error('文件清單與檔案數量不符');
 const petIds=new Set((data?.pets||[]).map(pet=>pet.id));
 const used=new Set(),out=[];
 for(const row of manifest.documents){
  validateMeta(row,petIds);
  if(used.has(row.id))throw Error('文件編號重複');
  used.add(row.id);
  const filename='documents/'+row.id+'.'+row.ext;
  if(!backupNameOk(filename)||!files.has(filename))throw Error('ZIP 中缺少預期的文件');
  const bytes=new Uint8Array(files.get(filename));
  if(bytes.length!==row.size_bytes)throw Error('文件大小與紀錄不符');
  const detected=detect(bytes,row.ext);
  if(detected.mime!==row.mime_type||detected.page_count!==row.page_count)throw Error('文件內容與紀錄不符');
  out.push({row:{...row,owner_key:'guest'},bytes});
 }
 return out;
}
async function appendBackup(spec){
 const key=spec.sourceMode==='cloud'?spec.ownerId:'guest';
 if(spec.sourceMode==='cloud'&&!key)throw Error('沒有雲端帳號，已停止備份');
 const rows=(readStore().owners[key]||[]).map(row=>({...row}));
 const petIds=new Set(spec.snapshot.pets.map(pet=>pet.id));
 if(rows.some(row=>!petIds.has(row.pet_id)))throw Error('有文件找不到所屬毛孩，備份未完成');
 if(!rows.length)return {count:0,total:spec.total,manifest:{}};
 if(rows.length>MAX_DOCS)throw Error('文件數量超過單次備份上限');
 let total=spec.total;
 const documents=[];
 for(const row of rows){
  if(!spec.stillOriginal())throw Error('登入帳號或模式已改變，請重新開始備份');
  const stored=await idbGet(row.id,key);
  if(!spec.stillOriginal())throw Error('備份文件讀取期間帳號已切換，已停止備份');
  if(!stored)throw Error('有文件檔案遺失，備份未完成；可先匯出純文字 JSON');
  const detected=detect(stored.bytes,row.ext);
  if(detected.mime!==row.mime_type||detected.size!==row.size_bytes||detected.page_count!==row.page_count)throw Error('文件內容與紀錄不符，備份未完成');
  total+=detected.size;
  if(total>spec.limit)throw Error('照片與文件總量超過單次 50 MB 上限，請先使用純文字 JSON 匯出');
  const filename='documents/'+row.id+'.'+row.ext;
  if(!backupNameOk(filename))throw Error('文件路徑無法備份');
  if(spec.sourceMode==='guest'&&(row.storage!=='local'||row.object_path!=='local:'+row.id||row.visibility!=='owner'))throw Error('本機文件權限不正確，備份未完成');
  if(/https?:|\/\//i.test(row.object_path||''))throw Error('文件路徑不可為公開連結，備份未完成');
  spec.entries.push({name:filename,data:stored.bytes});
  const copy={id:row.id,pet_id:row.pet_id,category:row.category,title:row.title,note:row.note||'',document_on:row.document_on||null,original_name:row.original_name||'',mime_type:row.mime_type,ext:row.ext,size_bytes:row.size_bytes,page_count:row.page_count,visibility:'owner',created_at:row.created_at,updated_at:row.updated_at,storage:spec.sourceMode==='guest'?'local':'storage-draft',object_path:spec.sourceMode==='guest'?'local:'+row.id:row.object_path};
  documents.push(copy);
 }
 if(spec.entries.length+1>501)throw Error('單次備份檔案數量過多');
 return {count:documents.length,total,manifest:{documents}};
}
async function commitRestore(items){
 if(!ctx||ctx.meta.mode!=='guest'||ctx.meta.user)throw Error('文件只能還原到本機試用');
 if(indexError)throw Error(indexError);
 if(hasLocalRows())throw Error('本機已有文件，拒絕覆蓋');
 if(!items?.length)return;
 for(const item of items)await idbPut(item.row.id,{version:1,owner_key:'guest',mime_type:item.row.mime_type,bytes:item.bytes});
 try{
  const index=readStore();
  index.owners.guest=items.map(item=>item.row);
  saveIndex(index);
 }catch(error){
  for(const item of items){try{await idbDelete(item.row.id)}catch{throw Error('還原中斷且文件清理失敗，請勿繼續操作，先保留 ZIP 備份')}}
  throw error;
 }
}
async function rollbackRestore(items){
 for(const item of items||[])await idbDelete(item.row.id);
 const index=readStore();
 const ids=new Set((items||[]).map(item=>item.row.id));
 index.owners.guest=(index.owners.guest||[]).filter(row=>!ids.has(row.id));
 saveIndex(index);
}

window.PawDaysDocuments=Object.freeze({
 install,renderScreen,afterRender,ownsForm,ownsAction,handleSubmit,handleAction,
 appendBackup,acceptsBackupVersion,inspectBackup,commitRestore,rollbackRestore,hasLocalRows,
 backupNameOk,backupFileCap,accessDecision,draftObjectPath
});
})();
