/* Claude round 21 (2026-11-17): sixteen additions inside the existing 🛒 supplies tool (Health tab), see
   docs/CLAUDE_ROUND_20261117E.md. PD30 candidate R17 (food purchases, batches and keeping dates).
   No new entry point: everything is reached from the supplies list, its edit sheet and one "record a restock" sheet.
   Hooked by wrapping the supplies functions after every earlier block, so no existing app.js line changes
   (node scripts/sync_claude_round21.cjs). The extra fields live inside each supply item under `r21`, so they travel with
   the pet's own profile (backup, cloud) exactly like the supply itself; items without `r21` keep working unchanged.
   Records only: nothing here judges food, health or doses, predicts anything, or suggests products or shops. */
const R21_MAX_BUYS=24,R21_OPEN_CHIPS=[3,7,14,30,60];
const r21Live={confirm:'',pending:null};
const r21T=(zh,en)=>uiCopy(zh,en);
function r21Report(e){try{insightReport(e)}catch{}}
function r21Str(v,max){return typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,max).join(''):''}
function r21Int(v,min,max){return Number.isInteger(v)&&v>=min&&v<=max?v:null}
function r21Day(v){const s=String(v||'');return validDate(s)&&s>='1990-01-01'&&s<='2100-12-31'?s:null}
/* Normalised view of the round-21 data of one supply item (never throws, never trusts stored shapes). */
function r21Of(s){const r=s&&typeof s.r21==='object'&&s.r21&&!Array.isArray(s.r21)?s.r21:{};
 const buys=(Array.isArray(r.buys)?r.buys:[]).map(b=>({on:r21Day(b?.on),qty:r21Int(b?.qty,1,99),price:r21Int(b?.price,100,999999900),shop:r21Str(b?.shop,30),lot:r21Str(b?.lot,40)})).filter(b=>b.on&&b.qty).slice(-R21_MAX_BUYS);
 const u=r.undo&&typeof r.undo==='object'&&!Array.isArray(r.undo)?r.undo:null;
 const undo=u&&r21Day(u.opened_on)?{opened_on:u.opened_on,expires_on:r21Day(u.expires_on)||'',lot:r21Str(u.lot,40),spare:r21Int(u.spare,0,99)??0,remind:u.remind===true,history:(Array.isArray(u.history)?u.history:[]).filter(x=>r21Day(x)).slice(-6),at:r21Day(u.at)}:null;
 return {spare:r21Int(r.spare,0,99)??0,lot:r21Str(r.lot,40),open_days:r21Int(r.open_days,1,365),paused:r.paused===true,buys,undo}}
function r21Pack(o){const out={spare:o.spare,lot:o.lot,open_days:o.open_days,paused:o.paused,buys:o.buys.slice(-R21_MAX_BUYS)};if(o.undo)out.undo=o.undo;return out}
function r21Money(v,cur){
 const s=String(v??'').normalize('NFKC').replace(/[,\s]/g,'');if(!s)return null;
 if(cur==='USD'){if(!/^\d+(?:\.\d{1,2})?$/.test(s))throw Error(r21T('價格請填數字（美元最多 2 位小數）','Price must be a number (up to 2 decimals)'))}
 else if(!/^\d+$/.test(s))throw Error(r21T('價格請填整數（新台幣不用小數）','Price must be a whole number (no decimals for NT$)'));
 const minor=Math.round(Number(s)*100);if(minor<100||minor>999999900)throw Error(r21T('價格要在 1～9,999,999 之間','Price must be between 1 and 9,999,999'));return minor}
function r21Whole(v,min,max,zh,en){const s=String(v??'').normalize('NFKC').trim();if(!s)return null;
 if(!/^\d+$/.test(s)||+s<min||+s>max)throw Error(r21T(zh+'請填 '+min+'～'+max+' 的整數',en+' must be a whole number from '+min+' to '+max));return +s}
function r21Text(v,max,zh,en){const s=String(v??'').normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim();
 if([...s].length>max)throw Error(r21T(zh+'最多 '+max+' 個字',en+': at most '+max+' characters'));return s}
function r21Packs(n){return r21T(n+' 包',n+(n===1?' pack':' packs'))}
/* Unit price of a priced purchase, in minor units (rounded). */
function r21Unit(b){return b.price===null?null:Math.round(b.price/b.qty)}
function r21PricedBuys(s){return r21Of(s).buys.filter(b=>b.price!==null)}
/* C-R21-F13: open-after-opening keeping date (owner-entered "use within N days of opening"). */
function r21OpenLeft(s){const o=r21Of(s);if(!o.open_days)return null;return dayNumber(addDays(s.opened_on,o.open_days))-dayNumber(localDate())}
function r21OpenState(s){const l=r21OpenLeft(s);return l===null?'none':l<0?'expired':l<=3?'soon':'ok'}
/* C-R21-F15: the last 365 days of purchases the owner recorded. */
function r21Year(s){const from=addDays(localDate(),-364),b=r21Of(s).buys.filter(x=>x.on>=from);return {count:b.length,packs:b.reduce((a,x)=>a+x.qty,0),total:b.reduce((a,x)=>a+(x.price||0),0),priced:b.filter(x=>x.price!==null).length}}
function r21Shops(p){const seen=[];for(const s of supList(p))for(const b of r21Of(s).buys.slice().reverse())if(b.shop&&!seen.includes(b.shop))seen.push(b.shop);return seen.slice(0,6)}

