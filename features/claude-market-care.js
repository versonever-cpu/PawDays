/* Claude market-care round (2026-11-09), from the competitor/community plan (docs/CLAUDE_COMPETITOR_COMMUNITY_20261109.md).
   Owner-authorized: v35 cloud documents and v41 document expiry are applied in production; Google identity linking.
   Hooked by wrapping render/handleAction/handleSubmit, so no existing app.js line changes. Informational only:
   nothing here judges health, suggests doses or blocks a dose; reminders are what the owner entered.
   The browser copy is the generated block at the end of app.js (node scripts/sync_claude_market_care.cjs). */
const MC_BUCKET='pawdays-documents',MC_SOON_DAYS=30;
const mcState={docs:new Map(),loading:new Set(),failed:new Set()};
function mcScope(){return JSON.stringify([meta.mode,meta.user?.id||null])}
function mcReport(e){try{insightReport(e)}catch{}}
/* Bind private async work to the account, pet and user-opened view that started it. */
function mcOrigin(pet=currentPet()){mcPrunePrivateScope();return {scope:mcScope(),epoch:mcState.epoch,owner:meta.user?.id||null,pet:pet?.id||null,view:meta.customViewSeq||0,tab:meta.tab}}
function mcSameIdentity(o){return !!o&&meta.mode==='cloud'&&mcScope()===o.scope&&mcState.epoch===o.epoch&&(currentPet()?.id||null)===o.pet}
function mcSameView(o){return mcSameIdentity(o)&&(meta.customViewSeq||0)===o.view&&meta.tab===o.tab}
function mcFormStamp(form){return JSON.stringify([...form.querySelectorAll('input,select,textarea')].map(n=>[n.name,n.type==='file'?[...n.files].map(f=>[f.name,f.size,f.lastModified]):n.type==='checkbox'||n.type==='radio'?n.checked:n.value]))}
function mcFormAlive(o,form){return mcSameView(o)&&form.isConnected&&document.querySelector('.modal')?.contains(form)&&mcFormStamp(form)===o.stamp&&(!o.file||form.querySelector('[name=doc_file]')?.files?.[0]===o.file)}
function mcAssertForm(o,form){if(!mcFormAlive(o,form))throw Error(uiCopy('帳號、毛孩、畫面或輸入已變更，請重新開啟文件表單。','The account, pet, view or inputs changed. Reopen the document form.'))}
function mcPrunePrivateScope(){const scope=mcScope();if(mcState.scope!==scope){mcState.docs.clear();mcState.loading.clear();mcState.failed.clear();mcState.scope=scope;mcState.epoch=(mcState.epoch||0)+1}}
function mcRemoved(result){return !result?.error&&Array.isArray(result?.data)&&result.data.length>0}
function mcDocumentModal(title,html){const result=modal(title,html),sheet=document.querySelector('.modal');if(sheet)sheet._mcDocumentOrigin=mcOrigin();return result}
function mcDoseFingerprint(t){return JSON.stringify([t.m.id,t.date,t.slot,t.log.id,t.log.status,t.log.owner_id??null,t.log.pet_id,t.log.medication_id,t.log.dose_on,t.log.dose_time??'',t.log.recorded_by??null,t.log.given_at??null,t.log.created_at??null,t.log.updated_at??null,t.log.revision??null])}
function mcReturnDose(intent){
 if(!mcSameIdentity(intent?.origin)||intent.viewKey!==taskViewKey()||intent.origin.tab!==meta.tab)return;
 let root=document.getElementById('screen');
 if(intent.sheet){todayTasksModal(intent.session);root=document.querySelector('.modal');}if(intent.expanded&&root.querySelector('[data-completed]'))root.querySelector('[data-completed]').open=true;root.scrollTop=intent.scroll;
 const target=[...root.querySelectorAll('[data-action]')].find(n=>n.dataset.action===intent.action&&n.dataset.id===intent.id&&(n.dataset.slot||'')===(intent.slot||''));
 if(target){const visible=target.closest('details:not([open])')?.querySelector('summary')||target;visible.focus({preventScroll:true});const r=visible.getBoundingClientRect(),bounds=root.getBoundingClientRect();if(r.top<bounds.top+60||r.bottom>bounds.bottom)visible.scrollIntoView({block:'nearest'});}
}
function mcKeepDose(){const sheet=document.querySelector('.modal'),intent=sheet?._mcDoseIntent;close();if(intent)mcReturnDose(intent)}

function mcDaysTo(date){return dayNumber(date)-dayNumber(localDate())}
/* C200 audit: English says "1 day", not "1 days". */
function mcDayWord(n){return n+(n===1?' day':' days')}
function mcDueText(date){const n=mcDaysTo(date);return n<0?uiCopy('已過期 '+(-n)+' 天','Expired '+mcDayWord(-n)+' ago'):n===0?uiCopy('今天到期','Expires today'):uiCopy(n+' 天後到期','Expires in '+mcDayWord(n))}
function mcHHMM(iso){const d=new Date(iso);return Number.isNaN(d.getTime())?'':String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}

/* 1–2. Document expiry dates. Cloud: pet_documents.expires_on (v41). Guest: a device map next to the local documents. */
function mcExpiryKey(){return 'pawdays-doc-expiry:'+mcScope()}
function mcGuestExpiry(){try{const v=JSON.parse(localStorage.getItem(mcExpiryKey())||'{}');return v&&typeof v==='object'&&!Array.isArray(v)?v:{}}catch{return {}}}
function mcSetGuestExpiry(id,date){
 const map=mcGuestExpiry(),live=new Set(readDocs().map(d=>d.id));for(const k of Object.keys(map))if(!live.has(k))delete map[k];
 if(date)map[id]=date;else delete map[id];
 try{if(Object.keys(map).length)localStorage.setItem(mcExpiryKey(),JSON.stringify(map));else localStorage.removeItem(mcExpiryKey())}catch{throw Error(uiCopy('這台裝置無法保存到期日','This device could not save the expiry date'))}
}
function mcValidExpiry(date,docDate){
 if(!date)return '';if(!validDate(date)||date<'1990-01-01'||date>'2200-12-31')throw Error(uiCopy('到期日不正確','The expiry date is not valid'));
 if(docDate&&date<docDate)throw Error(uiCopy('到期日不能早於文件日期','The expiry date cannot be before the document date'));return date}
function mcPetDocs(pet){
 if(!pet)return [];
 if(meta.mode==='cloud')return mcState.docs.get(mcScope()+'|'+pet.id)||[];
 const map=mcGuestExpiry();return petDocs(pet.id).map(d=>({...d,expires_on:validDate(map[d.id]||'')?map[d.id]:null}));
}
function mcExpiring(pet=currentPet()){const limit=addDays(localDate(),MC_SOON_DAYS);return mcPetDocs(pet).filter(d=>d.expires_on&&d.expires_on<=limit).sort((a,b)=>a.expires_on.localeCompare(b.expires_on))}

