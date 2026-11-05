/* Claude batch 10 (2026-11-05): insights and entry shortcuts.
   Everything here is computed from records already on this device/account, or from two per-pet device
   preferences (monthly budget, weekly activity goal) kept in localStorage under a "pawdays-" key, so
   "delete all data on this device" clears them. No new tables, no cloud schema, no health judgement.
   Hooked in by wrapping render/handleAction/handleSubmit, so no existing app.js line changes.
   The browser copy is the generated block at the end of app.js (node scripts/sync_claude_insights.cjs). */
const INSIGHT_KINDS=[['visit','🩺','就醫','Vet visit'],['vaccine','💉','疫苗','Vaccine'],['test','🔬','檢查','Test'],['weight','⚖️','體重','Weight'],['other','📝','其他','Other']];
const INSIGHT_DATE_FIELDS=new Set(['occurred_on','done_on','lost_on','doc_date','custom_day']);
function insightPrefKey(p=currentPet()){return 'pawdays-insights:'+JSON.stringify([meta.mode,meta.user?.id||'guest',p?.id||''])}
function insightPrefs(p=currentPet()){
 try{const v=JSON.parse(localStorage.getItem(insightPrefKey(p))||'null')||{};
  const budget=Number.isSafeInteger(v.budget_minor)&&v.budget_minor>0&&v.budget_minor<=999999900?v.budget_minor:0;
  const goal=Number.isSafeInteger(v.weekly_goal_min)&&v.weekly_goal_min>0&&v.weekly_goal_min<=5000?v.weekly_goal_min:0;
  return {budget_minor:budget,weekly_goal_min:goal}}catch{return {budget_minor:0,weekly_goal_min:0}}
}
function saveInsightPrefs(patch){
 const next={...insightPrefs(),...patch};
 try{if(!next.budget_minor&&!next.weekly_goal_min)localStorage.removeItem(insightPrefKey());else localStorage.setItem(insightPrefKey(),JSON.stringify(next))}
 catch{throw Error(uiCopy('這台裝置無法保存設定（瀏覽器儲存空間不可用）','This device could not save the setting (browser storage unavailable)'))}
}
function insightDaysAgo(date){const n=dayNumber(localDate())-dayNumber(date);return n<=0?uiCopy('今天','today'):n===1?uiCopy('昨天','yesterday'):uiCopy(n+' 天前',n+' days ago')}
function insightMonthKey(date){return String(date).slice(0,7)}
function insightExpenses(){return owned('fund_transactions').filter(r=>r.kind==='expense'&&validDate(String(r.occurred_on)))}
function insightMinutes(sec){return Math.round(Number(sec||0)/60)}
function insightSessions(){return owned('walk_sessions').filter(x=>x.started_at&&Number.isFinite(Date.parse(x.started_at))).map(x=>({...x,day:localDate(new Date(x.started_at)),hour:new Date(x.started_at).getHours()}))}
function insightBar(pct,label){pct=Math.max(0,Math.min(100,pct));return '<div class="progress" role="img" aria-label="'+esc(label)+'"><span style="width:'+pct.toFixed(1)+'%"></span></div>'}