/* ---- Paused items (C-R21-F12): no "running low / expiring" state, no reminders, not on the shopping list. ---- */
const r21BaseState=supState,r21BaseExpState=supExpState,r21BaseReminders=supReminders,r21BaseNextExpiry=supNextExpiry;
supState=function(s){return r21Of(s).paused?'ok':r21BaseState(s)};
supExpState=function(s){return s&&r21Of(s).paused?'none':r21BaseExpState(s)};
supReminders=function(p){return r21BaseReminders(p).filter(s=>!r21Of(s).paused)};
supNextExpiry=function(pet){const n=r21BaseNextExpiry(pet);if(!n||!pet)return n;const live=supList(pet).filter(x=>!r21Of(x).paused&&x.remind&&supExpLeft(x)!==null&&supExpLeft(x)>=-30).sort((a,b)=>supExpLeft(a)-supExpLeft(b))[0];
 return live?{e:supExpState(live)==='expired'?'⛔':supExpState(live)==='soon'?'⚠️':'🛒',label:live.name,when:supExpText(live),action:'supplyOpen'}:null};

/* ---- Saving: keep round-21 data through the original edit form, which rebuilds the item without it. ---- */
const r21BaseSave=supSave;
supSave=async function(petId,list,message){
 const old=supList(currentPet()),pend=r21Live.pending;
 const next=list.map(x=>{let y=x;const was=old.find(o=>o.id===x.id);if(y.r21===undefined&&was&&was.r21!==undefined)y={...y,r21:was.r21};
  if(pend&&(pend.id?x.id===pend.id:!was))y={...y,r21:r21Pack({...r21Of(y),...pend.data})};return y});
 return r21BaseSave(petId,next,message)};