/* 3. Cloud documents (v35): private bucket + owner-only table. Shared pets show only to their owner. */
async function mcLoadDocs(pet,force=false){
 if(meta.mode!=='cloud'||!meta.user||!pet)return [];
 const origin=mcOrigin(pet);mcPrunePrivateScope();const key=origin.scope+'|'+pet.id;if(!force&&mcState.docs.has(key))return mcState.docs.get(key);
 const c=await getClient();if(!mcSameIdentity(origin))return [];const {data,error}=await c.from('pet_documents').select('*').eq('pet_id',pet.id).eq('owner_id',origin.owner).order('created_at',{ascending:false});
 if(!mcSameIdentity(origin))return [];
 if(error)throw Error(uiCopy('讀不到雲端文件，請稍後再試','Could not load cloud documents; please try again'));
 const list=(data||[]).slice().sort((a,b)=>String(b.doc_date||b.created_at).localeCompare(String(a.doc_date||a.created_at))||String(a.id).localeCompare(String(b.id)));
 mcState.docs.set(key,list);mcState.failed.delete(key);return list;
}
/* CQ01/CQ02 (11/09, Claude as proxy for GPT): every await below can outlive an account or pet switch. Remember who and which pet
   started the action, and drop late results instead of showing another account's link or saving under the wrong pet. */
