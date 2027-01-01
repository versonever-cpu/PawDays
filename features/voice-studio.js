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
      const rows=list.map(c=>'<div class="entry voice-row" data-voice-id="'+html(c.id)+'"><div class="entry-text"><strong>'+html(ownText(c.name))+'</strong><small>'+html((pets.get(c.pet_id)||copy('原毛孩','Original pet'))+' · '+Number(c.duration).toFixed(1)+copy(' 秒',' s'))+(pr.launch_id===c.id?' · '+html(copy('開場聲音','Opening sound')):'')+'</small><div class="voice-btns">'+
        '<button type="button" class="mini-button" data-action="voicePlay" data-id="'+html(c.id)+'" aria-label="'+html(copy('播放 '+ownText(c.name),'Play '+ownText(c.name)))+'" aria-pressed="false">▶</button><button type="button" class="mini-button" data-action="voiceEdit" data-id="'+html(c.id)+'">'+html(copy('剪輯','Trim'))+'</button>'+action('rename',copy('改名','Rename'),'data-clip="'+html(c.id)+'"')+action('download',copy('準備 WAV 下載','Prepare WAV download'),'data-clip="'+html(c.id)+'"')+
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
    if(p){p.clip=id;const b=[...v.root.querySelectorAll('[data-action=voicePlay]')].find(b=>b.dataset.id===id);p.button=b;if(b){p.resetAria=b.getAttribute('aria-label');b.textContent='■';b.setAttribute('aria-pressed','true');b.setAttribute('aria-busy','true');b.setAttribute('aria-label',copy('停止播放 '+ownText(c.name),'Stop playing '+ownText(c.name)))}attachTransport(p,v,c)}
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
