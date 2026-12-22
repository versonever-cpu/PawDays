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