function mcStill(){const scope=mcScope(),pet=currentPet()?.id||null;return ()=>mcScope()===scope&&(currentPet()?.id||null)===pet}
function mcNotMine(pet){return meta.mode==='cloud'&&!!pet?.owner_id&&pet.owner_id!==meta.user?.id}
function mcSharedBlock(pet){if(!mcNotMine(pet))return false;modal(uiCopy('毛孩文件','Pet documents'),'<p class="card-note">'+esc(uiCopy('這是家人共享的毛孩。雲端文件只有建立毛孩的主照顧者看得到，也只有主照顧者能新增。','This pet is shared with you. Cloud documents are visible to, and can be added by, the primary caregiver only.'))+'</p>');return true}
function mcDocEntry(d){
 const exp=d.expires_on?'<span class="mc-due" data-mc-due="'+(mcDaysTo(d.expires_on)<0?'past':mcDaysTo(d.expires_on)<=MC_SOON_DAYS?'soon':'ok')+'">'+esc(mcDueText(d.expires_on))+'</span>':'';
 return '<div class="entry" data-doc="'+esc(d.id)+'"><div class="entry-emoji">'+(d.mime_type==='application/pdf'?'📄':'🖼️')+'</div><div class="entry-text"><strong>'+esc(ownTitle(d.title))+'</strong><small>'+
  esc([d.doc_date||uiCopy('未填日期','No date'),d.mime_type==='application/pdf'?'PDF'+(d.pages?' · '+d.pages+uiCopy(' 頁',' pages'):''):uiCopy('照片','Photo'),docSizeText(d.size_bytes)].join(' · '))+(d.note?' · '+esc(ownNote(d.note)):'')+'</small>'+exp+'</div>'+
  '<button class="mini-button" data-action="docOpen" data-id="'+esc(d.id)+'">'+esc(uiCopy('開啟','Open'))+'</button><button class="mini-button" data-action="docEdit" data-id="'+esc(d.id)+'">'+esc(uiCopy('編輯','Edit'))+'</button></div>';
}
function mcDocForm(d,pet){
 return '<form data-form="'+(d?'docEdit':'docAdd')+'" data-mc-cloud="1">'+(d?'<input type="hidden" name="doc_id" value="'+esc(d.id)+'"><input type="hidden" name="doc_rev" value="'+esc(d.revision)+'">':'<input type="hidden" name="pet_id" value="'+esc(pet.id)+'"><label class="button secondary wide file-button">📎 '+esc(uiCopy('選擇 PDF 或照片（10 MB 以內）','Choose a PDF or photo (up to 10 MB)'))+'<input type="file" name="doc_file" accept="application/pdf,image/jpeg,image/png,image/webp" required data-file-label></label>')+
  '<label class="field" for="field-doc_category">'+esc(uiCopy('文件類型','Document type'))+'</label><select class="input" id="field-doc_category" name="doc_category"><option value="">'+esc(uiCopy('請選擇','Choose'))+'</option>'+DOC_TYPES.map(([k,e,l])=>'<option value="'+k+'"'+(d?.category===k?' selected':'')+'>'+e+' '+esc(mcDocTypeName(k,l))+'</option>').join('')+'</select>'+
  field(uiCopy('文件名稱','Document name'),'doc_title','text','maxlength="60" required placeholder="'+esc(uiCopy('例如：狂犬病疫苗 2026','e.g. Rabies vaccine 2026'))+'" value="'+esc(d?.title||'')+'"')+
  field(uiCopy('文件日期（可略過）','Document date (optional)'),'doc_date','date','value="'+esc(d?.doc_date||'')+'"')+
  '<label class="field" for="field-doc_note">'+esc(uiCopy('備註（可略過）','Note (optional)'))+'</label><textarea class="input" id="field-doc_note" name="doc_note" maxlength="500">'+esc(d?.note||'')+'</textarea>'+
  '<button class="button wide" type="submit">'+esc(d?uiCopy('儲存變更','Save changes'):uiCopy('保存到雲端','Save to cloud'))+'</button>'+(d?'<button type="button" class="button danger wide" data-action="docDeleteAsk" data-id="'+esc(d.id)+'">'+esc(uiCopy('刪除這份文件…','Delete this document…'))+'</button>':'')+
  '<p class="smallprint">'+esc(uiCopy('文件存在你的私人雲端空間，只有你的帳號看得到；開啟連結 2 分鐘內有效。PawDays 不判讀文件內容。','Stored in your private cloud space and visible only to your account; open links last 2 minutes. PawDays does not read the content.'))+'</p></form>';
}
function mcDocTypeName(k,zh){return uiCopy(zh,{vaccine:'Vaccine record',microchip:'Microchip registration',insurance:'Insurance policy',checkup:'Check-up report',other:'Other document'}[k]||zh)}
async function mcCloudDocAction(action,id){
 const pet=currentPet();if(!pet)throw Error(uiCopy('請先建立毛孩','Add a pet first'));
 if(mcSharedBlock(pet))return;const origin=mcOrigin(pet);
 let list;try{list=await mcLoadDocs(pet,action==='petDocuments')}catch{
  if(!mcSameView(origin))return;
  /* Show the failure in the sheet with a retry, instead of an error toast over whatever was open. */
  return mcDocumentModal(uiCopy('毛孩文件','Pet documents'),'<div class="card-note" role="alert" data-mc-doc-error>'+esc(uiCopy('暫時讀不到雲端文件，資料沒有變更。請確認網路後再試一次。','Cloud documents could not be loaded; nothing was changed. Check the connection and try again.'))+'</div><button type="button" class="button wide" data-action="petDocuments">'+esc(uiCopy('再試一次','Try again'))+'</button>')}
 if(!mcSameView(origin))return;
 if(action==='petDocuments'){
  return mcDocumentModal(uiCopy(pet.name+' 的文件',pet.name+'’s documents'),'<p class="smallprint">'+esc(uiCopy('疫苗證明、晶片登記、保險單、健檢報告，PDF 或照片都可以。每份 10 MB 以內，每隻最多 '+DOC_MAX_PER_PET+' 份；可填到期日，首頁會在 30 天內提醒。','Vaccine records, microchip, insurance and check-ups as PDF or photo. Up to 10 MB each and '+DOC_MAX_PER_PET+' per pet; add an expiry date and Home reminds you 30 days ahead.'))+'</p>'+
   (list.length<DOC_MAX_PER_PET?'<button class="button wide" data-action="docAdd">＋ '+esc(uiCopy('新增文件','Add document'))+'</button>':'<p class="card-note">'+esc(uiCopy('已達上限，請先刪除不需要的文件。','Limit reached; delete a document first.'))+'</p>')+
   (list.length?DOC_TYPES.map(([k,e,l])=>{const rs=list.filter(d=>d.category===k);return rs.length?section(e+' '+mcDocTypeName(k,l))+rs.map(mcDocEntry).join(''):''}).join(''):empty(esc(uiCopy('還沒有文件。先存一份疫苗證明，看診或寄宿時就能直接拿出來。','No documents yet. Save a vaccine record so it is ready at the vet or boarding.')))))}
 if(action==='docAdd'){if(list.length>=DOC_MAX_PER_PET)throw Error(uiCopy('這隻毛孩的文件已達上限','This pet has reached the document limit'));return mcDocumentModal(uiCopy('新增文件：'+pet.name,'Add document: '+pet.name),mcDocForm(null,pet))}
 const d=list.find(x=>x.id===id);if(!d)throw Error(uiCopy('找不到這份文件，可能已被刪除','Document not found; it may have been deleted'));
 if(action==='docEdit')return mcDocumentModal(uiCopy('編輯文件','Edit document'),mcDocForm(d,pet));
 if(action==='docOpen'){
  const c=await getClient();if(!mcSameView(origin))return;const {data,error}=await c.storage.from(MC_BUCKET).createSignedUrl(d.object_path,120);
  if(!mcSameView(origin))return;
  if(error||!data?.signedUrl)throw Error(uiCopy('暫時打不開這份文件，請稍後再試','Could not open the document; please try again'));
  return mcDocumentModal(d.title,'<p class="smallprint">'+esc(uiCopy('連結 2 分鐘內有效。','This link works for 2 minutes.'))+'</p><a class="button wide" data-mc-open href="'+esc(data.signedUrl)+'" target="_blank" rel="noopener noreferrer">'+esc(uiCopy('開啟文件','Open document'))+'</a><button type="button" class="button outline wide" data-action="petDocuments">'+esc(uiCopy('回文件列表','Back to documents'))+'</button>');
 }
 if(action==='docDeleteAsk')return mcDocumentModal(uiCopy('刪除文件','Delete document'),'<div class="card-note" role="alert">'+esc(uiCopy('確定刪除「'+d.title+'」？雲端的檔案也會一起刪除，無法復原。','Delete “'+d.title+'”? The cloud file is deleted too and cannot be recovered.'))+'</div><button class="button danger wide" data-action="docDeleteNow" data-id="'+esc(d.id)+'">'+esc(uiCopy('刪除','Delete'))+'</button><button class="button outline wide" data-action="docEdit" data-id="'+esc(d.id)+'">'+esc(uiCopy('取消','Cancel'))+'</button>');
 if(action==='docDeleteNow'){
  const c=await getClient();if(!mcSameView(origin))return;const {error}=await c.from('pet_documents').delete().eq('id',d.id).eq('owner_id',origin.owner);
  if(!mcSameView(origin))return;
  if(error)throw Error(uiCopy('刪除失敗，文件仍保留','Delete failed; the document is kept'));
  let warn='';try{const r=await c.storage.from(MC_BUCKET).remove([d.object_path]);if(!mcSameIdentity(origin))return;if(!mcRemoved(r))throw Error('file removal was not confirmed');const confirmed=await c.rpc('pawdays_storage_cleanup_confirm',{p_paths:[d.object_path]});if(confirmed?.error)throw confirmed.error}catch{warn=uiCopy('；檔案清理尚未確認，請稍後核對','; file cleanup is not confirmed; review it later')}
  if(!mcSameView(origin))return;await mcLoadDocs(pet,true);if(!mcSameView(origin))return;await mcCloudDocAction('petDocuments');if(!mcSameIdentity(origin))return;toast(uiCopy('文件已刪除','Document deleted')+warn,warn?'warning':'success');render();return;
 }
}
async function mcCloudDocSubmit(form){
 const v=Object.fromEntries(new FormData(form)),pet=currentPet(),clean=k=>String(v[k]||'').trim();
 const origin={...(form._mcOrigin||mcOrigin(pet)),stamp:mcFormStamp(form),file:form.querySelector('[name=doc_file]')?.files?.[0]||null};mcAssertForm(origin,form);
 if(!pet||!meta.user)throw Error(uiCopy('請先登入並建立毛孩','Sign in and add a pet first'));if(mcNotMine(pet))throw Error(uiCopy('共享毛孩的文件只能由主照顧者新增','Only the primary caregiver can add documents for a shared pet'));
 const title=clean('doc_title'),note=clean('doc_note'),date=clean('doc_date'),cat=String(v.doc_category||'');
 if(!DOC_TYPES.some(([k])=>k===cat))throw Error(uiCopy('請選擇文件類型','Choose a document type'));
 if(!title||title.length>60)throw Error(uiCopy('文件名稱需為 1～60 字','Name must be 1–60 characters'));
 if(note.length>500)throw Error(uiCopy('備註最多 500 字','Note is limited to 500 characters'));
 if(date&&!validRecordDate(date))throw Error(uiCopy('文件日期不正確或晚於今天','Document date is invalid or in the future'));
 const expires=mcValidExpiry(clean('doc_expires'),date),c=await getClient();mcAssertForm(origin,form);const list=await mcLoadDocs(pet,true);mcAssertForm(origin,form);
 if(form.dataset.form==='docEdit'){
  const d=list.find(x=>x.id===v.doc_id);if(!d)throw Error(uiCopy('找不到這份文件，可能已被刪除','Document not found; it may have been deleted'));
  const {data,error}=await c.from('pet_documents').update({category:cat,title,doc_date:date||null,note,expires_on:expires||null}).eq('id',d.id).eq('owner_id',origin.owner).eq('revision',Number(v.doc_rev)).select();
  if(!mcFormAlive(origin,form))return;
  if(error)throw Error(uiCopy('儲存失敗，請稍後再試','Save failed; please try again'));
  if(!data?.length)throw Error(uiCopy('這份文件剛被其他裝置修改過，請重新開啟後再編輯','This document changed on another device; reopen it and try again'));
  await mcLoadDocs(pet,true);if(!mcFormAlive(origin,form))return;await mcCloudDocAction('petDocuments');if(!mcSameIdentity(origin))return;toast(uiCopy('文件資訊已更新','Document updated'),'success');render();return;
 }
 if(v.pet_id!==pet.id)throw Error(uiCopy('目前毛孩已切換，請重新開啟','The selected pet changed; reopen the form'));
 if(list.length>=DOC_MAX_PER_PET)throw Error(uiCopy('這隻毛孩的文件已達上限','This pet has reached the document limit'));
 const file=form.querySelector('[name=doc_file]')?.files?.[0];if(!file)throw Error(uiCopy('請選擇要保存的檔案','Choose a file to save'));
 if(file.size<1||file.size>DOC_MAX_BYTES)throw Error(uiCopy('檔案需小於 10 MB','The file must be under 10 MB'));
 const bytes=new Uint8Array(await file.arrayBuffer());mcAssertForm(origin,form);const mime=sniffDocMime(bytes);if(!mime)throw Error(uiCopy('只支援 PDF、JPG、PNG 或 WebP','Only PDF, JPG, PNG or WebP'));
 const id=crypto.randomUUID(),path=origin.owner+'/'+pet.id+'/'+id+'.'+DOC_MIMES[mime];
 const up=await c.storage.from(MC_BUCKET).upload(path,new Blob([bytes],{type:mime}),{contentType:mime,upsert:false});
 /* An upload already in flight may complete after cancellation. Do not insert, display it, or issue cleanup under a new identity. Server-side orphan reconciliation is still required. */
 if(!mcFormAlive(origin,form))return;
 if(up?.error)throw Error(uiCopy('上傳失敗，文件未保存','Upload failed; nothing was saved'));
 const row={id,pet_id:pet.id,category:cat,title,doc_date:date||null,note,mime_type:mime,size_bytes:bytes.length,pages:mime==='application/pdf'?pdfPageCount(bytes):null,file_name:String(file.name||'').slice(0,120),object_path:path,expires_on:expires||null};
 const {error}=await c.from('pet_documents').insert(row);
 if(!mcFormAlive(origin,form))return;
 if(error){let removed=false;try{const cleanup=await c.storage.from(MC_BUCKET).remove([path]);removed=mcRemoved(cleanup)}catch{}if(!mcFormAlive(origin,form))return;throw Error(removed?uiCopy('儲存失敗，已移除剛上傳的檔案','Save failed; the uploaded file was removed'):uiCopy('儲存失敗，檔案清理尚未確認，請保留資料並稍後核對。','Save failed and file cleanup is not confirmed. Keep your data and review it later.'))}
 await mcLoadDocs(pet,true);if(!mcFormAlive(origin,form))return;await mcCloudDocAction('petDocuments');if(!mcSameIdentity(origin))return;toast(uiCopy('文件已保存到雲端','Document saved to the cloud'),'success');render();
}
function mcExpiryField(root){
 const form=root?.querySelector?.('form[data-form=docAdd],form[data-form=docEdit]');if(!form||form.querySelector('[name=doc_expires]'))return;
 const id=form.querySelector('[name=doc_id]')?.value,d=id?mcPetDocs(currentPet()).find(x=>x.id===id):null;
 const wrap=document.createElement('div');wrap.dataset.mcExpiry='';
 wrap.innerHTML=field(uiCopy('到期日（可略過）','Expiry date (optional)'),'doc_expires','date','min="1990-01-01" max="2200-12-31" value="'+esc(d?.expires_on||'')+'"')+'<p class="smallprint">'+esc(uiCopy('例如保險單或疫苗證明的有效期限；到期前 30 天會顯示在首頁。','For example an insurance or vaccine validity date; Home shows it 30 days ahead.'))+'</p>';
 form.querySelector('button[type=submit]')?.before(wrap);
 /* The new empty field is part of the form as opened, not an unsaved change; only refresh when the form was otherwise untouched. */
 const sheet=form.closest('.modal');if(sheet&&!form.dataset.mcTouched)try{sheet._initial=modalDraftSnapshot(sheet)}catch{}
}