/* ---- List rows ---- */
const r21BaseRow=supRow;
supRow=function(s){let html=r21BaseRow(s);const o=r21Of(s),p=currentPet(),cur=petCurrency(p),lines=[];
 /* The delete link leaves the list: deleting now lives in the edit sheet with a second tap (owner rule). */
 html=html.replace(/<button[^>]*data-action="supplyDelete"[^>]*>[^<]*<\/button>/,'');
 if(o.paused)html=html.replace(/<span class="sup-pill" data-state="[a-z]+">[^<]*<\/span>/,'<span class="sup-pill" data-state="paused">'+esc(r21T('⏸ 已暫停','⏸ Paused'))+'</span>').replace('<li class="sup-item"','<li class="sup-item" data-r21-paused');
 if(o.paused)lines.push('<p class="caption r21-line" data-r21-paused-note>'+esc(r21T('暫停追蹤中：不提醒、不算快用完或快過期，也不放進購物清單。','Tracking paused: no reminders, not counted as low or expiring, not on the shopping list.'))+'</p>');
 if(o.spare)lines.push('<p class="caption r21-line" data-r21-spare>🏠 '+esc(r21T('家裡還有備品 '+r21Packs(o.spare)+'（還沒開封）','Spare at home: '+r21Packs(o.spare)+' unopened'))+'</p>');
 if(o.lot)lines.push('<p class="caption r21-line" data-r21-lot>🏷️ '+esc(r21T('這包批號：','This pack’s lot: '))+'<span data-no-translate>'+esc(o.lot)+'</span></p>');
 const ol=r21OpenLeft(s);
 if(ol!==null){const st=r21OpenState(s),until=addDays(s.opened_on,o.open_days);
  lines.push('<p class="caption r21-line r21-open" data-r21-open="'+st+'">'+({expired:'⛔ ',soon:'⚠️ ',ok:'🥫 '}[st])+esc(ol<0?r21T('已超過開封後保存期限 '+(-ol)+' 天（'+until+'）','Past the after-opening date by '+(-ol)+(-ol===1?' day':' days')+' ('+until+')'):r21T('開封後請在 '+until+' 前用完（'+(ol===0?'今天':'還有 '+ol+' 天')+'）','Use within the after-opening period: by '+until+' ('+(ol===0?'today':ol+(ol===1?' day':' days')+' left')+')'))+'</p>')}
 const priced=r21PricedBuys(s),last=o.buys.at(-1);
 if(last){const where=last.shop?r21T('在 ','at '):'';lines.push('<p class="caption r21-line" data-r21-last>🧾 '+esc(r21T('上次購買 '+last.on+'：'+r21Packs(last.qty),'Last bought '+last.on+': '+r21Packs(last.qty)))+(last.price!==null?' · '+esc(formatMoney(last.price,cur)):'')+(last.shop?' · '+esc(where)+'<span data-no-translate>'+esc(last.shop)+'</span>':'')+'</p>')}
 /* C-R21-F14: compare the unit price of the last two priced purchases. Owner 11/17 21:0x: colour it — dearer means more
   spending, so ▲ is red (money-neg); cheaper is green (money-pos); the same price keeps the text colour. */
 if(priced.length>=2){const a=r21Unit(priced.at(-2)),b=r21Unit(priced.at(-1)),d=b-a;
  lines.push('<p class="caption r21-line'+(d>0?' money-neg':d<0?' money-pos':'')+'" data-r21-trend="'+(d>0?'up':d<0?'down':'same')+'">'+esc(d===0?r21T('每包價格和上次一樣（'+formatMoney(b,cur)+'）','Same price per pack as last time ('+formatMoney(b,cur)+')'):d>0?r21T('▲ 每包比上次多 '+formatMoney(d,cur)+'（'+formatMoney(a,cur)+' → '+formatMoney(b,cur)+'）','▲ '+formatMoney(d,cur)+' more per pack than last time ('+formatMoney(a,cur)+' → '+formatMoney(b,cur)+')'):r21T('▼ 每包比上次少 '+formatMoney(-d,cur)+'（'+formatMoney(a,cur)+' → '+formatMoney(b,cur)+'）','▼ '+formatMoney(-d,cur)+' less per pack than last time ('+formatMoney(a,cur)+' → '+formatMoney(b,cur)+')'))+'</p>')}
 const y=r21Year(s);
 if(y.count){const days=supLearned(s)||s.days,lastPriced=priced.at(-1),per=lastPriced?r21Unit(lastPriced)/days:null;
  lines.push('<p class="caption r21-line" data-r21-year>📆 '+esc(r21T('過去一年記了 '+y.count+' 次購買、共 '+r21Packs(y.packs),'Past year: '+y.count+(y.count===1?' purchase':' purchases')+', '+r21Packs(y.packs)))+(y.priced?esc(r21T('；有填價格的合計 '+formatMoney(y.total,cur),'; priced ones total '+formatMoney(y.total,cur))):'')+
   (per!==null?esc(r21T('；以最近價格和約 '+days+' 天估算，每天約 '+moneySymbol(cur)+(per/100).toFixed(cur==='USD'?2:1),'; at the latest price and about '+days+' days, about '+moneySymbol(cur)+(per/100).toFixed(cur==='USD'?2:1)+' a day')):'')+'</p>')}
 const buyBtn=isMemorialPet(p)?'':'<button type="button" class="button outline" data-action="r21Buy" data-id="'+esc(s.id)+'">'+esc(r21T('🧾 記一次補貨','🧾 Record a restock'))+'</button>';
 return html.replace('<div class="sup-actions">',lines.join('')+'<div class="sup-actions" data-r21-actions>').replace(/(data-action="supplyRefill"[^>]*>[^<]*<\/button>)/,'$1'+buyBtn)};

/* List top: what the owner recorded spending on supplies over the past year (this pet, its own currency). */
const r21BaseSummary=supSummary;
supSummary=function(list){const base=r21BaseSummary(list),p=currentPet(),cur=petCurrency(p);let total=0,n=0;for(const s of list){const y=r21Year(s);total+=y.total;n+=y.priced}
 const paused=list.filter(s=>r21Of(s).paused).length;
 return base+(n?'<p class="caption" data-r21-total>'+esc(r21T('過去一年你記下的用品花費：'+formatMoney(total,cur)+'（'+n+' 筆有填價格；只是這裡的紀錄，不會加到基金）','Supplies you recorded in the past year: '+formatMoney(total,cur)+' ('+n+' priced; kept here only, not added to the Fund)'))+'</p>':'')+
  (paused?'<p class="caption" data-r21-paused-count>'+esc(r21T('⏸ '+paused+' 項暫停追蹤','⏸ '+paused+' paused'))+'</p>':'')};

/* ---- Edit sheet: spare packs, lot, after-opening days, pause switch, and delete with a second tap ---- */
const r21BaseForm=supplyForm;
supplyForm=function(id){r21Live.confirm='';const r=r21BaseForm(id);try{r21DecorateForm(id)}catch(e){r21Report(e)}
 /* The spare/lot/open fields are added after the sheet's unsaved-change baseline was taken; take it again so Esc without a change closes silently (F1 #7648). */
 const sheet=document.querySelector('form[data-form=supply]')?.closest('.modal');if(sheet)sheet._initial=modalDraftSnapshot(sheet);return r};