/* 1. Monthly budget (device preference) + panel on the fund tab. */
function insightBudgetLine(){
 const b=insightPrefs().budget_minor;if(!b)return '';
 const month=insightMonthKey(localDate()),used=insightExpenses().filter(r=>insightMonthKey(r.occurred_on)===month).reduce((s,r)=>s+Number(r.amount_minor||0),0),pct=used/b*100;
 const text=used>b?uiCopy('本月支出已超過預算 '+formatMoney(used-b),'This month is '+formatMoney(used-b)+' over budget'):uiCopy('本月已用 '+pct.toFixed(0)+'%，還剩 '+formatMoney(b-used),pct.toFixed(0)+'% used this month, '+formatMoney(b-used)+' left');
 return '<div data-insight-budget'+(used>b?' data-over="1"':'')+'><div class="stat"><small>'+esc(uiCopy('本月預算 ','Monthly budget ')+formatMoney(b))+'</small><small>'+esc(formatMoney(used))+'</small></div>'+insightBar(pct,text)+'<p class="caption"'+(used>b?' role="status"':'')+'>'+(used>b?'⚠️ ':'')+esc(text)+'</p></div>';
}
function insightFundPanel(){
 const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
 return '<div class="panel insight-panel" data-insight-panel="fund"><h3 class="insight-title">📊 '+esc(uiCopy('花費洞察','Spending insights'))+'</h3>'+insightBudgetLine()+
  '<div class="insight-actions"><button type="button" class="button outline" data-action="insightFundYear">'+esc(uiCopy('年度花費','Yearly spending'))+'</button><button type="button" class="button outline" data-action="insightFundTop">'+esc(uiCopy('最大筆支出','Largest expenses'))+'</button><button type="button" class="button outline" data-action="insightBudget">'+esc(insightPrefs().budget_minor?uiCopy('調整月預算','Edit budget'):uiCopy('設定月預算','Set budget'))+'</button>'+
  (last?'<button type="button" class="button outline" data-action="insightRepeatExpense">'+esc(uiCopy('再記一筆同上次','Repeat last expense'))+'</button>':'')+'</div></div>';
}
function insightBudgetSheet(){
 const b=insightPrefs().budget_minor;
 return modal(uiCopy('每月支出預算','Monthly budget'),'<form data-form="insightBudget"><p class="caption">'+esc(uiCopy('只用來顯示本月已用多少，不會阻擋記帳。設定只存在這台裝置、這隻毛孩；填 0 可取消。','Only shows how much of this month is used; it never blocks entries. Saved on this device for this pet only; enter 0 to remove it.'))+'</p>'+
  field(uiCopy('每月預算 NT$','Monthly budget NT$'),'budget','number','min="0" max="9999999" step="1" inputmode="numeric" enterkeyhint="done" data-native-keypad="1" required value="'+(b?Math.round(b/100):'')+'"')+
  '<button class="button wide" type="submit">'+esc(uiCopy('儲存預算','Save budget'))+'</button></form>');
}
/* 2. Yearly spending: per-month bars, total, monthly average and category split. */
function insightFundYear(year){
 const thisYear=Number(localDate().slice(0,4));year=Number(year)||thisYear;if(year<1990||year>thisYear)year=thisYear;
 const rows=insightExpenses().filter(r=>String(r.occurred_on).startsWith(year+'-')),deposits=owned('fund_transactions').filter(r=>r.kind==='deposit'&&String(r.occurred_on).startsWith(year+'-')).reduce((s,r)=>s+Number(r.amount_minor||0),0);
 const months=Array.from({length:12},(_,i)=>rows.filter(r=>Number(r.occurred_on.slice(5,7))===i+1).reduce((s,r)=>s+Number(r.amount_minor||0),0));
 const total=months.reduce((a,b)=>a+b,0),elapsed=year===thisYear?Number(localDate().slice(5,7)):12,max=Math.max(...months,1);
 const cats={};for(const r of rows){const c=fundParts(r).cat||uiCopy('未分類','Uncategorised');cats[c]=(cats[c]||0)+Number(r.amount_minor||0)}
 const catRows=Object.entries(cats).sort((a,b)=>b[1]-a[1]);
 const years=[...new Set(owned('fund_transactions').map(r=>Number(String(r.occurred_on).slice(0,4))).filter(y=>y>=1990&&y<=thisYear))];
 const nav='<div class="two-buttons">'+(years.some(y=>y<year)?'<button type="button" class="button outline" data-action="insightFundYear" data-id="'+(year-1)+'">← '+(year-1)+'</button>':'<span></span>')+(year<thisYear?'<button type="button" class="button outline" data-action="insightFundYear" data-id="'+(year+1)+'">'+(year+1)+' →</button>':'<span></span>')+'</div>';
 return modal(uiCopy(year+' 年花費',year+' spending'),'<div data-insight-year="'+year+'">'+
  '<div class="grid2"><div class="panel"><span class="desc">'+esc(uiCopy('全年支出','Total spent'))+'</span><strong data-insight-total>'+esc(formatMoney(total))+'</strong></div><div class="panel"><span class="desc">'+esc(uiCopy('每月平均（'+elapsed+' 個月）','Monthly average ('+elapsed+' months)'))+'</span><strong>'+esc(formatMoney(Math.round(total/elapsed)))+'</strong></div></div>'+
  '<p class="caption">'+esc(uiCopy('同年存入 '+formatMoney(deposits)+'；共 '+rows.length+' 筆支出。','Deposited '+formatMoney(deposits)+' this year; '+rows.length+' expenses.'))+'</p>'+
  (total?'<ol class="insight-bars">'+months.map((m,i)=>'<li><span class="insight-bar-label">'+esc(uiCopy((i+1)+' 月','M'+(i+1)))+'</span>'+insightBar(m/max*100,uiCopy((i+1)+' 月 ','Month '+(i+1)+' ')+formatMoney(m))+'<span class="insight-bar-value">'+esc(formatMoney(m))+'</span></li>').join('')+'</ol>'+
   '<h4>'+esc(uiCopy('依分類','By category'))+'</h4>'+catRows.map(([c,v])=>row(fundCatEmoji(c),c,(v/total*100).toFixed(0)+'%',esc(formatMoney(v)))).join(''):empty(esc(uiCopy('這一年還沒有支出紀錄','No expenses recorded this year'))))+
  nav+'<p class="smallprint">'+esc(uiCopy('只計算目前毛孩的支出；群組共同支出以這隻的分攤金額計。','Counts this pet only; shared group expenses use this pet\'s share.'))+'</p></div>');
}
/* 3. Largest expenses this year (tap to edit). */
function insightFundTop(){
 const year=localDate().slice(0,4),rows=insightExpenses().filter(r=>r.occurred_on.startsWith(year+'-')).sort((a,b)=>Number(b.amount_minor)-Number(a.amount_minor)||String(b.occurred_on).localeCompare(String(a.occurred_on))).slice(0,5);
 return modal(uiCopy('今年最大筆支出','Largest expenses this year'),'<div data-insight-top>'+(rows.length?rows.map((r,i)=>row(['🥇','🥈','🥉','4️⃣','5️⃣'][i],fundText(r),r.occurred_on,'<span class="fund-amount expense">−'+esc(formatMoney(r.amount_minor))+'</span>'+editButton('editFund',r.id))).join(''):empty(esc(uiCopy('今年還沒有支出紀錄','No expenses this year'))))+'</div>');
}
/* 4. Repeat the last expense: opens the normal expense sheet with amount/category/note filled in, date today. */
async function insightRepeatExpense(){
 const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
 if(!last)throw Error(uiCopy('還沒有可參考的支出','No earlier expense to copy'));
 await insightBaseAction('fundExpense');insightFillExpense(last);
}
function insightFillExpense(last){
 const form=document.querySelector('.modal form[data-form=fund]');if(!form)return;
 const f=fundParts(last),amount=Number(last.amount_minor)/100;
 if(Number.isInteger(amount))form.elements.amount.value=String(amount);
 const radio=[...form.querySelectorAll('input[name=category]')].find(x=>x.value===f.cat);if(radio)radio.checked=true;
 if(f.note)form.elements.note.value=f.note.slice(0,250);
 form.querySelector('[data-insight-repeat-note]')?.remove();
 const note=document.createElement('p');note.className='caption';note.dataset.insightRepeatNote='';note.textContent=uiCopy('已帶入上一筆（'+last.occurred_on+'），日期為今天，請確認後保存。','Filled from the last expense ('+last.occurred_on+'); the date is today. Check, then save.');form.prepend(note);
 form.elements.amount.dispatchEvent(new Event('input',{bubbles:true}));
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
  (last.length?'<ul class="insight-since">'+last.map(([k,e,l,d])=>'<li data-since="'+k+'">'+e+' '+esc(l)+'：<strong>'+esc(insightDaysAgo(d))+'</strong> <small>'+esc(d)+'</small></li>').join('')+'</ul>':'<p class="caption">'+esc(uiCopy('新增健康紀錄後，這裡會顯示距離上次就醫、疫苗、檢查與量體重的天數。','After you add health records, days since the last visit, vaccine, test and weigh-in appear here.'))+'</p>')+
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
function insightWeight(){
 const s=insightWeightSeries();
 if(!s.length)return modal(uiCopy('體重變化','Weight change'),empty(esc(uiCopy('還沒有體重紀錄','No weight records yet'))));
 const [lastDay,lastW]=s.at(-1);
 const rows=[[30,'30 天','30 days'],[90,'90 天','90 days'],[365,'一年','1 year']].map(([n,zh,en])=>{
  const cutoff=addDays(lastDay,-n),past=s.filter(([d])=>d<=cutoff).at(-1);
  if(!past)return '<li data-weight-span="'+n+'">'+esc(uiCopy(zh+'前：沒有足夠早的紀錄',en+' ago: no record that early'))+'</li>';
  const diff=Math.round((lastW-past[1])*100)/100,pct=past[1]?diff/past[1]*100:0,sign=diff>0?'+':diff<0?'−':'±';
  return '<li data-weight-span="'+n+'">'+esc(uiCopy('與 '+zh+'前（'+past[0]+'，'+past[1]+' kg）相比：','Versus '+en+' ago ('+past[0]+', '+past[1]+' kg): '))+'<strong>'+sign+Math.abs(diff).toFixed(2)+' kg（'+sign+Math.abs(pct).toFixed(1)+'%）</strong></li>';
 }).join('');
 return modal(uiCopy('體重變化','Weight change'),'<div data-insight-weight><p>'+esc(uiCopy('最新：'+lastW+' kg（'+lastDay+'）','Latest: '+lastW+' kg ('+lastDay+')'))+'</p><ul class="insight-since">'+rows+'</ul><p class="smallprint">'+esc(uiCopy('只是把你記錄的數字相減，不代表健康判斷；體重變化有疑問請詢問獸醫。','This only subtracts the numbers you recorded and is not a health judgement; ask your vet about any concern.'))+'</p></div>');
}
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
 return modal(uiCopy('近 4 週活動','Last 4 weeks'),'<ol class="insight-bars" data-insight-weeks>'+weeks.map((w,i)=>'<li><span class="insight-bar-label">'+esc(i?uiCopy(i+' 週前',i+'w ago'):uiCopy('最近 7 天','Last 7 days'))+'<small>'+esc(w.start.slice(5)+'–'+w.end.slice(5))+'</small></span>'+insightBar(w.min/max*100,w.min+' '+uiCopy('分','min'))+'<span class="insight-bar-value">'+esc(uiCopy(w.min+' 分・'+w.count+' 次',w.min+' min · '+w.count))+(goal&&w.min>=goal?' ✅':'')+'</span></li>').join('')+'</ol>'+(goal?'<p class="caption">'+esc(uiCopy('✅ 代表達成每週 '+goal+' 分目標','✅ means the '+goal+'-minute weekly goal was met'))+'</p>':''));
}
function insightActivityHours(){
 const from=addDays(localDate(),-89),ss=insightSessions().filter(x=>x.day>=from),slots=[['🌅','清晨 5–9 點','Early 5–9',h=>h>=5&&h<9],['☀️','白天 9–17 點','Daytime 9–17',h=>h>=9&&h<17],['🌇','傍晚 17–21 點','Evening 17–21',h=>h>=17&&h<21],['🌙','夜間 21–5 點','Night 21–5',h=>h>=21||h<5]];
 const counts=slots.map(s=>ss.filter(x=>s[3](x.hour)).length),max=Math.max(...counts,1);
 return modal(uiCopy('活動時段（近 90 天）','Time of day (last 90 days)'),ss.length?'<ol class="insight-bars" data-insight-hours>'+slots.map((s,i)=>'<li><span class="insight-bar-label">'+s[0]+' '+esc(uiCopy(s[1],s[2]))+'</span>'+insightBar(counts[i]/max*100,counts[i]+'')+'<span class="insight-bar-value">'+esc(uiCopy(counts[i]+' 次',counts[i]+' times'))+'</span></li>').join('')+'</ol><p class="caption">'+esc(uiCopy('依開始時間計算，共 '+ss.length+' 次。','By start time; '+ss.length+' sessions.'))+'</p>':empty(esc(uiCopy('近 90 天還沒有活動紀錄','No activity in the last 90 days'))));
}

