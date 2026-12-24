/* Claude round 27 (2026-11-18): 🔐 who helps with which pet and what they may receive (PD30 R12), built into the
   existing 「☎️ 醫院電話」 contacts (no new tile, the clinic list is not replaced). Per contact, on this device:
   which pets, what they are trusted with, an optional vet-decision ceiling and end date, what a copied data card
   may contain, a note for them, when you last contacted them, and archiving. See docs/CLAUDE_ROUND_20261118C.md.
   Appended after CLAUDE ROUND 26 (node scripts/sync_claude_round27.cjs); no existing app.js line changes. */
const R27_PREFIX='pawdays-r27:';
const R27_ROLES=[['pickup','🚗','可以接送','Can pick up'],['key','🔑','有家裡鑰匙','Has a house key'],['feed','🍚','可以餵食','Can feed'],['meds','💊','照紀錄給藥','Gives medicine as recorded'],['vet','🏥','可代為決定就醫','May decide on vet care']];
const R27_SHARE=[['basic','基本資料（名字、品種、年齡、注意事項）','Basics (name, breed, age, cautions)'],['chip','晶片號碼','Microchip number'],['meds','用藥紀錄（照你填的）','Medicines (as you recorded them)'],['vet','動物醫院電話','Vet clinic numbers'],['sos','⭐ 緊急聯絡人','⭐ Emergency contacts'],['msg','給他的話','Your note to them']];
const r27Live={only:false};
function r27T(z,e){return uiCopy(z,e)}
function r27Key(){return R27_PREFIX+r17Scope()}
function r27Str(v,n){return typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,n).join(''):''}
function r27Clean(x){if(!x||typeof x!=='object'||Array.isArray(x))return null;
 const pets=Array.isArray(x.pets)?[...new Set(x.pets.filter(p=>typeof p==='string'&&p.length<=80))].slice(0,30):[];
 const roles=Array.isArray(x.roles)?R27_ROLES.map(r=>r[0]).filter(k=>x.roles.includes(k)):[];
 const share=Array.isArray(x.share)?R27_SHARE.map(r=>r[0]).filter(k=>x.share.includes(k)):['basic'];
 const limit=Number.isSafeInteger(x.limit)&&x.limit>=100&&x.limit<=1000000000&&roles.includes('vet')?x.limit:null;
 return {pets,roles,role_other:r27Str(x.role_other,20),limit,cur:limit&&['TWD','USD'].includes(x.cur)?x.cur:null,until:validDate(String(x.until||''))?x.until:'',share,msg:r27Str(x.msg,200),last:validDate(String(x.last||''))?x.last:'',archived:x.archived===true}}
function r27Read(){let v=null;try{v=JSON.parse(localStorage.getItem(r27Key())||'null')}catch{}const out={c:{},only:false};if(!v||typeof v!=='object')return out;
 out.only=v.only===true;if(v.c&&typeof v.c==='object')for(const [id,x] of Object.entries(v.c)){const c=r27Clean(x);if(c&&/^[\w-]{1,40}$/.test(id))out.c[id]=c}return out}
function r27Write(d){const ids=new Set(r17Read().contacts.map(c=>c.id));for(const id of Object.keys(d.c))if(!ids.has(id))delete d.c[id];
 try{localStorage.setItem(r27Key(),JSON.stringify(d))}catch{throw Error(r27T('這台裝置的儲存空間不足，沒有存到','This device is out of storage; nothing was saved'))}}
function r27Of(d,id){return d.c[id]||r27Clean({})}
function r27For(x,pet){return !x.pets.length||x.pets.includes(pet.id)}
function r27Expired(x){return !!x.until&&x.until<localDate()}
function r27RoleText(x){return R27_ROLES.filter(r=>x.roles.includes(r[0])).map(r=>r27T(r[2],r[3])).concat(x.role_other?[x.role_other]:[])}
function r27Md(day){if(!isEnglishUI())return mdText(day);const [y,m,d]=day.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})}
function r27Ago(day){const n=dayNumber(localDate())-dayNumber(day);return n<=0?r27T('今天','today'):r27T(n+' 天前',n+(n===1?' day ago':' days ago'))}