function r21DecorateForm(id){const f=document.querySelector('form[data-form=supply]');if(!f||f.querySelector('[data-r21-more]'))return;
 const p=currentPet(),s=id?supList(p).find(x=>x.id===id):null,o=r21Of(s);
 const html='<div data-r21-more data-no-translate><p class="sup-supp-head">'+esc(r21T('📦 包裝與備品（都可以留空）','📦 Packs and spares (all optional)'))+'</p>'+
  '<label>'+esc(r21T('家裡還有幾包沒開封（備品）','Unopened spare packs at home'))+'<input name="r21_spare" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick value="'+(o.spare||'')+'" placeholder="0"></label>'+
  '<label>'+esc(r21T('這包的批號（包裝上的 Lot／批次號）','This pack’s lot number (from the pack)'))+'<input name="r21_lot" maxlength="40" autocomplete="off" value="'+esc(o.lot)+'" placeholder="'+esc(r21T('例如：L2611A','e.g. L2611A'))+'"></label>'+
  '<label>'+esc(r21T('開封後要在幾天內用完（包裝有寫才填）','Use within how many days after opening (if the pack says)'))+'<input name="r21_open" inputmode="numeric" pattern="[0-9]*" maxlength="3" data-no-quick value="'+(o.open_days||'')+'"></label>'+
  '<div class="r21-open-chips" role="group" aria-label="'+esc(r21T('快速選開封後天數','Quick after-opening days'))+'">'+R21_OPEN_CHIPS.map(d=>'<button type="button" class="chip" data-r21-open-days="'+d+'">'+d+esc(r21T(' 天',' d'))+'</button>').join('')+'<button type="button" class="chip" data-r21-open-days="0">'+esc(r21T('清除','Clear'))+'</button></div>'+
  '<label class="reminder-toggle"><span>'+esc(r21T('暫停追蹤（暫時沒在用）','Pause tracking (not using it for now)'))+'</span><input type="checkbox" role="switch" name="r21_paused"'+(o.paused?' checked':'')+'></label>'+
  '<p class="caption">'+esc(r21T('暫停後：不提醒、不算快用完或快過期、不放進購物清單；資料都保留，關掉就恢復。','While paused: no reminders, not counted as low or expiring, left off the shopping list. Nothing is deleted; switch it off to resume.'))+'</p>'+
  (s?'<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r21SupDel" data-id="'+esc(s.id)+'">'+esc(r21T('刪除這項用品','Delete this item'))+'</button></div>':'')+'</div>';
 const at=f.querySelector('.form-actions');if(at)at.insertAdjacentHTML('beforebegin',html);else f.insertAdjacentHTML('beforeend',html);
 f.addEventListener('click',e=>{const c=e.target.closest('[data-r21-open-days]');if(!c)return;const n=Number(c.dataset.r21OpenDays);f.elements.r21_open.value=n?String(n):''})}
const r21BaseSubmit=supplySubmit;
supplySubmit=async function(form){
 const spare=r21Whole(form.elements.r21_spare?.value,0,99,'備品包數','Spare packs')??0,lot=r21Text(form.elements.r21_lot?.value,40,'批號','Lot number'),
  open=r21Whole(form.elements.r21_open?.value,1,365,'開封後天數','After-opening days'),paused=!!form.elements.r21_paused?.checked;
 if(!form.elements.r21_spare){return r21BaseSubmit(form)}
 r21Live.pending={id:form.dataset.id||'',data:{spare,lot,open_days:open,paused}};
 try{return await r21BaseSubmit(form)}finally{r21Live.pending=null}};

/* ---- One-tap "Restocked today": open a spare pack if there is one (C-R21-F02) and remember how to undo it (F11) ---- */
function r21Opened(s,on,{expires='',lot='',bought=0,remindKeep=false}={}){const o=r21Of(s);
 const undo={opened_on:s.opened_on,expires_on:s.expires_on||'',lot:o.lot,spare:o.spare,remind:!!s.remind,history:s.history.slice(-6),at:localDate()};
 const fromSpare=!bought&&o.spare>0;const spare=Math.min(99,Math.max(0,o.spare+bought-1));
 const {expires_on,...rest}=s;const item={...rest,opened_on:on,history:[...s.history,s.opened_on].slice(-6),remind:!!(expires&&remindKeep&&s.remind),...(expires?{expires_on:expires}:{})};
 item.r21=r21Pack({...o,spare:bought||o.spare?spare:0,lot,undo});return {item,fromSpare,spare:item.r21.spare}}
SUP_ACTIONS.supplyRefill=id=>{let info=null;return supplyChange(id,(s,list)=>{const today=localDate();
 if(s.opened_on===today){toast(uiCopy('「'+s.name+'」今天已經記過補貨','“'+s.name+'” was already restocked today'),'info');return null}
 info=r21Opened(s,today);return list.map(x=>x.id===id?info.item:x)},
 s=>uiCopy('已記錄「'+s.name+'」補貨，從今天重新計算','Restocked “'+s.name+'”; counting from today')+(info?.fromSpare?uiCopy('；備品剩 '+r21Packs(info.spare),'; '+r21Packs(info.spare)+' spare left'):'')+(s.expires_on?uiCopy('；新包裝的有效期限請按「編輯」填寫（也可以用「🧾 記一次補貨」）','. Tap Edit to enter the new pack’s expiry date (or use “Record a restock”)'):''))};