/* 4. Undoing a dose that ANOTHER family member recorded asks first and shows when and by whom, so a second person does not
   reopen it and give it again. Doses you recorded yourself keep the owner-specified one-tap green-button undo. */
function mcDoseTarget(action,id,slot){
 let date=localDate();if(action==='doseOn'){const parts=String(slot||'').split('|');date=parts[0];slot=parts[1]??''}
 const m=owned('medications').find(x=>x.id===id);if(!m||!validDate(date)||!medDueOn(m,date))return null;
 const slots=medSlots(m,date);if(slot===undefined&&slots.length===1)slot=slots[0];if(!slots.includes(slot))return null;
 const log=doseLog(m,date,slot);if(log?.status!=='taken'||meta.mode!=='cloud'||!log.recorded_by||log.recorded_by===meta.user?.id)return null;return {m,date,slot,log};
}
function mcDoseConfirm(action,id,slot,t){
 const old=document.querySelector('.modal'),intent={origin:mcOrigin(),viewKey:taskViewKey(),action,id,slot:slot===undefined?undefined:slot,fingerprint:mcDoseFingerprint(t),sheet:!!old?.querySelector('.all-tasks'),session:old?._taskSession,expanded:!!(old?.querySelector('.all-tasks')?old:document.getElementById('screen')).querySelector('[data-completed]')?.open,scroll:(old?.querySelector('.all-tasks')?old:document.getElementById('screen')).scrollTop||0};
 const who=recorderName(t.log),at=mcHHMM(t.log.given_at||t.log.created_at);
 const info=[t.date,t.slot||uiCopy('未指定時段','no set time'),at?uiCopy('記錄於 '+at,'recorded at '+at):'',who?uiCopy('記錄者：'+who,'by '+who):''].filter(Boolean).join(' · ');
 const result=modal(uiCopy('取消「已吃藥」？','Undo “Given”?'),'<div class="card-note" role="alert" data-mc-undo>'+esc(uiCopy('「'+t.m.name+'」這個時段是家人記錄的已吃藥（'+info+'）。取消後會變回待吃藥，可能造成重複給藥；請先和記錄的家人確認。','A family member recorded “'+t.m.name+'” as given ('+info+'). Undoing marks it pending again and could lead to a double dose; check with them first.'))+'</div>'+
  '<button type="button" class="button danger wide" data-action="mcDoseUndo" data-id="'+esc(id)+'" data-slot="'+esc(JSON.stringify([action,slot===undefined?null:slot]))+'">'+esc(uiCopy('確定取消已吃藥','Yes, undo'))+'</button><button type="button" class="button outline wide" data-action="mcClose">'+esc(uiCopy('保留已吃藥','Keep as given'))+'</button>');
 document.querySelector('.modal')._mcDoseIntent=intent;return result;
}