/* 13. Record overview for the current pet (home tab). */
function insightOverview(){
 const p=currentPet();if(!p)throw Error(uiCopy('請先建立毛孩檔案','Create a pet profile first'));
 const tables=[['health_records','🩺','健康紀錄','Health records'],['medications','💊','用藥','Medications'],['diary_entries','📔','日記','Diary entries'],['fund_transactions','💰','基金收支','Fund entries'],['walk_sessions','🌳','活動','Activities']];
 const counts=tables.map(([t,e,zh,en])=>[e,uiCopy(zh,en),Array.isArray(meta.state[t])?meta.state[t].filter(r=>r.pet_id===p.id).length:0]);
 const dates=[...owned('health_records').map(r=>r.occurred_on),...(meta.state.diary_entries||[]).filter(r=>r.pet_id===p.id).map(r=>r.occurred_on),...owned('fund_transactions').map(r=>r.occurred_on),...insightSessions().map(x=>x.day)].map(String).filter(validDate).sort();
 const together=p.joined_on&&validDate(p.joined_on)?dayNumber(isMemorialPet(p)?p.profile_details.stopped_on:localDate())-dayNumber(p.joined_on)+1:0;
 return modal(uiCopy(p.name+' 的紀錄總覽',p.name+' — record overview'),'<div data-insight-overview>'+counts.map(([e,l,n])=>row(e,l,uiCopy(n+' 筆',n+' entries'))).join('')+
  '<p class="caption">'+esc(dates.length?uiCopy('第一筆紀錄 '+dates[0]+'，最近一筆 '+dates.at(-1)+'。','First record '+dates[0]+', latest '+dates.at(-1)+'.'):uiCopy('還沒有任何紀錄。','No records yet.'))+(together>0?' '+esc(uiCopy('一起生活第 '+together+' 天。','Day '+together+' together.')):'')+'</p></div>');
}
function insightHomeButton(){return '<button type="button" class="button outline wide" data-action="insightOverview" data-insight-panel="home">📋 '+esc(uiCopy('紀錄總覽','Record overview'))+'</button>'}

