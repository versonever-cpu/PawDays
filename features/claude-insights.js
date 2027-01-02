/* Claude batch 10 (2026-11-05): insights and entry shortcuts.
   Everything here is computed from records already on this device/account, or from two per-pet device
   preferences (monthly budget, weekly activity goal) kept in localStorage under a "pawdays-" key, so
   "delete all data on this device" clears them. No new tables, no cloud schema, no health judgement.
   Hooked in by wrapping render/handleAction/handleSubmit, so no existing app.js line changes.
   The browser copy is the generated block at the end of app.js (node scripts/sync_claude_insights.cjs). */
const INSIGHT_KINDS=[['visit','🩺','就醫','Vet visit'],['vaccine','💉','疫苗','Vaccine'],['test','🔬','檢查','Test'],['weight','⚖️','體重','Weight'],['other','📝','其他','Other']];
const INSIGHT_DATE_FIELDS=new Set(['occurred_on','done_on','lost_on','doc_date','custom_day']);
const INSIGHT_BUDGET_MAX_MINOR=999999900;
/* C200-098: overview and vet-pack chips read 11/30（一） / Mon, Nov 30 instead of ISO (pdDay lives in claude-round30.js). */
function insDay(d){return typeof pdDay==='function'?pdDay(d):d}
function insightPrefKey(p=currentPet()){return 'pawdays-insights:'+JSON.stringify([meta.mode,meta.user?.id||'guest',p?.id||''])}
function insightStoredBudget(value){return Number.isSafeInteger(value)&&value>0&&value<=INSIGHT_BUDGET_MAX_MINOR?value:0}
function insightPrefs(p=currentPet()){
 let v={};try{v=JSON.parse(localStorage.getItem(insightPrefKey(p))||'null')||{}}catch{}
 const budgets={};
 for(const currency of ['TWD','USD']){
  const budget=insightStoredBudget(v.budget_by_currency?.[currency]);
  if(budget&&(currency==='USD'||budget%100===0))budgets[currency]=budget;
 }
 const goal=Number.isSafeInteger(v.weekly_goal_min)&&v.weekly_goal_min>0&&v.weekly_goal_min<=5000?v.weekly_goal_min:0;
 return {budget_minor:budgets[petCurrency(p)]||0,legacy_budget_minor:insightStoredBudget(v.budget_minor),budget_by_currency:budgets,weekly_goal_min:goal};
}
function saveInsightPrefs(patch){
 const prefs=insightPrefs(),budgets=prefs.budget_by_currency;
 let legacy=prefs.legacy_budget_minor;
 if(Object.hasOwn(patch,'budget_minor')){
  const currency=petCurrency();
  if(patch.budget_minor)budgets[currency]=patch.budget_minor;else delete budgets[currency];
  legacy=0;
 }
 const goal=patch.weekly_goal_min??prefs.weekly_goal_min;
 try{
  if(!legacy&&!Object.keys(budgets).length&&!goal)localStorage.removeItem(insightPrefKey());
  else localStorage.setItem(insightPrefKey(),JSON.stringify({budget_by_currency:budgets,weekly_goal_min:goal,...(legacy?{budget_minor:legacy}:{})}));
 }
 catch{throw Error(uiCopy('這台裝置無法保存設定（瀏覽器儲存空間不可用）','This device could not save the setting (browser storage unavailable)'))}
}
function insightDaysAgo(date){const n=dayNumber(localDate())-dayNumber(date);return n<=0?uiCopy('今天','today'):n===1?uiCopy('昨天','yesterday'):uiCopy(n+' 天前',n+' days ago')}
function insightMonthKey(date){return String(date).slice(0,7)}
function fundInsightTransactions(kind){
 const currency=petCurrency(),rows=meta.state.fund_transactions;
 const requiresReview=meta.mode==='guest'&&rows.some(row=>Object.hasOwn(row,'record_currency'));
 return owned('fund_transactions').filter(row=>
  (!kind||row.kind===kind)&&!row.record_withdrawn_at&&!row.record_fx&&
  (row.record_currency?row.record_currency===currency:!requiresReview));
}
function insightExpenses(){return fundInsightTransactions('expense').filter(r=>validDate(r.occurred_on))}
function insightMinutes(sec){return Math.round(Number(sec||0)/60)}
function insightSessions(){return owned('walk_sessions').filter(x=>x.started_at&&Number.isFinite(Date.parse(x.started_at))).map(x=>({...x,day:localDate(new Date(x.started_at)),hour:new Date(x.started_at).getHours()}))}
function insightBar(pct,label){pct=Math.max(0,Math.min(100,pct));return '<div class="progress" role="img" aria-label="'+esc(label)+'"><span style="width:'+pct.toFixed(1)+'%"></span></div>'}

/* 1. Monthly budget (device preference) + panel on the fund tab. */
function insightBudgetLine(){
 const b=insightPrefs().budget_minor;if(!b)return '';
 const month=insightMonthKey(localDate()),currency=petCurrency();
 const used=insightExpenses().filter(r=>insightMonthKey(r.occurred_on)===month&&
  (meta.mode==='guest'?r.record_currency===currency:(!r.record_currency||r.record_currency===currency))).reduce((sum,r)=>sum+Number(r.amount_minor||0),0);
 const pct=used/b*100;
 const text=used>b?uiCopy('本月支出已超過預算 '+formatMoney(used-b),'This month is '+formatMoney(used-b)+' over budget'):uiCopy('本月已用 '+pct.toFixed(0)+'%，還剩 '+formatMoney(b-used),pct.toFixed(0)+'% used this month, '+formatMoney(b-used)+' left');
 return '<div data-insight-budget'+(used>b?' data-over="1"':'')+'><div class="stat"><small>'+esc(uiCopy('本月預算 ','Monthly budget ')+formatMoney(b))+'</small><small>'+esc(formatMoney(used))+'</small></div>'+insightBar(pct,text)+'<p class="caption"'+(used>b?' role="status"':'')+'>'+(used>b?'⚠️ ':'')+esc(text)+'</p></div>';
}
function insightFundPanel(){
 return '<div class="panel insight-panel" data-insight-panel="fund"><h3 class="insight-title">📊 '+esc(uiCopy('花費洞察','Spending insights'))+'</h3>'+insightBudgetLine()+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightFundYear">'+esc(uiCopy('年度花費','Yearly spending'))+'</button><button type="button" class="button outline" data-action="insightFundTop">'+esc(uiCopy('最大筆支出','Largest expenses'))+'</button><button type="button" class="button outline" data-action="insightBudget">'+esc(insightPrefs().budget_minor?uiCopy('調整月預算','Edit budget'):uiCopy('設定月預算','Set budget'))+'</button></div></div>';
}
function insightBudgetSheet(){
 const prefs=insightPrefs(),legacy=!prefs.budget_minor&&prefs.legacy_budget_minor,value=(prefs.budget_minor||legacy)/100;
 return modal(uiCopy('每月支出預算','Monthly budget'),'<form data-form="insightBudget" data-fund-scope="'+esc(fundEntryScope())+'"><p class="caption">'+esc(uiCopy('預算依這隻毛孩和幣別分開保存，只用來顯示本月已用多少。輸入 0 可取消這個幣別的預算。','Budgets are saved on this device for this pet and currency. Enter 0 to remove this currency’s budget.'))+'</p>'+
  (meta.mode==='guest'?'<p class="caption">'+esc(uiCopy('本機試用只計算原幣別已確認、與此預算相同的支出。','Local trial budgets count verified expenses in the same currency.'))+'</p>':'')+
  (legacy?'<p class="card-note">'+esc(uiCopy('舊預算沒有幣別。請確認目前顯示的幣別與金額，再儲存。','Your earlier budget has no currency. Check the currency and amount before saving.'))+'</p>':'')+
  field(uiCopy(moneyLabel('每月預算'),'Monthly budget ('+moneySymbol()+')'),'budget','text','inputmode="'+(petCurrency()==='USD'?'decimal':'numeric')+'" maxlength="20" autocomplete="off" enterkeyhint="done" data-native-keypad="1" required value="'+(value||'')+'"')+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存預算','Save budget'))+'</button></form>');
}
function insightBudgetAmount(raw){
 const currency=petCurrency(),value=String(raw).normalize('NFKC').trim();
 const plain=/^\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?$/.test(value)?value.replaceAll(',',''):value;
 let minor;
 try{minor=fundAmountMinor(plain,currency,true)}catch{}
 if(minor!==undefined&&minor<=INSIGHT_BUDGET_MAX_MINOR)return minor;
 throw Error(currency==='USD'
  ?uiCopy('預算請填 0 到 9,999,999，美元最多兩位小數。','Enter USD 0 to 9,999,999 with up to two decimal places.')
  :uiCopy('預算請填 0 到 9,999,999 的整數。','Enter a whole number from 0 to 9,999,999.'));
}
/* 2. Yearly spending: per-month bars, total, monthly average and category split. */
function insightFundYear(year){
 const thisYear=Number(localDate().slice(0,4));year=Number(year)||thisYear;if(year<1990||year>thisYear)year=thisYear;
 const rows=insightExpenses().filter(r=>String(r.occurred_on).startsWith(year+'-')),deposits=fundInsightTransactions('deposit').filter(r=>String(r.occurred_on).startsWith(year+'-')).reduce((s,r)=>s+Number(r.amount_minor||0),0);
 const months=Array.from({length:12},(_,i)=>rows.filter(r=>Number(r.occurred_on.slice(5,7))===i+1).reduce((s,r)=>s+Number(r.amount_minor||0),0));
 const total=months.reduce((a,b)=>a+b,0),elapsed=year===thisYear?Number(localDate().slice(5,7)):12,max=Math.max(...months,1);
 const cats={};for(const r of rows){const c=fundParts(r).cat||uiCopy('未分類','Uncategorized');cats[c]=(cats[c]||0)+Number(r.amount_minor||0)}
 const catRows=Object.entries(cats).sort((a,b)=>b[1]-a[1]);
 const years=[...new Set(owned('fund_transactions').map(r=>Number(String(r.occurred_on).slice(0,4))).filter(y=>y>=1990&&y<=thisYear))];
 const nav=p25YearNav('insightFundYear',year,years.some(y=>y<year),year<thisYear);
 return modal(uiCopy(year+' 年花費',year+' spending'),'<div data-insight-year="'+year+'">'+
  '<div class="grid2"><div class="panel"><span class="desc">'+esc(uiCopy('全年支出','Total spent'))+'</span><strong data-insight-total>'+esc(formatMoney(total))+'</strong></div><div class="panel"><span class="desc">'+esc(uiCopy('每月平均（'+elapsed+' 個月）','Monthly average ('+elapsed+' months)'))+'</span><strong>'+esc(formatMoney(Math.round(total/elapsed/100)*100))/* whole dollars, as the batch-24 estimate */+'</strong></div></div>'+
  '<p class="caption">'+esc(uiCopy('同年存入 '+formatMoney(deposits)+'；共 '+rows.length+' 筆支出。','Deposited '+formatMoney(deposits)+' this year; '+rows.length+' expenses.'))+'</p>'+
  (total?'<ol class="insight-bars">'+months.map((m,i)=>'<li><span class="insight-bar-label">'+esc(uiCopy((i+1)+' 月',['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][i]))+'</span>'+insightBar(m/max*100,uiCopy((i+1)+' 月 ','Month '+(i+1)+' ')+formatMoney(m))+'<span class="insight-bar-value">'+esc(formatMoney(m))+'</span></li>').join('')+'</ol>'+
   '<h4>'+esc(uiCopy('依分類','By category'))+'</h4>'+catRows.map(([c,v])=>row(fundCatEmoji(c),c,(v/total*100).toFixed(0)+'%',esc(formatMoney(v)))).join(''):empty(esc(uiCopy('這一年還沒有支出紀錄','No expenses recorded this year'))))+
  nav+'<p class="smallprint">'+esc(uiCopy('只計算目前毛孩的支出；群組共同支出以這隻的分攤金額計。','Counts this pet only; shared group expenses use this pet\'s share.'))+'</p></div>');
}
/* 3. Largest expenses this year (tap to edit). */
function insightFundTop(){
 const year=localDate().slice(0,4),rows=insightExpenses().filter(r=>r.occurred_on.startsWith(year+'-')).sort((a,b)=>Number(b.amount_minor)-Number(a.amount_minor)||String(b.occurred_on).localeCompare(String(a.occurred_on))).slice(0,5);
 return modal(uiCopy('今年最大筆支出','Largest expenses this year'),'<div data-insight-top>'+(rows.length?rows.map((r,i)=>row(['🥇','🥈','🥉','4️⃣','5️⃣'][i],fundText(r),r.occurred_on,'<span class="fund-amount expense">−'+esc(formatMoney(r.amount_minor))+'</span>'+editButton('editFund',r.id))).join(''):empty(esc(uiCopy('今年還沒有支出紀錄','No expenses this year'))))+'</div>');
}
/* Saved expenses and distinct recent expenses share the same form control. */
function fundQuickExpenses(){
 return insightExpenses().sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on)||b16Stamp(b).localeCompare(b16Stamp(a)));
}
function fundQuickChoices(form){
 const items=[],seen=new Set();
 const add=(kind,id,minor,category,note,label)=>{
  const key=JSON.stringify([minor,category||'',note||'']);
  if(!Number.isSafeInteger(minor)||minor<=0||seen.has(key))return false;
  seen.add(key);items.push({kind,id,minor,label});return true;
 };
 for(const t of ftList())add('saved',t.id,ftMinor(t),t.category,t.name,t.name);
 let recent=0;
 for(const row of fundQuickExpenses()){
  const {cat,note}=fundParts(row),caption=note||cat||uiCopy('支出','Expense');
  if(add('recent',row.id,Number(row.amount_minor),cat,note,caption)&&++recent===4)break;
 }
 if(!items.length)return;
 const label=document.createElement('span');label.className='field';label.id='fund-quick-label';label.textContent=uiCopy('常用與最近','Saved and recent');
 const group=document.createElement('div');group.className='insight-chips fund-quick-choices';group.dataset.fundQuickChoices='';group.setAttribute('role','group');group.setAttribute('aria-labelledby',label.id);
 for(const {kind,id,minor,label:caption} of items){
  const name=(kind==='recent'?uiCopy('最近：','Recent: '):'')+caption;
  const button=document.createElement('button');button.className='mini-button insight-chip';button.type='button';button.dataset.fundQuickKind=kind;button.dataset.id=id;
  const title=document.createElement('span');title.className='fund-quick-title';title.textContent=name;
  const amount=document.createElement('span');amount.textContent=formatMoney(minor);
  button.title=name+' · '+amount.textContent;button.setAttribute('aria-label',button.title);button.append(title,amount);
  group.append(button);
 }
 form.prepend(label,group);
}
function applyFundQuickChoice(button){
 const form=button.closest('form'),id=button.dataset.id,saved=button.dataset.fundQuickKind==='saved';
 try{
  if(saved){
   const t=ftList().find(item=>item.id===id);
   if(t)fillFundExpense(form,ftMinor(t),t.category,t.name,localDate());
  }else{
   const row=fundQuickExpenses().find(item=>item.id===id);
   if(row){const {cat,note}=fundParts(row);fillFundExpense(form,Number(row.amount_minor),cat,note,localDate())}
  }
 }catch(error){toast(error.message,'error')}
}
function fillFundExpense(form,minor,category,note,date){
 if(!form||form.dataset.fundScope!==fundEntryScope())throw Error(uiCopy('請重新開啟這隻毛孩的支出表單。','Reopen the expense form for this pet.'));
 const {amount,occurred_on}=form.elements;
 form._fundPrefillMinor=minor;
 const decimal=petCurrency()==='USD'||minor%100!==0;
 amount.step=decimal?'0.01':'1';amount.inputMode=decimal?'decimal':'numeric';
 amount.value=String(-minor/100);form.elements.note.value=String(note||'').slice(0,250);
 const radios=[...form.querySelectorAll('input[name=category]')];
 if(category&&!radios.some(r=>r.value===category)){
  const template=document.createElement('template');template.innerHTML=fundCatChips(category);
  form.querySelector('.fund-cats').replaceWith(template.content.querySelector('.fund-cats'));
 }else radios.forEach(r=>{r.checked=r.value===category});
 if(validDate(date))occurred_on.value=date;
 for(const input of [amount,form.elements.note,occurred_on]){
  input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity('');
 }
}

/* 5–8. Health tab: days since last of each kind, browse by kind, weight change, copy as template. */
function insightLastByKind(){
 const rs=owned('health_records'),out=[];
 for(const [kind,emoji,zh,en] of INSIGHT_KINDS.slice(0,4)){
  const list=rs.filter(r=>kind==='weight'?Number(r.weight_kg)>0||r.kind==='weight':r.kind===kind).map(r=>String(r.occurred_on)).filter(validDate).sort();
  if(list.length)out.push([kind,emoji,uiCopy(zh,en),list.at(-1)]);
 }
 return out;
}
function insightHealthPanel(){
 const last=insightLastByKind();
 return '<div class="panel insight-panel" data-insight-panel="health"><h3 class="insight-title">🗓 '+esc(uiCopy('距離上次','Since last'))+'</h3>'+
  (last.length?'<ul class="insight-since">'+last.map(([k,e,l,d])=>'<li data-since="'+k+'"><span class="since-k">'+e+' '+esc(l)+'</span><strong>'+esc(insightDaysAgo(d))+'</strong><small>'+esc(d)+'</small></li>').join('')+'</ul>':'<p class="caption">'+esc(uiCopy('新增健康紀錄後，這裡會顯示距離上次就醫、疫苗、檢查與量體重的天數。','After you add health records, days since the last visit, vaccine, test and weigh-in appear here.'))+'</p>')+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightHealthKind" data-id="visit">'+esc(uiCopy('依類型瀏覽','Browse by type'))+'</button><button type="button" class="button outline" data-action="insightWeight">'+esc(uiCopy('體重變化','Weight change'))+'</button></div></div>';
}
function insightHealthKind(kind){
 if(!INSIGHT_KINDS.some(k=>k[0]===kind))kind='visit';
 const rs=owned('health_records').filter(r=>r.kind===kind).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));
 const counts=Object.fromEntries(INSIGHT_KINDS.map(([k])=>[k,owned('health_records').filter(r=>r.kind===k).length]));
 const tabs='<div class="segmented insight-kinds" role="radiogroup" aria-label="'+esc(uiCopy('紀錄類型','Record type'))+'">'+INSIGHT_KINDS.map(([k,e,zh,en])=>'<button type="button" role="radio" aria-checked="'+(k===kind)+'" class="'+(k===kind?'on':'')+'" data-action="insightHealthKind" data-id="'+k+'">'+e+' '+esc(uiCopy(zh,en))+' '+counts[k]+'</button>').join('')+'</div>';
 const shown=rs.slice(0,100);
 return modal(uiCopy('依類型瀏覽健康紀錄','Health records by type'),tabs+'<div data-insight-kind="'+kind+'">'+(shown.length?shown.map(r=>row(INSIGHT_KINDS.find(k=>k[0]===kind)[1],String(r.note||'').split('\n')[0].slice(0,40)||uiCopy('（沒有內容）','(no notes)'),r.occurred_on+(Number(r.weight_kg)>0?' · '+Number(r.weight_kg)+' kg':''),editButton('editHealth',r.id))).join('')+(rs.length>shown.length?'<p class="caption">'+esc(uiCopy('只顯示最近 100 筆，共 '+rs.length+' 筆。','Showing the latest 100 of '+rs.length+'.'))+'</p>':''):empty(esc(uiCopy('這個類型還沒有紀錄','No records of this type yet'))))+'</div>');
}
function insightWeightSeries(){
 const byDay=new Map();for(const r of owned('health_records')){const w=Number(r.weight_kg),d=String(r.occurred_on);if(w>0&&validDate(d))byDay.set(d,w)}
 return [...byDay.entries()].sort((a,b)=>a[0].localeCompare(b[0]));
}
/* English count with the right singular/plural noun ("1 session", "2 sessions"). */
function insightPlural(n,one,many){return n+' '+(Number(n)===1?one:many)}
function insightWeight(){
 const s=insightWeightSeries();
 /* C200-124: the empty sheet looked like a blank screen (R7 report 02:38); it now explains and offers the first weight. */
 if(!s.length)return modal(uiCopy('體重變化','Weight change'),empty(esc(uiCopy('還沒有體重紀錄。記兩筆以上就能看到變化。','No weight records yet. Log two or more to see the change.')))+'<div class="actions"><button type="button" class="button" data-action="quickWeight">'+esc(uiCopy('記第一筆體重','Record the first weight'))+'</button></div>');
 const [lastDay,lastW]=s.at(-1);
 const rows=[[30,'30 天','30 days'],[90,'90 天','90 days'],[365,'一年','1 year']].map(([n,zh,en])=>{
  /* Compare with the record nearest the target date (within a tolerance), not merely the latest one before it:
     with records 90 and 2 days before the target, "30 days ago" must not silently use the 90-day-old weight. */
  const target=addDays(lastDay,-n),tol=Math.max(7,Math.round(n/3)),gap=d=>Math.abs(dayNumber(d)-dayNumber(target)),older=s.filter(([d])=>d<lastDay);
  if(!older.some(([d])=>d<=addDays(target,tol)))return '<li data-weight-span="'+n+'">'+esc(uiCopy(zh+'前：沒有足夠早的紀錄',en+' ago: no record that early'))+'</li>';
  const past=older.filter(([d])=>gap(d)<=tol).sort((a,b)=>gap(a[0])-gap(b[0])||a[0].localeCompare(b[0]))[0];
  if(!past)return '<li data-weight-span="'+n+'" data-weight-gap>'+esc(uiCopy(zh+'前（'+target+'）前後 '+tol+' 天內沒有紀錄',en+' ago ('+target+'): no record within '+tol+' days of then'))+'</li>';
  const diff=Math.round((lastW-past[1])*100)/100,pct=past[1]?diff/past[1]*100:0,sign=diff>0?'+':diff<0?'−':'±';
  return '<li data-weight-span="'+n+'">'+esc(uiCopy('與 '+zh+'前（'+past[0]+'，'+past[1]+' kg）相比：','Versus '+en+' ago ('+past[0]+', '+past[1]+' kg): '))+'<strong>'+sign+Math.abs(diff).toFixed(2)+' kg'+uiCopy('（',' (')+sign+Math.abs(pct).toFixed(1)+'%'+uiCopy('）',')')+'</strong></li>';
 }).join('');
 return modal(uiCopy('體重變化','Weight change'),'<div data-insight-weight><p>'+esc(uiCopy('最新：'+lastW+' kg（'+lastDay+'）','Latest: '+lastW+' kg ('+lastDay+')'))+'</p><ul class="insight-since">'+rows+'</ul><p class="smallprint">'+esc(uiCopy('只是把你記錄的數字相減，不代表健康判斷；體重變化有疑問請詢問獸醫。','This only subtracts the numbers you recorded and is not a health judgment; ask your vet about any concern.'))+'</p></div>');
}
/* fundText for copied text: the DOM English layer never sees the clipboard, so translate default category names here. */
function insightFundCopyText(r){const f=fundParts(r),c=f.cat&&typeof dataLabel==='function'?dataLabel(f.cat):f.cat;return c?c+(f.note?' · '+f.note:''):(f.note||r.note)}
async function insightHealthCopy(id){
 const p=currentPet(),h=meta.state.health_records.find(x=>x.id===id&&x.pet_id===p?.id);if(!h)throw Error(uiCopy('健康紀錄不存在或不屬於目前毛孩','Health record not found for this pet'));
 const sheet=document.querySelector('.modal');if(sheet&&sheetHasUnsavedChanges(sheet))throw Error(uiCopy('請先儲存或取消目前的修改，再用它當範本','Save or discard your edits before using this as a template'));
 await insightBaseAction('addHealth');
 const form=document.querySelector('.modal form[data-form=health]');if(!form)return;
 form.elements.kind.value=h.kind;form.elements.note.value=String(h.note||'').slice(0,5000);
 const note=document.createElement('p');note.className='caption';note.dataset.insightTemplateNote='';note.textContent=uiCopy('已帶入「'+h.occurred_on+'」那筆的類型與內容；日期為今天，體重請重新量。','Copied the type and notes from '+h.occurred_on+'; the date is today and weight is left blank.');form.prepend(note);
 form.elements.note.dispatchEvent(new Event('input',{bubbles:true}));
}

/* 9–12. Activity: weekly goal, streaks, last 4 weeks, time of day. */
function insightStreaks(){
 const days=[...new Set(insightSessions().map(x=>x.day))].sort();if(!days.length)return {current:0,best:0};
 let best=1,run=1;for(let i=1;i<days.length;i++){run=dayNumber(days[i])-dayNumber(days[i-1])===1?run+1:1;best=Math.max(best,run)}
 const set=new Set(days),today=localDate();let start=set.has(today)?today:set.has(addDays(today,-1))?addDays(today,-1):null,current=0;
 while(start&&set.has(start)){current++;start=addDays(start,-1)}
 return {current,best};
}
function insightWalkPanel(){
 const pet=currentPet();if(isMemorialPet(pet))return '';
 const goal=insightPrefs().weekly_goal_min,from=addDays(localDate(),-6),mins=insightMinutes(insightSessions().filter(x=>x.day>=from&&x.day<=localDate()).reduce((s,x)=>s+Number(x.duration_seconds||0),0)),st=insightStreaks();
 const goalText=goal?(mins>=goal?uiCopy('最近 7 天 '+mins+' 分，已達成每週 '+goal+' 分目標 🎉','Last 7 days: '+mins+' min, weekly goal of '+goal+' min reached 🎉'):uiCopy('最近 7 天 '+mins+' / '+goal+' 分，還差 '+(goal-mins)+' 分','Last 7 days: '+mins+' / '+goal+' min, '+(goal-mins)+' min to go')):'';
 return '<div class="panel insight-panel" data-insight-panel="walk"><h3 class="insight-title">🔥 '+esc(uiCopy('活動節奏','Activity rhythm'))+'</h3>'+
  (goal?'<div data-insight-goal>'+insightBar(mins/goal*100,goalText)+'<p class="caption">'+esc(goalText)+'</p></div>':'')+
  '<p data-insight-streak>'+esc(st.current?uiCopy('已連續 '+st.current+' 天有活動','Active '+st.current+' days in a row'):uiCopy('今天還沒有活動紀錄','No activity logged today yet'))+(st.best>1?' · '+esc(uiCopy('最長 '+st.best+' 天','best '+st.best+' days')):'')+'</p>'+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightActivityWeeks">'+esc(uiCopy('近 4 週','Last 4 weeks'))+'</button><button type="button" class="button outline" data-action="insightActivityHours">'+esc(uiCopy('活動時段','Time of day'))+'</button><button type="button" class="button outline" data-action="insightGoal">'+esc(goal?uiCopy('調整每週目標','Edit weekly goal'):uiCopy('設定每週目標','Set weekly goal'))+'</button></div></div>';
}
function insightGoalSheet(){
 const g=insightPrefs().weekly_goal_min;
 return modal(uiCopy('每週活動目標','Weekly activity goal'),'<form data-form="insightGoal"><p class="caption">'+esc(uiCopy('依最近 7 天的散步與玩耍分鐘數顯示進度。目標由你決定，只存在這台裝置；填 0 可取消。','Progress uses walk and play minutes from the last 7 days. You choose the goal; it is saved on this device only. Enter 0 to remove it.'))+'</p>'+
  field(uiCopy('每週目標（分鐘）','Weekly goal (minutes)'),'weekly_goal','number','min="0" max="5000" step="1" inputmode="numeric" enterkeyhint="done" required value="'+(g||'')+'"')+
  '<div class="batch-chips insight-goal-presets">'+[60,150,210,300].map(n=>'<button type="button" class="mini-button" data-insight-goal-preset="'+n+'">'+n+' '+esc(uiCopy('分','min'))+'</button>').join('')+'</div>'+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存目標','Save goal'))+'</button></form>');
}
function insightActivityWeeks(){
 const today=localDate(),ss=insightSessions(),weeks=[0,1,2,3].map(i=>{const end=addDays(today,-7*i),start=addDays(end,-6),rows=ss.filter(x=>x.day>=start&&x.day<=end);return {start,end,count:rows.length,min:insightMinutes(rows.reduce((s,x)=>s+Number(x.duration_seconds||0),0))}});
 const max=Math.max(...weeks.map(w=>w.min),1),goal=insightPrefs().weekly_goal_min;
 return modal(uiCopy('近 4 週活動','Last 4 weeks'),'<ol class="insight-bars" data-insight-weeks>'+weeks.map((w,i)=>'<li><span class="insight-bar-label">'+esc(i?uiCopy(i+' 週前',i+'w ago'):uiCopy('最近 7 天','Last 7 days'))+'<small>'+esc(w.start.slice(5)+'–'+w.end.slice(5))+'</small></span>'+insightBar(w.min/max*100,w.min+' '+uiCopy('分','min'))+'<span class="insight-bar-value">'+esc(uiCopy(w.min+' 分・'+w.count+' 次',w.min+' min · '+insightPlural(w.count,'session','sessions')))+(goal&&w.min>=goal?' ✅':'')+'</span></li>').join('')+'</ol>'+(goal?'<p class="caption">'+esc(uiCopy('✅ 代表達成每週 '+goal+' 分目標','✅ means the '+goal+'-minute weekly goal was met'))+'</p>':''));
}
function insightActivityHours(){
 const from=addDays(localDate(),-89),ss=insightSessions().filter(x=>x.day>=from),slots=[['🌅','清晨 5–9 點','Early 5–9',h=>h>=5&&h<9],['☀️','白天 9–17 點','Daytime 9–17',h=>h>=9&&h<17],['🌇','傍晚 17–21 點','Evening 17–21',h=>h>=17&&h<21],['🌙','夜間 21–5 點','Night 21–5',h=>h>=21||h<5]];
 const counts=slots.map(s=>ss.filter(x=>s[3](x.hour)).length),max=Math.max(...counts,1);
 return modal(uiCopy('活動時段（近 90 天）','Time of day (last 90 days)'),ss.length?'<ol class="insight-bars" data-insight-hours>'+slots.map((s,i)=>'<li><span class="insight-bar-label">'+s[0]+' '+esc(uiCopy(s[1],s[2]))+'</span>'+insightBar(counts[i]/max*100,counts[i]+'')+'<span class="insight-bar-value">'+esc(uiCopy(counts[i]+' 次',insightPlural(counts[i],'time','times')))+'</span></li>').join('')+'</ol><p class="caption">'+esc(uiCopy('依開始時間計算，共 '+ss.length+' 次。','By start time; '+insightPlural(ss.length,'session','sessions')+'.'))+'</p>':empty(esc(uiCopy('近 90 天還沒有活動紀錄','No activity in the last 90 days'))));
}

/* 13. Record overview for the current pet (home tab). */
function insightOverview(){
 const p=currentPet();if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 const tables=[['health_records','🩺','健康紀錄','Health records'],['medications','💊','用藥','Medications'],['diary_entries','📔','日記','Journal entries'],['fund_transactions','💰','基金收支','Fund entries'],['walk_sessions','🌳','活動','Activities']];
 const counts=tables.map(([t,e,zh,en])=>[e,uiCopy(zh,en),Array.isArray(meta.state[t])?meta.state[t].filter(r=>r.pet_id===p.id).length:0]);
 const dates=[...owned('health_records').map(r=>r.occurred_on),...(meta.state.diary_entries||[]).filter(r=>r.pet_id===p.id).map(r=>r.occurred_on),...owned('fund_transactions').map(r=>r.occurred_on),...insightSessions().map(x=>x.day)].map(String).filter(validDate).sort();
 const together=p.joined_on&&validDate(p.joined_on)?dayNumber(isMemorialPet(p)?p.profile_details.stopped_on:localDate())-dayNumber(p.joined_on)+1:0;
 return modal(uiCopy(p.name+' 的紀錄總覽',p.name+' — record overview'),'<div data-insight-overview>'+counts.map(([e,l,n])=>row(e,l,uiCopy(n+' 筆',insightPlural(n,'entry','entries')))).join('')+
  '<p class="caption">'+esc(dates.length?uiCopy('第一筆紀錄 '+insDay(dates[0])+'，最近一筆 '+insDay(dates.at(-1))+'。','First record '+insDay(dates[0])+', latest '+insDay(dates.at(-1))+'.'):uiCopy('還沒有任何紀錄。','No records yet.'))+(together>0?' '+esc(uiCopy('一起生活第 '+together+' 天。','Day '+together+' together.')):'')+'</p></div>');
}
function insightHomeButton(){return '<button type="button" class="button outline wide" data-action="insightOverview" data-insight-panel="home">📊 '+esc(uiCopy('紀錄總覽','Record overview'))+'</button>'}

/* 14–16. Field shortcuts inside sheets: today/yesterday chips, amount chips, live character counts. */
/* In-form shortcuts are role=button spans, not <button>: forms keep exactly their own buttons (submit
   detection, draft checks and existing "form X button" selectors stay unchanged). Enter/Space activate them. */
function insightChip(text,label,key,value){const native=['insightAmount','quickCustom'].includes(key),b=document.createElement(native?'button':'span');b.className='mini-button insight-chip';if(native)b.type='button';else{b.setAttribute('role','button');b.tabIndex=0;}b.dataset[key]=value;b.textContent=text;if(label){const vis=String(text).replace(/\s+/g,' ').trim();b.setAttribute('aria-label',vis&&/\p{L}/u.test(vis)&&!String(label).includes(vis)?vis+'，'+label:label)}return b}/* C200-012: the spoken name starts with what's on screen, so Voice Control's 'tap 早 08:00' works; number-only chips such as −500 keep their name */
document.addEventListener('keydown',event=>{const t=event.target;if(t?.classList?.contains('insight-chip')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
function insightEnhanceSheet(sheet){
 if(!sheet||sheet.dataset.insightEnhanced)return;sheet.dataset.insightEnhanced='1';
 for(const input of sheet.querySelectorAll('input[type=date]')){
  if(!INSIGHT_DATE_FIELDS.has(input.name)||input.disabled||input.readOnly||input.nextElementSibling?.matches?.('[data-insight-dates]'))continue;
  const box=document.createElement('div');box.className='insight-chips';box.dataset.insightDates='';
  for(const [offset,zh,en] of [[0,'今天','Today'],[-1,'昨天','Yesterday']]){
   const value=addDays(localDate(),offset);if(input.min&&value<input.min||input.max&&value>input.max)continue;
   box.append(insightChip(uiCopy(zh,en),uiCopy('日期設為'+zh,'Set date to '+en.toLowerCase()),'insightDate',String(offset)));
  }
  if(box.children.length)input.after(box);
 }
 // Amount chips moved to batch 15 (b15Quick): ±100/300/500/800/1000 plus the owner's own quick amounts, on every money field.
 for(const area of sheet.querySelectorAll('textarea[maxlength]')){
  if(area.readOnly||area.nextElementSibling?.matches?.('[data-insight-count]'))continue;
  const max=Number(area.getAttribute('maxlength'));if(!(max>0))continue;
  const out=document.createElement('small');out.className='insight-count';out.dataset.insightCount='';out.setAttribute('aria-hidden','true');area.after(out);insightCount(area);
 }
 // Field polish: numeric fields the app turns into text inputs get a length cap (validation still decides),
 // and the lost-poster phone (the owner's own number) can be filled from the device contact card.
 for(const input of sheet.querySelectorAll('input[data-numeric-input="1"]:not([maxlength])'))input.maxLength=12;
 const phone=sheet.querySelector('form[data-form=lostPoster] input[name=lost_phone]');if(phone&&!phone.autocomplete)phone.autocomplete='tel';
 const edit=sheet.querySelector('form[data-form=healthEdit] input[name=recordId]');
 if(edit&&!sheet.querySelector('[data-action=insightHealthCopy]')){const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.action='insightHealthCopy';b.dataset.id=edit.value;b.textContent=uiCopy('📋 以這筆為範本新增','📋 New record from this one');sheet.querySelector('form[data-form=healthEdit]').after(b)}
 const expense=sheet.querySelector('form[data-form=fund] input[name=kind][value=expense]');
 if(expense)fundQuickChoices(expense.form);
}
function insightCount(area){const out=area.nextElementSibling;if(!out?.matches?.('[data-insight-count]'))return;const max=Number(area.getAttribute('maxlength')),n=area.value.length;out.textContent=n+' / '+max;out.classList.toggle('near',n>=max*0.9)}
document.addEventListener('input',event=>{const t=event.target;if(t?.matches?.('textarea[maxlength]'))insightCount(t)});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-insight-date],[data-insight-amount],[data-insight-goal-preset],[data-fund-quick-kind]');if(!t)return;
 if(t.dataset.fundQuickKind)return applyFundQuickChoice(t);
 const form=t.closest('form');if(!form)return;let input;
 if(t.dataset.insightDate!==undefined){input=t.parentElement.previousElementSibling;if(!input?.matches('input[type=date]'))return;input.value=addDays(localDate(),Number(t.dataset.insightDate))}
 else if(t.dataset.insightAmount!==undefined){
  input=form.elements[t.closest('[data-quick-for]')?.dataset.quickFor||'amount'];if(!input)return;
  const n=Number(t.dataset.insightAmount),cur=Number(b12Digits(input.value))||0,max=Number(input.max)||999999999;
  if(!n)input.value='';
  else if(form.dataset.form==='insightBudget'){
   try{
    if(form.dataset.fundScope!==fundEntryScope())return;
    const total=(input.value.trim()?insightBudgetAmount(input.value):0)+n*100;
    input.value=total>0?String(Math.min(total,INSIGHT_BUDGET_MAX_MINOR)/100):'';
   }catch(error){toast(error.message,'error');return}
  }
  else if(input.hasAttribute('data-fund-amount')){
   const sign=form.elements.kind.value==='expense'?-1:1;
   if(Math.sign(n)!==sign)return;
   const total=Math.round((Math.abs(cur)+Math.abs(n))*100)/100;
   input.value=String(sign*Math.min(max,total));
  }else{
   const next=Math.round((cur+n)*100)/100;
   input.value=next>0?String(Math.min(max,next)):'';
  }
 }
 else{input=form.elements.weekly_goal;if(!input)return;input.value=t.dataset.insightGoalPreset}
 input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
function insightStyles(){
 if(document.getElementById('insight-styles'))return;const s=document.createElement('style');s.id='insight-styles';
 s.textContent='.insight-panel{margin-top:12px}.insight-title{margin:0 0 8px;font-size:1rem}.insight-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.insight-actions .button{flex:1 1 140px;min-height:44px}'+
  '.fund-quick-choices.insight-chips{flex-wrap:nowrap;max-width:100%;overflow-x:auto;padding:3px}.fund-quick-choices .insight-chip{display:flex;align-items:center;gap:6px;flex:0 0 auto;max-width:min(17em,100%);min-height:44px}'+
  '.fund-quick-choices .insight-chip>span{display:block;white-space:nowrap;overflow-wrap:normal}.fund-quick-choices .insight-chip>.fund-quick-title{min-width:0;overflow:hidden;text-overflow:ellipsis}.fund-quick-choices .insight-chip>span:last-child{flex:none}'+
  '.insight-since{list-style:none;padding:0;margin:0;display:grid;gap:6px}.insight-since small{opacity:.7}.insight-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}.insight-chip{display:inline-flex;align-items:center;justify-content:center;min-height:36px;min-width:44px;cursor:pointer;user-select:none}.insight-chip:focus-visible{outline:3px solid #416b54;outline-offset:2px}.insight-fill-last{min-height:32px;margin-bottom:6px}'+
  '.insight-count{display:block;text-align:right;font-size:.8rem;opacity:.7;margin-top:2px}.insight-count.near{opacity:1;font-weight:700;color:#9a503f}'+
  '.insight-bars{list-style:none;padding:0;margin:8px 0;display:grid;gap:8px}.insight-bars li{display:grid;grid-template-columns:minmax(4.5em,auto) 1fr auto;gap:8px;align-items:center}.insight-bars .progress{margin:0}.insight-bar-label small{display:block;font-size:.75rem}.insight-bar-value{font-variant-numeric:tabular-nums;font-size:.85rem;white-space:nowrap}'+
  '[data-insight-budget][data-over] .progress span{background:#b4412f}.insight-kinds{flex-wrap:wrap}';
 document.head.append(s);
}
/* Hooks: decorate after each render and after each sheet opens; route the new actions and forms. */
function insightDecorate(){
 const screen=$('screen'),p=currentPet();if(!screen||!p)return;
 const head=screen.querySelector('.heading');if(!head||screen.querySelector('[data-insight-panel]'))return;
 const html=meta.tab==='fund'?insightFundPanel():meta.tab==='health'?insightHealthPanel():meta.tab==='walk'?insightWalkPanel():meta.tab==='home'?insightHomeButton():'';
 if(html)(meta.tab==='fund'?screen.querySelector('[data-fund-entry-actions]')||head:head).insertAdjacentHTML('afterend',html);
}
const insightBaseRender=render,insightBaseAction=handleAction,insightBaseSubmit=handleSubmit;
const INSIGHT_ACTIONS={insightFundYear:insightFundYear,insightFundTop:insightFundTop,insightBudget:insightBudgetSheet,insightHealthKind:insightHealthKind,insightWeight:insightWeight,insightHealthCopy:insightHealthCopy,insightGoal:insightGoalSheet,insightActivityWeeks:insightActivityWeeks,insightActivityHours:insightActivityHours,insightOverview:insightOverview};
/* An insight decoration failure must never break the page; rethrow outside so it still shows in dev tools/tests (no console call: see tests/audit_frontend_privacy.cjs). */
function insightReport(e){setTimeout(()=>{throw e},0)}
render=function(...args){const r=insightBaseRender.apply(this,args);try{insightStyles();insightDecorate()}catch(e){insightReport(e)}return r};
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(INSIGHT_ACTIONS,action)){const r=await INSIGHT_ACTIONS[action](id);insightEnhanceSheet(document.querySelector('.modal'));return r}
 const r=await insightBaseAction(action,id,...rest);try{insightEnhanceSheet(document.querySelector('.modal'))}catch(e){insightReport(e)}return r;
};
handleSubmit=async function(form,submitter){
 const type=form.dataset.form;
 if(type==='insightBudget'){
  if(form.dataset.fundScope!==fundEntryScope())throw Error(uiCopy('毛孩、帳號或幣別已切換，請重新開啟預算。','The pet, account or currency changed. Reopen the budget.'));
  const input=form.elements.budget;let minor;
  try{minor=insightBudgetAmount(input.value)}catch(error){
   input.setCustomValidity(error.message);
   input.addEventListener('input',()=>input.setCustomValidity(''),{once:true});
   throw error;
  }
  saveInsightPrefs({budget_minor:minor});close();render();
  toast(minor?uiCopy('已設定每月預算 '+formatMoney(minor),'Monthly budget set to '+formatMoney(minor)):uiCopy('已取消每月預算','Monthly budget removed'),'success');return;
 }
 if(type==='insightGoal'){const v=String(form.elements.weekly_goal.value).trim();if(!/^\d{1,4}$/.test(v)||Number(v)>5000)throw Error(uiCopy('目標請填 0 到 5000 分鐘的整數','Enter a whole number of minutes from 0 to 5000'));saveInsightPrefs({weekly_goal_min:Number(v)});close();render();toast(Number(v)?uiCopy('已設定每週目標 '+v+' 分','Weekly goal set to '+v+' min'):uiCopy('已取消每週目標','Weekly goal removed'),'success');return}
 return insightBaseSubmit(form,submitter);
};

/* ======================= Claude batch 11 (2026-11-05) =======================
   ① savings-goal celebration ② tidy vet-prep and handoff cards ③ home order + open-app prompt ④ pet voice clips.
   Same rules as above: wraps existing functions, no existing line changed, device-only preferences under "pawdays-". */
function b11Scope(){return JSON.stringify([meta.mode,meta.user?.id||'guest'])}
function b11Read(key,fallback){try{const v=JSON.parse(localStorage.getItem(key)||'null');return v??fallback}catch{return fallback}}
function b11Write(key,value){try{if(value==null)localStorage.removeItem(key);else localStorage.setItem(key,JSON.stringify(value))}catch{throw Error(uiCopy('這台裝置無法保存設定（瀏覽器儲存空間不可用）','This device could not save the setting'))}}
function b11Stamp(iso){const d=new Date(iso);return d.getFullYear()+'/'+(d.getMonth()+1)+'/'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function b11Md(date){const [y,m,d]=String(date).split('-').map(Number);return (y===Number(localDate().slice(0,4))?'':y+'/')+m+'/'+d}

/* ① Savings goal reached: congratulate, record date+time (device), offer a new goal or a diary note. */
function goalKey(p=currentPet()){return 'pawdays-fund-goals:'+JSON.stringify([meta.mode,meta.user?.id||'guest',p?.id||''])}
function goalHistory(p=currentPet()){const v=b11Read(goalKey(p),[]);return Array.isArray(v)?v.filter(x=>Number.isSafeInteger(x?.goal_minor)&&x.goal_minor>0&&Number.isFinite(Date.parse(x?.achieved_at))):[]}
function goalSnapshot(){const p=currentPet();return p?{pet:p.id,goal:Number(p.fund_target_minor||0),balance:moneyBalance()}:null}
function goalCheck(before){
 const p=currentPet(),now=goalSnapshot();if(!p||!now||!before||before.pet!==now.pet||!(now.goal>0)||now.balance<now.goal)return false;
 if(before.goal===now.goal&&before.balance>=before.goal)return false;
 const list=goalHistory(p);if(list.some(x=>x.goal_minor===now.goal))return false;
 const entry={goal_minor:now.goal,balance_minor:now.balance,achieved_at:new Date().toISOString()};
 try{b11Write(goalKey(p),[...list,entry].slice(-50))}catch{}
 goalCelebrate(p,entry);return true;
}
function goalCelebrate(p,e){
 modal(uiCopy('🎉 恭喜達成儲蓄目標！','🎉 Savings goal reached!'),'<div data-goal-celebrate><p class="goal-big">'+esc(uiCopy(p.name+' 的醫療預備金已存到 '+formatMoney(e.balance_minor),p.name+'\'s fund reached '+formatMoney(e.balance_minor)))+'</p>'+
  '<p>'+esc(uiCopy('目標 '+formatMoney(e.goal_minor)+' 已達成','Goal of '+formatMoney(e.goal_minor)+' reached'))+'</p><p class="caption" data-goal-time>'+esc(uiCopy('達成時間：','Reached: ')+b11Stamp(e.achieved_at))+'</p>'+
  '<p>'+esc(uiCopy('要設定新的儲蓄目標嗎？','Set a new savings goal?'))+'</p>'+
  '<button type="button" class="button wide" data-action="fundGoal" data-id="pet">'+esc(uiCopy('設定新的儲蓄目標','Set a new goal'))+'</button>'+
  '<button type="button" class="button outline wide" data-action="goalDiary" data-id="'+esc(e.achieved_at)+'">'+esc(uiCopy('📔 寫進日記留念','📔 Save to journal'))+'</button>'+
  '<button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('先不用','Not now'))+'</button>'+
  '<p class="smallprint">'+esc(uiCopy('達成紀錄保存在這台裝置；寫進日記才會跟著帳號同步與備份。','The record is kept on this device; saving to the journal syncs and backs it up with your account.'))+'</p></div>');
}
async function goalDiary(at){
 const p=currentPet(),e=goalHistory(p).find(x=>x.achieved_at===at);if(!p||!e)throw Error(uiCopy('找不到這次達成紀錄','Achievement not found'));
 const note=uiCopy('🎉 基金達成儲蓄目標 '+formatMoney(e.goal_minor)+'（'+b11Stamp(e.achieved_at)+'，當時餘額 '+formatMoney(e.balance_minor)+'）','🎉 Fund goal of '+formatMoney(e.goal_minor)+' reached ('+b11Stamp(e.achieved_at)+', balance '+formatMoney(e.balance_minor)+')');
 const row={pet_id:p.id,occurred_on:localDate(new Date(e.achieved_at)),mood:'happy',note};if(meta.user?.id)row.owner_id=meta.user.id;
 const saved=await write('diary_entries',row);if(!saved)return;await afterWrite(uiCopy('已寫進日記','Saved to journal'));
}
function goalHistoryLine(){
 const list=goalHistory();if(!list.length)return '';
 return '<details class="goal-history" data-goal-history><summary>🏆 '+esc(uiCopy('儲蓄目標達成紀錄（'+list.length+' 次）','Savings goal reached ('+list.length+')'))+'</summary><p class="caption">'+esc(uiCopy('基金餘額每次達到你設定的儲蓄目標，就會記下當時的目標金額與日期（最近 10 次）。','Each time the fund balance reaches your savings goal, the goal amount and date are noted here (last 10).'))+'</p><ul class="insight-since">'+list.slice().reverse().slice(0,10).map(x=>'<li>'+esc(formatMoney(x.goal_minor))+' · <small>'+esc(b11Stamp(x.achieved_at))+'</small></li>').join('')+'</ul></details>';
}

/* ② Tidy vet-prep and handoff text. Works on the app's own output section by section, so every 【】 header and
   every fact other features add (observations, photos, activity, adherence) stays; only the noisy parts change:
   this year's dates lose the year, health rows name the usual clinic once and skip weight-only rows (weight has
   its own section), the weight section is one latest/change line, an empty activity section is one line, and the
   handoff card fills clinic phone, backup contact and chip from the pet's emergency info.
   Only the Chinese text is changed; other languages keep the original output. */
function tidySections(text){const out=[];let cur={head:'',body:[]};String(text).split('\n').forEach(l=>{if(/^【.+】$/.test(l)){out.push(cur);cur={head:l,body:[]}}else cur.body.push(l)});out.push(cur);return out.filter(s=>s.head||s.body.length)}
function tidyJoin(secs){return secs.map(s=>(s.head?[s.head,...s.body]:s.body).join('\n')).join('\n')}
function tidySet(s,lines){s.body=[...lines,...(s.body.at(-1)===''?['']:[])]}
function tidyYear(text){const y=String(new Date().getFullYear());return text.replace(new RegExp('\\b'+y+'-(\\d\\d)-(\\d\\d)\\b','g'),(m,a,b)=>Number(a)+'/'+Number(b))}
function tidyChip(secs){const p=currentPet(),chip=p?.profile_details?.emergency?.chip;const first=secs.find(s=>s.head);if(!first||!chip||secs.some(s=>s.body.some(l=>l.startsWith('晶片號碼：'))))return;const i=first.body.findIndex(l=>l.startsWith('毛孩：'));first.body.splice(i+1,0,'晶片號碼：'+chip)}
function tidyVetText(text,from,to){
 const p=currentPet(),secs=tidySections(text);tidyChip(secs);
 secs.forEach(s=>{
  if(s.head==='【體重】'){const ws=owned('health_records').filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on)));if(!ws.length)return;
   const last=ws.at(-1),first=ws.length>1?ws[Math.max(0,ws.length-5)]:null,d=first?Number(last.weight_kg)-Number(first.weight_kg):0;
   tidySet(s,['最新 '+Number(last.weight_kg)+' kg（'+b11Md(last.occurred_on)+'）'+(first?'｜比 '+b11Md(first.occurred_on)+' '+(d>0?'+':d<0?'−':'±')+Math.abs(d).toFixed(2)+' kg':''),...(ws.length>2?['近期：'+ws.slice(-5).map(h=>b11Md(h.occurred_on)+' '+Number(h.weight_kg)).join('・')]:[])])}
  else if(s.head==='【活動統計】'){if(s.body.some(l=>l.includes('這段期間尚無活動紀錄')))tidySet(s,['未記錄（沒有紀錄不代表沒有活動）']);else s.body=s.body.filter(l=>!/^\d{4}-\d\d-\d\d ～ /.test(l)&&!l.startsWith('依活動開始'))}
  else if(/^【(最近健康紀錄|健康紀錄（)/.test(s.head)){
   const all=owned('health_records').filter(h=>(!from||h.occurred_on>=from)&&(!to||h.occurred_on<=to)).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on)));if(!all.length)return;
   const rows=all.filter(h=>!(h.kind==='weight'&&!String(h.note||'').trim())),shown=from||to?rows:rows.slice(0,5);
   const count=new Map();shown.forEach(h=>h.clinic_name&&count.set(h.clinic_name,(count.get(h.clinic_name)||0)+1));const main=[...count].sort((a,b)=>b[1]-a[1])[0]?.[0]||'';
   const L=[];if(main)L.push('醫院：'+main);if(!rows.length)L.push('只有體重紀錄（見上方體重）');
   shown.forEach(h=>L.push('• '+b11Md(h.occurred_on)+'｜'+(labelKind[h.kind]||'其他')+'｜'+(String(h.note||'').replace(/\s*\n\s*/g,'；').trim()||'（未填內容）')+(Number(h.weight_kg)>0?'｜'+Number(h.weight_kg)+' kg':'')+(h.clinic_name&&h.clinic_name!==main?'（'+h.clinic_name+'）':'')));
   if(shown.length<rows.length)L.push('另有 '+(rows.length-shown.length)+' 筆較早的紀錄，可用上方日期篩選');
   tidySet(s,L)}
 });
 return tidyYear(tidyJoin(secs));
}
function tidyHandoffText(text){
 const p=currentPet(),e=p.profile_details?.emergency||{},clinic=latestClinic(p),secs=tidySections(text);tidyChip(secs);
 secs.forEach(s=>{
  if(s.head==='【獸醫診所】'){const name=clinic?.clinic_name||e.clinic||'',phone=clinic?.clinic_phone||e.clinic_phone||'';if(name||phone)s.body[0]=[name,phone].filter(Boolean).join(' ')}
  else if(s.head==='【緊急聯絡人】'){const who=[e.contact_name,e.contact_phone].filter(Boolean).join(' ');if(who)s.body=s.body.map(l=>l==='• 備用聯絡人：'?l+who:l)}
 });
 return tidyYear(tidyJoin(secs));
}
function tidyGlance(kind){
 const p=currentPet(),meds=owned('medications').filter(m=>m.active),ws=owned('health_records').filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))),lastVisit=owned('health_records').filter(h=>h.kind==='visit').map(h=>h.occurred_on).sort().at(-1),e=p.profile_details?.emergency||{};
 /* C200-104: a phone number never breaks in the middle (「0900-000-0／00」); the name and number may still wrap between them. */
 const nw=v=>esc(v).replace(/(\+?\d[\d\- ]{5,}\d)/g,'<span class="glance-nw">$1</span>');
 const cell=(icon,label,value)=>'<div class="glance-cell"><span>'+icon+' '+esc(label)+'</span><strong>'+nw(value)+'</strong></div>';
 const cells=kind==='vet'?[cell('🩺','上次就醫',lastVisit?b11Md(lastVisit)+'・'+insightDaysAgo(lastVisit):'無紀錄'),cell('💊','使用中用藥',meds.length+' 項'),cell('⚖️','最新體重',ws.length?Number(ws.at(-1).weight_kg)+' kg':'無紀錄'),cell('⚠️','過敏',p.allergies?'有，見內容':'未填')]
  :[cell('💊','使用中用藥',meds.length+' 項'),cell('🏥','醫院電話',e.clinic_phone||latestClinic(p)?.clinic_phone||'未填'),cell('📞','緊急聯絡人',e.contact_name||e.contact_phone?[e.contact_name,e.contact_phone].filter(Boolean).join(' '):'未填'),cell('⚠️','過敏',p.allergies?'有，見內容':'未填')];
 return '<div class="glance" data-glance="'+kind+'" aria-label="重點一覽">'+cells.join('')+'</div>';
}
function tidyApply(kind,from,to){
 const sheet=document.querySelector('.modal'),box=sheet?.querySelector('#care-handoff-text');if(!box||currentLocale()!=='zh-TW'||!currentPet())return;
 const text=kind==='vet'?tidyVetText(box.value,from,to):tidyHandoffText(box.value);
 sheet.querySelector('.share-options')?.remove();const tools=sheet.querySelector('[data-action=prepareCareDocument]')?.parentElement;if(tools&&tools.querySelector('[data-care-document]'))tools.remove();
 sheet.querySelector('.share-savebar')?.classList.remove('share-savebar');sheet.querySelector('[data-glance]')?.remove();
 box.value=text;box.rows=Math.min(24,Math.max(12,text.split('\n').length));enhanceShareSheet(sheet);
 box.closest('.modal').querySelector('.share-options')?.insertAdjacentHTML('beforebegin',tidyGlance(kind));
 sheet._initial=modalDraftSnapshot(sheet);
}

/* ③ Home: user order of the four home blocks + optional open-app prompt (start walk/play, due meds/routines). */
const HOME_BLOCKS=[['summary','今天的摘要','Today'],['routines','例行照護','Care routines'],['observations','日常觀察','Daily observations'],['quick','快速記錄','Quick entry']];
function homeLayoutKey(){return 'pawdays-home-layout:'+b11Scope()}
function homeLayout(){const v=b11Read(homeLayoutKey(),{}),keys=HOME_BLOCKS.map(b=>b[0]),order=Array.isArray(v.order)&&v.order.length===keys.length&&keys.every(k=>v.order.includes(k))?v.order:keys;
 const launch=v.launch&&typeof v.launch==='object'?v.launch:{};return {order,launch:{walk:launch.walk===true,play:launch.play===true,meds:launch.meds===true,routines:launch.routines===true}}}
const b11BaseHome=home;
home=function(...args){
 const html=b11BaseHome.apply(this,args),p=currentPet();if(!p||isMemorialPet(p))return html;
 const order=homeLayout().order;if(order.join()===HOME_BLOCKS.map(b=>b[0]).join())return html;
 try{
  const visit=upcomingVisits()[0],parts={summary:section('今天的摘要')+todayTaskOverview()+(visit?visitCard(visit):''),routines:routineToday(),observations:observationToday(),quick:homeGroupStrip()+section('快速記錄')+homeRecordShortcuts()};
  const joined=HOME_BLOCKS.map(b=>parts[b[0]]).join(''),at=html.indexOf(joined);if(at<0){meta.homeOrderUnavailable=true;return html}
  return html.slice(0,at)+order.map(k=>parts[k]).join('')+html.slice(at+joined.length);
 }catch(e){insightReport(e);return html}
};
function homeLayoutSheet(){
 const l=homeLayout(),names=Object.fromEntries(HOME_BLOCKS.map(([k,zh,en])=>[k,uiCopy(zh,en)]));
 const list='<ol class="home-order" data-home-order>'+l.order.map((k,i)=>'<li data-block="'+k+'"><span>'+esc(names[k])+'</span><span class="home-order-btns"><button type="button" class="mini-button" data-action="homeOrderMove" data-id="'+k+'|up"'+(i?'':' disabled')+' aria-label="'+esc(uiCopy(names[k]+'往上移',names[k]+' up'))+'">↑</button><button type="button" class="mini-button" data-action="homeOrderMove" data-id="'+k+'|down"'+(i<l.order.length-1?'':' disabled')+' aria-label="'+esc(uiCopy(names[k]+'往下移',names[k]+' down'))+'">↓</button></span></li>').join('')+'</ol>';
 const opt=(k,zh,en)=>'<label class="check-row"><input type="checkbox" name="'+k+'"'+(l.launch[k]?' checked':'')+'> '+esc(uiCopy(zh,en))+'</label>';
 return modal(uiCopy('首頁排序與開啟提示','Home order & open-app prompt'),'<h4>'+esc(uiCopy('首頁區塊順序','Home block order'))+'</h4>'+list+(meta.homeOrderUnavailable?'<p class="card-note">'+esc(uiCopy('目前版本的首頁無法套用排序，已保持原順序。','This home layout cannot be reordered right now; the default order is kept.'))+'</p>':'')+
  '<button type="button" class="button secondary wide" data-action="homeOrderReset">'+esc(uiCopy('恢復預設順序','Reset order'))+'</button>'+
  '<form data-form="homeLaunch"><h4>'+esc(uiCopy('打開 App 時先問我','When I open the app, ask me about'))+'</h4>'+opt('walk','開始散步','Starting a walk')+opt('play','開始玩耍','Starting play time')+opt('meds','今天還沒吃的藥','Medicine still due today')+opt('routines','今天到期的例行照護（洗澡、驅蟲等）','Care routines due today (bath, deworming…)')+
  '<p class="caption">'+esc(uiCopy('每次打開 App 只問一次，只有在有事可做時才出現；設定只存在這台裝置。','Asked once per app open and only when there is something to do. Saved on this device.'))+'</p><button class="button wide" type="submit">'+esc(uiCopy('儲存開啟提示','Save prompt'))+'</button></form>');
}
function homeOrderMove(spec){
 const [k,dir]=String(spec||'').split('|'),l=homeLayout(),i=l.order.indexOf(k),j=dir==='up'?i-1:i+1;if(i<0||j<0||j>=l.order.length)return;
 const order=l.order.slice();[order[i],order[j]]=[order[j],order[i]];b11Write(homeLayoutKey(),{...l,order});render();homeLayoutSheet();
 document.querySelector('.modal [data-home-order] li[data-block="'+k+'"] [data-id="'+k+'|'+dir+'"]:not([disabled])')?.focus();
}
function launchItems(){
 const p=currentPet(),l=homeLayout().launch;if(!p||isMemorialPet(p))return [];
 const items=[],running=meta.activeWalk||meta.walkSeconds>0||meta.walkSaveAttempt;
 if(!running&&l.walk)items.push({kind:'start',type:'walk',html:'<button type="button" class="button wide" data-action="launchStart" data-id="walk">🌳 '+esc(uiCopy('開始散步','Start a walk'))+'</button>'});
 if(!running&&l.play&&v25Ready())items.push({kind:'start',type:'play',html:'<button type="button" class="button outline wide" data-action="launchStart" data-id="play">🧶 '+esc(uiCopy('開始玩耍','Start play time'))+'</button>'});
 let tasks=[];try{tasks=todayTasks()}catch{}
 const due=t=>t.state==='pending'||t.state==='overdue';
 if(l.meds)for(const t of tasks.filter(t=>t.id.startsWith('med:')&&due(t)))items.push({kind:'task',html:'<li>💊 '+esc(t.label)+' · '+esc(t.detail)+(t.state==='overdue'?' · <strong>'+esc(uiCopy('已過時間','overdue'))+'</strong>':'')+'</li>'});
 if(l.routines)for(const t of tasks.filter(t=>t.id.startsWith('routine:')&&due(t)))items.push({kind:'task',html:'<li>🛁 '+esc(t.label)+' · '+esc(t.detail)+'</li>'});
 return items;
}
function launchPrompt(){
 const p=currentPet(),items=launchItems();if(!items.length||meta.modal)return false;
 const tasks=items.filter(i=>i.kind==='task'),starts=items.filter(i=>i.kind==='start');
 modal(uiCopy('嗨，'+p.name+' 在等你','Hi, '+p.name+' is waiting'),'<div data-launch-prompt>'+(tasks.length?'<h4>'+esc(uiCopy('今天還沒完成','Still to do today'))+'</h4><ul class="launch-tasks">'+tasks.map(i=>i.html).join('')+'</ul><button type="button" class="button wide" data-action="todayTasks">'+esc(uiCopy('打開今日待辦','Open today\'s tasks'))+'</button>':'')+starts.map(i=>i.html).join('')+'<button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('稍後再說','Later'))+'</button><p class="smallprint">'+esc(uiCopy('要關閉：到「帳號與資料安全 › 顯示與偏好 › 首頁顯示與排序」，在「打開 App 時先問我」取消勾選，再點「儲存開啟提示」。','To turn this off, go to Account and data safety › Display and preferences › Home items and order, untick your choices under “When I open the app, ask me about”, then tap “Save prompt”.'))+'</p></div>');
 return true;
}
async function launchStart(type){
 if(!['walk','play'].includes(type))return;close();meta.tab='walk';render();
 if(v25Ready())await b11BaseAction('activityType',type);
 await b11BaseAction('walkToggle');
}

/* ④ Pet voice: record up to 10 s (or pick an audio file), trim, name, save as WAV in IndexedDB "pawdays-voice".
   Free plan keeps 1 clip per account on this device; the paid limit is only reserved (payments are not enabled).
   Optional: play the chosen clip when the app opens, before the home screen. */
const VOICE_DB='pawdays-voice',VOICE_MAX=10,VOICE_MIN=0.5,VOICE_PLANS={free:{limit:1},plus:{limit:10}};
function voicePlan(){return 'free'}/* No purchase flow exists (PD-22-06/07 undecided); never unlock without one. */
function voiceLimit(){return VOICE_PLANS[voicePlan()].limit}
function voicePrefsKey(){return 'pawdays-voice:'+b11Scope()}
function voicePrefs(){const v=b11Read(voicePrefsKey(),{});return {launch_id:typeof v.launch_id==='string'?v.launch_id:'',play_on_open:v.play_on_open===true}}
function voiceDb(){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return reject(Error(uiCopy('這個瀏覽器不支援本機儲存錄音','This browser cannot store recordings')));const fail=()=>reject(Error(uiCopy('這個瀏覽器目前無法使用本機錄音儲存（可能是私密瀏覽或儲存空間被封鎖）','This browser cannot store recordings here right now (private browsing or blocked storage?)')));let r;try{r=indexedDB.open(VOICE_DB,1)}catch{return fail()}r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains('clips'))r.result.createObjectStore('clips',{keyPath:'id'})};r.onsuccess=()=>resolve(r.result);r.onerror=fail;r.onblocked=fail})}
async function voiceTx(mode,work){const db=await voiceDb();try{return await new Promise((resolve,reject)=>{const tx=db.transaction('clips',mode),st=tx.objectStore('clips');let out;Promise.resolve(work(st)).then(v=>out=v,reject);tx.oncomplete=()=>resolve(out);tx.onerror=tx.onabort=()=>reject(tx.error||Error('IndexedDB'))})}finally{db.close()}}
function voiceReq(req){return new Promise((resolve,reject)=>{req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error)})}
async function voiceList(){const all=await voiceTx('readonly',st=>voiceReq(st.getAll()));return (all||[]).filter(c=>c.scope===b11Scope()).sort((a,b)=>String(a.created_at).localeCompare(String(b.created_at)))}
async function voiceMarkerSync(){
 /* "Delete all data on this device" removes every pawdays* localStorage key but only the IndexedDB stores it knows.
    A missing marker with clips present means the device data was wiped, so the clips go too. */
 let marker=null;try{marker=localStorage.getItem('pawdays-voice-present')}catch{return}
 if(marker||location.origin==='null')return;/* opaque pages (file/about:blank) cannot use IndexedDB; Chromium even reports a stray rejection */
 /* Never create the database just to look: only open it if it already exists. */
 try{const dbs=await indexedDB.databases?.();if(!dbs?.some(d=>d.name===VOICE_DB))return;const all=await voiceTx('readonly',st=>voiceReq(st.getAll()));if(all?.length)await voiceTx('readwrite',st=>voiceReq(st.clear()))}catch{}
}
function voiceMark(){try{localStorage.setItem('pawdays-voice-present','1')}catch{}}
function voiceCtx(){const C=window.AudioContext||window.webkitAudioContext;if(!C)throw Error(uiCopy('這個瀏覽器不支援剪輯錄音','This browser cannot edit audio'));meta.voiceCtx=meta.voiceCtx||new C();return meta.voiceCtx}
function voiceDecode(buf){const ctx=voiceCtx();return new Promise((resolve,reject)=>{const p=ctx.decodeAudioData(buf,resolve,()=>reject(Error(uiCopy('無法讀取這段聲音，請換一個檔案或重新錄','Could not read this audio; try another file or record again'))));p?.catch?.(()=>{})})}
function voiceWav(buffer,start,end,rate=22050){
 const sr=buffer.sampleRate,from=Math.max(0,Math.floor(start*sr)),to=Math.min(buffer.length,Math.floor(end*sr)),n=Math.max(1,Math.floor((to-from)*rate/sr)),ch=buffer.numberOfChannels,data=[...Array(ch)].map((_,i)=>buffer.getChannelData(i));
 const out=new DataView(new ArrayBuffer(44+n*2)),w=(o,s)=>[...s].forEach((c,i)=>out.setUint8(o+i,c.charCodeAt(0)));
 w(0,'RIFF');out.setUint32(4,36+n*2,true);w(8,'WAVE');w(12,'fmt ');out.setUint32(16,16,true);out.setUint16(20,1,true);out.setUint16(22,1,true);out.setUint32(24,rate,true);out.setUint32(28,rate*2,true);out.setUint16(32,2,true);out.setUint16(34,16,true);w(36,'data');out.setUint32(40,n*2,true);
 for(let i=0;i<n;i++){const pos=from+i*sr/rate,a=Math.floor(pos),f=pos-a;let v=0;for(const d of data){const x=d[Math.min(to-1,a)]||0,y=d[Math.min(to-1,a+1)]||0;v+=x+(y-x)*f}v/=ch;out.setInt16(44+i*2,Math.max(-1,Math.min(1,v))*32767,true)}
 return new Blob([out],{type:'audio/wav'});
}
function voiceStop(){const r=meta.voiceRec;if(!r)return;clearInterval(r.timer);clearTimeout(r.limit);try{if(r.recorder.state!=='inactive')r.recorder.stop()}catch{}r.stream.getTracks().forEach(t=>t.stop())}
async function voiceManage(){
 const sheetTitle=uiCopy('毛孩的聲音','Pet voice');let list=[];try{await voiceMarkerSync();list=await voiceList()}catch(e){return modal(sheetTitle,'<p class="card-note">'+esc(e.message||String(e))+'</p>')}
 const pr=voicePrefs(),limit=voiceLimit(),pets=Object.fromEntries(meta.state.pets.map(p=>[p.id,p.name]));
 const rows=list.map(c=>'<div class="entry voice-row" data-voice-id="'+esc(c.id)+'"><div class="entry-emoji">🎙</div><div class="entry-text"><strong>'+esc(c.name)+'</strong><small>'+esc((pets[c.pet_id]||'')+' · '+Number(c.duration).toFixed(1)+uiCopy(' 秒',' s'))+(pr.launch_id===c.id?' · '+esc(uiCopy('開場聲音','Opening sound')):'')+'</small></div><div class="voice-btns"><button type="button" class="mini-button" data-action="voicePlay" data-id="'+esc(c.id)+'" aria-label="'+esc(uiCopy('播放 '+c.name,'Play '+c.name))+'">▶</button><button type="button" class="mini-button" data-action="voiceEdit" data-id="'+esc(c.id)+'">'+esc(uiCopy('剪輯','Trim'))+'</button>'+(pr.launch_id===c.id?'':'<button type="button" class="mini-button" data-action="voiceLaunch" data-id="'+esc(c.id)+'">'+esc(uiCopy('設為開場','Use on open'))+'</button>')+'<button type="button" class="mini-button record-delete" data-action="voiceDelete" data-id="'+esc(c.id)+'">'+esc(uiCopy('刪除','Delete'))+'</button></div></div>').join('');
 return modal(sheetTitle,'<div data-voice-manage><p class="caption" data-voice-plan>'+esc(uiCopy('免費方案可保存 '+limit+' 段錄音（目前 '+list.length+' 段）。付費方案預計可保存 '+VOICE_PLANS.plus.limit+' 段，尚未開通，不會收費。','Free plan keeps '+limit+' clip ('+list.length+' saved). A paid plan is planned for '+VOICE_PLANS.plus.limit+' clips; it is not available and nothing is charged.'))+'</p>'+
  (rows||empty(esc(uiCopy('還沒有錄音。錄下牠的叫聲，打開 App 時就能先聽到。','No clips yet. Record a bark or meow to hear it when the app opens.'))))+
  (list.length<limit?'<button type="button" class="button wide" data-action="voiceRecord">🎙 '+esc(uiCopy('錄一段（最長 10 秒）','Record (up to 10 s)'))+'</button>':'<p class="card-note" data-voice-full>'+esc(uiCopy('已達免費上限。要換一段聲音，可以「剪輯」現有錄音，或先刪除再錄。','Free limit reached. Trim the existing clip, or delete it and record again.'))+'</p>')+
  (list.length?'<label class="check-row"><input type="checkbox" data-voice-open'+(pr.play_on_open?' checked':'')+'> '+esc(uiCopy('打開 App 時先播放開場聲音','Play the opening sound when the app opens'))+'</label>':'')+
  '<p class="smallprint">'+esc(uiCopy('錄音只存在這台裝置，不會上傳，也不在備份 ZIP 裡。','Clips stay on this device; they are not uploaded or included in the backup ZIP.'))+'</p></div>');
}
/* The trim form stays hidden until the clip is decoded (voiceTrimUi), also when editing: otherwise a trim made
   while a slow decoder (WebKit) is still working would be reset to the full length when decoding finishes. */
function voiceEditor(clip=null){
 const p=currentPet();if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 return modal(clip?uiCopy('剪輯錄音','Trim clip'):uiCopy('錄下毛孩的聲音','Record your pet'),'<div data-voice-editor>'+(clip?'':'<div data-voice-stage="record"><button type="button" class="button wide" data-action="voiceRecStart">🎙 '+esc(uiCopy('開始錄音','Start recording'))+'</button><p class="caption" data-voice-timer aria-live="polite">'+esc(uiCopy('最長 10 秒，會自動停止。','Up to 10 seconds; stops automatically.'))+'</p><label class="button secondary wide file-button">📁 '+esc(uiCopy('或從檔案選取','Or pick an audio file'))+'<input type="file" accept="audio/*" data-voice-file></label></div>')+
  '<form data-form="voiceSave" data-voice-stage="trim" hidden><input type="hidden" name="clip_id" value="'+esc(clip?.id||'')+'"><p data-voice-length class="caption"></p>'+
  '<label class="field" for="voice-start">'+esc(uiCopy('從第幾秒開始','Start (s)'))+' <output data-voice-start-out>0.0</output></label><input class="input" id="voice-start" name="start" type="range" min="0" max="10" step="0.1" value="0">'+
  '<label class="field" for="voice-end">'+esc(uiCopy('到第幾秒結束','End (s)'))+' <output data-voice-end-out>0.0</output></label><input class="input" id="voice-end" name="end" type="range" min="0" max="10" step="0.1" value="0">'+
  '<p class="caption" data-voice-cut></p><button type="button" class="button outline wide" data-action="voicePreview">▶ '+esc(uiCopy('試聽剪輯後','Preview trim'))+'</button>'+
  field(uiCopy('名稱','Name'),'voice_name','text','maxlength="20" required value="'+esc(clip?.name||uiCopy(p.name+'的聲音',p.name+'\'s voice'))+'"')+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存錄音','Save clip'))+'</button></form></div>');
}
function voiceTrimUi(buffer){
 const sheet=document.querySelector('.modal [data-voice-editor]');if(!sheet)return;const form=sheet.querySelector('form[data-form=voiceSave]'),dur=Math.round(buffer.duration*10)/10;/* round: Safari resamples, so a 3 s file can decode as 2.9999 s */
 sheet._buffer=buffer;sheet.querySelector('[data-voice-stage=record]')?.setAttribute('hidden','');form.hidden=false;
 for(const n of ['start','end']){form.elements[n].max=String(dur)}form.elements.start.value='0';form.elements.end.value=String(Math.min(dur,VOICE_MAX));
 form.querySelector('[data-voice-length]').textContent=uiCopy('原始長度 '+dur.toFixed(1)+' 秒；剪輯後最長 10 秒。','Original '+dur.toFixed(1)+' s; up to 10 s after trimming.');voiceTrimSync(form);
}
function voiceTrimSync(form,changed){
 let s=Number(form.elements.start.value),e=Number(form.elements.end.value);const max=Number(form.elements.end.max);
 if(changed==='start'){if(e-s>VOICE_MAX)e=s+VOICE_MAX;if(e-s<VOICE_MIN)e=Math.min(max,s+VOICE_MIN)}else{if(e-s>VOICE_MAX)s=e-VOICE_MAX;if(e-s<VOICE_MIN)s=Math.max(0,e-VOICE_MIN)}
 form.elements.start.value=String(Math.round(s*10)/10);form.elements.end.value=String(Math.round(e*10)/10);s=Number(form.elements.start.value);e=Number(form.elements.end.value);
 form.querySelector('[data-voice-start-out]').textContent=s.toFixed(1);form.querySelector('[data-voice-end-out]').textContent=e.toFixed(1);
 form.querySelector('[data-voice-cut]').textContent=uiCopy('剪輯後 '+(e-s).toFixed(1)+' 秒','Trimmed: '+(e-s).toFixed(1)+' s');
}
async function voiceUseBlob(blob){const buf=await voiceDecode(await blob.arrayBuffer());voiceTrimUi(buf);return buf.duration}
async function voiceRecStart(){
 const sheet=document.querySelector('.modal [data-voice-editor]');if(!sheet)return;
 if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined')throw Error(uiCopy('這個瀏覽器不能直接錄音，請改用「從檔案選取」','This browser cannot record; pick an audio file instead'));
 voiceCtx();let stream;try{stream=await navigator.mediaDevices.getUserMedia({audio:true})}catch{throw Error(uiCopy('沒有麥克風權限，可到系統設定允許，或改用「從檔案選取」','Microphone access was denied; allow it in Settings or pick a file'))}
 const recorder=new MediaRecorder(stream),chunks=[],started=Date.now(),btn=sheet.querySelector('[data-action=voiceRecStart]'),timer=sheet.querySelector('[data-voice-timer]');
 recorder.ondataavailable=e=>e.data?.size&&chunks.push(e.data);
 recorder.onstop=async()=>{meta.voiceRec=null;if(!sheet.isConnected)return;btn.dataset.action='voiceRecStart';btn.textContent='🎙 '+uiCopy('重新錄音','Record again');
  try{await voiceUseBlob(new Blob(chunks,{type:recorder.mimeType||'audio/webm'}))}catch(e){toast(e.message,'error')}};
 meta.voiceRec={recorder,stream,timer:setInterval(()=>{if(timer)timer.textContent=uiCopy('錄音中 ','Recording ')+Math.min(VOICE_MAX,(Date.now()-started)/1000).toFixed(1)+' / 10'+uiCopy(' 秒',' s')},100),limit:setTimeout(voiceStop,VOICE_MAX*1000)};
 recorder.start();btn.dataset.action='voiceRecStop';btn.textContent='■ '+uiCopy('停止','Stop');
}
async function voicePreview(){
 const sheet=document.querySelector('.modal [data-voice-editor]'),b=sheet?._buffer;if(!b)throw Error(uiCopy('請先錄音或選取檔案','Record or pick a file first'));
 const f=sheet.querySelector('form'),s=Number(f.elements.start.value),e=Number(f.elements.end.value),ctx=voiceCtx();await ctx.resume?.();
 const src=ctx.createBufferSource();src.buffer=b;src.connect(ctx.destination);src.start(0,s,e-s);
}
async function voiceSaveForm(form){
 const sheet=form.closest('[data-voice-editor]'),b=sheet?._buffer,p=currentPet();if(!b)throw Error(uiCopy('請先錄音或選取檔案','Record or pick a file first'));if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 const s=Number(form.elements.start.value),e=Number(form.elements.end.value),name=String(form.elements.voice_name.value||'').trim(),id=form.elements.clip_id.value;
 if(!(e-s>=VOICE_MIN-1e-6)||e-s>VOICE_MAX+1e-6)throw Error(uiCopy('剪輯長度需在 0.5 到 10 秒之間','The trimmed clip must be 0.5–10 seconds'));
 if(!name||name.length>20)throw Error(uiCopy('請填寫 20 字內的名稱','Enter a name of up to 20 characters'));
 const list=await voiceList(),old=id?list.find(c=>c.id===id):null;if(id&&!old)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));
 if(!old&&list.length>=voiceLimit())throw Error(uiCopy('免費方案只能保存 '+voiceLimit()+' 段錄音，請先刪除或剪輯現有錄音','The free plan keeps '+voiceLimit()+' clip; delete or trim the existing one first'));
 const now=new Date().toISOString(),clip={id:old?.id||uuid(),scope:b11Scope(),pet_id:old?.pet_id||p.id,name,duration:Math.round((e-s)*10)/10,bytes:new Uint8Array(await voiceWav(b,s,e).arrayBuffer()),mime:'audio/wav',created_at:old?.created_at||now,updated_at:now};
 await voiceTx('readwrite',st=>voiceReq(st.put(clip)));voiceMark();
 const pr=voicePrefs();if(!pr.launch_id)b11Write(voicePrefsKey(),{...pr,launch_id:clip.id});
 await voiceManage();toast(uiCopy('錄音已儲存（'+clip.duration.toFixed(1)+' 秒）','Clip saved ('+clip.duration.toFixed(1)+' s)'),'success');
}
/* Clips are stored as bytes, like album photos (imageForStorage): WebKit refuses Blob values in IndexedDB in some sessions. */
function voiceClipBlob(c){return c?.blob instanceof Blob?c.blob:new Blob([c?.bytes||new Uint8Array()],{type:c?.mime||'audio/wav'})}
async function voiceGet(id){const c=await voiceTx('readonly',st=>voiceReq(st.get(String(id))));return c&&c.scope===b11Scope()?c:null}
function voicePlayBlob(blob){if(meta.voiceAudio){meta.voiceAudio.pause();URL.revokeObjectURL(meta.voiceAudio.src)}const a=new Audio(URL.createObjectURL(blob));meta.voiceAudio=a;a.addEventListener('ended',()=>URL.revokeObjectURL(a.src),{once:true});return a.play().then(()=>a)}
async function voicePlay(id){const c=await voiceGet(id);if(!c)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));await voicePlayBlob(voiceClipBlob(c))}
async function voiceEdit(id){const c=await voiceGet(id);if(!c)throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));voiceEditor(c);await voiceUseBlob(voiceClipBlob(c))}
async function voiceDelete(id){
 const btn=document.querySelector('.modal [data-action=voiceDelete][data-id="'+CSS.escape(String(id))+'"]');if(!btn)return;
 if(!btn.dataset.confirm){btn.dataset.confirm='1';btn.textContent=uiCopy('再按一次確認刪除','Tap again to delete');return}
 await voiceTx('readwrite',st=>voiceReq(st.delete(String(id))));const pr=voicePrefs();if(pr.launch_id===id)b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false});
 await voiceManage();toast(uiCopy('已刪除錄音','Clip deleted'),'success');
}
async function voiceLaunch(id){if(!await voiceGet(id))throw Error(uiCopy('這段錄音已不存在','This clip no longer exists'));b11Write(voicePrefsKey(),{...voicePrefs(),launch_id:String(id)});await voiceManage()}
async function voiceSplash(){
 const pr=voicePrefs();if(!pr.play_on_open||!pr.launch_id||meta.modal)return;let c=null;try{c=await voiceGet(pr.launch_id)}catch{}if(!c)return;
 const p=meta.state.pets.find(x=>x.id===c.pet_id)||currentPet(),title=uiCopy('🐾 '+(p?.name||'')+' 的聲音','🐾 '+(p?.name||'')+'\'s voice');
 modal(title,'<div data-voice-splash><p class="voice-splash-face">'+(p?petFace(p):'🐾')+'</p><p data-voice-splash-state>'+esc(uiCopy('點一下播放，聽完就進首頁','Tap to play, then continue to Home'))+'</p><button type="button" class="button wide" data-action="voiceSplashPlay">▶ '+esc(uiCopy('聽聽牠的聲音','Play'))+'</button><button type="button" class="button secondary wide" data-action="close">'+esc(uiCopy('直接進入','Skip'))+'</button></div>');
 const sheet=document.querySelector('.modal');sheet._voiceBlob=voiceClipBlob(c);
 try{const a=await voicePlayBlob(voiceClipBlob(c));voiceSplashPlaying(sheet,a)}catch{/* iPhone needs a tap first: the button stays. */}
 await new Promise(resolve=>{const t=setInterval(()=>{if(meta.modal!==title){clearInterval(t);resolve()}},250)});
}
function voiceSplashPlaying(sheet,a){const s=sheet.querySelector('[data-voice-splash-state]');if(s)s.textContent=uiCopy('正在播放…','Playing…');a.addEventListener('ended',()=>{if(sheet.isConnected&&document.querySelector('.modal')===sheet)close()},{once:true})}
async function voiceSplashPlay(){const sheet=document.querySelector('.modal');if(!sheet?._voiceBlob)return;voiceSplashPlaying(sheet,await voicePlayBlob(sheet._voiceBlob))}

/* Wiring for batch 11. */
document.addEventListener('input',event=>{const t=event.target,f=t?.form;if(f?.dataset.form==='voiceSave'&&['start','end'].includes(t.name))voiceTrimSync(f,t.name)});
document.addEventListener('change',async event=>{const t=event.target;
 if(t?.matches?.('[data-voice-file]')){const file=t.files?.[0];if(!file)return;try{if(file.size>8*1024*1024)throw Error(uiCopy('檔案太大（上限 8 MB）','File too large (8 MB max)'));await voiceUseBlob(file)}catch(e){toast(e.message||String(e),'error')}}
 if(t?.matches?.('[data-voice-open]')){try{b11Write(voicePrefsKey(),{...voicePrefs(),play_on_open:t.checked});toast(t.checked?uiCopy('打開 App 時會先播放開場聲音','The opening sound will play when the app opens'):uiCopy('已關閉開場聲音','Opening sound turned off'),'success')}catch(e){t.checked=!t.checked;toast(e.message,'error')}}
});
const b11BaseAction=handleAction,b11BaseSubmit=handleSubmit;
const B11_ACTIONS={goalDiary:goalDiary,homeLayout:homeLayoutSheet,homeOrderMove:homeOrderMove,homeOrderReset:()=>{const l=homeLayout();b11Write(homeLayoutKey(),{...l,order:HOME_BLOCKS.map(b=>b[0])});render();homeLayoutSheet()},launchStart:launchStart,
 voiceManage:voiceManage,voiceRecord:()=>voiceEditor(),voiceRecStart:voiceRecStart,voiceRecStop:voiceStop,voicePreview:voicePreview,voicePlay:voicePlay,voiceEdit:voiceEdit,voiceDelete:voiceDelete,voiceLaunch:voiceLaunch,voiceSplashPlay:voiceSplashPlay};
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(B11_ACTIONS,action))return B11_ACTIONS[action](id);
 if(action==='close'||action==='backdrop')voiceStop();
 const r=await b11BaseAction(action,id,...rest);
 if(['vetSummary','vetSummaryFilter'].includes(action))try{tidyApply('vet',$('vet-from')?.value||'',$('vet-to')?.value||'')}catch(e){insightReport(e)}
 if(action==='careHandoff')try{tidyApply('handoff')}catch(e){insightReport(e)}
 return r;
};
handleSubmit=async function(form,submitter){
 const type=form.dataset.form;
 if(type==='voiceSave')return voiceSaveForm(form);
 if(type==='homeLaunch'){const l=homeLayout(),launch=Object.fromEntries(['walk','play','meds','routines'].map(k=>[k,form.elements[k].checked]));b11Write(homeLayoutKey(),{...l,launch});close();toast(Object.values(launch).some(Boolean)?uiCopy('已儲存，下次打開 App 時會先問你','Saved; you will be asked next time you open the app'):uiCopy('已關閉開啟提示','Open-app prompt turned off'),'success');return}
 const before=['fund','fundEdit','goal','petGroupFund'].includes(type)?goalSnapshot():null;
 const r=await b11BaseSubmit(form,submitter);
 if(before)try{goalCheck(before)}catch(e){insightReport(e)}
 return r;
};
const b11InsightPanel=insightFundPanel;insightFundPanel=function(){return b11InsightPanel().replace(/<\/div>$/,goalHistoryLine()+'</div>')};
const b11HomeButton=insightHomeButton;insightHomeButton=function(){return '<div class="insight-actions home-tools" data-insight-panel="home">'+b11HomeButton().replace(' data-insight-panel="home"','')+'<button type="button" class="button outline" data-action="homeLayout">⇅ '+esc(uiCopy('首頁排序與開啟提示','Home order & prompt'))+'</button><button type="button" class="button outline" data-action="voiceManage">🎙 '+esc(uiCopy('毛孩的聲音','Pet voice'))+'</button></div>'};
function b11Styles(){if(document.getElementById('b11-styles'))return;const s=document.createElement('style');s.id='b11-styles';
 s.textContent='.goal-big{font-size:1.25rem;font-weight:800}.goal-history{margin-top:8px}.glance{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}.glance-nw{white-space:nowrap}.glance-cell{border:1px solid #d9e2dc;border-radius:12px;padding:8px 10px;display:grid;gap:2px}.glance-cell span{font-size:.8rem;opacity:.75}.glance-cell strong{font-size:.95rem;word-break:break-all}'+
 '.home-order{list-style:none;padding:0;margin:8px 0;display:grid;gap:6px}.home-order li{display:flex;justify-content:space-between;align-items:center;border:1px solid #d9e2dc;border-radius:12px;padding:6px 10px}.home-order-btns{display:flex;gap:6px}.home-order-btns .mini-button{min-width:44px;min-height:40px}'+
 '.check-row{display:flex;gap:8px;align-items:center;min-height:44px}.launch-tasks{padding-left:1.1em}.voice-row .voice-btns{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}.voice-row .mini-button{min-height:40px;min-width:44px}.voice-splash-face{font-size:3rem;text-align:center;margin:8px 0}.home-tools{margin-top:12px}';document.head.append(s)}
/* Startup: optional pet voice first, then the optional open-app prompt. Both are off until the owner turns them on. */
async function b11Startup(){try{await b11Opening()}finally{meta.openingDone=true}}
async function b11Opening(){
 b11Styles();try{await voiceMarkerSync()}catch{}const t0=Date.now();
 while(Date.now()-t0<8000&&!(currentPet()&&(meta.mode!=='cloud'||meta.cloudStatus==='ready')))await new Promise(r=>setTimeout(r,250));
 /* The first screen was drawn before this block wrapped home(); redraw once so a custom order shows. */
 if(meta.tab==='home'&&!meta.modal&&homeLayout().order.join()!==HOME_BLOCKS.map(b=>b[0]).join())try{render()}catch{}
 if(!currentPet()||isMemorialPet(currentPet())&&!voicePrefs().play_on_open)return;
 try{await voiceSplash()}catch(e){insightReport(e)}
 try{launchPrompt()}catch(e){insightReport(e)}
}
b11Startup();
/* ── Claude batch 12 (2026-11-05): fixes from the site-wide button/field audit ──
   ① 44 px tap targets for the batch 10/11 chips, links and arrows.
   ② Full-width digits (０-９．) typed on a Chinese keyboard are converted before validation; "4,5" in a decimal
      field and "1,000" in a whole-number field are read as 4.5 and 1000.
   ③ Clear amount messages: negative, more than 9 digits, or zero (instead of "no scientific notation").
   ④ Medication and routine dates more than 5 years ahead are refused as a likely year typo.
   ⑤ Deleting a pet also removes its voice clips and its device-only insight/goal settings, and the opening sound
      never plays a clip whose pet no longer exists (it used to play under another pet's name). */
function b12Styles(){if(document.getElementById('b12-styles'))return;const s=document.createElement('style');s.id='b12-styles';
 /* doubled class: these must win over insight-styles/b11-styles, which may be inserted after this sheet */
 s.textContent='.insight-chip.insight-chip{min-height:44px}.insight-fill-last.insight-fill-last{min-height:44px;display:inline-flex;align-items:center}.home-order-btns.home-order-btns .mini-button,.voice-row.voice-row .mini-button{min-height:44px}';
 document.head.appendChild(s)}
function b12Digits(v){return String(v).replace(/[０-９]/g,c=>String.fromCharCode(c.charCodeAt(0)-0xFEE0)).replace(/[．。]/g,'.').replace(/[，]/g,',').replace(/[－−]/g,'-').trim()}
function b12Normalize(form){
 for(const el of form.querySelectorAll('input')){if(el.disabled||el.type==='number'||el.type==='hidden')continue;
  const mode=el.inputMode||el.getAttribute('inputmode')||'';if(!['numeric','decimal'].includes(mode)&&el.type!=='tel')continue;
  let v=b12Digits(el.value);
  if(mode==='decimal'&&/^\d+,\d{1,2}$/.test(v))v=v.replace(',','.');
  if(mode==='numeric'&&/^\d{1,3}(,\d{3})+$/.test(v))v=v.replace(/,/g,'');
  if(v!==el.value)el.value=v}
}
function b12Amount(form,type){
 const el=type==='goal'?form.elements.goal:form.elements.amount;if(!el||el.disabled)return;
 const v=String(fundAmountMagnitude(el.value,form.elements.kind?.value)||'').trim();if(!v)return;
 if(/^-/.test(v))throw Error(uiCopy('金額不能是負數；支出請改用「基金支出」','The amount cannot be negative; record spending as an expense'));
 if(/^\d+$/.test(v)&&v.replace(/^0+/,'').length>9)throw Error(uiCopy('金額最多 999,999,999 元','The amount can be at most 999,999,999'));
 if(type!=='goal'&&/^0+(\.0*)?$/.test(v))throw Error(uiCopy('金額需大於 0','The amount must be more than 0'));
}
function b12FarDates(form){
 const limit=addDays(localDate(),5*365);
 for(const el of form.querySelectorAll('input[type=date]'))if(!el.disabled&&el.value&&el.value>limit)throw Error(uiCopy('日期在 5 年以後（'+el.value+'），請確認年份','The date '+el.value+' is more than 5 years away; check the year'));
}
/* Only touch the voice store when this device has saved a clip; never open IndexedDB on an opaque (file/about:blank) page. */
function b12VoiceUsed(){if(location.origin==='null')return false;try{return !!localStorage.getItem('pawdays-voice-present')}catch{return false}}
function b12PetsLoaded(){return meta.state.pets.length>0&&(meta.mode!=='cloud'||meta.cloudStatus==='ready')}
function b12PurgePetPrefs(){
 try{const ids=new Set(meta.state.pets.map(p=>p.id)),drop=[];
  for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!/^pawdays-(insights|fund-goals):/.test(k||''))continue;
   try{const [mode,user,pet]=JSON.parse(k.slice(k.indexOf(':')+1));if(mode===meta.mode&&user===(meta.user?.id||'guest')&&pet&&!ids.has(pet))drop.push(k)}catch{}}
  drop.forEach(k=>localStorage.removeItem(k))}catch{}
}
const b12VoiceList=voiceList;
voiceList=async function(){
 const all=await b12VoiceList();if(!b12PetsLoaded())return all;
 const ids=new Set(meta.state.pets.map(p=>p.id)),orphans=all.filter(c=>c.pet_id&&!ids.has(c.pet_id));if(!orphans.length)return all;
 await voiceTx('readwrite',st=>Promise.all(orphans.map(c=>voiceReq(st.delete(String(c.id))))));
 const pr=voicePrefs();if(orphans.some(c=>c.id===pr.launch_id))b11Write(voicePrefsKey(),{...pr,launch_id:'',play_on_open:false});
 return all.filter(c=>!orphans.includes(c));
};
const b12Splash=voiceSplash;
voiceSplash=async function(){try{if(voicePrefs().launch_id&&b12VoiceUsed())await voiceList()}catch(e){insightReport(e)}return b12Splash()};
/* The submit listener runs validateNumericFields before handleSubmit, so conversion and amount messages go there first. */
const b12BaseNumeric=validateNumericFields;
validateNumericFields=function(form,...rest){const type=form?.dataset?.form;if(form)b12Normalize(form);if(['fund','fundEdit','goal'].includes(type))b12Amount(form,type);return b12BaseNumeric(form,...rest)};
const b12BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 const type=form?.dataset?.form;
 if(form)b12Normalize(form);
 if(['fund','fundEdit','goal'].includes(type))b12Amount(form,type);
 if(['medication','medicationEdit','routine'].includes(type))b12FarDates(form);
 const r=await b12BaseSubmit(form,submitter);
 if(type==='petDelete'&&b12PetsLoaded()){b12PurgePetPrefs();if(b12VoiceUsed())try{await voiceList()}catch(e){insightReport(e)}}
 return r;
};
b12Styles();
/* ---- Batch 13: money colours — negative/expense red, positive/deposit green. Signs (+ − -) stay as the non-colour cue. ---- */
function b13Styles(){if(document.getElementById('b13-styles'))return;const s=document.createElement('style');s.id='b13-styles';
 s.textContent=':root{--money-pos:#1d7a3a;--money-neg:#c0392b}[data-theme=dark]{--money-pos:#8fe0a6;--money-neg:#ff9e94}'+
 '[data-theme=dark][data-surface=soft]{--money-neg:#ffc0b9}'+
 '.fund-amount.deposit.deposit,.money-pos.money-pos{color:var(--money-pos)}.fund-amount.expense.expense,.money-neg.money-neg{color:var(--money-neg)}';
 document.head.appendChild(s)}
function b13Sign(text){const t=String(text||'').replace(/\s+/g,' ').trim();
 if(/^(存入 ?|\+ ?|Deposit(ed)? )NT\$/i.test(t))return 1;
 if(/^(支出 ?|− ?|- ?|Expense )NT\$/i.test(t))return -1;
 const m=t.match(/^(-?)NT\$(-?)([\d,.]+)/);if(!m)return 0;if(m[1]||m[2])return Number(m[3].replace(/,/g,''))>0?-1:0;return Number(m[3].replace(/,/g,''))>0?1:0}
function b13Mark(el,sign){if(!el)return;el.classList.toggle('money-pos',sign>0);el.classList.toggle('money-neg',sign<0)}
function b13Paint(root){
 if(!root||!root.querySelectorAll)return;
 root.querySelectorAll('.figure').forEach(el=>{if(/NT\$/.test(el.textContent))b13Mark(el,b13Sign(el.textContent))});
 root.querySelectorAll('.fund-month-total,[data-insight-total]').forEach(el=>b13Mark(el,b13Sign(el.textContent)?-1:0));
 root.querySelectorAll('.fund-diff').forEach(el=>{const t=el.textContent;b13Mark(el,/比上月多|more than last/i.test(t)&&!/多 NT\$0$/.test(t)?-1:/比上月少|less than last/i.test(t)?1:0)});
 root.querySelectorAll('.fund-period-summary .entry').forEach(e=>{const label=e.querySelector('.entry-text')?.textContent||'',v=e.lastElementChild;if(!v||v===e.querySelector('.entry-text'))return;const n=b13Sign(v.textContent);b13Mark(v,!n?0:/存入|deposit/i.test(label)?1:/支出|expense/i.test(label)?-1:n)});
 root.querySelectorAll('[data-insight-budget] .caption').forEach(el=>b13Mark(el,el.closest('[data-insight-budget]').dataset.over?-1:1));
 root.querySelectorAll('.modal').forEach(m=>{if(!m.querySelector('form[data-form=fundPeriod]'))return;m.querySelectorAll('.entry').forEach(e=>{const k=e.querySelector('.entry-emoji')?.textContent.trim(),sm=e.querySelector('.entry-text small');if(sm&&/NT\$/.test(sm.textContent))b13Mark(sm,k==='＋'?1:k==='−'?-1:0)})});
 root.querySelectorAll('.entry-end,.entry-end span,.entry-end strong,.entry-end small,.entry-end b').forEach(el=>{if(el.classList.contains('fund-amount'))return;const first=[...el.childNodes].find(n=>n.nodeType===3&&n.textContent.trim()||n.nodeType===1);if(!first||first.nodeType!==3)return;const n=b13Sign(first.textContent);if(n)b13Mark(el,n)});
}
let b13Queued=false,b13Watching=false;
function b13Schedule(){if(b13Queued)return;b13Queued=true;Promise.resolve().then(()=>{b13Queued=false;try{b13Paint(document.body)}catch(e){insightReport(e)}})}
function b13Start(){try{b13Styles();b13Paint(document.body);if(typeof MutationObserver==='function'&&document.body&&!b13Watching){b13Watching=true;new MutationObserver(b13Schedule).observe(document.body,{childList:true,subtree:true})}}catch(e){insightReport(e)}}
/* ---- Batch 14 (PD-18-05 phase 1): system dictation. The app asks for no microphone permission and sends no audio anywhere;
   it only tells people the keyboard's own dictation works in note fields, the text stays editable, and typing always works. ---- */
function b14Dictation(root){
 if(!root||!root.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(f=>{
  const ta=[...f.querySelectorAll('textarea')].find(t=>!t.disabled&&!t.readOnly&&t.type!=='hidden');
  if(!ta||f.querySelector('[data-dictation-hint]'))return;
  const p=document.createElement('p');p.className='caption dictation-hint';p.dataset.dictationHint='1';
  p.textContent=uiCopy('🎤 可用鍵盤上的麥克風聽寫；聽寫後可直接修改文字，不開麥克風也能打字。','🎤 You can use your keyboard\'s dictation mic; edit the text afterwards, or just type.');
  const after=ta.nextElementSibling?.matches?.('[data-insight-count]')?ta.nextElementSibling:ta;after.insertAdjacentElement('afterend',p)})
}
const b14BasePaint=b13Paint;
b13Paint=function(root){b14BasePaint(root);try{b14Dictation(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 15 (2026-11-06) =======================
   Owner: ① warn before an expense takes the fund balance below zero (press save again to keep it);
   ② quick buttons on every number field — money ±100/300/500/800/1000 plus the owner's own quick amounts,
   and unit-appropriate values for weight, minutes, counts and days. Chips are role=button spans (see insightChip). */
const B15_MONEY={fund:'amount',fundEdit:'amount',goal:'goal',fundPoolGoal:'goal',petGroupFund:'amount',insightBudget:'budget'};
const B15_SETS={minutes:[10,15,20,30,45,60],event_count:[1,2,3,5,10],repeat_interval:[2,3,7,14,30],cycle_days:[2,3,7,14,30],repeat_times:[1,2,3,4],cycle_times:[1,2,3,4],keep_days:[30,90,180,365,1095,3650]};
const B15_STEPS={weight_kg:[0.1,0.5,1]};
const B15_SKIP=new Set(['weekly_goal','voice_start_exact','voice_end_exact','custom_min','custom_max','microchip_no','otp_code','quick_amounts']);
function b15QuickKey(){return 'pawdays-quick-amounts:'+JSON.stringify([meta.mode,meta.user?.id||null])}
function b15Custom(){try{const v=JSON.parse(localStorage.getItem(b15QuickKey())||'[]');return Array.isArray(v)?v.filter(n=>Number.isInteger(n)&&n>0&&n<=999999).slice(0,5):[]}catch{return []}}
function b15ParseList(text){const out=[];for(const part of b12Digits(text).split(/[,，、\s]+/)){if(!part)continue;if(!/^\d{1,6}$/.test(part)||Number(part)<1)throw Error(uiCopy('每筆快捷金額請填 1 到 999999 的整數','Enter a whole number from 1 to 999999 for each amount'));const n=Number(part);if(!out.includes(n))out.push(n)}if(out.length>5)throw Error(uiCopy('最多 5 個快捷金額','Up to 5 quick amounts'));return out}
function b15SaveCustom(list){
 try{if(list.length)localStorage.setItem(b15QuickKey(),JSON.stringify(list));else localStorage.removeItem(b15QuickKey())}
 catch{throw Error(uiCopy('這台裝置無法儲存快捷金額','Could not save quick amounts on this device'))}
}
function b15QuickHelp(){
 return uiCopy('最多 5 個金額。可用逗號或空白分開，例如 330, 550 1200。千位數直接寫 1200。留空儲存可清除。',
  'Add up to 5 amounts. Separate them with commas or spaces, e.g. 330, 550 1200. Write 1200 without a thousands separator. Save an empty field to clear.');
}
function b15QuickField(detached=false){
 return field(uiCopy('快捷金額','Quick amounts'),'quick_amounts','text','maxlength="60" inputmode="text" enterkeyhint="done" autocomplete="off" spellcheck="false" aria-describedby="quick-amounts-help" placeholder="330, 550 1200" value="'+esc(b15Custom().join(', '))+'"'+(detached?' form="pawdays-quick-amounts-detached"':''));
}
function b15QuickNotice(list){
 return list.length?uiCopy('已儲存快捷金額','Quick amounts saved'):uiCopy('已清除自訂快捷金額','Custom quick amounts cleared');
}
function b15QuickEditor(form,box){
 const existing=form.querySelector('[data-quick-editor]');
 if(existing){existing.querySelector('input').focus();return}
 const editor=document.createElement('div'),scope=b15QuickKey(),fundScope=fundEntryScope(),source=box.dataset.quickFor;
 editor.dataset.quickEditor='';
 editor.innerHTML='<p id="quick-amounts-help" class="caption">'+esc(b15QuickHelp())+'</p>'+b15QuickField(true)+
  '<div class="fw-actions"><button type="button" class="button outline" data-quick-cancel>'+esc(uiCopy('取消','Cancel'))+'</button>'+
  '<button type="button" class="button" data-quick-save>'+esc(uiCopy('儲存快捷金額','Save quick amounts'))+'</button></div>';
 box.after(editor);
 const input=editor.querySelector('input');
 const finish=()=>{
  editor.remove();
  form.querySelector('[data-quick-for="'+source+'"] [data-quick-custom]')?.focus({preventScroll:true});
 };
 const save=()=>{
  if(!editor.isConnected||scope!==b15QuickKey()||fundScope!==fundEntryScope())return;
  try{
   const list=b15ParseList(input.value);
   b15SaveCustom(list);
   const current=form.querySelector('[data-quick-for="'+source+'"]');
   if(current)current.replaceWith(b15MoneyBox(form.elements[source]));
   finish();toast(b15QuickNotice(list),'success');
  }catch(err){input.setCustomValidity(err.message);input.reportValidity();toast(err.message,'error')}
 };
 editor.querySelector('[data-quick-save]').addEventListener('click',save);
 editor.querySelector('[data-quick-cancel]').addEventListener('click',finish);
 input.addEventListener('input',()=>input.setCustomValidity(''));
 input.addEventListener('keydown',event=>{
  if(event.isComposing||!['Escape','Enter'].includes(event.key))return;
  event.preventDefault();event.stopPropagation();
  if(event.key==='Escape')finish();else save();
 });
 input.focus();
}
function b15Num(n){return Number(n).toLocaleString('zh-TW',{maximumFractionDigits:2})}
function b15Box(input,rows){const box=document.createElement('div');box.className='insight-chips quick-chips';box.dataset.quickFor=input.name;for(const r of rows)box.append(r);return box}
function b15MoneyBox(input){
 const base=[100,300,500,800,1000],mine=b15Custom().filter(n=>!base.includes(n)),all=[...base,...mine],chips=[];
 const kind=input.hasAttribute('data-fund-amount')?input.form.elements.kind.value:'';
 const br=()=>{const e=document.createElement('span');e.className='quick-break';e.setAttribute('aria-hidden','true');return e};
 if(kind!=='expense')for(const n of all)chips.push(insightChip('+'+b15Num(n),uiCopy('金額加 '+moneySymbol()+b15Num(n),'Add '+moneySymbol()+b15Num(n)),'insightAmount',String(n)));
 if(!kind)chips.push(br());
 if(kind!=='deposit')for(const n of all)chips.push(insightChip('−'+b15Num(n),uiCopy('金額減 '+moneySymbol()+b15Num(n),'Subtract '+moneySymbol()+b15Num(n)),'insightAmount',String(-n)));
 chips.push(br());
 chips.push(insightChip(uiCopy('清除','Clear'),uiCopy('清除金額','Clear amount'),'insightAmount','0'));
 const c=insightChip(uiCopy('⚙️ 自訂','⚙️ Custom'),uiCopy('自訂快捷金額','Set your own quick amounts'),'quickCustom','1');chips.push(c);
 const box=b15Box(input,chips);box.dataset.insightAmounts='';
 if(kind)box.dataset.fundQuick=kind;
 return box}
function b15Within(input,n){const min=input.min!==''?Number(input.min):-Infinity,max=input.max!==''?Number(input.max):Infinity;return n>=min&&n<=max}
function b15Enhance(root){
 if(!root?.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(form=>{
  const money=B15_MONEY[form.dataset.form];
  for(const input of form.querySelectorAll('input')){
   if(input.disabled||input.readOnly||input.type==='hidden'||B15_SKIP.has(input.name)||input.dataset.noQuick!=null)continue;
   if(input.nextElementSibling?.matches?.('[data-quick-for]'))continue;
   const numeric=input.type==='number'||['numeric','decimal'].includes(input.inputMode);if(!numeric)continue;
   let box=null;
   if(money&&input.name===money)box=b15MoneyBox(input);
   else if(B15_SETS[input.name]||/^cnt_/.test(input.name)){const vals=(B15_SETS[input.name]||B15_SETS.event_count).filter(n=>b15Within(input,n));if(vals.length)box=b15Box(input,vals.map(n=>insightChip(String(n),uiCopy('設為 '+n,'Set to '+n),'quickSet',String(n))))}
   else if(B15_STEPS[input.name]){/* C100-021: no generic −1／+1 — the owner rule bans steppers whose purpose is unclear; only fields with real steps (weight) keep them */const steps=B15_STEPS[input.name],br=document.createElement('span');br.className='quick-break';br.setAttribute('aria-hidden','true');box=b15Box(input,[...steps.slice().reverse().map(n=>insightChip('−'+n,uiCopy('減 '+n,'Minus '+n),'quickStep',String(-n))),...(steps.length>1?[br]:[]),...steps.map(n=>insightChip('+'+n,uiCopy('加 '+n,'Plus '+n),'quickStep',String(n)))])}
   if(box)input.after(box);
  }
 })}
document.addEventListener('change',event=>{
 const field=event.target,form=field.form,amount=form?.elements.amount;
 if(!amount?.hasAttribute('data-fund-amount'))return;
 const kind=form.elements.kind;
 if(field===kind){
  amount.min=kind.value==='expense'?'-999999999':amount.step;
  const box=amount.nextElementSibling;
  if(box?.matches('[data-quick-for=amount]'))box.replaceWith(b15MoneyBox(amount));
 }
 // The native mobile keypad can enter unsigned digits; show the expense sign on commit.
 if((field===kind||field===amount)&&/^-?\d+(?:\.\d+)?$/.test(amount.value)&&Number(amount.value)!==0){
  if(kind.value==='expense'&&!amount.value.startsWith('-'))amount.value='-'+amount.value;
  else if(field===kind&&kind.value==='deposit')amount.value=amount.value.replace(/^-/,'');
 }
});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-quick-set],[data-quick-step],[data-quick-custom]');if(!t)return;
 const box=t.closest('[data-quick-for]'),form=t.closest('form'),input=form?.elements?.[box?.dataset.quickFor];if(!input)return;
 if(t.dataset.quickCustom!==undefined){b15QuickEditor(form,box);return}
 if(t.dataset.quickSet!==undefined)input.value=t.dataset.quickSet;
 else{const step=Number(t.dataset.quickStep),dec=(String(t.dataset.quickStep).split('.')[1]||'').length,cur=Number(b12Digits(input.value));
  const min=input.min!==''?Number(input.min):0,has=input.value!==''&&Number.isFinite(cur);
  let next=has?cur+step:(step>0?Math.max(step,min):min);
  next=Math.round(next*Math.pow(10,Math.max(dec,2)))/Math.pow(10,Math.max(dec,2));
  if(input.min!=='')next=Math.max(Number(input.min),next);if(input.max!=='')next=Math.min(Number(input.max),next);input.value=String(next)}
 input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
/* ① Overspend reminder (owner chose "remind", not "block"): saving is never stopped. When a save takes the fund balance
   from zero or above to below zero, the usual saved message gets a warning with the new balance and stays up longer.
   Only on crossing zero, so owners who log expenses without deposits are not warned on every entry. */
const B15_FUND_FORMS=new Set(['fund','fundEdit','petGroupFund']);
function b15OverspendNote(before){
 const after=moneyBalance();if(!(before>=0&&after<0))return;
 const nb=v=>formatMoney(v).replace('-','-⁠'),n=$('toast'),prev=n?.classList.contains('show')?String(n.textContent||'').trim():'';
 toast((prev?prev+' ':'')+uiCopy('⚠️ 支出已超過基金餘額，餘額變成 '+nb(after)+'。需要的話記得補存入。','⚠️ Spending is now more than the fund balance: '+nb(after)+'. Add a deposit if needed.'),'warning');
 clearTimeout(toast.t);toast.t=setTimeout(()=>n?.classList.remove('show'),7000);
}
function quickAmountsSheet(){
 return modal(uiCopy('自訂快捷金額','Custom quick amounts'),'<form data-form="quickAmounts" data-scope="'+esc(b15QuickKey())+'"><p id="quick-amounts-help" class="caption">'+esc(b15QuickHelp())+'</p>'+
  b15QuickField()+'<button type="submit" class="button wide">'+esc(uiCopy('儲存','Save'))+'</button></form>');
}
const B15_ACTIONS={quickAmounts:quickAmountsSheet};
const b15BaseAction=handleAction,b15BaseSubmit=handleSubmit;
handleAction=async function(action,id,...rest){if(Object.hasOwn(B15_ACTIONS,action))return B15_ACTIONS[action](id);return b15BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter){
 if(form.dataset.form==='quickAmounts'){
  if(form.dataset.scope!==b15QuickKey())throw Error(uiCopy('帳號已切換，請重新開啟','The account changed. Reopen quick amounts.'));
  const list=b15ParseList(form.elements.quick_amounts.value);
  b15SaveCustom(list);close();render();toast(b15QuickNotice(list),'success');return;
 }
 const before=B15_FUND_FORMS.has(form.dataset.form)&&currentPet()?fundSavings().balance:null,scope=fundEntryScope();
 const r=await b15BaseSubmit(form,submitter);
 if(before!==null&&scope===fundEntryScope())try{b15OverspendNote(before)}catch(e){insightReport(e)}
 return r;
};
const b15InsightPanel=insightFundPanel;insightFundPanel=function(){return b15InsightPanel().replace(/<\/div>$/,'<button type="button" class="button outline wide" data-action="quickAmounts">⚡ '+esc(uiCopy('自訂快捷金額','Your quick amounts'))+'</button></div>')};
function b15Styles(){if(document.getElementById('b15-styles'))return;const s=document.createElement('style');s.id='b15-styles';s.textContent='.quick-chips .quick-break{flex-basis:100%;height:0}.quick-chips.quick-chips [data-insight-amount]:not([data-insight-amount="0"]){color:var(--money-pos)}.quick-chips.quick-chips.quick-chips [data-insight-amount^="-"]{color:var(--money-neg)}.quick-chips.quick-chips{gap:5px}.quick-chips.quick-chips .insight-chip{padding-left:8px;padding-right:8px;min-width:44px}.quick-chips[data-fund-quick] .insight-chip{flex:1 0 auto}';document.head.appendChild(s)}
b15Styles();
const b15BasePaint=b13Paint;
b13Paint=function(root){b15BasePaint(root);try{b15Enhance(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 16 (2026-11-06) =======================
   Text fields: "recently used" chips (clinic, medicine name, dose, food type/brand, breed, unit, fund note).
   Values come only from records already loaded in this account/mode — nothing new is stored. */
const B16_COLS={clinic_name:['clinic_name'],dose:['dose'],food_type:['food_type','food'],food_brand:['food_brand','brand'],breed:['breed'],custom_unit:['custom_unit','unit']};
const B16_NAME_FORMS=new Set(['medication','medicationEdit']);
function b16Stamp(r){return String(r?.updated_at||r?.created_at||r?.occurred_on||'')}
function b16Values(field,form){
 const out=[],seen=new Set(),rows=[];
 if(field==='name'&&B16_NAME_FORMS.has(form.dataset.form))for(const r of meta.state.medications||[])rows.push([b16Stamp(r),r.name]);
 else if(field==='note'&&(form.dataset.form==='fund'||form.dataset.form==='fundEdit')){const kind=form.elements.kind?.value;if(form.dataset.form==='fund'&&kind==='expense')return out;for(const r of fundInsightTransactions(kind))rows.push([b16Stamp(r),fundParts(r).note])}
 else if(B16_COLS[field])for(const [k,list] of Object.entries(meta.state||{})){if(!Array.isArray(list)||k==='pets'&&field!=='breed')continue;for(const r of list)for(const c of B16_COLS[field])if(r&&typeof r[c]==='string')rows.push([b16Stamp(r),r[c]])}
 else return out;
 rows.sort((a,b)=>b[0].localeCompare(a[0]));
 for(const [,v] of rows){const t=String(v||'').trim();if(!t||t.length>40||seen.has(t))continue;seen.add(t);out.push(t);if(out.length>=4)break}
 return out}
function b16Enhance(root){
 if(!root?.querySelectorAll)return;
 root.querySelectorAll('.modal form').forEach(form=>{
  for(const input of form.querySelectorAll('input[type=text],input:not([type])')){
   if(input.disabled||input.readOnly||input.nextElementSibling?.matches?.('[data-recent-for]'))continue;
   const vals=b16Values(input.name,form).filter(v=>v!==input.value.trim());if(!vals.length)continue;
   const box=document.createElement('div');box.className='insight-chips recent-chips';box.dataset.recentFor=input.name;
   const cap=document.createElement('small');cap.className='recent-label';cap.textContent=uiCopy('最近：','Recent:');box.append(cap);
   for(const v of vals)box.append(insightChip(v,uiCopy('填入 '+v,'Fill in '+v),'recentValue',v));
   input.after(box);
  }
 })}
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-recent-value]');if(!t)return;
 const form=t.closest('form'),input=form?.elements?.[t.closest('[data-recent-for]')?.dataset.recentFor];if(!input||input.length&&!input.tagName)return;
 input.value=t.dataset.recentValue;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
function b16Styles(){if(document.getElementById('b16-styles'))return;const s=document.createElement('style');s.id='b16-styles';s.textContent='.recent-chips.recent-chips{align-items:center;gap:5px}.recent-chips .recent-label{opacity:.7;font-size:.8rem}.recent-chips.recent-chips .insight-chip{max-width:12em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:inline-block;line-height:44px;padding-top:0;padding-bottom:0}';document.head.appendChild(s)}
b16Styles();
const b16BasePaint=b13Paint;
b13Paint=function(root){b16BasePaint(root);try{b16Enhance(root)}catch(e){insightReport(e)}};
/* ======================= Claude batch 17 (2026-11-06) =======================
   ① Overspend reminder becomes its own small popup: "✕ 關閉" closes it, otherwise it closes itself after 3 seconds.
   The normal "saved" toast is left alone. A "＋ 補存入" shortcut opens the deposit form. */
let b17NoticeTimer=0;
function b17CloseNotice(){clearTimeout(b17NoticeTimer);const n=document.getElementById('fund-notice');if(n)n.remove()}
function b17Notice(title,text,actions=[]){
 b17CloseNotice();const n=document.createElement('div');n.id='fund-notice';n.className='fund-notice';n.setAttribute('role','alert');n.dataset.fundNotice='1';
 const body=document.createElement('div');body.className='fund-notice-text';const st=document.createElement('strong');st.textContent=title;const p=document.createElement('span');p.textContent=text;body.append(st,p);
 const btns=document.createElement('div');btns.className='fund-notice-btns';
 for(const [label,fn,cls] of actions){const b=document.createElement('button');b.type='button';b.className='mini-button '+(cls||'');b.textContent=label;b.addEventListener('click',()=>{b17CloseNotice();fn?.()});btns.append(b)}
 const x=document.createElement('button');x.type='button';x.className='mini-button fund-notice-close';x.dataset.fundNoticeClose='1';x.textContent=uiCopy('✕ 關閉','✕ Close');x.setAttribute('aria-label',uiCopy('關閉提醒','Close reminder'));x.addEventListener('click',b17CloseNotice);btns.append(x);
 n.append(body,btns);document.body.append(n);b17NoticeTimer=setTimeout(b17CloseNotice,3000);return n}
b15OverspendNote=function(before){
 const after=fundSavings().balance;if(!(before>=0&&after<0))return;
 const nb=v=>formatMoney(v).replace('-','-⁠');
 b17Notice(uiCopy('已記下這筆支出','Expense saved'),uiCopy('基金目前餘額為 '+nb(after)+'，需要時可補存入。','The fund balance is now '+nb(after)+'. Add a deposit if needed.'),[[uiCopy('＋ 補存入','＋ Add deposit'),()=>handleAction('fundDeposit'),'fund-notice-deposit']]);
};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('fund-notice')&&!document.querySelector('.modal'))b17CloseNotice()});
function b17Styles(){if(document.getElementById('b17-styles'))return;const s=document.createElement('style');s.id='b17-styles';
 s.textContent='.fund-notice{position:fixed;z-index:96;left:50%;transform:translateX(-50%);bottom:calc(96px + env(safe-area-inset-bottom));width:min(92vw,420px);background:#fff4dc;color:#5b4413;border:1px solid #e0b85a;border-radius:16px;padding:12px 12px 10px 14px;box-shadow:0 12px 28px #10251f40;display:grid;gap:8px;font-size:14px;line-height:1.5}'+
 '#overlay:has(.modal-backdrop) ~ .fund-notice{display:none}'+
 '.fund-notice-text{display:grid;gap:2px}.fund-notice-btns{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}.fund-notice .mini-button{min-height:44px;min-width:44px;padding:0 14px;font-size:14px}.fund-notice .fund-notice-close{background:#fff;border:1px solid #e0b85a;color:#5b4413}'+
 '[data-theme=dark] .fund-notice{background:#4a3d1f;color:#ffe6a8;border-color:#a9883c}[data-theme=dark] .fund-notice .fund-notice-close{background:transparent;color:#ffe6a8;border-color:#a9883c}';
 document.head.appendChild(s)}
b17Styles();
/* ② Faster cloud loading: loadCloud reads the 8 core tables one after another (~0.5 s each from Taiwan to the
   Sydney project, 8–12 s for an empty account in tests). When the first table is requested, start all 8 reads at
   once and hand each result to loadCloud when it asks for it. Same queries, same order of use, same error per table;
   each prefetched result is used once and only within the same load (meta.cloudReadSeq). */
const b17BaseRead=readCloudTable;let b17Prefetch=null;
readCloudTable=function(client,table){
 if(table===CORE_TABLES[0]){const map=new Map();for(const t of CORE_TABLES){const pr=b17BaseRead(client,t);pr.catch(()=>{});map.set(t,pr)}b17Prefetch={client,seq:meta.cloudReadSeq,map}}
 const hit=b17Prefetch&&b17Prefetch.client===client&&b17Prefetch.seq===meta.cloudReadSeq?b17Prefetch.map.get(table):null;
 if(hit){b17Prefetch.map.delete(table);return hit}
 return b17BaseRead(client,table)};
/* Batch 17 part 3 (UX): put each tab's main job first. The insight panels moved below the balance/actions (fund),
   the timer (walk), the record buttons (health) and the pet card (home), so daily entry needs no scrolling. */
const B17_AFTER={fund:'[data-fund-summary]',walk:'.walk-circle',health:'.two-buttons',home:'.pet-overview'};
function b17Reorder(){
 const screen=$('screen'),panel=screen?.querySelector(':scope>[data-insight-panel]');if(!panel||panel.dataset.b17Moved)return;
 const sel=B17_AFTER[meta.tab];if(!sel)return;
 let anchor=null;for(const el of screen.querySelectorAll(':scope>'+sel)){if(meta.tab==='health'){if(el.compareDocumentPosition(panel)&Node.DOCUMENT_POSITION_PRECEDING)anchor=el}else{anchor=el;break}}
 if(meta.tab==='health'){let n=anchor?.nextElementSibling;while(n&&(n.matches('.two-buttons')||n.matches('button.wide'))){anchor=n;n=n.nextElementSibling}}
 if(meta.tab==='walk'||meta.tab==='fund')while(anchor?.nextElementSibling?.matches('button.wide'))anchor=anchor.nextElementSibling;
 if(anchor&&anchor!==panel){anchor.after(panel);panel.dataset.b17Moved='1'}
}
const b17BaseRender=render;
render=function(...args){const r=b17BaseRender.apply(this,args);try{b17Reorder()}catch(e){insightReport(e)}return r};
(function(){if(document.getElementById('b17-ux-styles'))return;const s=document.createElement('style');s.id='b17-ux-styles';
 /* Three medication times fit a 390px phone: the picker icon no longer squeezes the time ("08:00 P"). */
 s.textContent='.time-row.time-row .input{padding-left:6px;padding-right:4px;font-variant-numeric:tabular-nums}.time-row.time-row .input::-webkit-calendar-picker-indicator{margin-left:0;padding:0;width:14px}'+
  '.insight-panel.insight-panel[data-b17-moved],.home-tools.home-tools[data-b17-moved]{margin-top:12px;margin-bottom:4px}';
 document.head.append(s)})();
/* Batch 18 (PD-13-03): the primary caregiver sees invites that are still open (not used, not expired) and can cancel one,
   so a link sent to the wrong chat stops working. Uses the existing owner-only policy on pet_invites; no database change. */
let b18Seq=0;
function b18Days(iso){return Math.max(1,Math.ceil((Date.parse(iso)-Date.now())/864e5))}
function b18InviteList(petId,rows){
 if(!rows.length)return '<p class="smallprint" data-invite-none>'+esc(uiCopy('沒有尚未使用的邀請。','No open invites.'))+'</p>';
 return '<ul class="invite-list" data-invite-list>'+rows.map(r=>'<li data-invite-row="'+esc(r.id)+'"><span>'+esc(uiCopy('建立於 '+String(r.created_at).slice(0,10)+'・還有 '+b18Days(r.expires_at)+' 天有效','Created '+String(r.created_at).slice(0,10)+' · '+b18Days(r.expires_at)+' days left'))+'</span><button type="button" class="mini-button" data-action="familyInviteCancel" data-id="'+esc(r.id)+'" data-slot="'+esc(petId)+'">'+esc(uiCopy('取消邀請','Cancel invite'))+'</button></li>').join('')+'</ul>';
}
async function b18LoadInvites(petId){
 const sheet=document.querySelector('.modal'),p=meta.state.pets.find(x=>x.id===petId);
 if(!sheet||!p||isSharedPet(p)||meta.mode!=='cloud'||!meta.user||!meta.sharing?.available)return;
 const anchor=sheet.querySelector('[data-action=familyInvite]')||sheet.querySelector('.card-note');if(!anchor||sheet.querySelector('[data-invite-box]'))return;
 const box=document.createElement('section');box.className='invite-box';box.dataset.inviteBox=petId;
 box.innerHTML='<h3 class="settings-group">'+esc(uiCopy('尚未使用的邀請','Open invites'))+'</h3><p class="smallprint" data-invite-loading>'+esc(uiCopy('讀取中…','Loading…'))+'</p>';
 anchor.after(box);
 const user=meta.user.id,seq=++b18Seq;
 try{
  const c=await getClient();
  const {data,error}=await c.from('pet_invites').select('id,created_at,expires_at').eq('pet_id',petId).is('used_at',null).gt('expires_at',new Date().toISOString()).order('created_at',{ascending:false});
  if(seq!==b18Seq||meta.user?.id!==user||!box.isConnected)return;
  if(error)throw error;
  box.querySelector('[data-invite-loading]')?.remove();box.insertAdjacentHTML('beforeend',b18InviteList(petId,Array.isArray(data)?data:[]));
 }catch(e){const l=box.isConnected&&seq===b18Seq?box.querySelector('[data-invite-loading]'):null;if(l){l.textContent=uiCopy('暫時讀不到邀請清單，稍後再開一次。','Could not load invites; try again later.');l.removeAttribute('data-invite-loading');l.dataset.inviteError='1'}}
}
async function b18CancelInvite(id,petId,button){
 const ctx=sharingContext(),p=meta.state.pets.find(x=>x.id===petId);
 if(!id||!p||isSharedPet(p))throw Error(uiCopy('只有主照顧者可以取消邀請','Only the primary caregiver can cancel invites'));
 if(button&&button.dataset.confirm!=='1'){button.dataset.confirm='1';button.textContent=uiCopy('再按一次確認取消','Tap again to cancel');return}
 const c=await getClient();if(!sharingAlive(ctx))throw Error(uiCopy('帳號已切換，未取消邀請','Account changed; nothing canceled'));
 const {data,error}=await c.from('pet_invites').delete().eq('id',id).eq('pet_id',p.id).is('used_at',null).select('id');
 if(error)throw Error(uiCopy('取消失敗，請稍後再試','Could not cancel the invite'));
 if(!sharingAlive(ctx))return;
 const gone=Array.isArray(data)&&data.length>0;
 document.querySelector('.modal [data-invite-row="'+CSS.escape(id)+'"]')?.remove();
 const list=document.querySelector('.modal [data-invite-list]');if(list&&!list.children.length)list.outerHTML=b18InviteList(p.id,[]);
 if(gone){toast(uiCopy('已取消邀請，那個連結不能再用了','Invite canceled; that link no longer works'),'success');return}
 /* Nothing deleted: the link was used in the meantime (someone joined) or already expired. Show the current family. */
 toast(uiCopy('這個邀請剛好已被使用或過期，已重新整理家人名單','That invite was already used or expired; family list refreshed'),'warning');
 try{await refreshSharing();if(sharingAlive(ctx)&&document.querySelector('.modal'))familySheet(p.id)}catch(e){}
}
const b18BaseFamily=familySheet;
familySheet=function(petId,...rest){
 const r=b18BaseFamily.call(this,petId,...rest);
 try{const p=meta.state.pets.find(x=>x.id===petId)||currentPet();if(p)b18LoadInvites(p.id)}catch(e){insightReport(e)}
 return r};
const b18BaseAction=handleAction;
handleAction=async function(action,id,slot,...rest){
 if(action==='familyInviteCancel')return b18CancelInvite(id,slot,document.querySelector('.modal [data-action=familyInviteCancel][data-id="'+CSS.escape(id||'')+'"]'));
 return b18BaseAction.call(this,action,id,slot,...rest)};
(function(){if(document.getElementById('b18-styles'))return;const s=document.createElement('style');s.id='b18-styles';
 s.textContent='.invite-list.invite-list{list-style:none;padding:0;margin:6px 0 10px;display:grid;gap:8px}.invite-list.invite-list li{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}.invite-list.invite-list .mini-button{min-height:44px;min-width:44px}';
 document.head.append(s)})();
/* ===== Batch 19 (owner standing rule: 15+ features, fake-data checks, friendlier buttons/fields/colours, bug fixes). =====
   F1 next-visit date chips  F2 next-visit time chips  F3 activity start "just now / … ago"  F4 medication common times
   F5 medication course length  F6 routine next-due chips  F7 diary mood buttons  F8 health type buttons
   F9 weight vs last entry  F10 birthday countdown  F11 this month vs last month spending  F12 diary mood colours
   F13 health type colours  F14 remember last expense category  F15 back-to-top button  F16 call the clinic
   Bug fixes: B1 browser-only validation (silent / English) now shows a Chinese message in the form; B2 next visit earlier
   than the record date was accepted; B3 future diary / fund dates got a vague message. */
const B19_MOODS={'🥰':'happy','🌿':'calm','🎾':'playful','😴':'tired','💛':'other'};
const B19_KINDS={'就醫':'visit','體重':'weight','疫苗':'vaccine','檢查':'test','其他':'other',Visit:'visit',Weight:'weight',Vaccine:'vaccine',Test:'test',Other:'other'};
function b19Hm(d){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function b19Ymd(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function b19AddMonths(ymd,n){const [y,m,d]=ymd.split('-').map(Number),t=new Date(Date.UTC(y,m-1+n,1)),last=new Date(Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,0)).getUTCDate();t.setUTCDate(Math.min(d,last));return t.toISOString().slice(0,10)}
function b19Box(input,cls,chips){
 if(!input||input.disabled||input.readOnly||input.parentElement?.querySelector(':scope>[data-b19-for="'+input.name+'"]'))return null;
 const box=document.createElement('div');box.className='insight-chips b19-chips '+(cls||'');box.dataset.b19For=input.name;
 for(const [text,value,label] of chips){const c=insightChip(text,label||'','b19Value',value);box.append(c)}
 (input.nextElementSibling?.matches?.('[data-insight-dates]')?input.nextElementSibling:input).after(box);return box}
function b19Set(input,value){if(!input)return;input.value=value;input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');b19ClearInvalid(input)}
function b19Enhance(root){
 const sheet=root?.querySelector?.('.modal')||(root?.matches?.('.modal')?root:null);if(!sheet)return;
 for(const form of sheet.querySelectorAll('form')){
  const el=form.elements;
  if(el.next_visit_date){ /* F1 + F2 */
   b19Box(el.next_visit_date,'',[['+2 週','w2'],['+1 個月','m1'],['+3 個月','m3'],['+6 個月','m6'],['+1 年','m12']].map(([t,v])=>[uiCopy(t,t.replace('週','wk').replace('個月','mo').replace('年','yr')),v,uiCopy('下次回診設為記錄日期'+t,'Next visit '+t)]));
   if(el.next_visit_time)b19Box(el.next_visit_time,'',['09:00','10:30','14:00','16:00','19:00'].map(t=>[t,t,uiCopy('時間設為 '+t,'Time '+t)]));
  }
  if(el.start_time&&form.dataset.form==='activityManual')b19Box(el.start_time,'',[[uiCopy('剛結束','Just ended'),'0'],[uiCopy('30 分鐘前','30 min ago'),'30'],[uiCopy('1 小時前','1 hr ago'),'60'],[uiCopy('2 小時前','2 hr ago'),'120']].map(([t,v])=>[t,'ago'+v,v==='0'?uiCopy('剛結束，依分鐘數往前推算開始時間','Just ended: works out the start from the minutes'):uiCopy('開始時間設為'+t,'Start '+t)])); /* F3 */
  if(form.dataset.form==='medication'&&el.reminder_time){ /* F4 + F5 */
   const row=el.reminder_time.closest('.time-row');
   if(row&&!row.parentElement.querySelector(':scope>[data-b19-for=med_times]')){const box=document.createElement('div');box.className='insight-chips b19-chips';box.dataset.b19For='med_times';
    for(const [t,v] of [['早 08:00','08:00'],['中 12:00','12:00'],['晚 19:00','19:00'],['睡前 22:00','22:00']])box.append(insightChip(uiCopy(t,v),uiCopy('加入時間 '+v,'Add time '+v),'b19MedTime',v));
    row.after(box)}
   if(el.end_on&&el.start_on)b19Box(el.end_on,'',[[uiCopy('吃 7 天','7 days'),'d7'],[uiCopy('吃 14 天','14 days'),'d14'],[uiCopy('吃 30 天','30 days'),'d30'],[uiCopy('長期（不設結束）','Ongoing'),'clear']]);
  }
  if(form.dataset.form==='routine'&&el.next_due_on)b19Box(el.next_due_on,'',[[uiCopy('今天','Today'),'t0'],[uiCopy('明天','Tomorrow'),'t1'],[uiCopy('下週','Next week'),'t7'],[uiCopy('下個月','Next month'),'tm1']]); /* F6 */
  if(form.dataset.form==='diary'&&el.mood&&el.mood.tagName==='SELECT'&&!form.querySelector('[data-b19-moods]')){ /* F7 */
   const box=document.createElement('div');box.className='b19-seg b19-moods';box.dataset.b19Moods='';box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('今天的心情','Mood'));
   for(const o of el.mood.options){const b=document.createElement('span');b.setAttribute('role','button');b.tabIndex=0;b.className='b19-seg-btn';b.dataset.b19Pick='mood';b.dataset.value=o.value;b.dataset.mood=o.value;b.textContent=o.text;b.setAttribute('aria-pressed',String(o.value===el.mood.value));box.append(b)}
   el.mood.before(box);el.mood.classList.add('b19-synced');el.mood.setAttribute('aria-hidden','true');el.mood.tabIndex=-1}
  if(['health','healthEdit'].includes(form.dataset.form)&&el.kind&&el.kind.tagName==='SELECT'&&!form.querySelector('[data-b19-kinds]')){ /* F8 */
   const box=document.createElement('div');box.className='b19-seg b19-kinds';box.dataset.b19Kinds='';box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('紀錄類型','Record type'));
   for(const o of el.kind.options){const b=document.createElement('span');b.setAttribute('role','button');b.tabIndex=0;b.className='b19-seg-btn';b.dataset.b19Pick='kind';b.dataset.value=o.value;b.dataset.kind=o.value;b.textContent=o.text;b.setAttribute('aria-pressed',String(o.value===el.kind.value));box.append(b)}
   el.kind.before(box);el.kind.classList.add('b19-synced');el.kind.setAttribute('aria-hidden','true');el.kind.tabIndex=-1}
  if(form.dataset.form==='quickWeight'&&el.weight_value&&!form.querySelector('[data-b19-weight]')){ /* F9 */
   const out=document.createElement('p');out.className='caption b19-weight';out.dataset.b19Weight='';out.setAttribute('aria-live','polite');
   (el.weight_value.parentElement.querySelector(':scope>[data-quick-for]')||el.weight_value).after(out);b19WeightNote(form)}
  if(el.clinic_phone&&!form.querySelector('[data-b19-call]')){ /* F16 */
   const a=document.createElement('a');a.className='mini-button b19-call';a.dataset.b19Call='';a.hidden=true;a.textContent=uiCopy('📞 撥打這個電話','📞 Call');el.clinic_phone.after(a);b19CallLink(el.clinic_phone)}
  if(form.dataset.form==='fund'&&el.kind?.value==='expense'&&!form.dataset.b19Cat){ /* F14 */
   form.dataset.b19Cat='1';const last=b19LastCategory();
   if(last){const r=[...form.querySelectorAll('input[name=category]')].find(r=>r.value===last);if(r){r.checked=true;r.dispatchEvent(new Event('change',{bubbles:true}))}}
  }
 }
}
function b19WeightNote(form){
 const out=form.querySelector('[data-b19-weight]');if(!out)return;
 const rows=weightRecords(),last=rows[rows.length-1];
 if(!last){out.textContent=uiCopy('這是第一筆體重紀錄。','This is the first weight entry.');out.dataset.trend='';return}
 let now=null;try{const v=String(form.elements.weight_value.value||'').trim();if(v)now=parseWeight(b12Digits(v),form.elements.weight_unit?.value||'kg')}catch(e){now=null}
 const base=uiCopy('上次 '+weightNumber(last.weight_kg)+' kg（'+last.occurred_on+'）','Last '+weightNumber(last.weight_kg)+' kg ('+last.occurred_on+')');
 if(!(now>0)){out.textContent=base;out.dataset.trend='';return}
 const diff=Math.round((now-Number(last.weight_kg))*100)/100;
 out.dataset.trend=diff>0?'up':diff<0?'down':'same';
 out.textContent=base+uiCopy(diff===0?'，和上次一樣':'，這次 '+(diff>0?'+':'−')+weightNumber(Math.abs(diff))+' kg',diff===0?', same as last time':', '+(diff>0?'+':'−')+weightNumber(Math.abs(diff))+' kg');
}
function b19CallLink(input){const a=input.parentElement?.querySelector(':scope>[data-b19-call]');if(!a)return;const n=String(input.value||'').replace(/[^\d+#*]/g,'');const ok=n.replace(/\D/g,'').length>=6;a.hidden=!ok;if(ok)a.href='tel:'+n;else a.removeAttribute('href')}
function b19CatKey(){return 'pawdays-last-category:'+JSON.stringify([meta.mode,meta.user?.id||'',currentPet()?.id||''])}
function b19LastCategory(){try{return localStorage.getItem(b19CatKey())||''}catch(e){return ''}}
document.addEventListener('input',event=>{const t=event.target;if(t?.name==='weight_value'||t?.name==='weight_unit'){const f=t.closest('form[data-form=quickWeight]');if(f)b19WeightNote(f)}if(t?.name==='clinic_phone')b19CallLink(t);if(t?.matches?.('.b19-invalid'))b19ClearInvalid(t)});
document.addEventListener('change',event=>{const t=event.target;if(t?.name==='weight_unit'){const f=t.closest('form[data-form=quickWeight]');if(f)b19WeightNote(f)}
 if(t?.matches?.('select.b19-synced')){const box=t.form?.querySelector(t.name==='mood'?'[data-b19-moods]':'[data-b19-kinds]');box?.querySelectorAll('[data-b19-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===t.value)))}
 if(t?.matches?.('.b19-invalid'))b19ClearInvalid(t)});
document.addEventListener('keydown',event=>{const t=event.target;if(t?.classList?.contains('b19-seg-btn')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-b19-value],[data-b19-med-time],[data-b19-pick],[data-b19-top]');if(!t)return;
 if(t.dataset.b19Top!==undefined){$('screen')?.scrollTo?.({top:0,behavior:'smooth'});window.scrollTo?.({top:0,behavior:'smooth'});return}
 const form=t.closest('form');if(!form)return;const el=form.elements;
 if(t.dataset.b19Pick){const sel=el[t.dataset.b19Pick];if(sel){b19Set(sel,t.dataset.value)}return}
 if(t.dataset.b19MedTime!==undefined){const v=t.dataset.b19MedTime,slots=['reminder_time','time2','time3'].map(n=>el[n]).filter(Boolean);
  if(slots.some(s=>s.value===v)){toast(uiCopy(v+' 已經在時間裡了',v+' is already set'));return}
  const empty=slots.find(s=>!s.value);if(!empty){toast(uiCopy('最多 3 個時間；請先清掉一個','Up to 3 times; clear one first'),'warning');return}
  b19Set(empty,v);return}
 const name=t.closest('[data-b19-for]')?.dataset.b19For,input=name&&el[name],v=t.dataset.b19Value;if(!input)return;
 if(name==='next_visit_date'){const base=validDate(el.occurred_on?.value||'')?el.occurred_on.value:localDate();b19Set(input,v==='w2'?addDays(base,14):b19AddMonths(base,Number(v.slice(1))));return}
 if(name==='end_on'){if(v==='clear'){b19Set(input,'');return}const start=validDate(el.start_on?.value||'')?el.start_on.value:localDate();b19Set(input,addDays(start,Number(v.slice(1))-1));return}
 if(name==='next_due_on'){const today=localDate();b19Set(input,v==='tm1'?b19AddMonths(today,1):addDays(today,Number(v.slice(1))));return}
 if(name==='start_time'&&v.startsWith('ago')){const n=Number(el.minutes?.value),ago=Number(v.slice(3))||(Number.isInteger(n)&&n>0&&n<=600?n:0),d=new Date(Date.now()-ago*60000);b19Set(input,b19Hm(d));if(el.occurred_on&&!el.occurred_on.readOnly)b19Set(el.occurred_on,b19Ymd(d));return}
 b19Set(input,v)});
/* B1: when the browser blocks a submit for a min/max/step/required rule, say why in Chinese inside the form and mark the field. */
function b19ClearInvalid(input){input.classList.remove('b19-invalid');input.removeAttribute('aria-invalid')}
function b19Reason(e){
 const label=(e.labels?.[0]?.textContent||e.getAttribute('aria-label')||e.name||'').replace(/（.*?）/g,'').trim(),v=e.validity,date=e.type==='date';
 if(v.valueMissing)return uiCopy('請填寫「'+label+'」','Please fill in "'+label+'"');
 if(v.rangeOverflow)return date?uiCopy('「'+label+'」'+(e.max===localDate()?'不能晚於今天（'+e.max+'）':'不能晚於 '+e.max),'"'+label+'" cannot be after '+e.max):uiCopy('「'+label+'」最多 '+e.max,'"'+label+'" is at most '+e.max);
 if(v.rangeUnderflow&&!date&&Number(e.min)<0&&Number(e.min)===-Number(e.max))return uiCopy('「'+label+'」太大了，最多 '+Number(e.max).toLocaleString('en-US'),'"'+label+'" is too large; the most is '+Number(e.max).toLocaleString('en-US'));
 if(v.rangeUnderflow)return date?uiCopy('「'+label+'」不能早於 '+e.min,'"'+label+'" cannot be before '+e.min):uiCopy('「'+label+'」至少要 '+e.min,'"'+label+'" must be at least '+e.min);
 if(v.stepMismatch)return uiCopy('「'+label+'」請輸入'+(Number(e.step||1)>=1?'整數':'有效的數值'),'"'+label+'" needs a whole number');
 if(v.badInput||v.typeMismatch||v.patternMismatch)return uiCopy('「'+label+'」的格式不正確','"'+label+'" has the wrong format');
 return e.validationMessage||uiCopy('請檢查這個欄位','Please check this field')}
document.addEventListener('invalid',event=>{
 const e=event.target,form=e?.form;if(!form||!form.closest('.modal'))return;
 e.classList.add('b19-invalid');e.setAttribute('aria-invalid','true');
 const own=form.querySelector('[data-form-error]'),stale=!!own?.textContent.trim()&&own.dataset.b19Msg!==own.textContent.trim();
 /* the reason is written beside the field, so the browser's own bubble (which covers it) is not needed */
 if(!stale)event.preventDefault();
 if(form.dataset.b19InvalidShown==='1')return;form.dataset.b19InvalidShown='1';queueMicrotask(()=>{delete form.dataset.b19InvalidShown});
 if(!stale)e.focus({preventScroll:true});
 const before=form.querySelector('[data-form-error]')?.textContent||'';
 setTimeout(()=>{if(!form.isConnected)return;let box=form.querySelector('[data-form-error]');const now=box?.textContent.trim()||'';
  if(now&&now!==before.trim())return; /* the app already explained it */
  if(now&&box.dataset.b19Msg!==now)return;
  if(!box){box=document.createElement('p');box.className='form-error b19-form-error';box.dataset.formError='';box.setAttribute('role','alert');form.append(box)}
  const msg=b19Reason(e);box.textContent=msg;box.dataset.b19Msg=msg;box.hidden=false;e.scrollIntoView?.({block:'center'})},0)},true);
/* B2 + B3: clear messages for dates the app would refuse or should not accept. */
const b19BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 const el=form.elements,kind=form.dataset.form,today=localDate();
 if(['health','healthEdit'].includes(kind)&&el.next_visit_date?.value&&validDate(el.occurred_on?.value||'')&&el.next_visit_date.value<el.occurred_on.value){el.next_visit_date.focus();throw Error(uiCopy('下次回診日期不能早於這次紀錄的日期（'+el.occurred_on.value+'）','Next visit cannot be before this record ('+el.occurred_on.value+')'))}
 if(['diary','diaryEdit','fund','fundEdit'].includes(kind)&&validDate(el.occurred_on?.value||'')&&el.occurred_on.value>today){el.occurred_on.focus();throw Error(uiCopy('日期不能是未來的日子（最晚 '+today+'）','The date cannot be in the future (latest '+today+')'))}
 const cat=kind==='fund'&&el.kind?.value==='expense'?[...form.querySelectorAll('input[name=category]')].find(r=>r.checked)?.value:'';
 const r=await b19BaseSubmit.call(this,form,submitter);
 if(cat&&!document.body.contains(form))try{localStorage.setItem(b19CatKey(),cat)}catch(e){}
 return r};
/* F10 birthday countdown, F11 month vs last month, F12/F13 colours, F15 back to top. */
function b19Birthday(p){
 if(!p?.birthday||!validDate(p.birthday))return null;const today=localDate(),[,m,d]=p.birthday.split('-');let y=Number(today.slice(0,4));
 let next=y+'-'+m+'-'+(m==='02'&&d==='29'&&!(y%4===0&&(y%100!==0||y%400===0))?'28':d);if(next<today){y++;next=y+'-'+m+'-'+(m==='02'&&d==='29'&&!(y%4===0&&(y%100!==0||y%400===0))?'28':d)}
 return Math.round((Date.parse(next+'T00:00:00Z')-Date.parse(today+'T00:00:00Z'))/864e5)}
function b19Screen(){
 const screen=$('screen');if(!screen)return;const p=currentPet();
 if(meta.tab==='home'&&p){const card=screen.querySelector('.pet-overview .hero > div');const n=b19Birthday(p);
  if(card&&n!==null&&n<=30&&!card.querySelector('[data-b19-birthday]')){const b=document.createElement('p');b.className='b19-birthday';b.dataset.b19Birthday=String(n);b.textContent=n===0?uiCopy('🎂 今天是 '+p.name+' 的生日！','🎂 Happy birthday, '+p.name+'!'):uiCopy('🎂 再 '+n+' 天就是 '+p.name+' 的生日','🎂 '+n+' days to '+p.name+"'s birthday");card.querySelector('h2')?.after(b)}}
 if(meta.tab==='diary')for(const e of screen.querySelectorAll('.entry:not([data-b19-mood])')){const em=e.querySelector('.entry-emoji')?.textContent.trim();const m=B19_MOODS[em];if(m)e.dataset.b19Mood=m}
 if(meta.tab==='health')for(const e of screen.querySelectorAll('.entry:not([data-b19-kind])')){const t=e.querySelector('.entry-text strong')?.textContent||'';const k=B19_KINDS[t.split(' · ')[0].trim()];if(k)e.dataset.b19Kind=k}
 if(!document.querySelector('[data-b19-top]')){const b=document.createElement('button');b.type='button';b.className='b19-top';b.dataset.b19Top='';b.hidden=true;b.setAttribute('aria-label',uiCopy('回到最上面','Back to top'));b.textContent='↑';document.body.append(b)}
}
/* A short timer, not requestAnimationFrame, so this never competes with other code that schedules animation frames. */
let b19TopTimer=0;function b19TopCheck(){clearTimeout(b19TopTimer);b19TopTimer=setTimeout(()=>{const b=document.querySelector('[data-b19-top]');if(!b)return;const sc=$('screen'),y=Math.max(sc?.scrollTop||0,window.scrollY||0);const hide=!(y>1200)||!!document.querySelector('.modal');if(b.hidden!==hide)b.hidden=hide},60)}
document.addEventListener('scroll',b19TopCheck,true);
function b19MonthLine(){
 const now=localDate(),cur=now.slice(0,7),prev=b19AddMonths(now.slice(0,8)+'01',-1).slice(0,7),sum=k=>insightExpenses().filter(r=>String(r.occurred_on).slice(0,7)===k).reduce((s,r)=>s+Number(r.amount_minor||0),0);
 const a=sum(cur),b=sum(prev);if(!a&&!b)return '';
 const diff=a-b,tone=diff>0?'up':diff<0?'down':'same';
 const tail=!b?uiCopy('（上月沒有支出）','(no spending last month)'):diff===0?uiCopy('，和上月一樣',' — same as last month'):uiCopy('，比上月'+(diff>0?'多 ':'少 ')+formatMoney(Math.abs(diff)),' — '+formatMoney(Math.abs(diff))+(diff>0?' more':' less')+' than last month');
 return '<p class="b19-month" data-b19-month data-trend="'+tone+'">'+(diff>0?'↑ ':diff<0?'↓ ':'＝ ')+esc(uiCopy('本月支出 '+formatMoney(a)+'・上月 '+formatMoney(b),'This month '+formatMoney(a)+' · last month '+formatMoney(b))+tail)+'</p>'}
const b19FundPanel=insightFundPanel;insightFundPanel=function(){const h=b19FundPanel();try{const line=b19MonthLine();return line?h.replace('</h3>','</h3>'+line):h}catch(e){insightReport(e);return h}};
const b19BasePaint=b13Paint;
b13Paint=function(root){b19BasePaint(root);try{b19Enhance(document.body);b19Screen();if(!!document.querySelector('.modal')!==b19ModalOpen){b19ModalOpen=!b19ModalOpen;b19TopCheck()}}catch(e){insightReport(e)}};
let b19ModalOpen=false;
(function(){if(document.getElementById('b19-styles'))return;const s=document.createElement('style');s.id='b19-styles';
 s.textContent=':root{--b19-happy:#d9467a;--b19-calm:#3f8a5a;--b19-playful:#d27a1e;--b19-tired:#5a72a3;--b19-other:#b8901a;--b19-visit:#c0563f;--b19-weight:#3a74b3;--b19-vaccine:#2f8a5f;--b19-test:#7d52b5;--b19-ok:#2f7d4f;--b19-up:#b5651d;--b19-down:#2e6aa8;--b19-bad:#c0392b}'+
  '[data-theme=dark]{--b19-happy:#ff8fb5;--b19-calm:#8fd3a5;--b19-playful:#ffb46b;--b19-tired:#a9bbe6;--b19-other:#f0cd63;--b19-visit:#ff9f8a;--b19-weight:#8fbff0;--b19-vaccine:#86dcae;--b19-test:#c8a6f5;--b19-up:#ffb874;--b19-down:#8fbff0;--b19-bad:#ff9e94}'+
  'select.b19-synced.b19-synced{position:absolute!important;width:1px!important;height:1px!important;min-height:0!important;padding:0!important;margin:-1px!important;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);border:0!important;white-space:nowrap}'+
  '.b19-seg.b19-seg{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px}.b19-seg-btn.b19-seg-btn{min-height:44px;min-width:44px;padding:6px 12px;border-radius:999px;border:1.5px solid var(--line,#d8d2c4);background:var(--surface,#fff);color:inherit;font:inherit;font-size:.95rem;cursor:pointer}'+
  '.b19-seg-btn.b19-seg-btn[aria-pressed=true]{border-color:currentColor;font-weight:700;box-shadow:inset 0 0 0 1.5px currentColor}'+
  '.b19-seg-btn[data-mood=happy]{color:var(--b19-happy)}.b19-seg-btn[data-mood=calm]{color:var(--b19-calm)}.b19-seg-btn[data-mood=playful]{color:var(--b19-playful)}.b19-seg-btn[data-mood=tired]{color:var(--b19-tired)}.b19-seg-btn[data-mood=other]{color:var(--b19-other)}'+
  '.b19-seg-btn[data-kind=visit]{color:var(--b19-visit)}.b19-seg-btn[data-kind=weight]{color:var(--b19-weight)}.b19-seg-btn[data-kind=vaccine]{color:var(--b19-vaccine)}.b19-seg-btn[data-kind=test]{color:var(--b19-test)}'+
  '.entry.entry[data-b19-mood],.entry.entry[data-b19-kind]{border-left:4px solid var(--b19-c,transparent);padding-left:10px}'+
  '.entry[data-b19-mood=happy]{--b19-c:var(--b19-happy)}.entry[data-b19-mood=calm]{--b19-c:var(--b19-calm)}.entry[data-b19-mood=playful]{--b19-c:var(--b19-playful)}.entry[data-b19-mood=tired]{--b19-c:var(--b19-tired)}.entry[data-b19-mood=other]{--b19-c:var(--b19-other)}'+
  '.entry[data-b19-kind=visit]{--b19-c:var(--b19-visit)}.entry[data-b19-kind=weight]{--b19-c:var(--b19-weight)}.entry[data-b19-kind=vaccine]{--b19-c:var(--b19-vaccine)}.entry[data-b19-kind=test]{--b19-c:var(--b19-test)}.entry[data-b19-kind=other]{--b19-c:#9a958a}'+
  '.b19-weight[data-trend=up],.b19-month[data-trend=up]{color:var(--b19-up)}.b19-weight[data-trend=down],.b19-month[data-trend=down]{color:var(--b19-down)}.b19-month.b19-month{margin:0 0 8px;font-weight:600;font-variant-numeric:tabular-nums}'+
  '.b19-birthday.b19-birthday{margin:2px 0 6px;font-weight:700;color:var(--b19-happy)}'+
  '.b19-call.b19-call{display:inline-flex;align-items:center;min-height:44px;margin:6px 0;text-decoration:none}.b19-call[hidden]{display:none}'+
  '.b19-invalid.b19-invalid{border-color:var(--b19-bad)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--b19-bad) 30%,transparent)}.b19-form-error.b19-form-error{color:var(--b19-bad);font-weight:600;margin:8px 0 0}'+
  '.b19-top.b19-top{position:fixed;left:16px;bottom:calc(96px + env(safe-area-inset-bottom,0px));width:48px;height:48px;border-radius:50%;border:0;background:#416b54;color:#fff;font-size:1.3rem;box-shadow:0 4px 14px rgba(0,0,0,.2);z-index:40;cursor:pointer}.b19-top[hidden]{display:none}';
 document.head.append(s)})();
/* Claude batch 20 (2026-11-07, owner feedback round):
   F1 lost poster: main photo = profile photo / album photo / phone photo
   F2 lost poster: up to 4 feature photos (album or phone)   F3 a short caption per feature photo
   F4 lost poster: five header colours                        F5 feature quick words
   F6 lost poster: choose whether the chip number is printed
   F7 vet pack: observations listed per day as 週幾 日期（狀態）次數、外觀
   F8 vet pack: quick words for 主要狀況                       F9 vet pack: quick picks for 從什麼時候開始
   F10 vet pack: 近 3／7／14 天 range picks                    F11 appearance: live preview, restored on cancel
   F12 appearance: 加強對比 option (device only)               F13 remaining-character counters on long single-line fields
   F14 phone fields tidy into 0912-345-678 / 02-1234-5678 on leaving the field
   F15 required fields marked 「必填」 (CSS only, label text unchanged)                        F16 lost poster: contact-name quick picks (emergency contact／主人／家人)
   B1 batch-19 colour buttons were unreadable in dark mode (light text on a white pill) and too faint in light mode
   B2 「編輯毛孩資料」/「緊急／走失」 blended into the pet card in every theme
   B3 outline / secondary / small buttons, ✕ and input borders nearly invisible in several of the 20 theme combinations
   B4 two text lines (month comparison, walk greeting) under 4.5:1 contrast
   Photos picked for the poster stay in memory only: nothing is saved or uploaded. */
const B20_POSTER_COLORS=[['red','#b4412f','紅'],['orange','#a34a0c','橘'],['blue','#1d4f91','藍'],['green','#2f6b45','綠'],['ink','#26382e','深灰']];
const B20_FEATURE_WORDS=['有戴項圈','有晶片','已結紮','怕生，請勿追趕','請勿餵食','親人','膽小會躲起來'];
const b20Poster={main:'avatar',mainMedia:null,mainFile:null,feats:[],color:'red',chip:true,petId:null};
function b20PosterReset(p){for(const f of b20Poster.feats)if(f.url&&f.file)try{URL.revokeObjectURL(f.url)}catch(e){}if(b20Poster.mainFile?.url)try{URL.revokeObjectURL(b20Poster.mainFile.url)}catch(e){}Object.assign(b20Poster,{main:'avatar',mainMedia:null,mainFile:null,feats:[],color:'red',chip:true,petId:p?.id||null})}
function b20AlbumPhotos(){const p=currentPet();return galleryAssets().filter(m=>m.pet_id===p?.id&&meta.photoUrls?.[m.id]).slice(0,12)}
function b20Span(text,data,cls='mini-button b20-pick'){const b=document.createElement('span');b.className=cls;b.setAttribute('role','button');b.tabIndex=0;Object.entries(data).forEach(([k,v])=>b.dataset[k]=v);b.textContent=text;return b}
function b20PosterUi(form){
 if(form.querySelector('[data-b20-poster]'))return;const p=currentPet();if(b20Poster.petId!==p?.id)b20PosterReset(p);
 const box=document.createElement('section');box.className='b20-poster';box.dataset.b20Poster='';
 const chip=p?.profile_details?.emergency?.chip;
 box.innerHTML='<p class="field">'+esc(uiCopy('主照片','Main photo'))+'</p><div class="b20-seg" role="group" data-b20-main-group></div><div class="b20-album" data-b20-album hidden></div><input type="file" accept="image/*" data-b20-main-file hidden>'+
  '<p class="field">'+esc(uiCopy('特徵照片（最多 4 張，可留空）','Feature photos (up to 4, optional)'))+'</p><div class="b20-feats" data-b20-feats></div><div class="b20-row"><input type="file" accept="image/*" multiple data-b20-feat-file hidden></div>'+
  '<p class="field">'+esc(uiCopy('海報顏色','Poster color'))+'</p><div class="b20-seg" role="group" data-b20-colors></div>'+
  (chip?'<label class="b20-check"><input type="checkbox" data-b20-chip'+(b20Poster.chip?' checked':'')+'> '+esc(uiCopy('海報上顯示晶片號碼','Show chip number'))+'</label>':'')+
  '<p class="smallprint">'+esc(uiCopy('照片只用來產生這張海報，不會保存或上傳。','Photos are only used for this poster; nothing is saved or uploaded.'))+'</p>';
 const main=box.querySelector('[data-b20-main-group]');
 [['avatar',uiCopy('大頭照','Profile')],['album',uiCopy('從相簿選','From album')],['phone',uiCopy('從手機選','From phone')]].forEach(([k,t])=>main.append(b20Span(t,{b20Main:k},'b20-opt')));
 const colors=box.querySelector('[data-b20-colors]');B20_POSTER_COLORS.forEach(([k,c,t])=>{const s=b20Span(t,{b20Color:k},'b20-opt b20-color');s.style.setProperty('--b20-swatch',c);colors.append(s)});
 const feats=form.querySelector('[name=lost_features]');
 if(feats){const words=document.createElement('div');words.className='insight-chips b20-words';words.dataset.b20Words='';B20_FEATURE_WORDS.forEach(w=>words.append(b20Span(w,{b20Word:w})));feats.after(words)}
 const nm=form.querySelector('[name=lost_name]'),who=String(p?.profile_details?.emergency?.contact_name||'').trim();
 if(nm&&!form.querySelector('[data-b20-names]')){const n=document.createElement('div');n.className='insight-chips';n.dataset.b20Names='';[...new Set([who,uiCopy('主人','Owner'),uiCopy('家人','Family')].filter(x=>x&&x.length<=20))].forEach(x=>n.append(b20Span(x,{b20Name:x})));nm.after(n)}
 form.querySelector('button[type=submit]')?.before(box);b20PosterPaint(form)}
function b20PosterPaint(form){
 const box=form.querySelector('[data-b20-poster]');if(!box)return;
 box.querySelectorAll('[data-b20-main]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.b20Main===b20Poster.main)));
 box.querySelectorAll('[data-b20-color]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.b20Color===b20Poster.color)));
 const album=box.querySelector('[data-b20-album]'),mode=box.dataset.albumFor||'';
 album.hidden=!mode;album.innerHTML='';
 if(mode){const list=b20AlbumPhotos();if(!list.length)album.innerHTML='<p class="caption">'+esc(uiCopy('相簿裡還沒有已載入的照片，可改用「從手機選」。','No album photos loaded yet — use "From phone".'))+'</p>';
  for(const m of list){const on=mode==='main'?b20Poster.mainMedia===m.id:b20Poster.feats.some(f=>f.media===m.id);const b=b20Span('',{b20Album:m.id},'b20-thumb');b.setAttribute('aria-pressed',String(on));b.setAttribute('aria-label',uiCopy('照片 '+(m.taken_on||String(m.created_at||'').slice(0,10)),'Photo'));const img=document.createElement('img');img.src=meta.photoUrls[m.id];img.alt='';b.append(img);album.append(b)}
  const done=b20Span(uiCopy('完成','Done'),{b20AlbumDone:'1'});album.append(done)}
 const feats=box.querySelector('[data-b20-feats]');feats.innerHTML='';
 b20Poster.feats.forEach((f,i)=>{const row=document.createElement('div');row.className='b20-feat';row.innerHTML='<img alt="" src="'+esc(f.url)+'"><input class="input" maxlength="12" data-b20-caption="'+i+'" placeholder="'+esc(uiCopy('說明，例如：右耳缺口','Caption, e.g. notch in right ear'))+'" value="'+esc(f.caption||'')+'" aria-label="'+esc(uiCopy('特徵照片 '+(i+1)+' 說明','Feature photo '+(i+1)+' caption'))+'">';row.append(b20Span(uiCopy('移除','Remove'),{b20Remove:String(i)},'mini-button b20-remove'));feats.append(row)});
 if(b20Poster.feats.length<4){const add=document.createElement('div');add.className='b20-row';add.append(b20Span(uiCopy('＋ 從手機加入','＋ From phone'),{b20FeatPhone:'1'}),b20Span(uiCopy('＋ 從相簿加入','＋ From album'),{b20FeatAlbum:'1'}));feats.append(add)}
 const st=box.querySelector('[data-b20-main-status]')||Object.assign(document.createElement('p'),{className:'caption'});st.dataset.b20MainStatus='';
 st.textContent=b20Poster.main==='album'&&b20Poster.mainMedia?uiCopy('已選相簿照片','Album photo selected'):b20Poster.main==='phone'&&b20Poster.mainFile?uiCopy('已選手機照片：'+b20Poster.mainFile.name,'Phone photo: '+b20Poster.mainFile.name):b20Poster.main==='avatar'?uiCopy('使用大頭照','Using profile photo'):uiCopy('還沒選照片，會先用大頭照','No photo yet — the profile photo is used');
 box.querySelector('[data-b20-main-group]').after(st)}
function b20AddFeatFiles(files,form){for(const f of [...files]){if(b20Poster.feats.length>=4)break;if(!String(f.type||'').startsWith('image/'))continue;b20Poster.feats.push({file:f,url:URL.createObjectURL(f),caption:''})}b20PosterPaint(form)}
document.addEventListener('click',event=>{
 const t=event.target.closest?.('[data-b20-main],[data-b20-color],[data-b20-word],[data-b20-name],[data-b20-album],[data-b20-album-done],[data-b20-remove],[data-b20-feat-phone],[data-b20-feat-album]');if(!t)return;
 const form=t.closest('form[data-form=lostPoster]');if(!form)return;const box=form.querySelector('[data-b20-poster]');event.preventDefault();
 if(t.dataset.b20Main){b20Poster.main=t.dataset.b20Main;box.dataset.albumFor=t.dataset.b20Main==='album'?'main':'';if(t.dataset.b20Main==='phone')box.querySelector('[data-b20-main-file]').click()}
 else if(t.dataset.b20Color)b20Poster.color=t.dataset.b20Color;
 else if(t.dataset.b20Word){const ta=form.querySelector('[name=lost_features]');const cur=ta.value.trim();if(!cur.includes(t.dataset.b20Word)){const next=cur?cur+'、'+t.dataset.b20Word:t.dataset.b20Word;if(next.length<=120){ta.value=next;ta.dispatchEvent(new Event('input',{bubbles:true}))}}return}
 else if(t.dataset.b20Name){const nm=form.querySelector('[name=lost_name]');nm.value=t.dataset.b20Name;nm.dispatchEvent(new Event('input',{bubbles:true}));return}
 else if(t.dataset.b20Album){const id=t.dataset.b20Album;if(box.dataset.albumFor==='main'){b20Poster.mainMedia=id;b20Poster.main='album'}else{const i=b20Poster.feats.findIndex(f=>f.media===id);if(i>=0)b20Poster.feats.splice(i,1);else if(b20Poster.feats.length<4)b20Poster.feats.push({media:id,url:meta.photoUrls[id],caption:''})}}
 else if(t.dataset.b20AlbumDone)box.dataset.albumFor='';
 else if(t.dataset.b20Remove){const [f]=b20Poster.feats.splice(Number(t.dataset.b20Remove),1);if(f?.file)try{URL.revokeObjectURL(f.url)}catch(e){}}
 else if(t.dataset.b20FeatPhone){box.querySelector('[data-b20-feat-file]').click();return}
 else if(t.dataset.b20FeatAlbum)box.dataset.albumFor='feat';
 b20PosterPaint(form)});
document.addEventListener('change',event=>{const t=event.target,form=t.closest?.('form[data-form=lostPoster]');if(!form)return;
 if(t.matches('[data-b20-main-file]')){const f=t.files?.[0];if(f&&String(f.type||'').startsWith('image/')){if(b20Poster.mainFile?.url)try{URL.revokeObjectURL(b20Poster.mainFile.url)}catch(e){}b20Poster.mainFile={file:f,name:f.name,url:URL.createObjectURL(f)};b20Poster.main='phone'}t.value='';b20PosterPaint(form)}
 else if(t.matches('[data-b20-feat-file]')){b20AddFeatFiles(t.files||[],form);t.value=''}
 else if(t.matches('[data-b20-chip]'))b20Poster.chip=t.checked});
document.addEventListener('input',event=>{const t=event.target;if(t.matches?.('[data-b20-caption]')){const f=b20Poster.feats[Number(t.dataset.b20Caption)];if(f)f.caption=t.value.slice(0,12)}});
async function b20LoadImage(item){
 const race=work=>Promise.race([work.catch(()=>null),new Promise(r=>setTimeout(()=>r(null),6000))]);
 if(item?.file)return race(cardDecode(item.file));if(item?.media)return race(cardPhoto({avatar_media_id:item.media}));return null}
const b20BasePosterForm=lostPosterForm;
lostPosterForm=function(){const r=b20BasePosterForm.apply(this,arguments);const p=currentPet();if(b20Poster.petId!==p?.id)b20PosterReset(p);const f=document.querySelector('form[data-form=lostPoster]');if(f){const n=f.querySelector('.smallprint');if(n)n.innerHTML=esc(uiCopy('以下內容只用來產生這張海報，','These details are only used for this poster and are '))+'<strong>'+esc(uiCopy('不會保存','not saved'))+'</strong>'+esc(uiCopy('。照片可用大頭照、相簿或手機照片。','. Use the profile photo, an album photo or one from your phone.'));b20PosterUi(f)}return r};
const b20BasePoster=lostPoster;
lostPoster=function(form){
 const p=currentPet();if(!p)throw Error('請先建立毛孩檔案');const v=lostPosterValues(Object.fromEntries(new FormData(form)));
 const chip=b20Poster.chip!==false?p.profile_details?.emergency?.chip:'',color=(B20_POSTER_COLORS.find(c=>c[0]===b20Poster.color)||B20_POSTER_COLORS[0])[1];
 const feats=b20Poster.feats.slice(0,4).map(f=>({...f})),mainItem=b20Poster.main==='album'&&b20Poster.mainMedia?{media:b20Poster.mainMedia}:b20Poster.main==='phone'&&b20Poster.mainFile?{file:b20Poster.mainFile.file}:null;
 return cardShow('走失協尋海報',async withPhoto=>{
  let img=null;if(withPhoto){img=mainItem?await b20LoadImage(mainItem):null;if(!img)img=await cardPhoto(p)}
  const pics=withPhoto?await Promise.all(feats.map(b20LoadImage)):[],has=feats.length>0;
  const c=document.createElement('canvas');c.width=1080;c.height=2200;const ctx=c.getContext('2d');
  ctx.fillStyle='#fffdfa';ctx.fillRect(0,0,1080,2200);ctx.fillStyle=color;ctx.fillRect(0,0,1080,190);
  cardText(ctx,'協尋毛孩',540,34,{size:96,weight:900,color:'#fff',align:'center'});
  const size=has?500:600,top=has?220:230;cardDrawPhoto(ctx,img,p,(1080-size)/2,top,size,false);
  let y=top+size+30;
  if(has){const n=feats.length,w=n>3?230:260,gap=20,x0=(1080-(n*w+(n-1)*gap))/2;
   feats.forEach((f,i)=>{const x=x0+i*(w+gap),pic=pics[i];ctx.save();cardRound(ctx,x,y,w,w,w*.1);ctx.fillStyle='#e8f0e8';ctx.fill();ctx.clip();const iw=pic?(pic.naturalWidth||pic.width||0):0,ih=pic?(pic.naturalHeight||pic.height||0):0;if(iw&&ih){const s=Math.min(iw,ih);ctx.drawImage(pic,(iw-s)/2,(ih-s)/2,s,s,x,y,w,w)}ctx.restore();
    ctx.strokeStyle=color;ctx.lineWidth=5;cardRound(ctx,x,y,w,w,w*.1);ctx.stroke();
    if(f.caption)cardText(ctx,f.caption,x+w/2,y+w+8,{size:28,weight:700,align:'center',max:w+gap-4})});
   y+=w+(feats.some(f=>f.caption)?78:24)}
  y=cardText(ctx,p.name,540,y,{size:has?76:84,weight:900,align:'center',max:980});
  y=cardText(ctx,petLine(p),540,y+4,{size:34,weight:500,color:'#4d5f53',align:'center',max:980,lines:2});
  y=cardText(ctx,v.date+' 走失　'+v.place,540,y+16,{size:38,weight:700,align:'center',max:980,lines:2});
  if(v.features)y=cardText(ctx,v.features,540,y+10,{size:34,weight:500,align:'center',max:960,lines:has?2:3});
  if(chip)y=cardText(ctx,'晶片 '+chip,540,y+8,{size:32,weight:600,color:'#4d5f53',align:'center'});
  const H=Math.max(1440,Math.ceil(y)+70+190),out=document.createElement('canvas');out.width=1080;out.height=H;const o=out.getContext('2d');o.fillStyle='#fffdfa';o.fillRect(0,0,1080,H);o.drawImage(c,0,0,1080,H-190,0,0,1080,H-190);
  o.fillStyle='#26382e';o.fillRect(0,H-190,1080,190);
  cardText(o,(v.name?v.name+'　':'')+b20Phone(v.phone),540,H-168,{size:72,weight:900,color:'#fff',align:'center',max:1020});
  cardText(o,v.reward||'看到請來電，請勿追趕，謝謝您',540,H-70,{size:34,weight:600,color:'#ffffffd9',align:'center',max:1020});
  return out;
 },'pawdays-lost-'+v.date+'.png','電話與照片只出現在這張圖片，不會保存。張貼前請確認公開電話沒有問題。');
};
/* F7 vet pack: one line per day — 週幾 日期（狀態）次數、外觀. */
function b20Weekday(d){return '週'+WEEKDAY_LABELS[isoWeekday(d)-1]}
function b20DayLine(kind,rows){
 const spec=OBSERVATIONS[kind],d=rows[0].occurred_on;
 const states=[...new Set(rows.map(r=>kind==='appetite'&&r.food_type?r.food_type+' '+observationStatus(r):observationStatus(r)))];
 const known=rows.filter(observationKnown);let tail='';
 if(spec.count){const withCount=known.filter(r=>r.event_count!=null&&r.event_count!=='');const n=withCount.length?withCount.reduce((s,r)=>s+Number(r.event_count||0),0):known.filter(r=>!['none'].includes(r.status)).length;tail=n+' 次'}
 if(spec.unit){const a=known.filter(r=>r.amount!=null&&r.amount!=='');if(a.length)tail=Number(a.reduce((s,r)=>s+Number(r.amount),0).toFixed(2))+' '+spec.unit}
 const all=known.flatMap(r=>Object.entries(observationAttributes(r).attrs).map(([k,x])=>x&&x!=='不確定'?(k==='severity'?uiCopy('程度','severity ')+x:x):'')).filter(Boolean),looks=[...new Set(all)].map(x=>rows.length>1?x+' '+all.filter(y=>y===x).length:x);
 /* C200-077: English writes the whole day line in English; the line translator missed lines that end in a count (「1 次」). */
 if(typeof currentLocale==='function'&&currentLocale()==='en'){const tr=x=>typeof dataLabel==='function'?dataLabel(x):x,[y,m,dd]=d.split('-').map(Number);
  const day=new Date(y,m-1,dd,12).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}),et=tail.replace(/^(\d+) 次$/,(x,n)=>n==='1'?'1 time':n+' times');
  return '　'+day+' ('+states.map(x=>x.split(' ').map(tr).join(' ')).join(', ')+')'+([et,...looks.map(tr)].filter(Boolean).length?' '+[et,...looks.map(tr)].filter(Boolean).join(', '):'')}
 return '　'+b20Weekday(d)+' '+shortMd(d)+'（'+states.join('、')+'）'+[tail,...looks].filter(Boolean).join('、')}
const b20BaseBrief=observationBriefLines;
observationBriefLines=function(from=addDays(localDate(),-6),to=localDate()){
 const base=b20BaseBrief(from,to);if(!observationsReady())return base;
 try{
  const total=dayNumber(to)-dayNumber(from)+1,all=observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to);
  const out=[base[0]];
  Object.entries(OBSERVATIONS).forEach(([kind,spec])=>{const rows=all.filter(r=>r.kind===kind);if(!rows.length)return;
   const days=[...new Set(rows.map(r=>r.occurred_on))].sort();
   const known=rows.filter(observationKnown),cnt=spec.count?known.filter(r=>r.event_count!=null&&r.event_count!==''):[];
   out.push('• '+spec.label+'（'+uiCopy(total+' 天中 '+days.length+' 天有記錄',days.length+' of '+total+' days recorded')+(cnt.length?(n=>uiCopy('，共 '+n+' 次',', '+n+(n===1?' time':' times')))(cnt.reduce((s,r)=>s+Number(r.event_count||0),0)):'')+'）');
   /* C200-116: within one day, states read in the order they happened (morning first), as a vet would read them. */
   days.forEach(d=>out.push(b20DayLine(kind,rows.filter(r=>r.occurred_on===d).reverse())))});
  /* keep the original summary lines that follow the per-item lines (empty items, changed days, notes, footer) */
  base.slice(1).filter(l=>!/^• (食慾|喝水|便便|尿尿|嘔吐|精神)：/.test(l)).forEach(l=>out.push(l));
  return out}catch(e){insightReport(e);return base}};
/* F8–F10 vet pack quick picks. */
const B20_VET_WORDS=['食慾變差','嘔吐','拉肚子','便秘','精神差','咳嗽','皮膚癢','走路怪怪的','喝水變多','體重變化'];
function b20VetUi(modalEl){
 const ta=modalEl.querySelector('#care-handoff-text');if(!ta||modalEl.querySelector('[data-b20-vet]'))return;
 const box=document.createElement('div');box.className='b20-vet';box.dataset.b20Vet='';
 const w=document.createElement('div');w.className='insight-chips';B20_VET_WORDS.forEach(x=>w.append(b20Span(x,{b20Vet:'word',value:x})));
 const s=document.createElement('div');s.className='insight-chips';[['0','今天'],['1','昨天'],['3','3 天前'],['7','1 週前']].forEach(([n,t])=>s.append(b20Span(t,{b20Vet:'since',value:n})));
 box.innerHTML='<p class="field">'+esc(uiCopy('主要狀況（點一下加入）','Main concern (tap to add)'))+'</p>';box.append(w);
 const l=document.createElement('p');l.className='field';l.textContent=uiCopy('從什麼時候開始','Since when');box.append(l,s);ta.before(box);
 const more=modalEl.querySelector('details.batch-more');if(more&&!more.querySelector('[data-b20-range]')){const r=document.createElement('div');r.className='insight-chips';r.dataset.b20Range='';[['3','近 3 天'],['7','近 7 天'],['14','近 14 天']].forEach(([n,t])=>r.append(b20Span(t,{b20Vet:'range',value:n})));more.querySelector('summary')?.after(r)}}
function b20SetLine(ta,prefix,text,mode){const lines=ta.value.split('\n'),i=lines.findIndex(l=>l.startsWith(prefix));if(i<0)return false;const cur=lines[i].slice(prefix.length).trim();
 if(mode==='add'){if(cur.split('、').includes(text))return true;lines[i]=prefix+(cur?cur+'、'+text:text)}else lines[i]=prefix+text;ta.value=lines.join('\n');ta.dispatchEvent(new Event('input',{bubbles:true}));return true}
document.addEventListener('click',event=>{const t=event.target.closest?.('[data-b20-vet]');if(!t||!t.dataset.value)return;const m=t.closest('.modal');const ta=m?.querySelector('#care-handoff-text');if(!ta)return;event.preventDefault();
 if(t.dataset.b20Vet==='word'){b20SetLine(ta,'• 主要狀況：',t.dataset.value,'add');toast(uiCopy('已加入「'+t.dataset.value+'」到主要狀況','Added to main concern'))}
 else if(t.dataset.b20Vet==='since'){const n=Number(t.dataset.value),d=addDays(localDate(),-n);b20SetLine(ta,'• 從什麼時候開始：',b20Weekday(d)+' '+shortMd(d)+(n?' 起，約 '+(n===7?'1 週':n+' 天'):'（今天）'),'set');toast(uiCopy('已填入「從什麼時候開始」','Start date added'))}
 else if(t.dataset.b20Vet==='range'){const to=localDate(),from=addDays(to,-(Number(t.dataset.value)-1));const f=m.querySelector('#vet-from'),e=m.querySelector('#vet-to');if(f&&e){f.value=from;e.value=to;Promise.resolve(handleAction('vetSummaryFilter')).catch(err=>toast(err.message||String(err)))}}});
/* F11 + F12 appearance live preview and stronger contrast. */
function b20ContrastKey(){return 'pawdays-contrast:'+appearanceScope()}
function b20Contrast(){try{return localStorage.getItem(b20ContrastKey())==='high'}catch(e){return false}}
const b20BaseApply=applyAppearance;
applyAppearance=function(){const r=b20BaseApply.apply(this,arguments);if(b20Contrast())document.documentElement.dataset.contrast='high';else delete document.documentElement.dataset.contrast;return r};
let b20Previewing=false;
function b20Preview(form){const mode=form.querySelector('[name=appearance_mode]')?.value,acc=form.querySelector('[name=appearance_accent]:checked')?.value,surf=form.querySelector('[name=appearance_surface]:checked')?.value,hi=form.querySelector('[data-b20-contrast]')?.checked;
 const dark=mode==='dark'||mode==='system'&&window.matchMedia?.('(prefers-color-scheme: dark)').matches,h=document.documentElement;b20Previewing=true;
 h.dataset.theme=dark?'dark':'light';if(acc)h.dataset.accent=acc;if(surf)h.dataset.surface=surf;h.style.colorScheme=dark?'dark':'light';if(hi)h.dataset.contrast='high';else delete h.dataset.contrast}
function b20AppearanceUi(form){if(form.querySelector('[data-b20-contrast]'))return;
 const l=document.createElement('label');l.className='b20-check';l.innerHTML='<input type="checkbox" data-b20-contrast'+(b20Contrast()?' checked':'')+'> '+esc(uiCopy('加強對比（文字更深、外框更明顯）','Stronger contrast (darker text, clearer outlines)'));
 const sample=document.createElement('div');sample.className='b20-sample';sample.dataset.b20Sample='';sample.setAttribute('aria-hidden','true');
 sample.innerHTML='<strong>'+esc(uiCopy('預覽','Preview'))+'</strong><span class="b20-sample-row"><span class="button">'+esc(uiCopy('主要按鈕','Primary'))+'</span><span class="button secondary">'+esc(uiCopy('次要','Secondary'))+'</span><span class="mini-button">'+esc(uiCopy('編輯','Edit'))+'</span></span><span class="caption">'+esc(uiCopy('選了就會先套用；按「取消」或關閉會還原。','Changes preview right away; closing without saving restores them.'))+'</span>';
 const submit=form.querySelector('button[type=submit]');submit?.before(l,sample)}
document.addEventListener('change',event=>{const f=event.target.closest?.('form[data-form=appearance]');if(f)b20Preview(f)});
const b20BaseClose=close;
close=function(){const r=b20BaseClose.apply(this,arguments);if(b20Previewing){b20Previewing=false;applyAppearance()}return r};
const b20BaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){
 if(form?.dataset?.form==='appearance'){const hi=form.querySelector('[data-b20-contrast]')?.checked,key=b20ContrastKey();const r=await b20BaseSubmit.call(this,form,submitter);try{if(hi)localStorage.setItem(key,'high');else localStorage.removeItem(key)}catch(e){}b20Previewing=false;applyAppearance();return r}
 return b20BaseSubmit.call(this,form,submitter)};
/* F13–F16 field helpers. */
function b20Phone(v){const raw=String(v||'').trim();if(!/^\d+$/.test(raw))return raw; /* only digits-only input; keep what the owner typed otherwise */const d=raw.replace(/\D/g,'');
 if(/^09\d{8}$/.test(d))return d.slice(0,4)+'-'+d.slice(4,7)+'-'+d.slice(7);if(/^0[2-8]\d{7,8}$/.test(d)){const a=d.startsWith('037')||d.startsWith('049')||d.startsWith('082')||d.startsWith('089')?3:2;return d.slice(0,a)+'-'+d.slice(a,d.length-4)+'-'+d.slice(-4)}return raw}
document.addEventListener('blur',event=>{const t=event.target;if(t?.matches?.('input[type=tel]')){const n=b20Phone(t.value);if(n!==t.value){t.value=n;t.dispatchEvent(new Event('input',{bubbles:true}))}}},true);
function b20Count(el){const c=el._b20Count;if(!c)return;const n=[...el.value].length,max=Number(el.maxLength);c.textContent=n+' / '+max;c.dataset.near=String(n>=max*.9)}
document.addEventListener('input',event=>{const t=event.target;if(t?.matches?.('[data-b20-counted]'))b20Count(t)});
function b20Fields(root){
 const modalEl=root.querySelector?.('.modal');if(!modalEl)return;
 for(const el of modalEl.querySelectorAll('input[type=text][maxlength]')){if(el.dataset.b20Counted!==undefined||Number(el.maxLength)<40||el.closest('[data-b20-poster]')||el.nextElementSibling?.matches?.('[data-insight-count],[data-b20-count]'))continue;el.dataset.b20Counted='';const c=document.createElement('span');c.className='b20-count';c.dataset.b20Count='';c.setAttribute('aria-hidden','true');let at=el;while(at.nextElementSibling?.matches?.('[data-recent-for]'))at=at.nextElementSibling;at.after(c);el._b20Count=c;b20Count(el)} /* placed after other helpers' chips so their "right after the field" checks still hold */
 for(const el of modalEl.querySelectorAll('input[required],select[required],textarea[required]')){const id=el.id,lab=id?modalEl.querySelector('label[for="'+CSS.escape(id)+'"]'):null;const word=uiCopy('必填','Required');if(lab&&lab.dataset.b20Req!==word)lab.dataset.b20Req=word}
 const vet=modalEl.querySelector('#care-handoff-text');if(vet&&meta.modal==='看診準備包')b20VetUi(modalEl);
 const pf=modalEl.querySelector('form[data-form=lostPoster]');if(pf)b20PosterUi(pf);
 const af=modalEl.querySelector('form[data-form=appearance]');if(af)b20AppearanceUi(af)}
document.addEventListener('keydown',event=>{const t=event.target;if(t?.matches?.('.b20-opt,.b20-pick,.b20-thumb,.b20-remove,[data-b20-vet]')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}});
const b20BasePaint=b13Paint;
b13Paint=function(root){b20BasePaint(root);try{b20Fields(document.body)}catch(e){insightReport(e)}};
(function(){if(document.getElementById('b20-styles'))return;const s=document.createElement('style');s.id='b20-styles';
 s.textContent=
  /* B1 readable batch-19 colour buttons in light and dark */
  ':root{--b19-happy:#b02f5c;--b19-calm:#2d6a43;--b19-playful:#94500f;--b19-tired:#455b8a;--b19-other:#78600c;--b19-visit:#a3402b;--b19-weight:#2b5f97;--b19-vaccine:#226d49;--b19-test:#673e9e;--b19-up:#94500f;--b19-down:#2b5f97;--b19-bad:#ad2f1f;--b20-edge:color-mix(in srgb,var(--green) 42%,var(--paper));--b20-field:color-mix(in srgb,var(--muted) 62%,var(--paper))}'+
  '[data-theme=dark]{--b19-happy:#ffbdd3;--b19-calm:#9fdcb3;--b19-playful:#ffc38a;--b19-tired:#bccbf0;--b19-other:#f3d77f;--b19-visit:#ffc6ba;--b19-weight:#a7cdf3;--b19-vaccine:#9be4bd;--b19-test:#d6bdf8;--b19-up:#ffc38a;--b19-down:#a7cdf3;--b19-bad:#ffaea6;--b20-edge:color-mix(in srgb,var(--green) 60%,var(--paper));--b20-field:color-mix(in srgb,var(--muted) 70%,var(--paper))}'+
  '[data-theme=dark] .quick-chips.quick-chips.quick-chips.quick-chips [data-insight-amount^="-"]{color:#ffc0b8}'+
  '.b19-seg-btn.b19-seg-btn{background:var(--paper);border-color:var(--b20-edge)}.b19-seg-btn.b19-seg-btn[aria-pressed=true]{background:color-mix(in srgb,currentColor 12%,var(--paper))}'+
  /* B2 pet card buttons stand out on every hero background */
  '.pet-overview .hero .mini-button.mini-button{background:var(--paper);color:var(--green);border:1.5px solid var(--green);box-shadow:none;font-weight:700;padding:9px 13px;margin:2px 4px 2px 0}'+
  /* B3 consistent, visible edges for every button style and field */
  '.button.outline.button.outline,.pet-switch.pet-switch,.account-ctl.account-ctl{border:1.5px solid var(--b20-edge)}'+
  '.button.secondary.button.secondary,.mini-button.mini-button{box-shadow:inset 0 0 0 1px var(--b20-edge)}'+
  '.panel-button.panel-button{border-color:var(--b20-edge)}'+
  '.close.close{box-shadow:inset 0 0 0 1.5px var(--b20-edge)}'+
  '.button.danger.button.danger{box-shadow:inset 0 0 0 1.5px color-mix(in srgb,var(--danger) 55%,var(--paper))}[data-theme=dark] .button.danger.button.danger{box-shadow:inset 0 0 0 1.5px #e8a18a}'+
  '.input.input{border-color:var(--b20-field)}'+
  /* B4 text contrast */
  '.eyeline.eyeline{color:color-mix(in srgb,var(--muted) 75%,var(--ink))}'+
  /* F12 stronger contrast */
  '[data-contrast=high]{--muted:color-mix(in srgb,var(--ink) 82%,var(--paper));--line:color-mix(in srgb,var(--ink) 45%,var(--paper));--b20-edge:var(--green);--b20-field:color-mix(in srgb,var(--ink) 65%,var(--paper))}'+
  '[data-contrast=high] .caption,[data-contrast=high] .smallprint{font-size:12px}'+
  /* poster, vet and field helpers */
  '.b20-seg.b20-seg{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0}.b20-opt.b20-opt{display:inline-flex;align-items:center;gap:6px;min-height:44px;min-width:44px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--b20-edge);background:var(--paper);color:var(--ink);font-weight:600;cursor:pointer}'+
  '.b20-opt[aria-pressed=true]{background:var(--action-bg,var(--green));color:var(--action-ink,#fff);border-color:var(--action-bg,var(--green))}'+
  '.b20-color.b20-color::before{content:"";width:18px;height:18px;border-radius:50%;background:var(--b20-swatch);box-shadow:0 0 0 2px var(--paper)}'+
  '.b20-album.b20-album{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:6px 0}.b20-thumb.b20-thumb{display:block;aspect-ratio:1;border-radius:12px;overflow:hidden;border:3px solid transparent;cursor:pointer;min-height:44px}.b20-thumb img{width:100%;height:100%;object-fit:cover;display:block}.b20-thumb[aria-pressed=true]{border-color:var(--green)}'+
  '.b20-album>.b20-pick{grid-column:1/-1;text-align:center}'+
  '.b20-feat.b20-feat{display:flex;align-items:center;gap:8px;margin:6px 0}.b20-feat img{width:56px;height:56px;border-radius:10px;object-fit:cover;flex-shrink:0}.b20-feat .input{flex:1;min-width:0}'+
  '.b20-row.b20-row{display:flex;flex-wrap:wrap;gap:6px}.b20-pick.b20-pick,.b20-remove.b20-remove{display:inline-flex;align-items:center;justify-content:center;min-height:44px;cursor:pointer}'+
  '.b20-check.b20-check{display:flex;align-items:center;gap:8px;min-height:44px;margin:8px 0;font-size:14px}.b20-check input{width:22px;height:22px}'+
  '.b20-count.b20-count{display:block;text-align:right;font-size:11px;color:var(--muted);margin-top:3px;font-variant-numeric:tabular-nums}.b20-count[data-near=true]{color:var(--b19-bad);font-weight:700}'+
  'label[data-b20-req]::after{content:attr(data-b20-req);display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;font-size:10px;font-weight:700;color:var(--danger);border:1px solid currentColor;vertical-align:1px}'+
  '.b20-vet.b20-vet{margin:6px 0 10px}.b20-sample.b20-sample{display:grid;gap:8px;margin:12px 0;padding:12px;border-radius:14px;background:var(--bg);border:1px solid var(--line)}.b20-sample-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.b20-sample .button{margin:0!important;pointer-events:none}.b20-sample .mini-button{pointer-events:none;display:inline-flex;align-items:center}';
 document.head.append(s)})();
/* ===== Batch 21 (11/09): faster observation entry + vet pack comparison (competitor / community follow-up) =====
   F1  「主人感覺的程度」輕微／中等／嚴重 for vomit, stool, energy (owner's view only, no scoring)
   F2  vomit 「和進食的關係」飯後 1 小時內／飯後超過 1 小時／空腹時
   F3  possible-cause quick words in the observation note (換飼料、新零食…), tap again to remove
   F4  episode timer for vomit / energy: start → stop writes 「持續約 1 分 05 秒」 into the note
   F5  time quick picks 剛剛／30 分鐘前／1 小時前／2 小時前 (date follows when it crosses midnight)
   F6  「今天已記錄」 line at the top of new observation sheets (times and family recorder) to avoid double entries
   F7  common amounts: the last 3 different amounts for this kind (and food) as one-tap chips
   F8  vet pack 「依紀錄」start-date pick: first day in the last 14 days that differed from usual
   F9  batch sheet 「都和平常一樣」 for poop/pee and vomit/energy
   F10 vet pack: comparison with the previous period of the same length (days recorded, counts)
   F11 vet pack: daily average amount for food / water when amounts were filled
   F12 live amount comparison under food / water amount (「近 7 天平均 180 mL」)
   F13 vet pack 「大字給醫生看」 full-screen large text
   F14 vet pack question quick picks appended under 【想問獸醫的問題】
   F15 lost poster reward quick picks
   F16 English labels for the new fields and the batch-20 quick picks
   B1  batch-20 vet / poster quick picks stayed Chinese in English mode; vet chips did nothing once the draft was translated
   B2  batch sheet summary said 「外觀」 for energy, which now only has a 程度 field
   B3  (found while building) chips inserted right after a number field made the batch-15 quick row render twice;
       new rows now go after the existing quick row, and a −／＋ stepper was dropped because 1／2／3／5／10 already exist
   Observation attributes are stored as the same controlled note headers as 糞便外觀, so no database change. */
const B21_SEVERITY=['輕微','中等','嚴重','不確定'],B21_MEAL=['飯後 1 小時內','飯後超過 1 小時','空腹時','不確定'];
const B21_EN={'主人感覺的程度':'Severity as you observed it','和進食的關係':'Timing relative to meals','輕微':'Mild','中等':'Moderate','嚴重':'Severe','不確定':'Not sure','飯後 1 小時內':'Within 1 hr after eating','飯後超過 1 小時':'Over 1 hr after eating','空腹時':'Empty stomach','未分類':'Not set'};
(function(){const add=(k,spec)=>{OBS_ATTRIBUTES[k]=OBS_ATTRIBUTES[k]||[];if(!OBS_ATTRIBUTES[k].some(s=>s[0]===spec[0]))OBS_ATTRIBUTES[k].push(spec)};
 add('vomit',['vomit_meal','和進食的關係',B21_MEAL]);['vomit','stool','energy'].forEach(k=>add(k,['severity','主人感覺的程度',B21_SEVERITY]))})();
const B21_CAUSES=[['換飼料','New food'],['新零食','New treat'],['吃到草','Ate grass'],['外出撿食','Picked up food outside'],['剛吃藥','Just had medicine'],['環境變化','Change at home'],['剛洗澡或美容','After bath / grooming']];
const B21_CAUSE_PREFIX=()=>uiCopy('可能相關：','Possibly related: '),B21_TIMER_PREFIX=()=>uiCopy('持續約 ','Lasted about ');
const B21_USUAL={stool:'formed',urine:'usual',vomit:'none',energy:'usual',water:'usual'};
const B21_QUESTIONS=[['檢查與費用','Tests & cost','• 需要做哪些檢查？費用大約多少？','• Which tests are needed, and roughly what will they cost?'],['洗澡散步','Bath & walks','• 這段期間可以洗澡、出門散步嗎？','• Can they have a bath or go for walks for now?'],['飲食零食','Food & treats','• 可以吃零食嗎？需要換飼料嗎？','• Are treats OK? Should the food change?'],['回診要帶','What to bring','• 下次回診要帶什麼（例如便便或尿液樣本）？','• What should I bring next time (e.g. a stool or urine sample)?'],['會不會傳染','Contagious?','• 會傳染給家裡其他毛孩或人嗎？','• Can it spread to other pets or people at home?']];
const B21_UNUSUAL={appetite:['left','refused'],water:['less','more','none'],stool:['soft','liquid','hard','none'],urine:['less','more','none'],vomit:['happened'],energy:['tired']};
function b21FirstUnusual(days=14){const to=localDate(),from=addDays(to,-(days-1));const rows=observationRows().filter(r=>r.occurred_on>=from&&r.occurred_on<=to&&(B21_UNUSUAL[r.kind]||[]).includes(r.status));
 return rows.sort((a,b)=>a.occurred_on.localeCompare(b.occurred_on)||Date.parse(a.occurred_at)-Date.parse(b.occurred_at))[0]||null}
const B21_REWARDS=[['必有重謝','Reward offered'],['感激不盡','Thank you so much'],['請來電告知，謝謝','Please call — thank you']];
function b21Ln(lines,prefix,text){ /* set (text) or remove (empty) the single line that starts with prefix */
 const i=lines.findIndex(l=>l.startsWith(prefix));if(text){if(i>=0)lines[i]=prefix+text;else lines.push(prefix+text)}else if(i>=0)lines.splice(i,1);return lines}
function b21Note(form){return form.querySelector('#observation-note')||form.elements.note}
function b21SetNote(ta,prefix,text){const lines=ta.value?ta.value.split('\n'):[];ta.value=b21Ln(lines,prefix,text).join('\n').replace(/^\n+/,'');ta.dispatchEvent(new Event('input',{bubbles:true}))}
function b21Ago(min){const d=new Date(Date.now()-min*60000);return {date:localDate(d),time:String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}}
function b21Fmt(sec){const m=Math.floor(sec/60),s=sec%60;return m?uiCopy(m+' 分 '+String(s).padStart(2,'0')+' 秒',m+' min '+s+' s'):uiCopy(s+' 秒',s+' s')}
function b21After(input,node){let at=input;while(at.nextElementSibling?.matches?.('[data-recent-for],[data-insight-dates],[data-b20-count],[data-insight-count],[data-quick-for]'))at=at.nextElementSibling;at.after(node)}
function b21Box(cls,data){const b=document.createElement('div');b.className='insight-chips b21-chips '+(cls||'');Object.entries(data||{}).forEach(([k,v])=>b.dataset[k]=v);return b}
/* F7 + F12 amounts this pet used before for the same kind (and food type for meals). */
function b21Amounts(kind,food){const rows=observationRows(kind).filter(r=>r.amount!=null&&r.amount!==''&&(!food||String(r.food_type||'')===food)),seen=[];
 for(const r of rows){const a=Number(r.amount);if(a>0&&!seen.includes(a))seen.push(a);if(seen.length>=3)break}return seen}
function b21Average(kind,food,days=7){const to=localDate(),from=addDays(to,-(days-1));const rows=observationRows(kind).filter(r=>r.occurred_on>=from&&r.occurred_on<=to&&observationAmount(r)!=null&&r.amount!==''&&(!food||String(r.food_type||'')===food));
 const byDay={};rows.forEach(r=>{byDay[r.occurred_on]=(byDay[r.occurred_on]||0)+Number(observationAmount(r))});const n=Object.keys(byDay).length;return n?{days:n,avg:Number((Object.values(byDay).reduce((s,x)=>s+x,0)/n).toFixed(1))}:null}
function b21Today(kinds,pet=currentPet()){const today=localDate();return kinds.map(k=>{const rows=observationRows(k,pet,today).filter(observationKnown);if(!rows.length)return '';
 const times=rows.slice(0,3).map(r=>{const who=meta.mode==='cloud'?recorderName(r):'';return observationTime(r)+(who?'（'+who+'）':'')});
 return uiCopy(OBSERVATIONS[k].label+' '+rows.length+' 筆：'+times.join('、')+(rows.length>3?'…':''),OBSERVATIONS[k].label+' ×'+rows.length+': '+times.join(', '))}).filter(Boolean)}
function b21LocalizeAttrs(form){if(!isEnglishUI())return;
 form.querySelectorAll('select').forEach(sel=>{const base=sel.name.replace(/_[^_]+$/,'');if(!['severity','vomit_meal'].includes(sel.name)&&!['severity','vomit_meal'].includes(base))return;
  const lab=sel.id?form.querySelector('label[for="'+CSS.escape(sel.id)+'"]'):sel.previousElementSibling;if(lab?.tagName==='LABEL'){const opt=/（可略過）|\s*\(optional\)/i,zh=lab.textContent.replace(opt,'').trim();if(B21_EN[zh])lab.textContent=B21_EN[zh]+(opt.test(lab.textContent)?' (optional)':'')}
  [...sel.options].forEach(o=>{if(B21_EN[o.textContent])o.textContent=B21_EN[o.textContent]})})}
function b21ObservationUi(form){
 if(form._b21)return;form._b21=true;const c=form._observationContext,kind=c?.kind,el=form.elements;if(!kind)return;const sheet=form.closest('.modal');
 b21LocalizeAttrs(form);
 if(!c.original){const t=b21Today([kind]);if(t.length){const p=document.createElement('p');p.className='smallprint b21-today';p.dataset.b21Today='';p.setAttribute('role','note');p.textContent=uiCopy('今天已記錄 ','Already today: ')+t.join('');(sheet?.querySelector('.observation-intro')||form).after?.(p)}}
 if(el.event_time&&!form.querySelector('[data-b21-ago]')){const box=b21Box('',{b21AgoBox:''});[[0,'剛剛','Just now'],[30,'30 分鐘前','30 min ago'],[60,'1 小時前','1 hr ago'],[120,'2 小時前','2 hr ago']].forEach(([m,z,e])=>box.append(insightChip(uiCopy(z,e),uiCopy('事件時間設為'+z,'Time: '+e),'b21Ago',String(m))));b21After(el.event_time,box)}
 if(el.amount&&!form.querySelector('[data-b21-amounts]')){const food=kind==='appetite'?String(el.food_type?.value||'').trim():'',list=b21Amounts(kind,food),unit=OBSERVATIONS[kind].unit;
  const box=b21Box('',{b21Amounts:''});list.forEach(a=>box.append(insightChip(a+' '+unit,uiCopy('份量填 '+a+' '+unit,'Amount '+a+' '+unit),'b21Amount',String(a))));
  const hint=document.createElement('p');hint.className='caption b21-hint';hint.dataset.b21Hint='';hint.setAttribute('aria-live','polite');box.append(hint);b21After(el.amount,box);b21AmountHint(form)}
 const ta=b21Note(form);
 if(ta&&['stool','vomit','appetite'].includes(kind)&&!form.querySelector('[data-b21-causes]')){const box=b21Box('',{b21Causes:''});box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('可能相關（點一下加入備註）','Possibly related (adds to notes)'));
  B21_CAUSES.forEach(([z,e])=>{const ch=insightChip(uiCopy(z,e),'','b21Cause',uiCopy(z,e));ch.setAttribute('aria-pressed','false');box.append(ch)});
  const cap=document.createElement('p');cap.className='field';cap.textContent=uiCopy('可能相關（點一下加入備註，再點一次移除）','Possibly related (tap to add, tap again to remove)');
  const lab=form.querySelector('label[for=observation-note]')||ta;lab.before(cap,box);b21CausePaint(form)}
 if(ta&&['vomit','energy'].includes(kind)&&!form.querySelector('[data-b21-timer]')){const box=b21Box('b21-timer',{b21TimerBox:''});const b=insightChip(uiCopy('⏱ 開始計時','⏱ Start timer'),uiCopy('發作時按下開始，結束時再按一次，會把持續時間寫進備註','Start when it begins, tap again when it ends; the duration goes into the notes'),'b21Timer','start');
  const cap=document.createElement('span');cap.className='caption';cap.textContent=uiCopy('發作時按一下，結束再按一次','Tap when it starts, again when it ends');box.append(b,cap);(form.querySelector('[data-b21-causes]')||form.querySelector('label[for=observation-note]')||ta).after?.(box)}}
function b21CausePaint(form){const ta=b21Note(form),line=(ta?.value.split('\n').find(l=>l.startsWith(B21_CAUSE_PREFIX()))||'').slice(B21_CAUSE_PREFIX().length).split(/、|, /).filter(Boolean);
 form.querySelectorAll('[data-b21-cause]').forEach(ch=>ch.setAttribute('aria-pressed',String(line.includes(ch.dataset.b21Cause))))}
function b21AmountHint(form){const hint=form.querySelector('[data-b21-hint]'),c=form._observationContext;if(!hint||!c)return;const el=form.elements,food=c.kind==='appetite'?String(el.food_type?.value||'').trim():'',avg=b21Average(c.kind,food),unit=OBSERVATIONS[c.kind].unit,v=Number(el.amount.value);
 hint.textContent=avg?uiCopy('近 7 天有填份量的 '+avg.days+' 天，平均每天 '+avg.avg+' '+unit+(v>0?'；這次 '+v+' '+unit:''),'Last 7 days: '+avg.avg+' '+unit+' a day on average ('+avg.days+' days filled)'+(v>0?'; this time '+v+' '+unit:'')):''}
function b21BatchUi(form){
 if(form._b21)return;form._b21=true;const b=form._batch;if(!b)return;b21LocalizeAttrs(form);
 const rows=observationBatchRows(b.group),kinds=[...new Set(rows.map(r=>r.kind))];
 const t=b21Today(kinds);if(t.length){const p=document.createElement('p');p.className='smallprint b21-today';p.dataset.b21Today='';p.setAttribute('role','note');p.textContent=uiCopy('今天已記錄 ','Already today: ')+t.join(uiCopy('；','; '));form.querySelector('.smallprint')?.after(p)}
 const time=form.elements.event_time;if(time&&!form.querySelector('[data-b21-ago-box]')){const box=b21Box('',{b21AgoBox:''});[[0,'剛剛','Just now'],[30,'30 分鐘前','30 min ago'],[60,'1 小時前','1 hr ago'],[120,'2 小時前','2 hr ago']].forEach(([m,z,e])=>box.append(insightChip(uiCopy(z,e),uiCopy('時間設為'+z,'Time: '+e),'b21Ago',String(m))));(time.closest('.time-row')||time).after(box)}
 rows.forEach(r=>{const fs=form.querySelector('[data-batch-row="'+r.key+'"]');if(!fs)return;
  const sum=fs.querySelector('details.batch-more>summary');if(sum&&r.kind==='energy')sum.textContent=sum.textContent.replace('外觀',uiCopy('程度','how bad'));
  const amt=fs.querySelector('[name="amt_'+r.key+'"]');if(amt&&!fs.querySelector('[data-b21-amounts]')){const list=b21Amounts(r.kind,r.food||'');if(list.length){const box=b21Box('',{b21Amounts:''});list.forEach(a=>box.append(insightChip(a+' '+OBSERVATIONS[r.kind].unit,'','b21Amount',String(a))));b21After(amt,box)}}});
 if(['elimination','vomit'].includes(b.group)&&!form.querySelector('[data-b21-usual]')){const usual=rows.filter(r=>B21_USUAL[r.kind]);if(usual.length){const box=b21Box('b21-usual',{b21UsualBox:''});
  box.append(insightChip(uiCopy('✓ 都和平常一樣','✓ All as usual'),uiCopy('把'+usual.map(r=>OBSERVATIONS[r.kind].label).join('、')+'都選成平常的狀態（還要按儲存）','Mark all as usual (you still need to save)'),'b21Usual','1'));
  form.querySelector('[data-action=observationBatchRepeat]')?.before(box)}}}
document.addEventListener('click',event=>{
 const t=event.target.closest?.('[data-b21-ago],[data-b21-amount],[data-b21-cause],[data-b21-timer],[data-b21-usual]');if(!t)return;const form=t.closest('form');if(!form)return;event.preventDefault();const el=form.elements;
 if(t.dataset.b21Ago!==undefined){const {date,time}=b21Ago(Number(t.dataset.b21Ago));if(el.event_time)b19Set(el.event_time,time);if(el.occurred_on&&!el.occurred_on.readOnly&&el.occurred_on.value!==date)b19Set(el.occurred_on,date);return}
 if(t.dataset.b21Amount!==undefined){const input=t.closest('[data-batch-row]')?.querySelector('[name^=amt_]')||el.amount;if(input){b19Set(input,t.dataset.b21Amount);b21AmountHint(form)}return}
 if(t.dataset.b21Cause!==undefined){const ta=b21Note(form);if(!ta)return;const pre=B21_CAUSE_PREFIX(),sep=uiCopy('、',', '),cur=(ta.value.split('\n').find(l=>l.startsWith(pre))||'').slice(pre.length).split(/、|, /).filter(Boolean),w=t.dataset.b21Cause,next=cur.includes(w)?cur.filter(x=>x!==w):[...cur,w];
  const joined=next.join(sep);if((ta.value.length+w.length+pre.length)>Number(ta.maxLength||2000)){toast(uiCopy('備註已接近字數上限','Notes are almost full'),'warning');return}b21SetNote(ta,pre,joined);b21CausePaint(form);return}
 if(t.dataset.b21Timer!==undefined){const ta=b21Note(form);if(!ta)return;
  if(!form._b21Timer){const start=Date.now();form._b21Timer={start,id:setInterval(()=>{if(!form.isConnected){clearInterval(form._b21Timer?.id);form._b21Timer=null;return}t.textContent=uiCopy('⏹ 結束計時 ','⏹ Stop ')+b21Fmt(Math.round((Date.now()-start)/1000))},1000)};t.dataset.b21Timer='stop';t.setAttribute('aria-pressed','true');t.textContent=uiCopy('⏹ 結束計時 0 秒','⏹ Stop 0 s');
   const now=b21Ago(0);if(el.event_time&&!c21Edited(form))b19Set(el.event_time,now.time);return}
  const sec=Math.max(1,Math.round((Date.now()-form._b21Timer.start)/1000));clearInterval(form._b21Timer.id);form._b21Timer=null;t.dataset.b21Timer='start';t.setAttribute('aria-pressed','false');t.textContent=uiCopy('⏱ 重新計時','⏱ Time again');
  b21SetNote(ta,B21_TIMER_PREFIX(),b21Fmt(sec));toast(uiCopy('已把「持續約 '+b21Fmt(sec)+'」寫進備註','Added "lasted about '+b21Fmt(sec)+'" to notes'));return}
 if(t.dataset.b21Usual!==undefined){const b=form._batch;if(!b)return;const done=[];
  for(const r of observationBatchRows(b.group)){const v=B21_USUAL[r.kind];if(!v)continue;const radio=form.querySelector('input[name="st_'+r.key+'"][value="'+v+'"]');if(!radio)continue;if(b.chips[radio.name]!==v)radio.click();done.push(OBSERVATIONS[r.kind].label+' '+(radio.nextElementSibling?.textContent||''))}
  toast(uiCopy('已選：'+done.join('、')+'（還沒儲存）','Selected: all as usual (not saved yet)'))}});
function c21Edited(form){return !!form._observationContext?.original}
document.addEventListener('input',event=>{const t=event.target,form=t?.form;if(!form)return;if(form.dataset.form==='observation'){if(t.name==='amount'||t.name==='food_type')b21AmountHint(form);if(t.id==='observation-note')b21CausePaint(form)}});
/* F10 + F11 vet pack: compare with the previous period and show the daily average amount. */
const b21BaseBrief=observationBriefLines;
observationBriefLines=function(from=addDays(localDate(),-6),to=localDate()){
 const out=b21BaseBrief(from,to);if(!observationsReady())return out;
 try{const total=dayNumber(to)-dayNumber(from)+1,pFrom=addDays(from,-total),pTo=addDays(from,-1);
  const inRange=(a,b)=>observationRows().filter(r=>r.occurred_on>=a&&r.occurred_on<=b);const cur=inRange(from,to),prev=inRange(pFrom,pTo);
  const stats=(rows,kind)=>{const rs=rows.filter(r=>r.kind===kind),spec=OBSERVATIONS[kind],known=rs.filter(observationKnown);const days=new Set(rs.map(r=>r.occurred_on)).size;
   const withCount=spec.count?known.filter(r=>r.event_count!=null&&r.event_count!==''):[];const count=withCount.reduce((s,r)=>s+Number(r.event_count||0),0);
   const amt={};known.filter(r=>r.amount!=null&&r.amount!=='').forEach(r=>{amt[r.occurred_on]=(amt[r.occurred_on]||0)+Number(r.amount)});const ad=Object.keys(amt).length;
   return {n:rs.length,days,count,hasCount:withCount.length>0,amountDays:ad,avg:ad?Number((Object.values(amt).reduce((s,x)=>s+x,0)/ad).toFixed(1)):null}};
  Object.entries(OBSERVATIONS).forEach(([kind,spec])=>{const i=out.findIndex(l=>l.startsWith('• '+spec.label+'（'));if(i<0)return;const a=stats(cur,kind),b=stats(prev,kind),add=[];
   if(a.avg!=null)add.push('　'+uiCopy('有填份量的 '+a.amountDays+' 天，平均每天 '+a.avg+' '+spec.unit+(b.avg!=null?'（前 '+total+' 天 '+b.avg+' '+spec.unit+'）':''),'Average '+a.avg+' '+spec.unit+' a day over '+a.amountDays+' days'+(b.avg!=null?' (previous '+total+' days: '+b.avg+' '+spec.unit+')':'')));
   if(b.n)add.push('　'+uiCopy('比前 '+total+' 天（'+shortMd(pFrom)+'–'+shortMd(pTo)+'）：有記錄 '+b.days+' → '+a.days+' 天'+(spec.count&&a.hasCount&&b.hasCount?'，共 '+b.count+' → '+a.count+' 次':''),'vs previous '+total+' days: '+b.days+' → '+a.days+' days recorded'+(spec.count&&a.hasCount&&b.hasCount?', '+b.count+' → '+a.count+' times':'')));
   if(add.length)out.splice(i+1,0,...add)});
  return out}catch(e){insightReport(e);return out}};
/* F13 + F14 vet pack big text and question picks. */
function b21VetUi(modalEl){const ta=modalEl.querySelector('#care-handoff-text');if(!ta||modalEl.querySelector('[data-b21-vet]'))return;
 const box=document.createElement('div');box.className='b21-vet';box.dataset.b21Vet='';
 const big=document.createElement('div');big.className='b21-row';big.append(b20Span(uiCopy('🔍 大字給醫生看','🔍 Large text for the vet'),{b21Big:'1'},'button secondary b21-big-open'));
 const q=document.createElement('p');q.className='field';q.textContent=uiCopy('想問獸醫的問題（點一下加入）','Questions for the vet (tap to add)');
 const qs=document.createElement('div');qs.className='insight-chips';B21_QUESTIONS.forEach((x,i)=>qs.append(b20Span(uiCopy(x[0],x[1]),{b21Question:String(i)})));
 const first=b21FirstUnusual();if(first){const d=first.occurred_on,what=OBSERVATIONS[first.kind].label+' '+observationStatus(first);const since=modalEl.querySelector('[data-b20-vet=since]')?.parentElement;
  const ch=b20Span(uiCopy('依紀錄：'+b20Weekday(d)+' '+shortMd(d)+'（'+what+'）','From records: '+insDay(d)),{b21Since:d,b21What:what});ch.title=uiCopy('最近 14 天第一次和平常不同的紀錄','First record in 14 days that differed from usual');if(since)since.append(ch);else box.append(ch)}
 box.append(big,q,qs);ta.after(box)}
function b21Big(text){document.querySelector('[data-b21-big-view]')?.remove();const v=document.createElement('div');v.className='b21-big';v.dataset.b21BigView='';v.setAttribute('role','dialog');v.setAttribute('aria-modal','true');v.setAttribute('aria-label',uiCopy('大字檢視','Large text view'));
 const bar=document.createElement('div');bar.className='b21-big-bar';const close=b20Span(uiCopy('✕ 關閉','✕ Close'),{b21BigClose:'1'},'button secondary b21-big-close');bar.append(close);
 const pre=document.createElement('div');pre.className='b21-big-text';pre.textContent=text;v.append(bar,pre);document.body.append(v);close.focus()}
document.addEventListener('click',event=>{const t=event.target.closest?.('[data-b21-big],[data-b21-big-close],[data-b21-question],[data-b21-reward],[data-b21-since]');if(!t)return;event.preventDefault();
 if(t.dataset.b21BigClose){t.closest('[data-b21-big-view]')?.remove();document.querySelector('.b21-big-open')?.focus();return}
 if(t.dataset.b21Reward!==undefined){const f=t.closest('form'),r=f?.querySelector('[name=lost_reward]');if(r){b19Set(r,t.dataset.b21Reward)}return}
 const m=t.closest('.modal'),ta=m?.querySelector('#care-handoff-text');if(!ta)return;
 if(t.dataset.b21Big){b21Big(ta.value);return}
 if(t.dataset.b21Since){const d=t.dataset.b21Since,n=dayNumber(localDate())-dayNumber(d);b20SetLine(ta,'• 從什麼時候開始：',b20Weekday(d)+' '+shortMd(d)+(n?uiCopy(' 起，約 '+n+' 天（第一次：'+t.dataset.b21What+'）',', about '+n+' days (first: '+t.dataset.b21What+')'):uiCopy('（今天第一次：'+t.dataset.b21What+'）',' (today, first: '+t.dataset.b21What+')')),'set');toast(uiCopy('已依紀錄填入開始日','Start date filled from records'));return}
 const q=B21_QUESTIONS[Number(t.dataset.b21Question)];if(!q)return;const line=uiCopy(q[2],q[3]);const lines=ta.value.split('\n');if(lines.includes(line)){toast(uiCopy('這個問題已經在清單裡','Already in the list'));return}
 const h=lines.findIndex(l=>/^【(想問獸醫的問題|Questions for the vet)/.test(l));let at=lines.length;if(h>=0){at=h+1;while(at<lines.length&&lines[at].startsWith('•'))at++}
 lines.splice(at,0,line);ta.value=lines.join('\n');ta.dispatchEvent(new Event('input',{bubbles:true}));toast(uiCopy('已加入問題','Question added'))});
document.addEventListener('keydown',event=>{if(event.key==='Escape'){const v=document.querySelector('[data-b21-big-view]');if(v){event.preventDefault();event.stopImmediatePropagation();v.remove();document.querySelector('.b21-big-open')?.focus()}}
 const t=event.target;if(t?.matches?.('[data-b21-big],[data-b21-big-close],[data-b21-question],[data-b21-reward],[data-b21-since]')&&(event.key==='Enter'||event.key===' ')){event.preventDefault();t.click()}},true);
/* F15 poster reward picks + B1 English for batch-20 quick picks. */
const B20_EN_WORDS={'有戴項圈':'Wearing a collar','有晶片':'Microchipped','已結紮':'Neutered','怕生，請勿追趕':'Shy — please do not chase','請勿餵食':'Please do not feed','親人':'Friendly','膽小會躲起來':'Timid, may hide'};
const B20_EN_VET={'食慾變差':'Eating less','嘔吐':'Vomiting','拉肚子':'Diarrhea','便秘':'Constipation','精神差':'Low energy','咳嗽':'Coughing','皮膚癢':'Itchy skin','走路怪怪的':'Walking oddly','喝水變多':'Drinking more','體重變化':'Weight change','今天':'Today','昨天':'Yesterday','3 天前':'3 days ago','1 週前':'1 week ago','近 3 天':'Last 3 days','近 7 天':'Last 7 days','近 14 天':'Last 14 days','紅':'Red','橘':'Orange','藍':'Blue','綠':'Green','深灰':'Charcoal'};
function b21English(modalEl){if(!isEnglishUI())return;
 modalEl.querySelectorAll('[data-b20-word]').forEach(s=>{const en=B20_EN_WORDS[s.dataset.b20Word];if(en){s.textContent=en;s.dataset.b20Word=en}});
 modalEl.querySelectorAll('[data-b20-vet],[data-b20-color]').forEach(s=>{const zh=s.textContent;if(B20_EN_VET[zh]){s.textContent=B20_EN_VET[zh];if(s.dataset.b20Vet==='word')s.dataset.value=B20_EN_VET[zh]}})}
/* B1: once the English layer translates the vet draft, the batch-20 prefixes are English; match both. */
const b21BaseSetLine=b20SetLine;
b20SetLine=function(ta,prefix,text,mode){if(b21BaseSetLine(ta,prefix,text,mode))return true;
 const en={'• 主要狀況：':['• Main concern:','• Main concern: ','• Main problem:'],'• 從什麼時候開始：':['• Since when:','• Started:','• Since:']}[prefix]||[];
 const lines=ta.value.split('\n');for(const p of en){const i=lines.findIndex(l=>l.startsWith(p));if(i>=0){const cur=lines[i].slice(p.length).trim();lines[i]=p.replace(/\s*$/,' ')+(mode==='add'?(cur&&!cur.split(/、|, /).includes(text)?cur+', '+text:cur||text):text);ta.value=lines.join('\n');ta.dispatchEvent(new Event('input',{bubbles:true}));return true}}
 lines.push(uiCopy(prefix,(en[0]||prefix).replace(/\s*$/,' '))+text);ta.value=lines.join('\n');ta.dispatchEvent(new Event('input',{bubbles:true}));return true};
function b21PosterUi(form){const r=form.querySelector('[name=lost_reward]');if(!r||form.querySelector('[data-b21-rewards]'))return;const box=b21Box('',{b21Rewards:''});B21_REWARDS.forEach(([z,e])=>box.append(b20Span(uiCopy(z,e),{b21Reward:uiCopy(z,e)})));b21After(r,box)}
function b21Fields(root){const modalEl=root.querySelector?.('.modal');if(!modalEl)return;
 const of=modalEl.querySelector('form[data-form=observation]');if(of)b21ObservationUi(of);
 const bf=modalEl.querySelector('form[data-form=observationBatch]');if(bf)b21BatchUi(bf);
 if(modalEl.querySelector('#care-handoff-text')&&meta.modal==='看診準備包')b21VetUi(modalEl);
 const pf=modalEl.querySelector('form[data-form=lostPoster]');if(pf)b21PosterUi(pf);
 b21English(modalEl)}
const b21BasePaint=b13Paint;
b13Paint=function(root){b21BasePaint(root);try{b21Fields(document.body)}catch(e){insightReport(e)}};
const b21BaseClose=close;
close=function(){document.querySelector('[data-b21-big-view]')?.remove();return b21BaseClose.apply(this,arguments)};
(function(){if(document.getElementById('b21-styles'))return;const s=document.createElement('style');s.id='b21-styles';
 s.textContent=
  '.b21-chips.b21-chips{margin:4px 0 8px}.b21-today.b21-today{margin:6px 0 8px;padding:8px 10px;border-radius:12px;background:color-mix(in srgb,var(--green) 10%,var(--paper));border:1px solid var(--b20-edge,var(--line));color:var(--ink)}'+
  '.b21-hint.b21-hint{flex-basis:100%;margin:2px 0 0;color:var(--muted)}'+
    '.b21-chips [aria-pressed=true]{background:var(--action-bg,var(--green));color:var(--action-ink,#fff)}'+
  '.b21-timer.b21-timer{align-items:center}.b21-timer .insight-chip{min-height:44px;font-weight:700;font-variant-numeric:tabular-nums}'+
  '.b21-usual.b21-usual .insight-chip{min-height:44px;font-weight:700}'+
  '.b21-vet.b21-vet{margin:8px 0}.b21-row.b21-row{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 8px}.b21-big-open.b21-big-open{display:inline-flex;align-items:center;justify-content:center;min-height:44px;cursor:pointer;margin:0}'+
  '.b21-big.b21-big{position:fixed;inset:0;z-index:2147483000;background:var(--paper);color:var(--ink);display:flex;flex-direction:column;padding:max(12px,env(safe-area-inset-top)) 16px max(16px,env(safe-area-inset-bottom))}'+
  '.b21-big-bar.b21-big-bar{display:flex;justify-content:flex-end;padding-bottom:8px;border-bottom:1px solid var(--line)}.b21-big-close.b21-big-close{display:inline-flex;align-items:center;min-height:44px;min-width:44px;cursor:pointer;margin:0}'+
  '.b21-big-text.b21-big-text{flex:1;overflow:auto;white-space:pre-wrap;word-break:break-word;font-size:22px;line-height:1.6;padding-top:10px;-webkit-overflow-scrolling:touch}';
 document.head.append(s)})();
/* ===== Button & layout system v1 (11/09 owner screenshots; spec docs/CLAUDE_BUTTON_SYSTEM_20261109.md) =====
   Four button levels (filled / tinted+outlined / tool tile / text link); never a frame and an underline on one control;
   2px ink lines only for keyboard focus (kept as is); segmented switches fully filled with equal columns; tab bar without frames;
   health tools grouped into one framed panel per group (title, 3-column cells split by thin lines); 「用藥紀錄明細」 renamed 「看吃藥紀錄 ›」.
   Overrides the 2px ink list in style.css MARKET_UI_A11Y_20261109 with a higher-specificity rule until GPT folds it in. */
const CL_TOOLS_TOP=['vetSummary','careHandoff','petDocuments','visitOverview','weeklyReview','recordSearch'];
const CL_TOOLS_OBS=['trackerSettings','healthAssessment','observationTrends'];
const CL_PANELS={top:{title:['看診與整理','Vet visits & records']},obs:{title:['觀察工具','Observation tools'],lead:'recordRecommendations'}};
/* 11/09 owner follow-up: one framed panel per group with a small title, cells separated by thin lines (no frame per cell). */
function clTiles(scope,actions,key){
 if(!scope||scope.querySelector(':scope [data-cl-tools="'+key+'"]'))return;
 const btns=actions.map(a=>scope.querySelector(':scope [data-action="'+a+'"]:not([data-cl-tile])')).filter(b=>b&&!b.closest('.modal'));if(btns.length<3)return;
 const conf=CL_PANELS[key]||{},tidy=from=>{if(from&&from!==scope&&from.matches('.two-buttons')&&!from.children.length)from.remove()};
 const panel=document.createElement('div');panel.className='cl-panel';panel.dataset.clTools=key;panel.setAttribute('role','group');
 if(conf.title){const h=document.createElement('div');h.className='cl-panel-title';h.id='cl-panel-'+key;h.textContent=uiCopy(conf.title[0],conf.title[1]);panel.setAttribute('aria-labelledby',h.id);panel.append(h)}
 const grid=document.createElement('div');grid.className='cl-tools';
 const first=btns[0],host=first.parentElement.matches('.two-buttons')?first.parentElement:first;host.before(panel);
 const lead=conf.lead&&scope.querySelector(':scope [data-action="'+conf.lead+'"]');
 if(lead&&!lead.closest('.modal')){const from=lead.parentElement;lead.classList.add('cl-row');lead.classList.remove('wide');panel.append(lead);tidy(from)}
 panel.append(grid);
 for(const b of btns){const from=b.parentElement;b.dataset.clTile='';b.classList.add('cl-tile');b.classList.remove('wide');
  const lead=b.firstChild;if(lead?.nodeType===3&&!b.querySelector('.cl-ic')){const m=lead.nodeValue.match(/^\s*((?:\p{Extended_Pictographic}|[＋+★])[\uFE0F\u200D\p{Extended_Pictographic}]*)\s*/u);if(m){lead.nodeValue=lead.nodeValue.slice(m[0].length);const ic=document.createElement('span');ic.className='cl-ic';ic.textContent=m[1]+' ';b.insertBefore(ic,lead)}}
  const t=[...b.childNodes].find(n=>n.nodeType===3&&n.nodeValue.trim());if(t&&t.nodeValue.includes(' · ')&&!b.querySelector('.cl-sub')){const [main,...rest]=t.nodeValue.split(' · ');t.nodeValue=main;const sub=document.createElement('span');sub.className='cl-sub';const sep=document.createElement('span');sep.className='cl-sr';sep.textContent=' · ';sub.append(sep,rest.join(' · '));b.insertBefore(sub,t.nextSibling)}
  grid.append(b);tidy(from)}}
function clPaint(){const s=document.getElementById('screen');if(!s)return;
 if(meta.tab==='health'){clTiles(s.querySelector('.body-area')||s,CL_TOOLS_TOP,'top');clTiles(s.querySelector('section.daily-observations')||s,CL_TOOLS_OBS,'obs')}
 /* 11/10: the same observation tools on home get the same tiles (owner: fix every place of the same kind). */
 else if(meta.tab==='home'){const o=s.querySelector('section.daily-observations');if(o)clTiles(o,CL_TOOLS_OBS,'obs')}
 s.querySelectorAll('[data-action=medDoseHistory].dose-history-link:not([data-cl-named])').forEach(b=>{b.dataset.clNamed='';b.textContent=uiCopy('看吃藥紀錄 ›','Dose history ›')})}
const clBasePaint=b13Paint;
b13Paint=function(root){clBasePaint(root);try{clPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('cl-btn-v1'))return;const s=document.createElement('style');s.id='cl-btn-v1';
 const E='var(--btn-edge)',T='var(--btn-tint)';
 s.textContent=
  ':root{--btn-edge:var(--green);--btn-tint:color-mix(in srgb,var(--green) 9%,var(--paper))}'+
  /* tinted + outlined: one 1.5px accent frame, no extra inset ring */
  ':root:root :is(.button.outline,.button.secondary,.button.reminder-button,.mini-button,.mini-link.reminder-button):not(.danger):not(.record-delete):not(.dose-check):not(.routine-check):not(.task-state):not(.cl-tile):not(.cl-row){border:1px solid '+E+'!important;box-shadow:0 1px 2px #10251f0f!important;font-weight:600}'+
  ':root:root .button.outline:not(.danger):not(.record-delete):not(.cl-tile):not(.cl-row){background:'+T+';color:var(--green)}'+
  ':root:root .mini-link.reminder-button{text-decoration:none;padding:8px 12px;border-radius:12px}'+
  /* text links: underline only, no frame */
  ':root:root .mini-link:not(.reminder-button):not(.record-delete){border:0!important;background:none!important;box-shadow:none!important;color:var(--green);font-weight:700;padding:10px 4px;border-radius:8px}'+
  /* segmented switches: one track, equal columns, the chosen segment fully filled */
  '.segmented.segmented{display:grid;grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:4px;padding:4px;border-radius:14px;background:'+T+';border:1px solid '+E+';align-items:stretch}'+
  ':root:root .segmented button{border:0!important;box-shadow:none!important;background:transparent;color:var(--green);border-radius:10px;min-height:44px;margin:0;padding:8px 6px;line-height:1.25}'+
  ':root:root .segmented button.on,:root:root .segmented button[aria-checked=true],:root:root .segmented button[aria-pressed=true]{background:var(--action-bg,var(--green))!important;color:var(--action-ink,#fff)!important;box-shadow:none!important}'+
  /* tab bar: no frames, tinted pill for the current tab */
  ':root:root .tabbar button{border:0!important;box-shadow:none!important;background:none;border-radius:16px}'+
  ':root:root .tabbar button.selected{background-image:linear-gradient('+T+','+T+');color:var(--green)}'+
  /* disclosure rows: accent frame (>=3:1), not a black box */
  ':root:root summary{border:1px solid '+E+'!important;background:'+T+';border-radius:12px;min-height:48px;padding-block:10px}'+
  /* tool panels: one accent frame per group, small title, cells split by thin lines, no frame per cell */
  ':root{--cl-div:color-mix(in srgb,var(--green) 24%,var(--paper))}'+
  '.cl-panel.cl-panel{margin:12px 0 16px;border:1px solid '+E+';border-radius:16px;overflow:hidden;background:var(--paper)}'+
  '.cl-panel-title{padding:10px 14px 8px;font-size:13px;font-weight:800;letter-spacing:.02em;color:var(--muted)}'+
  ':root:root:root .cl-panel .button.cl-row{display:block;width:calc(100% - 24px);margin:0 12px 12px;min-height:46px;border:0!important;box-shadow:none!important;background:var(--action-bg,var(--green));color:var(--action-ink,#fff);border-radius:12px;font-size:15px}'+
  '.cl-panel .cl-tools.cl-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;margin:0;background:var(--cl-div);border-top:1px solid var(--cl-div)}'+
  ':root:root:root .cl-panel .button.cl-tile{width:auto;margin:0;min-height:68px;padding:10px 6px;border:0!important;box-shadow:none!important;border-radius:0;background:var(--paper);color:var(--green);font-size:14px;line-height:1.3;white-space:normal;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow-wrap:anywhere}'+
  ':root:root .cl-panel .button.cl-tile:active{background:'+T+'}'+
  '.cl-panel .cl-tile:focus-visible,.cl-panel .cl-row:focus-visible{outline-offset:-4px}'+
  '.cl-tools>.cl-tile:last-child:nth-child(3n+1){grid-column:1/-1}.cl-tools>.cl-tile:last-child:nth-child(3n+2){grid-column:span 2}'+
  '.cl-sr.cl-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'+
  '.cl-tile .cl-ic{display:block;font-size:20px;line-height:1.1;margin-bottom:3px}'+
  '.cl-tile .cl-sub{display:block;font-size:11px;font-weight:600;color:var(--muted);margin-top:2px}'+
  '@media(max-width:340px){.cl-panel .cl-tools.cl-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.cl-tools>.cl-tile:last-child:nth-child(n){grid-column:auto}.cl-tools>.cl-tile:last-child:nth-child(2n+1){grid-column:1/-1}}';
 document.head.append(s)})();
/* ======================= Claude batch 22 (2026-11-09): supplies and restock =======================
   Competitor/community gap #20: food, litter, medicine and flea products with an opened date and an
   estimated number of days; shows days left, learns the real interval from past refills, copies a
   shopping list and exports a run-out reminder (.ics). Stored per pet in pets.profile_details.supplies,
   so it follows the existing cloud row and ZIP backup; no new table and no SQL. Memorial pets get no tile. */
const SUP_MAX=20,SUP_KINDS={food:['🍚','飼料／食物','Food'],litter:['🧻','貓砂／尿布墊','Litter & pads'],med:['💊','藥品','Medicine'],supp:['🌿','保健品','Supplements'],treat:['🍪','零食','Treats'],flea:['🛡️','除蚤／驅蟲','Flea & worm'],other:['📦','其他','Other']};
const SUP_REMIND=[0,3,7,14,30];
const SUP_PRESETS=[['乾飼料','Dry food','food',30],['罐頭／濕食','Wet food','food',14],['貓砂','Cat litter','litter',21],['尿布墊','Pee pads','litter',30],['除蚤滴劑','Flea drops','flea',30],['心絲蟲藥','Heartworm pills','flea',30],['零食','Treats','treat',20]];
function supValid(s){return s&&typeof s==='object'&&typeof s.id==='string'&&/^[\w-]{1,40}$/.test(s.id)&&typeof s.name==='string'&&s.name.trim()&&s.name.length<=40&&Object.hasOwn(SUP_KINDS,s.kind)&&validDate(s.opened_on)&&Number.isInteger(s.days)&&s.days>=1&&s.days<=365&&(s.expires_on==null||s.expires_on===''||validDate(s.expires_on))&&(s.remind==null||typeof s.remind==='boolean')&&(s.remind_days==null||SUP_REMIND.includes(s.remind_days))}
function supList(p=currentPet()){const v=p?.profile_details?.supplies;return Array.isArray(v)?v.filter(supValid).slice(0,SUP_MAX).map(s=>({...s,history:Array.isArray(s.history)?s.history.filter(validDate).slice(-6):[]})):[]}
function supLeft(s,today=localDate()){return s.days-(dayNumber(today)-dayNumber(s.opened_on))}
function supState(s){const l=supLeft(s);return l<=0?'out':l<=7?'soon':'ok'}
/* Expiry date (optional): days until the date printed on the pack. Separate from "runs out", which is estimated from the opened date. */
function supExpLeft(s,today=localDate()){return s?.expires_on&&validDate(s.expires_on)?dayNumber(s.expires_on)-dayNumber(today):null}
function supExpState(s){const l=supExpLeft(s);return l===null?'none':l<0?'expired':l<=7?'soon':'ok'}
function supExpCount(l){return l<0?uiCopy('已過期 '+(-l)+' 天','expired '+(-l)+(-l===1?' day':' days')+' ago'):l===0?uiCopy('今天到期','expires today'):uiCopy('還有 '+l+' 天',l+(l===1?' day':' days')+' left')}
function supExpText(s){const l=supExpLeft(s);return l===null?'':uiCopy('有效期限 '+s.expires_on+'・','Expires '+s.expires_on+' · ')+supExpCount(l)}
function supRemindDays(s){return SUP_REMIND.includes(s?.remind_days)?s.remind_days:7}
function supRemindLabel(n){return n?uiCopy('到期前 '+n+' 天提醒',n+(n===1?' day':' days')+' before'):uiCopy('到期當天提醒','On the day')}
/* Items that need a look: expired or expiring within 7 days, or running low. */
function supAttention(p){return supList(p).filter(s=>supState(s)!=='ok'||['expired','soon'].includes(supExpState(s)))}
/* Reminder window: the owner switched the reminder on and the expiry is within the chosen days (or already past, for up to 30 days). */
function supReminders(p=currentPet()){if(!p||isMemorialPet(p))return [];return supList(p).filter(s=>s.remind&&supExpLeft(s)!==null&&supExpLeft(s)<=supRemindDays(s)&&supExpLeft(s)>=-30).sort((a,b)=>supExpLeft(a)-supExpLeft(b))}
function supRank(s){const e=supExpLeft(s);return Math.min(supLeft(s),e===null?Infinity:e)}
/* For 近期待辦: the nearest expiry among items with the reminder on. */
function supNextExpiry(pet){if(!pet||isMemorialPet(pet))return null;const s=supList(pet).filter(x=>x.remind&&supExpLeft(x)!==null&&supExpLeft(x)>=-30).sort((a,b)=>supExpLeft(a)-supExpLeft(b))[0];return s?{e:supExpState(s)==='expired'?'⛔':supExpState(s)==='soon'?'⚠️':'🛒',label:s.name,when:supExpText(s),action:'supplyOpen'}:null}
/* Median of the gaps between refills; null until two full cycles exist. */
function supLearned(s){const d=[...s.history,s.opened_on].sort(),gaps=[];for(let i=1;i<d.length;i++){const g=dayNumber(d[i])-dayNumber(d[i-1]);if(g>=1&&g<=365)gaps.push(g)}if(gaps.length<2)return null;gaps.sort((a,b)=>a-b);const m=gaps.length>>1;return gaps.length%2?gaps[m]:Math.round((gaps[m-1]+gaps[m])/2)}
function supDue(p){return supList(p).filter(s=>supState(s)!=='ok')}
function supLeftText(s){const l=supLeft(s);return l<=0?uiCopy(l===0?'今天用完':'已超過 '+(-l)+' 天',l===0?'Runs out today':(-l)+(-l===1?' day':' days')+' past'):uiCopy('剩 '+l+' 天','~'+l+(l===1?' day':' days')+' left')}
async function supSave(petId,list,message){const p=currentPet();if(!p||p.id!==petId)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 if(isMemorialPet(p))throw Error(uiCopy('紀念模式不記錄補貨','Restock tracking is off in memorial mode'));
 const row=await write('pets',{profile_details:{...(p.profile_details||{}),supplies:list}},'update',p.id);if(!row)return false;await afterWrite(message);return true}
function supExpLine(s){const e=supExpState(s);if(e==='none')return '';const l=supExpLeft(s),runOut=addDays(s.opened_on,s.days);
 return '<p class="sup-exp" data-exp="'+e+'"><span aria-hidden="true">'+({expired:'⛔',soon:'⚠️',ok:'📅'}[e])+'</span> '+esc(supExpText(s))+'</p>'+(s.remind?'<p class="caption sup-remind">🔔 '+esc(supRemindLabel(supRemindDays(s)))+'</p>':'')+
  (l>=0&&runOut>s.expires_on?'<p class="caption sup-exp-warn">'+esc(uiCopy('可能用不完就到期（預估 '+runOut+' 才用完）','May expire before it is used up (estimated to run out '+runOut+')'))+'</p>':'')}
function supRow(s){const st=supState(s),ex=supExpState(s),k=SUP_KINDS[s.kind],pct=Math.max(0,Math.min(100,Math.round(supLeft(s)/s.days*100))),learn=supLearned(s);
 /* The pill shows the more urgent of "runs out" and "expires": expired > restock now > expiring > running low > enough. */
 const [pillState,label]=ex==='expired'?['out',uiCopy('已過期','Expired')]:st==='out'?['out',uiCopy('需要補貨','Restock now')]:ex==='soon'?['soon',uiCopy('快過期','Expiring')]:st==='soon'?['soon',uiCopy('快用完','Running low')]:['ok',uiCopy('足夠','Enough')];
 return '<li class="sup-item" data-sup="'+esc(s.id)+'" data-state="'+st+'" data-exp="'+supExpState(s)+'"><div class="sup-head"><span class="sup-name">'+k[0]+' '+esc(s.name)+'</span><span class="sup-pill" data-state="'+pillState+'">'+esc(label)+'</span></div>'+
  '<div class="sup-bar" role="img" aria-label="'+esc(supLeftText(s))+'"><span style="width:'+pct+'%"></span></div>'+
  '<p class="caption">'+esc(supLeftText(s))+' · '+esc(uiCopy('開封 '+s.opened_on+'，預估 '+s.days+' 天','Opened '+s.opened_on+', lasts ~'+s.days+' days'))+'</p>'+supExpLine(s)+
  (learn&&Math.abs(learn-s.days)>=2?'<p class="caption sup-learn">'+esc(uiCopy('依最近補貨，實際約 '+learn+' 天用完','Recent refills last about '+learn+' days'))+' <button type="button" class="mini-link" data-action="supplyUseLearned" data-id="'+esc(s.id)+'">'+esc(uiCopy('改用 '+learn+' 天','Use '+learn+' days'))+'</button></p>':'')+
  '<div class="sup-actions"><button type="button" class="button'+(st==='ok'?' outline':'')+'" data-action="supplyRefill" data-id="'+esc(s.id)+'">'+esc(uiCopy('✓ 今天補貨了','✓ Restocked today'))+'</button>'+
  '<button type="button" class="mini-link" data-action="supplyEdit" data-id="'+esc(s.id)+'">'+esc(uiCopy('編輯','Edit'))+'</button>'+
  '<button type="button" class="mini-link" data-action="supplyIcs" data-id="'+esc(s.id)+'">'+esc(uiCopy('用完日加到行事曆','Run-out date to calendar'))+'</button>'+
  (s.expires_on?'<button type="button" class="mini-link" data-action="supplyExpIcs" data-id="'+esc(s.id)+'">'+esc(uiCopy('到期日加到行事曆','Expiry date to calendar'))+'</button>':'')+
  '<button type="button" class="mini-link danger-link" data-action="supplyDelete" data-id="'+esc(s.id)+'">'+esc(uiCopy('刪除','Delete'))+'</button></div></li>'}
let supFilter='all';
function supSummary(list){const ex=list.filter(s=>supExpState(s)==='expired').length,so=list.filter(s=>supExpState(s)==='soon').length,low=list.filter(s=>supState(s)!=='ok').length;
 const parts=[ex&&'<span data-exp="expired">⛔ '+esc(uiCopy(ex+' 項已過期',ex+' expired'))+'</span>',so&&'<span data-exp="soon">⚠️ '+esc(uiCopy(so+' 項 7 天內到期',(so===1?'1 expires':so+' expire')+' within 7 days'))+'</span>',low&&'<span>🛒 '+esc(uiCopy(low+' 項快用完',low+' running low'))+'</span>'].filter(Boolean);
 return parts.length?'<p class="sup-summary" data-sup-summary>'+parts.join('<span aria-hidden="true">'+uiCopy('・',' · ')+'</span>')+'</p>':''}
function supplyOpen(){const p=currentPet();if(!p)return;const all=supList(p).sort((a,b)=>supRank(a)-supRank(b)||a.name.localeCompare(b.name)),due=supAttention(p);
 const pick={all:()=>true,exp:s=>['expired','soon'].includes(supExpState(s)),low:s=>supState(s)!=='ok'};if(!pick[supFilter])supFilter='all';const list=all.filter(pick[supFilter]);
 const filter=all.length>=2?'<div class="segmented sup-filter" role="group" aria-label="'+esc(uiCopy('篩選','Filter'))+'">'+[['all','全部','All'],['exp','快過期','Expiring'],['low','快用完','Running low']].map(([k,z,e])=>'<button type="button" data-action="supplyFilter" data-id="'+k+'" aria-pressed="'+(supFilter===k)+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div>':'';
 const body='<div data-sup-sheet data-pet="'+esc(p.id)+'"><p class="caption">'+esc(uiCopy('記下開封日和大約可用幾天，快用完時這裡和健康頁會提醒。只供記錄，不是用藥建議。','Note when you opened something and roughly how long it lasts; this page and the Health tab show what is running low. For records only, not dosing advice.'))+'</p>'+
  supSummary(all)+filter+
  (list.length?'<ul class="sup-list">'+list.map(supRow).join('')+'</ul>':'<p class="empty-hint">'+esc(all.length?uiCopy('這個篩選沒有用品。','Nothing matches this filter.'):uiCopy('還沒有用品。先加一項常買的，例如乾飼料。','No supplies yet. Add something you buy often, like dry food.'))+'</p>')+
  '<div class="sup-foot">'+(all.length<SUP_MAX?'<button type="button" class="button wide" data-action="supplyAdd">'+esc(uiCopy('＋ 新增用品','＋ Add supply'))+'</button>':'<p class="caption">'+esc(uiCopy('最多 '+SUP_MAX+' 項，請先刪除用不到的','Up to '+SUP_MAX+' items; delete one first'))+'</p>')+
  (due.length?'<button type="button" class="button outline wide" data-action="supplyCopy">'+esc(uiCopy('複製購物清單（'+due.length+' 項）','Copy shopping list ('+due.length+')'))+'</button>':'')+'</div></div>';
 modal(uiCopy(p.name+' 用品補貨',p.name+': supplies'),body)}
function supplyForm(id){const p=currentPet();if(!p||isMemorialPet(p))return;const s=id?supList(p).find(x=>x.id===id):null;if(id&&!s){toast(uiCopy('找不到這項用品，可能已刪除','That item no longer exists'),'warning');return supplyOpen()}
 const kinds=Object.entries(SUP_KINDS).map(([k,v])=>'<option value="'+k+'"'+((s?.kind||'food')===k?' selected':'')+'>'+v[0]+' '+esc(uiCopy(v[1],v[2]))+'</option>').join('');
 const chips=s?'':'<div class="sup-presets" role="group" aria-label="'+esc(uiCopy('常用品名','Common items'))+'">'+SUP_PRESETS.map((x,i)=>'<button type="button" class="chip" data-sup-preset="'+i+'">'+esc(uiCopy(x[0],x[1]))+'</button>').join('')+'</div>';
 modal(uiCopy(s?'編輯用品':'新增用品',s?'Edit supply':'Add supply'),'<form data-form="supply" data-pet="'+esc(p.id)+'" data-id="'+esc(s?.id||'')+'">'+chips+
  '<label>'+esc(uiCopy('名稱','Name'))+'<input name="name" maxlength="40" required value="'+esc(s?.name||'')+'" placeholder="'+esc(uiCopy('例如：雞肉乾飼料 2kg','e.g. Chicken kibble 2 kg'))+'"></label>'+(s?'':'<p class="sup-supp-head">'+esc(uiCopy('🌿 保健品','🌿 Supplements'))+'</p>'+s28Box('sup-supp',''))+
  '<label>'+esc(uiCopy('類別','Type'))+'<select name="kind">'+kinds+'</select></label>'+
  '<label>'+esc(uiCopy('開封日','Opened on'))+'<input type="date" name="opened_on" required min="1990-01-01" max="'+localDate()+'" value="'+esc(s?.opened_on||localDate())+'"></label>'+
  '<label>'+esc(uiCopy('大約可用幾天','About how many days it lasts'))+'<input name="days" inputmode="numeric" pattern="[0-9]*" maxlength="3" required value="'+esc(String(s?.days||30))+'"></label>'+
  '<div class="sup-days" role="group" aria-label="'+esc(uiCopy('快速選天數','Quick days'))+'">'+[7,14,30,60,90].map(d=>'<button type="button" class="chip" data-sup-days="'+d+'">'+d+uiCopy(' 天',' d')+'</button>').join('')+'</div>'+
  '<label>'+esc(uiCopy('有效期限（包裝上的日期，可留空）','Expiry date (from the pack, optional)'))+'<input type="date" name="expires_on" min="1990-01-01" max="'+addDays(localDate(),3650)+'" value="'+esc(s?.expires_on||'')+'"></label>'+
  '<p class="caption sup-exp-hint" data-sup-exp-hint aria-live="polite"></p>'+
  '<div class="sup-exp-quick" role="group" aria-label="'+esc(uiCopy('快速填有效期限（從開封日起算）','Quick expiry (from the opened date)'))+'">'+[[1,'＋1 個月','+1 month'],[3,'＋3 個月','+3 months'],[6,'＋6 個月','+6 months'],[12,'＋1 年','+1 year'],[24,'＋2 年','+2 years'],[0,'清除','Clear']].map(([m,z,e])=>'<button type="button" class="chip" data-sup-exp="'+m+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div>'+
  '<label class="reminder-toggle"><span>'+esc(uiCopy('到期前提醒','Remind me before it expires'))+'</span><input type="checkbox" role="switch" name="remind"'+(s?.remind?' checked':'')+'></label>'+
  '<label>'+esc(uiCopy('提前多久提醒','How early'))+'<select name="remind_days">'+SUP_REMIND.map(n=>'<option value="'+n+'"'+(supRemindDays(s)===n?' selected':'')+'>'+esc(n?uiCopy('提前 '+n+' 天','Ahead '+n+(n===1?' day':' days')):uiCopy('到期當天','On the day'))+'</option>').join('')+'</select></label>'+
  '<p class="caption">'+esc(uiCopy('提醒會出現在首頁和「近期待辦」，也可以把到期日加到行事曆。只是紀錄，不判斷能不能使用。','Reminders show on Home and in Coming up; you can also add the expiry date to your calendar. Records only; it does not judge whether something is still usable.'))+'</p>'+
  '<div class="form-actions"><button type="submit" class="button">'+esc(uiCopy('保存','Save'))+'</button><button type="button" class="button outline" data-action="supplyOpen">'+esc(uiCopy('返回清單','Back to list'))+'</button></div></form>');
 const f=document.querySelector('form[data-form=supply]');f?.addEventListener('click',e=>{const pre=e.target.closest('[data-sup-preset]'),d=e.target.closest('[data-sup-days]');
  if(pre){const x=SUP_PRESETS[Number(pre.dataset.supPreset)];f.elements.name.value=uiCopy(x[0],x[1]);s28Sync(f.querySelector('[data-supp-box]'),f.elements.name.value);f.elements.kind.value=x[2];f.elements.days.value=x[3];f.elements.name.focus()}
  if(d)f.elements.days.value=d.dataset.supDays;
  const q=e.target.closest('[data-sup-exp]');if(q){const m=Number(q.dataset.supExp),base=validDate(f.elements.opened_on.value)?f.elements.opened_on.value:localDate();
   if(!m){f.elements.expires_on.value='';f.elements.remind.checked=false}else{const [y,mo,da]=base.split('-').map(Number),t=new Date(y,mo-1+m,1),last=new Date(t.getFullYear(),t.getMonth()+1,0).getDate();t.setDate(Math.min(da,last));f.elements.expires_on.value=localDate(t)}supExpHint(f)}});
 if(f){f.addEventListener('input',e=>{if(['expires_on','opened_on'].includes(e.target.name))supExpHint(f);if(e.target.name==='name')s28Sync(f.querySelector('[data-supp-box]'),e.target.value.trim())});supExpHint(f)}}
/* Shows the countdown right under the date field while the owner picks it. */
function supExpHint(f){const h=f?.querySelector('[data-sup-exp-hint]');if(!h)return;const v=f.elements.expires_on.value,o=f.elements.opened_on.value;let t='',st='none';
 if(v&&validDate(v)){if(validDate(o)&&v<o){t=uiCopy('有效期限不能早於開封日','The expiry date cannot be before the opened date');st='expired'}else{const l=dayNumber(v)-dayNumber(localDate());st=l<0?'expired':l<=7?'soon':'ok';t=({expired:'⛔ ',soon:'⚠️ ',ok:'📅 '}[st])+supExpCount(l)}}
 h.textContent=t;h.dataset.exp=st}
async function supplySubmit(form){const p=currentPet(),petId=form.dataset.pet,id=form.dataset.id;
 const name=String(form.elements.name.value).trim().replace(/\s+/g,' '),kind=form.elements.kind.value,opened=form.elements.opened_on.value,daysRaw=String(form.elements.days.value).trim();
 if(!name||name.length>40)throw Error(uiCopy('名稱請填 1 到 40 字','Name must be 1–40 characters'));
 if(!Object.hasOwn(SUP_KINDS,kind))throw Error(uiCopy('請選擇類別','Choose a type'));
 if(!validDate(opened)||opened>localDate())throw Error(uiCopy('開封日不能是未來日期','The opened date cannot be in the future'));
 if(opened<'1990-01-01')throw Error(uiCopy('開封日請選 1990 年以後','Choose an opened date from 1990 onwards'));
 if(!/^\d{1,3}$/.test(daysRaw)||+daysRaw<1||+daysRaw>365)throw Error(uiCopy('天數請填 1 到 365 的整數','Enter a whole number of days from 1 to 365'));
 const exp=String(form.elements.expires_on?.value||''),remind=!!form.elements.remind?.checked,remindDays=Number(form.elements.remind_days?.value??7);
 if(exp){if(!validDate(exp)||exp<'1990-01-01'||exp>addDays(localDate(),3650))throw Error(uiCopy('有效期限請選 1990 年以後、10 年以內的日期','Choose an expiry date from 1990 and within 10 years'));
  if(exp<opened)throw Error(uiCopy('有效期限不能早於開封日','The expiry date cannot be before the opened date'))}
 if(remind&&!exp)throw Error(uiCopy('要開「到期前提醒」，請先填有效期限','Enter an expiry date to turn on the reminder'));
 if(!SUP_REMIND.includes(remindDays))throw Error(uiCopy('請選擇提前幾天提醒','Choose how early to remind you'));
 if(!p||p.id!==petId)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const list=supList(p),old=id?list.find(s=>s.id===id):null;if(id&&!old)throw Error(uiCopy('找不到這項用品，可能已刪除','That item no longer exists'));
 if(!id&&list.length>=SUP_MAX)throw Error(uiCopy('最多 '+SUP_MAX+' 項','Up to '+SUP_MAX+' items'));
 const same=list.find(s=>s.id!==id&&s.name.toLowerCase()===name.toLowerCase());if(same&&!confirm(uiCopy('已經有「'+same.name+'」，還要再加一項同名的嗎？','“'+same.name+'” already exists. Add another with the same name?')))return;
 const item={id:old?.id||('sup-'+uuid().replace(/[^a-z0-9]/gi,'').slice(-10)),name,kind,opened_on:opened,days:+daysRaw,history:old?.history||[],...(exp?{expires_on:exp}:{}),remind:!!(exp&&remind),remind_days:remindDays};
 const next=old?list.map(s=>s.id===id?item:s):[...list,item];
 if(await supSave(petId,next,uiCopy(old?'已更新「'+name+'」':'已新增「'+name+'」',old?'Updated “'+name+'”':'Added “'+name+'”')))supplyOpen()}
async function supplyChange(id,fn,message){const p=currentPet(),list=supList(p),s=list.find(x=>x.id===id);if(!p||!s){toast(uiCopy('找不到這項用品，可能已刪除','That item no longer exists'),'warning');return}
 const next=fn(s,list);if(!next)return;if(await supSave(p.id,next,message(s)))supplyOpen()}
function supExpIcsText(s,p){const ymd=s.expires_on.replace(/-/g,''),end=addDays(s.expires_on,1).replace(/-/g,''),n=supRemindDays(s),x=t=>String(t).replace(/\\/g,'\\\\').replace(/[;,]/g,m=>'\\'+m).replace(/\r?\n/g,' ');
 return ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//Supplies//EN','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+uuid()+'@pawdays.local','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').replace(/\.\d+/,''),'DTSTART;VALUE=DATE:'+ymd,'DTEND;VALUE=DATE:'+end,
  'SUMMARY:'+x(uiCopy(p.name+'：'+s.name+' 有效期限',p.name+': '+s.name+' expires')),'DESCRIPTION:'+x(uiCopy('PawDays 依你填的有效期限 '+s.expires_on+' 建立；只是提醒。','Created by PawDays from the expiry date you entered ('+s.expires_on+'); reminder only.')),
  'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+x(s.name),'TRIGGER:'+(n?'-P'+n+'D':'PT9H'),'END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n')+'\r\n'}
function supDownload(name,text){const url=URL.createObjectURL(new Blob([text],{type:'text/calendar'})),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);toast(uiCopy('已下載行事曆檔，打開即可加入提醒','Calendar file downloaded; open it to add the reminder'),'success')}
function supIcsText(s,p){const left=Math.max(0,supLeft(s)),d=new Date(Date.now()+left*86400000),ymd=localDate(d).replace(/-/g,''),end=localDate(new Date(d.getTime()+86400000)).replace(/-/g,''),x=t=>String(t).replace(/\\/g,'\\\\').replace(/[;,]/g,m=>'\\'+m).replace(/\r?\n/g,' ');
 return ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//Supplies//EN','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+uuid()+'@pawdays.local','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').replace(/\.\d+/,''),'DTSTART;VALUE=DATE:'+ymd,'DTEND;VALUE=DATE:'+end,
  'SUMMARY:'+x(uiCopy(p.name+'：'+s.name+' 預計用完',p.name+': '+s.name+' runs out')),'DESCRIPTION:'+x(uiCopy('PawDays 依開封日 '+s.opened_on+' 與 '+s.days+' 天估算；只是提醒。','Estimated by PawDays from '+s.opened_on+' and '+s.days+' days; reminder only.')),
  'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+x(s.name),'TRIGGER:-P2D','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n')+'\r\n'}
async function supplyCopy(){const p=currentPet(),due=supAttention(p).sort((a,b)=>supRank(a)-supRank(b));if(!due.length){toast(uiCopy('目前沒有快用完或快過期的用品','Nothing is running low or expiring'),'info');return}
 const why=s=>[supState(s)!=='ok'?supLeftText(s):'',['expired','soon'].includes(supExpState(s))?uiCopy('效期','use by')+' '+supExpCount(supExpLeft(s)):''].filter(Boolean).join(uiCopy('，',', '));
 const text=uiCopy(p.name+' 購物清單',p.name+' shopping list')+'\n'+due.map(s=>'☐ '+s.name+uiCopy('（'+why(s)+'）',' ('+why(s)+')')).join('\n');
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(uiCopy('已複製購物清單','Shopping list copied'),'success')}
 catch{modal(uiCopy('購物清單','Shopping list'),'<p class="caption">'+esc(uiCopy('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically. Long-press the text below to copy it.'))+'</p><textarea readonly rows="8" data-sup-copy>'+esc(text)+'</textarea>');document.querySelector('[data-sup-copy]')?.select()}}
const SUP_ACTIONS={
 supplyOpen:()=>supplyOpen(),supplyAdd:()=>supplyForm(''),supplyEdit:id=>supplyForm(id),supplyCopy:()=>supplyCopy(),
 supplyRefill:id=>supplyChange(id,(s,list)=>{const today=localDate();if(s.opened_on===today){toast(uiCopy('「'+s.name+'」今天已經記過補貨','“'+s.name+'” was already restocked today'),'info');return null}
  return list.map(x=>{if(x.id!==id)return x;const {expires_on,...rest}=x;return {...rest,opened_on:today,history:[...x.history,x.opened_on].slice(-6),remind:false}})},
  s=>uiCopy('已記錄「'+s.name+'」補貨，從今天重新計算'+(s.expires_on?'；新包裝的有效期限請按「編輯」填寫':''),'Restocked “'+s.name+'”; counting from today'+(s.expires_on?'. Tap Edit to enter the new pack’s expiry date':''))),
 supplyUseLearned:id=>supplyChange(id,(s,list)=>{const n=supLearned(s);return n?list.map(x=>x.id===id?{...x,days:n}:x):null},s=>uiCopy('「'+s.name+'」改為約 '+supLearned(s)+' 天','“'+s.name+'” now lasts about '+supLearned(s)+' days')),
 supplyDelete:id=>supplyChange(id,(s,list)=>confirm(uiCopy('確定刪除「'+s.name+'」？補貨紀錄也會一起刪除。','Delete “'+s.name+'” and its restock history?'))?list.filter(x=>x.id!==id):null,s=>uiCopy('已刪除「'+s.name+'」','Deleted “'+s.name+'”')),
 supplyIcs:id=>{const p=currentPet(),s=supList(p).find(x=>x.id===id);if(!p||!s)return;supDownload('pawdays-supply-'+s.id+'.ics',supIcsText(s,p))},
 supplyExpIcs:id=>{const p=currentPet(),s=supList(p).find(x=>x.id===id);if(!p||!s?.expires_on)return;supDownload('pawdays-supply-expiry-'+s.id+'.ics',supExpIcsText(s,p))},
 supplyFilter:id=>{supFilter=['all','exp','low'].includes(id)?id:'all';return supplyOpen()}};
const supBaseAction=handleAction;
handleAction=async function(action,id,...rest){if(Object.hasOwn(SUP_ACTIONS,action))return SUP_ACTIONS[action](id);return supBaseAction(action,id,...rest)};
const supBaseSubmit=handleSubmit;
handleSubmit=async function(form,submitter){if(form.dataset.form==='supply')return supplySubmit(form);return supBaseSubmit(form,submitter)};
/* Health tab: one more tile in the 「看診與整理」 panel; its subtitle counts what is running low. */
function supPaint(){const s=document.getElementById('screen'),p=currentPet();if(!s||meta.tab!=='health'||!p||isMemorialPet(p))return;
 const grid=s.querySelector('[data-cl-tools=top] .cl-tools');if(!grid)return;const L=supList(p),ex=L.filter(x=>supExpState(x)==='expired').length,so=L.filter(x=>supExpState(x)==='soon').length,low=supDue(p).length,due=ex+so+low;
 const sub=[ex&&uiCopy(ex+' 項已過期',ex+' expired'),so&&uiCopy(so+' 項快過期',so+' expiring'),low&&uiCopy(low+' 項快用完',low+' running low')].filter(Boolean).join(uiCopy('・',' · '))||uiCopy('飼料、砂、藥品','Food, litter, meds');
 let b=grid.querySelector('[data-action=supplyOpen]');
 if(!b){b=document.createElement('button');b.type='button';b.className='button outline cl-tile';b.dataset.action='supplyOpen';b.dataset.clTile='';b.innerHTML='<span class="cl-ic">🛒 </span><span class="sup-tile-name"></span><span class="cl-sub"><span class="cl-sr"> · </span><span class="sup-tile-sub"></span></span>';grid.append(b)}
 const n=b.querySelector('.sup-tile-name'),t=b.querySelector('.sup-tile-sub'),name=uiCopy('用品補貨','Supplies');if(n.textContent!==name)n.textContent=name;if(t.textContent!==sub)t.textContent=sub;
 if(b.dataset.due!==String(due))b.dataset.due=String(due);const xs=ex?'expired':so?'soon':'';if(b.dataset.exp!==xs)b.dataset.exp=xs}
/* Home: in-app reminder for items whose expiry reminder is on and inside the chosen window. Current pet only; none for rainbow pets. */
function supHomePaint(){const scr=document.getElementById('screen'),p=currentPet();if(!scr||meta.tab!=='home'||!p)return;const old=scr.querySelector('[data-sup-exp-note]'),r=supReminders(p);
 const key=p.id+'|'+uiCopy('zh','en')+'|'+r.map(s=>s.id+':'+supExpLeft(s)).join(',');if(old&&old.dataset.key===key)return;
 const html=r.length?'<div class="card-note sup-exp-note" data-sup-exp-note data-key="'+esc(key)+'" data-exp="'+(r.some(s=>supExpState(s)==='expired')?'expired':'soon')+'"><p><strong>'+esc(uiCopy('🔔 有效期限提醒','🔔 Expiry reminder'))+'</strong></p>'+r.slice(0,3).map(s=>'<p>'+({expired:'⛔',soon:'⚠️',ok:'📅'}[supExpState(s)])+' '+esc(s.name)+'：'+esc(supExpCount(supExpLeft(s)))+'</p>').join('')+(r.length>3?'<p class="caption">'+esc(uiCopy('另外還有 '+(r.length-3)+' 項','and '+(r.length-3)+' more'))+'</p>':'')+'<button type="button" class="button outline wide" data-action="supplyOpen">'+esc(uiCopy('查看用品','View supplies'))+'</button></div>':'';
 old?.remove();if(!html)return;const at=scr.querySelector('section.pet-overview');if(at)at.insertAdjacentHTML('afterend',html)}
/* Cloud bug found 11/09: production pets_check only allows color/joined_label/memo/stopped_on in profile_details, so cloud saves of
   emergency info, fund currency, age estimate, memorial words and supplies were refused. v42 (pets_profile_details_shape) was confirmed
   applied read-only on 11/28, so a check violation now means the field content itself was not accepted; explain it plainly instead of
   showing the raw database error. Nothing is retried or stripped; the device-only mode is unaffected. */
function supCloudError(e,table,values){const t=String(e?.message||'')+' '+String(e?.code||'');
 return table==='pets'&&values&&typeof values==='object'&&'profile_details' in values&&/pets_check|pets_profile_details_shape|check constraint|23514/i.test(t)
  ?Error(uiCopy('雲端沒有接受這個欄位的內容，這次沒有保存；請重新整理後再試一次。','The cloud did not accept this pet field, so nothing was saved. Refresh and try again.')):e}
const supBaseWrite=write;
write=async function(table,values,...rest){try{return await supBaseWrite(table,values,...rest)}catch(e){throw supCloudError(e,table,values)}};
const supBasePaint=b13Paint;
b13Paint=function(root){supBasePaint(root);try{supPaint();supHomePaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('sup-css'))return;const s=document.createElement('style');s.id='sup-css';s.textContent=
 '.sup-list{list-style:none;margin:8px 0;padding:0;display:grid;gap:10px}'+
 '.sup-item{border:1.5px solid var(--btn-edge,var(--green));border-radius:14px;padding:12px;background:var(--paper)}'+
 '.sup-head{display:flex;justify-content:space-between;gap:8px;align-items:center}.sup-name{font-weight:800;overflow-wrap:anywhere}'+
 '.sup-pill{flex:none;font-size:12px;font-weight:800;padding:3px 10px;border-radius:999px;background:var(--green);color:var(--action-ink,#fff)}'+
 '.sup-pill[data-state=soon]{background:#8a5300;color:#fff}.sup-pill[data-state=out]{background:#a1262b;color:#fff}'+
 '.sup-bar{height:8px;border-radius:99px;background:color-mix(in srgb,var(--green) 18%,var(--paper));margin:8px 0 4px;overflow:hidden}.sup-bar>span{display:block;height:100%;background:var(--green)}'+
 '.sup-item[data-state=soon] .sup-bar>span{background:#c07a10}.sup-item[data-state=out] .sup-bar>span{background:#a1262b}'+
 '.sup-actions{display:flex;flex-wrap:wrap;gap:0 18px;align-items:center;margin-top:8px}.sup-actions>.button{flex:1 1 100%;margin-bottom:2px}.sup-actions>.danger-link{margin-left:auto}:root:root .sup-actions>.mini-link.danger-link{color:var(--danger)}'+
 '.sup-actions .button{min-height:44px}.sup-actions .mini-link{min-height:44px}'+
 '.sup-foot{display:grid;gap:8px;margin-top:8px}.sup-presets,.sup-days{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.sup-presets .chip,.sup-days .chip{min-height:44px}'+
 '[data-sup-copy]{width:100%;font-size:16px}'+
 '.cl-tile[data-action=supplyOpen]:not([data-due="0"]) .sup-tile-sub{color:#8a5300;font-weight:800}'+
 '@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .cl-tile[data-action=supplyOpen]:not([data-due="0"]) .sup-tile-sub{color:#f2b552}}'+
 ':root[data-theme=dark] .cl-tile[data-action=supplyOpen]:not([data-due="0"]) .sup-tile-sub{color:#f2b552}'+
 /* expiry colours: orange ⚠️ within 7 days, red ⛔ expired; lighter shades in dark mode */
 ':root{--sup-soon:#8a5300;--sup-out:#a1262b}@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--sup-soon:#f2b552;--sup-out:#ff8f8f}}:root[data-theme=dark]{--sup-soon:#f2b552;--sup-out:#ff8f8f}'+
 '.sup-item[data-exp=soon]{border-color:var(--sup-soon);border-left-width:6px}.sup-item[data-exp=expired]{border-color:var(--sup-out);border-left-width:6px}'+
 '.sup-exp{margin:4px 0 0;font-weight:700;overflow-wrap:anywhere}.sup-exp[data-exp=soon],[data-sup-summary] [data-exp=soon],.sup-exp-hint[data-exp=soon]{color:var(--sup-soon)}.sup-exp[data-exp=expired],[data-sup-summary] [data-exp=expired],.sup-exp-hint[data-exp=expired]{color:var(--sup-out)}'+
 '.sup-remind{margin:2px 0 0;font-weight:600}[data-sup-summary]>span{white-space:nowrap}.sup-exp-warn{color:var(--sup-soon)}.sup-summary{font-weight:700;margin:8px 0}.sup-filter{margin:0 0 8px}'+
 '.sup-exp-quick{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0}.sup-exp-quick>.chip{width:100%;margin:0;min-height:44px;justify-content:center;text-align:center}'+
 '.sup-exp-hint{min-height:1.4em;margin:2px 0 0;font-weight:700}'+
 '.cl-tile[data-action=supplyOpen][data-exp=soon] .sup-tile-sub{color:var(--sup-soon)}.cl-tile[data-action=supplyOpen][data-exp=expired] .sup-tile-sub{color:var(--sup-out)}'+
 '.sup-exp-note{border-left:6px solid var(--sup-soon)}.sup-exp-note[data-exp=expired]{border-left-color:var(--sup-out)}.sup-exp-note p{margin:0 0 4px}.sup-exp-note .button{margin-top:6px}';
 document.head.append(s)})();
/* ======================= Claude batch 23 (2026-11-09): display preferences (owner picks P11/P12) =======================
   Device-only, per account scope (like appearance): start tab, week starts Monday, age down to days, 男孩／女孩 wording. */
const DP_TABS=[['home','首頁','Home'],['diary','日記','Journal'],['health','健康','Health'],['walk','活動','Activity'],['fund','基金','Fund']];
function dpKey(){return 'pawdays-display:'+appearanceScope()}
function dpRead(){try{const v=JSON.parse(localStorage.getItem(dpKey())||'null')||{};return {start:DP_TABS.some(([k])=>k===v.start)?v.start:'home',week:v.week==='mon'?'mon':'sun',ageDays:v.ageDays===true,sexWords:v.sexWords==='bg'?'bg':'mf',unit:v.unit==='lb'?'lb':'kg',density:v.density==='compact'?'compact':'normal',lines:['1','2'].includes(v.lines)?v.lines:'all',cards:v.cards==='1'?'1':'2'}}catch{return {start:'home',week:'sun',ageDays:false,sexWords:'mf',unit:'kg',density:'normal',lines:'all',cards:'2'}}}
function displayPrefsSheet(){const d=dpRead(),r=(n,v,l,on)=>'<label><input type="radio" name="'+n+'" value="'+v+'"'+(on?' checked':'')+'>'+esc(l)+'</label>';
 modal(uiCopy('顯示偏好','Display preferences'),'<form data-form="displayPrefs" data-scope="'+esc(appearanceScope())+'"><p class="caption">'+esc(uiCopy('只存在這台裝置、這個帳號，不影響紀錄內容。','Saved on this device for this account only; your records are not changed.'))+'</p>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('打開 App 時先到','Open the app on'))+'</legend>'+DP_TABS.map(([k,zh,en])=>r('start',k,uiCopy(zh,en),d.start===k)).join('')+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('月曆每週從','Weeks start on'))+'</legend>'+r('week','sun',uiCopy('星期日','Sunday'),d.week==='sun')+r('week','mon',uiCopy('星期一','Monday'),d.week==='mon')+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('年齡顯示','Age shows'))+'</legend>'+r('age','month',uiCopy('到月（3 歲 2 個月）','Years and months'),!d.ageDays)+r('age','day',uiCopy('到日（3 歲 2 個月 5 天）','Down to days'),d.ageDays)+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('性別說法','Sex wording'))+'</legend>'+r('sex','mf',uiCopy('公／母','Male / Female'),d.sexWords==='mf')+r('sex','bg',uiCopy('男孩／女孩','Boy / Girl'),d.sexWords==='bg')+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('體重輸入預設單位','Default weight unit'))+'</legend>'+r('unit','kg',uiCopy('公斤 kg','Kilograms (kg)'),d.unit==='kg')+r('unit','lb',uiCopy('磅 lb（存檔時換算成公斤）','Pounds (lb, saved as kg)'),d.unit==='lb')+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('列表密度','List density'))+'</legend>'+r('density','normal',uiCopy('標準','Standard'),d.density==='normal')+r('density','compact',uiCopy('精簡（一次看更多筆）','Compact (more per screen)'),d.density==='compact')+'</fieldset>'+
  '<fieldset class="appearance-accents"><legend>'+esc(uiCopy('紀錄說明顯示','Entry details show'))+'</legend>'+r('lines','all',uiCopy('全部','All'),d.lines==='all')+r('lines','2',uiCopy('最多 2 行','Up to 2 lines'),d.lines==='2')+r('lines','1',uiCopy('1 行','1 line'),d.lines==='1')+'</fieldset>'+
  '<button type="submit" class="button wide">'+esc(uiCopy('保存','Save'))+'</button></form>')}
function dpSubmit(form){if(form.dataset.scope!==appearanceScope())throw Error(uiCopy('帳號已切換，請重新開啟','The account changed. Please reopen this sheet.'));const v=k=>form.querySelector('input[name='+k+']:checked')?.value;
 const next={start:v('start'),week:v('week'),ageDays:v('age')==='day',sexWords:v('sex'),unit:v('unit')==='lb'?'lb':'kg',density:v('density')==='compact'?'compact':'normal',lines:['1','2'].includes(v('lines'))?v('lines'):'all',cards:v('cards')==='1'?'1':'2'};if(!DP_TABS.some(([k])=>k===next.start)||!['sun','mon'].includes(next.week)||!['mf','bg'].includes(next.sexWords))throw Error(uiCopy('選項不正確','Invalid choice'));
 try{localStorage.setItem(dpKey(),JSON.stringify(next))}catch{throw Error(uiCopy('這台裝置無法保存設定','This device cannot save settings'))}close();render();toast(uiCopy('已保存顯示偏好','Display preferences saved'),'success')}
/* Week starts Monday: run the original calendar with getDay() shifted, then rotate the weekday header. */
const dpBaseCalendar=calendarMemory;
calendarMemory=function(...a){if(dpRead().week!=='mon')return dpBaseCalendar.apply(this,a);const g=Date.prototype.getDay;Date.prototype.getDay=function(){return (g.call(this)+6)%7};let html;try{html=dpBaseCalendar.apply(this,a)}finally{Date.prototype.getDay=g}
 return html.replace('<span>日</span><span>一</span><span>二</span><span>三</span><span>四</span><span>五</span><span>六</span>','<span>一</span><span>二</span><span>三</span><span>四</span><span>五</span><span>六</span><span>日</span>')};
const dpBaseAge=petAgeText;
petAgeText=function(p){const base=dpBaseAge(p);if(!base||!dpRead().ageDays||!p?.birthday||!validDate(p.birthday))return base;
 const end=p.profile_details?.stopped_on||localDate(),[by,bm,bd]=p.birthday.split('-').map(Number),[y,m,d]=end.split('-').map(Number);let months=(y-by)*12+(m-bm);if(d<bd)months--;if(months<0)return base;
 const anchor=new Date(by,bm-1+months,bd),days=dayNumber(end)-dayNumber(localDate(anchor.getDate()===bd?anchor:new Date(by,bm+months,0)));
 return (months>=12?Math.floor(months/12)+' 歲'+(months%12?' '+months%12+' 個月':''):months+' 個月')+(days>0?' '+days+' 天':'')};
function dpPaint(){const d=dpRead(),de=document.documentElement.dataset;if(de.dpDensity!==d.density)de.dpDensity=d.density;if(de.dpLines!==d.lines)de.dpLines=d.lines;const sheet=document.querySelector('.modal form[data-form=appearance]');
 if(sheet&&!sheet.parentElement.querySelector('[data-action=displayPrefs]')){const b=document.createElement('button');b.type='button';b.className='mini-link';b.dataset.action='displayPrefs';b.textContent=uiCopy('更多顯示偏好（啟動頁、週起始、年齡、性別說法）›','More display preferences ›');sheet.after(b)}
 document.querySelectorAll('select[data-weight-unit]:not([data-dp-lb])').forEach(sel=>{sel.dataset.dpLb='';if(!sel.querySelector('option[value=lb]')){const o=document.createElement('option');o.value='lb';o.textContent=uiCopy('磅（lb）','Pounds (lb)');sel.append(o)}if(d.unit==='lb'&&!sel.form?.elements.weight_value?.value){sel.value='lb';sel.dispatchEvent(new Event('change',{bubbles:true}))}});
 if(d.sexWords==='bg')document.querySelectorAll('#field-sex option[value=male]:not([data-dp]),#field-sex option[value=female]:not([data-dp])').forEach(o=>{o.dataset.dp='';o.textContent=o.value==='male'?uiCopy('男孩','Boy'):uiCopy('女孩','Girl')})}
const dpBaseAction=handleAction;handleAction=async function(action,id,...rest){if(action==='displayPrefs')return displayPrefsSheet();return dpBaseAction(action,id,...rest)};
const dpBaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){if(form.dataset.form==='displayPrefs')return dpSubmit(form);return dpBaseSubmit(form,submitter)};
const dpBasePaint=b13Paint;b13Paint=function(root){dpBasePaint(root);try{dpPaint()}catch(e){insightReport(e)}};
/* P10: pounds are accepted with one decimal and converted to kg (0.01 kg) before the original checks run. */
const dpBaseParseWeight=parseWeight;
parseWeight=function(value,unit='kg'){if(unit!=='lb')return dpBaseParseWeight(value,unit);const raw=String(value).trim();if(!/^\d+(?:\.\d)?$/.test(raw))throw Error(uiCopy('磅數請填數字，最多一位小數','Enter pounds with at most one decimal'));
 return dpBaseParseWeight((Math.round(Number(raw)*0.45359237*100)/100).toFixed(2),'kg')};
(function(){if(document.getElementById('dp-css'))return;const s=document.createElement('style');s.id='dp-css';s.textContent=
 '[data-dp-density=compact] .entry{padding-top:6px;padding-bottom:6px;min-height:44px}[data-dp-density=compact] .entry-emoji{font-size:18px}'+
 '[data-dp-lines="1"] .entry-text small,[data-dp-lines="2"] .entry-text small{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden}[data-dp-lines="1"] .entry-text small{-webkit-line-clamp:1}[data-dp-lines="2"] .entry-text small{-webkit-line-clamp:2}';document.head.append(s)})();
try{const st=dpRead().start;if(st!=='home'&&meta.tab==='home')meta.tab=st}catch{}
/* ======================= Claude batch 23b: month summary and per-pet spending (owner picks P8/P9) ======================= */
function fsMonthTotal(rows,month){return rows.filter(r=>insightMonthKey(r.occurred_on)===month).reduce((s,r)=>s+Number(r.amount_minor||0),0)}
function fsPrevMonth(month){const [y,m]=month.split('-').map(Number);return m===1?(y-1)+'-12':y+'-'+String(m-1).padStart(2,'0')}
function fsExpenses(savings=fundSavings()){return savings.rows.filter(r=>r.kind==='expense'&&validDate(String(r.occurred_on)))}
function fsSummary(){const p=currentPet();if(!p)return '';const savings=fundSavings(p),month=insightMonthKey(localDate()),rows=fsExpenses(savings),now=fsMonthTotal(rows,month),prev=fsMonthTotal(rows,fsPrevMonth(month)),diff=now-prev,cur=savings.cur;
 const vs=!prev?uiCopy('上個月沒有支出','No spending last month'):diff===0?uiCopy('和上月一樣','Same as last month'):uiCopy('較上月 '+(diff>0?'+':'−')+formatMoney(Math.abs(diff),cur),(diff>0?'+':'−')+formatMoney(Math.abs(diff),cur)+' vs last month');
 const totals=new Map();
 for(const r of meta.state.fund_transactions){
  if(r.kind==='expense'&&validDate(String(r.occurred_on))&&insightMonthKey(r.occurred_on)===month)totals.set(r.pet_id,(totals.get(r.pet_id)||0)+Number(r.amount_minor||0));
 }
 const pets=meta.state.pets.filter(x=>petCurrency(x)===cur&&fundPetOwned(x));
 const per=pets.map(x=>[x,totals.get(x.id)||0]).filter(([,v])=>v>0).sort((a,b)=>b[1]-a[1]),perTotal=per.reduce((sum,[,v])=>sum+v,0);
 return '<div class="panel insight-panel" data-fund-summary><h3 class="insight-title">🧾 '+esc(uiCopy('本月統計','Monthly statistics'))+'</h3><p class="caption">'+esc(savings.combined?uiCopy('合併本月支出','Combined spending this month'):uiCopy(p.name+' 本月支出',p.name+'’s spending this month'))+'</p><div class="fs-total"><strong class="fund-month-total">'+esc(formatMoney(now,cur))+'</strong><small data-fs-vs="'+(!prev?'none':diff>0?'up':diff<0?'down':'same')+'">'+esc(vs)+'</small></div>'+
  (now?'':'<p class="caption">'+esc(uiCopy('本月還沒有支出','No spending yet this month'))+'</p>')+
  (pets.length>1?'<h4 class="fs-sub">'+esc(uiCopy('各毛孩本月支出（同幣別）','Monthly spending by pet (same currency)'))+'</h4>'+(per.length?'<ul class="fs-cats" data-fs-pets>'+per.map(([x,v])=>'<li><span>'+esc(x.name)+(isMemorialPet(x)?' <small>'+esc(uiCopy('（紀念）','(In memory)'))+'</small>':'')+'</span><span>'+esc(formatMoney(v,cur))+'</span><span class="fs-track" aria-hidden="true"><i style="width:'+Math.round(v/perTotal*100)+'%"></i></span></li>').join('')+'</ul>':'<p class="caption">'+esc(uiCopy('其他毛孩本月也還沒有支出','No pet has spending this month'))+'</p>')+(meta.state.pets.some(x=>petCurrency(x)!==cur)?'<p class="caption">'+esc(uiCopy('只比較相同幣別的支出','Only spending in the same currency is compared'))+'</p>':''):'')+fundMonthChart(rows,month,now)+'</div>'}
(function(){if(document.getElementById('fs-css'))return;const s=document.createElement('style');s.id='fs-css';s.textContent=
 '.fs-total{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.fs-total strong{font-size:26px}.fs-total small{font-weight:700;color:var(--muted)}'+
 '.fs-cats{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:8px}.fs-cats li{display:flex;justify-content:space-between;flex-wrap:wrap;gap:4px 8px;font-size:14px}'+
 '.fs-cats li>span:first-child{min-width:0;overflow-wrap:anywhere}.fs-track{flex:0 0 100%;background:var(--green2);border-radius:99px}.fs-track i{display:block;height:6px;border-radius:99px;background:var(--green);max-width:100%}.fs-sub{margin:12px 0 0;font-size:14px}';document.head.append(s)})();
/* ======================= Claude batch 23c: amount calculator (owner pick P3, part 1) =======================
   Fund amounts accept 120+85, 3*99 or 500-120; evaluated locally with + − × ÷ only (no eval), then the original checks run. */
function calcAmount(text){const src=String(text).replace(/[×xX＊]/g,'*').replace(/[÷／]/g,'/').replace(/[＋]/g,'+').replace(/[－−]/g,'-').replace(/[,，\s]/g,'');
 if(!/[+\-*/]/.test(src.slice(1)))return null;if(!/^\d+(?:\.\d+)?(?:[+\-*/]\d+(?:\.\d+)?)+$/.test(src)||src.length>60)throw Error(uiCopy('算式只能有數字和 + − × ÷','Use only numbers and + − × ÷'));
 const tok=src.match(/\d+(?:\.\d+)?|[+\-*/]/g),terms=[];let cur=Number(tok[0]);
 for(let i=1;i<tok.length;i+=2){const op=tok[i],n=Number(tok[i+1]);if(op==='*')cur*=n;else if(op==='/'){if(n===0)throw Error(uiCopy('不能除以 0','Cannot divide by 0'));cur/=n}else{terms.push(cur);cur=op==='-'?-n:n}}
 terms.push(cur);const v=Math.round(terms.reduce((a,b)=>a+b,0)*100)/100;if(!(v>0))throw Error(uiCopy('算出來的金額要大於 0','The result must be more than 0'));return v}
function calcPaint(){document.querySelectorAll('.modal form:is([data-form=fund],[data-form=fundEdit]) [name=amount]:not([data-calc])').forEach(inp=>{inp.dataset.calc='';
 const bar=document.createElement('div');bar.className='calc-ops';bar.setAttribute('role','group');bar.setAttribute('aria-label',uiCopy('算式計算機','Sum calculator'));
 const ex=document.createElement('input');ex.className='input';ex.dataset.calcExpr='';ex.dataset.noQuick='';ex.setAttribute('inputmode','decimal');ex.setAttribute('aria-label',uiCopy('算式，例如 120+85','Calculation, e.g. 120+85'));ex.placeholder=uiCopy('算式：120+85','Calculation: 120+85');ex.maxLength=60;ex.setAttribute('form','pawdays-calc-detached');bar.append(ex);
 const key=(label,name,action)=>{
  const button=document.createElement('button');
  button.type='button';button.className='chip';button.textContent=label;
  if(name)button.setAttribute('aria-label',name);
  button.addEventListener('click',action);bar.append(button);return button;
 };
 const operators={'+':['加','Plus'],'−':['減','Minus'],'×':['乘','Multiply'],'÷':['除','Divide']};
 for(const label of '789÷456×123−.0⌫+'){
  const operator=operators[label];
  const name=operator?uiCopy(...operator):label==='.'?uiCopy('小數點','Decimal point'):label==='⌫'?uiCopy('刪除最後一字','Backspace'):'';
  key(label,name,()=>{
   if(label==='⌫'){ex.value=ex.value.slice(0,-1);return}
   if(operator){
    const prefix=ex.value.replace(/[+\-*/×÷−]$/,'');
    if(prefix&&prefix.length<ex.maxLength)ex.value=prefix+label;
    return;
   }
   if(label==='.'){
    const operand=ex.value.split(/[+\-*/×÷−]/).at(-1);
    if(operand.includes('.'))return;
    const decimal=operand?'.':'0.';
    if(ex.value.length+decimal.length<=ex.maxLength)ex.value+=decimal;
   }else if(ex.value.length<ex.maxLength)ex.value+=label;
  });
 }
 key(uiCopy('清除','Clear'),uiCopy('清除算式','Clear calculation'),()=>{ex.value=''});
 const eq=key(uiCopy('＝ 帶入','= Use amount'),'',()=>{try{
  const raw=ex.value.trim();
  if(!raw)throw Error(uiCopy('請先輸入算式','Type a sum first'));
  const result=calcAmount(raw)??(/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw)?Number(raw):NaN);
  if(!Number.isFinite(result))throw Error(uiCopy('算式只能有數字和 + − × ÷','Use only numbers and + − × ÷'));
  const amount=Number.isInteger(result)?String(result):result.toFixed(2);
  fundAmountMinor(amount,inp.step==='0.01'?'USD':'TWD');
  inp.value=inp.form.elements.kind.value==='expense'?'-'+amount:amount;
  inp.dispatchEvent(new Event('input',{bubbles:true}));
  inp.dispatchEvent(new Event('change',{bubbles:true}));
  inp.setCustomValidity('');
  det.open=false;
  sum.focus({preventScroll:true});
  toast(uiCopy('已帶入金額 '+inp.value,'Amount set to '+inp.value),'info');
 }catch(e){toast(e.message,'warning')}});
 eq.classList.add('calc-eq');
 ex.addEventListener('keydown',event=>{if(event.key==='Enter'){event.preventDefault();eq.click()}});
 const det=document.createElement('details');det.className='calc-box';const sum=document.createElement('summary');sum.textContent=uiCopy('🧮 計算機','🧮 Calculator');det.append(sum,bar);
 const quick=inp.nextElementSibling;
 (quick?.matches('[data-quick-for=amount]')?quick:inp).after(det);
})}
/* The calculator row is not part of the record: keep it out of the unsaved-changes snapshot (same mapping as the original). */
modalDraftSnapshot=function(sheet){return JSON.stringify([...sheet.querySelectorAll('input,select,textarea')].filter(e=>!e.hasAttribute('data-calc-expr')).map(e=>[e.name,e.type==='checkbox'||e.type==='radio'?e.checked:e.type==='file'?[...e.files].map(f=>[f.name,f.size,f.lastModified]):e.value]))};
const calcBasePaint=b13Paint;b13Paint=function(root){calcBasePaint(root);try{calcPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('calc-css'))return;const s=document.createElement('style');s.id='calc-css';s.textContent='.calc-ops{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:8px 0 2px}.calc-ops [data-calc-expr]{grid-column:1/-1;font-size:16px}.calc-box{margin:8px 0}.calc-box summary{min-height:44px;align-content:center;cursor:pointer}.calc-ops .chip{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:4px;font-size:16px;font-weight:800;cursor:pointer}.calc-ops .calc-eq{grid-column:span 3}';document.head.append(s)})();
/* ======================= Claude batch 23d: copy a record as a new one (owner pick P2, part 1) =======================
   Edit sheets for diary, health, expense/deposit and medication get 「複製成新的一筆」: opens the normal add form with the same
   values but today's date; nothing is saved until the owner presses Save. Photos and files are never copied. */
const CP_MAP={diaryEdit:()=>'addDiary',healthEdit:()=>'addHealth',medicationEdit:()=>'addMedication',fundEdit:f=>f.elements.kind?.value==='deposit'?'fundDeposit':'fundExpense'};
const CP_SKIP=/^(id|occurred_on|date|record_date|started_at|start_on|end_on|created_at|updated_at|revision|kind|fund_date|photo|file|scope|draft)/;
function cpPaint(){const f=document.querySelector('.modal form[data-form]');if(!f||!Object.hasOwn(CP_MAP,f.dataset.form)||f.parentElement.querySelector('[data-cp-copy]'))return;
 const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.cpCopy='';b.textContent=uiCopy('⧉ 複製成新的一筆（日期改今天）','⧉ Copy as a new entry (dated today)');
 b.addEventListener('click',async()=>{const vals=[...f.elements].filter(e=>e.name&&!CP_SKIP.test(e.name)&&e.type!=='file'&&e.type!=='hidden'&&!e.disabled).map(e=>[e.name,e.type==='checkbox'||e.type==='radio'?(e.checked?e.value:null):e.value,e.type]);
  const action=CP_MAP[f.dataset.form](f);close();await handleAction(action);const nf=document.querySelector('.modal form[data-form]');if(!nf)return;
  for(const [name,value,type] of vals){const els=[...nf.elements].filter(e=>e.name===name);if(!els.length)continue;
   if(type==='checkbox'||type==='radio'){els.forEach(e=>{if(e.type===type)e.checked=value!=null&&e.value===value})}else if(value!=null&&els[0].type!=='file'){els[0].value=value}els.forEach(e=>e.dispatchEvent(new Event('input',{bubbles:true})))}
  if(action==='fundExpense'){
   const minor=Math.round(Math.abs(Number(f.elements.amount.value))*100);
   if(minor>0)fillFundExpense(nf,minor,f.elements.category?.value,f.elements.note.value);
  }
  toast(uiCopy('已帶入舊紀錄的內容，確認後再按保存','Copied the old entry; check it, then press Save'),'info')});
 f.after(b)}
const cpBasePaint=b13Paint;b13Paint=function(root){cpBasePaint(root);try{cpPaint()}catch(e){insightReport(e)}};
/* ======================= Claude batch 23e (v2): saved and recurring expenses (owner picks P2 part 2, P3 part 2; owner feedback 11/10) =======================
   Per pet, on this device. Each item: name, amount, optional category and an optional schedule (weekly / monthly / yearly from a
   start date and time, unlimited or N times). Due items are listed on the fund page. Auto-recording is OFF unless the owner turns
   it on per item; then occurrences due from that day on are recorded when the app is open (there is no background job), each
   at most once (checked against existing expenses with the same amount and name in that period). */
const FT_MAX=20,FT_REPEATS=['none','week','month','year'],FT_AUTO_RUN_MAX=12;
function ftKey(p=currentPet()){return 'pawdays-fund-templates:'+appearanceScope()+':'+(p?.id||'')}
function ftNorm(t){if(!t||typeof t.id!=='string'||typeof t.name!=='string'||!t.name.trim()||t.name.length>30||!/^\d{1,7}(?:\.\d{1,2})?$/.test(String(t.amount)))return null;
 const o={id:t.id,name:t.name.trim(),amount:String(t.amount),category:typeof t.category==='string'&&t.category.length<=24?t.category:null,repeat:FT_REPEATS.includes(t.repeat)?t.repeat:'none',start:validDate(t.start)?t.start:null,time:/^([01]\d|2[0-3]):[0-5]\d$/.test(t.time||'')?t.time:'09:00',count:Number.isInteger(t.count)&&t.count>=1&&t.count<=120?t.count:null,auto:t.auto===true,auto_from:validDate(t.auto_from)?t.auto_from:null,created:validDate(t.created)?t.created:null,done:Array.isArray(t.done)?t.done.filter(validDate).slice(-240):[]};
 if(o.repeat==='none'&&Number.isInteger(t.day)&&t.day>=1&&t.day<=28){const m=localDate().slice(0,8);o.repeat='month';o.start=m+String(t.day).padStart(2,'0');o.created=o.created||m+'01'}
 if(o.repeat!=='none'&&!o.start)o.repeat='none';if(o.repeat==='none')o.auto=false;if(!o.created)o.created=o.start||localDate();return o}
function ftList(p=currentPet()){try{const v=JSON.parse(localStorage.getItem(ftKey(p))||'[]');return Array.isArray(v)?v.map(ftNorm).filter(Boolean).slice(0,FT_MAX):[]}catch{return []}}
function ftSave(list,p=currentPet()){try{if(list.length)localStorage.setItem(ftKey(p),JSON.stringify(list));else localStorage.removeItem(ftKey(p))}catch{throw Error(uiCopy('這台裝置無法保存設定','This device cannot save settings'))}}
function ftMinor(t,p=currentPet()){return Math.round(Number(t.amount)*100)}
function ftOcc(t,i){const [y,m,d]=t.start.split('-').map(Number);if(t.repeat==='week')return localDate(new Date(y,m-1,d+7*i));
 const last=(yy,mm)=>new Date(yy,mm+1,0).getDate();if(t.repeat==='month'){const mm=m-1+i,yy=y+Math.floor(mm/12),mo=((mm%12)+12)%12;return localDate(new Date(yy,mo,Math.min(d,last(yy,mo))))}
 if(t.repeat==='year')return localDate(new Date(y+i,m-1,Math.min(d,last(y+i,m-1))));return null}
function ftAt(t,day){return new Date(day+'T'+t.time+':00').getTime()}
/* Occurrences whose date and time have passed (newest last), bounded. */
function ftDueOcc(t,now=Date.now()){if(t.repeat==='none')return [];const out=[];for(let i=0;i<600;i++){if(t.count&&i>=t.count)break;const d=ftOcc(t,i);if(ftAt(t,d)>now)break;out.push([d,ftOcc(t,i+1)])}return out.slice(-60)}
function ftNext(t,now=Date.now()){if(t.repeat==='none')return null;for(let i=0;i<600;i++){if(t.count&&i>=t.count)return null;const d=ftOcc(t,i);if(ftAt(t,d)>now)return d}return null}
function ftRecorded(t,occ,next,petId){if(t.done.includes(occ))return true;const minor=ftMinor(t);return meta.state.fund_transactions.some(r=>r.pet_id===petId&&r.kind==='expense'&&Math.round(Number(r.amount_minor))===minor&&String(r.note||'').includes(t.name)&&String(r.occurred_on)>=occ&&(!next||String(r.occurred_on)<next))}
function ftPending(t,petId){const from=addDays(t.created,-31);return ftDueOcc(t).filter(([d,n])=>d>=from&&!ftRecorded(t,d,n,petId))}
function ftDue(p=currentPet()){return ftList(p).map(t=>({t,pend:ftPending(t,p?.id)})).filter(x=>x.pend.length)}
const FT_WD=[['日','Sun'],['一','Mon'],['二','Tue'],['三','Wed'],['四','Thu'],['五','Fri'],['六','Sat']];
function ftWhen(t){if(t.repeat==='none'||!t.start)return '';const [y,m,d]=t.start.split('-').map(Number),wd=FT_WD[new Date(y,m-1,d).getDay()];
 const base=t.repeat==='week'?uiCopy('每週'+wd[0],'Every '+wd[1]):t.repeat==='month'?uiCopy('每月 '+d+' 日'+(d>28?'（小月為月底）':''),'Monthly on day '+d+(d>28?' (month end in short months)':'')):uiCopy('每年 '+m+'/'+d,'Yearly on '+m+'/'+d);
 return base+' '+t.time+uiCopy('・'+(t.count?'共 '+t.count+' 次':'不限次數'),' · '+(t.count?t.count+' times':'no end'))}
async function ftUse(id){
 const [tid,occ]=String(id||'').split('|'),scope=fundEntryScope(),t=ftList().find(x=>x.id===tid);
 if(!t)throw Error(uiCopy('找不到目前毛孩的支出捷徑，請重新整理基金頁。','This pet’s expense shortcut could not be found. Refresh the fund page.'));
 await handleAction('fundExpense');
 const sheet=document.querySelector('.modal'),form=sheet?.querySelector('form[data-form=fund]');
 if(scope!==fundEntryScope()||form?.elements.kind.value!=='expense')throw Error(uiCopy('目前毛孩或幣別已變更，請重新開啟。','The pet or currency changed. Reopen the expense form.'));
 fillFundExpense(form,ftMinor(t),t.category,t.name,occ);
 sheet._initial=modalDraftSnapshot(sheet);
 toast(uiCopy('已帶入「'+t.name+'」，確認後按保存','Filled in “'+t.name+'”; check it and press Save'),'info')}
function ftCats(){return [...new Set([...FUND_CATS.map(([c])=>c),...insightExpenses().map(r=>fundParts(r).cat).filter(Boolean)])].slice(0,16)}
function ftSheet(editId){const p=currentPet();if(!p)return;const list=ftList(),e=list.find(x=>x.id===editId)||null,rep=e?.repeat||'none',cats=ftCats(),cat=e?.category||'';
 const radio=(name,val,label,on)=>'<label class="cp-opt"><input type="radio" name="'+name+'" value="'+esc(val)+'"'+(on?' checked':'')+'><span>'+esc(label)+'</span></label>';
 const item=t=>{const next=ftNext(t),pend=ftPending(t,p.id).length;return '<li class="ft-item" data-ft-item="'+esc(t.id)+'"><div class="ft-item-top"><strong>'+esc(t.name)+'</strong><strong class="money-neg">'+esc(formatMoney(ftMinor(t)))+'</strong></div>'+
  '<p class="ft-item-sub">'+esc([t.category,t.repeat==='none'?uiCopy('常用（按一下帶入）','Saved (tap to fill in)'):ftWhen(t)].filter(Boolean).join(' · '))+(t.repeat!=='none'?'<br>'+esc(next?uiCopy('下次：'+next,'Next: '+next):uiCopy('次數已用完','All occurrences passed'))+(pend?' · <b class="ft-late">'+esc(uiCopy(pend+' 次還沒記',pend+' not recorded'))+'</b>':''):'')+'</p>'+
  '<div class="ft-item-actions">'+(t.repeat!=='none'?'<button type="button" class="ft-switch" role="switch" aria-checked="'+t.auto+'" data-action="ftAuto" data-id="'+esc(t.id)+'"><span class="ft-knob" aria-hidden="true"></span>'+esc(uiCopy('自動記帳','Auto-record'))+'</button>':'')+
  '<button type="button" class="button outline" data-action="ftEdit" data-id="'+esc(t.id)+'">'+esc(uiCopy('編輯','Edit'))+'</button><button type="button" class="button outline ft-del" data-action="ftDelete" data-id="'+esc(t.id)+'" data-ft-scope="'+esc(fundEntryScope())+'">'+esc(uiCopy('刪除','Delete'))+'</button></div></li>'};
 const form=(list.length<FT_MAX||e)?'<form data-form="ftAdd" data-pet="'+esc(p.id)+'"'+(e?' data-edit="'+esc(e.id)+'"':'')+'><h4 class="ft-form-title">'+esc(e?uiCopy('編輯「'+e.name+'」','Edit “'+e.name+'”'):uiCopy('新增一項','Add an item'))+'</h4>'+
  '<label class="field" for="ft-name">'+esc(uiCopy('名稱（會寫進支出備註）','Name (goes into the note)'))+'</label><input class="input" id="ft-name" name="name" maxlength="30" required value="'+esc(e?.name||'')+'" placeholder="'+esc(uiCopy('例如：寵物保險、飼料','e.g. Pet insurance, food'))+'">'+
  '<label class="field" for="ft-amount">'+esc(uiCopy('金額','Amount'))+'</label><input class="input" id="ft-amount" name="amount" inputmode="decimal" maxlength="12" data-no-quick required value="'+esc(e?.amount||'')+'" placeholder="0">'+
  '<fieldset class="cp-q"><legend class="field">'+esc(uiCopy('分類（可不選）','Category (optional)'))+'</legend><div class="cp-opts">'+radio('category','',uiCopy('不指定','None'),!cat)+cats.map(c=>radio('category',c,((FUND_CATS.find(([n])=>n===c)||[])[1]||'🏷️')+' '+(typeof dataLabel==='function'?dataLabel(c):c),cat===c)).join('')+'</div></fieldset>'+
  '<fieldset class="cp-q"><legend class="field">'+esc(uiCopy('多久一次','How often'))+'</legend><div class="cp-opts ft-grid">'+[['none',uiCopy('不重複（只當常用按鈕）','No repeat (quick button only)')],['week',uiCopy('每週','Weekly')],['month',uiCopy('每月','Monthly')],['year',uiCopy('每年','Yearly')]].map(([v,l])=>radio('repeat',v,l,rep===v)).join('')+'</div></fieldset>'+
  '<div class="ft-sched" data-ft-sched'+(rep==='none'?' hidden':'')+'><div class="time-row two"><div><label class="field" for="ft-start">'+esc(uiCopy('第一次日期','First date'))+'</label><input class="input" type="date" id="ft-start" name="start" value="'+esc(e?.start||localDate())+'"></div><div><label class="field" for="ft-time">'+esc(uiCopy('時間','Time'))+'</label><input class="input" type="time" id="ft-time" name="time" value="'+esc(e?.time||'09:00')+'"></div></div>'+
  '<p class="caption" data-ft-when></p>'+
  '<fieldset class="cp-q"><legend class="field">'+esc(uiCopy('重複次數','How many times'))+'</legend><div class="cp-opts">'+radio('count_mode','none',uiCopy('不限次數','No end'),!e?.count)+radio('count_mode','n',uiCopy('指定次數','Set a number'),!!e?.count)+'</div><input class="input ft-count" name="count" inputmode="numeric" data-no-quick maxlength="3" value="'+esc(e?.count||'')+'" aria-label="'+esc(uiCopy('重複幾次（1～120）','Number of times (1–120)'))+'" placeholder="'+esc(uiCopy('幾次（1～120），例如 12','Times (1–120), e.g. 12'))+'"></fieldset>'+
  '<label class="ft-auto-row"><input type="checkbox" name="auto"'+(e?.auto?' checked':'')+'><span><strong>'+esc(uiCopy('自動記帳','Auto-record'))+'</strong><small>'+esc(uiCopy('打開後，從今天起每次到期會自動記一筆支出（App 打開時才補記，不會在背景扣款）；關閉時只在基金頁提醒。','When on, each occurrence from today is recorded for you when the app is open (nothing runs in the background). When off, the fund page only reminds you.'))+'</small></span></label></div>'+
  '<button type="submit" class="button wide">'+esc(e?uiCopy('保存修改','Save changes'):uiCopy('加入','Add'))+'</button>'+(e?'<button type="button" class="button outline wide" data-action="ftManage">'+esc(uiCopy('取消編輯','Cancel'))+'</button>':'')+'</form>':'<p class="caption">'+esc(uiCopy('最多 '+FT_MAX+' 項','Up to '+FT_MAX+' items'))+'</p>';
 modal(uiCopy('常用與固定支出','Saved and recurring expenses'),'<div class="card-note ft-help"><p>'+esc(uiCopy('🔘 常用：基金頁按一下，就帶入支出表單，確認後保存。','🔘 Saved: one tap on the fund page fills in the expense form; check it and save.'))+'</p><p>'+esc(uiCopy('🔁 固定：設定日期與重複方式，到期會提醒；也可以打開「自動記帳」。','🔁 Recurring: set the date and how often; you are reminded when due, or turn on Auto-record.'))+'</p><p>'+esc(uiCopy('只存在這台裝置、這隻毛孩。','Saved on this device, for this pet only.'))+'</p></div>'+
  (list.length&&!e?'<ul class="ft-list">'+list.map(item).join('')+'</ul>':'')+form);
 const f=document.querySelector('.modal form[data-form=ftAdd]');if(f)ftFormSync(f)}
function ftFormSync(f){const rep=f.querySelector('input[name=repeat]:checked')?.value||'none',box=f.querySelector('[data-ft-sched]');if(box)box.hidden=rep==='none';
 const cnt=f.elements.count;if(cnt)cnt.hidden=f.querySelector('input[name=count_mode]:checked')?.value!=='n';
 const w=f.querySelector('[data-ft-when]');if(w){const t=ftNorm({id:'x',name:'x',amount:'1',repeat:rep,start:f.elements.start?.value,time:f.elements.time?.value});w.textContent=t&&t.repeat!=='none'?uiCopy('→ ','→ ')+ftWhen({...t,count:null}).replace(/[・·][^・·]*$/,'').trim():''}}
function ftSubmit(form){const p=currentPet();if(!p||p.id!==form.dataset.pet)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const el=form.elements,name=String(el.name.value).trim(),amount=String(el.amount.value).trim().replace(/,/g,''),cat=form.querySelector('input[name=category]:checked')?.value||'',repeat=form.querySelector('input[name=repeat]:checked')?.value||'none';
 if(!name||name.length>30)throw Error(uiCopy('名稱請填 1 到 30 字','Name must be 1–30 characters'));
 if(!/^\d{1,7}(?:\.\d{1,2})?$/.test(amount)||!(Number(amount)>0))throw Error(uiCopy('金額請填大於 0 的數字（最多兩位小數）','Enter an amount above 0 with up to two decimals'));
 if(petCurrency(p)==='TWD'&&!/^\d+$/.test(amount))throw Error(uiCopy('新台幣金額請填整數','TWD amounts must be whole numbers'));
 if(!FT_REPEATS.includes(repeat))throw Error(uiCopy('請選擇多久一次','Choose how often'));
 let start=null,time='09:00',count=null,auto=false;
 if(repeat!=='none'){start=String(el.start.value);time=String(el.time.value);if(!validDate(start))throw Error(uiCopy('請填第一次日期','Enter the first date'));if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error(uiCopy('請填時間','Enter a time'));
  if(form.querySelector('input[name=count_mode]:checked')?.value==='n'){const c=String(el.count.value).trim();if(!/^\d{1,3}$/.test(c)||+c<1||+c>120)throw Error(uiCopy('重複次數請填 1 到 120','Number of times must be 1–120'));count=+c}
  auto=el.auto.checked}
 const list=ftList(p),old=list.find(x=>x.id===form.dataset.edit);if(!old&&list.length>=FT_MAX)throw Error(uiCopy('最多 '+FT_MAX+' 項','Up to '+FT_MAX+' items'));
 if(list.some(x=>x.id!==old?.id&&x.name===name))throw Error(uiCopy('已經有同名的項目「'+name+'」','You already have an item named “'+name+'”'));
 const sameSched=old&&old.repeat===repeat&&old.start===start&&old.time===time;
 const t={id:old?.id||'ft-'+uuid().replace(/[^a-z0-9]/gi,'').slice(-10),name,amount,category:cat||null,repeat,start,time,count,auto,auto_from:auto?(old?.auto&&sameSched?old.auto_from:localDate()):null,created:sameSched?old.created:localDate(),done:sameSched?[...new Set([...old.done,...ftDueOcc(old).filter(([d,n])=>ftRecorded(old,d,n,p.id)).map(([d])=>d)])].slice(-240):[]};
 ftSave(old?list.map(x=>x.id===old.id?t:x):[...list,t],p);toast(old?uiCopy('已更新「'+name+'」','Updated “'+name+'”'):uiCopy('已加入「'+name+'」','Added “'+name+'”'),'success');ftSheet();render();ftAutoSoon()}
/* Auto-record due occurrences for every pet with auto items on this device. */
let ftAutoBusy=false,ftAutoBlockedUntil=0,ftAutoTimer=0;
function ftAutoSoon(){clearTimeout(ftAutoTimer);ftAutoTimer=setTimeout(()=>ftAutoRun().catch(e=>insightReport(e)),400)}
async function ftAutoRun(){if(ftAutoBusy||Date.now()<ftAutoBlockedUntil||!meta.state?.pets?.length||meta.busy)return;ftAutoBusy=true;const saved=[];
 try{const scope=appearanceScope(),now=Date.now();
  for(const p of meta.state.pets){if(isMemorialPet(p))continue;const list=ftList(p);if(!list.some(t=>t.auto))continue;let changed=false;
   for(const t of list){if(!t.auto||!t.auto_from)continue;for(const [d,n] of ftDueOcc(t,now)){if(saved.length>=FT_AUTO_RUN_MAX)break;if(d<t.auto_from||ftRecorded(t,d,n,p.id))continue;
     if(appearanceScope()!==scope)return;const owner_id=meta.user?.id;
     const values={pet_id:p.id,kind:'expense',amount_minor:ftMinor(t,p),note:fundNote('expense',t.category||'',t.name+uiCopy('（固定支出自動記帳）',' (auto-recorded)')).slice(0,300),occurred_on:d};
     await write('fund_transactions',owner_id?{...values,owner_id}:values);t.done=[...t.done,d].slice(-240);changed=true;saved.push(p.name+' '+t.name+' '+d.slice(5))}}
   if(changed)ftSave(list,p)}}
 catch(e){ftAutoBlockedUntil=Date.now()+600000;toast(uiCopy('固定支出自動記帳沒有完成：','Auto-record did not finish: ')+(e?.message||e),'error')}
 finally{ftAutoBusy=false}
 if(saved.length){toast(uiCopy('已自動記帳 '+saved.length+' 筆：','Auto-recorded '+saved.length+': ')+saved.slice(0,3).join('、')+(saved.length>3?'…':''),'success');render()}}
function ftPaint(){const box=document.querySelector('#screen [data-fund-savings]');if(!box||box.nextElementSibling?.matches('[data-ft]'))return;const list=ftList(),due=ftDue();
 const el=document.createElement('section');el.className='panel fund-recurring';el.dataset.ft='';el.innerHTML=(due.length?'<div class="ft-due" role="status">'+due.map(({t,pend})=>{const [d]=pend.at(-1);return '<div class="ft-due-row"><p>📅 '+esc(uiCopy('「'+t.name+'」'+d.slice(5).replace('-','/')+' 到期還沒記'+(pend.length>1?'（共 '+pend.length+' 次）':''),'“'+t.name+'” due '+d.slice(5).replace('-','/')+', not recorded'+(pend.length>1?' ('+pend.length+' times)':'')))+'</p><div class="ft-due-actions"><button type="button" class="button" data-action="ftUse" data-id="'+esc(t.id+'|'+d)+'">'+esc(uiCopy('記這筆','Record it'))+'</button><button type="button" class="button outline" data-action="ftSkip" data-id="'+esc(t.id+'|'+d)+'">'+esc(uiCopy('這次略過','Skip this one'))+'</button></div></div>'}).join('')+'</div>':'')+
  '<h4 class="fs-sub">'+esc(uiCopy('常用與固定支出','Saved and recurring'))+'</h4><button type="button" class="button outline wide ft-manage" data-action="ftManage">'+esc(list.length?uiCopy('⚙️ 管理常用與固定支出','⚙️ Manage saved and recurring'):uiCopy('＋ 新增常用或固定支出','＋ Add a saved or recurring expense'))+'</button>';box.after(el)}
const ftBaseAction=handleAction;handleAction=async function(action,id,...rest){
 if(action==='ftManage')return ftSheet();if(action==='ftEdit')return ftSheet(id);if(action==='ftUse')return ftUse(id);
 if(action==='ftSkip'){const [tid,occ]=String(id||'').split('|'),list=ftList(),t=list.find(x=>x.id===tid);if(!t||!validDate(occ))return;t.done=[...t.done,occ].slice(-240);ftSave(list);toast(uiCopy('已略過「'+t.name+'」'+occ+' 這次','Skipped “'+t.name+'” on '+occ),'success');return render()}
 if(action==='ftAuto'){const list=ftList(),t=list.find(x=>x.id===id);if(!t||t.repeat==='none')return;
  if(!t.auto&&!confirm(uiCopy('打開「'+t.name+'」的自動記帳？\n\n從今天起，每次到期（'+ftWhen(t)+'）會自動記一筆 '+formatMoney(ftMinor(t))+' 的支出。App 打開時才會補記，不會在背景扣款；記錯可以在基金紀錄刪除。','Turn on auto-record for “'+t.name+'”?\n\nFrom today, each due date ('+ftWhen(t)+') records a '+formatMoney(ftMinor(t))+' expense when the app is open. Nothing runs in the background; you can delete a wrong entry from the fund records.')))return;
  t.auto=!t.auto;t.auto_from=t.auto?localDate():null;ftSave(list);toast(t.auto?uiCopy('已打開自動記帳','Auto-record on'):uiCopy('已關閉自動記帳，之後只提醒','Auto-record off; reminders only'),'success');ftSheet();render();if(t.auto)ftAutoSoon();return}
 if(action==='ftDelete'){
  const button=document.querySelector('.modal [data-action=ftDelete][data-id="'+CSS.escape(id||'')+'"]'),list=ftList(),item=list.find(x=>x.id===id);
  if(!button?.isConnected||!item||button.dataset.ftScope!==fundEntryScope())return;
  if(button.dataset.confirm!=='1'){
   button.dataset.confirm='1';
   button.textContent=uiCopy('再按一次刪除範本，已記的支出會保留','Tap again to delete the template. Saved expenses are kept.');
   return;
  }
  ftSave(list.filter(x=>x.id!==id));toast(uiCopy('已刪除支出範本','Expense template deleted'),'success');ftSheet();render();return;
 }
 return ftBaseAction(action,id,...rest)};
const ftBaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){if(form.dataset.form==='ftAdd')return ftSubmit(form);return ftBaseSubmit(form,submitter)};
const ftBasePaint=b13Paint;b13Paint=function(root){ftBasePaint(root);try{ftPaint();if(meta.state?.pets?.length&&Date.now()-(ftAutoRun.last||0)>60000){ftAutoRun.last=Date.now();ftAutoSoon()}}catch(e){insightReport(e)}};
document.addEventListener('change',e=>{const f=e.target?.closest?.('form[data-form=ftAdd]');if(f)ftFormSync(f)});
document.addEventListener('input',e=>{const f=e.target?.closest?.('form[data-form=ftAdd]');if(f&&['start','time'].includes(e.target.name))ftFormSync(f)});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'){ftAutoRun.last=Date.now();ftAutoSoon()}});
(function(){if(document.getElementById('ft-css'))return;const s=document.createElement('style');s.id='ft-css';s.textContent=
 '.ft-grid{display:grid!important;grid-template-columns:1fr 1fr 1fr}.ft-grid .cp-opt:first-child{grid-column:1/-1}.ft-grid .cp-opt span{width:100%;justify-content:center}.ft-manage{margin-top:10px}'+
 '.ft-due{border:1.5px solid #8a5300;border-radius:14px;padding:10px 12px;margin-top:10px;display:grid;gap:10px}.ft-due p{margin:0;font-weight:700;line-height:1.5}.ft-due-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}.ft-due-actions .button{min-height:44px;margin:0}'+
 '.ft-help p{margin:2px 0}.ft-list{list-style:none;padding:0;margin:12px 0;display:grid;gap:10px}.ft-item{border:1.5px solid var(--line);border-radius:14px;padding:12px;background:var(--paper)}.ft-item-top{display:flex;justify-content:space-between;gap:8px;font-size:16px}.ft-item-sub{margin:6px 0 10px;color:var(--muted);font-size:13px;line-height:1.6}.ft-late{color:#a8321e}[data-theme=dark] .ft-late{color:#ffb4a3}'+
 '.ft-item-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.modal .ft-item-actions .button{margin:0;min-height:44px;flex:1 1 72px}.ft-del{color:var(--danger)!important}'+
 '.ft-switch{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 12px 0 6px;border-radius:999px;border:1.5px solid var(--line);background:var(--paper);color:var(--ink);font-weight:700;flex:2 1 140px}.ft-knob{width:40px;height:24px;border-radius:999px;background:#8d978f;position:relative;flex:none}.ft-knob::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:left .15s}.ft-switch[aria-checked=true] .ft-knob{background:var(--action-bg,var(--green))}.ft-switch[aria-checked=true] .ft-knob::after{left:19px}'+
 '.ft-form-title{font-size:17px;margin:16px 0 4px}.ft-sched{margin-top:6px}.ft-count{margin-top:8px}.ft-auto-row{display:flex;gap:10px;align-items:flex-start;margin-top:12px;padding:12px;border:1.5px solid var(--line);border-radius:14px}.ft-auto-row input{width:24px;height:24px;flex:none;margin-top:2px;accent-color:var(--green)}.ft-auto-row span{display:grid;gap:4px}.ft-auto-row small{color:var(--muted);line-height:1.6}';document.head.append(s)})();
/* Batch 23f home record cards were removed on 11/10 at the owner's request: home keeps 快速記錄 only (no duplicate 最近紀錄). */
/* ======================= Claude batch 23g: care profile (owner picks P5/P6/P7) =======================
   One sheet of tap-to-choose answers stored in pets.profile_details.care_profile (records only, no scoring or diagnosis).
   Cloud accounts rely on v42 (confirmed applied 11/28; see docs/CLAUDE_BATCH22_SUPPLIES_20261109.md); supCloudError explains any refusal.
   Answers are added once to the vet pack / handoff text when those sheets open. */
const CP_U=['不確定','Not sure'];
const CP_DEF=[
 ['baseline',['🩺 健康基準（建檔當下）','🩺 Health baseline'],[
  ['body',['體態','Body condition'],[['過瘦','Underweight'],['標準','Healthy'],['過重','Overweight'],CP_U]],
  ['coat',['毛況','Coat'],[['很好','Good'],['普通','Fair'],['較差','Poor'],CP_U]],
  ['teeth',['牙齒','Teeth'],[['乾淨','Clean'],['輕微牙結石','Some tartar'],['牙結石或口臭','Tartar or bad breath'],['沒檢查過','Never checked']]],
  ['eyes',['眼睛耳朵','Eyes & ears'],[['正常','Normal'],['偶爾分泌物','Occasional discharge'],['常有狀況','Frequent issues'],CP_U]],
  ['lumps',['腫塊','Lumps'],[['沒有','None'],['有','Yes'],CP_U]],
  ['mobility',['行動','Mobility'],[['正常','Normal'],['有點僵硬','A little stiff'],['明顯不便','Clearly limited'],CP_U]]]],
 ['lifestyle',['🏃 作息與飲食','🏃 Routine & diet'],[
  ['activity',['活動量','Activity'],[['低','Low'],['中','Moderate'],['高','High']]],
  ['walks',['每天散步','Walks a day'],[['0','0'],['1','1'],['2','2'],['3 次以上','3+']]],
  ['personality',['個性','Personality'],[['很親人','Very friendly'],['普通','Average'],['怕生','Shy'],['容易緊張','Easily stressed']]],
  ['alone',['平常獨處','Usually alone'],[['很少','Rarely'],['2 小時內','Under 2 h'],['2～4 小時','2–4 h'],['4～8 小時','4–8 h'],['8 小時以上','8 h+']]],
  ['food',['主食','Main food'],[['乾糧','Dry'],['濕食','Wet'],['生食','Raw'],['自煮','Home-cooked'],['混合','Mixed']],'multi'],
  ['meals',['每天幾餐','Meals a day'],[['1','1'],['2','2'],['3','3'],['自由取食','Free-fed']]],
  ['food_allergy',['食物過敏','Food allergies'],[['沒有','None'],['有','Yes'],CP_U]]]],
 ['health',['💊 疾病、用藥與疫苗概況','💊 Conditions, medicines & vaccines'],[
  ['conditions',['已知狀況（可複選）','Known conditions'],[['關節','Joints'],['糖尿病','Diabetes'],['腎臟','Kidneys'],['心臟','Heart'],['皮膚','Skin'],['過敏','Allergies'],['甲狀腺','Thyroid'],['體重','Weight'],['都沒有','None']],'multi'],
  ['supplements',['吃保健品','Supplements'],[['有','Yes'],['沒有','No'],CP_U]],
  ['parasite',['驅蟲／除蚤','Parasite prevention'],[['定期','Regular'],['不定期','Sometimes'],['沒有','None'],CP_U]],
  ['reaction',['藥物不良反應','Bad reactions to medicine'],[['沒有','None'],['有過','Yes'],CP_U]],
  ['core_vaccine',['基礎疫苗','Core vaccines'],[['有','Yes'],['沒有','No'],['不知道','Don’t know']]],
  ['rabies',['狂犬病疫苗','Rabies vaccine'],[['有','Yes'],['沒有','No'],['不知道','Don’t know']]],
  ['checkup',['上次健檢','Last check-up'],[['半年內','Within 6 months'],['6～12 個月','6–12 months'],['超過一年','Over a year'],['不記得','Don’t remember']]]]]];
const CP_NOTE_MAX=200,CP_OTHER_MAX=40,CP_EXTRA_MAX=5,CP_OTHER='__other';
/* Each question also has a ✏️ 自填 choice (stored as <key>_other) and each section takes up to 5 owner-named items (_extra). */
function cpText(v,max){return typeof v==='string'?v.replace(/[\u0000-\u001f]/g,' ').trim().slice(0,max):''}
function cpGet(p=currentPet()){const v=p?.profile_details?.care_profile;if(!v||typeof v!=='object'||Array.isArray(v))return {};const out={};const put=(sec,k,x)=>(out[sec]||(out[sec]={}))[k]=x;
 for(const [sec,,qs] of CP_DEF){for(const [k,,opts,multi] of qs){const x=v[sec]?.[k];const ok=o=>opts.some(([zh])=>zh===o);if(multi?Array.isArray(x)&&x.length&&x.every(ok):typeof x==='string'&&ok(x))put(sec,k,multi?x.slice(0,opts.length):x);const o=cpText(v[sec]?.[k+'_other'],CP_OTHER_MAX);if(o)put(sec,k+'_other',o)}
  const ex=Array.isArray(v[sec]?._extra)?v[sec]._extra.slice(0,CP_EXTRA_MAX).map(e=>({l:cpText(e?.l,20),v:cpText(e?.v,60)})).filter(e=>e.l&&e.v):[];if(ex.length)put(sec,'_extra',ex)}
 const note=cpText(v.note,CP_NOTE_MAX);if(note)out.note=note;if(validDate(v.as_of))out.as_of=v.as_of;return out}
function cpCount(c){return CP_DEF.reduce((n,[sec,,qs])=>n+qs.filter(([k])=>(c[sec]?.[k]!=null&&(!Array.isArray(c[sec][k])||c[sec][k].length))||c[sec]?.[k+'_other']).length,0)}
function cpExtraRow(sec,i,e){return '<div class="cp-extra-row"><input class="input" name="'+sec+'._extra.l.'+i+'" maxlength="20" value="'+esc(e?.l||'')+'" aria-label="'+esc(uiCopy('自己新增的項目名稱 '+(i+1),'Item name '+(i+1)))+'" placeholder="'+esc(uiCopy('例：洗澡','e.g. Baths'))+'"><input class="input" name="'+sec+'._extra.v.'+i+'" maxlength="60" value="'+esc(e?.v||'')+'" aria-label="'+esc(uiCopy('自己新增的項目內容 '+(i+1),'Item details '+(i+1)))+'" placeholder="'+esc(uiCopy('例：每月一次','e.g. Monthly'))+'"></div>'}
/* ＋ adds one more empty row, only after the last row has both a name and details; at most CP_EXTRA_MAX rows per section. */
function cpAddExtra(sec){const f=document.querySelector('.modal form[data-form=careProfile]'),box=f?.querySelector('[data-cp-rows="'+sec+'"]');if(!box)return;const rows=box.querySelectorAll('.cp-extra-row'),last=rows[rows.length-1],ins=last?[...last.querySelectorAll('input')]:[];
 const gap=ins.find(x=>!x.value.trim());if(gap){toast(uiCopy('先把這一項的名稱和內容填完，再按＋新增下一項','Fill in this item\'s name and details first, then tap ＋ for the next one'),'error');gap.focus();return}
 if(rows.length>=CP_EXTRA_MAX)return;box.insertAdjacentHTML('beforeend',cpExtraRow(sec,rows.length));box.lastElementChild.querySelector('input').focus();if(rows.length+1>=CP_EXTRA_MAX)f.querySelector('[data-action=cpAddExtra][data-id="'+sec+'"]').hidden=true}
function careProfileSheet(){const p=currentPet();if(!p)return;const c=cpGet(p),total=CP_DEF.reduce((n,[,,qs])=>n+qs.length,0);
 const lab=(zh,en)=>uiCopy(zh,en);
 const body=CP_DEF.map(([sec,[tz,te],qs])=>{const ex=c[sec]?._extra||[];return '<details class="cp-sec"'+(sec==='baseline'?' open':'')+'><summary>'+esc(lab(tz,te))+'</summary>'+qs.map(([k,[qz,qe],opts,multi])=>{const other=c[sec]?.[k+'_other']||'';return '<fieldset class="cp-q"><legend>'+esc(lab(qz,qe))+'</legend><div class="cp-opts">'+opts.map(([oz,oe])=>{const on=multi?(c[sec]?.[k]||[]).includes(oz):c[sec]?.[k]===oz;return '<label class="cp-opt"><input type="'+(multi?'checkbox':'radio')+'" name="'+sec+'.'+k+'" value="'+esc(oz)+'"'+(on?' checked':'')+'><span>'+esc(lab(oz,oe))+'</span></label>'}).join('')+
   '<label class="cp-opt cp-opt-other"><input type="'+(multi?'checkbox':'radio')+'" name="'+sec+'.'+k+'" value="'+CP_OTHER+'"'+(other?' checked':'')+'><span>✏️ '+esc(lab('自填','Write my own'))+'</span></label></div>'+
   '<input class="input cp-other" name="'+sec+'.'+k+'._other" maxlength="'+CP_OTHER_MAX+'" value="'+esc(other)+'" aria-label="'+esc(lab(qz+'：自己填寫',qe+': your own words'))+'" placeholder="'+esc(lab('自己寫（最多 '+CP_OTHER_MAX+' 字）','Your own words (up to '+CP_OTHER_MAX+' characters)'))+'"></fieldset>'}).join('')+
  '<div class="cp-extra"><p class="cp-extra-title">'+esc(lab('自己新增項目（可留空）','Your own items (optional)'))+'</p>'+'<div class="cp-extra-head" aria-hidden="true"><span>'+esc(lab('名稱','Name'))+'</span><span>'+esc(lab('內容','Details'))+'</span></div><div class="cp-extra-rows" data-cp-rows="'+sec+'">'+Array.from({length:Math.max(1,Math.min(CP_EXTRA_MAX,ex.length))},(_,i)=>cpExtraRow(sec,i,ex[i])).join('')+'</div><button type="button" class="button outline cp-extra-add" data-action="cpAddExtra" data-id="'+sec+'"'+(ex.length>=CP_EXTRA_MAX?' hidden':'')+'>'+esc(lab('＋ 再新增一項','＋ Add another'))+'</button></div></details>'}).join('');
 modal(uiCopy(p.name+' 照護檔案',p.name+': care profile'),'<form data-form="careProfile" data-pet="'+esc(p.id)+'"><p class="caption">'+esc(uiCopy('點選就好，不知道可以略過；沒有合適的選項就按「✏️ 自填」。已填 '+cpCount(c)+'／'+total+' 題。只是紀錄，會帶入看診準備包和照護交接卡，不做任何判斷。','Just tap; skip anything you are unsure of, or use “✏️ Write my own”. '+cpCount(c)+' of '+total+' answered. Records only; added to the vet pack and handoff card, never assessed.'))+'</p>'+body+
  '<label class="field" for="cp-note">'+esc(uiCopy('補充（例如：過敏食材、不良反應的藥名）','Notes (e.g. allergy foods, medicine that caused a reaction)'))+'</label><textarea class="input" id="cp-note" name="note" maxlength="'+CP_NOTE_MAX+'" rows="3">'+esc(c.note||'')+'</textarea>'+
  '<button type="submit" class="button wide">'+esc(uiCopy('保存照護檔案','Save care profile'))+'</button></form>')}
async function careProfileSubmit(form){const p=currentPet();if(!p||p.id!==form.dataset.pet)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const out={},put=(sec,k,x)=>(out[sec]||(out[sec]={}))[k]=x;
 for(const [sec,[tz,te],qs] of CP_DEF){for(const [k,[qz,qe],opts,multi] of qs){const picked=[...form.querySelectorAll('input[name="'+sec+'.'+k+'"]:checked')].map(e=>e.value);const els=picked.filter(v=>opts.some(([zh])=>zh===v));
   const raw=String(form.elements[sec+'.'+k+'._other']?.value||'').trim();if(raw.length>CP_OTHER_MAX)throw Error(uiCopy(qz+'：自填最多 '+CP_OTHER_MAX+' 字',qe+': up to '+CP_OTHER_MAX+' characters'));
   if(picked.includes(CP_OTHER)){if(!raw)throw Error(uiCopy('「'+qz+'」選了自填，請寫下內容，或改選其他選項','“'+qe+'”: write your own words, or pick another option'));put(sec,k+'_other',cpText(raw,CP_OTHER_MAX))}
   if(els.length)put(sec,k,multi?els:els[0])}
  const ex=[];for(let i=0;i<CP_EXTRA_MAX;i++){const l=String(form.elements[sec+'._extra.l.'+i]?.value||'').trim(),v=String(form.elements[sec+'._extra.v.'+i]?.value||'').trim();if(!l&&!v)continue;if(!l||!v)throw Error(uiCopy(tz.replace(/^\S+\s/,'')+'：自己新增的項目請同時填名稱和內容',te.replace(/^\S+\s/,'')+': fill in both the item name and its details'));ex.push({l:cpText(l,20),v:cpText(v,60)})}
  if(ex.length)put(sec,'_extra',ex)}
 const note=String(form.elements.note.value).trim();if(note.length>CP_NOTE_MAX)throw Error(uiCopy('補充最多 '+CP_NOTE_MAX+' 字','Notes: up to '+CP_NOTE_MAX+' characters'));if(note)out.note=note;out.as_of=localDate();
 const row=await write('pets',{profile_details:{...(p.profile_details||{}),care_profile:out}},'update',p.id);if(!row)return;await afterWrite(uiCopy('已保存照護檔案','Care profile saved'))}
function cpLines(p=currentPet()){const c=cpGet(p);if(!cpCount(c)&&!c.note&&!CP_DEF.some(([sec])=>c[sec]?._extra))return '';const lines=[uiCopy('【照護檔案】','【Care profile】'),uiCopy('填寫日期：','Filled in: ')+(c.as_of||'—')];
 for(const [sec,[tz,te],qs] of CP_DEF){const parts=qs.filter(([k])=>c[sec]?.[k]!=null||c[sec]?.[k+'_other']).map(([k,[qz,qe],opts])=>{const v=c[sec][k],tr=o=>{const f=opts.find(([zh])=>zh===o);return f?uiCopy(f[0],f[1]):o};const vals=v==null?[]:Array.isArray(v)?v.map(tr):[tr(v)];if(c[sec][k+'_other'])vals.push(c[sec][k+'_other']);return uiCopy(qz,qe)+uiCopy('：',': ')+vals.join(uiCopy('、',', '))});
  for(const e of c[sec]?._extra||[])parts.push(e.l+uiCopy('：',': ')+e.v);
  if(parts.length)lines.push(uiCopy(tz,te).replace(/^\S+\s/,'')+uiCopy('｜',' | ')+parts.join(uiCopy('；','; ')))}
 if(c.note)lines.push(uiCopy('補充：','Notes: ')+c.note);return lines.join('\n')}
/* Added before enhanceShareSheet splits sections, so 【照護檔案】 becomes its own tickable part; skipped on the assessment table. */
function cpAddToShare(sheet){const ta=sheet?.querySelector('#care-handoff-text');if(!ta||!sheet.querySelector('[data-action=shareCareText]')||sheet.querySelector('.assessment-table'))return;
 const extra=cpLines();if(!extra||ta.value.includes(extra.split('\n')[0]))return;ta.value=ta.value.replace(/\s*$/,'')+'\n'+extra}
const cpfBaseEnhance=enhanceShareSheet;enhanceShareSheet=function(sheet,...rest){try{cpAddToShare(sheet)}catch(e){insightReport(e)}return cpfBaseEnhance(sheet,...rest)};
function cpPaintTile(){const s=document.getElementById('screen'),p=currentPet();if(!s||meta.tab!=='health'||!p)return;const grid=s.querySelector('[data-cl-tools=top] .cl-tools');if(!grid||grid.querySelector('[data-action=careProfile]'))return;
 const c=cpGet(p),total=CP_DEF.reduce((n,[,,qs])=>n+qs.length,0),b=document.createElement('button');b.type='button';b.className='button outline cl-tile';b.dataset.action='careProfile';b.dataset.clTile='';
 b.innerHTML='<span class="cl-ic">🪪 </span>'+esc(uiCopy('照護檔案','Care profile'))+'<span class="cl-sub"><span class="cl-sr"> · </span>'+esc(uiCopy('已填 '+cpCount(c)+'／'+total,cpCount(c)+' of '+total+' answered'))+'</span>';
 const sup=grid.querySelector('[data-action=supplyOpen]');if(sup)sup.before(b);else grid.append(b)}
const cpfBaseAction=handleAction;handleAction=async function(action,id,...rest){if(action==='careProfile')return careProfileSheet();if(action==='cpAddExtra')return cpAddExtra(String(id||''));return cpfBaseAction(action,id,...rest)};
const cpfBaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){if(form.dataset.form==='careProfile')return careProfileSubmit(form);return cpfBaseSubmit(form,submitter)};
const cpfBasePaint=b13Paint;b13Paint=function(root){cpfBasePaint(root);try{cpPaintTile()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('cpf-css'))return;const s=document.createElement('style');s.id='cpf-css';s.textContent=
 '.cp-sec{border:1.5px solid var(--btn-edge,var(--green));border-radius:14px;padding:4px 14px 10px;margin:12px 0}.modal .cp-sec>summary{min-height:48px;display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:19px;font-weight:900;color:var(--ink);border:0;background:none;box-shadow:none;padding:6px 0;margin:0;border-radius:0;list-style:none}:root:root .modal .cp-sec>summary{border:0!important;background:none!important;box-shadow:none!important;padding:6px 0!important}.modal .cp-sec>summary::-webkit-details-marker{display:none}.modal .cp-sec>summary::after{content:"▾";font-size:16px;color:var(--muted);transition:transform .15s}.modal .cp-sec[open]>summary::after{transform:rotate(180deg)}'+
 '.cp-other{display:none;margin-top:8px}.cp-q:has(input[value="__other"]:checked) .cp-other{display:block}.cp-opt-other span{border-style:dashed}.cp-extra{margin-top:12px;padding-top:10px;border-top:1px dashed var(--line)}.cp-extra-title{font-weight:700;font-size:14px;margin:0 0 6px}.cp-extra-row,.cp-extra-head{display:grid;grid-template-columns:2fr 3fr;gap:6px;margin-bottom:6px}.cp-extra-head{font-size:12px;font-weight:700;color:var(--muted);margin-bottom:2px}:root:root .modal .cp-extra-add{width:100%;margin:2px 0 0;min-height:44px}'+
 '.cp-q{border:0;padding:0;margin:8px 0}.cp-q legend{font-weight:700;font-size:14px;margin-bottom:4px}.cp-opts{display:flex;flex-wrap:wrap;gap:6px}'+
 '.cp-opt{position:relative}.cp-opt input{position:absolute;opacity:0;inset:0;margin:0}.cp-opt span{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:999px;border:1.5px solid var(--btn-edge,var(--green));color:var(--green);background:var(--paper);font-weight:700}'+
 '.cp-opt input:checked+span{background:var(--green);color:var(--action-ink,#fff)}.cp-opt input:focus-visible+span{outline:2px solid var(--ink);outline-offset:2px}';document.head.append(s)})();
/* ======================= Claude batch 23h: owner feedback 11/10 (layout, colours, activity editing) =======================
   - Home shortcut row fills the width as equal tiles (emoji above the label) instead of leaving a gap on the right.
   - Month-on-month change and fund amounts use red (more spent / expense) and green (less spent / deposit), with ▲▼ and +/− kept.
   - Activity history: one 編輯 button per row (minutes above it); the sheet edits type, date, start time, minutes and note,
     and holds the two-tap delete. */
const ACT_EDIT_MAX_MIN=600;
const aeBaseDeleteButton=recordDeleteButton;recordDeleteButton=function(table,id,wide=false,...rest){
 if(table==='walk_sessions'&&!wide)return '<button type="button" class="mini-button act-edit" data-action="activityEdit" data-id="'+esc(id)+'" aria-label="'+esc(uiCopy('編輯或刪除這筆活動','Edit or delete this activity'))+'">'+esc(uiCopy('編輯','Edit'))+'</button>';
 return aeBaseDeleteButton(table,id,wide,...rest)};
function aeTime(d){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function activityEditSheet(id){const p=currentPet(),r=meta.state.walk_sessions.find(x=>x.id===id&&x.pet_id===p?.id);if(!r)throw Error(uiCopy('紀錄不存在或不屬於目前毛孩','This record was not found for the current pet'));
 const why=recordDeleteBlocked('walk_sessions',r);if(why)throw Error(why.replace('再刪除','再修改'));const st=new Date(r.started_at),min=Math.max(1,Math.round(Number(r.duration_seconds)/60)),v25=v25Ready(),kind=activityOf(r);
 modal(uiCopy('編輯活動','Edit activity'),'<form data-form="activityEdit" data-id="'+esc(r.id)+'" data-pet="'+esc(p.id)+'">'+
  (v25?'<fieldset class="cp-q"><legend class="field">'+esc(uiCopy('活動','Activity'))+'</legend><div class="ae-types">'+Object.entries(ACTIVITY).map(([k,[em,l]])=>'<label class="ae-type"><input type="radio" name="activity_type" value="'+k+'"'+(k===kind?' checked':'')+'><span><span class="mc-ic" aria-hidden="true">'+em+'</span>'+esc(typeof dataLabel==='function'?dataLabel(l):l)+'</span></label>').join('')+'</div></fieldset>':'')+
  '<div class="time-row two"><div><label class="field" for="ae-date">'+esc(uiCopy('日期','Date'))+'</label><input class="input" type="date" id="ae-date" name="occurred_on" required min="1990-01-01" max="'+localDate()+'" value="'+localDate(st)+'"></div><div><label class="field" for="ae-time">'+esc(uiCopy('開始時間','Start time'))+'</label><input class="input" type="time" id="ae-time" name="start_time" required value="'+aeTime(st)+'"></div></div>'+
  '<label class="field" for="ae-min">'+esc(uiCopy('多久（分鐘）','Minutes'))+'</label><input class="input" id="ae-min" name="minutes" type="number" min="1" max="'+ACT_EDIT_MAX_MIN+'" step="1" inputmode="numeric" data-no-quick required value="'+min+'">'+
  '<div class="quick-minutes" role="group" aria-label="'+esc(uiCopy('快速選擇分鐘','Quick minutes'))+'">'+[10,20,30,45,60].map(n=>'<button type="button" class="chip-button" data-action="pickMinutes" data-id="'+n+'">'+n+uiCopy(' 分',' min')+'</button>').join('')+'</div>'+
  (v25?'<label class="field" for="ae-note">'+esc(uiCopy('備註（可略過）','Note (optional)'))+'</label><input class="input" id="ae-note" name="note" maxlength="500" value="'+esc(r.note||'')+'">':'')+
  '<button type="submit" class="button wide">'+esc(uiCopy('保存修改','Save changes'))+'</button></form><div class="line"></div>'+aeBaseDeleteButton('walk_sessions',r.id,true)+
  '<p class="caption">'+esc(meta.mode==='guest'?uiCopy('刪除要按兩次確認；刪除後 5 秒內可按「復原剛剛的刪除」。','Delete needs two taps; for 5 seconds afterwards you can tap “Undo that delete”.'):uiCopy('刪除要按兩次確認，無法復原。','Delete needs two taps and cannot be undone.'))+'</p>')}
async function activityEditSubmit(form){const p=currentPet(),r=meta.state.walk_sessions.find(x=>x.id===form.dataset.id&&x.pet_id===p?.id);
 if(!p||!r||p.id!==form.dataset.pet)throw Error(uiCopy('目前毛孩已切換或紀錄已不存在，這次沒有保存','The pet changed or the record is gone, so nothing was saved'));
 const why=recordDeleteBlocked('walk_sessions',r);if(why)throw Error(why.replace('再刪除','再修改'));
 const el=form.elements,date=String(el.occurred_on.value),time=String(el.start_time.value),minutes=Number(String(el.minutes.value).trim());
 if(!validRecordDate(date)||date<'1990-01-01'||!TIME_RE.test(time))throw Error(uiCopy('請填寫正確的日期與開始時間','Enter a valid date and start time'));
 if(!Number.isInteger(minutes)||minutes<1||minutes>ACT_EDIT_MAX_MIN)throw Error(uiCopy('時間請填 1 到 '+ACT_EDIT_MAX_MIN+' 分鐘','Minutes must be 1–'+ACT_EDIT_MAX_MIN));
 const start=new Date(date+'T'+time+':00');if(!Number.isFinite(start.getTime())||start.getTime()>Date.now())throw Error(uiCopy('開始時間不可晚於現在','The start time cannot be in the future'));
 const values={started_at:start.toISOString(),ended_at:activityEnd(start,minutes).toISOString(),duration_seconds:minutes*60};
 if(v25Ready()){const k=form.querySelector('input[name=activity_type]:checked')?.value;if(k&&Object.hasOwn(ACTIVITY,k))values.activity_type=k;const note=String(el.note?.value||'').trim();if(note.length>500)throw Error(uiCopy('備註請在 500 字內','Note: up to 500 characters'));values.note=note}
 const row=await write('walk_sessions',values,'update',r.id);if(!row)return;await afterWrite(uiCopy('已更新活動紀錄','Activity updated'))}
/* One month comparison is enough: the summary at the top carries it (coloured), so the older insight line is dropped. */
b19MonthLine=function(){return ''};
function fdPaint(){document.querySelectorAll('#screen .fund-month .fund-diff:not([data-fs-vs])').forEach(el=>{const t=el.textContent;el.dataset.fsVs=/多|more/.test(t)?'up':/少|less/.test(t)?'down':'none'})}
function mcTilePaint(){document.querySelectorAll('#screen .mc-shortcuts .mini-button:not([data-mc-tile])').forEach(b=>{const m=/^(\S+)\s+(.+)$/u.exec(b.textContent.trim());if(!m)return;b.dataset.mcTile='';b.replaceChildren();const i=document.createElement('span');i.className='mc-ic';i.setAttribute('aria-hidden','true');i.textContent=m[1];const l=document.createElement('span');l.textContent=m[2];b.append(i,l)})}
const aeBaseAction=handleAction;handleAction=async function(action,id,...rest){if(action==='activityEdit')return activityEditSheet(id);const ef=document.querySelector('.modal form[data-form=activityEdit]');if(action==='pickMinutes'&&ef){ef.elements.minutes.value=String(Number(id));ef.querySelectorAll('[data-action=pickMinutes]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===String(id))));return}return aeBaseAction(action,id,...rest)};
const aeBaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){if(form.dataset.form==='activityEdit')return activityEditSubmit(form);return aeBaseSubmit(form,submitter)};
const aeBasePaint=b13Paint;b13Paint=function(root){aeBasePaint(root);try{mcTilePaint();fdPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('ae-css'))return;const s=document.createElement('style');s.id='ae-css';s.textContent=
 '.mc-shortcuts{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:8px!important}.mc-shortcuts .mini-button{min-height:64px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;text-align:center;line-height:1.3;white-space:normal;padding:8px 4px;font-size:13px}.mc-shortcuts .mc-ic{font-size:20px;line-height:1}'+
 '[data-fs-vs=up]{color:var(--money-pos)!important;font-weight:800}[data-fs-vs=up]::before{content:"▲ "}[data-fs-vs=down]{color:var(--money-neg)!important;font-weight:800}[data-fs-vs=down]::before{content:"▼ "}'+
 '.ae-types{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:8px}.ae-type{position:relative;display:block}.ae-type input{position:absolute;opacity:0;inset:0;margin:0}'+
 '.ae-type>span{min-height:64px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;text-align:center;line-height:1.3;padding:8px 4px;font-size:14px;font-weight:700;border-radius:14px;border:1.5px solid var(--btn-edge,var(--green));background:var(--btn-tint,var(--paper));color:var(--green)}.ae-type .mc-ic{font-size:20px;line-height:1}'+
 '.ae-type input:checked+span{background:var(--action-bg,var(--green));color:var(--action-ink,#fff);border-color:transparent}.ae-type input:focus-visible+span{outline:2px solid var(--ink);outline-offset:2px}'+
 '.entry-end:has(button){display:flex;flex-direction:column;align-items:flex-end;gap:6px}.entry-end:has(button) button{min-height:44px}.act-edit{min-height:44px;min-width:64px;font-size:13px;font-weight:700}';document.head.append(s)})();
/* ======================= Claude batch 23i: owner feedback 11/10 round 2 =======================
   花費洞察 buttons become equal tiles (icon above the label) in the same framed grid as 看診與整理, with no empty space on the right;
   money colours follow one rule everywhere: expense / negative / decrease red, deposit / positive / increase or surplus green, zero unchanged. */
/* The walk 活動節奏 and health 距離上次 panels get the same tiles so every insight panel reads alike. */
const FI_SETS={fund:[['insightFundYear','📅'],['insightFundTop','🏅'],['insightBudget','🎯'],['quickAmounts','⚡']],walk:[['insightActivityWeeks','📆'],['insightActivityHours','🕒'],['insightGoal','🎯']],health:[['insightHealthKind','🗂️'],['insightWeight','⚖️']],home:[['insightOverview','📋'],['homeLayout','↕️'],['voiceManage','🎙️']]};
function fiPaint(){for(const [key,set] of Object.entries(FI_SETS))fiTiles(key,set)}
function fiTiles(key,set){const panel=document.querySelector('#screen [data-insight-panel='+key+']');if(!panel||panel.querySelector('[data-cl-tools='+key+']'))return;
 const btns=set.map(([a,ic])=>{const b=panel.querySelector('[data-action="'+a+'"]');return b&&!b.dataset.clTile?[b,ic]:null}).filter(Boolean);if(btns.length<2)return;
 const box=document.createElement('div');box.className='cl-panel fi-panel';box.dataset.clTools=key;box.setAttribute('role','group');box.setAttribute('aria-label',panel.querySelector('.insight-title')?.textContent.replace(/^\S+\s/u,'')||'');
 const grid=document.createElement('div');grid.className='cl-tools';grid.dataset.n=String(btns.length);box.append(grid);const host=btns[0][0].closest('.insight-actions');if(host===panel)panel.prepend(box);else(host||btns[0][0]).before(box);
 for(const [b,ic] of btns){const from=b.parentElement,label=b.textContent.replace(/^\s*[^\p{L}\p{N}]+\s*/u,'').trim(),i=document.createElement('span');i.className='cl-ic';i.setAttribute('aria-hidden','true');i.textContent=ic;
  if(b.dataset.action==='homeLayout'){const sub=document.createElement('span');sub.className='cl-sub';sub.textContent=uiCopy('和開啟提示','and opening prompt');b.replaceChildren(i,uiCopy('首頁排序','Home order'),sub);b.setAttribute('aria-label',label)}else if(b.dataset.action==='insightGoal'){b.replaceChildren(i,label.replace(/^(設定|調整)/,''));b.setAttribute('aria-label',label)}else b.replaceChildren(i,label);b.dataset.clTile='';b.classList.add('cl-tile');b.classList.remove('wide');grid.append(b);if(from&&from!==panel&&from.matches('.insight-actions')&&!from.children.length)from.remove()}}
const MZ_RE=/^([+−-])\s?(?:NT|US)?\$\s?\d/;
function mzPaint(){const nz=el=>/[1-9]/.test(el.textContent)?-1:0;
 document.querySelectorAll('#screen [data-fund-summary] .fs-total>strong,#screen [data-fs-pets] li>span:nth-child(2),.modal [data-insight-year] .grid2 strong,.modal [data-insight-year] .insight-bar-value,.modal [data-insight-year] .entry-end,.modal [data-insight-year] .entry-end *,#screen .fund-bar-value,#screen .fund-pie-legend small').forEach(el=>b13Mark(el,nz(el)));
 document.querySelectorAll('#screen :is(span,strong,small,b,em,p,li,div,td),.modal :is(span,strong,small,b,em,p,li,div,td)').forEach(el=>{if(el.children.length||el.closest('button,input,select,textarea,[data-fs-vs]'))return;const m=MZ_RE.exec(el.textContent.trim());if(m)b13Mark(el,m[1]==='+'?1:-1)})}
/* Home 快速記錄 「支出」 tile showed the latest fund row even when it was a deposit; it now shows the latest expense only. */
const fiBaseShortcuts=homeRecordShortcuts;homeRecordShortcuts=function(...a){const h=fiBaseShortcuts.apply(this,a);try{
 const e=insightExpenses().sort((x,y)=>String(y.occurred_on).localeCompare(String(x.occurred_on))||String(y.created_at||'').localeCompare(String(x.created_at||'')))[0];
 const desc=e?'上次 '+shortMd(e.occurred_on)+' · '+formatMoney(e.amount_minor):'記一筆花費';
 return h.replace(/(data-action="fundExpense"><strong>[^<]*<span aria-hidden="true">＋<\/span><\/strong><span class="desc">)[^<]*(<\/span>)/,(m,p1,p2)=>p1+esc(desc)+p2)}catch(err){insightReport(err);return h}};
const fiBasePaint=b13Paint;b13Paint=function(root){fiBasePaint(root);try{fiPaint();mzPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('fi-css'))return;const s=document.createElement('style');s.id='fi-css';s.textContent=
 '.home-tools>.fi-panel{flex:1 1 100%;margin:0}.fi-panel.cl-panel{margin:10px 0 6px}.fi-panel .cl-tools.cl-tools{border-top:0}'+
 '.fi-panel .cl-tools.cl-tools:is([data-n="2"],[data-n="4"]){grid-template-columns:repeat(2,minmax(0,1fr))}.fi-panel .cl-tools:is([data-n="2"],[data-n="4"])>.cl-tile:last-child{grid-column:auto}'+
 '.goal-history .caption{margin:8px 2px 0}';document.head.append(s)})();
/* ======================= Claude batch 24: fifteen additions (owner 11/10: build 15, then verify and refine) =======================
   Fund      N1 search all fund records (keyword, type, totals)  N2 savings-goal estimate from the recent pace
             N3 this week / today spending  N4 yearly estimate of recurring expenses  N5 category that changed most vs last month
   Activity  N6 this month vs last month  N7 lifetime total and longest single session  N8 history filter by type
             N9 repeat an activity as a new entry for today
   Health    N10 questions to ask the vet (kept on this device, added to the vet pack)  N11 share / copy the care profile
             N12 jump to the first unanswered care-profile question
   Home      N13 days-together milestones   Diary  N14 on this day  N15 this month's moods
   Records and reminders only: nothing here scores, diagnoses or advises. All additions follow docs/OWNER_PREFERENCES.md. */
const N24_MS=[100,200,300,500,1000,1500,2000,3000],VQ_MAX=10,VQ_LEN=80;
const N24_MOOD={happy:['開心','Happy'],calm:['平靜','Calm'],playful:['活潑','Playful'],tired:['疲累','Tired'],other:['其他','Other']};
function n24Sum(rows){return rows.reduce((s,r)=>s+Number(r.amount_minor||0),0)}
function n24Neg(minor,cur){return minor>0?'<span class="money-neg">'+esc(formatMoney(minor,cur))+'</span>':esc(formatMoney(minor,cur))}
/* N1 */
function fundSearchSheet(){if(!currentPet())return;
 modal(uiCopy('搜尋基金紀錄','Search fund records'),'<div data-fund-search><label class="field" for="fq-text">'+esc(uiCopy('關鍵字（名稱、分類、金額或日期）','Keyword (name, category, amount or date)'))+'</label>'+
  '<input class="input" id="fq-text" type="search" maxlength="40" autocomplete="off" enterkeyhint="search" placeholder="'+esc(uiCopy('例：飼料、醫療、1200、2026-11','e.g. food, vet, 1200, 2026-11'))+'">'+
  '<div class="segmented fq-kind" role="group" aria-label="'+esc(uiCopy('要看哪一種','Which records'))+'">'+[['all','全部','All'],['expense','支出','Expenses'],['deposit','存入','Deposits']].map(([k,z,e],i)=>'<button type="button" data-action="fundSearchKind" data-id="'+k+'" aria-pressed="'+(i===0)+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div>'+
  '<div data-fq-out aria-live="polite"></div></div>');fundSearchRun()}
function fundSearchRun(){const box=document.querySelector('.modal [data-fund-search]'),p=currentPet();if(!box||!p)return;
 const q=box.querySelector('#fq-text').value.trim().toLowerCase(),kind=box.querySelector('.fq-kind [aria-pressed=true]')?.dataset.id||'all',cur=petCurrency(p);
 const rg=typeof p25Range==='function'?p25Range()[box.querySelector('.fq-range [aria-pressed=true]')?.dataset.id||'all']:null;
 const rows=owned('fund_transactions').filter(r=>(kind==='all'||r.kind===kind)&&(!rg||r.occurred_on>=rg[0]&&r.occurred_on<=rg[1])&&(!q||[fundText(r)||'',r.occurred_on,String(Number(r.amount_minor)/100),formatMoney(r.amount_minor,cur)].join(' ').toLowerCase().includes(q)))
  .sort((a,b)=>(box.querySelector('.fq-sort [aria-pressed=true]')?.dataset.id==='amount'?Number(b.amount_minor)-Number(a.amount_minor):0)||String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')));
 const exp=n24Sum(rows.filter(r=>r.kind==='expense')),dep=n24Sum(rows.filter(r=>r.kind==='deposit'));box._rows=rows;const cp=box.querySelector('.fq-copy');if(cp)cp.hidden=!rows.length;
 box.querySelector('[data-fq-out]').innerHTML=rows.length?'<p class="caption" data-fq-count>'+esc(uiCopy('符合 '+rows.length+' 筆','Found '+rows.length))+(exp?' · '+esc(uiCopy('支出 ','Spent '))+'<span class="money-neg">−'+esc(formatMoney(exp,cur))+'</span>':'')+(dep?' · '+esc(uiCopy('存入 ','Saved '))+'<span class="money-pos">+'+esc(formatMoney(dep,cur))+'</span>':'')+'</p>'+
   rows.slice(0,50).map(x=>row(x.kind==='deposit'?'💚':fundCatEmoji(fundParts(x).cat),fundText(x)||(x.kind==='deposit'?uiCopy('存入','Deposit'):uiCopy('支出','Expense')),x.occurred_on,'<span class="fund-amount '+(x.kind==='deposit'?'deposit':'expense')+'">'+(x.kind==='deposit'?'+':'−')+esc(formatMoney(x.amount_minor,cur))+'</span>'+editButton('editFund',x.id))).join('')+
   (rows.length>50?'<p class="caption">'+esc(uiCopy('只顯示最近 50 筆，合計包含全部符合的紀錄。可以加關鍵字縮小範圍。','Showing the latest 50; totals include every match. Add a keyword to narrow it down.'))+'</p>':'')
  :'<p class="caption" data-fq-count>'+esc(uiCopy('沒有符合的紀錄','No matching records'))+'</p>'}
/* N2 */
function n24GoalEta(){const p=currentPet(),{goal,balance:bal,cur,rows:transactions}=fundSavings(p);if(!p||!goal||bal>=goal)return '';
 const rows=transactions.filter(r=>validDate(String(r.occurred_on))),today=localDate();if(!rows.length)return '';
 const first=rows.reduce((m,r)=>r.occurred_on<m?r.occurred_on:m,today),span=Math.min(90,dayNumber(today)-dayNumber(first)+1);
 if(span<14)return uiCopy('紀錄滿兩週後，這裡會估算大約什麼時候達成目標。','After two weeks of records, an estimate of when you reach the goal appears here.');
 const from=addDays(today,-(span-1)),net=rows.filter(r=>r.occurred_on>=from&&r.occurred_on<=today).reduce((s,r)=>s+(r.kind==='deposit'?1:-1)*Number(r.amount_minor||0),0),monthly=Math.round(net/span*30/100)*100;
 if(monthly<=0)return uiCopy('最近 '+span+' 天沒有淨存入，暫時估不出達成時間。','No net savings in the last '+span+' days, so there is no estimate yet.');
 const months=Math.ceil((goal-bal)/monthly);if(months>240)return uiCopy('照最近的速度，要超過 20 年才會達成目標。','At the recent pace the goal is more than 20 years away.');
 const d=new Date();d.setDate(1);d.setMonth(d.getMonth()+months);
 return uiCopy('照最近 '+span+' 天的速度（每月淨存入約 '+formatMoney(monthly,cur)+'），大約 '+d.getFullYear()+' 年 '+(d.getMonth()+1)+' 月達成目標。這只是估算。','At the pace of the last '+span+' days (about '+formatMoney(monthly,cur)+' net a month) you reach the goal around '+d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'. This is only an estimate.')}
function n24FundPaint(s){const p=currentPet();if(!p)return;const cur=petCurrency(p),today=localDate(),month=insightMonthKey(today),exps=fsExpenses();
 const gb=s.querySelector('[data-action=fundGoal]');if(gb&&!gb.parentElement.querySelector('[data-goal-eta]')){const t=n24GoalEta();if(t){const el=document.createElement('p');el.className='caption';el.dataset.goalEta='';el.textContent=t;gb.before(el)}}
 /* N4 */
 const header=s.querySelector('[data-ft] h4');if(header&&!s.querySelector('[data-ft-year]')){const year=ftList().filter(t=>t.repeat!=='none').reduce((sum,t)=>{const per=t.repeat==='week'?52:t.repeat==='month'?12:1;return sum+ftMinor(t)*(Number(t.count)>0?Math.min(per,Number(t.count)):per)},0);
  if(year>0)header.insertAdjacentHTML('afterend','<p class="caption" data-ft-year>'+esc(uiCopy('固定支出一年大約 ','Recurring expenses come to about '))+n24Neg(year,cur)+esc(uiCopy('（平均每月 ',' a year (about '))+n24Neg(Math.round(year/12),cur)+esc(uiCopy('），依目前的設定估算。',' a month), estimated from the current settings.'))+'</p>')}
 /* N5 */
 const diff=s.querySelector('[data-fund-summary] [data-fs-vs]');if(diff&&!s.querySelector('[data-fm-cat]')){const prevKey=fsPrevMonth(month),by=key=>{const m={};exps.filter(r=>insightMonthKey(r.occurred_on)===key).forEach(r=>{const c=fundParts(r).cat||uiCopy('未分類','Uncategorized');m[c]=(m[c]||0)+Number(r.amount_minor||0)});return m},a=by(month),b=by(prevKey);
  if(Object.keys(b).length){const top=[...new Set([...Object.keys(a),...Object.keys(b)])].map(c=>[c,(a[c]||0)-(b[c]||0)]).filter(([,d])=>d).sort((x,y)=>Math.abs(y[1])-Math.abs(x[1]))[0];
   if(top)diff.parentElement.insertAdjacentHTML('afterend','<small class="caption" data-fm-cat data-fs-vs="'+(top[1]>0?'up':'down')+'">'+esc(uiCopy('和上月比，變最多的是 ','Biggest change vs last month: ')+fundCatEmoji(top[0])+' '+top[0]+' '+(top[1]>0?'+':'−')+formatMoney(Math.abs(top[1]),cur))+'</small>')}}}
/* N6 N7 N8 */
let n24Act={pet:null,kind:'all'};
function n24WalkPaint(s){const p=currentPet();if(!p)return;const ss=insightSessions(),streak=s.querySelector('[data-insight-panel=walk] [data-insight-streak]');
 if(streak&&!s.querySelector('[data-act-total]')&&ss.length){const mk=insightMonthKey(localDate()),pk=fsPrevMonth(mk),mins=k=>insightMinutes(ss.filter(x=>insightMonthKey(x.day)===k).reduce((t,x)=>t+Number(x.duration_seconds||0),0)),cnt=k=>ss.filter(x=>insightMonthKey(x.day)===k).length,now=mins(mk),prev=mins(pk),d=now-prev;
  const all=insightMinutes(ss.reduce((t,x)=>t+Number(x.duration_seconds||0),0)),long=ss.slice().sort((x,y)=>Number(y.duration_seconds||0)-Number(x.duration_seconds||0))[0],h=Math.floor(all/60),m=all%60;
  streak.insertAdjacentHTML('afterend',(cnt(mk)||cnt(pk)?'<p data-act-month>'+esc(uiCopy('本月 '+cnt(mk)+' 次・'+now+' 分','This month: '+insightPlural(cnt(mk),'session','sessions')+', '+now+' min'))+' <small data-fs-vs="'+(!cnt(pk)?'none':d>0?'up':d<0?'down':'same')+'">'+esc(!cnt(pk)?uiCopy('上個月沒有活動','No activity last month'):d===0?uiCopy('和上月一樣','Same as last month'):uiCopy('較上月 '+(d>0?'+':'−')+Math.abs(d)+' 分',(d>0?'+':'−')+Math.abs(d)+' min vs last month'))+'</small></p>':'')+
   '<p class="caption" data-act-total>'+esc(uiCopy('累計 '+ss.length+' 次・共 '+(h?h+' 小時 ':'')+m+' 分','All time: '+insightPlural(ss.length,'session','sessions')+', '+(h?h+' h ':'')+m+' min')+' · '+uiCopy('最長一次 '+insightMinutes(long.duration_seconds)+' 分（'+shortMd(long.day)+'）','longest '+insightMinutes(long.duration_seconds)+' min ('+shortMd(long.day)+')'))+'</p>')}
 if(n24Act.pet!==p.id)n24Act={pet:p.id,kind:'all'};
 const kinds=[...new Set(owned('walk_sessions').map(activityOf))],head=s.querySelector('[data-action=activityPeriod]')?.closest('.section-row');
 if(head&&kinds.length>1&&!s.querySelector('[data-act-filter]')){head.insertAdjacentHTML('afterend','<div class="segmented act-filter" data-act-filter role="group" aria-label="'+esc(uiCopy('只看哪一種活動','Show which activity'))+'">'+[['all','全部','All'],...Object.entries(ACTIVITY).filter(([k])=>kinds.includes(k)).map(([k,[em,l]])=>[k,em+' '+(typeof dataLabel==='function'?dataLabel(l):l),em+' '+(typeof dataLabel==='function'?dataLabel(l):l)])].map(([k,z,e])=>'<button type="button" data-action="actFilter" data-id="'+k+'" aria-pressed="'+(n24Act.kind===k)+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div><p class="caption" data-act-filter-count hidden></p>')}
 const bar=s.querySelector('[data-act-filter]');if(!bar)return;if(n24Act.kind!=='all'&&!kinds.includes(n24Act.kind))n24Act.kind='all';
 bar.querySelectorAll('button').forEach(b=>{const on=String(b.dataset.id===n24Act.kind);if(b.getAttribute('aria-pressed')!==on)b.setAttribute('aria-pressed',on)});
 let shown=0;s.querySelectorAll('[data-action=activityEdit]').forEach(b=>{const r=meta.state.walk_sessions.find(x=>x.id===b.dataset.id),e=b.closest('.entry');if(!r||!e)return;const hide=n24Act.kind!=='all'&&activityOf(r)!==n24Act.kind;if(e.hidden!==hide)e.hidden=hide;if(!hide)shown++});
 const c=s.querySelector('[data-act-filter-count]');if(c){const t=n24Act.kind==='all'?'':uiCopy('顯示 '+shown+' 筆','Showing '+shown);if(c.textContent!==t)c.textContent=t;if(c.hidden!==!t)c.hidden=!t}}
/* N10 */
function vqKey(p=currentPet()){return 'pawdays-vet-questions:'+appearanceScope()+':'+(p?.id||'')}
function vqList(p=currentPet()){try{const v=JSON.parse(localStorage.getItem(vqKey(p))||'[]');return Array.isArray(v)?v.map(x=>cpText(x,VQ_LEN)).filter(Boolean).slice(0,VQ_MAX):[]}catch{return []}}
function vqRow(i,v){return '<div class="vq-row"><input class="input" name="q.'+i+'" maxlength="'+VQ_LEN+'" value="'+esc(v||'')+'" aria-label="'+esc(uiCopy('想問的事 '+(i+1),'Question '+(i+1)))+'" placeholder="'+esc(uiCopy('例：這個藥要吃多久？','e.g. How long should this medicine continue?'))+'"></div>'}
function vetQuestionsSheet(){const p=currentPet();if(!p)return;const list=vqList(p);
 modal(uiCopy('想問獸醫的事','Questions for the vet'),'<form data-form="vetQuestions" data-pet="'+esc(p.id)+'"><p class="caption">'+esc(uiCopy('平常想到就先記下來，打開「看診準備包」時會自動帶入。只存在這台裝置。要刪掉某一題，把文字清空再保存。','Note questions as they come up; they are added to the vet visit pack automatically. Kept on this device only. To remove one, clear its text and save.'))+'</p>'+
  '<div data-vq-rows>'+Array.from({length:Math.max(1,list.length)},(_,i)=>vqRow(i,list[i])).join('')+'</div>'+
  '<button type="button" class="button outline wide vq-add" data-action="vqAdd"'+(list.length>=VQ_MAX?' hidden':'')+'>'+esc(uiCopy('＋ 再新增一題','＋ Add another'))+'</button>'+
  '<button type="submit" class="button wide">'+esc(uiCopy('保存','Save'))+'</button></form>')}
function vqAdd(){const f=document.querySelector('.modal form[data-form=vetQuestions]'),box=f?.querySelector('[data-vq-rows]');if(!box)return;const rows=box.querySelectorAll('input'),last=rows[rows.length-1];
 if(last&&!last.value.trim()){toast(uiCopy('先把這一題寫完，再按＋新增下一題','Finish this question first, then tap ＋ for the next one'),'error');last.focus();return}
 if(rows.length>=VQ_MAX)return;box.insertAdjacentHTML('beforeend',vqRow(rows.length));box.lastElementChild.querySelector('input').focus();if(rows.length+1>=VQ_MAX)f.querySelector('[data-action=vqAdd]').hidden=true}
function vetQuestionsSubmit(form){const p=currentPet();if(!p||p.id!==form.dataset.pet)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const out=[];for(const el of form.querySelectorAll('[data-vq-rows] input')){const v=cpText(el.value,VQ_LEN);if(v&&!out.includes(v))out.push(v)}
 try{if(out.length)localStorage.setItem(vqKey(p),JSON.stringify(out.slice(0,VQ_MAX)));else localStorage.removeItem(vqKey(p))}catch{throw Error(uiCopy('這台裝置無法保存設定','This device cannot save settings'))}
 close();toast(out.length?uiCopy('已保存 '+out.length+' 題，看診準備包會自動帶入','Saved '+out.length+'; they will appear in the vet pack'):uiCopy('已清空想問的事','Questions cleared'),'success');render()}
function vqAddToShare(sheet){const ta=sheet?.querySelector('#care-handoff-text');if(!ta)return;const list=vqList();if(!list.length)return;const lines=ta.value.split('\n'),h=lines.findIndex(l=>/^【(想問獸醫的問題|Questions for the vet)/.test(l));if(h<0)return;
 const add=list.map(q=>'• '+q).filter(l=>!lines.includes(l));if(add.length){lines.splice(h+1,0,...add);const t=lines.join('\n');ta.textContent=t;ta.value=t}}
/* C200-127: the text node changes together with the value; with only .value changed the English line translator saw a
   mismatch and left the whole English vet pack in Chinese whenever the owner had saved vet questions. */
/* English mode: the two batch-21 labels also appear in the health check sheet text; translate them there too (found by GPT's 11/10 sweep). */
function n24SheetEnglish(sheet){if(!isEnglishUI()||!sheet)return;const fix=t=>t.replace(/^(\s*(?:[•·\-]\s*)?)(主人感覺的程度|和進食的關係)(?=\s*(?:[:：]|\(|$))/gm,(m,pre,k)=>pre+B21_EN[k]);const ta=sheet.querySelector('#care-handoff-text');if(ta&&/主人感覺的程度|和進食的關係/.test(ta.value))ta.value=fix(ta.value);
 const w=document.createTreeWalker(sheet,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))if(/主人感覺的程度|和進食的關係/.test(n.nodeValue))n.nodeValue=fix(n.nodeValue)}
const n24BaseEnhance=enhanceShareSheet;enhanceShareSheet=function(sheet,...rest){try{vqAddToShare(sheet);n24SheetEnglish(sheet)}catch(e){insightReport(e)}return n24BaseEnhance(sheet,...rest)};
const n24BasePurge=b12PurgePetPrefs;b12PurgePetPrefs=function(){n24BasePurge();try{const pre='pawdays-vet-questions:'+appearanceScope()+':',ids=new Set(meta.state.pets.map(p=>p.id)),drop=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i)||'';if(k.startsWith(pre)&&!ids.has(k.slice(pre.length)))drop.push(k)}drop.forEach(k=>localStorage.removeItem(k))}catch{}};
function n24HealthPaint(s){const p=currentPet(),grid=s.querySelector('[data-cl-tools=top] .cl-tools');if(!p||!grid)return;const n=vqList(p).length,sub=n?uiCopy('已記 '+n+' 題',n+' noted'):uiCopy('想到先記下來','Note them as they come up');
 let b=grid.querySelector('[data-action=vetQuestions]');if(!b){b=document.createElement('button');b.type='button';b.className='button outline cl-tile';b.dataset.action='vetQuestions';b.dataset.clTile='';b.innerHTML='<span class="cl-ic">❓ </span>'+esc(uiCopy('想問獸醫的事','Vet questions'))+'<span class="cl-sub"><span class="cl-sr"> · </span><span data-vq-sub></span></span>';const sup=grid.querySelector('[data-action=supplyOpen]');if(sup)sup.before(b);else grid.append(b)}
 const el=b.querySelector('[data-vq-sub]');if(el.textContent!==sub)el.textContent=sub}
/* N11 N12 */
async function cpShare(){const text=cpLines();if(!text){toast(uiCopy('還沒有已保存的內容，請先填寫並按「保存照護檔案」','Nothing saved yet. Fill it in and tap “Save care profile” first.'),'error');return}
 const full=(currentPet()?.name||'')+'\n'+text;
 if(navigator.share){try{await navigator.share({text:full});return}catch(e){if(e?.name==='AbortError')return}}
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(full);toast(uiCopy('已複製照護檔案文字，可以貼到 LINE 或備忘錄','Care profile copied; paste it into a message or notes'),'success')}
 catch{toast(uiCopy('這個瀏覽器無法自動複製，請改從「照護交接卡」長按文字複製。','This browser cannot copy automatically. Copy it from the pet sitter card instead.'),'error')}}
function cpJump(){const f=document.querySelector('.modal form[data-form=careProfile]');if(!f)return;const q=[...f.querySelectorAll('fieldset.cp-q')].find(x=>!x.querySelector('input:checked'));
 if(!q){toast(uiCopy('每一題都填過了','Every question is answered'),'success');return}const d=q.closest('details');if(d)d.open=true;q.scrollIntoView({block:'center'});q.querySelector('input')?.focus({preventScroll:true})}
function n24ModalPaint(){const f=document.querySelector('.modal form[data-form=careProfile]');if(f&&!f.querySelector('[data-action=cpShare]')){
  const total=f.querySelectorAll('fieldset.cp-q').length,left=[...f.querySelectorAll('fieldset.cp-q')].filter(x=>!x.querySelector('input:checked')).length;
  if(left)f.querySelector('.caption')?.insertAdjacentHTML('afterend','<button type="button" class="button outline wide cp-jump" data-action="cpJump">'+esc(uiCopy('跳到還沒填的第一題（還有 '+left+' 題）','Go to the first unanswered question ('+left+' left)'))+'</button>');
  f.querySelector('button[type=submit]')?.insertAdjacentHTML('afterend','<button type="button" class="button outline wide" data-action="cpShare">'+esc(uiCopy('📤 分享或複製照護檔案','📤 Share or copy the care profile'))+'</button><p class="caption">'+esc(uiCopy('分享的是已經保存的內容；剛改的要先按保存。','Shares what is already saved; save new changes first.'))+'</p>')}
 const ef=document.querySelector('.modal form[data-form=activityEdit]');if(ef&&!ef.querySelector('[data-action=activityRepeat]'))ef.querySelector('button[type=submit]')?.insertAdjacentHTML('afterend','<button type="button" class="button outline wide" data-action="activityRepeat" data-id="'+esc(ef.dataset.id)+'">'+esc(uiCopy('📋 今天再記一筆一樣的','📋 Log the same again today'))+'</button>')}
/* N9 */
function activityRepeat(id){const p=currentPet(),r=meta.state.walk_sessions.find(x=>x.id===id&&x.pet_id===p?.id);if(!r)throw Error(uiCopy('紀錄不存在或不屬於目前毛孩','This record was not found for the current pet'));
 close();activityModal();const f=document.querySelector('.modal form[data-form=activityManual]');if(!f)return;
 if(f.elements.activity_type)f.elements.activity_type.value=activityOf(r);f.elements.minutes.value=String(Math.min(600,Math.max(1,Math.round(Number(r.duration_seconds)/60))));f.elements.minutes.dispatchEvent(new Event('input',{bubbles:true}));if(f.elements.note)f.elements.note.value=r.note||'';
 toast(uiCopy('已帶入那一筆的內容，時間算成剛結束；確認後按保存','Filled in from that entry as if it just ended; check it and save'),'info')}
/* N13 */
function n24HomePaint(s){const p=currentPet(),grid=s.querySelector('.pet-date-grid');if(!p||!grid||s.querySelector('[data-milestone]')||isMemorialPet(p)||!validDate(String(p.joined_on)))return;
 const days=Math.max(1,dayNumber(localDate())-dayNumber(p.joined_on)+1),next=N24_MS.find(m=>m>=days);if(!next||next-days>7)return;
 grid.insertAdjacentHTML('afterend','<p class="milestone" data-milestone role="status">'+esc(next===days?uiCopy('🎉 今天是和 '+p.name+' 相伴的第 '+next.toLocaleString('zh-TW')+' 天！','🎉 Today is day '+next.toLocaleString('en-US')+' together with '+p.name+'!'):uiCopy('🎈 再 '+(next-days)+' 天，就相伴滿 '+next.toLocaleString('zh-TW')+' 天','🎈 '+(next-days)+' days until '+next.toLocaleString('en-US')+' days together'))+'</p>')}
/* N14 N15 */
function n24MonthsAgo(n){const t=new Date(localDate()+'T12:00:00'),d=new Date(t);d.setDate(1);d.setMonth(d.getMonth()-n);d.setDate(t.getDate());return d.getDate()===t.getDate()?localDate(d):''}
function n24DiaryPaint(s){const p=currentPet();if(!p)return;const today=localDate(),items=owned('diary_entries').filter(d=>validDate(String(d.occurred_on)));
 const heads=[...s.querySelectorAll('.section-row')].filter(r=>!r.closest('[data-on-this-day]')),head=heads.find(r=>/回憶時間軸|Memory timeline/.test(r.textContent))||heads.pop();if(!head)return;
 if(!s.querySelector('[data-on-this-day]')){const m1=n24MonthsAgo(1),m6=n24MonthsAgo(6),hits=[];
  for(const d of items){if(d.occurred_on>=today)continue;const y=Number(today.slice(0,4))-Number(d.occurred_on.slice(0,4));
   const label=d.occurred_on.slice(5)===today.slice(5)&&y>=1?uiCopy(y+' 年前的今天',y===1?'A year ago today':y+' years ago today'):d.occurred_on===m6?uiCopy('半年前的今天','Six months ago today'):d.occurred_on===m1?uiCopy('一個月前的今天','A month ago today'):'';if(label)hits.push([d,label])}
  hits.sort((a,b)=>String(b[0].occurred_on).localeCompare(String(a[0].occurred_on)));
  if(hits.length)head.insertAdjacentHTML('beforebegin','<div data-on-this-day>'+section(uiCopy('📅 那時候的今天','📅 On this day'))+hits.slice(0,5).map(([d,label])=>row(moodIcon[d.mood]||'🐾',String(d.note||'').slice(0,60)||uiCopy('（沒有文字）','(no text)'),label+' · '+d.occurred_on,editButton('editDiary',d.id))).join('')+'</div>')}
 if(!s.querySelector('[data-mood-month]')){const mk=insightMonthKey(today),mine=items.filter(d=>insightMonthKey(d.occurred_on)===mk);
  if(mine.length){const cnt={};mine.forEach(d=>{const k=Object.hasOwn(N24_MOOD,d.mood)?d.mood:'other';cnt[k]=(cnt[k]||0)+1});
   head.insertAdjacentHTML('afterend','<p class="caption" data-mood-month>'+esc(uiCopy('本月心情：','Moods this month: ')+Object.keys(N24_MOOD).filter(k=>cnt[k]).map(k=>moodIcon[k]+' '+uiCopy(N24_MOOD[k][0],N24_MOOD[k][1])+' '+cnt[k]).join(' · ')+uiCopy('（共 '+mine.length+' 篇）',' ('+mine.length+' entries)'))+'</p>')}}}
function n24Paint(){const s=document.getElementById('screen');if(!s||!meta.state?.pets?.length)return;
 if(meta.tab==='fund')n24FundPaint(s);else if(meta.tab==='walk')n24WalkPaint(s);else if(meta.tab==='health')n24HealthPaint(s);else if(meta.tab==='home')n24HomePaint(s);else if(meta.tab==='diary')n24DiaryPaint(s);n24ModalPaint()}
const n24BaseAction=handleAction;handleAction=async function(action,id,...rest){
 if(action==='fundSearch')return fundSearchSheet();
 if(action==='fundSearchKind'){document.querySelectorAll('.modal .fq-kind button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)));return fundSearchRun()}
 if(action==='actFilter'){n24Act={pet:currentPet()?.id||null,kind:String(id||'all')};return n24Paint()}
 if(action==='vetQuestions')return vetQuestionsSheet();if(action==='vqAdd')return vqAdd();
 if(action==='cpShare')return cpShare();if(action==='cpJump')return cpJump();if(action==='activityRepeat')return activityRepeat(id);
 return n24BaseAction(action,id,...rest)};
const n24BaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){if(form.dataset.form==='vetQuestions')return vetQuestionsSubmit(form);return n24BaseSubmit(form,submitter)};
document.addEventListener('input',e=>{if(e.target?.id==='fq-text')try{fundSearchRun()}catch(err){insightReport(err)}});
const n24BaseFundPanel=insightFundPanel;insightFundPanel=function(...a){const h=n24BaseFundPanel.apply(this,a);return owned('fund_transactions').length?h.replace('<div class="insight-actions">','<div class="insight-actions"><button type="button" class="button outline" data-action="fundSearch">'+esc(uiCopy('搜尋紀錄','Search records'))+'</button>'):h};
FI_SETS.fund.push(['fundSearch','🔎']);
/* 24b: same-kind sweep (docs/OWNER_PREFERENCES.md) — the remaining stacked full-width tool buttons become the same tiles.
   Only the layout changes; every button keeps its data-action. Each group is built once (guarded by its data-cl-tools key). */
function n24TileGroup(btns,icons,key,labels=[]){if(btns.length<2||btns.some(b=>!b))return;const box=document.createElement('div');box.className='cl-panel fi-panel';box.dataset.clTools=key;box.setAttribute('role','group');
 const grid=document.createElement('div');grid.className='cl-tools';grid.dataset.n=String(btns.length);box.append(grid);btns[0].before(box);
 btns.forEach((b,i)=>{const full=b.textContent.replace(/^\s*[^\p{L}\p{N}]+\s*/u,'').trim(),ic=document.createElement('span');ic.className='cl-ic';ic.setAttribute('aria-hidden','true');ic.textContent=icons[i]||'🐾';
  const lab=labels[i];if(Array.isArray(lab)){const sub=document.createElement('span');sub.className='cl-sub';sub.textContent=lab[1];b.replaceChildren(ic,lab[0],sub)}else b.replaceChildren(ic,lab||full);if(lab&&lab!==full)b.setAttribute('aria-label',full);b.dataset.clTile='';b.classList.add('cl-tile');b.classList.remove('wide');grid.append(b)})}
const N24_GROOM={'洗澡':'🛁','剪指甲':'✂️','刷牙':'🦷','梳毛':'✨'};
function n24SweepPaint(){const s=document.getElementById('screen');
 if(s&&meta.tab==='fund'&&!s.querySelector('[data-cl-tools=fundtools]')){const a=s.querySelector('[data-action=fundPeriod]:not(.cl-tile)'),b=s.querySelector('[data-action=fundCategoryManage]:not(.cl-tile)');
  if(a&&b&&a.parentElement===b.parentElement)n24TileGroup([a,b],['📊','⚙️'],'fundtools',[uiCopy('期間收支摘要','Period summary'),uiCopy('管理支出分類','Expense categories')])}
 const m=document.querySelector('.modal');if(m&&!m.querySelector('[data-cl-tools=groom]')){const g=[...m.querySelectorAll('[data-action=groomingDiary]:not(.cl-tile)')];
  if(g.length>=2&&g.every(x=>x.parentElement===g[0].parentElement))n24TileGroup(g,g.map(x=>N24_GROOM[x.dataset.id]),'groom')}
 /* 管理毛孩: the export / backup buttons had long one-line labels; same tiles, details as the small sub-label. ＋ 新增毛孩 stays the full-width main action. */
 if(m&&!m.querySelector('[data-cl-tools=petsdata]')){const d=['export','csvExport','exportFull','mcPromise'].map(a=>m.querySelector('[data-action="'+a+'"]:not(.cl-tile)'));
  if(d.slice(0,3).every(Boolean)&&d.slice(0,3).every(x=>x.parentElement===d[0].parentElement)){const use=d.filter(x=>x&&x.parentElement===d[0].parentElement);
   n24TileGroup(use,['🧾','📄','🗂️','📜'],'petsdata',[[uiCopy('匯出文字紀錄','Export records'),'JSON'],[uiCopy('匯出目前毛孩','Export this pet'),uiCopy('CSV，可選類別','CSV, pick categories')],[uiCopy('備份全部資料','Back up everything'),uiCopy('含照片 ≤50 MB','photos ≤50 MB')],[uiCopy('資料承諾','Data promise'),uiCopy('匯出備份永遠免費','export and backup stay free')]].slice(0,use.length))}}}
/* Menus inside sheets: two or more stacked full-width choices that each start with an icon become tiles (icon above, label, small sub-label
   taken from 「 · 」 or （…）). Submit, delete and danger buttons are never touched. Built once: tiled buttons leave the run. */
const N24_IC=/^\s*((?:\p{Extended_Pictographic}|[＋+★⧉])[\uFE0F\u200D\p{Extended_Pictographic}]*)\s*/u;
function n24MenuCandidate(b){return b.tagName==='BUTTON'&&b.type==='button'&&b.classList.contains('button')&&b.classList.contains('wide')&&(b.classList.contains('outline')||b.classList.contains('secondary'))&&!b.matches('.cl-tile,.cl-row,.danger,.record-delete,[hidden],[data-action=close]')&&!b.children.length&&N24_IC.test(b.textContent)}
function n24ModalMenus(m){const parents=new Set([...m.querySelectorAll('button.button.wide')].filter(n24MenuCandidate).map(b=>b.parentElement));let n=m.querySelectorAll('[data-cl-tools^=menu]').length;
 for(const p of parents){let run=[];const flush=()=>{if(run.length>=2){const box=document.createElement('div');box.className='cl-panel fi-panel';box.dataset.clTools='menu'+(n++);box.setAttribute('role','group');const grid=document.createElement('div');grid.className='cl-tools';grid.dataset.n=String(run.length);box.append(grid);run[0].before(box);
    for(const b of run){const full=b.textContent.trim(),ic=N24_IC.exec(full)[1],rest=full.slice(N24_IC.exec(full)[0].length).trim(),k=/^(.+?)(?:\s·\s|（|\s\()(.+?)[）)]?$/.exec(rest),i=document.createElement('span');i.className='cl-ic';i.setAttribute('aria-hidden','true');i.textContent=ic;
     if(k){const sub=document.createElement('span');sub.className='cl-sub';sub.textContent=k[2];b.replaceChildren(i,k[1],sub)}else b.replaceChildren(i,rest);b.setAttribute('aria-label',rest);b.dataset.clTile='';b.classList.add('cl-tile');b.classList.remove('wide');grid.append(b)}}run=[]};
  for(const k of [...p.children]){if(n24MenuCandidate(k))run.push(k);else flush()}flush()}}
const n24BasePaint=b13Paint;b13Paint=function(root){n24BasePaint(root);try{n24Paint();n24SweepPaint();const m=document.querySelector('.modal');if(m)n24ModalMenus(m)}catch(e){insightReport(e)}};
(function(){if(document.getElementById('n24-css'))return;const s=document.createElement('style');s.id='n24-css';s.textContent=
 ':root:root :is(.fund-bar-value,.fund-pie-legend small,.insight-bar-value).money-neg{color:var(--money-neg)}#screen .entry[hidden]{display:none!important}.modal details.visit-extra{border:0!important;padding:0!important;background:none!important;box-shadow:none!important}.fq-kind{margin:10px 0}.act-filter{margin:0 0 10px}.vq-row{margin-bottom:8px}:root:root .modal .vq-add,:root:root .modal .cp-jump{margin:2px 0 10px;min-height:44px}'+
 '.milestone{margin:10px 0 0;padding:10px 12px;border-radius:12px;background:var(--btn-tint);color:var(--green);font-weight:800;text-align:center}'+
 '[data-fm-cat]{margin-top:-6px}[data-act-month]{margin:6px 0 2px}[data-act-total]{margin:0 0 4px}[data-on-this-day]{margin-bottom:12px}';document.head.append(s)})();
/* ======================= Claude batch 25 =======================
   C07 (Codex work order): the closing line of the vet pack / handoff card always stays the last line, whichever sections are ticked.
   Before: the care profile was appended after the closing line, and unticking the section that carried the closing line dropped it.
   Done in wrappers only (enhanceShareSheet / applyShareSelection bodies are untouched): the closing line is lifted out before the
   sections are built and put back after every regeneration. Manual edits still go through the existing keep / regenerate choice. */
function c07Closing(text){const L=String(text).replace(/\s+$/,'').split('\n'),last=L.at(-1)||'';return L.length>2&&L.at(-2).trim()===''&&last.trim()&&!/^[\s　]*[•·\-【]/.test(last)?last:''}
function c07Put(sheet){const ta=sheet?.querySelector('#care-handoff-text'),c=sheet?._c07;if(!ta||!c||!ta.value.trim())return;const body=ta.value.replace(/\s+$/,'');if(body.split('\n').at(-1)===c)return;const t=body+'\n\n'+c;if(ta.textContent===ta.value)ta.textContent=t;ta.value=t;if(sheet._share)sheet._share.generated=ta.value;try{fitSharePreview(sheet)}catch{}}
const c07BaseEnhance=enhanceShareSheet;enhanceShareSheet=function(sheet,...rest){const ta=sheet?.querySelector('#care-handoff-text'),orig=ta?.value;let lifted=null;
 try{if(ta&&sheet.querySelector('[data-action=shareCareText]')&&!sheet.querySelector('.assessment-table')){const c=c07Closing(orig);if(c){sheet._c07=c;lifted=ta.value=orig.replace(/\s+$/,'').split('\n').slice(0,-1).join('\n').replace(/\s+$/,'')}}}catch(e){insightReport(e)}
 const r=c07BaseEnhance(sheet,...rest);
 try{if(lifted!==null){/* nothing was added in between: hand the text back exactly as it came, spacing included */
   if(ta.value===lifted){ta.value=orig;if(sheet._share)sheet._share.generated=orig;try{fitSharePreview(sheet)}catch{}}else c07Put(sheet)}}catch(e){insightReport(e)}return r};
const c07BaseApply=applyShareSelection;applyShareSelection=function(sheet,...rest){const r=c07BaseApply(sheet,...rest);try{c07Put(sheet)}catch(e){insightReport(e)}return r};
/* Batch 25 additions (fifteen). Records and reminders only: nothing scores, diagnoses or advises.
   Health  P1 this year's health summary   P2 care profile shows when it was last updated
   Vet Qs  P3 suggestions to tap           P4 「都問完了」 clears the list (two taps)
   Diary   P5 writing streak and total     P6 open a random older entry      P7 「那時候的今天」 rows can be opened
   Home    P8 age in human years (for fun) 
   Activity P9 today's total  P10 weeks that reached the weekly goal  P11 weekday spread in the time-of-day sheet
   Fund    P12 search by period  P13 copy the search results  P14 this year vs the same months last year  P15 largest expenses: this year / all time
   Every paint below adds its node once, guarded by its own data attribute (see the batch-24 repaint lesson). */
const P25_KIND={visit:['🩺','就醫','Vet visits'],vaccine:['💉','疫苗','Vaccines'],test:['🔬','檢查','Tests'],weight:['⚖️','量體重','Weigh-ins'],other:['📝','其他','Other']};
/* P1 */
function healthYearSheet(year){const p=currentPet();if(!p)return;const now=Number(localDate().slice(0,4));year=Number(year)||now;if(year<1990||year>now)year=now;const cur=petCurrency(p);
 const rows=owned('health_records').filter(h=>String(h.occurred_on).startsWith(year+'-')),years=[...new Set(owned('health_records').map(h=>Number(String(h.occurred_on).slice(0,4))).filter(y=>y>=1990&&y<=now))];
 const ws=rows.filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))),med=n24Sum(insightExpenses().filter(r=>r.occurred_on.startsWith(year+'-')&&/醫療|Medical|Vet/i.test(fundParts(r).cat||'')));
 const doses=owned('medication_logs').filter(l=>String(l.taken_at||l.created_at||'').startsWith(year+'-')).length;
 modal(uiCopy(year+' 年健康小結',year+' health summary'),'<div data-health-year="'+year+'">'+(rows.length||doses||med?
  Object.entries(P25_KIND).map(([k,[em,z,e]])=>{const n=rows.filter(h=>h.kind===k).length,last=rows.filter(h=>h.kind===k).map(h=>h.occurred_on).sort().at(-1);return n?row(em,uiCopy(z+' '+n+' 次',e+': '+n),uiCopy('最近一次 ','Latest ')+last):''}).join('')+
  (ws.length>1?row('📈',uiCopy('體重 '+weightLabel(ws[0].weight_kg)+' → '+weightLabel(ws.at(-1).weight_kg),'Weight '+weightLabel(ws[0].weight_kg)+' → '+weightLabel(ws.at(-1).weight_kg)),ws[0].occurred_on+' → '+ws.at(-1).occurred_on):'')+
  (doses?row('💊',uiCopy('吃藥打卡 '+doses+' 次','Doses logged: '+doses),uiCopy('依打卡紀錄計算','From the dose log')):'')+
  (med?row('💰',uiCopy('醫療支出','Medical spending'),uiCopy('基金裡分類為醫療的支出','Fund expenses in the medical category'),'<span class="fund-amount expense">−'+esc(formatMoney(med,cur))+'</span>'):'')
  :empty(esc(uiCopy('這一年還沒有健康紀錄','No health records this year'))))+
  p25YearNav('healthYear',year,years.some(y=>y<year),year<now)+
  '<p class="caption">'+esc(uiCopy('只是把這一年的紀錄數一數，不做任何判斷。','A simple count of this year’s records; nothing is assessed.'))+'</p></div>')}
const p25BaseHealthPanel=insightHealthPanel;insightHealthPanel=function(...a){const h=p25BaseHealthPanel.apply(this,a);return h.replace(/<\/div><\/div>$/,'<button type="button" class="button outline" data-action="healthYear">'+esc(uiCopy('今年小結','This year'))+'</button></div></div>')};
FI_SETS.health.push(['healthYear','📊']);
/* P3 P4 */
function vqSuggest(i){const q=B21_QUESTIONS[Number(i)],f=document.querySelector('.modal form[data-form=vetQuestions]'),box=f?.querySelector('[data-vq-rows]');if(!q||!box)return;const text=uiCopy(q[2],q[3]).replace(/^•\s*/,'').slice(0,VQ_LEN),ins=[...box.querySelectorAll('input')];
 if(ins.some(x=>x.value.trim()===text)){toast(uiCopy('這一題已經在清單裡','Already in the list'),'info');return}
 let slot=ins.find(x=>!x.value.trim());if(!slot){if(ins.length>=VQ_MAX){toast(uiCopy('最多 '+VQ_MAX+' 題','Up to '+VQ_MAX+' questions'),'error');return}box.insertAdjacentHTML('beforeend',vqRow(ins.length));slot=box.lastElementChild.querySelector('input');if(ins.length+1>=VQ_MAX)f.querySelector('[data-action=vqAdd]').hidden=true}
 slot.value=text;slot.dispatchEvent(new Event('input',{bubbles:true}))}
function vqClear(btn){const p=currentPet(),f=document.querySelector('.modal form[data-form=vetQuestions]');if(!p||!f||p.id!==f.dataset.pet)throw Error(uiCopy('目前毛孩已切換，請重新開啟','The current pet changed. Please open it again.'));
 if(btn&&btn.dataset.armed!=='1'){btn.dataset.armed='1';btn.textContent=uiCopy('再按一次，清空全部題目','Tap again to clear every question');return}
 try{localStorage.removeItem(vqKey(p))}catch{}close();toast(uiCopy('已清空想問的事','Questions cleared'),'success');render()}
/* P6 */
function diaryRandom(skip){const list=owned('diary_entries').filter(d=>validDate(String(d.occurred_on))&&d.occurred_on<localDate()&&d.id!==skip);if(!list.length){toast(uiCopy('還沒有以前的日記可以回顧','No earlier entries to look back on yet'),'info');return}
 const d=list[Math.floor(Math.random()*list.length)],n=dayNumber(localDate())-dayNumber(d.occurred_on);
 modal(uiCopy('隨機回憶','A random memory'),'<div data-diary-random="'+esc(d.id)+'"><p class="caption">'+esc(d.occurred_on+uiCopy('（'+n+' 天前）',' ('+n+' days ago)'))+'</p><p class="p25-memory">'+(moodIcon[d.mood]||'🐾')+' '+esc(d.note||uiCopy('（沒有文字）','(no text)'))+'</p>'+
  '<div class="two-buttons"><button type="button" class="button" data-action="diaryRandom" data-id="'+esc(d.id)+'">'+esc(uiCopy('🎲 再看一篇','🎲 Another one'))+'</button><button type="button" class="button outline" data-action="editDiary" data-id="'+esc(d.id)+'">'+esc(uiCopy('編輯這篇','Edit this entry'))+'</button></div></div>')}
/* P8 */
/* Year navigation: two equal buttons, or one full-width button when only one direction exists (no half-empty row). */
function p25YearNav(action,year,prev,next){const b=[];if(prev)b.push('<button type="button" class="button outline'+(next?'':' wide')+'" data-action="'+action+'" data-id="'+(year-1)+'">← '+(year-1)+'</button>');if(next)b.push('<button type="button" class="button outline'+(prev?'':' wide')+'" data-action="'+action+'" data-id="'+(year+1)+'">'+(year+1)+' →</button>');return b.length===2?'<div class="two-buttons">'+b.join('')+'</div>':b.join('')}
function p25HumanAge(p){if(!p||!validDate(String(p.birthday||''))||isMemorialPet(p))return 0;const y=(dayNumber(localDate())-dayNumber(p.birthday))/365.25;if(!(y>0)||y>40)return 0;
 const step=p.species==='cat'?4:5;return Math.max(1,Math.round(y<=1?15*y:y<=2?15+9*(y-1):24+step*(y-2)))}
/* P12 P13 */
function p25Range(){const t=localDate(),m=insightMonthKey(t);return {all:null,month:[m+'-01',t],last:[fsPrevMonth(m)+'-01',fsPrevMonth(m)+'-31'],year:[t.slice(0,4)+'-01-01',t]}}
async function fundSearchCopy(){const box=document.querySelector('.modal [data-fund-search]');if(!box||!box._rows?.length)return;const cur=petCurrency(currentPet());
 const text=[uiCopy((currentPet()?.name||'')+' 基金紀錄',(currentPet()?.name||'')+' fund records'),...box._rows.slice(0,200).map(r=>r.occurred_on+' '+(insightFundCopyText(r)||(r.kind==='deposit'?uiCopy('存入','Deposit'):uiCopy('支出','Expense')))+' '+(r.kind==='deposit'?'+':'−')+formatMoney(r.amount_minor,cur)),box.querySelector('[data-fq-count]')?.textContent||''].join('\n');
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(uiCopy('已複製 '+Math.min(200,box._rows.length)+' 筆','Copied '+Math.min(200,box._rows.length)+' records'),'success')}
 catch{toast(uiCopy('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'),'error')}}
/* P15 */
let p25TopAll=false;
function p25TopSheet(all){p25TopAll=!!all;const year=localDate().slice(0,4),cur=petCurrency(currentPet()),pool=insightExpenses().filter(r=>p25TopAll||r.occurred_on.startsWith(year+'-')),poolSum=n24Sum(pool),rows=pool.sort((a,b)=>Number(b.amount_minor)-Number(a.amount_minor)||String(b.occurred_on).localeCompare(String(a.occurred_on))).slice(0,5);
 modal(p25TopAll?uiCopy('歷年最大筆支出','Largest expenses of all time'):uiCopy('今年最大筆支出','Largest expenses this year'),'<div data-insight-top><div class="segmented p25-top" role="group" aria-label="'+esc(uiCopy('範圍','Range'))+'"><button type="button" data-action="insightFundTop" data-id="year" aria-pressed="'+!p25TopAll+'">'+esc(uiCopy('今年','This year'))+'</button><button type="button" data-action="insightFundTop" data-id="all" aria-pressed="'+p25TopAll+'">'+esc(uiCopy('全部','All time'))+'</button></div>'+
  (rows.length?rows.map((r,i)=>row(['🥇','🥈','🥉','4️⃣','5️⃣'][i],fundText(r)||uiCopy('支出','Expense'),r.occurred_on+(poolSum?uiCopy(' · 佔 ',' · ')+p26Pct(r.amount_minor,poolSum)+uiCopy('',' of the total'):''),'<span class="fund-amount expense">−'+esc(formatMoney(r.amount_minor,cur))+'</span>'+editButton('editFund',r.id))).join(''):empty(esc(p25TopAll?uiCopy('還沒有支出紀錄','No expenses yet'):uiCopy('今年還沒有支出紀錄','No expenses this year'))))+'</div>')}
function p25Paint(){const s=document.getElementById('screen'),p=currentPet();if(!s||!p)return;const today=localDate();
 if(meta.tab==='health'){/* P2 */const tile=s.querySelector('[data-cl-tools=top] [data-action=careProfile] .cl-sub');if(tile&&!tile.querySelector('[data-cp-age]')){const at=cpGet(p).as_of;if(validDate(String(at||''))){const n=dayNumber(today)-dayNumber(at);if(n>=180)tile.insertAdjacentHTML('beforeend','<span data-cp-age> · '+esc(uiCopy(Math.floor(n/30)+' 個月沒更新','not updated for '+Math.floor(n/30)+' months'))+'</span>')}}}
 else if(meta.tab==='home'){/* P8 */const grid=s.querySelector('.pet-date-grid');if(grid&&!s.querySelector('[data-human-age]')){const n=p25HumanAge(p);if(n)grid.insertAdjacentHTML('beforeend','<p class="caption" data-human-age><span class="ha-main"><span>'+esc(uiCopy('🎈 趣味換算：','🎈 For fun:'))+'</span>'+uiCopy('<wbr>',' ')+'<span>'+esc(uiCopy('約等於人類 '+n+' 歲','about '+n+' in human years'))+'</span></span><span class="ha-note">'+esc(uiCopy('常見算法，僅供參考','A common rule of thumb only'))+'</span></p>')}}
 else if(meta.tab==='walk'){const ss=insightSessions(),streak=s.querySelector('[data-insight-panel=walk] [data-insight-streak]');
  /* P9 */if(streak&&!s.querySelector('[data-act-today]')){const t=ss.filter(x=>x.day===today);if(t.length)streak.insertAdjacentHTML('afterend','<p class="caption" data-act-today>'+esc(uiCopy('今天 '+t.length+' 次・'+insightMinutes(t.reduce((a,x)=>a+Number(x.duration_seconds||0),0))+' 分','Today: '+insightPlural(t.length,'session','sessions')+', '+insightMinutes(t.reduce((a,x)=>a+Number(x.duration_seconds||0),0))+' min'))+'</p>')}
  /* P10 */const goal=insightPrefs().weekly_goal_min,gbox=s.querySelector('[data-insight-panel=walk] [data-insight-goal]');if(goal&&gbox&&!s.querySelector('[data-goal-weeks]')&&ss.length){let hit=0;for(let i=0;i<8;i++){const to=addDays(today,-7*i),from=addDays(to,-6);if(insightMinutes(ss.filter(x=>x.day>=from&&x.day<=to).reduce((a,x)=>a+Number(x.duration_seconds||0),0))>=goal)hit++}
   gbox.insertAdjacentHTML('beforeend','<p class="caption" data-goal-weeks>'+esc(uiCopy('過去 8 週有 '+hit+' 週達標','Goal reached in '+hit+' of the last 8 weeks'))+'</p>')}}
 else if(meta.tab==='diary'){const items=owned('diary_entries').filter(d=>validDate(String(d.occurred_on))),heads=[...s.querySelectorAll('.section-row')].filter(r=>!r.closest('[data-on-this-day]')),head=heads.find(r=>/回憶時間軸|Memory timeline/.test(r.textContent))||heads.at(-1);if(!head||!items.length)return;
  /* P5 */if(!s.querySelector('[data-diary-streak]')){const days=new Set(items.map(d=>d.occurred_on));let cur=0,d=days.has(today)?today:addDays(today,-1);while(days.has(d)){cur++;d=addDays(d,-1)}
   head.insertAdjacentHTML('afterend','<p class="caption" data-diary-streak>'+esc((cur>1?uiCopy('已連續寫 '+cur+' 天・','Written '+cur+' days in a row · '):'')+uiCopy('總共 '+items.length+' 篇，寫了 '+days.size+' 天','Total '+items.length+' entries on '+days.size+' days'))+'</p>')}
  /* P6 */if(!head.querySelector('[data-action=diaryRandom]')&&!head.querySelector('.mini-link')&&items.filter(d=>d.occurred_on<today).length>=3)head.insertAdjacentHTML('beforeend','<button type="button" class="mini-link" data-action="diaryRandom">'+esc(uiCopy('🎲 隨機回憶','🎲 Random memory'))+'</button>')}}
function p25ModalPaint(){const m=document.querySelector('.modal');if(!m)return;
 /* P3 P4 */const vf=m.querySelector('form[data-form=vetQuestions]');if(vf&&!vf.querySelector('[data-vq-suggest]')){vf.querySelector('[data-action=vqAdd]')?.insertAdjacentHTML('afterend','<p class="field">'+esc(uiCopy('常見的問題（點一下加入）','Common questions (tap to add)'))+'</p><div class="cp-opts" data-vq-suggest>'+B21_QUESTIONS.map((q,i)=>'<button type="button" class="chip-button" data-action="vqSuggest" data-id="'+i+'">'+esc(uiCopy(q[0],q[1]))+'</button>').join('')+'</div>');
   if(vqList().length)vf.querySelector('button[type=submit]')?.insertAdjacentHTML('afterend','<div class="line"></div><button type="button" class="button outline wide vq-clear" data-action="vqClear">'+esc(uiCopy('✅ 都問完了，清空清單','✅ All asked — clear the list'))+'</button>')}
 /* P11 */const hrs=m.querySelector('[data-insight-hours]');if(hrs&&!m.querySelector('[data-insight-weekdays]')){const from=addDays(localDate(),-89),ss=insightSessions().filter(x=>x.day>=from),names=uiCopy('日一二三四五六','SMTWTFS'),en=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],mins=Array(7).fill(0);ss.forEach(x=>{mins[new Date(x.day+'T12:00:00').getDay()]+=Number(x.duration_seconds||0)});
   const order=dpRead().week==='mon'?[1,2,3,4,5,6,0]:[0,1,2,3,4,5,6],max=Math.max(...mins,1);hrs.insertAdjacentHTML('afterend','<h4>'+esc(uiCopy('星期幾（近 90 天）','Day of the week (last 90 days)'))+'</h4><ol class="insight-bars" data-insight-weekdays>'+order.map(i=>'<li><span class="insight-bar-label">'+esc(uiCopy('週'+names[i],en[i]))+'</span>'+insightBar(mins[i]/max*100,uiCopy('週'+names[i],en[i])+' '+insightMinutes(mins[i]))+'<span class="insight-bar-value">'+esc(uiCopy(insightMinutes(mins[i])+' 分',insightMinutes(mins[i])+' min'))+'</span></li>').join('')+'</ol>')}
 /* P14 */const yr=m.querySelector('[data-insight-year]');if(yr&&!yr.querySelector('[data-year-vs]')&&Number(yr.dataset.insightYear)===Number(localDate().slice(0,4))){const y=Number(yr.dataset.insightYear),md=localDate().slice(4),cur=petCurrency(currentPet()),ex=insightExpenses(),a=n24Sum(ex.filter(r=>r.occurred_on>=y+'-01-01'&&r.occurred_on<=y+md)),b=n24Sum(ex.filter(r=>r.occurred_on>=(y-1)+'-01-01'&&r.occurred_on<=(y-1)+md)),d=a-b;
   if(b)yr.querySelector('.grid2')?.insertAdjacentHTML('afterend','<p class="caption" data-year-vs>'+esc(uiCopy('去年同期（到 '+shortMd(localDate())+'）'+formatMoney(b,cur)+'，','Same period last year (to '+shortMd(localDate())+'): '+formatMoney(b,cur)+', '))+'<small data-fs-vs="'+(d>0?'up':d<0?'down':'same')+'">'+esc(d===0?uiCopy('今年一樣','the same this year'):uiCopy('今年 '+(d>0?'+':'−')+formatMoney(Math.abs(d),cur),'this year '+(d>0?'+':'−')+formatMoney(Math.abs(d),cur)))+'</small></p>')}
 /* P12 P13 */const fq=m.querySelector('[data-fund-search]');if(fq&&!fq.querySelector('.fq-range')){fq.querySelector('.fq-kind').insertAdjacentHTML('afterend','<div class="segmented fq-range" role="group" aria-label="'+esc(uiCopy('期間','Period'))+'">'+[['all','全部時間','Any time'],['month','本月','This month'],['last','上月','Last month'],['year','今年','This year']].map(([k,z,e],i)=>'<button type="button" data-action="fundSearchRange" data-id="'+k+'" aria-pressed="'+(i===0)+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div>');
   fq.insertAdjacentHTML('beforeend','<button type="button" class="button outline wide fq-copy" data-action="fundSearchCopy">'+esc(uiCopy('⧉ 複製這些結果','⧉ Copy these results'))+'</button>');fundSearchRun()}}
const p25BaseAction=handleAction;handleAction=async function(action,id,...rest){
 if(action==='healthYear')return healthYearSheet(id);if(action==='vqSuggest')return vqSuggest(id);if(action==='vqClear')return vqClear(document.querySelector('.modal [data-action=vqClear]'));
 if(action==='diaryRandom')return diaryRandom(id);if(action==='fundSearchCopy')return fundSearchCopy();if(action==='insightFundTop')return p25TopSheet(id==='all');
 if(action==='fundSearchRange'){document.querySelectorAll('.modal .fq-range button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)));return fundSearchRun()}
 return p25BaseAction(action,id,...rest)};
const p25BasePaint=b13Paint;b13Paint=function(root){p25BasePaint(root);try{p25Paint();p25ModalPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('p25-css'))return;const s=document.createElement('style');s.id='p25-css';s.textContent=
 '.fq-range{margin:0 0 10px}.p25-top{margin:0 0 12px}:root:root .modal .fq-copy,:root:root .modal .vq-clear{margin:10px 0 0;min-height:44px}.p25-memory{font-size:17px;line-height:1.7;white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0 14px}'+
 '[data-vq-suggest]{margin-bottom:12px}[data-vq-suggest] .chip-button{min-height:44px}[data-human-age]{grid-column:1/-1;margin:4px 0 0}[data-act-today]{margin:0 0 2px}[data-goal-weeks]{margin:4px 0 0}[data-diary-streak]{margin:0 0 2px}';document.head.append(s)})();
/* ======================= Claude batch 26 =======================
   Fifteen small additions. Records only: counts, sums and copy-to-text; nothing scores, diagnoses or advises.
   Not touched: the fund amount form, quick amounts and calculator (Codex lock 716953a), and every GPT function body.
   Diary    D1 this year's entries and the longest streak   D2 the random memory shows what else was recorded that day   D3 copy that entry
   Activity A1 this week vs last week   A2 30-day average per session   A3 busiest time and weekday in the time-of-day sheet   A4 this year's total (only when older records exist)
   Health   H1 copy the yearly summary   H2 the previous year's counts under the summary   H3 copy the vet question list
   Fund     F1 search sort: newest / largest   F2 search: tap a category you use   F3 yearly sheet: the costliest month   F4 largest expenses: share of the total   F5 copy the yearly spending
   Copy actions are text links (button level 4) so no sheet gains a second stacked full-width button.
   Every paint adds its node once, guarded by its own data attribute. */
function p26Pct(part,total){const v=Number(part)/Number(total)*100;return (v>0&&v<1?'<1':String(Math.round(v)))+'%'}
async function p26Copy(text){try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(uiCopy('已複製','Copied'),'success')}catch{toast(uiCopy('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically'),'error')}}
function p26Link(action,zh,en,id){return '<p class="p26-copy"><button type="button" class="mini-link" data-action="'+action+'"'+(id?' data-id="'+esc(id)+'"':'')+'>'+esc(uiCopy(zh,en))+'</button></p>'}
function p26Entries(root){return [...root.querySelectorAll('.entry')].map(e=>'• '+[e.querySelector('strong')?.textContent,e.querySelector('small')?.textContent,e.querySelector('.entry-end .fund-amount')?.textContent].filter(Boolean).join(' · '))}
function p26WeekStart(day){const d=new Date(day+'T12:00:00').getDay(),back=dpRead().week==='mon'?(d+6)%7:d;return addDays(day,-back)}
function p26Mins(list){return insightMinutes(list.reduce((a,x)=>a+Number(x.duration_seconds||0),0))}
function p26HM(min){const h=Math.floor(min/60),m=min%60;return h?uiCopy(h+' 小時 '+m+' 分',h+' h '+m+' min'):uiCopy(m+' 分',m+' min')}
function p26Longest(days){const s=[...days].sort();let best=0,run=0,prev='';for(const d of s){run=prev&&addDays(prev,1)===d?run+1:1;best=Math.max(best,run);prev=d}return best}
const P26_SLOTS=[['清晨 5–9 點','early morning (5–9)',h=>h>=5&&h<9],['白天 9–17 點','daytime (9–17)',h=>h>=9&&h<17],['傍晚 17–21 點','evening (17–21)',h=>h>=17&&h<21],['夜間 21–5 點','night (21–5)',h=>h>=21||h<5]];
function p26Paint(){const s=document.getElementById('screen'),p=currentPet();if(!s||!p)return;const today=localDate();
 if(meta.tab==='walk'){const ss=insightSessions(),streak=s.querySelector('[data-insight-panel=walk] [data-insight-streak]');if(!streak||!ss.length)return;
  /* A1 A2 */if(!s.querySelector('[data-act-week]')){const w=p26WeekStart(today),lw=addDays(w,-7),now=p26Mins(ss.filter(x=>x.day>=w&&x.day<=today)),last=p26Mins(ss.filter(x=>x.day>=lw&&x.day<w)),m30=ss.filter(x=>x.day>addDays(today,-30));
   const parts=[uiCopy('本週 '+now+' 分（上週 '+last+' 分）','This week '+now+' min (last week '+last+')')];if(m30.length)parts.push(uiCopy('近 30 天平均每次 '+Math.round(p26Mins(m30)/m30.length)+' 分','30-day average '+Math.round(p26Mins(m30)/m30.length)+' min per session'));
   (s.querySelector('[data-act-today]')||streak).insertAdjacentHTML('afterend','<p class="caption" data-act-week>'+esc(parts.join(' · '))+'</p>')}
  /* A4 */const y=today.slice(0,4),yr=ss.filter(x=>x.day.startsWith(y+'-'));if(!s.querySelector('[data-act-year]')&&yr.length&&yr.length<ss.length){const tot=s.querySelector('[data-act-total]')||s.querySelector('[data-act-week]');tot?.insertAdjacentHTML('afterend','<p class="caption" data-act-year>'+esc(uiCopy('今年 '+yr.length+' 次・共 '+p26HM(p26Mins(yr)),'This year: '+insightPlural(yr.length,'session','sessions')+', '+p26HM(p26Mins(yr))))+'</p>')}}
 else if(meta.tab==='diary'){/* D1 */const st=s.querySelector('[data-diary-streak]');if(st&&!s.querySelector('[data-diary-year]')){const items=owned('diary_entries').filter(d=>validDate(String(d.occurred_on))),y=today.slice(0,4),n=items.filter(d=>d.occurred_on.startsWith(y+'-')).length,best=p26Longest(new Set(items.map(d=>d.occurred_on)));
   st.insertAdjacentHTML('afterend','<p class="caption" data-diary-year>'+esc(uiCopy('今年 '+n+' 篇・最長連續 '+best+' 天','This year: '+n+' entries · longest streak '+best+' days'))+'</p>')}}}
function p26ModalPaint(){const m=document.querySelector('.modal');if(!m)return;const p=currentPet();if(!p)return;
 /* H1 H2 */const hy=m.querySelector('[data-health-year]');if(hy&&!hy.querySelector('[data-hy-vs]')){const y=Number(hy.dataset.healthYear),prev=owned('health_records').filter(h=>String(h.occurred_on).startsWith((y-1)+'-')),parts=Object.entries(P25_KIND).map(([k,[,z,e]])=>{const n=prev.filter(h=>h.kind===k).length;return n?uiCopy(z+' '+n+' 次',e+' '+n):''}).filter(Boolean);
   const cap=hy.querySelector(':scope > .caption:last-child'),nav=hy.querySelector(':scope > .two-buttons, :scope > [data-action=healthYear]')||cap;nav?.insertAdjacentHTML('beforebegin',parts.length?'<p class="caption" data-hy-vs>'+esc(uiCopy((y-1)+' 年：',(y-1)+': ')+parts.join(uiCopy('・',' · ')))+'</p>':'<span data-hy-vs hidden></span>');if(hy.querySelector('.entry'))cap?.insertAdjacentHTML('beforebegin',p26Link('healthYearCopy','⧉ 複製這份小結','⧉ Copy this summary'))}
 /* H3 */const vf=m.querySelector('form[data-form=vetQuestions]');if(vf&&!vf.querySelector('[data-action=vqCopy]')&&vqList(p).length)vf.querySelector('[data-vq-rows]')?.insertAdjacentHTML('beforebegin',p26Link('vqCopy','⧉ 複製已保存的問題','⧉ Copy the saved questions'));
 /* D2 D3 */const rd=m.querySelector('[data-diary-random]');if(rd&&!rd.querySelector('[data-random-day]')){const d=owned('diary_entries').find(x=>x.id===rd.dataset.diaryRandom);if(d){const day=d.occurred_on,w=insightSessions().filter(x=>x.day===day).length,h=owned('health_records').filter(x=>x.occurred_on===day).length,f=owned('fund_transactions').filter(x=>x.occurred_on===day).length,others=owned('diary_entries').filter(x=>x.occurred_on===day&&x.id!==d.id).length;
   const parts=[w&&uiCopy('活動 '+w+' 次','activity '+w),h&&uiCopy('健康紀錄 '+h+' 筆','health records '+h),f&&uiCopy('基金紀錄 '+f+' 筆','fund records '+f),others&&uiCopy('其他日記 '+others+' 篇','other entries '+others)].filter(Boolean);
   rd.querySelector('.p25-memory')?.insertAdjacentHTML('afterend',(parts.length?'<p class="caption" data-random-day>'+esc(uiCopy('那天還記了：','Also recorded that day: ')+parts.join(uiCopy('・',' · ')))+'</p>':'<span data-random-day hidden></span>')+p26Link('diaryCopy','⧉ 複製這篇','⧉ Copy this entry',d.id))}}
 /* A3 */const hrs=m.querySelector('[data-insight-hours]');if(hrs&&!m.querySelector('[data-insight-peak]')){const ss=insightSessions().filter(x=>x.day>=addDays(localDate(),-89));if(ss.length){const c=P26_SLOTS.map(sl=>ss.filter(x=>sl[2](x.hour)).length),i=c.indexOf(Math.max(...c)),wd=Array(7).fill(0);ss.forEach(x=>wd[new Date(x.day+'T12:00:00').getDay()]++);const j=wd.indexOf(Math.max(...wd));
   hrs.insertAdjacentHTML('beforebegin','<p class="p26-peak" data-insight-peak>'+esc(uiCopy('最常：'+P26_SLOTS[i][0]+'（'+c[i]+' 次）、週'+'日一二三四五六'[j]+'（'+wd[j]+' 次）','Most often: '+P26_SLOTS[i][1]+' ('+c[i]+'), '+['Sundays','Mondays','Tuesdays','Wednesdays','Thursdays','Fridays','Saturdays'][j]+' ('+wd[j]+')'))+'</p>')}}
 /* F3 F5 */const yr=m.querySelector('[data-insight-year]');if(yr&&!yr.querySelector('[data-year-peak]')){const y=Number(yr.dataset.insightYear),cur=petCurrency(p),ex=insightExpenses().filter(r=>r.occurred_on.startsWith(y+'-')),mon=Array.from({length:12},(_,i)=>n24Sum(ex.filter(r=>Number(r.occurred_on.slice(5,7))===i+1))),top=Math.max(...mon),k=mon.indexOf(top);
   const bars=yr.querySelector('.insight-bars');if(top>0&&bars){bars.insertAdjacentHTML('beforebegin','<p class="caption" data-year-peak>'+esc(uiCopy('花最多的是 '+(k+1)+' 月：','Costliest month: '+['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][k]+', '))+'<span class="money-neg">−'+esc(formatMoney(top,cur))+'</span></p>');yr.insertAdjacentHTML('beforeend',p26Link('insightYearCopy','⧉ 複製年度花費','⧉ Copy this year’s spending'))}
   else yr.insertAdjacentHTML('beforeend','<span data-year-peak hidden></span>')}
 /* F1 F2 */const fq=m.querySelector('[data-fund-search]');if(fq&&fq.querySelector('.fq-range')&&!fq.querySelector('.fq-sort')){const cats={};owned('fund_transactions').forEach(r=>{const c=fundParts(r).cat;if(c)cats[c]=(cats[c]||0)+1});const top=Object.entries(cats).sort((a,b)=>b[1]-a[1]).map(x=>x[0]);top.length=top.length>=6?6:top.length>=4?4:top.length;/* full rows only: 2, 3, 2×2 or 3×2 equal cells */
   fq.querySelector('.fq-range').insertAdjacentHTML('afterend','<div class="segmented fq-sort" role="group" aria-label="'+esc(uiCopy('排序','Sort'))+'">'+[['date','最新的在前','Newest first'],['amount','金額大的在前','Largest first']].map(([k,z,e],i)=>'<button type="button" data-action="fundSearchSort" data-id="'+k+'" aria-pressed="'+(i===0)+'">'+esc(uiCopy(z,e))+'</button>').join('')+'</div>'+
    (top.length>1?'<div class="p26-cats" data-fq-cats style="--n:'+(top.length===4?2:Math.min(3,top.length))+'">'+top.map(c=>'<button type="button" class="chip-button" data-action="fundSearchCat" data-id="'+esc(c)+'">'+fundCatEmoji(c)+' '+esc(c)+'</button>').join('')+'</div>':''))}}
function healthYearCopy(){const hy=document.querySelector('.modal [data-health-year]');if(!hy)return;const p=currentPet();
 return p26Copy([uiCopy((p?.name||'')+' '+hy.dataset.healthYear+' 年健康小結',(p?.name||'')+' — '+hy.dataset.healthYear+' health summary'),...p26Entries(hy),hy.querySelector('[data-hy-vs]')?.textContent||'',uiCopy('（只是紀錄的次數，不做任何判斷）','(Counts of records only; nothing is assessed.)')].filter(Boolean).join('\n'))}
function insightYearCopy(){const yr=document.querySelector('.modal [data-insight-year]');if(!yr)return;const p=currentPet(),cur=petCurrency(p),y=Number(yr.dataset.insightYear),ex=insightExpenses().filter(r=>r.occurred_on.startsWith(y+'-')),cats={};
 ex.forEach(r=>{const c=fundParts(r).cat||uiCopy('未分類','Uncategorized');cats[c]=(cats[c]||0)+Number(r.amount_minor||0)});
 const lines=[uiCopy((p?.name||'')+' '+y+' 年花費',(p?.name||'')+' — '+y+' spending'),uiCopy('全年支出 −','Total spent −')+formatMoney(n24Sum(ex),cur)];
 for(let i=1;i<=12;i++){const v=n24Sum(ex.filter(r=>Number(r.occurred_on.slice(5,7))===i));if(v)lines.push(uiCopy('• '+i+' 月 −','• Month '+i+' −')+formatMoney(v,cur))}
 Object.entries(cats).sort((a,b)=>b[1]-a[1]).forEach(([c,v])=>lines.push('• '+(typeof dataLabel==='function'?dataLabel(c):c)+' −'+formatMoney(v,cur)));return p26Copy(lines.join('\n'))}
function vqCopy(){const p=currentPet(),list=vqList(p);if(!list.length)return;return p26Copy([uiCopy('想問獸醫的事（'+(p?.name||'')+'）','Questions for the vet ('+(p?.name||'')+')'),...list.map((q,i)=>(i+1)+'. '+q)].join('\n'))}
function diaryCopy(id){const d=owned('diary_entries').find(x=>x.id===id);if(!d)return;return p26Copy(d.occurred_on+' '+(moodIcon[d.mood]||'🐾')+'\n'+(d.note||''))}
const p26BaseAction=handleAction;handleAction=async function(action,id,...rest){
 if(action==='healthYearCopy')return healthYearCopy();if(action==='insightYearCopy')return insightYearCopy();if(action==='vqCopy')return vqCopy();if(action==='diaryCopy')return diaryCopy(id);
 if(action==='fundSearchSort'){document.querySelectorAll('.modal .fq-sort button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)));return fundSearchRun()}
 if(action==='fundSearchCat'){const t=document.querySelector('.modal #fq-text');if(!t)return;t.value=t.value===id?'':id;document.querySelectorAll('.modal [data-fq-cats] button').forEach(b=>b.setAttribute('aria-pressed',String(t.value===b.dataset.id)));return fundSearchRun()}
 return p26BaseAction(action,id,...rest)};
const p26BasePaint=b13Paint;b13Paint=function(root){p26BasePaint(root);try{p26Paint();p26ModalPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('p26-css'))return;const s=document.createElement('style');s.id='p26-css';s.textContent=
 '.fq-sort{margin:0 0 10px}[data-fq-cats]{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:8px;margin:0 0 10px}[data-fq-cats] .chip-button{width:100%;justify-content:center;text-align:center;white-space:normal;word-break:keep-all;overflow-wrap:anywhere}[data-fq-cats] .chip-button{min-height:44px}[data-fq-cats] .chip-button[aria-pressed=true]{background:var(--brand,#2f6b4f);color:#fff}'+
 '.p26-copy{margin:8px 0 0;text-align:right}.p26-copy .mini-link{min-height:44px}.p26-peak{font-weight:700;margin:0 0 10px}[data-act-week],[data-act-year],[data-diary-year]{margin:0 0 2px}[data-hy-vs]{margin:0 0 10px}';document.head.append(s)})();

/* ===== Multi-pet audit (2026-11-10): touch sizes, equal-width rows and rainbow-pet wording. Display only; no record is changed. ===== */
function m27Paint(){const p=currentPet(),scr=document.getElementById('screen');if(!p||!scr||!isMemorialPet(p))return;
 /* Walk: "last 7 days" is always 0 for a rainbow pet, so show everything you did together instead. */
 const mw=scr.querySelector('[data-memorial-walk]'),g=mw&&[...scr.querySelectorAll('.grid2')].find(x=>mw.compareDocumentPosition(x)&Node.DOCUMENT_POSITION_FOLLOWING);
 if(g&&!g.hasAttribute('data-m27-walk')){const all=owned('walk_sessions'),ps=g.querySelectorAll('.panel');if(ps.length===2){g.setAttribute('data-m27-walk','');
   ps[0].querySelector('strong').textContent=uiCopy(all.length+' 次',all.length+(all.length===1?' time':' times'));ps[0].querySelector('.desc').textContent=uiCopy('一起活動的全部紀錄','Everything you did together');
   ps[1].querySelector('strong').textContent=activityMinutesText(all.reduce((s,x)=>s+Number(x.duration_seconds||0),0));ps[1].querySelector('.desc').textContent=uiCopy('一起活動的總時間','Total time together')}}
 /* Health: no "today's count" for a rainbow pet; the tiles stay for adding past observations. */
 const ob=scr.querySelector('section.daily-observations');if(ob&&!ob.hasAttribute('data-m27-obs')){ob.setAttribute('data-m27-obs','');const c=[...ob.querySelectorAll(':scope > .caption')].find(x=>/今天已有填報|today/i.test(x.textContent));if(c)c.textContent=uiCopy('🌈 想補記以前的觀察，點下面的方塊就可以。','🌈 Tap a tile below to add a past observation.');
   ob.querySelectorAll('.observation-group .desc').forEach(d=>{if(/今日尚未記錄|Not recorded today/.test(d.textContent))d.textContent=uiCopy('點一下補記','Tap to add a past one')})}}
const m27BasePaint=b13Paint;b13Paint=function(root){m27BasePaint(root);try{m27Paint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('m27-css'))return;const s=document.createElement('style');s.id='m27-css';s.textContent=
 /* switches and checkbox rows: the whole row is the ≥44px tap target */
 '.reminder-toggle{min-height:44px}[data-tracker-row] .entry-text{display:flex;align-items:center;gap:8px;min-height:44px}'+
 /* one-row choices: equal cells that fill the row */
 '.weight-ranges,.insight-goal-presets,.sup-days,.batch-detail-links{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:8px;flex-wrap:nowrap}'+
 '.weight-ranges>*,.insight-goal-presets>*,.sup-days>*,.batch-detail-links>*{width:100%;margin:0;min-height:44px;justify-content:center;text-align:center}'+
 /* many chips: two equal columns; an odd last chip takes the whole row */
 '.routine-presets,[data-vq-suggest],.sup-presets{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}'+
 '.routine-presets>*,[data-vq-suggest]>*,.sup-presets>*{width:100%;margin:0;min-height:44px;justify-content:center;text-align:center;white-space:normal;word-break:keep-all;overflow-wrap:anywhere}'+
 '.routine-presets>:last-child:nth-child(odd),[data-vq-suggest]>:last-child:nth-child(odd),.sup-presets>:last-child:nth-child(odd){grid-column:1/-1}'+
 '[data-form=supply] .form-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}[data-form=supply] .form-actions>*{width:100%;margin:0}.modal [data-form=supply] .form-actions>.button{margin:0;height:auto;min-height:48px}';document.head.append(s)})();
/* ===== Supplements (2026-11-10, revised): quick picks differ by species (cats: hairball paste, cat grass, catnip…; dogs: dental chews,
   joint care…), plus a fold-out list sorted by purpose (mouth, gut, joints, skin/coat, eyes, immunity, heart) tidied from what
   owners share online. Every button only fills a name, in Supplies and in the 🌿 row of 飼糧補給; no dosing or health advice. ===== */
const SUPP_QUICK={
 cat:[['化毛膏','Hairball paste'],['貓草／貓薄荷','Cat grass / catnip'],['離胺酸','L-lysine'],['益生菌','Probiotics'],['蔓越莓','Cranberry'],['魚油','Fish oil']],
 dog:[['潔牙骨','Dental chews'],['關節保健','Joint care'],['魚油','Fish oil'],['益生菌','Probiotics'],['葉黃素','Lutein'],['綜合維他命','Multivitamin']],
 other:[['益生菌','Probiotics'],['魚油','Fish oil'],['關節保健','Joint care'],['綜合維他命','Multivitamin'],['葉黃素','Lutein'],['消化酵素','Digestive enzymes']]};
const SUPP_SPECIES={
 cat:['🐱','貓咪常見','Common for cats',[['幫助排出毛球','Helps pass hairballs',[['化毛膏','Hairball paste'],['排毛粉','Hairball powder']]],['放鬆、玩樂','Relax and play',[['貓草／貓薄荷','Cat grass / catnip']]],['泌尿道保養','Urinary care',[['蔓越莓','Cranberry']]],['貓飼主常買','Popular with cat owners',[['離胺酸','L-lysine']]]]],
 dog:['🐶','狗狗常見','Common for dogs',[['潔牙、啃咬','Teeth and chewing',[['潔牙骨','Dental chews'],['潔牙錠','Dental tablets']]],['關節保養','Joint care',[['關節保健','Joint care']]],['皮毛保養','Skin and coat',[['魚油','Fish oil']]],['眼睛保養','Eye care',[['葉黃素','Lutein']]]]]};
const SUPP_GUIDE=[
 ['🦷','口腔','Mouth',[['嘴巴臭','Bad breath',[['柿子萃取','Persimmon extract']]],['顧口腔菌叢','Oral flora',[['K12 口腔益生菌','K12 oral probiotic']]],['牙齦日常保養','Daily gum care',[['蜂膠','Propolis'],['褐藻','Brown seaweed']]]]],
 ['💩','腸胃','Gut',[['維持菌叢','Gut flora',[['益生菌','Probiotics']]],['幫助好菌生長','Feeds good bacteria',[['益生元','Prebiotics']]],['消化輔助','Digestion support',[['消化酵素','Digestive enzymes']]]]],
 ['🦴','關節','Joints',[['軟骨保養','Cartilage care',[['葡萄糖胺','Glucosamine'],['軟骨素','Chondroitin']]],['關節靈活','Joint mobility',[['UC-II 非變性二型膠原蛋白','UC-II collagen']]],['日常抗氧化','Daily antioxidant',[['薑黃素','Curcumin']]]]],
 ['🐟','皮膚／毛髮','Skin and coat',[['皮毛健康','Skin and coat',[['Omega-3（EPA＋DHA）','Omega-3 (EPA + DHA)']]],['皮膚屏障','Skin barrier',[['神經醯胺','Ceramides']]],['毛髮營養','Coat nutrition',[['生物素','Biotin'],['鋅','Zinc']]]]],
 ['👀','眼睛','Eyes',[['視網膜保養','Retina care',[['葉黃素','Lutein'],['玉米黃素','Zeaxanthin']]],['抗氧化','Antioxidant',[['花青素','Anthocyanins'],['蝦紅素','Astaxanthin']]],['視網膜營養','Retina nutrition',[['DHA','DHA']]]]],
 ['🛡️','免疫','Immunity',[['日常防護','Daily defense',[['β-葡聚糖','Beta-glucan']]],['維持菌叢與防護力','Flora and defense',[['益生菌','Probiotics'],['後生元','Postbiotics']]],['抗氧化','Antioxidant',[['維生素 E','Vitamin E']]]]],
 ['❤️','心血管','Heart',[['心血管保養','Heart care',[['Omega-3（EPA＋DHA）','Omega-3 (EPA + DHA)']]],['心肌營養','Heart muscle nutrition',[['牛磺酸','Taurine'],['輔酶 Q10','CoQ10']]]]]];
/* Adds one custom row to the diet batch list (Codex's OBS_BATCH_ROWS); its records are ordinary appetite observations with the supplement as food type. */
if(typeof OBS_BATCH_ROWS==='object'&&Array.isArray(OBS_BATCH_ROWS.diet)&&!OBS_BATCH_ROWS.diet.some(r=>r.key==='supp')){const i=OBS_BATCH_ROWS.diet.findIndex(r=>r.key==='other');OBS_BATCH_ROWS.diet.splice(i<0?OBS_BATCH_ROWS.diet.length:i,0,{key:'supp',kind:'appetite',label:'🌿 保健品',custom:true})}
function s28Species(){const s=currentPet()?.species;return s==='cat'||s==='dog'?s:'other'}
/* Owner 11/17 21:0x: in the diet sheet supplements are multi-select (tap again to untick); the supplies form keeps one name per item. */
function s28Names(v){return [...new Set(String(v||'').split(/\s*[、,，]\s*/).map(x=>x.trim()).filter(Boolean))]}
function s28Join(list){return list.join(uiCopy('、',', '))}
function s28Btn([z,e],value){const n=uiCopy(z,e);return '<button type="button" class="chip-button" data-action="suppPick" data-id="'+esc(n)+'" aria-pressed="'+s28Names(value).includes(n)+'">'+esc(n)+'</button>'}
function s28Cat([icon,z,e,needs],value){return '<section class="supp-cat"><h4>'+icon+' '+esc(uiCopy(z,e))+'</h4>'+needs.map(([a,b,items])=>'<div class="supp-need"><p class="supp-need-label">'+esc(uiCopy(a,b))+'</p><div class="supp-need-picks">'+items.map(x=>s28Btn(x,value)).join('')+'</div></div>').join('')+'</section>'}
/* ⭐ 我的常用: names the owner typed (or picked from the long list) become buttons for this pet after saving; local to this device and account */
const S28_MINE_MAX=8;
function s28MineKey(pid){return 'pawdays-supp-mine:'+appearanceScope()+':'+pid}
function s28Mine(pid){try{const v=JSON.parse(localStorage.getItem(s28MineKey(pid))||'[]');return Array.isArray(v)?v.filter(x=>typeof x==='string'&&x.trim()&&x.length<=40).slice(0,S28_MINE_MAX):[]}catch{return []}}
function s28MineSet(pid,list){try{localStorage.setItem(s28MineKey(pid),JSON.stringify(list.slice(0,S28_MINE_MAX)))}catch{}}
function s28Known(pid){const p=(meta.state.pets||[]).find(x=>x.id===pid),sp=p?.species==='cat'||p?.species==='dog'?p.species:'other';return SUPP_QUICK[sp].map(([z,e])=>uiCopy(z,e))}
function s28Remember(pid,name){name=String(name||'').trim();if(!pid||!name||name.length>40||[uiCopy('保健品','Supplement'),'保健品'].includes(name)||s28Known(pid).includes(name))return;s28MineSet(pid,[name,...s28Mine(pid).filter(x=>x!==name)])}
function s28MineHtml(pid,value){const list=s28Mine(pid);if(!list.length)return '<div class="supp-mine-wrap" hidden></div>';
 return '<div class="supp-mine-wrap"><p class="supp-box-title">'+esc(uiCopy('⭐ 我的常用（自己填過的）','⭐ My usual (ones you typed)'))+'</p><div class="supp-mine" role="group" aria-label="'+esc(uiCopy('我的常用','My usual'))+'">'+
  list.map(n=>'<div class="supp-mine-item">'+s28Btn([n,n],value)+'<button type="button" class="chip-button supp-mine-del" data-action="suppForget" data-id="'+esc(n)+'" aria-label="'+esc(uiCopy('移除「'+n+'」','Remove “'+n+'”'))+'">×</button></div>').join('')+'</div></div>'}
function s28Hint(box,v){const h=box?.querySelector('[data-supp-hint]');if(!h)return;const ids=[...box.querySelectorAll('[data-action=suppPick]')].map(b=>b.dataset.id),multi=!box.classList.contains('sup-supp'),names=multi?s28Names(v):(v?[v]:[]),fresh=names.filter(n=>!ids.includes(n));
 h.hidden=!fresh.length;h.textContent=fresh.length?uiCopy('✨ 存檔後「'+fresh.join('、')+'」會變成按鈕，下次點一下就好','✨ After saving, “'+fresh.join(', ')+'” becomes a button for next time'):''}
function s28Box(cls,value){const sp=s28Species(),own=SUPP_SPECIES[sp],pid=currentPet()?.id||'',multi=cls!=='sup-supp';
 const how=multi?uiCopy('可以複選，再點一下取消','pick several; tap again to untick'):uiCopy('點一下填入，再點取消','tap to fill, tap again to clear');
 const title=sp==='cat'?uiCopy('🐱 貓咪常用（'+how+'）','🐱 Popular for cats ('+how+')'):sp==='dog'?uiCopy('🐶 狗狗常用（'+how+'）','🐶 Popular for dogs ('+how+')'):uiCopy('常見保健品（'+how+'）','Common supplements ('+how+')');
 return '<div class="supp-box '+cls+'" data-supp-box data-species="'+sp+'" data-pet="'+esc(pid)+'"><p class="caption supp-hint" data-supp-hint aria-live="polite" hidden></p>'+s28MineHtml(pid,value)+'<p class="supp-box-title">'+esc(title)+'</p>'+
  '<div class="supp-picks supp-quick" role="group" aria-label="'+esc(title)+'">'+SUPP_QUICK[sp].map(x=>s28Btn(x,value)).join('')+'</div>'+
  '<details class="supp-guide"><summary>'+esc(uiCopy('依用途找：口腔、腸胃、關節、皮毛、眼睛、免疫、心血管','Browse by purpose: mouth, gut, joints, coat, eyes, immunity, heart'))+'</summary>'+
  '<p class="caption supp-note">'+esc(uiCopy('網友分享整理，只是幫你快速填名稱，不是醫療建議。要不要吃、吃多少，請先問獸醫；有不舒服請先就醫。','Tidied from what other owners share. It only fills in a name and is not medical advice. Ask your vet whether and how much to give, and see a vet first if your pet seems unwell.'))+'</p>'+
  (own?s28Cat(own,value):'')+SUPP_GUIDE.map(c=>s28Cat(c,value)).join('')+'</details></div>'}
function s28Sync(box,v){const multi=!box?.classList.contains('sup-supp'),names=multi?s28Names(v):[v];box?.querySelectorAll('[data-action=suppPick]').forEach(b=>b.setAttribute('aria-pressed',String(!!v&&names.includes(b.dataset.id))));s28Hint(box,v)}
function s28Paint(){const row=document.querySelector('.modal form[data-form=observationBatch] [data-batch-row=supp]');if(!row||row.querySelector('[data-supp-box]'))return;const inp=row.querySelector('input[name=food_supp]');if(!inp)return;
 inp.placeholder=uiCopy('保健品名稱（可略過），例如 益生菌','Supplement name (optional), e.g. probiotics');inp.setAttribute('aria-label',uiCopy('保健品名稱（可略過）','Supplement name (optional)'));inp.insertAdjacentHTML('afterend',s28Box('batch-supp',inp.value.trim()));
 inp.addEventListener('input',()=>s28Sync(row.querySelector('[data-supp-box]'),inp.value.trim()))}
const s28BasePaint=b13Paint;b13Paint=function(root){s28BasePaint(root);try{s28Paint()}catch(e){insightReport(e)}};
const s28BaseAction=handleAction;handleAction=async function(action,id,...rest){
 if(action==='suppPick'){const box=document.querySelector('.modal [data-supp-box]'),n=String(id||'');if(!box||!n)return;const f=box.closest('form'),sup=f?.dataset.form==='supply';
  const inp=sup?f.elements.name:box.closest('[data-batch-row]')?.querySelector('input[name=food_supp]');if(!inp)return;let on;
  if(sup){on=inp.value.trim()!==n;inp.value=on?n:''}
  else{const list=s28Names(inp.value);on=!list.includes(n);const next=on?[...list,n]:list.filter(x=>x!==n),joined=s28Join(next);
   if(joined.length>(Number(inp.maxLength)>0?inp.maxLength:80)){toast(uiCopy('保健品名稱太長，最多 80 個字；請先取消一項','Too many names (80 characters max); untick one first'),'warning');return}inp.value=joined}
  if(sup&&on){f.elements.kind.value='supp';f.elements.days.value='30'}s28Sync(box,inp.value.trim());
  /* a pick from the long list folds it back up so the filled field is in view */
  const g=box.querySelector('details.supp-guide');if(on&&g?.open&&g.querySelector('[data-id="'+CSS.escape(n)+'"]')){g.open=false;inp.scrollIntoView?.({block:'nearest'})}return}
 if(action==='suppForget'){const box=document.querySelector('.modal [data-supp-box]'),pid=box?.dataset.pet,n=String(id||'');if(!box||!pid||!n)return;s28MineSet(pid,s28Mine(pid).filter(x=>x!==n));
  const f=box.closest('form'),inp=f?.dataset.form==='supply'?f.elements.name:box.closest('[data-batch-row]')?.querySelector('input[name=food_supp]'),v=inp?.value.trim()||'';
  box.querySelector('.supp-mine-wrap').outerHTML=s28MineHtml(pid,v);s28Sync(box,v);toast(uiCopy('已移除「'+n+'」按鈕','Removed “'+n+'”'),'success');return}
 if(action==='observationBatchSave'){const f=document.querySelector('.modal form[data-form=observationBatch]'),inp=f?.elements.food_supp;if(inp&&f.elements.st_supp?.value&&!inp.value.trim())inp.value=uiCopy('保健品','Supplement')
  const name=inp&&f.elements.st_supp?.value?inp.value.trim():'',pid=currentPet()?.id;const r=await s28BaseAction(action,id,...rest);if(name&&!document.querySelector('.modal form[data-form=observationBatch]'))for(const n of s28Names(name))s28Remember(pid,n);return r}
 return s28BaseAction(action,id,...rest)};
const s28BaseSubmit=handleSubmit;handleSubmit=async function(form,submitter){const sup=form?.dataset?.form==='supply'&&form.elements.kind?.value==='supp',name=sup?form.elements.name.value.trim():'',pid=form?.dataset?.pet;
 const r=await s28BaseSubmit(form,submitter);if(name&&!form.isConnected)s28Remember(pid,name);return r};
(function(){if(document.getElementById('s28-css'))return;const s=document.createElement('style');s.id='s28-css';s.textContent=
 /* six quick picks fill two rows of three (two per row on very narrow phones); the purpose list stacks a small grey purpose over its picks */
 '.supp-box{margin:8px 0}.supp-box-title{margin:4px 0;font-size:14px;color:var(--muted,#6b6b6b)}'+
 '.supp-picks,.supp-need-picks{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:6px 0}.supp-need-picks{grid-template-columns:repeat(2,minmax(0,1fr))}.supp-need-picks>:last-child:nth-child(odd){grid-column:1/-1}'+
 '.supp-picks>*,.supp-need-picks>*{width:100%;margin:0;min-height:44px;padding:4px 8px;justify-content:center;text-align:center;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;line-height:1.3}'+
 '@media (max-width:360px){.supp-picks{grid-template-columns:repeat(2,minmax(0,1fr))}}'+
 '.supp-box [aria-pressed=true]{background:var(--brand,#2f6b4f);color:#fff;border-color:transparent}'+
 '.supp-guide{margin-top:8px;border:1px solid var(--line,#e2ddd5);border-radius:12px;background:transparent}.supp-guide>summary{min-height:44px;display:flex;align-items:center;padding:8px 12px;cursor:pointer;font-weight:600;word-break:keep-all;overflow-wrap:anywhere}'+
 '.supp-guide[open]>summary{border-bottom:1px solid var(--line,#e2ddd5)}.supp-note{margin:8px 12px}.supp-cat{margin:0 12px 12px;padding-top:8px;border-top:1px dashed var(--line,#e2ddd5)}.supp-cat:first-of-type{border-top:0}'+
 '.supp-cat h4{margin:0 0 4px;font-size:15px}.supp-need{margin:6px 0}.supp-need-label{margin:0;font-size:13px;color:var(--muted,#6b6b6b);word-break:keep-all;overflow-wrap:anywhere}'+
 '.supp-mine{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:6px 0 10px}.supp-mine>:last-child:nth-child(odd){grid-column:1/-1}.supp-mine-item{display:grid;grid-template-columns:minmax(0,1fr) 44px;gap:4px}.supp-mine-item>*{width:100%;margin:0;min-height:44px;padding:4px 8px;justify-content:center;text-align:center;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;line-height:1.3}.supp-mine-del{padding:0;font-size:18px}.supp-hint{margin:6px 0}'+
 '[data-form=supply] .supp-box{padding-top:4px}.sup-supp-head{margin:14px 0 0;font-weight:700}'+
 /* Safari's text-wrap:pretty pulled words down and split 「常見」; wrap normally and break only at punctuation */
 '[data-human-age]{text-wrap:wrap;word-break:keep-all;overflow-wrap:anywhere;line-break:strict}'+
 /* two intentional lines (owner's iPhone still showed a half-empty line): the value, then the note in smaller text; each phrase stays whole */
 '[data-human-age]>.ha-main,[data-human-age]>.ha-note{display:block}[data-human-age] .ha-main>span{display:inline-block;max-width:100%}[data-human-age] .ha-note{font-size:.88em;margin-top:2px}'+
 /* same kind everywhere: small text fills each line on iPhone instead of leaving a gap (strict punctuation rules stay) */
 ':root .desc,:root .caption,:root .smallprint{text-wrap:wrap}';document.head.append(s)})();
/* ===== Even rows (2026-11-10, owner's iPhone): chip groups left an empty strip on the right and chip text sat high.
   Each group now gets as many equal columns as its widest chip allows (never under 64px), rows are split evenly
   (5 → 3+2, 7 → 4+3), every row fills the width, and text is centred both ways. Layout only. ===== */
/* .batch-chips:not(.fund-cats): Codex's observation status chips (layout only); .fund-cats sits in Codex's locked fund form and is left alone */
const EQ_SEL='.b19-seg,.insight-chips,.cp-opts,.quick-minutes,.two-buttons,.batch-chips:not(.fund-cats)';
const eqSeen=new WeakSet(),eqPending=new Set();let eqRO=null,eqFrame=0;
function eqAfterResize(entries){
 for(const {target} of entries)eqPending.add(target);
 if(eqFrame)return;
 // Measuring and resizing chips during ResizeObserver delivery can trigger a loop in WebKit.
 eqFrame=requestAnimationFrame(()=>{
  eqFrame=0;
  for(const group of eqPending){
   if(group.isConnected)try{eqFit(group)}catch(e){insightReport(e)}
  }
  eqPending.clear();
 });
}
function eqFit(g){const all=[...g.children].filter(k=>!k.hidden&&(k.classList.contains('quick-break')||getComputedStyle(k).display!=='none'));const kids=all.filter(k=>!k.classList.contains('quick-break'));const n=kids.length;if(n<2){g.classList.remove('eq-rows');return}
 const cs=getComputedStyle(g),W=g.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);if(W<=0)return;
 const key=n+':'+Math.round(W)+':'+kids.map(k=>k.textContent.length).join(',');if(g.dataset.eq===key)return;g.dataset.eq=key;g.classList.add('eq-rows');
 kids.forEach(k=>{k.style.flex='0 0 auto';k.style.maxWidth='none'});const nat=Math.max(64,...kids.map(k=>Math.ceil(k.getBoundingClientRect().width)));
 const fit=Math.max(1,Math.floor((W+8)/(nat+8)));
 /* a .quick-break keeps its meaning (e.g. − steps on one row, + steps on the next): each segment is laid out on its own */
 const segs=[[]];for(const k of all){if(k.classList.contains('quick-break'))segs.push([]);else segs[segs.length-1].push(k)}
 for(const seg of segs.filter(x=>x.length)){const m=seg.length,cols=Math.min(m,fit),rows=Math.ceil(m/cols),base=Math.floor(m/rows),extra=m%rows;let i=0;
  for(let r=0;r<rows;r++){const k=base+(r<extra?1:0);for(let j=0;j<k;j++,i++){seg[i].style.flex='0 0 calc((100% - '+(k-1)*8+'px) / '+k+')';seg[i].style.maxWidth=''}}}}
function eqPaint(){const groups=document.querySelectorAll('#screen :is('+EQ_SEL+'),.modal :is('+EQ_SEL+')');if(!groups.length)return;
 if(!eqRO&&typeof ResizeObserver==='function')eqRO=new ResizeObserver(eqAfterResize);
 groups.forEach(g=>{if(!eqSeen.has(g)){eqSeen.add(g);eqRO?.observe(g)}eqFit(g)})}
const eqBasePaint=b13Paint;b13Paint=function(root){eqBasePaint(root);try{eqPaint()}catch(e){insightReport(e)}};
(function(){if(document.getElementById('eq-css'))return;const s=document.createElement('style');s.id='eq-css';s.textContent=
 '.eq-rows.eq-rows{display:flex;flex-wrap:wrap;align-items:stretch;gap:8px;grid-template-columns:none}.eq-rows.eq-rows>*{margin:0!important}'+
 '.eq-rows.eq-rows>*{box-sizing:border-box;margin:0;width:auto;min-width:0;min-height:44px;display:flex;align-items:center;justify-content:center;text-align:center;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;line-height:1.25;grid-column:auto}'+
 '.eq-rows.eq-rows>[hidden],.eq-rows.eq-rows>.quick-break{display:none}'+
 /* radio chips whose pill is the inner span (飼糧補給 status): the pill fills its slot */
 '.eq-rows.eq-rows>label>input[type=radio]+span{flex:1 1 auto;align-self:stretch;width:100%;min-height:44px;margin:0;display:flex;align-items:center;justify-content:center;text-align:center;box-sizing:border-box}'+
 /* 距離上次: a 2-column grid of tiles (label, how long ago, date) instead of a narrow text column */
 '[data-insight-panel=health] .insight-since{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:4px 0 10px}'+
 '[data-insight-panel=health] .insight-since>li{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:2px;padding:10px 6px;border:1px solid var(--line,#e2ddd5);border-radius:12px;min-width:0;word-break:keep-all;overflow-wrap:anywhere}'+
 '[data-insight-panel=health] .insight-since>li:last-child:nth-child(odd){grid-column:1/-1}'+
 '[data-insight-panel=health] .insight-since .since-k{font-size:14px}[data-insight-panel=health] .insight-since strong{font-size:17px}[data-insight-panel=health] .insight-since small{font-size:12px}';document.head.append(s)})();
/* C200-140: under 「和平常不同的天數」 the vet pack names the latest run of two or more different days in a row per item
   (「連續和平常不同：便便 11/28–11/30（3 天）」). It only restates the owner's records; no reading of what it means. */
const C140_CHANGES={appetite:['left','refused'],water:['less','more','none'],stool:['soft','liquid','hard','none'],urine:['less','more','none'],vomit:['happened'],energy:['tired']};
const c140BaseBrief=observationBriefLines;
observationBriefLines=function(from=addDays(localDate(),-6),to=localDate()){const lines=c140BaseBrief.call(this,from,to);
 try{const i=lines.findIndex(l=>/^和平常不同的天數：/.test(l));if(i<0||!observationsReady())return lines;const runs=[];
  for(const [kind,bad] of Object.entries(C140_CHANGES)){if(!OBSERVATIONS[kind])continue;
   const days=new Set(observationRows(kind).filter(r=>r.occurred_on>=from&&r.occurred_on<=to&&observationKnown(r)&&bad.includes(r.status)).map(r=>r.occurred_on));
   let best=null;for(let d=to;d>=from;d=addDays(d,-1)){if(!days.has(d))continue;let s=d,n=1;while(days.has(addDays(s,-1))&&addDays(s,-1)>=from){s=addDays(s,-1);n++}if(n>=2){best=[s,d,n];break}d=s}
   if(best)runs.push([OBSERVATIONS[kind].label,kind,...best])}
  if(runs.length)lines.splice(i+1,0,uiCopy('連續和平常不同：'+runs.map(([l,,s,e,n])=>l+' '+shortMd(s)+'–'+shortMd(e)+'（'+n+' 天）').join('、'),
   'Different from usual, days in a row: '+runs.map(([,k,s,e,n])=>(C140_EN[k]||k)+' '+c140EnRange(s,e)+' ('+n+' days)').join(', ')))}catch(e){/* the brief stays as it was */}
 return lines};
function c140EnRange(s,e){const f=d=>typeof pdMdL==='function'?pdMdL(d):d;return s.slice(0,7)===e.slice(0,7)?f(s)+'–'+Number(e.slice(8)):f(s)+'–'+f(e)}
const C140_EN={appetite:'Appetite',water:'Drinking',stool:'Poop',urine:'Pee',vomit:'Vomiting',energy:'Energy'};
b13Start();
/* Keep the block's completion value non-callable: some test harnesses evaluate app.js as one expression. */
void 0;