/* 5. Today's record log: what was done today, at what time, and by whom when the pet is shared. */
function mcTodayLog(){
 const pet=currentPet();if(!pet)throw Error(uiCopy('請先建立毛孩','Add a pet first'));
 const today=localDate(),rows=[];
 for(const l of meta.state.medication_logs.filter(l=>l.pet_id===pet.id&&l.dose_on===today&&['taken','skipped'].includes(l.status))){
  const m=meta.state.medications.find(x=>x.id===l.medication_id);rows.push({t:l.given_at||l.created_at||'',e:'💊',label:(ownText(m?.name)||uiCopy('用藥','Medicine'))+(l.dose_time?' · '+String(l.dose_time).slice(0,5):''),state:l.status==='taken'?uiCopy('已吃藥','Given'):uiCopy('略過','Skipped'),who:recorderName(l)})}
 for(const r of activeRecords('health_observations').filter(r=>r.pet_id===pet.id&&r.occurred_on===today&&!r.deleted_at))rows.push({t:r.occurred_at||r.created_at||'',e:'👀',label:(typeof OBSERVATIONS!=='undefined'&&OBSERVATIONS[r.kind]?.label)||r.kind,state:(typeof observationStatus==='function'&&OBSERVATIONS[r.kind]?observationStatus(r):uiCopy('已觀察','Observed')),who:recorderName(r)});
 /* C200 audit: a care routine done today shows the time it was ticked (from its completion receipt), not "—" at the top. */
 for(const t of todayTasks().filter(t=>t.state==='done'&&t.id.startsWith('routine:'))){const [,rid,slot]=t.id.split(':'),r=(meta.state.care_routines||[]).find(x=>x.id===rid),en=(r?.completion_log?.entries||[]).find(e=>e?.on===today&&Number(e.slot||0)===Number(slot||0));rows.push({t:en?.record?.created_at||'',e:'🧼',label:t.label,state:uiCopy('已完成','Done'),who:''})}
 for(const w of (meta.state.walk_sessions||[]).filter(w=>w.pet_id===pet.id&&w.started_at&&localDate(new Date(w.started_at))===today))rows.push({t:w.started_at,e:'🐾',label:uiCopy('活動 '+Math.round(Number(w.duration_seconds||0)/60)+' 分鐘','Activity '+Math.round(Number(w.duration_seconds||0)/60)+' min'),state:'',who:''});
 rows.sort((a,b)=>(!mcHHMM(a.t))-(!mcHHMM(b.t))||String(a.t).localeCompare(String(b.t)));
 return modal(uiCopy('今日紀錄','Today’s log'),'<p class="smallprint">'+esc(uiCopy(pet.name+'・'+(typeof pdDay==='function'?pdDay(today):today)+'。時間是記錄的時間；家人共享時會顯示記錄者。',pet.name+' · '+(typeof pdDay==='function'?pdDay(today):today)+'. Times are when each item was recorded; shared pets also show who recorded it.'))+'</p>'+
  (rows.length?'<ol class="mc-log" data-mc-log>'+rows.map(r=>'<li><span class="mc-log-time">'+esc(mcHHMM(r.t)||'—')+'</span><span>'+r.e+' '+esc(r.label)+(r.state?' · '+esc(r.state):'')+(r.who?' · '+esc(uiCopy('記錄者：','by ')+ownText(r.who)):'')+'</span></li>').join('')+'</ol>':empty(esc(uiCopy('今天還沒有紀錄。','Nothing recorded yet today.')))));
}

