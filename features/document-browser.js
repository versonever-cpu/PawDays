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