/* F01–F07: the contact form gets a folded 「🔐 授權與分享」 section. */
function r27Fields(id){const d=r27Read(),x=id?r27Of(d,id):r27Clean({}),pets=meta.state.pets||[],cur=petCurrency(currentPet());
 const box=(name,value,label,on)=>'<label class="r27-check"><input type="checkbox" name="'+name+'" value="'+esc(value)+'"'+(on?' checked':'')+'><span>'+label+'</span></label>';
 const filled=x.pets.length||x.roles.length||x.role_other||x.until||x.msg||x.share.join()!=='basic';
 return '<details class="r27-fold" data-r27-auth'+(filled?' open':'')+'><summary>🔐 '+esc(r27T('授權與分享（可不填）','Trust and sharing (optional)'))+'</summary>'+
  '<p class="caption">'+esc(r27T('只存在這台裝置，用來整理誰負責哪隻毛孩、可以做什麼，以及複製「資料卡」時要放哪些內容。','Stored on this device only: who helps with which pet, what they may do, and what a copied data card contains.'))+'</p>'+
  '<p class="field">'+esc(r27T('負責哪些毛孩（都不勾＝全部）','Which pets (none ticked = all)'))+'</p><div class="r27-checks" data-r27-pets>'+pets.map(p=>box('r27_pets',p.id,esc(ownText(p.name)),x.pets.includes(p.id))).join('')+'</div>'+
  '<p class="field">'+esc(r27T('可以做的事（可複選，再點一下取消）','Trusted with (tick any; tap again to untick)'))+'</p><div class="r27-checks" data-r27-roles>'+R27_ROLES.map(([k,e,zh,en])=>box('r27_roles',k,e+' '+esc(r27T(zh,en)),x.roles.includes(k))).join('')+'</div>'+
  '<label class="field" for="r27-auth-role-other">✏️ '+esc(r27T('自填一項（可略過）','Your own item (optional)'))+'</label><input class="input" id="r27-auth-role-other" name="r27_role_other" maxlength="20" value="'+esc(x.role_other)+'" autocomplete="off">'+
  '<label class="field" for="r27-auth-limit">'+esc(r27T('就醫決定金額上限（'+cur+'，可略過）','Vet decision limit ('+cur+', optional)'))+'</label><input class="input" id="r27-auth-limit" name="r27_limit" inputmode="numeric" data-no-quick maxlength="9" value="'+esc(x.limit?String(x.limit/100):'')+'" autocomplete="off">'+
  '<label class="field" for="r27-auth-until">'+esc(r27T('授權到哪一天（可略過）','Trusted until (optional)'))+'</label><input class="input" id="r27-auth-until" type="date" name="r27_until" value="'+esc(x.until)+'">'+
  '<p class="field">'+esc(r27T('複製資料卡時可以放的內容','What a copied data card may contain'))+'</p><div class="r27-checks" data-r27-share>'+R27_SHARE.map(([k,zh,en])=>box('r27_share',k,esc(r27T(zh,en)),x.share.includes(k))).join('')+'</div>'+
  '<label class="field" for="r27-auth-message">'+esc(r27T('給他的話（可略過），例如散步習慣、怕什麼','A note to them (optional), e.g. walking habits, fears'))+'</label><input class="input" id="r27-auth-message" name="r27_msg" maxlength="200" value="'+esc(x.msg)+'" autocomplete="off">'+
  '</details>'}