/* 6. Same-name pet warning before adding a second pet with the same name. */
function mcPetKey(s){return String(s||'').normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ')}
function mcSameNameGuard(form){
 if(form?.dataset?.form!=='pet'||form.querySelector('[name=id],[name=pet_id]'))return false;
 const name=mcPetKey(new FormData(form).get('name'));if(!name)return false;
 const same=meta.state.pets.find(p=>mcPetKey(p.name)===name);if(!same||form.dataset.mcSameOk===name)return false;
 form.dataset.mcSameOk=name;form.querySelector('[data-mc-same]')?.remove();
 const note=document.createElement('p');note.className='card-note';note.setAttribute('role','alert');note.dataset.mcSame='';
 note.textContent=uiCopy('已經有一隻叫「'+same.name+'」的毛孩。若是不同毛孩，再按一次儲存即可；若是同一隻，請改用「切換」。','You already have a pet named “'+same.name+'”. If this is a different pet, press save again; if it is the same pet, switch to it instead.');
 form.querySelector('button[type=submit]')?.before(note);return true;
}

/* 7. Ready-made tracker templates (water, food grams, litter clumps …). They only prefill the existing custom-tracker form. */
const MC_TEMPLATES=[['water','💧','每日喝水量','Daily water','number','ml'],['food','🍚','每日食量','Daily food','number','g'],['wet','🥫','濕食量','Wet food','number','g'],['urine','🚽','尿團數','Urine clumps','number','次|times'],
 ['vomit','🤢','嘔吐次數','Vomiting','number','次|times'],['stool','💩','排便正常','Normal stool','check',''],['breath','🫁','睡眠呼吸次數','Resting breaths','number','次/分|per min'],['glucose','🩸','血糖（自行輸入）','Blood glucose (as entered)','number','mg/dL']];
function mcTemplateSheet(){
 return modal(uiCopy('從範本建立追蹤','Start from a template'),'<p class="smallprint">'+esc(uiCopy('只會幫你填好名稱與單位，儲存前都可以修改。範本不代表任何正常範圍或醫療建議。','Templates only fill in the name and unit; you can change them before saving. They do not imply any normal range or medical advice.'))+'</p><div class="mc-templates">'+
  MC_TEMPLATES.map(([k,e,zh,en])=>'<button type="button" class="button outline" data-action="mcTemplate" data-id="'+k+'">'+e+' '+esc(uiCopy(zh,en))+'</button>').join('')+'</div>');
}
async function mcUseTemplate(id){
 const t=MC_TEMPLATES.find(x=>x[0]===id);if(!t)throw Error(uiCopy('找不到這個範本','Template not found'));
 if(!navigator.locks?.request)throw Error(uiCopy('這個瀏覽器目前只能查看與匯出自訂追蹤，請更新瀏覽器後再新增。','This browser can only view and export custom trackers for now. Update it to add one.'));
 await mcBaseAction('customDefine');const f=document.querySelector('.modal form[data-form=customDefinition]');if(!f)return;
 const unit=t[5].includes('|')?uiCopy(...t[5].split('|')):t[5];
 f.querySelector('[name=custom_name]').value=uiCopy(t[2],t[3]);f.querySelector('[name=custom_name]').dispatchEvent(new Event('input',{bubbles:true}));const kind=f.querySelector('[name=custom_kind]');kind.value=t[4];kind.dispatchEvent(new Event('change',{bubbles:true}));
 const u=f.querySelector('[name=custom_unit]');if(u){u.value=unit;u.dispatchEvent(new Event('input',{bubbles:true}))}const min=f.querySelector('[name=custom_min]');if(min&&t[4]==='number')min.value='0';
 f.querySelector('[name=custom_name]').focus();
}

/* 8. "What's next" for the current pet: earliest medicine slot, care routine, vet revisit and document expiry. */
function mcNextItems(pet=currentPet()){
 if(!pet)return [];const items=[],now=new Date();
 const med=todayTasks().find(t=>t.id.startsWith('med:')&&t.state!=='done'&&t.state!=='skipped');
 if(med)items.push({e:'💊',label:med.label,when:(med.slot||uiCopy('今天','Today'))+(med.state==='overdue'?uiCopy(' · 已到時間',' · due now'):''),action:'todayTasks'});
 const r=routineRows(pet).filter(r=>!r.paused&&r.next_due_on)[0];if(r)items.push({e:'🧼',label:ownTitle(r.title),when:r.next_due_on+' · '+routineDueText(r),action:'health'});
 const v=meta.state.health_records.filter(h=>h.pet_id===pet.id&&h.next_visit_at&&Date.parse(h.next_visit_at)>=now.getTime()).sort((a,b)=>String(a.next_visit_at).localeCompare(String(b.next_visit_at)))[0];
 if(v)items.push({e:'🏥',label:ownText(v.clinic_name)||uiCopy('回診','Vet revisit'),when:localDate(new Date(v.next_visit_at))+' '+mcHHMM(v.next_visit_at),action:'health'});
 const d=(mcDocsHidden()?[]:mcPetDocs(pet)).filter(d=>d.expires_on).sort((a,b)=>a.expires_on.localeCompare(b.expires_on))[0];if(d)items.push({e:'📄',label:ownText(d.title),when:d.expires_on+' · '+mcDueText(d.expires_on),action:'petDocuments'});
 /* Supplies whose expiry reminder is on (claude-insights block); none for rainbow pets. */
 const sx=typeof supNextExpiry==='function'?supNextExpiry(pet):null;if(sx)items.push(sx);
 return items;
}
function mcNextSheet(){
 const pet=currentPet();if(!pet)throw Error(uiCopy('請先建立毛孩','Add a pet first'));const items=mcNextItems(pet);
 return modal(uiCopy(pet.name+' 近期待辦',pet.name+': coming up'),items.length?'<div data-mc-next>'+items.map(i=>'<div class="entry"><div class="entry-emoji">'+i.e+'</div><div class="entry-text"><strong>'+esc(i.label)+'</strong><small>'+esc(i.when)+'</small></div><button type="button" class="mini-button" data-action="mcGo" data-id="'+i.action+'">'+esc(uiCopy('查看','View'))+'</button></div>').join('')+'</div>':empty(esc(uiCopy('目前沒有排定的用藥、照護、回診或文件到期。','Nothing scheduled: no medicine, care, revisit or document expiry.'))));
}

/* 9. Data promise: export and backup stay free, with direct buttons. */
function mcPromiseSheet(){
 return modal(uiCopy('PawDays 資料承諾','PawDays data promise'),'<ul class="mc-promise" data-mc-promise>'+
  [[uiCopy('匯出與備份永遠免費','Export and backup are always free'),uiCopy('文字 JSON、CSV 與含照片的完整備份，不會放進付費方案。','Text JSON, CSV and full backups with photos never move behind a paid plan.')],
   [uiCopy('超過方案上限也不鎖資料','Your records are never locked'),uiCopy('就算之後方案有隻數上限，已記錄的資料仍可閱讀與匯出。','Even with a future pet limit, existing records stay readable and exportable.')],
   [uiCopy('不賣資料、不追蹤廣告','No selling, no ad tracking'),uiCopy('PawDays 不出售你的資料，也不放廣告追蹤。','PawDays does not sell your data or use ad tracking.')],
   [uiCopy('不做醫療判斷','No medical judgement'),uiCopy('提醒與紀錄都是你輸入的內容，不提供診斷或劑量建議。','Reminders and records are what you entered; no diagnosis or dosing advice.')]]
  .map(([t,d])=>'<li><strong>'+esc(t)+'</strong><small>'+esc(d)+'</small></li>').join('')+'</ul>'+
  '<button type="button" class="button wide" data-action="exportFull">'+esc(uiCopy('備份全部資料（含照片）','Back up everything (with photos)'))+'</button><button type="button" class="button outline wide" data-action="export">'+esc(uiCopy('匯出文字紀錄 JSON','Export text records (JSON)'))+'</button>');
}

/* 10. All pets today: pending and overdue counts for every pet, without switching first. */
/* C200-107..108: 「待完成 0 · 已到時間 1」 read as if nothing was left. Due-now items are to-dos too, so the line now reads like the
   home card: 「1 項待完成（已到時間）· 已完成 2」, 「都完成了 ✅ · 已完成 3」, or 「今天沒有待辦」 when nothing was scheduled. */
function mcDayLine(pending,late,done,skip){const todo=pending+late,en=currentLocale()==='en',parts=[];
 if(todo)parts.push(en?todo+' to do'+(late?' ('+(late===todo?(todo===1?'due now':'all due now'):late+' due now')+')':''):todo+' 項待完成'+(late?'（'+(late===todo?(todo===1?'已到時間':'都已到時間'):'其中 '+late+' 項已到時間')+'）':''));
 else if(done||skip)parts.push(en?'All done ✅':'都完成了 ✅');
 if(done)parts.push(en?done+' done':'已完成 '+done);if(skip)parts.push(en?skip+' skipped':'略過 '+skip);
 return parts.length?parts.join(' · '):(en?'Nothing due today':'今天沒有待辦')}
/* C200-128: each living pet's row also says how much of today's 快記 is logged (「快記：今天已記 1／4」), so with several pets
   you can see who still needs logging without switching. Uses the quick-log rows the owner has not hidden. */
function mcQlLine(p){try{if(typeof pdQlRows!=='function'||typeof pdQlOpen!=='function')return '';const rows=pdQlRows();if(!rows.length)return '';const n=rows.length-pdQlOpen(p,rows).length;
 return '<small class="mc-ql">'+esc(n===rows.length?uiCopy('快記：今天都記了 ✅','Quick log: all logged today ✅'):uiCopy('快記：今天已記 '+n+'／'+rows.length,'Quick log: '+n+' of '+rows.length+' today'))+'</small>'}catch{return ''}}
function mcAllPets(){
 const keep=meta.currentPet,rows=[];
 try{for(const p of meta.state.pets){meta.currentPet=p.id;const t=isMemorialPet(p)?[]:todayTasks();rows.push({p,pending:t.filter(x=>x.state==='pending').length,late:t.filter(x=>x.state==='overdue').length,done:t.filter(x=>x.state==='done').length,skip:t.filter(x=>x.state==='skipped').length})}}
 finally{meta.currentPet=keep}
 /* C200 audit: living pets first, pets in memory last; skipped doses are counted so a pet with only skipped items does not read "0 done · 0 pending". */
 rows.sort((a,b)=>Number(isMemorialPet(a.p))-Number(isMemorialPet(b.p)));
 return modal(uiCopy('所有毛孩今天','All pets today'),'<div data-mc-all>'+rows.map(({p,pending,late,done,skip})=>'<div class="entry" data-mc-pet="'+esc(p.id)+'"><div class="entry-emoji pet-face">'+petFace(p)+'</div><div class="entry-text"><strong>'+esc(ownText(p.name))+'</strong><small>'+
  esc(isMemorialPet(p)?uiCopy('🌈 紀念模式','🌈 In memory'):mcDayLine(pending,late,done,skip))+'</small>'+(isMemorialPet(p)?'':mcQlLine(p))+'</div>'+
  (p.id===keep?'<span class="mc-current">'+esc(uiCopy('目前','Current'))+'</span>':'<button type="button" class="mini-button" data-action="mcSwitch" data-id="'+esc(p.id)+'">'+esc(uiCopy('切換','Switch'))+'</button>')+'</div>').join('')+'</div>');
}

/* 11. Link Google to an email account (owner enabled manual linking). */
async function mcIdentities(){try{const c=await getClient(),{data,error}=await c.auth.getUserIdentities();if(error)return null;return (data?.identities||[]).map(i=>i.provider)}catch{return null}}
async function mcAccountSection(sheet){
 if(meta.mode!=='cloud'||!sheet||sheet.querySelector('[data-mc-link]'))return;
 const box=document.createElement('div');box.dataset.mcLink='';box.className='panel';
 const origin=mcOrigin(),ids=await mcIdentities();if(!mcSameView(origin)||!sheet.isConnected||document.querySelector('.modal')!==sheet)return;const has=ids?.includes('google');
 box.innerHTML='<h3 class="settings-group">'+esc(uiCopy('登入方式','Sign-in methods'))+'</h3><p class="caption">'+esc(ids?uiCopy('已連結：'+(ids.map(x=>x==='email'?'Email':x==='google'?'Google':x).join('、')||'—'),'Linked: '+(ids.map(x=>x==='email'?'Email':x==='google'?'Google':x).join(', ')||'—')):uiCopy('暫時讀不到登入方式','Sign-in methods unavailable right now'))+'</p>'+
  (has?'':'<button type="button" class="button outline wide" data-action="mcLinkGoogle">'+esc(uiCopy('綁定 Google 帳號','Link a Google account'))+'</button><p class="smallprint">'+esc(uiCopy('綁定後可用 Email 或 Google 登入同一個帳號，資料不會分成兩份。','After linking you can sign in with Email or Google to the same account; your records stay in one place.'))+'</p>');
 (sheet.querySelector('.modal-body,.sheet-body')||sheet).append(box);
}
function mcNavigateGoogle(url){window.location.assign(url)}
async function mcLinkGoogle(){
 const origin=mcOrigin();if(!mcSameIdentity(origin))return;const c=await getClient();if(!mcSameView(origin))return;const {data,error}=await c.auth.linkIdentity({provider:'google',options:{redirectTo:location.href.split('#')[0],skipBrowserRedirect:true}});if(!mcSameView(origin))return;
 if(error)throw Error(/manual linking/i.test(error.message||'')?uiCopy('伺服器尚未開放帳號綁定，請稍後再試','Account linking is not enabled on the server yet'):/already/i.test(error.message||'')?uiCopy('這個 Google 帳號已經連到另一個 PawDays 帳號','This Google account is already linked to another PawDays account'):uiCopy('綁定失敗，請稍後再試','Linking failed; please try again'));
 let target;try{target=new URL(data?.url);if(target.protocol!=='https:'||target.username||target.password)throw Error('invalid URL')}catch{throw Error(uiCopy('綁定連結無法使用，請稍後再試','The linking URL is unavailable; please try again'))}if(mcSameView(origin))mcNavigateGoogle(target.href);
}

/* Home decoration: document expiry banner, "what's next" and "today's log" shortcuts. */
/* Launch scope id189: cloud documents are hidden at launch, so Home does not fetch or link them in cloud mode. */
const mcDocsHidden=()=>meta.mode!=='guest'&&typeof LAUNCH_HIDE==='object'&&LAUNCH_HIDE.cloudDocuments;
function mcDecorateHome(){
 if(meta.tab!=='home')return;const pet=currentPet(),screen=document.getElementById('screen');if(!pet||!screen||screen.querySelector('[data-mc-home]'))return;
 if(meta.mode==='cloud'&&meta.user&&!mcNotMine(pet)&&!mcDocsHidden()){const key=mcScope()+'|'+pet.id;if(!mcState.docs.has(key)&&!mcState.loading.has(key)&&!mcState.failed.has(key)){const origin=mcOrigin(pet);mcState.loading.add(key);mcLoadDocs(pet).then(()=>{if(mcSameIdentity(origin)&&meta.tab==='home')render()}).catch(()=>{if(mcSameIdentity(origin))mcState.failed.add(key)}).finally(()=>{if(origin.epoch===mcState.epoch)mcState.loading.delete(key)})}}
 const exp=isMemorialPet(pet)||mcDocsHidden()?[]:mcExpiring(pet),box=document.createElement('div');box.dataset.mcHome='';box.className='mc-home';
 box.innerHTML=(exp.length?'<div class="card-note mc-expiry" role="status" data-mc-expiring="'+exp.length+'">📄 '+esc(exp.slice(0,2).map(d=>ownTitle(d.title)+uiCopy('：',': ')+mcDueText(d.expires_on)).join(uiCopy('；','; '))+(exp.length>2?uiCopy('；還有 '+(exp.length-2)+' 份','; '+(exp.length-2)+' more'):''))+' <button type="button" class="mini-link" data-action="petDocuments">'+esc(uiCopy('查看文件','View documents'))+'</button></div>':'')+
  '<div class="mc-shortcuts"><button type="button" class="mini-button" data-action="mcNext">📅 '+esc(uiCopy('近期待辦','Coming up'))+'</button><button type="button" class="mini-button" data-action="mcTodayLog">🕒 '+esc(uiCopy('今日紀錄','Today’s log'))+'</button>'+(meta.state.pets.length>1?'<button type="button" class="mini-button" data-action="mcAllPets">🐾 '+esc(uiCopy('所有毛孩','All pets'))+'</button>':'')+'</div>';
 const anchor=screen.querySelector('.today-overview');if(anchor)anchor.before(box);else screen.prepend(box);
}
function mcEnhanceSheet(action){
 const sheet=document.querySelector('.modal');if(!sheet)return;
 mcExpiryField(sheet);const form=sheet.querySelector('form[data-mc-cloud]');if(form&&!form._mcOrigin)form._mcOrigin=mcOrigin();
 if(action==='pets'&&!sheet.querySelector('[data-mc-pets]')){const box=document.createElement('div');box.dataset.mcPets='';box.innerHTML='<div class="line"></div><button type="button" class="button outline wide" data-action="mcPromise">📜 '+esc(uiCopy('資料承諾：匯出備份永遠免費','Data promise: export and backup are always free'))+'</button>'+(meta.state.pets.length>1?'<button type="button" class="button outline wide" data-action="mcAllPets">🐾 '+esc(uiCopy('所有毛孩今天','All pets today'))+'</button>':'');(sheet.querySelector('.modal-body,.sheet-body')||sheet).append(box)}
 if(action==='customTrackers'&&!sheet.querySelector('[data-mc-tpl]')){const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.mcTpl='';b.dataset.action='mcTemplates';b.textContent='🧩 '+uiCopy('從範本建立（喝水、食量、尿團…）','Start from a template (water, food, litter…)');const add=sheet.querySelector('[data-action=customDefine]');
  /* C200 audit: where this browser can only view trackers, 新增 is disabled, so the template shortcut is disabled too. */
  if(add?.disabled){b.disabled=true;b.setAttribute('aria-disabled','true')}if(add)add.after(b);else (sheet.querySelector('.modal-body,.sheet-body')||sheet).append(b)}
 if(action==='account')mcAccountSection(sheet).catch(mcReport);
}
const MC_ACTIONS={mcNext:()=>mcNextSheet(),mcTodayLog:()=>mcTodayLog(),mcAllPets:()=>mcAllPets(),mcPromise:()=>mcPromiseSheet(),mcTemplates:()=>mcTemplateSheet(),mcTemplate:id=>mcUseTemplate(id),
 mcClose:()=>mcKeepDose(),mcLinkGoogle:()=>mcLinkGoogle(),
 mcSwitch:async id=>{close();await mcBaseAction('choosePet',id)},
 mcGo:async id=>{if(id==='petDocuments')return handleAction('petDocuments');if(id==='supplyOpen'){close();return handleAction('supplyOpen')}if(id==='todayTasks')return mcBaseAction('todayTasks');close();meta.tab='health';render()}};
const mcBaseRender=render,mcBaseAction=handleAction,mcBaseSubmit=handleSubmit;
render=function(...args){mcPrunePrivateScope();const privateOrigin=document.querySelector('.modal')?._mcDocumentOrigin;if(privateOrigin&&!mcSameIdentity(privateOrigin))close();const r=mcBaseRender.apply(this,args);try{mcDecorateHome();mcStyles()}catch(e){mcReport(e)}return r};
handleAction=async function(action,id,slot,...rest){
 if(Object.hasOwn(MC_ACTIONS,action))return MC_ACTIONS[action](id,slot);
 if(['close','backdrop'].includes(action)&&document.querySelector('.modal')?._mcDoseIntent)return mcKeepDose();
 if(action==='mcDoseUndo'){
  const sheet=document.querySelector('.modal'),intent=sheet?._mcDoseIntent;let a,s;try{[a,s]=JSON.parse(slot)}catch{throw Error(uiCopy('用藥時段不正確','Invalid dose slot'))}
  if(!intent||!['dose','doseOn'].includes(a)||intent.id!==id||intent.action!==a||JSON.stringify([intent.action,intent.slot===undefined?null:intent.slot])!==slot)throw Error(uiCopy('請重新開啟這筆家人給藥紀錄。','Reopen this family dose record.'));
  const current=mcSameIdentity(intent.origin)&&intent.viewKey===taskViewKey()?mcDoseTarget(a,id,s===null?undefined:s):null;
  if(!current||mcDoseFingerprint(current)!==intent.fingerprint){close();mcReturnDose(intent);toast(uiCopy('這筆給藥紀錄已變更，未執行撤銷，請重新核對。','This dose record changed. Nothing was undone; review it again.'),'warning');return;}
  close();const result=await mcBaseAction(a,id,s===null?undefined:s);if(mcSameIdentity(intent.origin)){render();mcReturnDose(intent)}return result;
 }
 if((action==='dose'||action==='doseOn')&&!meta.busy){const t=mcDoseTarget(action,id,slot);if(t)return mcDoseConfirm(action,id,slot,t)}
 if(meta.mode==='cloud'&&['petDocuments','docAdd','docOpen','docEdit','docDeleteAsk','docDeleteNow'].includes(action)){const r=await mcCloudDocAction(action,id);try{mcEnhanceSheet(action)}catch(e){mcReport(e)}return r}
 const r=await mcBaseAction(action,id,slot,...rest);try{mcEnhanceSheet(action)}catch(e){mcReport(e)}return r;
};
handleSubmit=async function(form,submitter=null){
 if(mcSameNameGuard(form))return;
 const type=form?.dataset?.form;
 if(meta.mode==='cloud'&&(type==='docAdd'||type==='docEdit'))return mcCloudDocSubmit(form);
 if(meta.mode==='guest'&&(type==='docAdd'||type==='docEdit')){
  const v=Object.fromEntries(new FormData(form)),expires=mcValidExpiry(String(v.doc_expires||'').trim(),String(v.doc_date||'').trim()),pet=currentPet(),before=new Set(readDocs().map(d=>d.id));
  const r=await mcBaseSubmit(form,submitter);
  const id=type==='docEdit'?v.doc_id:readDocs().find(d=>d.pet_id===pet?.id&&!before.has(d.id))?.id;
  if(id&&readDocs().some(d=>d.id===id))mcSetGuestExpiry(id,expires);
  try{mcEnhanceSheet('petDocuments');mcGuestListExpiry()}catch(e){mcReport(e)}render();return r;
 }
 const r=await mcBaseSubmit(form,submitter);try{mcEnhanceSheet(type)}catch(e){mcReport(e)}return r;
};
function mcGuestListExpiry(){
 const sheet=document.querySelector('.modal');if(meta.mode!=='guest'||!sheet)return;const map=mcGuestExpiry();
 sheet.querySelectorAll('[data-doc]').forEach(n=>{const d=map[n.dataset.doc];if(d&&!n.querySelector('.mc-due')){const s=document.createElement('span');s.className='mc-due';s.dataset.mcDue=mcDaysTo(d)<0?'past':mcDaysTo(d)<=MC_SOON_DAYS?'soon':'ok';s.textContent=mcDueText(d);n.querySelector('.entry-text')?.append(s)}});
}
{const base=mcEnhanceSheet;mcEnhanceSheet=function(action){base(action);if(action==='petDocuments')mcGuestListExpiry()}}
function mcStyles(){
 if(document.getElementById('mc-styles'))return;const s=document.createElement('style');s.id='mc-styles';
 s.textContent='.mc-home{display:grid;gap:8px;margin:0 0 12px}.mc-shortcuts{display:flex;flex-wrap:wrap;gap:6px}.mc-shortcuts .mini-button{min-height:44px}'+
  '.mc-due{display:inline-block;margin-top:4px;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:700;border:1.5px solid currentColor}.mc-due[data-mc-due=past]{color:var(--danger)}.mc-due[data-mc-due=soon]{color:var(--b19-up,#94500f)}.mc-due[data-mc-due=ok]{color:var(--green)}'+
  '.mc-log{list-style:none;padding:0;margin:8px 0;display:grid;gap:6px}.mc-log li{display:flex;gap:10px;align-items:baseline;padding:8px 10px;border-radius:12px;background:var(--bg);border:1px solid var(--line)}.mc-log-time{font-variant-numeric:tabular-nums;font-weight:700;min-width:3.2em}'+
  '.mc-templates{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:8px 0}.mc-templates .button{margin:0;min-height:48px}'+
  '.mc-promise{list-style:none;padding:0;margin:8px 0 12px;display:grid;gap:8px}.mc-promise li{display:grid;gap:2px;padding:10px 12px;border-radius:12px;background:var(--bg);border:1px solid var(--line)}.mc-promise small{color:var(--muted)}'+
  '.mc-current{font-size:12px;font-weight:700;color:var(--green);padding:6px 10px}';
 document.head.append(s);
}
void 0;

/* A prepared bearer link must still belong to the view in which the user taps it. */
document.addEventListener('click',event=>{const link=event.target.closest?.('[data-mc-open]');if(!link)return;const sheet=link.closest('.modal');if(!mcSameView(sheet?._mcDocumentOrigin)){event.preventDefault();event.stopImmediatePropagation();if(sheet===document.querySelector('.modal'))close()}},true);