/* ---- "🧾 Record a restock" sheet: date, packs, price, shop, new expiry and lot; history and undo underneath ---- */
function r21BuySheet(id){const p=currentPet();if(!p||isMemorialPet(p))return;const s=supList(p).find(x=>x.id===id);if(!s){toast(uiCopy('找不到這項用品，可能已刪除','That item no longer exists'),'warning');return supplyOpen()}
 r21Live.confirm='';const o=r21Of(s),cur=petCurrency(p),shops=r21Shops(p),today=localDate();
 const shopChips='<div class="r17-chips" role="radiogroup">'+['',...shops].map(x=>'<label class="r17-chip"><input type="radio" name="r21_shop" value="'+esc(x)+'"'+(x===''?' checked':'')+'><span>'+esc(x||r21T('不填','Skip'))+'</span></label>').join('')+
  '<label class="r17-chip"><input type="radio" name="r21_shop" value="__custom"><span>✏️ '+esc(r21T('自填','Custom'))+'</span></label></div><input class="input r17-custom" name="r21_shop_custom" maxlength="30" placeholder="'+esc(r21T('店家名稱','Shop name'))+'" aria-label="'+esc(r21T('自填店家','Custom shop'))+'" hidden>';
 const body='<form data-form="r21Buy" data-pet="'+esc(p.id)+'" data-id="'+esc(s.id)+'"><p class="caption">'+esc(r21T('「'+s.name+'」目前這包 '+s.opened_on+' 開封'+(o.spare?'，家裡還有備品 '+r21Packs(o.spare):'')+'。可以補登以前的日期，也可以只記買了、先放著。','“'+s.name+'”: current pack opened '+s.opened_on+(o.spare?', '+r21Packs(o.spare)+' spare at home':'')+'. You can record an earlier date, or just record a purchase to keep as spares.'))+'</p>'+
  '<label class="field">'+esc(r21T('日期','Date'))+'</label><input class="input" type="date" name="on" value="'+today+'" max="'+today+'" min="1990-01-01" required>'+
  '<label class="reminder-toggle"><span>'+esc(r21T('這天開封了新的一包（從這天重新計算剩幾天）','Opened a new pack that day (count from that date)'))+'</span><input type="checkbox" role="switch" name="opened" checked></label>'+
  '<label class="field">'+esc(r21T('這次買了幾包（沒買、只開家裡的備品就填 0）','Packs bought (0 if you only opened a spare)'))+'</label><input class="input" name="qty" inputmode="numeric" pattern="[0-9]*" maxlength="2" data-no-quick placeholder="0">'+
  '<label class="field">'+esc(r21T('總共花多少（'+moneySymbol(cur)+'，可留空）','Total paid ('+moneySymbol(cur)+', optional)'))+'</label><input class="input" name="price" inputmode="decimal" maxlength="12" data-no-quick autocomplete="off">'+
  '<label class="field">'+esc(r21T('在哪裡買（可略過）','Where you bought it (optional)'))+'</label>'+shopChips+
  '<label class="field">'+esc(r21T('新包裝的有效期限（可留空）','New pack’s expiry date (optional)'))+'</label><input class="input" type="date" name="expires" min="1990-01-01" max="'+addDays(today,3650)+'">'+
  '<label class="field">'+esc(r21T('新包裝的批號（可留空）','New pack’s lot number (optional)'))+'</label><input class="input" name="lot" maxlength="40" autocomplete="off">'+
  '<div class="form-actions"><button type="submit" class="button">'+esc(r21T('保存','Save'))+'</button><button type="button" class="button outline" data-action="supplyOpen">'+esc(r21T('返回清單','Back to list'))+'</button></div></form>'+
  r21History(s,cur)+
  '<button type="button" class="button outline wide" data-action="r21CopyPack" data-id="'+esc(s.id)+'">'+esc(r21T('📋 複製這包的資料（問客服、查召回用）','📋 Copy this pack’s details (for customer service or recall checks)'))+'</button>'+
  '<p class="smallprint">'+esc(r21T('只是你自己的紀錄：不會加到基金、不判斷能不能吃或用、不推薦商品或店家。','Your own records only: not added to the Fund, no judgement on whether it is safe to use, no product or shop suggestions.'))+'</p>';
 modal(uiCopy(p.name+'：'+s.name,p.name+': '+s.name),'<div data-no-translate data-r21-sheet>'+body+'</div>')}