const r27BaseForm=r17ContactForm;
r17ContactForm=function(id,...rest){const r=r27BaseForm.call(this,id,...rest);try{const f=document.querySelector('.modal form[data-form=r17Contact]');if(f&&!f.querySelector('[data-r27-auth]')){const sub=f.querySelector('button[type=submit]');sub.insertAdjacentHTML('beforebegin',r27Fields(id||''))}}catch(e){r17Report(e)}return r};
function r27FromForm(form,old){const all=n=>[...form.querySelectorAll('input[name='+n+']:checked')].map(i=>i.value),val=n=>String(form.elements[n]?.value||'').normalize('NFKC').trim();
 const roles=all('r27_roles'),share=all('r27_share'),limitRaw=val('r27_limit'),until=val('r27_until'),msg=r27Str(form.elements.r27_msg?.value||'',200),other=val('r27_role_other');
 if(other.length>20)throw Error(r27T('自填項目最多 20 個字','Your own item can be at most 20 characters'));
 let limit=null;if(limitRaw){if(!/^\d{1,7}$/.test(limitRaw)||Number(limitRaw)<1)throw Error(r27T('就醫金額上限請填 1 到 9999999 的整數','Enter a whole vet decision limit from 1 to 9999999'));
  if(!roles.includes('vet'))throw Error(r27T('要填就醫金額上限，請先勾選「可代為決定就醫」','Tick “May decide on vet care” to set a vet decision limit'));limit=Number(limitRaw)*100}
 if(until&&!validDate(until))throw Error(r27T('授權日期不正確','The trusted-until date is not valid'));
 if(until&&until!==old.until&&until<localDate())throw Error(r27T('授權日期不能早於今天','The trusted-until date cannot be before today'));
 if(share.includes('msg')&&!msg)throw Error(r27T('勾了「給他的話」，請填寫內容或取消勾選','You ticked “Your note to them”; write the note or untick it'));
 const pets=all('r27_pets').filter(id=>(meta.state.pets||[]).some(p=>p.id===id));
 return {pets,roles,role_other:other,limit,cur:limit?petCurrency(currentPet()):null,until,share,msg}}
/* F14: deleting a contact also removes its trust data. */
const r27BaseDel=r17ContactDelNow;
r17ContactDelNow=function(id,...rest){const r=r27BaseDel.call(this,id,...rest);try{if(!r17Read().contacts.some(c=>c.id===id)){const d=r27Read();if(d.c[id]){delete d.c[id];r27Write(d)}}}catch(e){r17Report(e)}return r};

/* F08–F13: list decorations. */
function r27Badges(x,pet){const parts=[],roles=r27RoleText(x);if(roles.length)parts.push('🔐 '+roles.join('、'));
 if(x.limit)parts.push(r27T('就醫上限 ','Vet limit ')+formatMoney(x.limit,x.cur||'TWD'));
 if(x.pets.length){const names=x.pets.map(id=>(meta.state.pets||[]).find(p=>p.id===id)?.name).filter(Boolean);if(names.length)parts.push(r27T('負責：','Helps with: ')+names.join('、'))}
 if(x.until)parts.push(r27Expired(x)?'⛔ '+r27T('授權已在 '+r27Md(x.until)+' 到期','Trust ended on '+r27Md(x.until)):r27T('授權到 '+r27Md(x.until),'Trusted until '+r27Md(x.until)));
 if(x.last)parts.push(r27T('上次聯絡 ','Last contacted ')+r27Ago(x.last));return parts}
