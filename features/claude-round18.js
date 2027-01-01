/* Claude round 18 (2026-11-17): everyday owner tools kept on this device, see docs/CLAUDE_ROUND_20261117B.md and
   docs/CLAUDE_ROUND_20261117C.md. Owner direction 2026-11-17: tools that belong to Health, Activity or Memories are
   offered on those pages; only the rest stays in the care toolbox; the cleaning log was removed as too fussy.
   Hooked by wrapping render/handleAction/handleSubmit after the round-17 block, so no existing app.js line changes.
   It reuses the round-17 helpers and CSS (r17Text, r17Num, r17Chip, .r17-tiles …), so this block must stay after
   CLAUDE ROUND 17 (node scripts/sync_claude_round18.cjs).
   Everything here stays on this device in one scoped localStorage key; one export/import covers it and the round-17 lists.
   Informational only: nothing here judges health, ranks a pet or suggests food, doses or products. */
const R18_PREFIX='pawdays-r18:';
const R18_L={notes:{max:30,len:40,key:'title'},wish:{max:40,len:40,key:'name'},likes:{max:60,len:40,key:'text'},sizes:{max:12,len:20,key:'part'},places:{max:40,len:40,key:'item'},
 pals:{max:30,len:40,key:'name'},exps:{max:60,len:40,key:'name'},ideas:{max:40,len:40,key:'text'},costs:{max:20,len:40,key:'name'},timers:{max:8,len:20,key:'name'}};
const R18_DEFAULTS={
 exps:[['吸塵器的聲音','Vacuum cleaner noise'],['吹風機','Hair dryer'],['搭車','Car ride'],['搭電梯','Lift ride'],['下雨天出門','Going out in the rain'],['陌生人','Strangers'],['小朋友','Children'],['其他狗狗','Other dogs'],['其他貓咪','Other cats'],['動物醫院','Vet clinic'],['美容院','Groomer'],['打雷或鞭炮聲','Thunder or fireworks']],
 ideas:[['丟球','Fetch'],['拔河','Tug'],['躲貓貓','Hide and seek'],['嗅聞尋寶','Sniff and search'],['逗貓棒','Wand toy'],['紙箱探險','Cardboard box']]};