/* 14–16. Field shortcuts inside sheets: today/yesterday chips, amount chips, live character counts. */
/* In-form shortcuts are role=button spans, not <button>: forms keep exactly their own buttons (submit
   detection, draft checks and existing "form X button" selectors stay unchanged). Enter/Space activate them. */
function insightChip(text,label,key,value){const b=document.createElement('span');b.className='mini-button insight-chip';b.setAttribute('role','button');b.tabIndex=0;b.dataset[key]=value;b.textContent=text;if(label)b.setAttribute('aria-label',label);return b}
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
 const amount=sheet.querySelector('form[data-form=fund] input[name=amount],form[data-form=fundEdit] input[name=amount]');
 if(amount&&!amount.nextElementSibling?.matches?.('[data-insight-amounts]')){
  const box=document.createElement('div');box.className='insight-chips';box.dataset.insightAmounts='';
  for(const n of [100,500,1000])box.append(insightChip('+'+n,uiCopy('金額加 '+n+' 元','Add NT$'+n),'insightAmount',String(n)));
  box.append(insightChip(uiCopy('清除','Clear'),uiCopy('清除金額','Clear amount'),'insightAmount','0'));
  amount.after(box);
 }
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
 if(expense&&insightExpenses().length&&!sheet.querySelector('[data-insight-fill-last]')){const b=insightChip(uiCopy('↺ 帶入上一筆支出','↺ Fill from last expense'),'','insightFillLast','');b.className='mini-link insight-fill-last';expense.form.prepend(b)}
}
function insightCount(area){const out=area.nextElementSibling;if(!out?.matches?.('[data-insight-count]'))return;const max=Number(area.getAttribute('maxlength')),n=area.value.length;out.textContent=n+' / '+max;out.classList.toggle('near',n>=max*0.9)}
document.addEventListener('input',event=>{const t=event.target;if(t?.matches?.('textarea[maxlength]'))insightCount(t)});
document.addEventListener('click',event=>{
 const t=event.target?.closest?.('[data-insight-date],[data-insight-amount],[data-insight-goal-preset],[data-insight-fill-last]');if(!t)return;
 if(t.dataset.insightFillLast!==undefined){const last=insightExpenses().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];if(last)insightFillExpense(last);return}
 const form=t.closest('form');if(!form)return;let input;
 if(t.dataset.insightDate!==undefined){input=t.parentElement.previousElementSibling;if(!input?.matches('input[type=date]'))return;input.value=addDays(localDate(),Number(t.dataset.insightDate))}
 else if(t.dataset.insightAmount!==undefined){input=form.elements.amount;if(!input)return;const n=Number(t.dataset.insightAmount),cur=Number(input.value)||0;input.value=n?String(Math.min(999999999,Math.floor(cur)+n)):''}
 else{input=form.elements.weekly_goal;if(!input)return;input.value=t.dataset.insightGoalPreset}
 input.dispatchEvent(new Event('input',{bubbles:true}));input.dispatchEvent(new Event('change',{bubbles:true}));input.setCustomValidity?.('');
});
function insightStyles(){
 if(document.getElementById('insight-styles'))return;const s=document.createElement('style');s.id='insight-styles';
 s.textContent='.insight-panel{margin-top:12px}.insight-title{margin:0 0 8px;font-size:1rem}.insight-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.insight-actions .button{flex:1 1 140px;min-height:44px}'+
  '.insight-since{list-style:none;padding:0;margin:0;display:grid;gap:6px}.insight-since small{opacity:.7}.insight-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}.insight-chip{display:inline-flex;align-items:center;justify-content:center;min-height:36px;min-width:44px;cursor:pointer;user-select:none}.insight-chip:focus-visible{outline:3px solid #416b54;outline-offset:2px}.insight-fill-last{min-height:32px;margin-bottom:6px}'+
  '.insight-count{display:block;text-align:right;font-size:.8rem;opacity:.7;margin-top:2px}.insight-count.near{opacity:1;font-weight:700;color:#9a503f}'+
  '.insight-bars{list-style:none;padding:0;margin:8px 0;display:grid;gap:8px}.insight-bars li{display:grid;grid-template-columns:minmax(4.5em,auto) 1fr auto;gap:8px;align-items:center}.insight-bars .progress{margin:0}.insight-bar-label small{display:block;opacity:.65;font-size:.75rem}.insight-bar-value{font-variant-numeric:tabular-nums;font-size:.85rem;white-space:nowrap}'+
  '[data-insight-budget][data-over] .progress span{background:#b4412f}.insight-kinds{flex-wrap:wrap}';
 document.head.append(s);
}
/* Hooks: decorate after each render and after each sheet opens; route the new actions and forms. */
function insightDecorate(){
 const screen=$('screen'),p=currentPet();if(!screen||!p)return;
 const head=screen.querySelector('.heading');if(!head||screen.querySelector('[data-insight-panel]'))return;
 const html=meta.tab==='fund'?insightFundPanel():meta.tab==='health'?insightHealthPanel():meta.tab==='walk'?insightWalkPanel():meta.tab==='home'?insightHomeButton():'';
 if(html)head.insertAdjacentHTML('afterend',html);
}
const insightBaseRender=render,insightBaseAction=handleAction,insightBaseSubmit=handleSubmit;
const INSIGHT_ACTIONS={insightFundYear:insightFundYear,insightFundTop:insightFundTop,insightBudget:insightBudgetSheet,insightRepeatExpense:insightRepeatExpense,insightHealthKind:insightHealthKind,insightWeight:insightWeight,insightHealthCopy:insightHealthCopy,insightGoal:insightGoalSheet,insightActivityWeeks:insightActivityWeeks,insightActivityHours:insightActivityHours,insightOverview:insightOverview};
/* An insight decoration failure must never break the page; rethrow outside so it still shows in dev tools/tests (no console call: see tests/audit_frontend_privacy.cjs). */
function insightReport(e){setTimeout(()=>{throw e},0)}
render=function(...args){const r=insightBaseRender.apply(this,args);try{insightStyles();insightDecorate()}catch(e){insightReport(e)}return r};
handleAction=async function(action,id,...rest){
 if(Object.hasOwn(INSIGHT_ACTIONS,action)){const r=await INSIGHT_ACTIONS[action](id);insightEnhanceSheet(document.querySelector('.modal'));return r}
 const r=await insightBaseAction(action,id,...rest);try{insightEnhanceSheet(document.querySelector('.modal'))}catch(e){insightReport(e)}return r;
};
handleSubmit=async function(form,submitter){
 const type=form.dataset.form;
 if(type==='insightBudget'){const v=String(form.elements.budget.value).trim();if(!/^\d{1,7}$/.test(v))throw Error(uiCopy('預算請填 0 到 9,999,999 的整數','Enter a whole number from 0 to 9,999,999'));saveInsightPrefs({budget_minor:Number(v)*100});close();render();toast(Number(v)?uiCopy('已設定每月預算 '+formatMoney(Number(v)*100),'Monthly budget set to '+formatMoney(Number(v)*100)):uiCopy('已取消每月預算','Monthly budget removed'),'success');return}
 if(type==='insightGoal'){const v=String(form.elements.weekly_goal.value).trim();if(!/^\d{1,4}$/.test(v)||Number(v)>5000)throw Error(uiCopy('目標請填 0 到 5000 分鐘的整數','Enter a whole number of minutes from 0 to 5000'));saveInsightPrefs({weekly_goal_min:Number(v)});close();render();toast(Number(v)?uiCopy('已設定每週目標 '+v+' 分','Weekly goal set to '+v+' min'):uiCopy('已取消每週目標','Weekly goal removed'),'success');return}
 return insightBaseSubmit(form,submitter);
};
/* Keep the block's completion value non-callable: some test harnesses evaluate app.js as one expression. */
void 0;