/* C-R21-F10 history and F11 undo. */
function r21History(s,cur){const o=r21Of(s),opens=[...s.history,s.opened_on];
 const gaps=opens.map((d,i)=>i?{on:d,used:dayNumber(d)-dayNumber(opens[i-1])}:{on:d,used:null}).reverse();
 const buys=o.buys.slice().reverse().slice(0,8);
 return '<h4 class="r17-h">'+esc(r21T('補貨紀錄','Restock history'))+'</h4>'+
  '<div class="r21-hist" data-r21-opens>'+gaps.map(g=>'<p>'+esc(r21T('📦 '+g.on+' 開封','📦 Opened '+g.on))+(g.used!==null?esc(r21T('（前一包用了 '+g.used+' 天）',' (previous pack lasted '+g.used+(g.used===1?' day':' days')+')')):'')+'</p>').join('')+'</div>'+
  (buys.length?'<div class="r21-hist" data-r21-buys>'+buys.map(b=>'<p>'+esc(r21T('🧾 '+b.on+' 買 '+r21Packs(b.qty),'🧾 '+b.on+' bought '+r21Packs(b.qty)))+(b.price!==null?' · '+esc(formatMoney(b.price,cur)):'')+(b.shop?' · <span data-no-translate>'+esc(b.shop)+'</span>':'')+(b.lot?' · '+esc(r21T('批號 ','lot '))+'<span data-no-translate>'+esc(b.lot)+'</span>':'')+'</p>').join('')+'</div>':'<p class="caption" data-r21-nobuys>'+esc(r21T('還沒有購買紀錄；按上面「保存」記下第一次。','No purchases yet; save the form above to add the first one.'))+'</p>')+
  (o.undo?'<button type="button" class="button outline wide" data-action="r21Undo" data-id="'+esc(s.id)+'">'+esc(r21T('↩️ 復原上一次開封（回到 '+o.undo.opened_on+'）','↩️ Undo the last opening (back to '+o.undo.opened_on+')'))+'</button>':'')}
async function r21BuySubmit(form){const p=currentPet(),petId=form.dataset.pet,id=form.dataset.id,v=Object.fromEntries(new FormData(form));
 if(!p||p.id!==petId)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const s=supList(p).find(x=>x.id===id);if(!s)throw Error(uiCopy('找不到這項用品，可能已刪除','That item no longer exists'));
 const on=String(v.on||'');if(!validDate(on)||on<'1990-01-01'||on>localDate())throw Error(r21T('日期不正確，也不能是未來的日期','The date is not valid or is in the future'));
 const opened=v.opened==='on',qty=r21Whole(v.qty,0,99,'包數','Packs')??0,cur=petCurrency(p),price=r21Money(v.price,cur);
 const shop=v.r21_shop==='__custom'?r21Text(v.r21_shop_custom,30,'店家','Shop'):r21Text(v.r21_shop,30,'店家','Shop');
 if(v.r21_shop==='__custom'&&!shop)throw Error(r21T('選了自填，請寫店家名稱','You chose Custom; type the shop name'));
 const lot=r21Text(v.lot,40,'批號','Lot number'),exp=String(v.expires||'');
 if(price!==null&&!qty)throw Error(r21T('填了價格，請也填買了幾包','You entered a price; enter how many packs too'));
 if(!opened&&!qty)throw Error(r21T('沒有開封新的一包時，請填買了幾包','If you did not open a new pack, enter how many you bought'));
 if(exp&&(!validDate(exp)||exp<on||exp>addDays(localDate(),3650)))throw Error(r21T('有效期限不能早於這次的日期，也要在 10 年以內','The expiry date cannot be before this date and must be within 10 years'));
 if(exp&&!opened)throw Error(r21T('先放著的備品，有效期限等開封時再填','For spares you have not opened, enter the expiry date when you open one'));
 if(opened&&on<s.opened_on)throw Error(r21T('開封日不能早於目前這包的開封日（'+s.opened_on+'）','The opening date cannot be before the current pack’s ('+s.opened_on+')'));
 if(opened&&on===s.opened_on)throw Error(r21T('這天已經記過開封了','An opening is already recorded for that day'));
 const o=r21Of(s),buy=qty?[{on,qty,price,shop,lot}]:[],buys=[...o.buys,...buy].sort((a,b)=>a.on.localeCompare(b.on)).slice(-R21_MAX_BUYS);
 let item,msg;
 if(opened){const r=r21Opened({...s,r21:r21Pack({...o,buys})},on,{expires:exp,lot,bought:qty,remindKeep:true});item=r.item;
  msg=r21T('已記錄「'+s.name+'」'+on+' 開封'+(qty?'、買了 '+r21Packs(qty):'')+'；備品 '+r21Packs(r.spare),'Recorded “'+s.name+'” opened '+on+(qty?', bought '+r21Packs(qty):'')+'; '+r21Packs(r.spare)+' spare')}
 else{const spare=Math.min(99,o.spare+qty);item={...s,r21:r21Pack({...o,buys,spare})};msg=r21T('已記錄買了 '+r21Packs(qty)+'，備品共 '+r21Packs(spare),'Recorded '+r21Packs(qty)+' bought; '+r21Packs(spare)+' spare in total')}
 const list=supList(p).map(x=>x.id===id?item:x);if(await supSave(p.id,list,msg))supplyOpen()}