const r27BaseSheet=r17ContactsSheet;
r17ContactsSheet=function(...args){const r=r27BaseSheet.apply(this,args);try{r27Decorate()}catch(e){r17Report(e)}return r};
function r27Decorate(){const host=document.querySelector('.modal [data-r17-sheet]'),list=host?.querySelector('[data-r17-contacts]');if(!host)return;const pet=currentPet(),d=r27Read();
 if(list&&!host.querySelector('[data-r27-only]'))list.insertAdjacentHTML('beforebegin','<label class="r27-only"><input type="checkbox" data-r27-only'+(d.only?' checked':'')+'> '+esc(r27T('只看負責 '+pet.name+' 的人','Only people who help with '+pet.name))+'</label>');
 const archived=[];let hidden=0;
 for(const row of host.querySelectorAll('[data-r17-contact]')){const id=row.dataset.r17Contact,x=r27Of(d,id),text=row.querySelector('.r17-contact-text');
  if(!row.querySelector('[data-r27-badges]')){const b=r27Badges(x,pet);if(b.length)text.insertAdjacentHTML('beforeend','<small class="r27-badges" data-r27-badges data-expired="'+r27Expired(x)+'">'+b.map(esc).join(' · ')+'</small>')}
  if(!row.querySelector('[data-r27-acts]'))row.insertAdjacentHTML('beforeend','<div class="r27-acts" data-r27-acts><button type="button" class="button outline" data-action="r27Card" data-id="'+esc(id)+'">📋 '+esc(r27T('資料卡','Data card'))+'</button><button type="button" class="button outline" data-action="r27Touch" data-id="'+esc(id)+'">✅ '+esc(r27T('今天聯絡過','Contacted today'))+'</button><button type="button" class="button outline" data-action="r27Archive" data-id="'+esc(id)+'">'+(x.archived?'↩️ '+esc(r27T('取消封存','Unarchive')):'📦 '+esc(r27T('封存','Archive')))+'</button></div>');
  if(x.archived)archived.push(row);else if(d.only&&!r27For(x,pet)){row.hidden=true;row.style.display='none';hidden++}}
 if(list&&archived.length&&!host.querySelector('[data-r27-archived]')){const det=document.createElement('details');det.className='r27-fold';det.dataset.r27Archived='';det.innerHTML='<summary>📦 '+esc(r27T('已封存 '+archived.length+' 位（不再聯絡）','Archived: '+archived.length+' (no longer in touch)'))+'</summary>';const inner=document.createElement('div');inner.className='r17-list';inner.append(...archived);det.append(inner);list.after(det)}
 if(list&&hidden&&!host.querySelector('[data-r27-hidden]'))list.insertAdjacentHTML('beforeend','<p class="caption" data-r27-hidden>'+esc(r27T('另有 '+hidden+' 位沒有負責 '+pet.name+'，已先隱藏。',hidden+' more do not help with '+pet.name+' and are hidden.'))+'</p>');
 const copyAll=host.querySelector('[data-action=r17ContactsCopyAll]');if(copyAll&&!host.querySelector('[data-action=r27Auth]'))copyAll.insertAdjacentHTML('afterend','<button type="button" class="button outline wide" data-action="r27Auth">📄 '+esc(r27T('複製 '+pet.name+' 的照顧授權說明','Copy '+pet.name+'’s care authorisation note'))+'</button>')}
function r27Contact(id){return r17Read().contacts.find(c=>c.id===id)||null}
function r27CardText(c,x,pet){const L=[],sec=k=>x.share.includes(k),today=localDate();
 L.push(r27T('給 '+c.name+' 的 '+pet.name+' 資料（'+today+'）',pet.name+' — notes for '+c.name+' ('+today+')'));
 if(sec('basic')){L.push('','【'+r27T('基本資料','Basics')+'】',pet.name+(petLine(pet)?' · '+petLine(pet):''));if(pet.allergies)L.push(r27T('注意：','Caution: ')+pet.allergies)}
 if(sec('chip')){const chip=pet.profile_details?.emergency?.chip||pet.microchip_no||'';L.push('','【'+r27T('晶片號碼','Microchip')+'】',chip||r27T('（還沒填）','(not filled in)'))}
 if(sec('meds')){const meds=(meta.state.medications||[]).filter(m=>m.pet_id===pet.id&&m.active);L.push('','【'+r27T('用藥紀錄（照飼主填的，不是用藥建議）','Medicines (as the owner recorded them; not dosing advice)')+'】');
  if(meds.length)for(const m of meds){let t='';try{t=medScheduleText(m)}catch{}L.push('・'+m.name+(m.dose?' '+m.dose:'')+(t?'（'+t+'）':''))}else L.push(r27T('目前沒有用藥','No current medicines'))}
 const others=r17Read().contacts.filter(o=>o.id!==c.id&&!r27Of(r27Read(),o.id).archived);
 if(sec('vet')){const vets=others.filter(o=>/醫院|急診|vet|clinic|emergency/i.test(o.kind));L.push('','【'+r27T('動物醫院','Vet clinics')+'】');L.push(...(vets.length?vets.map(o=>'・'+o.name+(o.h24?r27T('（24 小時）',' (24 hours)'):'')+' '+o.phone):[r27T('（還沒填）','(none yet)')]))}
 if(sec('sos')){const s=others.filter(o=>o.star);L.push('','【'+r27T('緊急聯絡人','Emergency contacts')+'】');L.push(...(s.length?s.map(o=>'・'+o.name+' '+o.phone):[r27T('（還沒有 ⭐ 聯絡人）','(no ⭐ contacts yet)')]))}
 if(sec('msg')&&x.msg)L.push('','【'+r27T('給你的話','A note for you')+'】',x.msg);
 const roles=r27RoleText(x);if(roles.length){L.push('','【'+r27T('你可以','You may')+'】',roles.join('、')+(x.limit?r27T('；就醫決定上限 ','; vet decisions up to ')+formatMoney(x.limit,x.cur||'TWD'):'')+(x.until?(r27Expired(x)?r27T('（授權已於 '+x.until+' 到期）',' (this ended on '+x.until+')'):r27T('（到 '+x.until+'）',' (until '+x.until+')')):''))}
 return L.join('\n')}
