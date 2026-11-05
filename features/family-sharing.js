/* PD-13 local rehearsal. Default off. Never writes cloud rows or the guest pet database.
   The browser copy is loaded by index.html when this file is served; Netlify's ten-asset
   build does not publish features/, so the published preview simply has no rehearsal button. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysFamily=api})(globalThis,function(){
'use strict';
const FLAG='pawdays-family-rehearsal',BOOK='pawdays-family-rehearsal-book',CODE='pawdays-family-rehearsal-code';
const OWNER='rehearsal-owner',MEMBER='rehearsal-member',SCHEMA='pawdays-family-rehearsal';
const AREAS=Object.freeze([
 ['can_diary','寫日記（含照片）'],
 ['can_observe','健康觀察'],
 ['can_dose','吃藥打勾'],
 ['can_health','體重與健康紀錄'],
 ['can_activity','散步與活動']
]);
const ALPHABET='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
const KEYS=['can_diary','can_observe','can_dose','can_health','can_activity'];
function clone(v){return JSON.parse(JSON.stringify(v))}
function fail(message){const e=Error(message);e.family=true;throw e}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function enabled(search, stored){
 const q=new URLSearchParams(String(search||'').replace(/^\?/,'')).get('family-rehearsal');
 if(q==='0')return false;if(q==='1')return true;return stored==='1';
}
function capture(loc, storage){
 const q=new URLSearchParams(String(loc?.search||'')).get('family-rehearsal');
 if(q==='1')storage.setItem(FLAG,'1');
 else if(q==='0'){storage.removeItem(FLAG);storage.removeItem(BOOK)}
 return enabled(loc?.search||'', storage.getItem(FLAG));
}
function blankMember(memberId, displayName, on){
 const row={memberId, displayName:displayName||''};
 for(const k of KEYS)row[k]=on===true;return row;
}
function createState(){
 return {schema:SCHEMA, version:1, viewerId:OWNER, seq:1,
  pet:{id:'pet-rehearsal', name:'麻糬', ownerId:OWNER},
  members:[], invites:[], clearedCaches:[],
  records:[{id:'rec-diary-1', kind:'diary', recordedBy:OWNER, summary:'今天曬太陽', slot:'', on:'2026-11-05'}]};
}
function validState(v){
 return !!v&&v.schema===SCHEMA&&v.version===1&&v.pet&&typeof v.pet.id==='string'&&typeof v.pet.name==='string'&&typeof v.pet.ownerId==='string'&&Array.isArray(v.members)&&Array.isArray(v.invites)&&Array.isArray(v.records)&&Array.isArray(v.clearedCaches)&&(v.viewerId===OWNER||v.viewerId===MEMBER);
}
function parse(text){if(!text)return createState();try{const v=JSON.parse(text);return validState(v)?v:createState()}catch{return createState()}}
function serialize(state){if(!validState(state))fail('預演資料不完整');return JSON.stringify(state)}
async function sha256Hex(text){
 const d=await crypto.subtle.digest('SHA-256', new TextEncoder().encode(String(text)));
 return [...new Uint8Array(d)].map(b=>b.toString(16).padStart(2,'0')).join('');
}
function isOwner(state){return state.viewerId===state.pet.ownerId}
function memberRow(state, id){return state.members.find(m=>m.memberId===id)||null}
function myRow(state){return memberRow(state, state.viewerId)}
function can(state, key){if(isOwner(state))return true;const m=myRow(state);return !!(m&&m[key]===true)}
function canSee(state, viewerId){if(!state?.pet||typeof viewerId!=='string'||!viewerId)return false;if(state.pet.ownerId===viewerId)return true;return state.members.some(m=>m.memberId===viewerId)}
function project(state, viewerId){if(!canSee(state, viewerId))return null;const copy=clone(state);copy.viewerId=viewerId;return copy}
function recorderLabel(state, recordedBy){
 if(!recordedBy)return '';
 if(recordedBy===state.viewerId)return '我';
 if(recordedBy===state.pet.ownerId)return '主照顧者';
 return memberRow(state, recordedBy)?.displayName||'家人';
}
function localOn(nowMs, input){
 if(typeof input?.on==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(input.on))return input.on;
 const d=new Date(nowMs), z=new Date(d.getTime()-d.getTimezoneOffset()*60000);return z.toISOString().slice(0,10);
}
function randomCode(rng){
 const out=[], buf=rng(64);
 for(const b of buf){if(b<ALPHABET.length*4){out.push(ALPHABET[b%ALPHABET.length]);if(out.length===28)return out.join('')}}
 return randomCode(rng);
}
function defaultRng(n){const b=new Uint8Array(n);crypto.getRandomValues(b);return b}
function assertCode(code){if(typeof code!=='string'||code.length!==28||[...code].some(ch=>!ALPHABET.includes(ch)))fail('邀請碼格式不正確')}
function nameOf(raw){const name=String(raw||'').trim();if(!name||name.length>40||/[\u0000-\u001f\u007f]/.test(name))fail('請填寫 1–40 字的稱呼');return name}
function dropAccess(state){
 const keys=['signed-photo:'+state.pet.id,'widget:'+state.pet.id];
 state.clearedCaches=[...new Set([...state.clearedCaches, ...keys])];return state;
}
async function reduce(state, action, input, nowMs){
 const cur=clone(state);if(!validState(cur))return {state:createState(), error:'預演資料已重置'};
 input=input||{};const now=Number.isFinite(nowMs)?nowMs:Date.now();
 try{
  if(action==='role'){if(input.viewerId!==OWNER&&input.viewerId!==MEMBER)fail('無法切換到這個身分');cur.viewerId=input.viewerId;return {state:cur}}
  if(action==='invite'){
   if(!isOwner(cur))fail('只有主照顧者可以邀請家人');
   if(cur.members.length>=15)fail('每隻毛孩最多 15 位家人');
   const code=input.code?input.code:randomCode(typeof input.rng==='function'?input.rng:defaultRng);assertCode(code);
   const hash=await sha256Hex(code), created=new Date(now).toISOString(), exp=new Date(now+7*864e5-6e4).toISOString();
   cur.seq+=1;cur.invites.push({id:'inv-'+cur.seq, codeHash:hash, last4:code.slice(-4), createdAt:created, expiresAt:exp, usedAt:null, usedBy:null});
   return {state:cur, code, toast:'已建立邀請。碼只顯示這一次，儲存的是雜湊。'};
  }
  if(action==='revoke'){
   if(!isOwner(cur))fail('只有主照顧者可以撤銷邀請');
   const inv=cur.invites.find(x=>x.id===input.inviteId&&!x.usedAt);if(!inv)fail('找不到這張未使用的邀請');
   cur.invites=cur.invites.filter(x=>x.id!==inv.id);return {state:cur, toast:'已撤銷邀請，這張連結不能再使用'};
  }
  if(action==='accept'){
   if(isOwner(cur))fail('這是你自己的毛孩，不需要加入');
   if(myRow(cur))fail('你已經是這隻毛孩的家人');
   if(cur.members.length>=15)fail('這隻毛孩的家人已滿 15 位');
   const name=nameOf(input.name), code=String(input.code||'');assertCode(code);
   const hash=await sha256Hex(code), inv=cur.invites.find(x=>x.codeHash===hash);
   if(!inv||inv.usedAt||Date.parse(inv.expiresAt)<now)fail('邀請已過期、已被使用或不正確，請請主照顧者重新邀請');
   inv.usedAt=new Date(now).toISOString();inv.usedBy=cur.viewerId;
   cur.members.push(blankMember(cur.viewerId, name, false));
   return {state:cur, toast:'已加入。目前只能看，新增權限由主照顧者逐項開放。'};
  }
  if(action==='perms'){
   if(!isOwner(cur))fail('只有主照顧者可以修改權限');
   const m=memberRow(cur, input.memberId);if(!m)fail('找不到這位家人，可能已退出');
   const name=String(input.displayName||'').trim();if(name.length>40)fail('稱呼最多 40 字');
   m.displayName=name;for(const k of KEYS)m[k]=input[k]===true;
   return {state:cur, toast:'已更新「'+(name||'家人')+'」的權限'};
  }
  if(action==='remove'){
   if(!isOwner(cur))fail('只有主照顧者可以移除家人');
   const m=memberRow(cur, input.memberId);if(!m)fail('找不到這位家人');
   cur.members=cur.members.filter(x=>x.memberId!==m.memberId);dropAccess(cur);
   return {state:cur, toast:'已移除。對方立即看不到這隻毛孩；對方以前記的紀錄會保留。'};
  }
  if(action==='leave'){
   if(isOwner(cur))fail('你是主照顧者，不能直接退出。請先把主照顧者移交給一位家人。紀錄會保留。');
   if(!myRow(cur))fail('找不到共享的毛孩');
   cur.members=cur.members.filter(x=>x.memberId!==cur.viewerId);dropAccess(cur);
   return {state:cur, toast:'已退出。這台裝置不再顯示這隻毛孩；你以前記的紀錄仍留在主照顧者那邊。'};
  }
  if(action==='transfer'){
   if(!isOwner(cur))fail('只有目前的主照顧者可以移交');
   const m=memberRow(cur, input.memberId);if(!m)fail('接手的人必須已經是家人');
   if(String(input.confirmName||'').trim()!==cur.pet.name)fail('毛孩名字不一致，未移交');
   const previous=cur.pet.ownerId;
   cur.invites=cur.invites.filter(x=>x.usedAt);
   cur.members=cur.members.filter(x=>x.memberId!==m.memberId);
   cur.pet={...cur.pet, ownerId:m.memberId};
   cur.members.push(blankMember(previous, '原主照顧者', true));
   return {state:cur, toast:'已移交。你現在是家人，五項新增權限都開著，之後由新主照顧者決定。紀錄與記錄者都保留。'};
  }
  if(action==='dose'){
   if(!can(cur,'can_dose'))fail('主照顧者尚未開放「吃藥打勾」權限給你');
   const on=localOn(now, input), slot='08:00';
   const existing=cur.records.find(r=>r.kind==='dose'&&r.on===on&&r.slot===slot);
   if(existing)fail(recorderLabel(cur, existing.recordedBy)+'已記錄 '+slot+' 已吃藥。沒有重複新增。請先確認，避免重複給藥。PawDays 不提供劑量建議。');
   cur.seq+=1;cur.records.push({id:'rec-'+cur.seq, kind:'dose', recordedBy:cur.viewerId, summary:slot+' 已吃藥', slot, on});
   return {state:cur, toast:'已記錄 '+slot+' 已吃藥'};
  }
  if(action==='feed'){
   if(!can(cur,'can_observe'))fail('主照顧者尚未開放「健康觀察」權限給你');
   const on=localOn(now, input);
   const existing=cur.records.find(r=>r.kind==='appetite'&&r.on===on);
   if(existing){
    if(existing.recordedBy===cur.viewerId)fail('今天你已經記錄過進食，沒有再新增。');
    fail('今天已有'+recorderLabel(cur, existing.recordedBy)+'記錄進食。沒有再新增一筆。請先確認，避免重複餵食。這只是提醒，不是餵食建議。');
   }
   cur.seq+=1;cur.records.push({id:'rec-'+cur.seq, kind:'appetite', recordedBy:cur.viewerId, summary:'記錄進食', slot:'', on});
   return {state:cur, toast:'已記錄今天的進食'};
  }
  if(action==='ownerStay')return {state:cur, notice:'你是主照顧者，不能直接離開這隻毛孩。請先把主照顧者移交給一位已加入的家人。移交後你會變成家人，之後才能退出。紀錄、照片和「誰記錄的」都會保留，不會因為移交或退出而刪除。若還沒有家人，請先邀請；不能把毛孩留在沒有主照顧者的狀態。尚未使用的邀請會在移交時作廢。'};
  return {state:cur, error:'不支援的操作'};
 }catch(e){return {state, error:e.message||'未能完成'}}
}
function foreignState(){
 const s=createState();
 s.pet={id:'pet-foreign', name:'別家的狗', ownerId:'other-owner'};
 s.viewerId=OWNER;
 s.members=[blankMember('other-member','別人', true)];
 s.invites=[{id:'inv-foreign', codeHash:'ab'.repeat(32), last4:'zzzz', createdAt:'2026-11-01T00:00:00.000Z', expiresAt:'2026-11-08T00:00:00.000Z', usedAt:null, usedBy:null}];
 s.records=[{id:'rec-foreign', kind:'dose', recordedBy:'other-member', summary:'別人的藥', slot:'08:00', on:'2026-11-05'}];
 return s;
}
function areaLegend(){return '<p class="smallprint" data-family-areas>可逐項開放：'+AREAS.map(a=>esc(a[1])).join('、')+'。剛加入時全部關閉，只能看。</p>'}
function trail(state){
 if(!canSee(state, state.viewerId))return '';
 return '<h3 class="settings-group">記錄者</h3><div data-family-trail>'+state.records.map(r=>'<p class="smallprint">'+esc(r.summary)+' · 記錄者：'+esc(recorderLabel(state, r.recordedBy))+'</p>').join('')+'</div>';
}
function hints(state){
 if(!canSee(state, state.viewerId))return '';
 const dose=state.records.find(r=>r.kind==='dose');
 const feed=state.records.find(r=>r.kind==='appetite'&&r.recordedBy!==state.viewerId);
 return (dose?'<p class="card-note" data-dose-family-hint>'+esc(recorderLabel(state, dose.recordedBy)+'已記錄 '+(dose.slot||'')+' 已吃藥。請先確認，避免重複給藥。PawDays 不提供劑量建議。')+'</p>':'')
  +(feed?'<p class="card-note" data-feed-family-hint>'+esc('今天已有'+recorderLabel(state, feed.recordedBy)+'記錄進食。請先確認，避免重複餵食。這只是提醒，不是餵食建議。')+'</p>':'');
}
function cacheNote(state){
 if(!state.clearedCaches.length)return '';
 return '<p class="smallprint" data-family-cache>已從這台預演清除暫存鍵：'+esc(state.clearedCaches.join('、'))+'。桌面小工具尚未上線，沒有小工具資料可清。正式環境的照片簽名連結仍等到期，這次沒有呼叫雲端撤銷。</p>';
}
function render(state, options){
 options=options||{};const code=options.code||'', origin=options.origin||'';
 const bits=[];
 bits.push('<div data-family-rehearsal>');
 bits.push('<div class="card-note">這是本機預演，預設關閉。資料只留在這台瀏覽器的預演紀錄，不會寫入雲端，也不會改到毛孩日子裡的毛孩、日記或用藥。</div>');
 if(options.error)bits.push('<p class="card-note form-error" data-family-rehearsal-error role="alert">'+esc(options.error)+'</p>');
 if(options.notice)bits.push('<div class="card-note" data-family-notice role="status">'+esc(options.notice)+'</div>');
 bits.push('<p class="smallprint" data-family-role>目前查看身分：'+(state.viewerId===OWNER?'原帳號':'家人裝置')+(isOwner(state)?' · 你是主照顧者':myRow(state)?' · 你是家人「'+esc(myRow(state).displayName||'家人')+'」':' · 尚未加入')+'</p>');
 bits.push('<div class="two-buttons"><button type="button" class="button secondary" data-action="familyRehearsalRole" data-id="'+OWNER+'">以原帳號查看</button><button type="button" class="button outline" data-action="familyRehearsalRole" data-id="'+MEMBER+'">以家人裝置查看</button></div>');
 const pendingJoin=state.viewerId===MEMBER&&!canSee(state, state.viewerId);
 if(!canSee(state, state.viewerId)&&!pendingJoin){
  bits.push('<div class="card-note" data-family-no-access>你目前沒有這隻毛孩的權限，所以這裡不顯示家人名單、邀請或紀錄。紀錄仍留在主照顧者那邊。</div>');
 }else if(isOwner(state)){
  bits.push('<p class="card-note">你是主照顧者。家人加入後預設只能看；下面逐項開放可以新增的內容。</p>');
  bits.push(areaLegend());
  bits.push('<button type="button" class="button wide" data-action="familyRehearsalInvite">＋ 邀請家人</button>');
  if(code)bits.push('<input class="input" readonly data-invite-link value="'+esc(origin+'#join='+code)+'" aria-label="邀請連結"><button type="button" class="button wide" data-action="familyInviteCopy">複製連結</button><p class="smallprint">連結就是鑰匙，請只傳給家人。正式加入要先登入雲端；這台預演請改按「以家人裝置查看」再加入，不會登入。</p>');
  const open=state.invites.filter(x=>!x.usedAt);
  bits.push('<h3 class="settings-group">未使用的邀請（'+open.length+'）</h3>');
  bits.push(open.length?open.map(x=>'<div class="family-member" data-family-invite="'+esc(x.id)+'"><p class="smallprint">末四碼 '+esc(x.last4)+' · '+esc(new Date(x.expiresAt).toLocaleString('zh-TW'))+' 前有效，只能用一次</p><button type="button" class="button outline wide" data-action="familyRehearsalRevoke" data-slot="'+esc(x.id)+'">撤銷這張邀請</button></div>').join(''):'<p class="smallprint" data-family-invites-empty>沒有未使用的邀請。</p>');
  bits.push('<h3 class="settings-group">家人（'+state.members.length+'/15）</h3>');
  if(!state.members.length)bits.push('<p class="smallprint" data-family-empty>還沒有家人加入。</p>');
  for(const m of state.members){
   bits.push('<form class="family-member" data-form="familyRehearsalPerms" data-member="'+esc(m.memberId)+'"><input type="hidden" name="member_id" value="'+esc(m.memberId)+'"><label class="field" for="field-name-'+esc(m.memberId)+'">稱呼</label><input class="input" id="field-name-'+esc(m.memberId)+'" name="display_name" maxlength="40" value="'+esc(m.displayName)+'"><div class="family-toggles" data-family-perms>'+AREAS.map(a=>'<label class="retention-check"><input type="checkbox" name="'+a[0]+'" value="1"'+(m[a[0]]?' checked':'')+'><span>'+esc(a[1])+'</span></label>').join('')+'</div><button class="button secondary wide" type="submit">儲存權限</button></form>');
   bits.push('<form data-form="familyRehearsalTransfer"><input type="hidden" name="member_id" value="'+esc(m.memberId)+'"><label class="field" for="field-confirm-'+esc(m.memberId)+'">移交前請輸入毛孩名字「'+esc(state.pet.name)+'」</label><input class="input" id="field-confirm-'+esc(m.memberId)+'" name="confirm_name" maxlength="60" autocomplete="off" required><button class="button danger wide" type="submit">把主照顧者移交給這位家人</button></form>');
   bits.push('<button type="button" class="button danger wide" data-action="familyRehearsalRemove" data-slot="'+esc(m.memberId)+'">移除這位家人</button>');
  }
  bits.push('<button type="button" class="button outline wide" data-action="familyRehearsalOwnerStay">主照顧者不能直接退出</button>');
 }else if(!myRow(state)){
  bits.push('<div class="card-note">你收到一個本機預演邀請。加入後可以查看紀錄；能新增哪些內容由主照顧者決定，預設只能看。</div>');
  bits.push('<form data-form="familyRehearsalJoin"><label class="field" for="field-invite-code">邀請碼</label><input class="input" id="field-invite-code" name="invite_code" required minlength="28" maxlength="28" value="'+esc(code)+'" autocomplete="off"><label class="field" for="field-display-name">主照顧者看到的你的稱呼</label><input class="input" id="field-display-name" name="display_name" maxlength="40" required placeholder="例如：媽媽"><button class="button wide" type="submit">加入</button></form>');
 }else{
  const me=myRow(state);
  bits.push('<h3 class="settings-group">主照顧者開放給你的權限</h3><ul class="family-perms-view" data-family-mine>'+AREAS.map(a=>'<li>'+(me[a[0]]?'✅ ':'— ')+esc(a[1])+'</li>').join('')+'</ul>');
  bits.push('<p class="smallprint">你只能在預演裡記錄已開放的項目。毛孩資料、藥品清單、例行照護和基金只有主照顧者能改。</p>');
  bits.push(can(state,'can_dose')?'<button type="button" class="button wide" data-action="familyRehearsalDose">記錄今天 08:00 已吃藥</button>':'<p class="smallprint" data-family-dose-off>主照顧者尚未開放「吃藥打勾」。</p>');
  bits.push(can(state,'can_observe')?'<button type="button" class="button wide" data-action="familyRehearsalFeed">記錄今天進食</button>':'<p class="smallprint" data-family-feed-off>主照顧者尚未開放「健康觀察」。</p>');
  bits.push('<button type="button" class="button danger wide" data-action="familyRehearsalLeave">退出這隻毛孩的家人共享</button>');
 }
 bits.push(trail(state));
 bits.push(hints(state));
 bits.push(cacheNote(state));
 bits.push('<button type="button" class="button outline wide" data-action="familyRehearsalOff">關閉本機預演</button></div>');
 return bits.join('');
}
return {FLAG, BOOK, CODE, OWNER, MEMBER, AREAS, SCHEMA, enabled, capture, createState, parse, serialize, sha256Hex, reduce, render, canSee, project, recorderLabel, foreignState};
});