async function r21Undo(id,btn){const p=currentPet(),s=supList(p).find(x=>x.id===id),o=r21Of(s);if(!p||!s||!o.undo)return;
 if(r21Live.confirm!=='undo:'+id){r21Live.confirm='undo:'+id;if(btn){btn.textContent=r21T('再按一次確認復原','Tap again to confirm');btn.dataset.confirm='1'}return}
 r21Live.confirm='';const u=o.undo,{expires_on,...rest}=s;
 const item={...rest,opened_on:u.opened_on,history:u.history,remind:u.remind&&!!u.expires_on,...(u.expires_on?{expires_on:u.expires_on}:{})};
 item.r21=r21Pack({...o,lot:u.lot,spare:u.spare,undo:null});delete item.r21.undo;
 if(await supSave(p.id,supList(p).map(x=>x.id===id?item:x),r21T('已復原「'+s.name+'」，開封日回到 '+u.opened_on,'Undone: “'+s.name+'” is back to opened '+u.opened_on)))r21BuySheet(id)}
async function r21Delete(id,btn){const p=currentPet(),s=supList(p).find(x=>x.id===id);if(!p||!s)return;
 if(r21Live.confirm!=='del:'+id){r21Live.confirm='del:'+id;if(btn){btn.textContent=r21T('再按一次確認刪除（補貨紀錄也會刪除）','Tap again to delete (restock history too)');btn.dataset.confirm='1'}return}
 r21Live.confirm='';if(await supSave(p.id,supList(p).filter(x=>x.id!==id),uiCopy('已刪除「'+s.name+'」','Deleted “'+s.name+'”')))supplyOpen()}