async function r27Card(id){const pet=r17NeedPet(),c=r27Contact(id);if(!c)return;const x=r27Of(r27Read(),id);
 if(!r27For(x,pet))throw Error(r27T('「'+c.name+'」沒有負責 '+pet.name+'；要分享，請先在授權裡勾選這隻毛孩','“'+c.name+'” does not help with '+pet.name+'; tick this pet in their trust settings first'));
 if(!x.share.length)throw Error(r27T('「'+c.name+'」的分享內容都沒勾，沒有東西可以複製','Nothing is ticked to share with “'+c.name+'”'));
 await r18Copy(r27CardText(c,x,pet))}
function r27Touch(id){const c=r27Contact(id);if(!c)return;const d=r27Read(),x=r27Of(d,id);x.last=localDate();d.c[id]=x;r27Write(d);toast(r27T('已記下今天聯絡過 '+c.name,'Noted: contacted '+c.name+' today'),'success');return r17ContactsSheet()}
function r27Archive(id){const c=r27Contact(id);if(!c)return;const d=r27Read(),x=r27Of(d,id);x.archived=!x.archived;d.c[id]=x;r27Write(d);toast(x.archived?r27T('已封存「'+c.name+'」，放在清單最下面','Archived “'+c.name+'”; it is at the bottom of the list'):r27T('已取消封存「'+c.name+'」','“'+c.name+'” is back in the list'),'success');return r17ContactsSheet()}
async function r27Auth(){const pet=r17NeedPet(),d=r27Read(),people=r17Read().contacts.map(c=>[c,r27Of(d,c.id)]).filter(([c,x])=>!x.archived&&r27For(x,pet)&&(x.roles.length||x.role_other));
 if(!people.length)throw Error(r27T('還沒有人被授權照顧 '+pet.name+'；請在聯絡人的「🔐 授權與分享」勾選','Nobody is trusted with '+pet.name+' yet; tick items under “🔐 Trust and sharing” on a contact'));
 const lines=[r27T(pet.name+' 照顧授權說明（'+localDate()+'）',pet.name+' — care authorisation note ('+localDate()+')'),''];
 for(const [c,x] of people)lines.push('・'+c.name+'（'+c.phone+'）：'+r27RoleText(x).join('、')+(x.limit?r27T('；就醫決定上限 ','; vet decisions up to ')+formatMoney(x.limit,x.cur||'TWD'):'')+(x.until?(r27Expired(x)?r27T('；已於 '+x.until+' 到期','; ended '+x.until):r27T('；到 '+x.until,'; until '+x.until)):''));
 lines.push('',r27T('這是飼主自己整理的說明，不是法律文件。','Written by the owner for convenience; not a legal document.'));await r18Copy(lines.join('\n'))}
