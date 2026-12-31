/* Claude round 25 (2026-11-18): 📋 lost-pet search log inside the existing 「🆘 緊急與走失」 sheet (PD30 R11),
   see docs/CLAUDE_ROUND_20261118B.md. No new page section, no location reading: places are words the owner types.
   Stored on this device per account and pet (pawdays-r25:<scope>). Appended after CLAUDE ROUND 24
   (node scripts/sync_claude_round25.cjs); no existing app.js line changes. */
const R25_PREFIX='pawdays-r25:',R25_MAX_LOG=200;
const R25_KINDS=[['place','🔍','找過的地方','Searched'],['poster','📣','貼海報','Posters'],['call','📞','打電話','Phone call'],['post','💬','網路貼文','Online post'],['seen','👀','目擊回報','Sighting'],['other','📝','其他','Other']];
const R25_CONTACTS=[['vet','附近動物醫院','Nearby vets'],['shelter','收容所／動保處','Shelter / animal services'],['chip','晶片登記單位','Microchip registry'],['police','派出所','Police station'],['building','管委會／里長','Building / neighbourhood office'],['group','在地社團／粉專','Local online groups']];
const R25_HOME=[['chip','確認晶片登記資料正確','Check the microchip record'],['tell','通知已聯絡的單位：已尋獲','Tell everyone you contacted it was found'],['posters','撤下海報與網路貼文','Take down posters and online posts'],['look','檢查有沒有受傷、需不需要看醫生','Check for injuries; see a vet if needed'],['tag','檢查項圈、名牌是否還在','Check collar and ID tag']];
const r25Live={confirm:'',edit:null};
function r25T(z,e){return uiCopy(z,e)}
function r25Scope(){try{return r17Scope()}catch{return 'guest'}}
function r25Str(v,n){return typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,n).join(''):''}
function r25When(v){const s=String(v||'');return /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(s)&&validDate(s.slice(0,10))?s:null}
function r25Clean(c){if(!c||typeof c!=='object')return null;const lost=r25When(c.lost_at);if(!lost)return null;
 const contacts={};for(const [k] of R25_CONTACTS){const d=c.contacts?.[k];contacts[k]=validDate(String(d||''))?d:null}
 const home={};for(const [k] of R25_HOME)home[k]=c.home?.[k]===true;
 return {id:r25Str(c.id,40)||r17Id(),lost_at:lost,last_area:r25Str(c.last_area,80),looks:r25Str(c.looks,200),contacts,contact_other:r25Str(c.contact_other,30),contact_other_on:validDate(String(c.contact_other_on||''))?c.contact_other_on:null,
  log:(Array.isArray(c.log)?c.log:[]).map(l=>({id:r25Str(l?.id,40)||r17Id(),kind:R25_KINDS.some(k=>k[0]===l?.kind)?l.kind:'other',at:r25When(l?.at),place:r25Str(l?.place,80),note:r25Str(l?.note,200),count:Number.isInteger(l?.count)&&l.count>=1&&l.count<=999?l.count:null,who:r25Str(l?.who,40)})).filter(l=>l.at).slice(-R25_MAX_LOG),
  found_at:r25When(c.found_at),found_place:r25Str(c.found_place,80),found_note:r25Str(c.found_note,200),home}}
function r25Read(){try{const raw=JSON.parse(localStorage.getItem(R25_PREFIX+r25Scope())||'null'),d={v:1,pets:{}};if(raw&&typeof raw.pets==='object'&&!Array.isArray(raw.pets))for(const [k,v] of Object.entries(raw.pets).slice(0,200))if(/^[A-Za-z0-9-]{1,80}$/.test(k)&&Array.isArray(v))d.pets[k]=v.map(r25Clean).filter(Boolean).slice(-20);return d}catch{return {v:1,pets:{}}}}
function r25Save(d){const live=new Set((meta.state.pets||[]).map(p=>p.id));for(const k of Object.keys(d.pets))if(!d.pets[k].length||(meta.mode==='guest'&&!live.has(k)))delete d.pets[k];
 try{if(Object.keys(d.pets).length)localStorage.setItem(R25_PREFIX+r25Scope(),JSON.stringify(d));else localStorage.removeItem(R25_PREFIX+r25Scope())}catch{throw Error(r25T('這台裝置的儲存空間不足，這次沒有保存','This device is out of storage; nothing was saved'))}render()}