/* C-R21-F09: plain text for customer service or a recall check (the FDA asks owners to keep the lot number). */
async function r21CopyPack(id){const p=currentPet(),s=supList(p).find(x=>x.id===id);if(!p||!s)return;const o=r21Of(s),last=o.buys.at(-1),cur=petCurrency(p);
 const text=[r21T(p.name+'：'+s.name,p.name+': '+s.name),r21T('開封日：','Opened: ')+s.opened_on,o.lot?r21T('批號：','Lot: ')+o.lot:r21T('批號：（沒有記）','Lot: (not recorded)'),s.expires_on?r21T('有效期限：','Expiry: ')+s.expires_on:'',
  last?r21T('最近購買：','Last bought: ')+last.on+(last.shop?' · '+last.shop:'')+(last.price!==null?' · '+formatMoney(last.price,cur):''):''].filter(Boolean).join('\n');
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(r21T('已複製這包的資料','Pack details copied'),'success')}
 catch{modal(r21T('這包的資料','Pack details'),'<p class="caption">'+esc(r21T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically. Long-press the text below to copy it.'))+'</p><textarea readonly rows="7" data-r21-copy data-no-translate>'+esc(text)+'</textarea>')}}
/* C-R21-F16: shopping list notes spares at home and where it was last bought (paused items are already left out). */
supplyCopy=async function(){const p=currentPet(),due=supAttention(p).sort((a,b)=>supRank(a)-supRank(b));if(!due.length){toast(uiCopy('目前沒有快用完或快過期的用品','Nothing is running low or expiring'),'info');return}
 const why=s=>[supState(s)!=='ok'?supLeftText(s):'',['expired','soon'].includes(supExpState(s))?uiCopy('效期','use by')+' '+supExpCount(supExpLeft(s)):''].filter(Boolean).join(uiCopy('，',', '));
 const extra=s=>{const o=r21Of(s),shop=[...o.buys].reverse().find(b=>b.shop)?.shop;return [o.spare?r21T('家裡還有備品 '+r21Packs(o.spare),r21Packs(o.spare)+' spare at home'):'',shop?r21T('上次在 '+shop+' 買','last bought at '+shop):''].filter(Boolean)};
 const text=uiCopy(p.name+' 購物清單',p.name+' shopping list')+'\n'+due.map(s=>'☐ '+s.name+uiCopy('（'+[why(s),...extra(s)].filter(Boolean).join('，')+'）',' ('+[why(s),...extra(s)].filter(Boolean).join(', ')+')')).join('\n');
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(uiCopy('已複製購物清單','Shopping list copied'),'success')}
 catch{modal(uiCopy('購物清單','Shopping list'),'<p class="caption">'+esc(uiCopy('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically. Long-press the text below to copy it.'))+'</p><textarea readonly rows="8" data-sup-copy>'+esc(text)+'</textarea>');document.querySelector('[data-sup-copy]')?.select()}};

/* Owner 11/17 21:0x, every sheet: the back / cancel button on the left, save on the right.
   Runs after a sheet is drawn (and when it changes) and only reorders buttons that already sit side by side in one row,
   so no form's own code or field changes; a stacked full-width save + back pair becomes one row of two. */
const R21_BACK=/^(?:[←‹<]\s*)?(?:返回|回|取消|上一步|關閉|先不要|back\b|cancel\b|close\b|not now\b)/i;
function r21IsSave(b){return !!b&&b.tagName==='BUTTON'&&!b.hidden&&(b.type==='submit')&&!!b.closest('form')}
function r21IsBack(b){return !!b&&b.tagName==='BUTTON'&&b.type!=='submit'&&!b.hidden&&!b.classList.contains('danger')&&!/danger|del/i.test(b.className+' '+(b.dataset.action||''))&&(b.dataset.action==='close'||R21_BACK.test((b.textContent||'').trim()))}
function r21SaveRight(root){if(!root)return;
 for(const save of root.querySelectorAll('button[type=submit]')){if(!r21IsSave(save))continue;const row=save.parentElement;if(!row||row.dataset.r21Fixed==='1')continue;
  const kids=[...row.children].filter(e=>e.tagName==='BUTTON'&&!e.hidden);const backs=kids.filter(r21IsBack);if(!backs.length)continue;
  const back=backs[backs.length-1];
  if(save.compareDocumentPosition(back)&Node.DOCUMENT_POSITION_FOLLOWING)back.after(save);
  /* stacked full-width pair (both .wide, next to each other): show them as one row of two */
  if(save.previousElementSibling===back&&save.classList.contains('wide')&&back.classList.contains('wide')&&!row.classList.contains('r21-pair')){
   const pair=document.createElement('div');pair.className='r21-pair';pair.dataset.r21Fixed='1';back.before(pair);pair.append(back,save)}}}
let r21Queued=false;
function r21QueueOrder(){if(r21Queued)return;r21Queued=true;queueMicrotask(()=>{r21Queued=false;try{r21SaveRight(document.querySelector('.modal'))}catch(e){r21Report(e)}})}
const r21BaseModal=modal;
modal=function(...args){const r=r21BaseModal.apply(this,args);try{r21SaveRight(document.querySelector('.modal'))}catch(e){r21Report(e)}return r};
try{new MutationObserver(list=>{if(document.querySelector('.modal')&&list.some(m=>m.target.closest?.('.modal')||[...m.addedNodes].some(n=>n.nodeType===1&&(n.matches?.('.modal')||n.querySelector?.('.modal')))))r21QueueOrder()}).observe(document.body,{childList:true,subtree:true})}catch(e){r21Report(e)}

const R21_ACTIONS={r21Buy:id=>r21BuySheet(id),r21Undo:(id,btn)=>r21Undo(id,btn),r21SupDel:(id,btn)=>r21Delete(id,btn),r21CopyPack:id=>r21CopyPack(id)};
const r21BaseAction=handleAction,r21BaseHandleSubmit=handleSubmit;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R21_ACTIONS,action)){const btn=document.querySelector('.modal [data-action="'+action+'"][data-id="'+CSS.escape(String(id??''))+'"]');return R21_ACTIONS[action](id,btn)}return r21BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){if(form?.dataset?.form==='r21Buy')return r21BuySubmit(form);return r21BaseHandleSubmit(form,submitter)};
(function(){if(document.getElementById('r21-css'))return;const s=document.createElement('style');s.id='r21-css';s.textContent=
 '.r21-line{margin:4px 0 0;overflow-wrap:anywhere}.r21-open[data-r21-open=soon]{color:var(--sup-soon);font-weight:700}.r21-open[data-r21-open=expired]{color:var(--sup-out);font-weight:700}'+
 '.sup-actions[data-r21-actions]{gap:6px 18px}.sup-actions[data-r21-actions]>.button{flex:1 1 calc(50% - 9px);min-width:0;margin:0}'+
 '.sup-pill[data-state=paused]{background:transparent;color:var(--ink);border:1.5px solid var(--line,currentColor)}.sup-item[data-r21-paused]{opacity:.82}.sup-item[data-r21-paused] .sup-bar{display:none}'+
 '.r21-open-chips{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0}.r21-open-chips>.chip{width:100%;margin:0;justify-content:center;text-align:center;white-space:nowrap;min-height:44px}'+
 '.r21-danger{margin:22px 0 10px}:root:root .r21-danger .r21-del{color:var(--sup-out,#a1262b)!important;border-color:var(--sup-out,#a1262b)!important;min-height:44px}:root:root .r21-danger .r21-del[data-confirm]{background:#a1262b!important;border-color:#a1262b!important;color:#fff!important}'+
 '.r21-pair{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}.r21-pair>.button{width:100%;margin:0!important;min-height:48px;align-self:stretch}'+
 '.r21-hist{display:grid;gap:2px;margin:4px 0 10px}.r21-hist p{margin:0;overflow-wrap:anywhere}[data-r21-sheet] .wide{margin-top:8px}[data-r21-copy]{width:100%;font-size:16px}';
 document.head.append(s)})();