/* F15: the 🆘 sheet lists the people to call right away. */
function r27Sos(){const m=document.querySelector('.modal');if(!m||m.querySelector('[data-r27-sos]'))return;const anchor=m.querySelector('[data-action=emergencyCard]');if(!anchor)return;const pet=currentPet();if(!pet)return;const d=r27Read();
 const people=r17Read().contacts.filter(c=>{const x=r27Of(d,c.id);return !x.archived&&r27For(x,pet)&&(c.star||x.roles.includes('pickup')||x.roles.includes('vet'))&&!r27Expired(x)}).sort((a,b)=>Number(b.star)-Number(a.star)).slice(0,6);if(!people.length)return;
 anchor.insertAdjacentHTML('beforebegin','<div class="r27-sos" data-r27-sos data-no-translate><p class="field">☎️ '+esc(r27T('可以馬上聯絡的人','People to call right away'))+'</p>'+people.map(c=>{const x=r27Of(d,c.id),why=[c.star?'⭐':'',...R27_ROLES.filter(r=>['pickup','vet'].includes(r[0])&&x.roles.includes(r[0])).map(r=>r[1])].filter(Boolean).join(' ');
  return '<a class="button outline wide r27-call" href="tel:'+esc(c.phone.replace(/[^0-9+#]/g,''))+'" data-r27-call>📞 '+esc(ownText(c.name))+(why?' · '+esc(why):'')+'</a>'}).join('')+'</div>')}
emergencySheet=(function(base){return function(...a){const r=base.apply(this,a);try{r27Sos()}catch(e){r17Report(e)}return r}})(emergencySheet);

const R27_ACTIONS={r27Card:id=>r27Card(id),r27Touch:id=>r27Touch(id),r27Archive:id=>r27Archive(id),r27Auth:()=>r27Auth()};
const r27BaseAction=handleAction,r27BaseSubmit=handleSubmit;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R27_ACTIONS,action))return R27_ACTIONS[action](id);return r27BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){
 if(form?.dataset?.form==='r17Contact'&&form.querySelector('[data-r27-auth]')){const before=new Set(r17Read().contacts.map(c=>c.id)),given=String(form.elements.id?.value||''),d0=r27Read(),extra=r27FromForm(form,r27Of(d0,given));
  const r=await r27BaseSubmit(form,submitter),after=r17Read().contacts,id=given&&after.some(c=>c.id===given)?given:after.find(c=>!before.has(c.id))?.id;
  const blank=!extra.pets.length&&!extra.roles.length&&!extra.role_other&&!extra.limit&&!extra.until&&!extra.msg&&extra.share.join()==='basic';
  if(id&&!(blank&&!r27Read().c[id])){const d=r27Read(),old=r27Of(d,id);d.c[id]={...old,...extra};r27Write(d);if(document.querySelector('.modal [data-r17-contacts],.modal [data-r17-sheet]'))r27Decorate()}return r}
 return r27BaseSubmit(form,submitter)};
document.addEventListener('change',e=>{const t=e.target;if(!t?.matches?.('.modal [data-r27-only]'))return;try{const d=r27Read();d.only=t.checked;r27Write(d);r17ContactsSheet()}catch(err){toast(err.message,'error')}});
(function(){if(document.getElementById('r27-css'))return;const s=document.createElement('style');s.id='r27-css';s.textContent=
 '.r27-fold{margin:10px 0}.r27-fold>summary{display:flex;align-items:center;min-height:44px;font-weight:700;cursor:pointer}'+
 '.r27-checks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin:4px 0 8px}.r27-check{display:flex;gap:8px;align-items:center;min-height:44px;padding:4px 8px;border-radius:12px;background:var(--bg);overflow-wrap:anywhere}.r27-check input{width:22px;height:22px;flex:none}'+
 '.r27-badges{display:block;color:var(--ink)!important;font-weight:600}.r27-badges[data-expired=true]{color:var(--sup-out,#a1262b)!important}'+
 '.r27-acts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:6px;width:100%}.r27-acts .button{margin:0;min-height:44px;padding:4px 2px;white-space:normal;line-height:1.2;font-size:14px}'+
 '.r27-only{display:flex;gap:10px;align-items:center;min-height:44px;margin:6px 0}.r27-only input{width:22px;height:22px;flex:none}'+
 '.r27-sos{margin:8px 0}.r27-call{display:flex;align-items:center;justify-content:center;min-height:48px;text-decoration:none;white-space:normal}';
 document.head.append(s)})();