const r18Live={confirm:'',pick:'',timer:null,presets:[],tick:null,unit:'weight',imported:null,tool:''};
const r18T=(zh,en)=>uiCopy(zh,en);
function r18Report(e){try{insightReport(e)}catch{}}
function r18Day(v){const s=String(v||'');return validDate(s)&&s>='1990-01-01'&&s<='2100-12-31'?s:null}
function r18Int(v,min,max){return Number.isInteger(v)&&v>=min&&v<=max?v:null}
function r18Body(v){return typeof v==='string'?[...v.normalize('NFC').replace(/\r\n?/g,'\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g,' ').trim()].slice(0,2000).join(''):''}
const R18_ITEM={
 notes:x=>({title:r17Str(x?.title,40),body:r18Body(x?.body),at:r18Day(x?.at),pin:x?.pin===true}),
 wish:x=>({name:r17Str(x?.name,40),price:r18Int(x?.price,100,999999900),shop:r17Str(x?.shop,60),bought:r18Day(x?.bought)}),
 likes:x=>({text:r17Str(x?.text,40),tag:r17Str(x?.tag,20),star:x?.star===true}),
 sizes:x=>({part:r17Str(x?.part,20),v:typeof x?.v==='number'&&x.v>=0.1&&x.v<=300?Math.round(x.v*10)/10:null,unit:x?.unit==='in'?'in':'cm',on:r18Day(x?.on),pv:typeof x?.pv==='number'&&x.pv>=0.1&&x.pv<=300?Math.round(x.pv*10)/10:null,pu:x?.pu==='in'?'in':'cm'}),
 places:x=>({item:r17Str(x?.item,40),where:r17Str(x?.where,80)}),
 pals:x=>({name:r17Str(x?.name,40),owner:r17Str(x?.owner,60),note:r17Str(x?.note,120),count:r18Int(x?.count,0,99999)??0,last:r18Day(x?.last),log:Array.isArray(x?.log)?x.log.map(l=>({on:r18Day(l?.on),note:r17Str(l?.note,80)})).filter(l=>l.on).slice(0,5):[]}),
 exps:x=>({name:r17Str(x?.name,40),on:r18Day(x?.on),feel:r17Str(x?.feel,20)}),
 ideas:x=>({text:r17Str(x?.text,40),count:r18Int(x?.count,0,99999)??0,last:r18Day(x?.last)}),
 costs:x=>({name:r17Str(x?.name,40),price:r18Int(x?.price,100,999999900),days:r18Int(x?.days,1,3650)}),
 timers:x=>({name:r17Str(x?.name,20),min:r18Int(x?.min,1,120)})};
function r18Valid(kind,x){if(!x[R18_L[kind].key])return false;if(kind==='sizes')return x.v!==null;if(kind==='costs')return x.price!==null&&x.days!==null;if(kind==='timers')return x.min!==null;if(kind==='likes')return !!x.tag;return true}
function r18CleanPet(p){
 const o={};for(const kind of Object.keys(R18_L))o[kind]=Object.hasOwn(R18_DEFAULTS,kind)?null:[];o.recent=[];o.tdone={day:null,n:{}};if(!p||typeof p!=='object'||Array.isArray(p))return o;
 if(Array.isArray(p.recent))o.recent=[...new Set(p.recent.map(x=>r17Str(x,40)).filter(Boolean))].slice(0,5);
 if(p.tdone&&typeof p.tdone==='object'&&r18Day(p.tdone.day)&&p.tdone.n&&typeof p.tdone.n==='object'&&!Array.isArray(p.tdone.n))o.tdone={day:p.tdone.day,n:Object.fromEntries(Object.entries(p.tdone.n).slice(0,12).map(([k,v])=>[r17Str(k,20),r18Int(v,1,999)]).filter(([k,v])=>k&&v))};
 for(const kind of Object.keys(R18_L))if(Array.isArray(p[kind])){const seen=new Set();o[kind]=p[kind].map(x=>({id:r17Str(x?.id,40)||r17Id(),...R18_ITEM[kind](x)})).filter(x=>{const k=x[R18_L[kind].key];if(!r18Valid(kind,x)||seen.has(k))return false;seen.add(k);return true}).slice(0,R18_L[kind].max)}
 return o}
function r18Clean(raw){const d={v:1,pets:{}};if(!raw||typeof raw!=='object'||Array.isArray(raw))return d;
 if(raw.pets&&typeof raw.pets==='object'&&!Array.isArray(raw.pets))for(const [k,v] of Object.entries(raw.pets).slice(0,200))if(/^[A-Za-z0-9-]{1,80}$/.test(k))d.pets[k]=r18CleanPet(v);return d}
function r18Read(){try{return r18Clean(JSON.parse(localStorage.getItem(R18_PREFIX+r17Scope())||'null'))}catch{return r18Clean(null)}}
function r18PetEmpty(v){return Object.keys(R18_L).every(k=>!v[k]||!v[k].length)&&!v.recent.length&&!v.tdone.day}
function r18Save(d){
 if((meta.mode==='guest'&&!meta.guestError)||(meta.mode==='cloud'&&meta.cloudStatus==='ready')){const live=new Set(meta.state.pets.map(p=>p.id));for(const k of Object.keys(d.pets))if(!live.has(k))delete d.pets[k]}
 for(const [k,v] of Object.entries(d.pets))if(r18PetEmpty(v))delete d.pets[k];
 try{if(Object.keys(d.pets).length)localStorage.setItem(R18_PREFIX+r17Scope(),JSON.stringify(d));else localStorage.removeItem(R18_PREFIX+r17Scope())}
 catch{throw Error(r18T('這台裝置的儲存空間不足，這次沒有保存','This device is out of storage; nothing was saved'))}
 render()}
function r18PetData(d,pet){if(!Object.hasOwn(d.pets,pet.id))d.pets[pet.id]=r18CleanPet(null);return d.pets[pet.id]}
function r18PetView(pet){const d=r18Read();return Object.hasOwn(d.pets,pet.id)?d.pets[pet.id]:r18CleanPet(null)}
/* Starter lists keep fixed ids so the first tap on a starter row still finds it after the list is persisted. */
function r18List(pd,kind){if(pd[kind]===null&&Object.hasOwn(R18_DEFAULTS,kind))pd[kind]=R18_DEFAULTS[kind].map(([zh,en],i)=>({id:'d'+kind+i,...R18_ITEM[kind]({[R18_L[kind].key]:r18T(zh,en)})}));return pd[kind]}
function r18Ref(ref){const [kind,id]=String(ref||'').split(':');if(!Object.hasOwn(R18_L,kind))throw Error(r18T('清單種類不正確','Unknown list'));return [kind,id]}
function r18Find(ref){const [kind,id]=r18Ref(ref),pet=r17NeedPet(),d=r18Read(),pd=r18PetData(d,pet),list=r18List(pd,kind),x=list.find(i=>i.id===id);return {kind,id,pet,d,pd,list,x}}

/* Small UI helpers. User-entered text must stay as typed, so every sheet opts out of the English DOM catalogue. */
function r18Modal(title,html){return modal(title,'<div data-no-translate data-r18-sheet>'+html+'</div>')}
function r18Back(){return r18BackFor()}
function r18Device(){return r18T('存在這台裝置，每隻毛孩各一份。','Stored on this device, one set per pet.')}
function r18Chips(name,options,selected,max=20){
 const custom=!!selected&&!options.includes(selected);
 return '<div class="r17-chips" role="radiogroup">'+options.map(o=>'<label class="r17-chip"><input type="radio" name="'+name+'" value="'+esc(o)+'"'+(o===selected?' checked':'')+'><span>'+esc(o)+'</span></label>').join('')+
  '<label class="r17-chip"><input type="radio" name="'+name+'" value="__custom"'+(custom?' checked':'')+'><span>✏️ '+esc(r18T('自填','Custom'))+'</span></label></div>'+
  '<input class="input r17-custom" name="'+name+'_custom" maxlength="'+max+'" value="'+(custom?esc(selected):'')+'" placeholder="'+esc(r18T('自己填寫','Type your own'))+'" aria-label="'+esc(r18T('自填內容','Custom text'))+'"'+(custom?'':' hidden')+'>'}
function r18Seg(name,options,selected){return '<div class="r18-seg" role="radiogroup">'+options.map(([v,label])=>'<label class="r17-chip"><input type="radio" name="'+name+'" value="'+esc(v)+'"'+(v===selected?' checked':'')+'><span>'+esc(label)+'</span></label>').join('')+'</div>'}
function r18AddForm(kind,placeholder,before='',extra=''){
 return '<form data-form="r18Add" data-r18-add="'+kind+'"><input type="hidden" name="kind" value="'+kind+'">'+before+'<div class="'+(extra?'r18-add3':'r17-add')+'"><input class="input" name="text" maxlength="'+R18_L[kind].len+'" placeholder="'+esc(placeholder)+'" aria-label="'+esc(placeholder)+'" autocomplete="off">'+extra+'<button type="submit" class="button" aria-label="'+esc(r18T('新增','Add'))+'">＋</button></div></form>'}
function r18EditBtn(kind,x){return '<button type="button" class="mini-button" data-action="r18ItemEdit" data-id="'+kind+':'+esc(x.id)+'">'+esc(r18T('編輯','Edit'))+'</button>'}
function r18Row(kind,x,main,sub){return '<div class="r17-item" data-r18-row="'+kind+'"><div class="r18-text"><strong>'+esc(main)+'</strong>'+(sub?'<small>'+esc(sub)+'</small>':'')+'</div>'+r18EditBtn(kind,x)+'</div>'}
function r18Card(kind,x,main,sub,action,label,disabled=false){
 return '<div class="r18-card" data-r18-row="'+kind+'"><div class="r18-card-text"><strong>'+esc(main)+'</strong><small>'+esc(sub)+'</small></div><div class="r17-pair"><button type="button" class="button outline" data-action="'+action+'" data-id="'+esc(x.id)+'"'+(disabled?' disabled':'')+'>'+esc(label)+'</button><button type="button" class="button outline" data-action="r18ItemEdit" data-id="'+kind+':'+esc(x.id)+'">'+esc(r18T('編輯','Edit'))+'</button></div></div>'}
function r18Check(name,on,zh,en){return '<label class="r17-check"><input type="checkbox" name="'+name+'"'+(on?' checked':'')+'><span>'+esc(r18T(zh,en))+'</span></label>'}
function r18Empty(zh,en){return '<p class="caption" data-r18-empty>'+esc(r18T(zh,en))+'</p>'}
function r18Ago(day){const n=Math.round((Date.parse(localDate()+'T00:00:00Z')-Date.parse(day+'T00:00:00Z'))/86400000);return n<=0?r18T('今天','today'):n===1?r18T('昨天','yesterday'):r18T(n+' 天前',n+' days ago')}
async function r18Copy(text){try{await navigator.clipboard.writeText(text);toast(r18T('已複製，可以貼到訊息或備忘錄','Copied; paste it into a message or note'),'success')}catch{toast(r18T('這個瀏覽器不讓 App 複製，請自己選取文字','This browser blocked copying; select the text yourself'),'warning')}}
/* Owner 2026-11-21: copy a record or share it to another app, after a preview the owner can still edit. The text is built from
   the record's visible fields only (never an internal id). Native sharing is offered only where the browser supports it. */
const r18ShareLive={text:'',title:'',back:''};
function r18ShareSheet(title,text,back){Object.assign(r18ShareLive,{text,title,back:back||''});const can=typeof navigator.share==='function';
 return modal(r18T('複製／分享','Copy / share'),'<div data-no-translate data-r18-sheet data-r18-share><p class="caption">'+esc(r18T('先看一下要送出的內容，可以直接修改；不會帶出 App 內部編號。','Check the text first; you can edit it. App-internal IDs are never included.'))+'</p>'+
  '<label class="field" for="r18-share-text">'+esc(r18T('要送出的內容','Text to send'))+'</label><textarea id="r18-share-text" class="input" rows="8" maxlength="2000" data-r18-share-text>'+esc(text)+'</textarea>'+
  '<div class="two-buttons"><button type="button" class="button" data-action="r18ShareCopy">📋 '+esc(r18T('複製','Copy'))+'</button>'+(can?'<button type="button" class="button outline" data-action="r18ShareSend">📤 '+esc(r18T('分享到其他 App','Share to an app'))+'</button>':'')+'</div>'+
  (can?'':'<p class="caption" data-r18-share-none>'+esc(r18T('這個瀏覽器不支援直接分享到其他 App，請按「複製」再貼上。','This browser cannot share to other apps directly; tap Copy and paste instead.'))+'</p>')+
  (r18ShareLive.back?'<button type="button" class="button outline wide" data-action="'+esc(r18ShareLive.back)+'">'+esc(r18T('← 返回','← Back'))+'</button>':'')+'</div>')}
function r18ShareText(){const t=document.querySelector('.modal [data-r18-share-text]');return String(t?t.value:r18ShareLive.text).trim()}
async function r18ShareCopy(){const text=r18ShareText();if(!text)return toast(r18T('內容是空的，沒有東西可以複製','The text is empty; nothing to copy'),'warning');return r18Copy(text)}
async function r18ShareSend(){const text=r18ShareText();if(!text)return toast(r18T('內容是空的，沒有東西可以分享','The text is empty; nothing to share'),'warning');
 try{await navigator.share({title:r18ShareLive.title,text})}catch(e){if(e?.name==='AbortError')return;return r18Copy(text)}}
function r18WishText(pet,x){const cur=petCurrency(pet);return [r18T(pet.name+' 的願望清單：'+x.name,pet.name+'’s wishlist: '+x.name),
 r18T('預估價格：','Estimated price: ')+(x.price!==null?formatMoney(x.price,cur):r18T('沒填','not set')),x.shop?r18T('哪裡買／備註：','Where / note: ')+x.shop:'',
 r18T('狀態：','Status: ')+(x.bought?r18T('已買到（'+x.bought+'）','bought ('+x.bought+')'):r18T('還沒買','still to buy'))].filter(Boolean).join('\n')}
function r18WishShare(id){const pet=r17NeedPet(),{x}=r18Find('wish:'+id);if(!x)return r18WishSheet();return r18ShareSheet(r18T(pet.name+' 的願望清單',pet.name+'’s wishlist'),r18WishText(pet,x),'r18Wish')}
function r18Money(v,cur,label){
 const s=String(v??'').normalize('NFKC').replace(/[,\s]/g,'');
 if(cur==='USD'){if(!/^\d+(?:\.\d{1,2})?$/.test(s))throw Error(r18T(label+'請填數字（最多 2 位小數）',label+' must be a number (up to 2 decimals)'))}
 else if(!/^\d+$/.test(s))throw Error(r18T(label+'請填整數（新台幣不用小數）',label+' must be a whole number (no decimals for NT$)'));
 const minor=Math.round(Number(s)*100);if(minor<100||minor>999999900)throw Error(r18T(label+'要在 1～9,999,999 之間',label+' must be between 1 and 9,999,999'));return minor}
function r18MoneyInput(minor,cur){return minor===null?'':cur==='USD'?(minor/100).toFixed(2):String(Math.round(minor/100))}
function r18PerDay(price,days,cur){const x=price/days/100;return moneySymbol(cur)+(cur==='USD'?x.toFixed(2):(Math.round(x*10)/10).toLocaleString('en-US',{maximumFractionDigits:1}))}

/* Where every tool lives. */
const R18_TOOLS=[['r18Notes','📝','記事本','Notebook'],['r18Wish','🎁','願望清單','Wishlist'],['r18Likes','💗','喜好清單','Likes & dislikes'],
 ['r18Sizes','📏','尺寸小卡','Size card'],['r18Places','📍','東西放哪','Where things are'],['r18Pals','🐾','玩伴名單','Playmates'],
 ['r18Exps','🌈','新體驗','New experiences'],['r18Ideas','🎲','今天玩什麼','Play picker'],
 ['r18Timer','⏲️','照護計時','Care timer'],['r18Costs','🧮','每日花費','Cost per day'],['r18Units','🔁','換算與天數','Convert & dates'],
 ['r18Days','📅','天數計算','Date calculator'],['r18Search','🔎','搜尋','Search'],['r18Port','💾','匯出匯入','Export / import']];
const R18_PAGES={health:{name:['健康','Health'],title:['健康小工具','Health tools'],tools:['r17Breath','r17Episode','r17Heat','r17Hold','r17Target','r17Contacts','r18Sizes','r18Likes']},
 walk:{name:['活動','Activity'],title:['活動小工具','Activity tools'],tools:['r17Goal','r17Tricks','r17Trip','r18Pals','r18Ideas','r18Timer']},
 diary:{name:['回憶','Memories'],title:['回憶小工具','Memory tools'],tools:['r17Miles','r17OnDay','r17Recap','r17Moods','r18Notes']},
 fund:{name:['基金','Fund'],title:['基金小工具','Fund tools'],tools:['r18Wish','r18Costs']}};
const R18_BOX=['r17Pins','r18Places','r18Units','r18Search','r18Port'];
const R18_PLACE={r18Exps:'diary',r18Days:'tools'};for(const [page,cfg] of Object.entries(R18_PAGES))for(const a of cfg.tools)R18_PLACE[a]=page;for(const a of R18_BOX)R18_PLACE[a]='tools';
const R18_SHEET={notes:'r18Notes',wish:'r18Wish',likes:'r18Likes',sizes:'r18Sizes',places:'r18Places',pals:'r18Pals',exps:'r18Exps',ideas:'r18Ideas',costs:'r18Costs',timers:'r18Timer'};
function r18Open(kind){return R18_ACTIONS[R18_SHEET[kind]]()}
function r18Meta(a){return R18_TOOLS.find(x=>x[0]===a)||R17_TOOLS.find(x=>x[0]===a)}
function r18BackFor(){
 const page=R18_PAGES[R18_PLACE[r18Live.tool]];
 return page?'<button type="button" class="button outline wide r17-back" data-action="r18Leave">← '+esc(r18T('回'+page.name[0]+'頁','Back to '+page.name[1]))+'</button>'
  :'<button type="button" class="button outline wide r17-back" data-action="r17Tools">← '+esc(r18T('回照護工具箱','Back to the care toolbox'))+'</button>'}
function r18Toolbox(){
 const pet=r17NeedPet();r17StopTick();r18StopTick();r17Live.confirm='';r18Live.confirm='';
 return r18Modal(r18T('照護工具箱','Care toolbox'),'<p class="caption" data-r17-tools-for>'+esc(r18T('目前毛孩：'+pet.name+'。這裡放不屬於回憶、健康、活動、基金的小工具；和那四頁有關的工具在各自的頁面。只幫你記錄和計算，不做健康判斷。','Current pet: '+pet.name+'. Tools that do not belong to Memories, Health, Activity or Fund live here; the others are on their own pages. They only record and calculate; nothing judges health.'))+'</p>'+
  '<div class="r17-tiles" data-r17-tiles>'+R18_BOX.map(a=>{const [,e,zh,en]=r18Meta(a);return '<button type="button" class="r17-tile" data-action="'+a+'"><span class="r17-tile-icon" aria-hidden="true">'+e+'</span><span class="r17-tile-text">'+esc(r18T(zh,en))+'</span></button>'}).join('')+'</div>')}
/* Two-in-one entries: milestones + new experiences (Memories), unit converter + date calculator (toolbox). */
function r18Switch(mark,label,items,on){return '<div class="r17-seg" role="group" '+mark+' aria-label="'+esc(label)+'">'+items.map(([k,a,text])=>'<button type="button" data-action="'+a+'" class="'+(k===on?'on':'')+'" aria-pressed="'+(k===on)+'">'+esc(text)+'</button>').join('')+'</div>'}
function r18CalcSwitch(on){return r18Switch('data-r18-calc-switch',r18T('單位換算或天數計算','Unit converter or date calculator'),[['units','r18Units','🔁 '+r18T('單位換算','Units')],['days','r18Days','📅 '+r18T('天數計算','Dates')]],on)}
function r18MilesSwitch(on){return r18Switch('data-r18-miles-switch',r18T('里程碑或新體驗','Milestones or new experiences'),[['miles','r17Miles','🏅 '+r18T('里程碑','Milestones')],['exps','r18Exps','🌈 '+r18T('新體驗','New experiences')]],on)}

/* 1. Notebook. */
function r18NotesSheet(){
 const pet=r17NeedPet(),list=[...r18PetView(pet).notes].sort((a,b)=>Number(b.pin)-Number(a.pin)||String(b.at||'').localeCompare(String(a.at||'')));
 return r18Modal(r18T(pet.name+' 的記事本',pet.name+'’s notebook'),r17Note('想留著慢慢看的長文字放這裡，例如醫生交代的事、飼料資訊、寄養須知。先打標題按＋，再寫內容。'+r18Device(),'Keep longer text here, such as what the vet said, food details or boarding notes. Type a title, tap ＋, then write. '+r18Device())+
  (list.length?'<div class="r17-list" data-r18-list="notes">'+list.map(x=>r18Row('notes',x,(x.pin?'📌 ':'')+x.title,(x.body?[...x.body.split('\n')[0]].slice(0,36).join(''):r18T('（還沒寫內容）','(no text yet)'))+(x.at?' · '+x.at:''))).join('')+'</div>':r18Empty('還沒有記事。','No notes yet.'))+
  (list.length<R18_L.notes.max?r18AddForm('notes',r18T('新記事的標題','Title of a new note')):'')+r18Back())}
function r18NoteCopy(id){const {x}=r18Find('notes:'+id);if(!x)return r18NotesSheet();return r18Copy(x.title+(x.body?'\n'+x.body:''))}

/* 2. Wishlist. */
function r18WishSheet(){
 const pet=r17NeedPet(),cur=petCurrency(pet),list=r18PetView(pet).wish,open=list.filter(x=>!x.bought),total=open.reduce((s,x)=>s+(x.price||0),0),blank=open.filter(x=>x.price===null).length;
 return r18Modal(r18T(pet.name+' 的願望清單',pet.name+'’s wishlist'),r17Note('想買給牠的東西先記在這裡，買到了點一下打勾。價格是你自己估的，幣別跟著這隻毛孩；這裡不會自動記到基金。'+r18Device(),'List things you would like to buy; tick them once bought. Prices are your own estimates in this pet’s currency; nothing is added to the fund automatically. '+r18Device())+
  '<p class="caption" data-r18-wish-sum>'+esc(open.length?r18T('還沒買 '+open.length+' 項，預估合計 '+formatMoney(total,cur)+(blank?'（其中 '+blank+' 項沒填價格）':''),open.length+' still to buy, estimated total '+formatMoney(total,cur)+(blank?' ('+blank+' without a price)':'')):list.length?r18T('清單上的都買到了。','Everything on the list is bought.'):r18T('願望清單還是空的。','The wishlist is empty.'))+'</p>'+
  (()=>{const row=x=>'<div class="r17-item" data-r18-row="wish"><button type="button" class="r17-tick'+(x.bought?' on':'')+'" data-action="r18WishToggle" data-id="'+esc(x.id)+'" aria-pressed="'+!!x.bought+'"><span aria-hidden="true">'+(x.bought?'✅':'⬜')+'</span><span>'+esc(ownText(x.name))+'<small class="r18-sub">'+esc([x.price!==null?formatMoney(x.price,cur):r18T('沒填價格','no price'),x.shop,x.bought?r18T('買到：'+x.bought,'bought '+x.bought):''].filter(Boolean).join(' · '))+'</small></span></button><button type="button" class="mini-button r18-share-mini" data-action="r18WishShare" data-id="'+esc(x.id)+'" aria-label="'+esc(r18T('複製或分享「'+x.name+'」','Copy or share “'+x.name+'”'))+'">📤</button>'+r18EditBtn('wish',x)+'</div>',got=list.filter(x=>x.bought);return '<div class="r17-list" data-r18-list="wish">'+open.map(row).join('')+'</div>'+(got.length?'<details class="r18-fold" data-r18-bought><summary>'+esc(r18T('已買到（'+got.length+'）','Bought ('+got.length+')'))+'</summary><div class="r17-list">'+got.map(row).join('')+'</div></details>':'')})()+
  (list.length<R18_L.wish.max?r18AddForm('wish',r18T('想買的東西','Something to buy')):'')+
  '<button type="button" class="button outline wide" data-action="r18WishCopy"'+(open.length?'':' disabled')+'>📋 '+esc(r18T('複製待買清單','Copy the to-buy list'))+'</button>'+r18Back())}
function r18WishCopy(){const pet=r17NeedPet(),cur=petCurrency(pet),open=r18PetView(pet).wish.filter(x=>!x.bought);if(!open.length)return;return r18Copy(r18T(pet.name+' 的待買清單',pet.name+'’s to-buy list')+'\n'+open.map(x=>(isEnglishUI()?'• ':'・')+x.name+(x.price!==null?r18T('（','(')+formatMoney(x.price,cur)+r18T('）',')'):'')+(x.shop?' — '+x.shop:'')).join('\n'))}
function r18WishToggle(id){const {x,d}=r18Find('wish:'+id);if(x){x.bought=x.bought?null:localDate();r18Save(d)}return r18WishSheet()}

/* 3. Likes and dislikes. */
function r18LikeTags(){return [r18T('喜歡','Likes'),r18T('不喜歡','Dislikes'),r18T('害怕','Afraid of')]}
function r18LikeGroups(list){const groups=new Map();for(const x of list){if(!groups.has(x.tag))groups.set(x.tag,[]);groups.get(x.tag).push(x)}return groups}
function r18LikesSheet(){
 const pet=r17NeedPet(),list=r18PetView(pet).likes,groups=r18LikeGroups(list);
 return r18Modal(r18T(pet.name+' 的喜好清單',pet.name+'’s likes & dislikes'),r17Note('記下牠喜歡、不喜歡或害怕的東西，可以一鍵複製給幫忙照顧的人。這是你的觀察紀錄，不是健康判斷。'+r18Device(),'Note what your pet likes, dislikes or is afraid of, and copy it for whoever helps look after them. These are your own observations, not a health judgement. '+r18Device())+
  (list.length?[...groups].map(([tag,items])=>'<h4 class="r17-h" data-r18-like-group>'+esc(tag)+'（'+items.length+'）</h4><div class="r17-list">'+[...items].sort((a,b)=>Number(b.star)-Number(a.star)).map(x=>r18Row('likes',x,(x.star?'⭐ ':'')+x.text,'')).join('')+'</div>').join(''):r18Empty('還沒有記下任何喜好。','Nothing noted yet.'))+
  (list.length<R18_L.likes.max?'<h4 class="r17-h">'+esc(r18T('新增一項','Add one'))+'</h4>'+r18AddForm('likes',r18T('例如：雞肉乾、被摸肚子','e.g. chicken jerky, belly rubs'),r18Chips('tag',r18LikeTags(),r18LikeTags()[0])):'')+
  '<button type="button" class="button outline wide" data-action="r18LikesCopy"'+(list.length?'':' disabled')+'>📋 '+esc(r18T('複製給照顧者','Copy for a carer'))+'</button>'+r18Back())}
function r18LikesCopy(){const pet=r17NeedPet(),list=r18PetView(pet).likes,groups=r18LikeGroups(list),top=list.filter(x=>x.star);return r18Copy(r18T(pet.name+' 的喜好',pet.name+'’s likes & dislikes')+'\n'+(top.length?r18T('⭐ 最重要：','⭐ Most important: ')+top.map(x=>x.text+r18T('（','(')+x.tag+r18T('）',')')).join(r18T('、',', '))+'\n':'')+[...groups].map(([tag,items])=>tag+r18T('：',': ')+items.map(x=>x.text).join(r18T('、',', '))).join('\n'))}

/* 4. Size card. */
function r18SizeParts(){return [r18T('頸圍','Neck'),r18T('胸圍','Chest'),r18T('背長','Back length'),r18T('腰圍','Waist')]}
function r18UnitName(u){return u==='in'?r18T('英吋','in'):r18T('公分','cm')}
function r18SizeLine(x){const other=x.unit==='in'?Math.round(x.v*25.4)/10:Math.round(x.v/2.54*10)/10;return [x.part+' '+x.v+' '+r18UnitName(x.unit),r18T('約 ','about ')+other+' '+r18UnitName(x.unit==='in'?'cm':'in')]}
function r18SizeDiff(x){if(x.pv===null)return '';const prev=x.pu===x.unit?x.pv:x.unit==='cm'?x.pv*2.54:x.pv/2.54,diff=Math.round((x.v-prev)*10)/10;return diff===0?r18T('和上次一樣','same as last time'):r18T('比上次 ','')+(diff>0?'+':'−')+Math.abs(diff)+' '+r18UnitName(x.unit)+r18T('',' vs last time')}
function r18SizesSheet(){
 const pet=r17NeedPet(),list=r18PetView(pet).sizes;
 return r18Modal(r18T(pet.name+' 的尺寸小卡',pet.name+'’s size card'),r17Note('買衣服、胸背帶或項圈前量好記在這裡，逛街時一鍵複製。同一個部位再量一次會直接更新。'+r18Device(),'Measure before buying clothes, a harness or a collar and keep the numbers here; copy them when shopping. Measuring the same part again updates it. '+r18Device())+
  (list.length?'<div class="r17-list" data-r18-list="sizes">'+list.map(x=>{const [main,alt]=r18SizeLine(x);return r18Row('sizes',x,main,alt+(x.on?' · '+r18T('量於 ','measured ')+x.on:'')+(r18SizeDiff(x)?' · '+r18SizeDiff(x):''))}).join('')+'</div>':r18Empty('還沒有尺寸。','No sizes yet.'))+
  '<h4 class="r17-h">'+esc(r18T('新增或更新','Add or update'))+'</h4><form data-form="r18Add" data-r18-add="sizes"><input type="hidden" name="kind" value="sizes"><p class="field">'+esc(r18T('量哪裡','Which part'))+'</p>'+r18Chips('part',r18SizeParts(),r18SizeParts()[0])+
  '<p class="field">'+esc(r18T('單位','Unit'))+'</p>'+r18Seg('unit',[['cm',r18T('公分','cm')],['in',r18T('英吋','inch')]],'cm')+
  '<div class="r17-add"><input class="input" name="value" inputmode="decimal" data-no-quick maxlength="5" placeholder="'+esc(r18T('數字，例如 32.5','Number, e.g. 32.5'))+'" aria-label="'+esc(r18T('量到的數字','Measured number'))+'" autocomplete="off"><button type="submit" class="button" aria-label="'+esc(r18T('新增','Add'))+'">＋</button></div></form>'+
  '<button type="button" class="button outline wide" data-action="r18SizesCopy"'+(list.length?'':' disabled')+'>📋 '+esc(r18T('複製尺寸','Copy the sizes'))+'</button>'+r18Back())}
function r18SizesCopy(){const pet=r17NeedPet();return r18Copy(r18T(pet.name+' 的尺寸',pet.name+'’s sizes')+r18T('：',': ')+r18PetView(pet).sizes.map(x=>{const [main,alt]=r18SizeLine(x);return main+r18T('（',' (')+alt+r18T('）',')')}).join(r18T('、',', ')))}

/* 5. Where things are. */
function r18PlacesSheet(){
 const pet=r17NeedPet(),list=r18PetView(pet).places;
 return r18Modal(r18T(pet.name+' 的東西放哪',pet.name+'’s things: where they are'),r17Note('疫苗本、外出籠、備用藥袋放在哪裡，記下來，家人或幫忙照顧的人找得到。先打物品名稱按＋，再填位置。'+r18Device(),'Note where the vaccine booklet, carrier or spare supplies are kept so family or a sitter can find them. Type the item, tap ＋, then add the place. '+r18Device())+
  (list.length?'<div class="r17-list" data-r18-list="places">'+list.map(x=>r18Row('places',x,x.item,x.where||r18T('（還沒填放在哪裡）','(place not filled in)'))).join('')+'</div>':r18Empty('還沒有記下任何物品。','Nothing listed yet.'))+
  (list.length<R18_L.places.max?r18AddForm('places',r18T('物品，例如：疫苗本','Item, e.g. vaccine booklet')):'')+r18Back())}

/* 6. Playmates. */
function r18PalsSheet(){
 const pet=r17NeedPet(),list=r18PetView(pet).pals,today=localDate();
 return r18Modal(r18T(pet.name+' 的玩伴名單',pet.name+'’s playmates'),r17Note('記下牠的朋友和對方飼主怎麼稱呼；每次見面按「今天見面了」。'+r18Device(),'List your pet’s friends and what to call their owners; tap “Met today” after each meet-up. '+r18Device())+
  (list.length?'<div class="r17-list" data-r18-list="pals">'+list.map(x=>r18Card('pals',x,x.name+(x.owner?r18T('（',' (')+x.owner+r18T('）',')'):''),(x.count?r18T('見面 '+x.count+' 次','Met '+x.count+' times')+(x.last?' · '+r18T('上次 ','last ')+r18Ago(x.last)+r18T('（',' (')+x.last+r18T('）',')'):''):r18T('還沒記過見面','No meet-ups logged yet'))+(x.note?' · '+x.note:'')+(x.log[0]?.note?' · '+r18T('上次：','last time: ')+x.log[0].note:''),'r18PalMet',x.last===today?r18T('今天已記 ✓','Logged today ✓'):r18T('今天見面了','Met today'),x.last===today)).join('')+'</div>':r18Empty('還沒有玩伴。','No playmates yet.'))+
  (list.length<R18_L.pals.max?r18AddForm('pals',r18T('玩伴的名字','Playmate’s name')):'')+r18Back())}
function r18PalMet(id){const {x,d}=r18Find('pals:'+id);if(x&&x.last!==localDate()){x.count=Math.min(99999,x.count+1);x.last=localDate();x.log=[{on:localDate(),note:''},...x.log].slice(0,5);r18Save(d);toast(r18T('已記下今天和 '+x.name+' 見面','Logged today’s meet-up with '+x.name),'success')}return r18PalsSheet()}

/* 7. New experiences. */
function r18Feels(){return [r18T('自在','Relaxed'),r18T('普通','Okay'),r18T('緊張','Nervous')]}
function r18ExpsSheet(){
 const pet=r17NeedPet(),all=r18List(r18PetView(pet),'exps'),done=all.filter(x=>x.on).length,todo=r18Live.expTodo===true,list=todo?all.filter(x=>!x.on):all;
 return r18Modal(r18T(pet.name+' 的新體驗清單',pet.name+'’s new experiences'),r18MilesSwitch('exps')+r17Note('牠第一次遇到這件事的那天點一下，會記下日期；再點一次可以補上牠當時的反應。清單可以自己增減。這只是紀錄，不是訓練建議。'+r18Device(),'Tap an item on the day your pet first meets it to save the date; tap again to add how they reacted. Edit the list freely. This is only a record, not training advice. '+r18Device())+
  '<p class="caption" data-r18-exp-count>'+esc(r18T('已經歷 '+done+'／'+all.length,done+' of '+all.length+' experienced'))+'</p>'+
  '<div class="r17-seg" role="group" data-r18-exp-filter aria-label="'+esc(r18T('要看哪些','Which to show'))+'">'+[['all',r18T('全部','All'),!todo],['todo',r18T('還沒經歷的','Not yet'),todo]].map(([k,label,on])=>'<button type="button" data-action="r18ExpFilter" data-id="'+k+'" class="'+(on?'on':'')+'" aria-pressed="'+on+'">'+esc(label)+'</button>').join('')+'</div>'+
  (todo&&!list.length?r18Empty('清單上的都經歷過了。','Everything on the list has been experienced.'):'')+
  '<div class="r17-list" data-r18-list="exps">'+list.map(x=>'<div class="r17-item" data-r18-row="exps"><button type="button" class="r17-tick'+(x.on?' on':'')+'" data-action="r18ExpTick" data-id="'+esc(x.id)+'" aria-pressed="'+!!x.on+'"><span aria-hidden="true">'+(x.on?'✅':'⬜')+'</span><span>'+esc(ownText(x.name))+(x.on?'<small class="r18-sub">'+esc(x.on+(x.feel?' · '+x.feel:''))+'</small>':'')+'</span></button>'+r18EditBtn('exps',x)+'</div>').join('')+'</div>'+
  (all.length<R18_L.exps.max?r18AddForm('exps',r18T('新增一種體驗','Add an experience')):'')+r18Back())}
function r18ExpTick(id){const f=r18Find('exps:'+id);if(!f.x)return r18ExpsSheet();if(f.x.on){r18Live.confirm='';return r18ItemForm('exps:'+id)}f.x.on=localDate();r18Save(f.d);return r18ExpsSheet()}

/* 8. Play picker. */
function r18IdeasSheet(){
 const pet=r17NeedPet(),list=r18List(r18PetView(pet),'ideas'),pick=list.find(x=>x.id===r18Live.pick),today=localDate();
 return r18Modal(r18T('今天和 '+pet.name+' 玩什麼','What to play with '+pet.name+' today'),r17Note('不知道玩什麼的時候抽一個。清單是你自己的點子，可以增減。'+r18Device(),'Stuck for ideas? Draw one. The list is your own and you can edit it. '+r18Device())+
  '<button type="button" class="button wide" data-action="r18IdeaPick"'+(list.length?'':' disabled')+'>🎲 '+esc(pick?r18T('再抽一個','Draw another'):r18T('抽一個','Draw one'))+'</button>'+
  (pick?'<div class="r17-result" data-r18-pick role="status">'+esc(r18T('抽到：','Drawn: ')+pick.text)+'</div><button type="button" class="button outline wide" data-action="r18IdeaPlayed"'+(pick.last===today?' disabled':'')+'>'+esc(pick.last===today?r18T('今天已記 ✓','Logged today ✓'):r18T('今天玩了這個','We played this today'))+'</button>':'')+
  '<button type="button" class="button outline wide" data-action="r18IdeaOldest"'+(list.length?'':' disabled')+'>⏳ '+esc(r18T('挑最久沒玩的','Pick the one not played for longest'))+'</button>'+
  '<h4 class="r17-h">'+esc(r18T('我的點子','My ideas'))+'</h4>'+(list.length?'<div class="r17-list" data-r18-list="ideas">'+list.map(x=>r18Row('ideas',x,x.text,x.count?r18T('玩過 '+x.count+' 次','Played '+x.count+' times')+(x.last?' · '+r18T('上次 ','last ')+x.last:''):r18T('還沒玩過','Not played yet'))).join('')+'</div>':r18Empty('清單是空的，先加一個點子。','The list is empty; add an idea first.'))+
  (list.length<R18_L.ideas.max?r18AddForm('ideas',r18T('新增一個點子','Add an idea')):'')+r18Back())}
function r18IdeaPick(){const pet=r17NeedPet(),list=r18List(r18PetView(pet),'ideas');if(!list.length)throw Error(r18T('清單是空的，先加一個點子','The list is empty; add an idea first'));const pool=list.length>1?list.filter(x=>x.id!==r18Live.pick):list;r18Live.pick=pool[Math.min(pool.length-1,Math.floor(Math.random()*pool.length))].id;return r18IdeasSheet()}
function r18IdeaOldest(){const pet=r17NeedPet(),list=r18List(r18PetView(pet),'ideas');if(!list.length)throw Error(r18T('清單是空的，先加一個點子','The list is empty; add an idea first'));const order=list.map((x,i)=>[x,i]).sort((a,b)=>String(a[0].last||'').localeCompare(String(b[0].last||''))||a[1]-b[1]).map(x=>x[0]);r18Live.pick=(order[0].id===r18Live.pick&&order.length>1?order[1]:order[0]).id;return r18IdeasSheet()}
function r18IdeaPlayed(){const {x,d}=r18Find('ideas:'+r18Live.pick);if(x&&x.last!==localDate()){x.count=Math.min(99999,x.count+1);x.last=localDate();r18Save(d);toast(r18T('已記下今天玩了「'+x.text+'」','Logged: played “'+x.text+'” today'),'success')}return r18IdeasSheet()}

/* Shared add / edit / delete for every list above. */
const R18_KEY_LABEL={notes:['標題','Title'],wish:['品名','Item'],likes:['內容','Text'],sizes:['部位','Part'],places:['物品','Item'],pals:['名字','Name'],exps:['體驗','Experience'],ideas:['點子','Idea'],costs:['品名','Item'],timers:['名稱','Name']};
function r18OptDate(v,label){const s=String(v||'').trim();if(!s)return null;return r17Date(s,label)}
function r18ClearDate(button){
 const form=button.closest('.modal')?.querySelector('form[data-form=r18Item]');
 const input=form?.elements.namedItem(button.dataset.r18ClearDate);
 if(!input?.matches('input[type=date]'))return;
 // Reset WebKit's native date editor without detaching the input from its shortcuts.
 input.type='text';
 input.value='';
 input.type='date';
 input.dispatchEvent(new Event('input',{bubbles:true}));
 input.dispatchEvent(new Event('change',{bubbles:true}));
}
function r18Count(v,label){const s=String(v??'').trim();return r17Num(s===''?'0':s,0,99999,label)}
function r18Add(v){
 const kind=String(v.kind||'');if(!Object.hasOwn(R18_L,kind))throw Error(r18T('清單種類不正確','Unknown list'));
 if(kind==='timers')r18TimerBusy();
 const pet=r17NeedPet(),d=r18Read(),list=r18List(r18PetData(d,pet),kind),cfg=R18_L[kind],cur=petCurrency(pet),today=localDate();let item;
 if(kind==='sizes'){
  const part=r17Chip(v,'part',r18T('部位','the part'),20),val=r17Num(v.value,0.1,300,r18T('尺寸','The size'),1),unit=v.unit==='in'?'in':'cm',old=list.find(x=>x.part===part);
  if(old){Object.assign(old,{pv:old.v,pu:old.unit,v:val,unit,on:today});r18Save(d);toast(r18T('已更新「'+part+'」','“'+part+'” updated'),'success');return r18SizesSheet()}
  item={part,v:val,unit,on:today,pv:null,pu:'cm'}}
 else{
  const key=r17Text(v.text,cfg.len,r18T(R18_KEY_LABEL[kind][0],'the '+R18_KEY_LABEL[kind][1].toLowerCase()));
  if(list.some(x=>x[cfg.key]===key))throw Error(r18T('清單裡已經有「'+key+'」','“'+key+'” is already on the list'));
  item=kind==='notes'?{title:key,body:'',at:today,pin:false}:kind==='wish'?{name:key,price:null,shop:'',bought:null}:kind==='likes'?{text:key,tag:r17Chip(v,'tag',r18T('分類','the group'),20),star:false}:kind==='places'?{item:key,where:''}:
   kind==='pals'?{name:key,owner:'',note:'',count:0,last:null,log:[]}:kind==='exps'?{name:key,on:null,feel:''}:kind==='ideas'?{text:key,count:0,last:null}:
   kind==='costs'?{name:key,price:r18Money(v.price,cur,r18T('價格','The price')),days:r17Num(v.days,1,3650,r18T('用了幾天','Days it lasted'))}:{name:key,min:r17Num(v.min,1,120,r18T('分鐘數','Minutes'))}}
 if(list.length>=cfg.max)throw Error(r18T('已達上限 '+cfg.max+' 項','The limit of '+cfg.max+' items is reached'));
 const id=r17Id();list.push({id,...item});r18Save(d);
 if(kind==='notes'||kind==='places'){r18Live.confirm='';return r18ItemForm(kind+':'+id)}
 return r18Open(kind)}
function r18ItemForm(ref){
 const {kind,x,pet}=r18Find(ref);if(!x)return r18Open(kind);
 const cfg=R18_L[kind],cur=petCurrency(pet),today=localDate(),asking=r18Live.confirm===ref;if(!asking)r18Live.confirm='';
 const field=(zh,en,html)=>'<label class="field">'+esc(r18T(zh,en))+'</label>'+html;
 const text=(name,value,max,more='')=>'<input class="input" name="'+name+'" maxlength="'+max+'" value="'+esc(value??'')+'" autocomplete="off"'+more+'>';
 const num=(name,value,max,decimal=false)=>text(name,value,max,' inputmode="'+(decimal?'decimal':'numeric')+'" data-no-quick');
 const date=(name,value,optional=false)=>'<input class="input" type="date" name="'+name+'" value="'+esc(value||'')+'" max="'+today+'" min="1990-01-01">'+(optional?'<button type="button" class="button outline wide" data-r18-clear-date="'+name+'">'+esc(r18T('清空日期','Clear date'))+'</button>':'');
 let body=field(...R18_KEY_LABEL[kind],text('text',x[cfg.key],cfg.len)),after='';
 if(kind==='notes'){body+=field('內容（最多 2000 字）','Text (up to 2000 characters)','<textarea class="input r18-area" name="body" maxlength="2000" rows="8">'+esc(x.body)+'</textarea>')+r18Check('pin',x.pin,'📌 置頂（排在記事本最上面）','📌 Pin to the top of the notebook');after='<button type="button" class="button outline wide" data-action="r18NoteCopy" data-id="'+esc(x.id)+'">📋 '+esc(r18T('複製這則記事','Copy this note'))+'</button>'}
 if(kind==='wish')body+=field('預估價格 '+moneySymbol(cur)+'（可略過）','Estimated price '+moneySymbol(cur)+' (optional)',num('price',r18MoneyInput(x.price,cur),10,cur==='USD'))+field('哪裡買／備註（可略過）','Where to buy / note (optional)',text('shop',x.shop,60))+field('買到的日期（還沒買就留空）','Date bought (leave empty if not yet)',date('bought',x.bought,true));
 if(kind==='likes')body+='<p class="field">'+esc(r18T('分類','Group'))+'</p>'+r18Chips('tag',r18LikeTags(),x.tag)+r18Check('star',x.star,'⭐ 很重要（排最前面，複製時也放第一行）','⭐ Very important (listed first, and first when copied)');
 if(kind==='sizes')body+=field('量到的數字','Measured number',num('value',x.v,5,true))+'<p class="field">'+esc(r18T('單位','Unit'))+'</p>'+r18Seg('unit',[['cm',r18T('公分','cm')],['in',r18T('英吋','inch')]],x.unit)+field('量的日期','Date measured',date('on',x.on||today));
 if(kind==='places')body+=field('放在哪裡','Where it is kept',text('where',x.where,80));
 if(kind==='pals')body+=field('對方飼主怎麼稱呼（可略過）','Their owner (optional)',text('owner',x.owner,60))+field('備註（可略過）','Note (optional)',text('note',x.note,120))+field('見面次數','Times met',num('count',x.count,5))+field('上次見面的日期（可留空）','Date last met (optional)',date('last',x.last,true))+(x.log.length?field('最近一次見面（'+x.log[0].on+'）做了什麼（可略過）','What you did at the last meet-up ('+x.log[0].on+') (optional)',text('lognote',x.log[0].note,80)):'');
 if(kind==='pals'&&x.log.length)after='<h4 class="r17-h">'+esc(r18T('最近 '+x.log.length+' 次見面','Last '+x.log.length+' meet-ups'))+'</h4><div class="r17-list" data-r18-pal-log>'+x.log.map(l=>'<div class="r18-text"><strong>'+esc(l.on)+'</strong>'+(l.note?'<small>'+esc(ownNote(l.note))+'</small>':'')+'</div>').join('')+'</div>';
 if(kind==='exps')body+=field('第一次經歷的日期（還沒有就留空）','Date first experienced (leave empty if not yet)',date('on',x.on,true))+'<p class="field">'+esc(r18T('牠當時的反應（可不選）','How your pet reacted (optional)'))+'</p>'+r18Chips('feel',r18Feels(),x.feel);
 if(kind==='ideas')body+=field('玩過幾次','Times played',num('count',x.count,5));
 if(kind==='costs')body+=field('價格 '+moneySymbol(cur),'Price '+moneySymbol(cur),num('price',r18MoneyInput(x.price,cur),10,cur==='USD'))+field('用了幾天','Days it lasted',num('days',x.days,4));
 if(kind==='timers')body+=field('分鐘數（1～120）','Minutes (1–120)',num('min',x.min,3));
 return r18Modal(r18T('編輯：'+x[cfg.key],'Edit: '+x[cfg.key]),'<form data-form="r18Item"><input type="hidden" name="ref" value="'+esc(ref)+'">'+body+'<button type="submit" class="button wide">'+esc(r18T('儲存','Save'))+'</button></form>'+after+
  (asking?'<div class="card-note" role="alert" data-r18-confirm>'+esc(r18T('確定刪除「'+x[cfg.key]+'」？刪除後無法復原。','Delete “'+x[cfg.key]+'”? This cannot be undone.'))+'</div><button type="button" class="button danger wide" data-action="r18ItemDelNow" data-id="'+esc(ref)+'">'+esc(r18T('確定刪除','Yes, delete'))+'</button>':'<button type="button" class="button outline wide r17-del" data-action="r18ItemDelAsk" data-id="'+esc(ref)+'">'+esc(r18T('刪除這一項','Delete this item'))+'</button>')+
  '<button type="button" class="button outline wide" data-action="r18ItemBack" data-id="'+esc(kind)+'">← '+esc(r18T('回清單','Back to the list'))+'</button>')}
function r18ItemSave(v){
 const {kind,x,list,d,pet}=r18Find(v.ref),cfg=R18_L[kind];if(!x)throw Error(r18T('找不到這一項，可能已經被刪除','This item no longer exists'));
 const cur=petCurrency(pet),key=r17Text(v.text,cfg.len,r18T(R18_KEY_LABEL[kind][0],'the '+R18_KEY_LABEL[kind][1].toLowerCase())),patch={};
 if(list.some(i=>i!==x&&i[cfg.key]===key))throw Error(r18T('清單裡已經有「'+key+'」','“'+key+'” is already on the list'));
 if(kind==='notes'){if([...String(v.body||'')].length>2000)throw Error(r18T('內容最多 2000 個字','The text can be at most 2000 characters'));patch.body=r18Body(String(v.body||''));patch.at=localDate();patch.pin=v.pin==='on'}
 if(kind==='wish'){patch.price=String(v.price||'').trim()?r18Money(v.price,cur,r18T('預估價格','The estimated price')):null;patch.shop=r17Text(v.shop,60,r18T('備註','The note'),false);patch.bought=r18OptDate(v.bought,r18T('買到的日期','The date bought'))}
 if(kind==='likes'){patch.tag=r17Chip(v,'tag',r18T('分類','the group'),20);patch.star=v.star==='on'}
 if(kind==='sizes'){patch.v=r17Num(v.value,0.1,300,r18T('尺寸','The size'),1);patch.unit=v.unit==='in'?'in':'cm';if(patch.v!==x.v||patch.unit!==x.unit){patch.pv=x.v;patch.pu=x.unit}patch.on=r17Date(v.on,r18T('量的日期','The date measured'))}
 if(kind==='places')patch.where=r17Text(v.where,80,r18T('位置','The place'),false);
 if(kind==='pals'){patch.owner=r17Text(v.owner,60,r18T('飼主稱呼','The owner'),false);patch.note=r17Text(v.note,120,r18T('備註','The note'),false);patch.count=r18Count(v.count,r18T('見面次數','Times met'));patch.last=r18OptDate(v.last,r18T('上次見面的日期','The date last met'));if(x.log.length)x.log[0].note=r17Text(v.lognote,80,r18T('見面備註','The meet-up note'),false)}
 if(kind==='exps'){patch.on=r18OptDate(v.on,r18T('第一次經歷的日期','The date first experienced'));patch.feel=String(v.feel||'')?r17Chip(v,'feel',r18T('反應','the reaction'),20):'';if(patch.feel&&!patch.on)throw Error(r18T('請先填第一次經歷的日期，才能記反應','Fill in the date first experienced before noting a reaction'))}
 if(kind==='ideas')patch.count=r18Count(v.count,r18T('玩過幾次','Times played'));
 if(kind==='costs'){patch.price=r18Money(v.price,cur,r18T('價格','The price'));patch.days=r17Num(v.days,1,3650,r18T('用了幾天','Days it lasted'))}
 if(kind==='timers')patch.min=r17Num(v.min,1,120,r18T('分鐘數','Minutes'));
 x[cfg.key]=key;Object.assign(x,patch);r18Live.confirm='';r18Save(d);toast(r18T('已儲存','Saved'),'success');return r18Open(kind)}
function r18ItemDelNow(ref){const {kind,id,pd,d}=r18Find(ref);if(r18Live.confirm!==ref)return r18Open(kind);pd[kind]=pd[kind].filter(i=>i.id!==id);r18Live.confirm='';if(r18Live.pick===id)r18Live.pick='';r18Save(d);toast(r18T('已刪除','Deleted'),'success');return r18Open(kind)}

/* 10. Care timer (countdown). */
function r18StopTick(){if(r18Live.tick){clearInterval(r18Live.tick);r18Live.tick=null}}
function r18TimerSheet(){
 const pet=r17NeedPet(),own=r18PetView(pet).timers;r18StopTick();
 r18Live.presets=[[r18T('刷牙','Brushing'),2],[r18T('梳毛','Grooming'),5],[r18T('訓練','Training'),3]].concat(own.map(x=>[x.name,x.min]));
 const [label,min]=r18Live.presets[0];r18Live.timer={label,total:min*60,left:min*60,end:0,running:false,done:false};
 const sheet=r18Modal(r18T('照護計時','Care timer'),r17Note('刷牙、梳毛、練習的時候倒數用。選一個時間按開始，可以暫停；時間到畫面會顯示完成。請讓 App 保持開著，關掉畫面就不會提醒。這裡不會自動記錄任何東西。','A countdown for brushing, grooming or practice. Pick a length and tap Start; you can pause. The screen shows when time is up. Keep the app open — it cannot alert you once the screen is off. Nothing is logged automatically.')+
  '<div class="r18-presets" role="group" aria-label="'+esc(r18T('計時長度','Timer length'))+'" data-r18-presets data-cols="'+(r18Live.presets.length%3&&r18Live.presets.length%2===0?2:3)+'">'+r18Live.presets.map(([n,m],i)=>'<button type="button" data-action="r18TimerSet" data-id="'+i+'" class="'+(i===0?'on':'')+'" aria-pressed="'+(i===0)+'"><span>'+esc(n)+'</span><small>'+m+' '+esc(r18T('分鐘','min'))+'</small></button>').join('')+'</div>'+
  '<p class="caption" data-r18-timer-label></p><div class="r17-timer" data-r18-clock role="timer"></div>'+
  '<div class="r17-pair"><button type="button" class="button" data-action="r18TimerToggle" data-r18-timer-go></button><button type="button" class="button outline" data-action="r18TimerReset">'+esc(r18T('重設','Reset'))+'</button></div>'+
  '<form data-form="r18TimerCustom"><label class="field">'+esc(r18T('這次自己設定幾分鐘（1～120）','Set your own minutes for this time (1–120)'))+'</label><div class="r18-set"><input class="input" name="min" inputmode="numeric" data-no-quick maxlength="3" autocomplete="off"><button type="submit" class="button">'+esc(r18T('設定','Set'))+'</button></div></form>'+
  '<h4 class="r17-h">'+esc(r18T('我常用的計時','My saved timers'))+'</h4>'+(own.length?'<div class="r17-list" data-r18-list="timers">'+own.map(x=>r18Row('timers',x,x.name,r18T(x.min+' 分鐘',x.min+' min'))).join('')+'</div>':r18Empty('還沒有自己存的計時。','No saved timers yet.'))+
  (own.length<R18_L.timers.max?r18AddForm('timers',r18T('名稱，例如：擦腳','Name, e.g. paw wipe'),'','<input class="input" name="min" inputmode="numeric" data-no-quick maxlength="3" placeholder="'+esc(r18T('分鐘','min'))+'" aria-label="'+esc(r18T('分鐘數','Minutes'))+'" autocomplete="off">'):'')+r18Back());
 r18TimerPaint();return sheet}
function r18TimerPaint(){
 const t=r18Live.timer,clock=document.querySelector('[data-r18-clock]'),go=document.querySelector('[data-r18-timer-go]'),lab=document.querySelector('[data-r18-timer-label]');if(!t||!clock||!go){r18StopTick();return}
 if(t.running){t.left=Math.max(0,Math.ceil((t.end-Date.now())/1000));if(t.left<=0){t.running=false;t.done=true;r18StopTick();try{t.times=r18TimerCount(t.label)}catch(e){r18Report(e)}try{navigator.vibrate?.([200,100,200])}catch{}toast(r18T('時間到：'+t.label,'Time is up: '+t.label),'success')}}
 clock.textContent=r17Clock(t.left);clock.toggleAttribute('data-done',t.done);
 if(lab)lab.textContent=t.done?r18T(t.label+'：完成 ✅'+(t.times?'（今天第 '+t.times+' 次）':''),t.label+': done ✅'+(t.times?' (time '+t.times+' today)':'')):r18T(t.label+'：共 '+Math.round(t.total/60)+' 分鐘',t.label+': '+Math.round(t.total/60)+' min in total');
 go.textContent=t.running?'⏸ '+r18T('暫停','Pause'):t.done?'🔁 '+r18T('再來一次','Run again'):t.left<t.total?'▶ '+r18T('繼續','Resume'):'▶ '+r18T('開始','Start')}
function r18TimerCount(label){const pet=r17NeedPet(),d=r18Read(),pd=r18PetData(d,pet),today=localDate();if(pd.tdone.day!==today)pd.tdone={day:today,n:{}};const key=r17Str(label,20);if(!key||(!Object.hasOwn(pd.tdone.n,key)&&Object.keys(pd.tdone.n).length>=12))return 0;pd.tdone.n[key]=Math.min(999,(pd.tdone.n[key]||0)+1);r18Save(d);return pd.tdone.n[key]}
function r18TimerToggle(){const t=r18Live.timer;if(!t)return r18TimerSheet();r18StopTick();if(t.done)Object.assign(t,{left:t.total,done:false,times:0});
 if(t.running){t.left=Math.max(0,Math.ceil((t.end-Date.now())/1000));t.running=false}else{t.end=Date.now()+t.left*1000;t.running=true;r18Live.tick=setInterval(r18TimerPaint,250)}r18TimerPaint()}
function r18TimerReset(){const t=r18Live.timer;if(!t)return;r18StopTick();Object.assign(t,{left:t.total,running:false,done:false,times:0});r18TimerPaint()}
function r18TimerBusy(){if(r18Live.timer?.running&&document.querySelector('[data-r18-clock]'))throw Error(r18T('正在計時，請先暫停或重設','The timer is running; pause or reset it first'))}
function r18TimerLoad(label,min,index){const t=r18Live.timer;if(!t)return;r18TimerBusy();
 Object.assign(t,{label,total:min*60,left:min*60,running:false,done:false});document.querySelectorAll('[data-action=r18TimerSet]').forEach(b=>{const on=Number(b.dataset.id)===index;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});r18TimerPaint()}
function r18TimerSet(id){const p=r18Live.presets[Number(id)];if(!p)return;return r18TimerLoad(p[0],p[1],Number(id))}
function r18TimerCustom(v,form){const min=r17Num(v.min,1,120,r18T('分鐘數','Minutes'));r18TimerLoad(r18T('自訂','Custom'),min,-1);if(form?.min)form.min.value=''}

/* 11. Cost per day. */
function r18CostsSheet(){
 const pet=r17NeedPet(),cur=petCurrency(pet),list=[...r18PetView(pet).costs].sort((a,b)=>a.price/a.days-b.price/b.days);
 return r18Modal(r18T('每日花費試算','Cost per day'),r17Note('一包飼料或一袋貓砂多少錢、用了幾天，除一除就知道每天大約多少，可以存幾筆互相對照。金額幣別跟著 '+pet.name+'（'+moneySymbol(cur)+'）。這裡只做除法，不代表哪一種比較適合牠，也不會記到基金。','Enter what a bag of food or litter cost and how many days it lasted to see the rough cost per day; save a few to compare. Amounts use '+pet.name+'’s currency ('+moneySymbol(cur)+'). This is only a division — it does not say which product suits your pet, and nothing is added to the fund.')+
  '<form data-form="r18Add" data-r18-add="costs"><input type="hidden" name="kind" value="costs"><label class="field">'+esc(r18T('品名','Item'))+'</label><input class="input" name="text" maxlength="40" autocomplete="off">'+
  '<label class="field">'+esc(r18T('價格 ','Price ')+moneySymbol(cur))+'</label><input class="input" name="price" inputmode="'+(cur==='USD'?'decimal':'numeric')+'" data-no-quick maxlength="10" autocomplete="off">'+
  '<label class="field">'+esc(r18T('用了幾天','Days it lasted'))+'</label><input class="input" name="days" inputmode="numeric" data-no-quick maxlength="4" autocomplete="off">'+
  '<details class="r18-fold" data-r18-cost-dates><summary>'+esc(r18T('不記得幾天？用日期幫你算','Not sure how many days? Work it out from dates'))+'</summary><label class="field">'+esc(r18T('開始用的那天','First day of use'))+'</label><input class="input" type="date" name="from" min="1990-01-01" max="'+localDate()+'"><label class="field">'+esc(r18T('用完的那天','Day it ran out'))+'</label><input class="input" type="date" name="to" min="1990-01-01" max="'+localDate()+'"></details>'+
  '<div class="r17-result" data-r18-cost-out role="status">'+esc(r18T('填好價格和天數，這裡會顯示每天大約多少。','Fill in the price and days to see the cost per day here.'))+'</div>'+
  '<button type="submit" class="button wide"'+(list.length>=R18_L.costs.max?' disabled':'')+'>＋ '+esc(r18T('存起來對照','Save to compare'))+'</button></form>'+
  '<h4 class="r17-h">'+esc(r18T('已存的試算（每天花費由低到高）','Saved sums (lowest cost per day first)'))+'</h4>'+
  (list.length?'<div class="r17-list" data-r18-list="costs">'+list.map(x=>r18Row('costs',x,x.name+r18T('：每天約 ',': about ')+r18PerDay(x.price,x.days,cur)+r18T('',' a day'),formatMoney(x.price,cur)+' ÷ '+r18T(x.days+' 天',x.days+' days')+' · '+r18T('30 天約 ','about ')+formatMoney(Math.round(x.price*30/x.days),cur)+r18T('',' per 30 days'))).join('')+'</div>':r18Empty('還沒有存任何試算。','No saved sums yet.'))+r18Back())}
function r18CostLive(form,target){const out=form.querySelector('[data-r18-cost-out]');if(!out)return;const cur=petCurrency(r17NeedPet());
 if(target&&(target.name==='from'||target.name==='to')&&form.from.value&&form.to.value){const a=r18Day(form.from.value),b=r18Day(form.to.value);if(!a||!b||b<a||b>localDate()){out.textContent=r18T('日期不對：用完的那天要在開始那天之後，而且不能是未來。','Check the dates: the day it ran out must be on or after the first day and not in the future.');return}form.days.value=String(Math.round((Date.parse(b+'T00:00:00Z')-Date.parse(a+'T00:00:00Z'))/86400000)+1)}
 if(!form.price.value.trim()||!form.days.value.trim()){out.textContent=r18T('填好價格和天數，這裡會顯示每天大約多少。','Fill in the price and days to see the cost per day here.');return}
 try{const price=r18Money(form.price.value,cur,r18T('價格','The price')),days=r17Num(form.days.value,1,3650,r18T('用了幾天','Days it lasted'));out.textContent=r18T('每天約 '+r18PerDay(price,days,cur)+'，30 天約 '+formatMoney(Math.round(price*30/days),cur),'About '+r18PerDay(price,days,cur)+' a day, '+formatMoney(Math.round(price*30/days),cur)+' per 30 days')}catch(e){out.textContent=e.message}}

/* 12. Unit converter. */
const R18_UNITS={weight:['⚖️','重量','Weight','公斤','kg','磅','lb',2.2046226218],length:['📏','長度','Length','公分','cm','英吋','in',1/2.54],volume:['🥤','容量','Volume','毫升','ml','液量盎司','fl oz',1/29.5735295625],temp:['🌡️','溫度','Temp','°C','°C','°F','°F',null],distance:['🛣️','距離','Distance','公里','km','英里','mi',1/1.609344]};
function r18UnitsSheet(kind){
 if(Object.hasOwn(R18_UNITS,kind))r18Live.unit=kind;const k=r18Live.unit,u=R18_UNITS[k],a=r18T(u[3],u[4]),b=r18T(u[5],u[6]);
 return r18Modal(r18T('單位換算','Unit converter'),r18CalcSwitch('units')+r17Note('國外網站或包裝上的單位看不習慣時用。只做換算，不代表建議的份量或數值。','For when a foreign website or package uses unfamiliar units. It only converts; it does not suggest any amount or value.')+
  '<div class="r18-kinds" role="group" aria-label="'+esc(r18T('換算種類','What to convert'))+'">'+Object.entries(R18_UNITS).map(([id,x])=>'<button type="button" data-action="r18UnitKind" data-id="'+id+'" class="'+(id===k?'on':'')+'" aria-pressed="'+(id===k)+'"><span aria-hidden="true">'+x[0]+'</span><span>'+esc(r18T(x[1],x[2]))+'</span></button>').join('')+'</div>'+
  '<form data-form="r18Units"><label class="field">'+esc(r18T('要換算的數字','Number to convert'))+'</label><input class="input" name="value" inputmode="decimal" data-no-quick maxlength="12" autocomplete="off">'+
  '<p class="field">'+esc(r18T('方向','Direction'))+'</p>'+r18Seg('dir',[['a',a+' → '+b],['b',b+' → '+a]],'a')+
  '<div class="r17-result" data-r18-unit-out role="status">'+esc(r18T('輸入數字後，這裡會顯示換算結果。','Type a number to see the result here.'))+'</div>'+
  '<button type="submit" class="button wide">'+esc(r18T('換算','Convert'))+'</button></form><button type="button" class="button outline wide" data-action="r18UnitCopy">📋 '+esc(r18T('複製結果','Copy the result'))+'</button>'+r18Back())}
function r18UnitCalc(kind,dir,raw){
 const s=String(raw??'').normalize('NFKC').trim(),u=R18_UNITS[kind],temp=kind==='temp';if(!s)return '';
 if(!(temp?/^-?\d+(?:\.\d{1,3})?$/:/^\d+(?:\.\d{1,3})?$/).test(s))throw Error(temp?r18T('請填數字（最多 3 位小數）','Enter a number (up to 3 decimals)'):r18T('請填數字（最多 3 位小數，不能是負數）','Enter a number (up to 3 decimals, not negative)'));
 const n=Number(s);if(Math.abs(n)>100000)throw Error(r18T('數字太大了，請填 100000 以內','The number is too large; use 100000 or less'));
 const out=temp?(dir==='b'?(n-32)*5/9:n*9/5+32):(dir==='b'?n/u[7]:n*u[7]),from=dir==='b'?r18T(u[5],u[6]):r18T(u[3],u[4]),to=dir==='b'?r18T(u[3],u[4]):r18T(u[5],u[6]);
 return n+' '+from+' = '+Math.round(out*100)/100+' '+to}
function r18UnitLive(form,strict=false){const out=form.querySelector('[data-r18-unit-out]');if(!out)return;
 try{const text=r18UnitCalc(r18Live.unit,form.dir.value,form.value.value);out.dataset.r18Ok=text?'1':'';out.textContent=text||r18T('輸入數字後，這裡會顯示換算結果。','Type a number to see the result here.');if(strict&&!text)throw Error(r18T('請先填要換算的數字','Enter a number to convert first'))}
 catch(e){out.dataset.r18Ok='';out.textContent=e.message;if(strict)throw e}}
function r18UnitCopy(){const out=document.querySelector('[data-r18-unit-out]');if(!out||out.dataset.r18Ok!=='1')throw Error(r18T('還沒有可以複製的結果','There is no result to copy yet'));return r18Copy(out.textContent)}

/* 13. Date calculator. */
function r18Pl(n,word){return n+' '+word+(n===1?'':'s')}
function r18DayIn(v,label){const s=r18Day(String(v||'').trim());if(!s)throw Error(r18T(label+'不正確（可填 1990～2100 年）',label+' is not valid (use a year from 1990 to 2100)'));return s}
function r18DaysSheet(){
 const today=localDate(),date=name=>'<input class="input" type="date" name="'+name+'" value="'+today+'" min="1990-01-01" max="2100-12-31">';
 // Let the calculator explain missing dates in its result, including partial WebKit date edits.
 return r18Modal(r18T('天數計算','Date calculator'),r18CalcSwitch('days')+r17Note('算兩個日期差幾天，或某一天的幾天、幾週、幾個月之後（之前）是哪一天，例如「14 天後是星期幾」。只算日期，不代表任何照護建議。','Work out the days between two dates, or which day falls a number of days, weeks or months after (or before) a date — e.g. “what day is it in 14 days”. Dates only; this is not care advice.')+
  '<h4 class="r17-h">'+esc(r18T('兩個日期差幾天','Days between two dates'))+'</h4><form data-form="r18Between" novalidate><label class="field">'+esc(r18T('開始日','Start date'))+'</label>'+date('from')+'<label class="field">'+esc(r18T('結束日','End date'))+'</label>'+date('to')+
  '<button type="submit" class="button wide">'+esc(r18T('計算差幾天','Work out the difference'))+'</button><div class="r17-result" data-r18-between-out role="status" hidden></div></form>'+
  '<h4 class="r17-h">'+esc(r18T('往後或往前算','Count forward or back'))+'</h4><form data-form="r18Shift" novalidate><label class="field">'+esc(r18T('從哪一天算起','Starting from'))+'</label>'+date('base')+
  '<label class="field">'+esc(r18T('數字（1～3650）','Number (1–3650)'))+'</label><input class="input" name="n" inputmode="numeric" data-no-quick maxlength="4" autocomplete="off">'+
  '<p class="field">'+esc(r18T('單位','Unit'))+'</p>'+r18Seg('unit',[['d',r18T('天','Days')],['w',r18T('週','Weeks')],['m',r18T('個月','Months')]],'d')+
  '<p class="field">'+esc(r18T('方向','Direction'))+'</p>'+r18Seg('dir',[['after',r18T('之後','After')],['before',r18T('之前','Before')]],'after')+
  '<button type="submit" class="button wide">'+esc(r18T('計算是哪一天','Work out the date'))+'</button><div class="r17-result" data-r18-shift-out role="status" hidden></div></form>'+r18Back())}
function r18Show(sel,text){const out=document.querySelector(sel);if(out){out.hidden=false;out.textContent=text}}
function r18Between(v){
 const from=r18DayIn(v.from,r18T('開始日','The start date')),to=r18DayIn(v.to,r18T('結束日','The end date')),n=Math.abs(Math.round((Date.parse(to+'T00:00:00Z')-Date.parse(from+'T00:00:00Z'))/86400000)),w=Math.floor(n/7),rem=n%7;
 r18Show('[data-r18-between-out]',r18T(from+' 到 '+to+' 相差 '+n+' 天'+(n>=7?'（'+w+' 週'+(rem?'又 '+rem+' 天':'')+'）':''),r18Pl(n,'day')+' between '+from+' and '+to+(n>=7?' ('+r18Pl(w,'week')+(rem?' and '+r18Pl(rem,'day'):'')+')':'')))}
function r18Shift(v){
 const base=r18DayIn(v.base,r18T('起算日','The starting date')),n=r17Num(v.n,1,3650,r18T('數字','The number')),unit=['d','w','m'].includes(v.unit)?v.unit:'d',sign=v.dir==='before'?-1:1;let res;
 if(unit==='m'){const [y,m,d]=base.split('-').map(Number),total=m-1+sign*n,ny=y+Math.floor(total/12),nm=((total%12)+12)%12,last=new Date(Date.UTC(ny,nm+1,0)).getUTCDate();res=String(ny).padStart(4,'0')+'-'+String(nm+1).padStart(2,'0')+'-'+String(Math.min(d,last)).padStart(2,'0')}
 else res=addDays(base,sign*n*(unit==='w'?7:1));
 if(!r18Day(res))throw Error(r18T('結果超出可計算的範圍（1990～2100 年）','The result is outside the supported range (1990–2100)'));
 const wd=new Date(res+'T00:00:00Z').getUTCDay(),uz={d:'天',w:'週',m:'個月'}[unit],ue={d:'day',w:'week',m:'month'}[unit];
 r18Show('[data-r18-shift-out]',r18T(base+' 的 '+n+' '+uz+(sign<0?'之前':'之後')+'是 '+res+'（星期'+'日一二三四五六'[wd]+'）',r18Pl(n,ue)+(sign<0?' before ':' after ')+base+' is '+res+' ('+['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][wd]+')'))}

/* 14. Search across the notebook and the round-17 device lists. */
function r18SearchSheet(){
 const pet=r17NeedPet();
 return r18Modal(r18T('搜尋清單','Search the lists'),r17Note('找 '+pet.name+' 存在這台裝置上的清單：記事、願望清單、喜好、物品位置、玩伴、釘選備忘、出門清單、訓練，以及共用的醫院電話。日記和健康紀錄請用回憶頁的「搜尋所有紀錄」。','Find '+pet.name+'’s lists kept on this device: notes, wishlist, likes, item places, playmates, pinned notes, outing list and training, plus the shared vet contacts. For diary and health records use “Search all records” on the Memories page.')+
  '<form data-form="r18Search"><div class="r17-add"><input class="input" name="q" maxlength="40" placeholder="'+esc(r18T('想找的字','Words to find'))+'" aria-label="'+esc(r18T('想找的字','Words to find'))+'" autocomplete="off"><button type="submit" class="button" aria-label="'+esc(r18T('搜尋','Search'))+'">🔎</button></div></form>'+(()=>{const recent=r18PetView(pet).recent;return recent.length?'<div data-r18-recent><p class="field">'+esc(r18T('最近找過','Recent searches'))+'</p><div class="r18-recent">'+recent.map(q=>'<button type="button" class="button outline" data-action="r18SearchAgain" data-id="'+esc(q)+'">'+esc(q)+'</button>').join('')+'<button type="button" class="button outline" data-action="r18SearchClear">✕ '+esc(r18T('清除','Clear'))+'</button></div></div>':''})()+'<div data-r18-results role="status">'+r18Empty('輸入想找的字，結果會顯示在這裡。','Type what you are looking for; results appear here.')+'</div>'+r18Back())}
function r18RecentAdd(q){const text=r17Str(String(q||''),40);if(!text)return;const pet=r17NeedPet(),d=r18Read(),pd=r18PetData(d,pet);if(pd.recent[0]===text)return;pd.recent=[text,...pd.recent.filter(x=>x!==text)].slice(0,5);r18Save(d)}
function r18SearchAgain(q){const input=document.querySelector('form[data-form=r18Search] [name=q]');if(!input)return r18SearchSheet();input.value=String(q||'');r18SearchRun(input.value)}
function r18SearchClear(){const pet=r17NeedPet(),d=r18Read();r18PetData(d,pet).recent=[];r18Save(d);return r18SearchSheet()}
function r18SearchRun(q,strict=false){
 const out=document.querySelector('[data-r18-results]');if(!out)return;const pet=r17NeedPet(),needle=String(q||'').normalize('NFKC').trim().toLowerCase();
 if(!needle){out.innerHTML=r18Empty('輸入想找的字，結果會顯示在這裡。','Type what you are looking for; results appear here.');if(strict)throw Error(r18T('請先輸入想找的字','Type something to search for first'));return}
 const pd=r18PetView(pet),hits=[],has=(...vals)=>vals.some(v=>String(v??'').normalize('NFKC').toLowerCase().includes(needle)),tool=a=>{const t=r18Meta(a);return t[1]+' '+r18T(t[2],t[3])};
 const scan=(kind,fields,sub)=>{for(const x of r18List(pd,kind)||[])if(has(...fields.map(f=>x[f])))hits.push([x[R18_L[kind].key],tool(R18_SHEET[kind]),sub?sub(x):'','r18ItemEdit',kind+':'+x.id])};
 scan('notes',['title','body'],x=>{const flat=x.body.replace(/\n/g,' '),i=flat.normalize('NFKC').toLowerCase().indexOf(needle);return i<0?'':[...flat.slice(Math.max(0,i-10),i+30)].join('')});
 scan('wish',['name','shop'],x=>x.shop);scan('likes',['text','tag'],x=>x.tag);scan('sizes',['part']);scan('places',['item','where'],x=>x.where);scan('pals',['name','owner','note'],x=>[x.owner,x.note].filter(Boolean).join(' · '));
 scan('exps',['name','feel'],x=>x.feel);scan('ideas',['text']);scan('costs',['name']);scan('timers',['name']);
 const old=r17PetView(pet);for(const x of old.pins)if(has(x.text))hits.push([x.text,tool('r17Pins'),'','r17Pins','']);for(const x of old.trip||[])if(has(x.text))hits.push([x.text,tool('r17Trip'),'','r17Trip','']);for(const x of old.tricks)if(has(x.name))hits.push([x.name,tool('r17Tricks'),'','r17Tricks','']);
 for(const c of r17Read().contacts)if(has(c.name,c.kind,c.phone,c.address,c.note))hits.push([c.name,tool('r17Contacts'),[c.kind,c.phone].filter(Boolean).join(' · '),'r17Contacts','']);
 const html='<p class="caption" data-r18-hit-count>'+esc(hits.length?r18T('找到 '+hits.length+' 筆','Found '+hits.length):r18T('找不到「'+needle+'」。','Nothing matches “'+needle+'”.'))+'</p>'+
  (hits.length?'<div class="r17-list">'+hits.slice(0,60).map(([main,where,sub,action,id])=>'<div class="r17-item" data-r18-hit><div class="r18-text"><strong>'+esc(main)+'</strong><small>'+esc(where+(sub?' · '+sub:''))+'</small></div><button type="button" class="mini-button" data-action="'+action+'" data-id="'+esc(id)+'">'+esc(r18T('開啟','Open'))+'</button></div>').join('')+'</div>':'');out.innerHTML=html;return hits.length}

/* 15. One export / import for everything kept on this device: the round-17 lists and contacts plus the lists above. */
function r18PortCount(){
 const a=r17Read(),b=r18Read(),pets=new Set();let items=0;
 for(const p of meta.state.pets){
  if(Object.hasOwn(a.pets,p.id)){pets.add(p.id);const v=a.pets[p.id];items+=v.pins.length+(v.trip||[]).length+v.tricks.length+(v.goalMin!==null?1:0)+(v.targetKg!==null?1:0)}
  if(Object.hasOwn(b.pets,p.id)){pets.add(p.id);for(const k of Object.keys(R18_L))items+=(b.pets[p.id][k]||[]).length}}
 return [a.contacts.length,pets.size,items]}
function r18PortSheet(){
 const [contacts,pets,items]=r18PortCount(),imp=r18Live.imported,asking=imp&&r18Live.confirm==='import',can=imp&&(imp.matched.length||imp.contacts!==null);
 return r18Modal(r18T('匯出／匯入裝置上的清單','Export / import the lists on this device'),r17Note('醫院電話、釘選備忘、出門清單、訓練、活動目標、目標體重，以及記事本、願望清單、喜好、尺寸、物品位置、玩伴、新體驗、遊戲點子、每日花費，都存在這台裝置，不在雲端，也不在完整備份 ZIP 裡。換手機或清除瀏覽器資料前，請先在這裡匯出成一個檔案。匯出永遠免費。','Vet contacts, pinned notes, outing lists, training, activity goals and target weights, plus notes, wishlist, likes, sizes, item places, playmates, new experiences, play ideas and cost sums all live on this device; they are not in the cloud or in the full ZIP backup. Export them here as one file before changing phones or clearing browser data. Export is always free.')+
  '<p class="caption" data-r18-port-count>'+esc(r18T('目前有：聯絡人 '+contacts+' 筆、'+pets+' 隻毛孩、共 '+items+' 筆清單資料','Currently: '+contacts+' contacts and '+items+' list items for '+pets+' pets'))+'</p>'+
  '<button type="button" class="button wide" data-action="r18Export">'+esc(r18T('準備匯出檔','Prepare the export file'))+'</button><div data-r18-export></div>'+
  '<h4 class="r17-h">'+esc(r18T('從檔案匯入','Import from a file'))+'</h4><label class="field" for="r18-import-file">'+esc(r18T('選擇先前匯出的檔案（.json，舊版的工具箱或生活手帳匯出檔也可以）','Choose a file you exported earlier (.json; older toolbox or notebook exports also work)'))+'</label><input class="input" id="r18-import-file" type="file" accept="application/json,.json" data-r18-import>'+
  '<div data-r18-import-preview>'+(imp?'<div class="card-note" role="status">'+esc(r18T('檔案內容：'+(imp.contacts!==null?'聯絡人 '+imp.contacts.length+' 筆':'不含聯絡人')+'；對得上的毛孩：'+(imp.matched.map(m=>m.name+'（'+m.count+' 筆）').join('、')||'沒有')+(imp.skipped?'；找不到對應而略過 '+imp.skipped+' 隻':''),'File contents: '+(imp.contacts!==null?imp.contacts.length+' contacts':'no contacts')+'; matching pets: '+(imp.matched.map(m=>m.name+' ('+m.count+' items)').join(', ')||'none')+(imp.skipped?'; '+imp.skipped+' skipped (no matching pet)':'')))+'</div>'+
   (!can?'':asking?'<div class="card-note" role="alert" data-r18-confirm>'+esc(r18T('匯入會取代'+(imp.contacts!==null?'這台裝置上的聯絡人，以及':'')+'上面對得上的毛孩在這台裝置上的清單（只取代檔案裡有的部分）；其他毛孩不變。確定嗎？','Importing replaces '+(imp.contacts!==null?'the contacts on this device and ':'')+'the lists on this device for the matching pets above (only the parts the file contains); other pets stay as they are. Continue?'))+'</div><button type="button" class="button danger wide" data-action="r18ImportNow">'+esc(r18T('確定匯入並取代','Yes, import and replace'))+'</button>':'<button type="button" class="button outline wide" data-action="r18ImportAsk">'+esc(r18T('匯入這個檔案','Import this file'))+'</button>'):'')+'</div>'+r18Back())}
function r18Export(){
 const a=r17Read(),b=r18Read(),pets={},notebook={};
 for(const p of meta.state.pets){if(Object.hasOwn(a.pets,p.id))pets[p.id]={name:p.name,...a.pets[p.id]};if(Object.hasOwn(b.pets,p.id))notebook[p.id]={name:p.name,...b.pets[p.id]}}
 const body=JSON.stringify({schema:'pawdays-toolbox',version:2,exported_on:localDate(),contacts:a.contacts,pets,notebook},null,1),sheet=document.querySelector('.modal'),box=sheet?.querySelector('[data-r18-export]');if(!box)return;
 if(sheet._customExportURL)URL.revokeObjectURL(sheet._customExportURL);const url=URL.createObjectURL(new Blob([body],{type:'application/json'}));sheet._customExportURL=url;
 box.innerHTML='<a class="button wide" data-r18-download download="pawdays-toolbox-'+localDate().replace(/-/g,'')+'.json" href="'+esc(url)+'">⬇️ '+esc(r18T('下載匯出檔','Download the export file'))+'</a><p class="smallprint">'+esc(r18T('檔案裡有聯絡電話和你寫的記事、備忘，請自己保管好。','The file contains phone numbers and your notes; keep it somewhere safe.'))+'</p>'}
async function r18ImportFile(file){
 if(!file)return;if(file.size>3145728)throw Error(r18T('檔案太大，這不是 PawDays 清單匯出檔','The file is too large to be a PawDays list export'));let raw;try{raw=JSON.parse(await file.text())}catch{throw Error(r18T('讀不懂這個檔案，請選擇先前匯出的 .json 檔','This file could not be read; choose a .json file you exported earlier'))}
 const obj=x=>!!x&&typeof x==='object'&&!Array.isArray(x),isBox=obj(raw)&&raw.schema==='pawdays-toolbox'&&(raw.version===1||raw.version===2),isBook=obj(raw)&&raw.schema==='pawdays-notebook'&&raw.version===1;
 if(!(isBox||isBook)||!obj(raw.pets))throw Error(r18T('這不是 PawDays 清單匯出檔','This is not a PawDays list export'));
 const boxRaw=isBox?raw.pets:{},bookRaw=isBook?raw.pets:(raw.version===2&&obj(raw.notebook)?raw.notebook:{}),box=r17Clean(isBox?raw:null),book=r18Clean({pets:bookRaw}),matched=[],used=new Set();let skipped=0;
 for(const id of new Set([...Object.keys(box.pets),...Object.keys(book.pets)])){
  const a=Object.hasOwn(box.pets,id)&&!r17PetEmpty(box.pets[id])?box.pets[id]:null,b=Object.hasOwn(book.pets,id)&&!r18PetEmpty(book.pets[id])?book.pets[id]:null;if(!a&&!b)continue;
  const name=r17Str(boxRaw[id]?.name,60)||r17Str(bookRaw[id]?.name,60),byId=meta.state.pets.find(p=>p.id===id),byName=meta.state.pets.filter(p=>p.name===name),pet=byId||(byName.length===1?byName[0]:null);
  if(pet&&!used.has(pet.id)){used.add(pet.id);matched.push({id:pet.id,name:pet.name,box:a,book:b,count:(a?a.pins.length+(a.trip||[]).length+a.tricks.length+(a.goalMin!==null?1:0)+(a.targetKg!==null?1:0):0)+(b?Object.keys(R18_L).reduce((n,k)=>n+(b[k]||[]).length,0):0)})}else skipped++}
 r18Live.imported={contacts:isBox?box.contacts:null,matched,skipped};r18Live.confirm='';return r18PortSheet()}
function r18ImportNow(){
 const imp=r18Live.imported;if(!imp||r18Live.confirm!=='import'||!(imp.matched.length||imp.contacts!==null))return r18PortSheet();
 const a=r17Read(),b=r18Read();if(imp.contacts!==null)a.contacts=imp.contacts;
 for(const m of imp.matched)if(meta.state.pets.some(p=>p.id===m.id)){if(m.box)a.pets[m.id]=m.box;if(m.book)b.pets[m.id]=m.book}
 r18Live.imported=null;r18Live.confirm='';r17Save(a);r18Save(b);toast(r18T('已匯入清單資料','List data imported'),'success');return r18PortSheet()}

/* Page decoration: the tools that belong to Health, Activity and Memories sit on those pages in the app's own tile panel. */
function r18Panel(key,pet){
 const page=R18_PAGES[key],n=page.tools.length,even=n===2||n===4,panel=document.createElement('div');panel.className='cl-panel'+(even?' fi-panel':'');panel.dataset.r18Panel=key;panel.dataset.noTranslate='';panel.setAttribute('role','group');panel.setAttribute('aria-label',r18T(...page.title));
 const open=key==='fund'?r18PetView(pet).wish.filter(x=>!x.bought).length:0,sub={r17Miles:r18T('和新體驗','and new experiences'),r18Wish:open?r18T(open+' 項還沒買',open+' to buy'):''};
 panel.innerHTML='<div class="cl-panel-title">'+esc(r18T(...page.title))+'</div><div class="cl-tools"'+(even?' data-n="'+n+'"':'')+'>'+page.tools.map(a=>{const [,e,zh,en]=r18Meta(a);return '<button type="button" class="button outline cl-tile" data-cl-tile data-action="'+a+'"><span class="cl-ic" aria-hidden="true">'+e+'</span>'+esc(r18T(zh,en))+(sub[a]?'<span class="cl-sub">'+esc(sub[a])+'</span>':'')+'</button>'}).join('')+'</div>';return panel}
function r18Decorate(){
 const screen=document.getElementById('screen'),pet=currentPet();if(!screen||!pet)return;
 if(Object.hasOwn(R18_PAGES,meta.tab)&&!screen.querySelector('[data-r18-panel]')){
  const panel=r18Panel(meta.tab,pet);
  if(meta.tab==='walk'){const after=screen.querySelector('.walk-circle')?.nextElementSibling;if(after?.matches?.('button'))after.after(panel);else r17Place(screen,panel)}
  else if(meta.tab==='diary'){const before=screen.querySelector(':scope > section');if(before)before.before(panel);else r17Place(screen,panel)}
  else{const before=screen.querySelector(':scope > .section-row');if(before)before.before(panel);else r17Place(screen,panel)}}
}
function r18Styles(){
 if(document.getElementById('r18-style'))return;const s=document.createElement('style');s.id='r18-style';
 s.textContent='.r18-text{flex:1;min-width:0;display:grid;gap:2px;padding:8px 12px;border-radius:12px;background:var(--bg);overflow-wrap:anywhere}.r18-text small,.r18-card-text small{color:var(--muted);overflow-wrap:anywhere}.r18-sub{display:block;font-weight:400;color:var(--muted);font-size:13px}.r17-item .mini-button.r18-share-mini{min-width:44px;font-size:18px}[data-r18-share] textarea{width:100%;min-height:150px;font-size:16px}'+
  '.r18-card{display:grid;gap:8px;padding:10px 12px;border-radius:14px;background:var(--bg)}.r18-card-text{display:grid;gap:2px;overflow-wrap:anywhere}.r18-card .r17-pair{margin:0}.r18-card .button{padding-left:6px;padding-right:6px}'+
  '.r18-seg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:6px;margin:6px 0}'+
  '.r18-add3{display:grid;grid-template-columns:minmax(0,1fr) 84px 56px;gap:8px;margin:8px 0;align-items:center}.r18-add3 .button{margin:0;min-height:48px;font-size:22px;padding:0}.r18-add3 .input{margin:0;min-width:0}'+
  '.r18-set{display:grid;grid-template-columns:minmax(0,1fr) 96px;gap:8px;align-items:center}.r18-set .button{margin:0;min-height:48px}.r18-set .input{margin:0}'+
  '.r18-area{min-height:180px;resize:vertical;line-height:1.5}'+
  '.r18-fold{margin:8px 0}.r18-fold>summary{display:flex;align-items:center;min-height:44px;padding:0 4px;font-weight:700;color:var(--green);cursor:pointer}.r18-fold[open]>summary{margin-bottom:4px}'+
  '.r18-recent{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px}.r18-recent .button{flex:1 1 calc(33.333% - 6px);min-width:0;margin:0;min-height:44px;padding:6px 8px;overflow-wrap:anywhere}'+
  '.r18-presets{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.r18-presets button{flex:1 1 calc(33.333% - 6px);min-width:0}.r18-presets[data-cols="2"] button{flex-basis:calc(50% - 6px)}.r18-kinds{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin:10px 0}'+
  '.r18-presets button,.r18-kinds button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:52px;padding:6px 2px;border-radius:12px;border:1.5px solid var(--line);background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-weight:700;font-size:13px;cursor:pointer;overflow-wrap:anywhere;text-align:center}.r18-presets small{font-weight:400;color:inherit;opacity:.85}'+
  '.r18-presets button.on,.r18-kinds button.on{background:var(--action-bg,var(--green));border-color:var(--action-bg,var(--green));color:var(--action-ink,#fff)}.r18-presets button:focus-visible,.r18-kinds button:focus-visible{outline:3px solid var(--green);outline-offset:2px}'+
  '[data-r18-clock][data-done]{color:var(--green)}';
 document.head.append(s)}

const R18_ACTIONS={r17Tools:()=>r18Toolbox(),r18Leave:()=>close(),r18Notes:()=>r18NotesSheet(),r18NoteCopy:id=>r18NoteCopy(id),r18Wish:()=>r18WishSheet(),r18WishToggle:id=>r18WishToggle(id),r18WishShare:id=>r18WishShare(id),r18ShareCopy:()=>r18ShareCopy(),r18ShareSend:()=>r18ShareSend(),r18WishCopy:()=>r18WishCopy(),r18IdeaOldest:()=>r18IdeaOldest(),r18ExpFilter:id=>{r18Live.expTodo=id==='todo';return r18ExpsSheet()},r18SearchAgain:q=>r18SearchAgain(q),r18SearchClear:()=>r18SearchClear(),r18Likes:()=>r18LikesSheet(),r18LikesCopy:()=>r18LikesCopy(),
 r18Sizes:()=>r18SizesSheet(),r18SizesCopy:()=>r18SizesCopy(),r18Places:()=>r18PlacesSheet(),r18Pals:()=>r18PalsSheet(),r18PalMet:id=>r18PalMet(id),r18Exps:()=>{r18Live.expTodo=false;return r18ExpsSheet()},r18ExpTick:id=>r18ExpTick(id),
 r18Ideas:()=>{r18Live.pick='';return r18IdeasSheet()},r18IdeaPick:()=>r18IdeaPick(),r18IdeaPlayed:()=>r18IdeaPlayed(),
 r18Timer:()=>r18TimerSheet(),r18TimerSet:id=>r18TimerSet(id),r18TimerToggle:()=>r18TimerToggle(),r18TimerReset:()=>r18TimerReset(),r18Costs:()=>r18CostsSheet(),
 r18Units:()=>r18UnitsSheet(),r18UnitKind:id=>r18UnitsSheet(id),r18UnitCopy:()=>r18UnitCopy(),r18Days:()=>r18DaysSheet(),r18Search:()=>r18SearchSheet(),
 r18Port:()=>{r18Live.imported=null;r18Live.confirm='';return r18PortSheet()},r18Export:()=>r18Export(),r18ImportAsk:()=>{r18Live.confirm='import';return r18PortSheet()},r18ImportNow:()=>r18ImportNow(),
 r18ItemEdit:ref=>{if(String(ref).startsWith('timers:'))r18TimerBusy();r18Live.confirm='';return r18ItemForm(ref)},r18ItemDelAsk:ref=>{r18Live.confirm=ref;return r18ItemForm(ref)},r18ItemDelNow:ref=>r18ItemDelNow(ref),r18ItemBack:kind=>{if(r18Dirty()&&r18Live.confirm!=='leave'){r18Live.confirm='leave';toast(r18T('還有未儲存的修改；要放棄的話，再按一次「回清單」','You have unsaved changes; tap “Back to the list” again to discard them'),'warning');return}r18Live.confirm='';if(!Object.hasOwn(R18_SHEET,kind))return r18Toolbox();return r18Open(kind)}};
/* Calculators and search save nothing, so their input errors are shown in place instead of as a failed save. */
function r18Soft(fn,sel){try{return fn()}catch(e){if(sel)r18Show(sel,e.message);toast(e.message,'error')}}
const R18_FORMS={r18Add:v=>r18Add(v),r18Item:v=>r18ItemSave(v),r18TimerCustom:(v,form)=>r18Soft(()=>r18TimerCustom(v,form)),r18Units:(v,form)=>r18Soft(()=>r18UnitLive(form,true)),
 r18Between:v=>r18Soft(()=>r18Between(v),'[data-r18-between-out]'),r18Shift:v=>r18Soft(()=>r18Shift(v),'[data-r18-shift-out]'),r18Search:v=>r18Soft(()=>{if(r18SearchRun(v.q,true))r18RecentAdd(v.q)})};
/* An edit form with typed-but-unsaved text is protected like the app's own forms: closing asks first. */
function r18Dirty(){const sheet=document.querySelector('.modal');return !!sheet?.querySelector('form[data-form=r18Item]')&&sheet._initial!==modalDraftSnapshot(sheet)}
const r18BaseDirty=sheetHasUnsavedChanges;
sheetHasUnsavedChanges=function(sheet){if(sheet?.querySelector('form[data-form=r18Item]'))return sheet._initial!==modalDraftSnapshot(sheet);return r18BaseDirty(sheet)};
const r18BaseMiles=r17MilesSheet;
r17MilesSheet=function(...args){const r=r18BaseMiles.apply(this,args),host=document.querySelector('.modal [data-r17-sheet]');if(host&&!host.querySelector('[data-r18-miles-switch]'))host.insertAdjacentHTML('afterbegin',r18MilesSwitch('miles'));return r};
const r18BaseRender=render,r18BaseAction=handleAction,r18BaseSubmit=handleSubmit;
render=function(...args){const r=r18BaseRender.apply(this,args);try{r18Styles();r18Decorate()}catch(e){r18Report(e)}return r};
handleAction=async function(action,id,slot,...rest){if(Object.hasOwn(R18_PLACE,action))r18Live.tool=action;if(Object.hasOwn(R18_ACTIONS,action))return R18_ACTIONS[action](id,slot);return r18BaseAction(action,id,slot,...rest)};
handleSubmit=async function(form,submitter=null){const type=form?.dataset?.form;if(Object.hasOwn(R18_FORMS,type))return R18_FORMS[type](Object.fromEntries(new FormData(form)),form);return r18BaseSubmit(form,submitter)};
document.addEventListener('change',event=>{
 const t=event.target;
 if(t?.matches?.('[data-r18-import]')){const file=t.files?.[0];r18ImportFile(file).catch(e=>{t.value='';toast(e.message||r18T('匯入失敗','Import failed'),'error')})}
 const units=t?.closest?.('form[data-form=r18Units]');if(units)r18UnitLive(units);
});
document.addEventListener('click',event=>{
 const button=event.target?.closest?.('[data-r18-clear-date]');
 if(button)r18ClearDate(button);
});
/* Opening a search result remembers the words that found it. */
document.addEventListener('click',event=>{if(event.target?.closest?.('[data-r18-hit] button')){try{r18RecentAdd(document.querySelector('form[data-form=r18Search] [name=q]')?.value)}catch(e){r18Report(e)}}},true);
document.addEventListener('input',event=>{
 const t=event.target,cost=t?.closest?.('form[data-r18-add=costs]'),units=t?.closest?.('form[data-form=r18Units]'),search=t?.closest?.('form[data-form=r18Search]');
 try{if(cost)r18CostLive(cost,t);if(units)r18UnitLive(units);if(search)r18SearchRun(search.q.value)}catch(e){r18Report(e)}
});
try{r18Styles();r18Decorate()}catch(e){r18Report(e)}