function r25Cases(pet){return r25Read().pets[pet.id]||[]}
function r25Open(pet){return r25Cases(pet).find(c=>!c.found_at)||null}
function r25Now(){const d=new Date();return localDate(d)+'T'+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function r25Ms(at){const [d,t]=at.split('T');const [y,m,dd]=d.split('-').map(Number),[h,mi]=t.split(':').map(Number);return new Date(y,m-1,dd,h,mi).getTime()}
/* F06 elapsed time. */
function r25Span(from,to){const ms=Math.max(0,r25Ms(to)-r25Ms(from)),h=Math.floor(ms/3600000),d=Math.floor(h/24);return d?r25T(d+' 天 '+(h%24)+' 小時',d+(d===1?' day ':' days ')+(h%24)+' h'):r25T(h+' 小時 '+Math.floor(ms%3600000/60000)+' 分',h+' h '+Math.floor(ms%3600000/60000)+' min')}
function r25Fmt(at){return at.replace('T',' ')}
function r25Kind(k){return R25_KINDS.find(x=>x[0]===k)||R25_KINDS[5]}
function r25Modal(title,html){return modal(title,'<div data-no-translate data-r25-sheet>'+html+'</div>')}
function r25Back(label){return '<button type="button" class="button outline" data-action="r25Sheet">'+esc(label||r25T('← 返回協尋紀錄','← Back to the search log'))+'</button>'}

/* Entry from the existing emergency sheet. */
emergencySheet=(function(base){return function(...a){const r=base.apply(this,a);try{r25Entry()}catch(e){r17Report(e)}return r}})(emergencySheet);
function r25Entry(){const pet=currentPet(),m=document.querySelector('.modal');if(!pet||!m||m.querySelector('[data-action=r25Sheet]'))return;const c=r25Open(pet);
 const b='<button type="button" class="button outline wide" data-action="r25Sheet" data-r25-entry>'+esc(c?r25T('📋 走失協尋紀錄（協尋中 · '+r25Span(c.lost_at,r25Now())+'）','📋 Lost-pet search log (searching · '+r25Span(c.lost_at,r25Now())+')'):r25T('📋 走失協尋紀錄','📋 Lost-pet search log'))+'</button>';
 const poster=m.querySelector('[data-action=lostPoster]');if(poster)poster.insertAdjacentHTML('afterend',b);else m.querySelector('.modal-body,.sheet-body,form,div')?.insertAdjacentHTML('beforeend',b)}

/* Main sheet: open case summary, quick log buttons, contacts, timeline; or start a case; past cases (F11). */
function r25Sheet(){const pet=r17NeedPet(),cases=r25Cases(pet),c=cases.find(x=>!x.found_at),past=cases.filter(x=>x.found_at).sort((a,b)=>b.found_at.localeCompare(a.found_at));r25Live.confirm='';
 let html=r17Note('自己記下協尋過程：找過哪裡、貼了哪些海報、聯絡了誰、有沒有人看到。地點只記你打的文字，不會讀取定位；存在這台裝置。','Keep your own record of the search: places, posters, who you contacted, sightings. Places are only the words you type; no location is read. Stored on this device.');
 if(c){const seen=c.log.filter(l=>l.kind==='seen').sort((a,b)=>b.at.localeCompare(a.at))[0],posters=c.log.filter(l=>l.kind==='poster').reduce((n,l)=>n+(l.count||1),0),places=[...new Set(c.log.filter(l=>l.kind==='place'&&l.place).map(l=>l.place))];
  const done=R25_CONTACTS.filter(([k])=>c.contacts[k]).length+(c.contact_other&&c.contact_other_on?1:0),total=R25_CONTACTS.length+(c.contact_other?1:0);
  html+='<div class="r25-case" data-r25-open><p class="r25-big" data-r25-elapsed>🆘 '+esc(r25T('協尋中：已經 '+r25Span(c.lost_at,r25Now()),'Searching: '+r25Span(c.lost_at,r25Now())+' so far'))+'</p>'+
   '<p class="caption">'+esc(r25T('走失時間 '+r25Fmt(c.lost_at),'Lost '+r25Fmt(c.lost_at)))+(c.last_area?' · '+esc(r25T('最後看到：','Last seen: '))+'<span>'+esc(c.last_area)+'</span>':'')+'</p>'+
   (c.looks?'<p class="caption">'+esc(r25T('特徵：','Looks: '))+esc(c.looks)+'</p>':'')+
   '<p class="caption" data-r25-stats>'+esc(r25T('已記 '+c.log.length+' 筆 · 找過 '+places.length+' 個地方 · 貼了 '+posters+' 張海報 · 聯絡 '+done+'／'+total+' 個單位',c.log.length+(c.log.length===1?' entry':' entries')+' · '+places.length+(places.length===1?' place':' places')+' searched · '+posters+(posters===1?' poster':' posters')+' · '+done+'/'+total+' contacted'))+'</p>'+
   (seen?'<p class="r25-seen" data-r25-last-seen>👀 '+esc(r25T('最新目擊 '+r25Fmt(seen.at)+(seen.place?'：'+seen.place:''),'Latest sighting '+r25Fmt(seen.at)+(seen.place?': '+seen.place:'')))+'</p>':'')+'</div>'+
   '<p class="field">'+esc(r25T('記一筆','Log something'))+'</p><div class="r25-quick">'+R25_KINDS.map(([k,e,z,en])=>'<button type="button" class="button outline" data-action="r25Add" data-id="'+k+'">'+e+' '+esc(r25T(z,en))+'</button>').join('')+'</div>'+
   '<h4 class="r17-h">'+esc(r25T('要聯絡的單位（聯絡過就按一下記日期）','Who to contact (tap when done to note the date)'))+'</h4><div class="r25-contacts" data-r25-contacts>'+R25_CONTACTS.map(([k,z,e])=>'<button type="button" class="r17-tick" data-action="r25Contact" data-id="'+k+'" aria-pressed="'+!!c.contacts[k]+'">'+(c.contacts[k]?'✅ ':'⬜ ')+esc(r25T(z,e))+(c.contacts[k]?'<small> · '+esc(c.contacts[k])+'</small>':'')+'</button>').join('')+
   (c.contact_other?'<button type="button" class="r17-tick" data-action="r25Contact" data-id="other" aria-pressed="'+!!c.contact_other_on+'">'+(c.contact_other_on?'✅ ':'⬜ ')+esc(c.contact_other)+(c.contact_other_on?'<small> · '+esc(c.contact_other_on)+'</small>':'')+'</button>':'')+'</div>'+
   '<h4 class="r17-h">'+esc(r25T('協尋時間軸（新的在上）','Search timeline (newest first)'))+'</h4>'+
   (c.log.length?'<div class="r17-list" data-r25-log>'+c.log.slice().sort((a,b)=>b.at.localeCompare(a.at)).map(l=>{const k=r25Kind(l.kind);return '<div class="entry" data-r25-entry="'+esc(l.id)+'"><div class="entry-text"><strong>'+k[1]+' '+esc(r25T(k[2],k[3]))+(l.count?' ×'+l.count:'')+(l.place?' · '+esc(ownText(l.place)):'')+'</strong><small>'+esc(r25Fmt(l.at)+(l.who?' · '+ownText(l.who):'')+(l.note?' · '+ownNote(l.note):''))+'</small></div><button type="button" class="mini-button" data-action="r25EditLog" data-id="'+esc(l.id)+'">'+esc(r25T('編輯','Edit'))+'</button></div>'}).join('')+'</div>':'<p class="caption" data-r25-nolog>'+esc(r25T('還沒有紀錄。','Nothing logged yet.'))+'</p>')+
   '<div class="r21-pair"><button type="button" class="button outline" data-action="r25CopySummary">'+esc(r25T('📋 複製協尋貼文','📋 Copy a search post'))+'</button><button type="button" class="button outline" data-action="r25CopyAll">'+esc(r25T('📄 複製完整紀錄','📄 Copy the full log'))+'</button></div>'+
   '<label class="reminder-toggle"><span>'+esc(r25T('貼文包含「最後看到的地點」（預設不含）','Include “last seen” in the post (off by default)'))+'</span><input type="checkbox" role="switch" data-r25-area></label>'+
   '<div class="r21-pair"><button type="button" class="button outline" data-action="r25CaseEdit">'+esc(r25T('✏️ 修改案件資料','✏️ Edit case details'))+'</button><button type="button" class="button" data-action="r25Found">'+esc(r25T('🎉 已經找到了','🎉 Found!'))+'</button></div>'}
 else html+='<p class="caption" data-r25-none>'+esc(r25T('目前沒有協尋中的案件。','No open search.'))+'</p><button type="button" class="button wide" data-action="r25Start">'+esc(r25T('🆘 開始協尋紀錄','🆘 Start a search log'))+'</button>';
 if(past.length)html+='<h4 class="r17-h">'+esc(r25T('過去的案件','Past cases'))+'</h4><div class="r17-list" data-r25-past>'+past.map(x=>'<div class="entry"><div class="entry-text"><strong>'+esc(r25T('🏠 '+r25Fmt(x.found_at)+' 尋獲','🏠 Found '+r25Fmt(x.found_at)))+'</strong><small>'+esc(r25T('走失 '+r25Fmt(x.lost_at)+' · 共 '+r25Span(x.lost_at,x.found_at)+' · '+x.log.length+' 筆紀錄','Lost '+r25Fmt(x.lost_at)+' · '+r25Span(x.lost_at,x.found_at)+' · '+x.log.length+' entries'))+'</small></div><button type="button" class="mini-button" data-action="r25Home" data-id="'+esc(x.id)+'">'+esc(r25T('回家後','After'))+'</button></div>').join('')+'</div>';
 html+='<button type="button" class="button outline wide" data-action="emergencySheet">'+esc(r25T('← 回緊急與走失','← Back to emergency & lost'))+'</button>';
 return r25Modal(r25T(pet.name+' 的走失協尋紀錄',pet.name+'’s lost-pet search log'),html)}
/* F01 start / edit case. */
function r25CaseForm(edit){const pet=r17NeedPet(),c=edit?r25Open(pet):null;
 return r25Modal(r25T(c?'修改案件資料':'開始協尋紀錄',c?'Edit case details':'Start a search log'),'<form data-form="r25Case" data-edit="'+(c?'1':'')+'">'+
  '<label class="field">'+esc(r25T('走失時間','When it went missing'))+'</label><div class="r23-two"><input class="input" type="date" name="day" required min="1990-01-01" max="'+localDate()+'" value="'+esc((c?.lost_at||r25Now()).slice(0,10))+'"><input class="input" type="time" name="time" required value="'+esc((c?.lost_at||r25Now()).slice(11))+'"></div>'+
  '<label class="field">'+esc(r25T('最後看到的地方（用文字描述，例如「○○公園東側」，可略過）','Last seen (in words, e.g. “east side of the park”, optional)'))+'</label><input class="input" name="last_area" maxlength="80" autocomplete="off" value="'+esc(c?.last_area||'')+'">'+
  '<label class="field">'+esc(r25T('特徵、當時穿戴（可略過）','Looks and what it was wearing (optional)'))+'</label><input class="input" name="looks" maxlength="200" autocomplete="off" value="'+esc(c?.looks||'')+'">'+
  '<label class="field">'+esc(r25T('另外要聯絡的單位（自填，可略過）','Another place to contact (optional)'))+'</label><input class="input" name="contact_other" maxlength="30" autocomplete="off" value="'+esc(c?.contact_other||'')+'">'+
  '<div class="r21-pair">'+r25Back()+'<button type="submit" class="button">'+esc(r25T('儲存','Save'))+'</button></div></form>'+
  (c?'<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r25DelCase"'+(r25Live.confirm==='case'?' data-confirm="1"':'')+'>'+esc(r25Live.confirm==='case'?r25T('再按一次確認刪除整個案件','Tap again to delete the whole case'):r25T('刪除這個案件（例如誤開）','Delete this case (e.g. opened by mistake)'))+'</button></div>':''))}
function r25CaseSave(v,form){const pet=r17NeedPet(),d=r25Read(),list=d.pets[pet.id]||(d.pets[pet.id]=[]),edit=form.dataset.edit==='1',c=edit?list.find(x=>!x.found_at):null;
 if(!edit&&list.some(x=>!x.found_at))throw Error(r25T('已經有協尋中的案件','There is already an open search'));
 const day=String(v.day||''),time=String(v.time||'');if(!validDate(day)||day<'1990-01-01'||!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error(r25T('請填走失的日期和時間','Enter the date and time it went missing'));
 const at=day+'T'+time;if(at>r25Now())throw Error(r25T('走失時間不能是未來','The time cannot be in the future'));
 if(c&&c.log.some(l=>l.at<at))throw Error(r25T('已經有比這個時間更早的紀錄，請先檢查時間','Some entries are earlier than this time; check the time'));
 const fields={lost_at:at,last_area:r17Text(v.last_area,80,r25T('地點','the place'),false),looks:r17Text(v.looks,200,r25T('特徵','the description'),false),contact_other:r17Text(v.contact_other,30,r25T('單位','the contact'),false)};
 if(c){Object.assign(c,fields);if(!c.contact_other)c.contact_other_on=null}else{if(list.length>=20)list.shift();list.push(r25Clean({id:r17Id(),...fields,log:[],contacts:{},home:{}}))}
 r25Save(d);toast(r25T(c?'已更新案件資料':'已開始協尋紀錄，加油！',c?'Case details updated':'Search log started. Good luck!'),'success');return r25Sheet()}
/* F02/F03/F05 log form (kind-specific fields), F13 edit/delete. */
function r25LogForm(kind,id){const pet=r17NeedPet(),c=r25Open(pet);if(!c)return r25Sheet();const l=id?c.log.find(x=>x.id===id):null;if(id&&!l)return r25Sheet();const k=r25Kind(l?.kind||kind),now=l?.at||r25Now(),asking=l&&r25Live.confirm==='log:'+l.id;
 return r25Modal(k[1]+' '+r25T(k[2],k[3]),'<form data-form="r25Log" data-kind="'+k[0]+'" data-id="'+esc(l?.id||'')+'">'+
  '<label class="field">'+esc(r25T('時間','When'))+'</label><div class="r23-two"><input class="input" type="date" name="day" required min="1990-01-01" max="'+localDate()+'" value="'+esc(now.slice(0,10))+'"><input class="input" type="time" name="time" required value="'+esc(now.slice(11))+'"></div>'+
  '<label class="field">'+esc(k[0]==='call'?r25T('打給誰／哪個單位','Who you called'):k[0]==='post'?r25T('貼在哪裡（例如社團名稱）','Where you posted'):r25T('地點（文字描述）','Place (in words)'))+(k[0]==='place'||k[0]==='poster'?'':esc(r25T('（可略過）',' (optional)')))+'</label><input class="input" name="place" maxlength="80" autocomplete="off" value="'+esc(l?.place||'')+'">'+
  (k[0]==='poster'?'<label class="field">'+esc(r25T('貼了幾張','How many'))+'</label><input class="input" name="count" inputmode="numeric" pattern="[0-9]*" maxlength="3" data-no-quick value="'+(l?.count||'')+'">':'')+
  (k[0]==='seen'?'<label class="field">'+esc(r25T('誰回報的（可略過，例如「鄰居」）','Who reported it (optional, e.g. “a neighbour”)'))+'</label><input class="input" name="who" maxlength="40" autocomplete="off" value="'+esc(l?.who||'')+'">':'')+
  '<label class="field">'+esc(k[0]==='seen'?r25T('看到的情形（方向、狀態，可略過）','What they saw (direction, state; optional)'):r25T('備註（可略過）','Note (optional)'))+'</label><input class="input" name="note" maxlength="200" autocomplete="off" value="'+esc(l?.note||'')+'">'+
  '<div class="r21-pair">'+r25Back()+'<button type="submit" class="button">'+esc(r25T('儲存','Save'))+'</button></div></form>'+
  (l?'<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r25DelLog" data-id="'+esc(l.id)+'"'+(asking?' data-confirm="1"':'')+'>'+esc(asking?r25T('再按一次確認刪除','Tap again to delete'):r25T('刪除這筆','Delete this entry'))+'</button></div>':''))}
function r25LogSave(v,form){const pet=r17NeedPet(),d=r25Read(),c=(d.pets[pet.id]||[]).find(x=>!x.found_at);if(!c)throw Error(r25T('目前沒有協尋中的案件','No open search'));
 const kind=form.dataset.kind,id=form.dataset.id,day=String(v.day||''),time=String(v.time||'');if(!validDate(day)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error(r25T('請填日期和時間','Enter the date and time'));
 const at=day+'T'+time;if(at>r25Now())throw Error(r25T('時間不能是未來','The time cannot be in the future'));if(at<c.lost_at)throw Error(r25T('時間不能早於走失時間（'+r25Fmt(c.lost_at)+'）','The time cannot be before it went missing ('+r25Fmt(c.lost_at)+')'));
 const place=r17Text(v.place,80,r25T('地點','the place'),kind==='place'||kind==='poster');let count=null;
 if(kind==='poster'){const s=String(v.count||'').normalize('NFKC').trim();if(!/^\d{1,3}$/.test(s)||+s<1||+s>999)throw Error(r25T('張數請填 1～999','Posters: 1–999'));count=+s}
 const entry={id:id||r17Id(),kind,at,place,note:r17Text(v.note,200,r25T('備註','the note'),false),count,who:kind==='seen'?r17Text(v.who,40,r25T('回報人','the reporter'),false):''};
 if(id){const i=c.log.findIndex(x=>x.id===id);if(i<0)throw Error(r25T('找不到這筆紀錄','That entry no longer exists'));c.log[i]=entry}else{if(c.log.length>=R25_MAX_LOG)throw Error(r25T('紀錄已達 '+R25_MAX_LOG+' 筆','The log is full ('+R25_MAX_LOG+')'));c.log.push(entry)}
 r25Save(d);toast(r25T(id?'已更新':'已記下',id?'Updated':'Logged'),'success');return r25Sheet()}
function r25DelLog(id){if(r25Live.confirm!=='log:'+id){r25Live.confirm='log:'+id;return r25LogForm('',id)}r25Live.confirm='';const pet=r17NeedPet(),d=r25Read(),c=(d.pets[pet.id]||[]).find(x=>!x.found_at);if(c){c.log=c.log.filter(l=>l.id!==id);r25Save(d)}toast(r25T('已刪除','Deleted'),'success');return r25Sheet()}
function r25DelCase(){if(r25Live.confirm!=='case'){r25Live.confirm='case';return r25CaseForm(true)}r25Live.confirm='';const pet=r17NeedPet(),d=r25Read();d.pets[pet.id]=(d.pets[pet.id]||[]).filter(x=>x.found_at);r25Save(d);toast(r25T('已刪除案件','Case deleted'),'success');return r25Sheet()}
/* F04 contacts: one tap notes today, a second tap clears it. */
function r25Contact(k){const pet=r17NeedPet(),d=r25Read(),c=(d.pets[pet.id]||[]).find(x=>!x.found_at);if(!c)return r25Sheet();
 if(k==='other'){c.contact_other_on=c.contact_other_on?null:localDate()}else if(Object.hasOwn(c.contacts,k))c.contacts[k]=c.contacts[k]?null:localDate();r25Save(d);return r25Sheet()}
/* F07 found, F10 after-coming-home checklist. */
function r25FoundForm(){const pet=r17NeedPet(),c=r25Open(pet);if(!c)return r25Sheet();
 return r25Modal(r25T('🎉 找到了！','🎉 Found!'),'<form data-form="r25Found"><label class="field">'+esc(r25T('找到的時間','When it was found'))+'</label><div class="r23-two"><input class="input" type="date" name="day" required min="1990-01-01" max="'+localDate()+'" value="'+localDate()+'"><input class="input" type="time" name="time" required value="'+r25Now().slice(11)+'"></div>'+
  '<label class="field">'+esc(r25T('在哪裡找到（可略過）','Where (optional)'))+'</label><input class="input" name="place" maxlength="80" autocomplete="off"><label class="field">'+esc(r25T('備註（可略過）','Note (optional)'))+'</label><input class="input" name="note" maxlength="200" autocomplete="off">'+
  '<div class="r21-pair">'+r25Back()+'<button type="submit" class="button">'+esc(r25T('確認已找到','Confirm found'))+'</button></div></form>')}
function r25FoundSave(v){const pet=r17NeedPet(),d=r25Read(),c=(d.pets[pet.id]||[]).find(x=>!x.found_at);if(!c)throw Error(r25T('目前沒有協尋中的案件','No open search'));
 const day=String(v.day||''),time=String(v.time||'');if(!validDate(day)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error(r25T('請填日期和時間','Enter the date and time'));const at=day+'T'+time;
 if(at>r25Now())throw Error(r25T('時間不能是未來','The time cannot be in the future'));if(at<c.lost_at)throw Error(r25T('找到的時間不能早於走失時間','Found cannot be before it went missing'));
 c.found_at=at;c.found_place=r17Text(v.place,80,r25T('地點','the place'),false);c.found_note=r17Text(v.note,200,r25T('備註','the note'),false);r25Save(d);toast(r25T('太好了！共協尋 '+r25Span(c.lost_at,at),'Wonderful! Search took '+r25Span(c.lost_at,at)),'success');return r25HomeSheet(c.id)}
function r25HomeSheet(id){const pet=r17NeedPet(),c=r25Cases(pet).find(x=>x.id===id);if(!c)return r25Sheet();
 return r25Modal(r25T('回家後的檢查','After coming home'),'<p class="caption">'+esc(r25T('尋獲 '+r25Fmt(c.found_at)+(c.found_place?' · '+c.found_place:'')+'，共 '+r25Span(c.lost_at,c.found_at)+'。','Found '+r25Fmt(c.found_at)+(c.found_place?' · '+c.found_place:'')+', after '+r25Span(c.lost_at,c.found_at)+'.'))+'</p>'+
  '<div class="r25-contacts" data-r25-home>'+R25_HOME.map(([k,z,e])=>'<button type="button" class="r17-tick" data-action="r25HomeTick" data-id="'+esc(c.id+':'+k)+'" aria-pressed="'+c.home[k]+'">'+(c.home[k]?'✅ ':'⬜ ')+esc(r25T(z,e))+'</button>').join('')+'</div>'+
  '<p class="smallprint">'+esc(r25T('只是提醒清單，不判斷健康狀況；有任何不舒服請直接看醫生。','A reminder list only, not a health check; see a vet if anything seems wrong.'))+'</p>'+r25Back(r25T('← 返回協尋紀錄','← Back to the search log')))}
function r25HomeTick(ref){const [id,k]=String(ref).split(':'),pet=r17NeedPet(),d=r25Read(),c=(d.pets[pet.id]||[]).find(x=>x.id===id);if(c&&Object.hasOwn(c.home,k)){c.home[k]=!c.home[k];r25Save(d)}return r25HomeSheet(id)}
/* F08/F09 search post (last-seen area only when switched on; never a phone number), F15 full log. */
function r25Post(c,pet,withArea){return [r25T('【協尋】'+pet.name,'[Missing] '+pet.name),r25T('走失時間：','Missing since: ')+r25Fmt(c.lost_at),withArea&&c.last_area?r25T('最後看到：','Last seen: ')+c.last_area:'',c.looks?r25T('特徵：','Looks: ')+c.looks:'',petLine(pet)?r25T('基本資料：','About: ')+petLine(pet):'',r25T('如果看到牠，請和我聯絡（聯絡方式請自行補上）。謝謝！','If you see them, please contact me (add your contact details). Thank you!')].filter(Boolean).join('\n')}
async function r25CopySummary(){const pet=r17NeedPet(),c=r25Open(pet);if(!c)return;await r18Copy(r25Post(c,pet,!!document.querySelector('.modal [data-r25-area]')?.checked))}
async function r25CopyAll(){const pet=r17NeedPet(),c=r25Open(pet);if(!c)return;const lines=c.log.slice().sort((a,b)=>a.at.localeCompare(b.at)).map(l=>{const k=r25Kind(l.kind);return r25Fmt(l.at)+' '+r25T(k[2],k[3])+(l.count?' ×'+l.count:'')+(l.place?'：'+l.place:'')+(l.who?'（'+l.who+'）':'')+(l.note?' — '+l.note:'')});
 const contacted=R25_CONTACTS.filter(([k])=>c.contacts[k]).map(([k,z,e])=>r25T(z,e)+' '+c.contacts[k]);if(c.contact_other&&c.contact_other_on)contacted.push(c.contact_other+' '+c.contact_other_on);
 await r18Copy([r25T(pet.name+' 走失協尋紀錄',pet.name+' — lost-pet search log'),r25T('走失時間：','Missing since: ')+r25Fmt(c.lost_at)+' ('+r25Span(c.lost_at,r25Now())+')',c.last_area?r25T('最後看到：','Last seen: ')+c.last_area:'',c.looks?r25T('特徵：','Looks: ')+c.looks:'',contacted.length?r25T('已聯絡：','Contacted: ')+contacted.join(r25T('、',', ')):'','',...lines].filter((x,i)=>x!==''||i===5).join('\n'))}
/* F12 Home banner while a search is open (it disappears when found). */
function r25HomePaint(){const s=document.getElementById('screen'),pet=currentPet();if(!s||!pet||meta.tab!=='home')return;const c=r25Open(pet),old=s.querySelector('[data-r25-home-banner]');
 const key=c?pet.id+'|'+uiCopy('zh','en')+'|'+r25Span(c.lost_at,r25Now()):'';if(old&&old.dataset.key===key)return;old?.remove();if(!c)return;
 const b=document.createElement('button');b.type='button';b.className='r25-banner';b.dataset.r25HomeBanner='';b.dataset.key=key;b.dataset.action='r25Sheet';b.dataset.noTranslate='';
 b.textContent='🆘 '+r25T(pet.name+' 協尋中：已經 '+r25Span(c.lost_at,r25Now())+'（點這裡記錄）',pet.name+' is missing: '+r25Span(c.lost_at,r25Now())+' (tap to log)');s.prepend(b)}
const R25_ACTIONS={r25Sheet:()=>r25Sheet(),r25Start:()=>r25CaseForm(false),r25CaseEdit:()=>{r25Live.confirm='';return r25CaseForm(true)},r25Add:k=>{r25Live.confirm='';return r25LogForm(k,'')},r25EditLog:id=>{r25Live.confirm='';return r25LogForm('',id)},
 r25DelLog:id=>r25DelLog(id),r25DelCase:()=>r25DelCase(),r25Contact:k=>r25Contact(k),r25Found:()=>r25FoundForm(),r25Home:id=>r25HomeSheet(id),r25HomeTick:ref=>r25HomeTick(ref),r25CopySummary:()=>r25CopySummary(),r25CopyAll:()=>r25CopyAll()};
const R25_FORMS={r25Case:(v,f)=>r25CaseSave(v,f),r25Log:(v,f)=>r25LogSave(v,f),r25Found:v=>r25FoundSave(v)};
const r25BaseAction=handleAction,r25BaseSubmit=handleSubmit,r25BaseRender=render;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R25_ACTIONS,action))return R25_ACTIONS[action](id);return r25BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){const t=form?.dataset?.form;if(Object.hasOwn(R25_FORMS,t))return R25_FORMS[t](Object.fromEntries(new FormData(form)),form);return r25BaseSubmit(form,submitter)};
render=function(...args){const r=r25BaseRender.apply(this,args);try{r25HomePaint()}catch(e){r17Report(e)}return r};
(function(){if(document.getElementById('r25-css'))return;const s=document.createElement('style');s.id='r25-css';s.textContent=
 '.r25-case{border-left:6px solid var(--sup-out,#a1262b);padding:4px 0 4px 12px;margin:8px 0}.r25-case p{margin:2px 0;overflow-wrap:anywhere}.r25-big{font-size:18px;font-weight:800;color:var(--sup-out,#a1262b)}.r25-seen{font-weight:700}'+
 '.r25-quick{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:6px 0}.r25-quick .button{margin:0;min-height:48px;padding:6px 4px;white-space:normal;line-height:1.25}'+
 '.r25-contacts{display:grid;gap:6px;margin:6px 0}.r25-contacts small{font-weight:600;opacity:.85}'+
 '.r25-banner{display:block;width:100%;min-height:52px;margin:0 0 10px;padding:10px 14px;border-radius:14px;border:2px solid var(--sup-out,#a1262b);background:var(--paper,var(--bg));color:var(--sup-out,#a1262b);font:inherit;font-size:16px;font-weight:800;text-align:left;cursor:pointer;overflow-wrap:anywhere}';
 document.head.append(s)})();
try{r25HomePaint()}catch(e){}
