/* Claude round 28 (2026-11-18): owner 04:0x — long histories show five rows and fold the rest; a second check of
   every merged tool in the way the real app loads (module); then 📖 growth story (PD30 R20) inside the Memories
   tool 「📊 期間回顧」, which becomes the two-in-one 「回顧與故事」. See docs/CLAUDE_ROUND_20261118D.md.
   Appended after CLAUDE ROUND 27 (node scripts/sync_claude_round28.cjs); no existing app.js line changes. */
const R28_PREFIX='pawdays-r28:',R28_SHOW=5;
const r28Live={open:new Set(),confirm:'',chapter:'',read:false};
function r28T(z,e){return uiCopy(z,e)}

/* ---------- A. Five rows, the rest folded ---------- */
const R28_FOLDS=[['walk','活動歷史','Activity history'],['diary','回憶時間軸','Memory timeline']];
function r28FoldKey(k){return k+':'+(currentPet()?.id||'')}
function r28FoldList(kind,rows,afterNode,extra){
 if(rows.length<=R28_SHOW){for(const n of extra)n.hidden=false;return}
 const open=r28Live.open.has(r28FoldKey(kind));rows.forEach((r,i)=>{const hide=!open&&i>=R28_SHOW;r.classList.toggle('r28-folded',hide)});
 for(const n of extra){n.classList.toggle('r28-folded',!open)}
 let b=afterNode.parentNode.querySelector(':scope > [data-r28-fold="'+kind+'"]');
 if(!b){b=document.createElement('button');b.type='button';b.className='button outline wide r28-fold';b.dataset.r28Fold=kind;b.dataset.noTranslate='';afterNode.after(b)}
 else if(b.previousElementSibling!==afterNode)afterNode.after(b);
 const rest=rows.length-R28_SHOW;b.textContent=open?'▲ '+r28T('收合，只顯示最近 '+R28_SHOW+' 筆','Fold back to the latest '+R28_SHOW):'▼ '+r28T('展開其餘 '+rest+' 筆','Show the other '+rest);b.setAttribute('aria-expanded',String(open))}
function r28Fold(){const s=document.getElementById('screen');if(!s)return;
 for(const [tab,zh,en] of R28_FOLDS){if(meta.tab!==tab)continue;const head=[...s.querySelectorAll('.section-row h3')].find(h=>[zh,en].includes(h.textContent.trim()))?.closest('.section-row');if(!head)continue;
  const rows=[];let n=head.nextElementSibling,last=null;const extra=[];
  while(n&&!n.matches('.section-row,section,[data-r18-panel]')){if(n.matches('.entry')){rows.push(n);last=n}else if(n.matches('.list-more'))extra.push(n);n=n.nextElementSibling}
  if(last)r28FoldList(tab,rows,last,extra)}
 if(meta.tab==='health'){const box=s.querySelector('section.observation-history');if(box){const rows=[...box.querySelectorAll('.entry')].filter(e=>e.querySelector('[data-action=editObservation]'));
  if(rows.length){const extra=[...box.querySelectorAll('[data-action=observationMore]')];r28FoldList('obs',rows,rows.at(-1),extra);
   for(const g of box.querySelectorAll('[data-obs-hour]'))g.classList.toggle('r28-folded',[...g.querySelectorAll('.entry')].every(e=>e.classList.contains('r28-folded')))}}}}

