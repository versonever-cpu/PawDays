/* PawDays family-sharing draft. Local mock aligned with v28 pet_members / pet_invites.
   Not loaded by the Netlify ten-file publish set. Never calls production Supabase. */
(function(){
  if(window.PawDaysFamily)return;
  const ROLES={owner:'擁有人',caregiver:'照顧者',viewer:'只能看'};
  const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function scopeKey(scope){
    const mode=scope?.mode==='cloud'?'cloud':'guest';
    const id=mode==='cloud'?(scope?.user?.id||scope?.userId||'anonymous'):'guest';
    return 'pawdays-family-draft:'+mode+':'+id;
  }
  function blank(scope){
    const signed=scope?.mode==='cloud'&&(scope?.user?.email||scope?.userLabel);
    return {version:1,grants:[],members:[],invites:[],revisions:[],actors:{},pending:null,ownerName:signed||'本機飼主'};
  }
  function load(scope){
    try{
      const raw=localStorage.getItem(scopeKey(scope));
      if(!raw)return blank(scope);
      const data=JSON.parse(raw);
      if(!data||data.version!==1||!Array.isArray(data.grants)||!Array.isArray(data.members)||!Array.isArray(data.invites))return blank(scope);
      data.revisions=Array.isArray(data.revisions)?data.revisions:[];
      data.actors=data.actors&&typeof data.actors==='object'?data.actors:{};
      data.ownerName=data.ownerName||blank(scope).ownerName;
      return data;
    }catch{return blank(scope)}
  }
  function save(scope,data){
    localStorage.setItem(scopeKey(scope),JSON.stringify(data));
  }
  function code(){
    const alphabet='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
    const bytes=new Uint8Array(24);
    crypto.getRandomValues(bytes);
    return [...bytes].map(b=>alphabet[b%alphabet.length]).join('');
  }
  function when(iso){
    if(!iso)return '';
    const d=new Date(iso);
    if(Number.isNaN(d.getTime()))return '';
    return d.toLocaleString('zh-TW',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'});
  }
  function actorKey(log){return [log.medication_id,log.dose_on,String(log.dose_time||'').slice(0,5)].join('|')}
  function caption(log,scope){
    if(!log||log.status!=='taken')return '';
    const extra=load(scope).actors[actorKey(log)]||{};
    const who=log.recorded_label||extra.recorded_label||'';
    if(!who)return '';
    const at=when(log.actual_at||extra.actual_at);
    return '<small class="smallprint dose-actor">記錄者：'+esc(who)+(at?' · 實際 '+esc(at):'')+'。此時段已有紀錄，不會再新增一筆。</small>';
  }
  function guestFields(){
    return {recorded_label:'本機記錄',actual_at:new Date().toISOString()};
  }
  function noteDose(info){
    try{
      const data=load(info);
      const key=[info.medicationId,info.date,String(info.slot||'').slice(0,5)].join('|');
      const label=info.mode==='cloud'&&info.userId?(info.userLabel||'已登入帳號'):'本機記錄';
      const at=new Date().toISOString();
      if(info.action==='delete')delete data.actors[key];
      else data.actors[key]={recorded_label:label,recorded_by:info.userId||null,actual_at:at,status:'taken'};
      data.revisions.push({at,action:info.action,label,status:info.action==='delete'?'deleted':'taken',medicationId:info.medicationId,name:info.name||'',slot:info.slot||'',date:info.date||''});
      data.revisions=data.revisions.slice(-40);
      save(info,data);
    }catch{/* 給藥紀錄已寫入；軌跡草案寫不進這台裝置時不把給藥改回未完成。 */}
  }
  function petName(host,id){
    return host.pets().find(p=>p.id===id)?.name||'未命名毛孩';
  }
  function hashCode(){
    const raw=(location.hash||'').replace(/^#/,'');
    const match=/^family=([A-Za-z0-9]{22,64})$/.exec(raw);
    return match?match[1]:'';
  }
  function sheet(host,data,notice){
    const pets=host.pets();
    const granted=new Set(data.grants);
    const inviteRows=data.invites.map(inv=>{
      const state=inv.revoked_at?'已撤銷':inv.used_at?'已使用':new Date(inv.expires_at).getTime()<Date.now()?'已過期':'可使用';
      return '<div class="entry"><div class="entry-text"><strong>'+esc(petName(host,inv.petId))+' · '+esc(ROLES[inv.role]||inv.role)+'</strong><small>'+esc(state)+' · 到期 '+esc(when(inv.expires_at))+'</small>'+(state==='可使用'?'<input class="input" readonly value="'+esc(inv.code)+'" aria-label="邀請碼">':'')+'</div>'+(state==='可使用'?'<button type="button" class="mini-button" data-action="familyCopy" data-id="'+esc(inv.id)+'">複製</button><button type="button" class="mini-button" data-action="familyRevoke" data-id="'+esc(inv.id)+'">撤銷</button>':'')+'</div>';
    }).join('');
    const memberRows=data.members.map(m=>'<div class="entry"><div class="entry-text"><strong>'+esc(m.name)+'</strong><small>'+esc(petName(host,m.petId))+' · '+esc(ROLES[m.role]||m.role)+'</small></div><button type="button" class="mini-button" data-action="familyRemove" data-id="'+esc(m.id)+'">'+(data.pending?.remove===m.id?'再按一次移除':'移除')+'</button></div>').join('');
    const revisions=data.revisions.slice(-8).reverse().map(r=>'<li>'+esc(when(r.at))+' · '+esc(r.label)+' · '+esc(r.action==='delete'?'取消':r.action==='update'?'改為已給':'記錄已給')+' · '+esc(r.name||'用藥')+(r.slot?' '+esc(r.slot):'')+'</li>').join('');
    const pending=data.pending?.accept;
    return '<div data-family-root><div class="card-note"><strong>草案，尚未套用正式資料庫。</strong><p>這裡用 v28 的擁有人、照顧者、只能看。勾選毛孩只代表可以產生邀請，日記、照片和用藥不會因此公開。邀請碼留在這台裝置，方便試用；正式庫只會存雜湊。</p></div>'+(notice?'<p class="card-note" role="status">'+esc(notice)+'</p>':'')+'<div class="entry"><div class="entry-text"><strong>'+esc(data.ownerName)+'</strong><small>擁有人 · 資料仍屬於這個帳號</small></div></div>'+'<h4>可邀請的毛孩</h4>'+(pets.length?pets.map(p=>'<button type="button" class="button outline wide" data-action="familyGrant" data-id="'+esc(p.id)+'" aria-pressed="'+(granted.has(p.id)?'true':'false')+'">'+(granted.has(p.id)?'已授權 ':'尚未授權 ')+esc(p.name)+'</button>').join(''):'<p class="smallprint">請先建立毛孩。沒有勾選時，不會產生邀請。</p>')+'<div class="two-buttons"><button type="button" class="button" data-action="familyInvite" data-id="caregiver">產生照顧者邀請</button><button type="button" class="button outline" data-action="familyInvite" data-id="viewer">產生只能看邀請</button></div>'+(inviteRows?'<h4>邀請碼</h4>'+inviteRows:'')+'<h4>接受邀請</h4><label class="field" for="family-code">邀請碼</label><input class="input" id="family-code" maxlength="64" autocomplete="off" value="'+esc(pending?.code||hashCode())+'" aria-describedby="family-accept-help"><label class="field" for="family-name">怎麼稱呼你</label><input class="input" id="family-name" maxlength="40" value="'+esc(pending?.name||'')+'"><p id="family-accept-help" class="smallprint">加入前會先顯示毛孩與角色。連結可貼到 LINE，格式是網址後面的 #family=邀請碼。</p>'+(pending?'<div class="card-note" role="status"><strong>請確認再加入</strong><p>'+esc(petName(host,pending.petId))+' · '+esc(ROLES[pending.role]||pending.role)+' · 稱呼 '+esc(pending.name)+'</p><button type="button" class="button wide" data-action="familyAcceptConfirm">確認加入</button><button type="button" class="button outline wide" data-action="familyAcceptCancel">返回修改</button></div>':'<button type="button" class="button wide" data-action="familyAccept">查看並準備加入</button>')+'<h4>成員</h4>'+(memberRows||'<p class="smallprint">還沒有其他成員。</p>')+'<h4>本機給藥軌跡</h4>'+(revisions?'<ul class="smallprint">'+revisions+'</ul>':'<p class="smallprint">完成一次用藥後，這裡會留下記錄者與時間。正式庫的修改軌跡在 v30 草案，尚未套用。</p>')+'<p class="smallprint">同一藥物、同一天、同一預定時段只保留一筆。後寫入的人會看到先記錄的人，不會蓋掉。預定時間是時段，實際時間另外保存。狀態分已給、略過、未確認。</p><p class="smallprint">下一刀才做：離線協作、擁有人移交、兩組真實帳號隔離、撤權後的快取與照片連結。</p></div>';
  }
  function open(host,notice){
    const data=load(host);
    if(host.mode==='cloud'&&host.user?.email&&data.ownerName!==host.user.email){data.ownerName=host.user.email;try{save(host,data)}catch{/* 顯示仍用這次的稱呼 */}}
    host.modal('家人共享',sheet(host,data,notice));
  }
  function handle(action,id,host){
    const data=load(host);
    if(action==='family')return open(host);
    if(action==='familyGrant'){
      if(!host.pets().some(p=>p.id===id))throw Error('找不到這隻毛孩');
      data.grants=data.grants.includes(id)?data.grants.filter(x=>x!==id):data.grants.concat(id);
      save(host,data);
      return open(host,data.grants.includes(id)?'已把這隻毛孩標成可邀請。紀錄仍未公開。':'已取消這隻毛孩的邀請授權。');
    }
    if(action==='familyInvite'){
      if(!['caregiver','viewer'].includes(id))throw Error('請選擇照顧者或只能看');
      const pets=data.grants.filter(petId=>host.pets().some(p=>p.id===petId));
      if(!pets.length)throw Error('請先授權至少一隻毛孩，再產生邀請');
      for(const petId of pets){
        if(data.members.filter(m=>m.petId===petId).length>=10)throw Error('這隻毛孩的成員已達 10 人');
        data.invites.push({id:crypto.randomUUID(),petId,role:id,code:code(),expires_at:new Date(Date.now()+7*86400000).toISOString(),revoked_at:null,used_at:null,used_by:null});
      }
      data.invites=data.invites.slice(-30);
      save(host,data);
      return open(host,'已產生 '+pets.length+' 組邀請。每組只對應一隻毛孩。複製後可貼到 LINE。');
    }
    if(action==='familyRevoke'){
      const inv=data.invites.find(x=>x.id===id&&!x.used_at&&!x.revoked_at);
      if(!inv)throw Error('這組邀請不能撤銷');
      inv.revoked_at=new Date().toISOString();
      save(host,data);
      return open(host,'已撤銷邀請。這個碼不能再加入。');
    }
    if(action==='familyCopy'){
      const inv=data.invites.find(x=>x.id===id);
      if(!inv||inv.revoked_at||inv.used_at)throw Error('這組邀請已不能複製');
      const link=new URL(location.href);link.hash='family='+inv.code;
      const text=link.href;
      if(navigator.clipboard?.writeText)navigator.clipboard.writeText(text).then(()=>host.toast('已複製邀請連結'),()=>host.toast('無法複製，請手動選取邀請碼'));
      else host.toast('請手動選取邀請碼');
      return;
    }
    if(action==='familyAccept'){
      const root=host.root();
      const entered=(root?.querySelector('#family-code')?.value||'').trim();
      const name=(root?.querySelector('#family-name')?.value||'').trim().slice(0,40);
      const inv=data.invites.find(x=>x.code===entered);
      if(!inv)throw Error('找不到這個邀請碼');
      if(inv.revoked_at)throw Error('這個邀請已撤銷');
      if(inv.used_at)throw Error('這個邀請已經使用過');
      if(new Date(inv.expires_at).getTime()<Date.now())throw Error('這個邀請已過期');
      if(!name)throw Error('請先填寫稱呼');
      data.pending={accept:{code:entered,name,petId:inv.petId,role:inv.role,inviteId:inv.id}};
      save(host,data);
      return open(host);
    }
    if(action==='familyAcceptCancel'){
      data.pending=null;save(host,data);return open(host);
    }
    if(action==='familyAcceptConfirm'){
      const pending=data.pending?.accept;
      if(!pending)throw Error('請重新查看邀請');
      const inv=data.invites.find(x=>x.id===pending.inviteId&&x.code===pending.code);
      if(!inv||inv.revoked_at||inv.used_at||new Date(inv.expires_at).getTime()<Date.now())throw Error('邀請狀態已改變，請重新查看');
      if(data.members.filter(m=>m.petId===inv.petId).length>=10)throw Error('這隻毛孩的成員已達 10 人');
      const memberId=crypto.randomUUID();
      data.members.push({id:memberId,petId:inv.petId,role:inv.role,name:pending.name});
      inv.used_at=new Date().toISOString();
      inv.used_by=memberId;
      data.pending=null;
      save(host,data);
      return open(host,'已加入。移除後會立刻從成員清單消失。');
    }
    if(action==='familyRemove'){
      const member=data.members.find(m=>m.id===id);
      if(!member)throw Error('找不到這位成員');
      if(data.pending?.remove!==id){data.pending={remove:id};save(host,data);return open(host,'再按一次「移除」，才會取消這位成員的授權。');}
      data.members=data.members.filter(m=>m.id!==id);
      data.pending=null;
      save(host,data);
      return open(host,'已移除。這台裝置的草案不再顯示這位成員。');
    }
    throw Error('不認識的家人共享操作');
  }
  window.PawDaysFamily={handle,caption,guestFields,noteDose};
})();