/* ---------- B. 📖 Growth story ---------- */
function r28Key(){return R28_PREFIX+r17Scope()}
function r28Str(v,n){return typeof v==='string'?[...v.normalize('NFC').replace(/\r\n?/g,'\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g,' ').trim()].slice(0,n).join(''):''}
function r28CleanCh(x,custom){if(!x||typeof x!=='object')return null;const o={title:r28Str(x.title,30).replace(/\n/g,' '),text:r28Str(x.text,1000),emoji:r28Str(x.emoji,4).replace(/\s/g,''),hide:x.hide===true,picks:Array.isArray(x.picks)?[...new Set(x.picks.filter(p=>typeof p==='string'&&p.length<=80))].slice(0,5):[]};
 if(custom){const id=typeof x.id==='string'&&/^[\w-]{1,40}$/.test(x.id)?x.id:null,from=validDate(String(x.from||''))?x.from:null,to=validDate(String(x.to||''))?x.to:null;if(!id||!from||!to||to<from||!o.title)return null;Object.assign(o,{id,from,to})}return o}
function r28CleanPet(p){const o={base:'joined',ch:{},custom:[],health:false};if(!p||typeof p!=='object')return o;o.base=p.base==='birth'?'birth':'joined';o.health=p.health===true;
 if(p.ch&&typeof p.ch==='object')for(const [k,v] of Object.entries(p.ch)){if(!/^y\d{1,2}$|^c\d{4}$/.test(k))continue;const c=r28CleanCh(v,false);if(c)o.ch[k]=c}
 o.custom=(Array.isArray(p.custom)?p.custom:[]).map(c=>r28CleanCh(c,true)).filter(Boolean).slice(0,20);return o}
function r28Read(){try{const v=JSON.parse(localStorage.getItem(r28Key())||'null');const d={pets:{}};if(v?.pets&&typeof v.pets==='object')for(const [id,p] of Object.entries(v.pets))d.pets[id]=r28CleanPet(p);return d}catch{return {pets:{}}}}
function r28Write(d){try{localStorage.setItem(r28Key(),JSON.stringify(d))}catch{throw Error(r28T('這台裝置的儲存空間不足，沒有存到','This device is out of storage; nothing was saved'))}}
function r28Pet(pet){return r28Read().pets[pet.id]||r28CleanPet(null)}
function r28Save(pet,fn){const d=r28Read(),p=d.pets[pet.id]||r28CleanPet(null);fn(p);d.pets[pet.id]=p;r28Write(d)}
function r28Diary(pet){return (meta.state.diary_entries||[]).filter(r=>r.pet_id===pet.id&&validDate(String(r.occurred_on||''))).sort((a,b)=>a.occurred_on.localeCompare(b.occurred_on))}
function r28End(pet){return pet.profile_details?.stopped_on&&validDate(pet.profile_details.stopped_on)?pet.profile_details.stopped_on:localDate()}
/* Automatic chapters: one per year since the adoption day or birthday; without either date, one per calendar year. */
function r28Auto(pet,st){const end=r28End(pet),base=st.base==='birth'?pet.birthday:pet.joined_on,out=[];
 if(base&&validDate(base)&&base<=end){for(let k=0;k<40;k++){const from=k?addMonthsClamped(base,12*k):base;if(from>end)break;const to=addDays(addMonthsClamped(base,12*(k+1)),-1);
   out.push({key:'y'+k,from,to:to<end?to:end,label:st.base==='birth'?r28T(k===0?'出生到 1 歲':k+' 歲到 '+(k+1)+' 歲',k===0?'Birth to age 1':'Age '+k+' to '+(k+1)):r28T('來家裡第 '+(k+1)+' 年','Year '+(k+1)+' at home')})}}
 else{const days=r28Diary(pet).map(r=>r.occurred_on),first=(days[0]||end).slice(0,4);for(let y=Number(first);y<=Number(end.slice(0,4));y++)out.push({key:'c'+y,from:y+'-01-01',to:String(y)===end.slice(0,4)?end:y+'-12-31',label:r28T(y+' 年',String(y))})}
 return out}
function r28Chapters(pet){const st=r28Pet(pet),auto=r28Auto(pet,st).map(a=>{const c=st.ch[a.key]||r28CleanCh({},false);return {...a,custom:false,...c,title:c.title||a.label,emoji:c.emoji||'🐾'}});
 const custom=st.custom.map(c=>({...c,key:'x:'+c.id,custom:true,label:c.title,emoji:c.emoji||'⭐'}));return auto.concat(custom).sort((a,b)=>a.from.localeCompare(b.from)||Number(a.custom)-Number(b.custom))}
function r28Facts(pet,c,health){const inR=d=>d>=c.from&&d<=c.to,diary=r28Diary(pet).filter(r=>inR(r.occurred_on)),miles=diary.filter(r=>String(r.note).startsWith('🏅')).map(r=>r17Parts(r.note)[1]||r.note);
 const exps=r18List(r18PetView(pet),'exps').filter(x=>x.on&&inR(x.on)).map(x=>x.name),walks=(meta.state.walk_sessions||[]).filter(w=>w.pet_id===pet.id&&inR(localDate(new Date(w.started_at)))),mins=Math.round(walks.reduce((a,w)=>a+Number(w.duration_seconds||0),0)/60);
 const w=health?(meta.state.health_records||[]).filter(r=>r.pet_id===pet.id&&r.kind==='weight'&&Number(r.weight_kg)>0&&inR(r.occurred_on)).sort((a,b)=>a.occurred_on.localeCompare(b.occurred_on)):[];
 return {diary,miles,exps,walks:walks.length,mins,weight:w.length?[Number(w[0].weight_kg),Number(w.at(-1).weight_kg)]:null}}
function r28Range(c){return c.from.replace(/-/g,'/').slice(0,7)+' – '+c.to.replace(/-/g,'/').slice(0,7)}
function r28FactLine(f){return [f.diary.length?r28T(f.diary.length+' 篇日記',f.diary.length+' journal entries'):'',f.miles.length?r28T(f.miles.length+' 個里程碑',f.miles.length+' milestones'):'',f.exps.length?r28T(f.exps.length+' 個新體驗',f.exps.length+' new experiences'):'',f.walks?r28T(f.walks+' 次活動・'+f.mins+' 分鐘',f.walks+' activities · '+f.mins+' min'):'',f.weight?r28T('體重 '+f.weight[0]+' → '+f.weight[1]+' 公斤','weight '+f.weight[0]+' → '+f.weight[1]+' kg'):''].filter(Boolean).join('・')||r28T('這段期間還沒有紀錄','No records in this period yet')}
function r28Starter(pet,c,f){const parts=[r28T('這段時間（'+r28Range(c)+'），'+pet.name,'From '+r28Range(c)+', '+pet.name)];
 if(f.miles.length)parts.push(r28T('經歷了「'+f.miles.slice(0,3).join('」「')+'」',' had these firsts: '+f.miles.slice(0,3).join(', ')));
 if(f.exps.length)parts.push(r28T('第一次接觸了'+f.exps.slice(0,3).join('、'),' tried '+f.exps.slice(0,3).join(', ')+' for the first time'));
 if(f.walks)parts.push(r28T('一起活動了 '+f.walks+' 次',' and we were active together '+f.walks+' times'));
 if(parts.length===1)parts.push(r28T('……（寫下你記得的事）',' … (write what you remember)'));return parts.join(isEnglishUI()?'':'，')+(isEnglishUI()?'.':'。')}
function r28Sheet(){const pet=r17NeedPet(),st=r28Pet(pet),list=r28Chapters(pet);r28Live.confirm='';
 const seg='<div class="r17-seg" role="group" data-r28-base aria-label="'+esc(r28T('章節從哪一天開始算','Chapters start from'))+'">'+[['joined',r28T('從'+petJoinedLabel(pet)+'算起','From '+(isEnglishUI()?'the adoption day':petJoinedLabel(pet)))],['birth',r28T('從生日算起','From the birthday')]].map(([k,l])=>'<button type="button" data-action="r28Base" data-id="'+k+'" class="'+(st.base===k?'on':'')+'" aria-pressed="'+(st.base===k)+'">'+esc(l)+'</button>').join('')+'</div>';
 const card=c=>{const f=r28Facts(pet,c,st.health);return '<div class="r28-ch" data-r28-ch="'+esc(c.key)+'" data-hidden="'+c.hide+'"><div class="r28-ch-head"><strong>'+esc(c.emoji)+' '+esc(c.title)+'</strong><small>'+esc(r28Range(c))+(c.custom?r28T('・自訂章節',' · your chapter'):'')+(c.hide?r28T('・不放進故事',' · left out of the story'):'')+'</small></div>'+
  '<small class="r28-facts">'+esc(r28FactLine(f))+'</small>'+(c.text?'<p class="r28-text">'+esc(c.text.length>120?c.text.slice(0,120)+'…':c.text)+'</p>':'<p class="caption">'+esc(r28T('還沒寫內容','Nothing written yet'))+'</p>')+
  '<div class="r28-acts"><button type="button" class="button outline" data-action="r28Edit" data-id="'+esc(c.key)+'">✏️ '+esc(r28T('寫這一章','Write'))+'</button><button type="button" class="button outline" data-action="r28Hide" data-id="'+esc(c.key)+'">'+(c.hide?'👁 '+esc(r28T('放回故事','Put back')):'🙈 '+esc(r28T('不放進故事','Leave out')))+'</button></div></div>'};
 const html='<div data-r28-story>'+r17Note('依照時間把 '+pet.name+' 的日子分成幾章：每章會整理那段期間的日記、里程碑、新體驗和活動，你可以自己寫下故事、挑幾篇日記放進去，再整份複製或下載。只存在這台裝置。',pet.name+'’s days are split into chapters by time. Each chapter gathers the journal entries, milestones, new experiences and activity of that period; write the story yourself, pick a few entries, then copy or download it. Stored on this device only.')+seg+
  (list.length?'<div class="r28-list" data-r28-list>'+list.map(card).join('')+'</div>':'<p class="caption" data-r28-empty>'+esc(r28T('還沒有可以整理的日期。','No dates to build chapters from yet.'))+'</p>')+
  '<button type="button" class="button outline wide" data-action="r28Edit" data-id="new">＋ '+esc(r28T('自訂一章（例如搬家那段時間）','Add your own chapter (e.g. the moving months)'))+'</button>'+
  '<label class="r28-check"><input type="checkbox" data-r28-health'+(st.health?' checked':'')+'> '+esc(r28T('故事裡放體重變化（預設不放健康資料）','Include weight changes (health data is left out by default)'))+'</label>'+
  '<div class="r28-pair"><button type="button" class="button outline" data-action="r28Read">📖 '+esc(r28T('讀整篇故事','Read the story'))+'</button><button type="button" class="button outline" data-action="r28Copy">📋 '+esc(r28T('複製整篇','Copy it all'))+'</button></div>'+
  '<button type="button" class="button outline wide" data-action="r28Download">📥 '+esc(r28T('下載成文字檔','Download as a text file'))+'</button></div>';
 r18Live.tool='r28Story';return r17Modal(r28T('📖 '+pet.name+' 的成長故事','📖 '+pet.name+'’s story'),html+r17Back())}
function r28Find(pet,key){return r28Chapters(pet).find(c=>c.key===key)||null}
function r28Form(key){const pet=r17NeedPet(),isNew=key==='new',c=isNew?null:r28Find(pet,key);if(!isNew&&!c)return r28Sheet();r28Live.chapter=key;
 const f=c?r28Facts(pet,c,false):null,asking=c?.custom&&r28Live.confirm==='del:'+c.key,emojis=['🐾','🌱','🏠','🎉','🌈','⭐'];const em=c?.emoji||(isNew?'⭐':'🐾'),custom=!emojis.includes(em);
 const html='<form data-form="r28Ch" novalidate><input type="hidden" name="key" value="'+esc(key)+'">'+
  (c&&!c.custom?'<p class="caption">'+esc(r28T('期間：'+r28Range(c)+'。','Period: '+r28Range(c)+'.'))+'</p>':'')+
  '<label class="field">'+esc(r28T('章節名稱','Chapter title'))+'</label><input class="input" name="title" maxlength="30" value="'+esc(c?.title||'')+'" autocomplete="off">'+
  '<p class="field">'+esc(r28T('圖示','Icon'))+'</p><div class="r28-emoji" data-r28-emoji>'+emojis.map(e=>'<label class="r17-chip"><input type="radio" name="emoji" value="'+e+'"'+(em===e?' checked':'')+'><span>'+e+'</span></label>').join('')+'<label class="r17-chip"><input type="radio" name="emoji" value="__custom"'+(custom?' checked':'')+'><span>✏️ '+esc(r28T('自填','Own'))+'</span></label></div>'+
  '<input class="input" name="emoji_custom" maxlength="4" value="'+esc(custom?em:'')+'" placeholder="'+esc(r28T('自填一個表情符號','Type one emoji'))+'" autocomplete="off"'+(custom?'':' hidden')+'>'+
  (isNew||c?.custom?'<label class="field">'+esc(r28T('從哪一天','From'))+'</label><input class="input" type="date" name="from" value="'+esc(c?.from||'')+'"><label class="field">'+esc(r28T('到哪一天','To'))+'</label><input class="input" type="date" name="to" value="'+esc(c?.to||'')+'">':'')+
  '<label class="field">'+esc(r28T('這一章的故事','The story of this chapter'))+' <small data-r28-count>'+((c?.text||'').length)+'／1000</small></label><textarea class="input r28-area" name="text" maxlength="1000">'+esc(c?.text||'')+'</textarea>'+
  (c?'<button type="button" class="button outline wide" data-action="r28Starter" data-id="'+esc(c.key)+'">✨ '+esc(r28T('用紀錄幫我起個頭','Start it from the records'))+'</button>':'')+
  (f&&f.diary.length?'<p class="field">'+esc(r28T('挑幾篇日記放進這一章（最多 5 篇）','Pick journal entries for this chapter (up to 5)'))+'</p><div class="r28-picks" data-r28-picks>'+f.diary.slice(-30).reverse().map(r=>'<label class="r28-check"><input type="checkbox" name="picks" value="'+esc(r.id)+'"'+(c.picks.includes(r.id)?' checked':'')+'><span>'+esc(r.occurred_on+' '+String(r.note||'').slice(0,40))+'</span></label>').join('')+'</div>':'')+
  '<div class="r17-save-row"><button type="button" class="button outline" data-action="r28Back">← '+esc(r28T('回故事','Back to the story'))+'</button><button type="submit" class="button">'+esc(r28T('儲存','Save'))+'</button></div></form>'+
  (c?.custom?(asking?'<div class="card-note" role="alert" data-r28-confirm>'+esc(r28T('確定刪除「'+c.title+'」這一章？','Delete the chapter “'+c.title+'”?'))+'</div><button type="button" class="button danger wide" data-action="r28Del" data-id="'+esc(c.key)+'">'+esc(r28T('確定刪除','Yes, delete'))+'</button>':'<button type="button" class="button outline wide r17-del" data-action="r28Del" data-id="'+esc(c.key)+'">'+esc(r28T('刪除這一章','Delete this chapter'))+'</button>'):'');
 return r17Modal(isNew?r28T('自訂一章','Your own chapter'):r28T('寫這一章','Write this chapter'),html)}
function r28ChSave(v,form){const pet=r17NeedPet(),key=String(v.key||''),isNew=key==='new',c=isNew?null:r28Find(pet,key);if(!isNew&&!c)return r28Sheet();
 const title=r28Str(v.title,30).replace(/\n/g,' ');if((isNew||c.custom)&&!title)throw Error(r28T('請填章節名稱','Enter a chapter title'));
 let emoji=v.emoji==='__custom'?r28Str(v.emoji_custom,4).replace(/\s/g,''):String(v.emoji||'');if(v.emoji==='__custom'&&!emoji)throw Error(r28T('請自填一個表情符號，或選一個圖示','Type an emoji or choose an icon'));
 const text=r28Str(v.text,1000);if(String(v.text||'').trim().length>1000)throw Error(r28T('故事最多 1000 個字','The story can be at most 1000 characters'));
 const picks=[...form.querySelectorAll('input[name=picks]:checked')].map(i=>i.value);if(picks.length>5)throw Error(r28T('最多挑 5 篇日記','Pick at most 5 journal entries'));
 let from=null,to=null;if(isNew||c.custom){from=String(v.from||'');to=String(v.to||'');if(!validDate(from)||!validDate(to))throw Error(r28T('請選擇開始和結束日期','Choose a start and an end date'));
  if(to<from)throw Error(r28T('結束日期不能早於開始日期','The end date cannot be before the start date'));if(to>r28End(pet))throw Error(r28T('結束日期不能晚於今天','The end date cannot be after today'))}
 r28Save(pet,p=>{if(isNew)p.custom.push({id:r17Id(),title,text,emoji:emoji||'⭐',hide:false,picks,from,to});else if(c.custom)Object.assign(p.custom.find(x=>'x:'+x.id===key),{title,text,emoji,picks,from,to});
  else p.ch[key]={...(p.ch[key]||{}),title:title===c.label?'':title,text,emoji:emoji==='🐾'?'':emoji,picks,hide:c.hide}});
 toast(r28T('已儲存這一章','Chapter saved'),'success');return r28Sheet()}
function r28Hide(key){const pet=r17NeedPet(),c=r28Find(pet,key);if(!c)return;r28Save(pet,p=>{if(c.custom){const x=p.custom.find(y=>'x:'+y.id===key);if(x)x.hide=!x.hide}else p.ch[key]={...(p.ch[key]||r28CleanCh({},false)),hide:!c.hide}});
 toast(c.hide?r28T('已放回故事','Back in the story'):r28T('這一章不會放進故事','This chapter is left out of the story'),'success');return r28Sheet()}
function r28Del(key){const pet=r17NeedPet(),c=r28Find(pet,key);if(!c?.custom)return r28Sheet();if(r28Live.confirm!=='del:'+key){r28Live.confirm='del:'+key;return r28Form(key)}
 r28Save(pet,p=>{p.custom=p.custom.filter(x=>'x:'+x.id!==key)});r28Live.confirm='';toast(r28T('已刪除這一章','Chapter deleted'),'success');return r28Sheet()}
function r28StoryText(pet){const st=r28Pet(pet),list=r28Chapters(pet).filter(c=>!c.hide),diary=r28Diary(pet),L=[r28T('📖 '+pet.name+' 的成長故事','📖 '+pet.name+'’s story')];
 for(const c of list){const f=r28Facts(pet,c,st.health);L.push('',c.emoji+' '+c.title+'（'+r28Range(c)+'）');if(c.text)L.push(c.text);
  if(f.miles.length)L.push(r28T('第一次：','Firsts: ')+f.miles.join('、'));if(f.exps.length)L.push(r28T('新體驗：','New experiences: ')+f.exps.join('、'));
  if(st.health&&f.weight)L.push(r28T('體重：'+f.weight[0]+' → '+f.weight[1]+' 公斤','Weight: '+f.weight[0]+' → '+f.weight[1]+' kg'));
  for(const id of c.picks){const r=diary.find(x=>x.id===id);if(r)L.push('・'+r.occurred_on+' '+r.note)}}
 if(!list.length)L.push('',r28T('（所有章節都設成不放進故事）','(every chapter is left out)'));return L.join('\n')}
function r28ReadSheet(){const pet=r17NeedPet(),text=r28StoryText(pet);return r17Modal(r28T('📖 讀故事','📖 Read the story'),'<div class="r28-read" data-r28-read>'+text.split('\n').map(l=>l?'<p>'+esc(l)+'</p>':'').join('')+'</div><button type="button" class="button outline wide" data-action="r28Back">← '+esc(r28T('回故事','Back to the story'))+'</button>')}
function r28Download(){const pet=r17NeedPet(),url=URL.createObjectURL(new Blob(['﻿'+r28StoryText(pet)],{type:'text/plain;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='pawdays-story-'+localDate()+'.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);toast(r28T('已下載故事文字檔','Story text file downloaded'),'success')}
function r28StarterFill(key){const pet=r17NeedPet(),c=r28Find(pet,key),area=document.querySelector('.modal form[data-form=r28Ch] [name=text]');if(!c||!area)return;const t=r28Starter(pet,c,r28Facts(pet,c,false));
 area.value=area.value.trim()?(area.value.trim()+'\n'+t).slice(0,1000):t;area.dispatchEvent(new Event('input',{bubbles:true}));toast(r28T('已幫你起頭，可以再修改','A starting sentence was added; edit it as you like'),'success')}
/* The story joins 「📊 期間回顧」 as the second half of a two-in-one tile (same pattern as ROUND 26). */
R26_GROUPS.push({lead:'r17Recap',page:'diary',icon:'📊',name:['回顧與故事','Recap & story'],sub:['期間回顧和成長故事','Recap and growth story'],members:[['r17Recap','📊','期間回顧','Recap','r17RecapSheet'],['r28Story','📖','成長故事','Story','r28Sheet']]});
r17RecapSheet=r26Wrap(r17RecapSheet,'r17Recap');r28Sheet=r26Wrap(r28Sheet,'r28Story');
R18_PLACE.r28Story='diary';
const R28_ACTIONS={r28Story:()=>r28Sheet(),r28Base:id=>{const pet=r17NeedPet();r28Save(pet,p=>{p.base=id==='birth'?'birth':'joined'});return r28Sheet()},r28Edit:id=>{r28Live.confirm='';return r28Form(id)},r28Back:()=>r28Sheet(),
 r28Hide:id=>r28Hide(id),r28Del:id=>r28Del(id),r28Read:()=>r28ReadSheet(),r28Copy:()=>r18Copy(r28StoryText(r17NeedPet())),r28Download:()=>r28Download(),r28Starter:id=>r28StarterFill(id)};
const R28_FORMS={r28Ch:(v,f)=>r28ChSave(v,f)};
const r28BaseAction=handleAction,r28BaseSubmit=handleSubmit,r28BaseRender=render;
handleAction=async function(action,id,...rest){if(action==='r28Fold'){const k=r28FoldKey(id);if(r28Live.open.has(k))r28Live.open.delete(k);else r28Live.open.add(k);r28Fold();return}
 if(Object.hasOwn(R28_ACTIONS,action))return R28_ACTIONS[action](id);return r28BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){const t=form?.dataset?.form;if(Object.hasOwn(R28_FORMS,t))return R28_FORMS[t](Object.fromEntries(new FormData(form)),form);return r28BaseSubmit(form,submitter)};
render=function(...args){const r=r28BaseRender.apply(this,args);try{r28Fold()}catch(e){r17Report(e)}return r};
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-r28-fold]');if(!b)return;e.preventDefault();e.stopPropagation();handleAction('r28Fold',b.dataset.r28Fold)},true);
document.addEventListener('change',e=>{const t=e.target;if(t?.matches?.('.modal [data-r28-health]')){try{const pet=r17NeedPet();r28Save(pet,p=>{p.health=t.checked});r28Sheet()}catch(err){t.checked=!t.checked;toast(err.message,'error')}}
 if(t?.matches?.('.modal form[data-form=r28Ch] input[name=emoji]')){const c=t.form.querySelector('[name=emoji_custom]');if(c)c.hidden=t.value!=='__custom'}
 if(t?.matches?.('.modal form[data-form=r28Ch] input[name=picks]')&&t.checked&&t.form.querySelectorAll('input[name=picks]:checked').length>5){t.checked=false;toast(r28T('最多挑 5 篇日記','Pick at most 5 journal entries'),'warning')}});
document.addEventListener('input',e=>{const t=e.target;if(t?.matches?.('.modal form[data-form=r28Ch] [name=text]')){const n=t.form.querySelector('[data-r28-count]');if(n)n.textContent=t.value.length+'／1000'}});
(function(){if(document.getElementById('r28-css'))return;const s=document.createElement('style');s.id='r28-css';s.textContent=
 '.r28-folded{display:none!important}.r28-fold{margin-top:6px}'+
 /* the fold button keeps the floating 「＋記一筆」 column (56px + 12px) clear, like the home task-more button, so the FAB never covers it */
 'html[data-pd-fab] #screen .r28-fold.r28-fold{width:calc(100% - 68px);max-width:calc(100% - 68px)}'+
 '.r28-list{display:grid;gap:10px;margin:8px 0}.r28-ch{display:grid;gap:6px;padding:10px 12px;border-radius:14px;background:var(--bg)}.r28-ch[data-hidden=true]{opacity:.75}.r28-ch-head{display:grid;gap:2px;overflow-wrap:anywhere}.r28-ch-head small,.r28-facts{color:var(--muted)}.r28-text{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}'+
 '.r28-acts,.r28-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.r28-acts .button,.r28-pair .button{margin:0;min-height:44px;white-space:normal;line-height:1.2}.r28-pair{margin:8px 0}'+
 '.r28-check{display:flex;gap:10px;align-items:center;min-height:44px;margin:4px 0;overflow-wrap:anywhere}.r28-check input{width:22px;height:22px;flex:none}'+
 '.r28-emoji{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:4px 0 8px}.r28-area{min-height:160px;resize:vertical;line-height:1.5}.r28-picks{display:grid;gap:2px;margin:4px 0 8px}'+
 '.r28-read p{margin:0 0 8px;white-space:pre-wrap;overflow-wrap:anywhere}';
 document.head.append(s)})();
try{r28Fold()}catch(e){}
