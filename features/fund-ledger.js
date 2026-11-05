/* PawDays fund ledger (PD-15). Classic script, no imports.
   Records stay in fund_transactions.note so production schema is unchanged.
   TWD is the default. Mixed currencies are never added together. */
(function(global){
 'use strict';
 const BUILTIN=[['醫療','🩺'],['飼料零食','🥣'],['用品','🧺'],['美容','✂️'],['保險','🛡️'],['寄宿保母','🏠'],['其他','🧾']];
 const SUBS={TWD:100,USD:100,EUR:100,HKD:100,CNY:100,JPY:1,KRW:1};
 const ROUND_LABEL={'half-up':'四捨五入到最小單位',floor:'無條件捨去到最小單位',ceil:'無條件進位到最小單位'};
 const PAGE_SIZE=8;
 const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

 function emptyCatalog(){return {version:1,disabled:[],custom:[]}}
 function validLabel(label){return typeof label==='string'&&label.length>=1&&label.length<=12&&!/[;⟦⟧<>\n\r]/.test(label)}
 function subunits(currency){return Object.hasOwn(SUBS,currency)?SUBS[currency]:100}
 function digitsFor(sub){return sub===1?0:sub===10?1:sub===100?2:sub===1000?3:2}
 function newId(){
  const raw=global.crypto?.randomUUID?.()||('x'+Date.now()+Math.random().toString(16).slice(2));
  return 'c_'+String(raw).replace(/[^A-Za-z0-9]/g,'').slice(0,32);
 }
 function readCatalog(raw){
  try{
   const data=JSON.parse(raw||'null');
   if(!data||data.version!==1)return emptyCatalog();
   const known=new Set(BUILTIN.map(([label])=>label));
   const disabled=Array.isArray(data.disabled)?[...new Set(data.disabled.filter(label=>known.has(label)))]:[];
   const custom=[];
   if(Array.isArray(data.custom)){
    for(const item of data.custom){
     if(!item||typeof item.id!=='string'||!/^c_[A-Za-z0-9]{8,40}$/.test(item.id)||!validLabel(item.label))continue;
     custom.push({id:item.id,label:item.label,active:item.active!==false});
    }
   }
   return {version:1,disabled,custom:custom.slice(0,20)};
  }catch{return emptyCatalog()}
 }
 function activeLabels(catalog){
  const book=catalog||emptyCatalog();
  return BUILTIN.map(([label])=>label).filter(label=>!book.disabled.includes(label)).concat(book.custom.filter(item=>item.active).map(item=>item.label));
 }
 function catalogFromForm(form){
  const data=new FormData(form);
  const enabled=new Set(data.getAll('use').map(String));
  const disabled=BUILTIN.map(([label])=>label).filter(label=>!enabled.has(label));
  const custom=[];
  for(const id of data.getAll('custom_id').map(String)){
   if(!/^c_[A-Za-z0-9]{8,40}$/.test(id))throw Error('分類資料不正確');
   const label=String(form.elements['label_'+id]?.value||'').trim();
   if(!validLabel(label))throw Error('分類名稱請用 1 到 12 個字，且不要包含分號或括號');
   custom.push({id,label,active:data.getAll('custom_on').map(String).includes(id)});
  }
  const added=String(form.elements.new_label?.value||'').trim();
  if(added){
   if(!validLabel(added))throw Error('新分類請用 1 到 12 個字，且不要包含分號或括號');
   custom.push({id:newId(),label:added,active:true});
  }
  if(custom.length>20)throw Error('自訂分類最多 20 個');
  const names=BUILTIN.map(([label])=>label).concat(custom.map(item=>item.label));
  if(new Set(names).size!==names.length)throw Error('分類名稱不可重複');
  const usable=BUILTIN.filter(([label])=>!disabled.includes(label)).length+custom.filter(item=>item.active).length;
  if(!usable)throw Error('請至少保留一個可用分類');
  return {version:1,disabled,custom};
 }
 function emojiFor(label){return (BUILTIN.find(([name])=>name===label)||[,'🏷️'])[1]}
 function usageCounts(rows){
  const counts=new Map();
  for(const row of rows||[]){
   if(row?.kind!=='expense')continue;
   const label=parseNote(row.note).category;
   if(!label)continue;
   counts.set(label,(counts.get(label)||0)+1);
  }
  return counts;
 }
 function catalogForm(catalog, rows){
  const book=catalog||emptyCatalog();
  const counts=usageCounts(rows);
  const countText=label=>{const n=counts.get(label)||0;return n?'已有 '+n+' 筆紀錄使用這個名稱':'還沒有紀錄使用這個名稱'};
  const builtins=BUILTIN.map(([label,emoji])=>'<label><input type="checkbox" name="use" value="'+esc(label)+'"'+(book.disabled.includes(label)?'':' checked')+'> '+emoji+' '+esc(label)+'<small>'+esc(countText(label))+'</small></label>').join('');
  const custom=book.custom.map(item=>'<div class="fund-custom"><input type="hidden" name="custom_id" value="'+esc(item.id)+'"><label>名稱<input class="input" name="label_'+esc(item.id)+'" maxlength="12" value="'+esc(item.label)+'"></label><label><input type="checkbox" name="custom_on" value="'+esc(item.id)+'"'+(item.active?' checked':'')+'> 新支出可選</label><small>'+esc(countText(item.label))+'</small></div>').join('');
  return '<form data-form="fundCatalog" class="fund-catalog"><p class="smallprint">停用或改名只影響之後的新支出。已經保存的紀錄仍顯示當時的分類名稱，不會被清掉或改寫。</p><fieldset><legend>常用分類</legend>'+builtins+'</fieldset>'+(custom?'<fieldset><legend>自訂分類</legend>'+custom+'</fieldset>':'')+'<label class="field" for="fund-new-category">新增自訂分類（可略過）</label><input class="input" id="fund-new-category" name="new_label" maxlength="12" placeholder="例如：交通"><button class="button wide" type="submit">儲存分類</button></form>';
 }

 function fxValid(fx){
  return !!fx&&/^(?:0|[1-9]\d{0,6})(?:\.\d{1,6})?$/.test(fx.rate)&&Number(fx.rate)>0&&typeof fx.source==='string'&&fx.source.length>=1&&fx.source.length<=30&&!/[;⟦⟧\n\r]/.test(fx.source)&&/^\d{4}-\d{2}-\d{2}$/.test(fx.asof)&&Object.hasOwn(ROUND_LABEL,fx.rounding);
 }
 function parseMachine(line){
  if(!/^⟦v1;.*⟧$/.test(line))return null;
  const fields={};
  for(const part of line.slice(1,-1).split(';').slice(1)){
   const eq=part.indexOf('=');
   if(eq<1)return null;
   fields[part.slice(0,eq)]=part.slice(eq+1);
  }
  if(!/^[A-Z]{3}$/.test(fields.ccy||'')||(fields.attr!=='pet'&&fields.attr!=='home'))return null;
  if(!/^(1|10|100|1000)$/.test(fields.sub||''))return null;
  let fx=null;
  if(fields.rate||fields.src||fields.asof||fields.round){
   fx={rate:fields.rate||'',source:fields.src||'',asof:fields.asof||'',rounding:fields.round||''};
   if(!fxValid(fx))return null;
  }
  return {currency:fields.ccy,attribution:fields.attr,sub:Number(fields.sub),fx};
 }
 function parseNote(raw){
  const lines=String(raw??'').split('\n');
  let category='',machine=null;
  const body=[];
  lines.forEach((line,index)=>{
   if(index===0&&line.startsWith('分類：')){
    const label=line.slice(3).trim();
    if(validLabel(label)){category=label;return}
   }
   const parsed=parseMachine(line);
   if(parsed){machine=parsed;return}
   body.push(line);
  });
  const currency=machine?.currency||'TWD';
  return {category,note:body.join('\n').trim(),currency,attribution:machine?.attribution||'pet',sub:machine?.sub||(currency==='TWD'?100:subunits(currency)),fx:machine?.fx||null,legacy:!machine};
 }
 function encodeMachine(meta){
  const parts=['v1','ccy='+meta.currency,'attr='+meta.attribution,'sub='+meta.sub];
  if(meta.fx)parts.push('rate='+meta.fx.rate,'src='+meta.fx.source,'asof='+meta.fx.asof,'round='+meta.fx.rounding);
  return '⟦'+parts.join(';')+'⟧';
 }
 function chosenCurrency(v){
  const other=String(v.currency_other||'').trim().toUpperCase();
  if(other){
   if(!/^[A-Z]{3}$/.test(other))throw Error('幣別請填三碼英文，例如 USD');
   return other;
  }
  const selected=String(v.currency||'TWD').toUpperCase();
  if(selected==='OTHER')throw Error('請填寫三碼幣別，或改選新台幣');
  if(!/^[A-Z]{3}$/.test(selected))throw Error('幣別不正確');
  return selected;
 }
 function chosenFx(v, today){
  const rate=String(v.fx_rate||'').trim(),source=String(v.fx_source||'').trim(),asof=String(v.fx_asof||'').trim(),rounding=String(v.fx_round||'').trim();
  if(!rate&&!source&&!asof&&!rounding)return null;
  const fx={rate,source,asof,rounding};
  if(!fxValid(fx)||asof>today)throw Error('若要記錄換算，請填完整匯率、來源、日期與取整規則；日期不可晚於今天。此換算不會併入餘額');
  return fx;
 }
 function majorToMinor(text, sub){
  const source=String(text??'').trim();
  if(!/^\d{1,9}(?:\.\d{1,2})?$/.test(source))throw Error('請填寫正確金額');
  const digits=digitsFor(sub);
  if(!digits&&source.includes('.'))throw Error('這個幣別以整數記入');
  const [whole,fraction='']=source.split('.');
  if(fraction.length>digits)throw Error('小數位數超過這個幣別');
  const padded=(fraction+'0'.repeat(digits)).slice(0,digits);
  const minor=Number(whole)*sub+Number(padded||0);
  if(!Number.isSafeInteger(minor)||minor<1||minor>99999999999)throw Error('請填寫正確金額');
  return minor;
 }
 function minorToInput(minor, sub){
  const abs=Math.abs(Number(minor)),digits=digitsFor(sub),whole=Math.floor(abs/sub),fraction=abs%sub;
  if(!fraction)return String(whole);
  return whole+'.'+String(fraction).padStart(digits,'0').replace(/0+$/,'');
 }
 function buildRecord(v, ctx){
  const pets=ctx?.pets||[],pet=pets.find(item=>item.id===v.ledger_pet);
  if(!pet)throw Error('請明確選擇要記入的毛孩');
  const attribution=v.attribution==='home'?'home':v.attribution==='pet'?'pet':'';
  if(!attribution)throw Error('請選擇記在這隻毛孩，或明確標成家庭共同');
  const kind=v.kind==='deposit'||v.kind==='expense'?v.kind:'';
  if(!kind)throw Error('基金紀錄類型不正確');
  const occurred=String(v.occurred_on||'');
  if(!/^\d{4}-\d{2}-\d{2}$/.test(occurred)||occurred>ctx.today)throw Error('基金紀錄日期不正確');
  const currency=chosenCurrency(v);
  const sub=subunits(currency);
  const fx=chosenFx(v, ctx.today);
  let user=String(v.note||'').replace(/[⟦⟧]/g,'').trim();
  let text;
  if(kind==='expense'){
   const category=String(v.category||'').trim();
   if(!validLabel(category))throw Error('請選擇支出分類');
   text='分類：'+category+(user?'\n'+user:'');
  }else text=user||'存入';
  const note=text+'\n'+encodeMachine({currency,attribution,sub,fx});
  if(note.length>300)throw Error('備註太長，請縮短後再儲存');
  const samePet=pet.id===ctx.currentId;
  const message=attribution==='home'?'已標成家庭共同，仍記在「'+pet.name+'」的帳本':(samePet?'已保存':'已記入「'+pet.name+'」的基金');
  return {pet_id:pet.id,kind,amount_minor:majorToMinor(v.amount, sub),note,occurred_on:occurred,message};
 }
 function formatTwd(minor){
  const amount=Number(minor||0);
  return (amount<0?'-':'')+'NT$'+(Math.abs(amount)/100).toLocaleString('zh-TW',{maximumFractionDigits:2});
 }
 function formatByCurrency(currency, minor, sub){
  if(currency==='TWD'&&sub===100)return formatTwd(minor);
  const amount=Number(minor),body=(Math.abs(amount)/sub).toLocaleString('zh-TW',{maximumFractionDigits:digitsFor(sub)});
  return (amount<0?'-':'')+currency+' '+body;
 }
 function formatRecordAmount(row){
  const parsed=parseNote(row?.note);
  return formatByCurrency(parsed.currency, Number(row?.amount_minor||0), parsed.sub);
 }
 function balances(rows){
  const map=new Map();
  for(const row of rows||[]){
   const parsed=parseNote(row?.note),amount=Number(row?.amount_minor);
   if(!Number.isSafeInteger(amount)||amount<0)throw Error('金額無法精確統計，請核對紀錄');
   if(row.kind!=='deposit'&&row.kind!=='expense')throw Error('基金類型不正確');
   let group=map.get(parsed.currency);
   if(!group){group={currency:parsed.currency,sub:parsed.sub,deposit:0,expense:0,conflict:false};map.set(parsed.currency,group)}
   if(group.sub!==parsed.sub)group.conflict=true;
   const next=group[row.kind]+amount;
   if(!Number.isSafeInteger(next))throw Error('統計金額超出可精確計算範圍');
   group[row.kind]=next;
  }
  return [...map.values()].map(group=>{
   const net=group.deposit-group.expense;
   if(!group.conflict&&!Number.isSafeInteger(net))throw Error('統計金額超出可精確計算範圍');
   return {...group,net:group.conflict?null:net};
  }).sort((a,b)=>a.currency==='TWD'?-1:b.currency==='TWD'?1:a.currency.localeCompare(b.currency));
 }
 function monthKey(today){return String(today||'').slice(0,7)}
 function previousMonth(month){
  const [year,index]=month.split('-').map(Number);
  return new Date(Date.UTC(year, index-2, 1)).toISOString().slice(0,7);
 }
 function sumKind(rows, kind){
  return rows.reduce((total,row)=>{
   if(row.kind!==kind)return total;
   const amount=Number(row.amount_minor),next=total+amount;
   if(!Number.isSafeInteger(amount)||amount<0||!Number.isSafeInteger(next))throw Error('金額無法精確統計，請核對紀錄');
   return next;
  },0);
 }
 function monthPanel(rows){
  const twd=rows.filter(row=>parseNote(row.note).currency==='TWD'&&parseNote(row.note).sub===100);
  const month=monthKey(rows.today),prev=previousMonth(month);
  const expenses=twd.filter(row=>row.kind==='expense');
  const current=expenses.filter(row=>String(row.occurred_on).startsWith(month));
  const last=expenses.filter(row=>String(row.occurred_on).startsWith(prev));
  const total=sumKind(current,'expense'),lastTotal=sumKind(last,'expense');
  if(!total&&!lastTotal)return '';
  const groups=new Map();
  for(const row of current){
   const label=parseNote(row.note).category||'未分類';
   groups.set(label,(groups.get(label)||0)+Number(row.amount_minor));
  }
  const bars=[...groups.entries()].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'zh-Hant'));
  const diff=total-lastTotal;
  return '<div class="panel fund-month"><p class="caption">本月新台幣支出</p><div class="fund-month-total">'+formatTwd(total)+'</div><small class="fund-diff">'+(lastTotal?'比上月'+(diff>=0?'多 ':'少 ')+formatTwd(Math.abs(diff)):'上月沒有支出紀錄')+'</small>'+
   bars.map(([label,amount])=>'<div class="fund-bar"><span class="fund-bar-label">'+emojiFor(label)+' '+esc(label)+'</span><span class="fund-bar-track"><span style="width:'+Math.max(4,Math.round(amount/total*100))+'%"></span></span><span class="fund-bar-value">'+formatTwd(amount)+'</span></div>').join('')+
   '<p class="caption">存入不算支出。其他幣別沒有畫進這段，也沒有與新台幣相加。</p></div>';
 }
 function rowTitle(row){
  const parsed=parseNote(row.note);
  if(row.kind==='deposit')return parsed.note||'存入';
  return parsed.category?(parsed.category+(parsed.note?' · '+parsed.note:'')):(parsed.note||'支出');
 }
 function rowDetail(row, pets){
  const parsed=parseNote(row.note);
  const pet=pets.find(item=>item.id===row.pet_id);
  const who=parsed.attribution==='home'?'家庭共同（記在'+(pet?.name||'所選毛孩')+'）':'';
  const fx=parsed.fx?'已記錄換算：1 '+parsed.currency+' = '+parsed.fx.rate+' TWD（'+parsed.fx.source+'，'+parsed.fx.asof+'，'+(ROUND_LABEL[parsed.fx.rounding]||parsed.fx.rounding)+'）。此換算未併入餘額。':'';
  return [row.occurred_on,who,fx].filter(Boolean).join(' · ');
 }
 function renderPage(bridge){
  const ui=bridge.ui,pet=bridge.pet,rows=bridge.rows.slice().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.id).localeCompare(String(a.id)));
  const books=balances(rows);
  const twd=books.find(item=>item.currency==='TWD'&&!item.conflict)||{net:0};
  const foreign=books.filter(item=>item!==twd);
  const goal=Number(bridge.goal||0),net=Number(twd.net||0),pct=goal?Math.max(0,Math.min(100,net/goal*100)):0;
  const pages=Math.max(1,Math.ceil(rows.length/PAGE_SIZE));
  const page=Math.min(Math.max(1,Number(bridge.page)||1),pages);
  bridge.setPage(page);
  const slice=rows.slice((page-1)*PAGE_SIZE,page*PAGE_SIZE);
  const foreignHtml=foreign.length?'<div class="fund-foreign" data-fund-foreign><p>其他幣別與新台幣沒有相加。</p>'+foreign.map(item=>'<p data-fund-foreign-currency="'+esc(item.currency)+'">'+esc(item.conflict?item.currency+' 的小數位數不一致，沒有相加':formatByCurrency(item.currency,item.net,item.sub))+'</p>').join('')+'</div>':'';
  const pager=rows.length>PAGE_SIZE?'<div class="fund-pager" data-fund-page="'+page+'"><button type="button" class="button secondary" data-action="fundPage" data-id="prev"'+(page<=1?' disabled':'')+'>上一頁</button><button type="button" class="button secondary" data-action="fundPage" data-id="next"'+(page>=pages?' disabled':'')+'>下一頁</button></div><p class="caption">第 '+((page-1)*PAGE_SIZE+1)+'–'+Math.min(page*PAGE_SIZE,rows.length)+' 筆，共 '+rows.length+' 筆。換頁不刪除紀錄。</p>':'';
  const list=slice.map(row=>ui.row(row.kind==='deposit'?'💚':emojiFor(parseNote(row.note).category),rowTitle(row),rowDetail(row,bridge.pets),'<span class="fund-amount '+(row.kind==='deposit'?'deposit':'expense')+'">'+(row.kind==='deposit'?'+':'−')+esc(formatRecordAmount(row))+'</span>'+ui.editButton('editFund',row.id))).join('');
  rows.today=bridge.today;
  return ui.heading('寵物基金','把未來的醫療與照護費用慢慢準備起來。')+
   '<p class="caption" data-fund-role>基金分頁是記帳與醫療預備金紀錄，不保管資金，也不提供轉帳。</p>'+
   '<p class="caption" data-fund-pet>記帳預設記入目前毛孩：'+esc(pet.name)+'。家庭共同支出要另外明確選擇，不會變成沒有歸屬。</p>'+
   (global.PawDaysFundTemplates&&bridge.templateKey?global.PawDaysFundTemplates.sectionHtml(bridge):'<p class="caption" data-fund-recurring>重複支出範本尚未定案，現在不會自動產生週期支出。</p>')+
   '<div class="panel"><p class="caption">目前新台幣記帳餘額</p><div class="figure">'+formatTwd(net)+'</div>'+foreignHtml+'<div class="stat" style="margin-top:11px"><small>儲蓄目標 '+formatTwd(goal)+'</small><small>'+pct.toFixed(0)+'%</small></div><div class="progress"><span style="width:'+pct+'%"></span></div><p class="caption">目標只對照新台幣帳面。</p><button class="button secondary wide" data-action="fundGoal">調整儲蓄目標</button></div>'+
   '<div class="two-buttons fund-actions" style="margin-top:12px"><button class="button" type="button" data-action="fundDeposit">＋ 存入基金</button><button class="button outline" type="button" data-action="fundExpense">－ 記錄支出</button></div>'+
   '<div class="fund-actions"><button type="button" class="button outline wide" data-action="fundPeriod">查看期間收支摘要</button><button type="button" class="button outline wide" data-action="fundCategories">管理支出分類</button></div>'+
   monthPanel(rows)+ui.section('基金流水帳')+pager+(list||ui.empty('尚無收支紀錄'))+
   '<p class="caption">這裡只記錄存入與支出，不連結銀行，也不會代你保管或移動資金。</p>';
 }
 function currencyOptions(selected){
  const known=[['TWD','新台幣 TWD'],['USD','美元 USD'],['JPY','日圓 JPY'],['EUR','歐元 EUR']];
  const other=!known.some(([code])=>code===selected);
  return known.map(([code,label])=>'<option value="'+code+'"'+(code===selected?' selected':'')+'>'+label+'</option>').join('')+'<option value="OTHER"'+(other?' selected':'')+'>其他幣別（三碼英文）</option>';
 }
 function categoryChips(labels, current){
  const choices=labels.slice();
  if(current&&!choices.includes(current))choices.push(current);
  const picked=choices.includes(current)?current:choices[0];
  return '<label class="field">支出分類</label><div class="batch-chips fund-cats">'+choices.map(label=>'<label><input type="radio" name="category" value="'+esc(label)+'"'+(label===picked?' checked':'')+' required><span>'+emojiFor(label)+' '+esc(label)+(labels.includes(label)?'':'（已停用，這筆仍保留）')+'</span></label>').join('')+'</div>';
 }
 function entryForm(options){
  const record=options.record,parsed=parseNote(record?.note),kind=record?.kind||options.kind;
  const labels=activeLabels(options.catalog);
  const choices=kind==='expense'?categoryChips(labels, parsed.category):'';
  if(kind==='expense'&&!labels.length&&!parsed.category)throw Error('請先到管理支出分類，保留至少一個分類');
  const petOptions=options.pets.map(pet=>'<option value="'+esc(pet.id)+'"'+((record?.pet_id||options.pet.id)===pet.id?' selected':'')+'>'+esc(pet.name)+(pet.id===options.pet.id?'（目前毛孩）':'')+'</option>').join('');
  const currency=parsed.currency||'TWD';
  const known=new Set(['TWD','USD','JPY','EUR']);
  return '<form data-form="'+(record?'fundEdit':'fund')+'">'+(record?'<input type="hidden" name="recordId" value="'+esc(record.id)+'">':'')+
   (record?'<label class="field" for="fund-kind">交易類型</label><select class="input" id="fund-kind" name="kind"><option value="deposit"'+(kind==='deposit'?' selected':'')+'>存入</option><option value="expense"'+(kind==='expense'?' selected':'')+'>支出</option></select>':'<input type="hidden" name="kind" value="'+esc(kind)+'">')+
   '<label class="field" for="fund-ledger-pet">記入哪一隻毛孩的帳本</label><select class="input" id="fund-ledger-pet" name="ledger_pet" required>'+petOptions+'</select>'+
   '<label class="field">這筆歸屬</label><div class="batch-chips fund-attribution"><label><input type="radio" name="attribution" value="pet"'+((parsed.attribution||'pet')==='pet'?' checked':'')+' required><span>這隻毛孩</span></label><label><input type="radio" name="attribution" value="home"'+(parsed.attribution==='home'?' checked':'')+' required><span>家庭共同支出</span></label></div>'+
   '<p class="smallprint">預設是目前毛孩。家庭共同仍記在上面所選毛孩的帳本，並標明家庭共同，不會變成沒有歸屬。</p>'+
   '<label class="field" for="fund-currency">幣別</label><select class="input" id="fund-currency" name="currency">'+currencyOptions(currency)+'</select>'+
   '<label class="field" for="fund-currency-other">其他幣別代碼（可略過）</label><input class="input" id="fund-currency-other" name="currency_other" maxlength="3" autocapitalize="characters" value="'+(known.has(currency)?'':esc(currency))+'" placeholder="例如 GBP">'+
   '<label class="field" for="fund-amount">金額</label><input class="input" id="fund-amount" name="amount" type="number" min="0" max="999999999" step="0.01" inputmode="decimal" required value="'+(record?esc(minorToInput(record.amount_minor, parsed.sub)):'')+'">'+
   '<p class="smallprint">預設新台幣。更改幣別不會自動換算，畫面上的數字會當成新幣別的金額。</p>'+
   choices+'<label class="field" for="fund-note">備註（可略過）</label><input class="input" id="fund-note" name="note" maxlength="160" value="'+esc(parsed.note||'')+'">'+
   '<details class="batch-more"><summary>記錄一筆換算（不會改餘額）</summary><label class="field" for="fund-fx-rate">匯率（1 原幣換多少新台幣）</label><input class="input" id="fund-fx-rate" name="fx_rate" inputmode="decimal" value="'+esc(parsed.fx?.rate||'')+'"><label class="field" for="fund-fx-source">匯率來源</label><input class="input" id="fund-fx-source" name="fx_source" maxlength="30" value="'+esc(parsed.fx?.source||'')+'"><label class="field" for="fund-fx-asof">匯率日期</label><input class="input" id="fund-fx-asof" name="fx_asof" type="date" max="'+esc(options.today)+'" value="'+esc(parsed.fx?.asof||'')+'"><label class="field" for="fund-fx-round">取整規則</label><select class="input" id="fund-fx-round" name="fx_round"><option value="">不記錄換算</option>'+Object.entries(ROUND_LABEL).map(([value,label])=>'<option value="'+value+'"'+(parsed.fx?.rounding===value?' selected':'')+'>'+label+'</option>').join('')+'</select><p class="smallprint">四項都留空就不會記錄。填了就必須完整。餘額仍按原幣分開，不會把換算結果加進新台幣。</p></details>'+
   '<label class="field" for="fund-date">日期</label><input class="input" id="fund-date" name="occurred_on" type="date" required value="'+esc(record?.occurred_on||options.today)+'">'+
   '<button class="button wide" type="submit">'+(record?'儲存修改':'保存基金紀錄')+'</button></form>';
 }
 function addCurrency(groups, row, bucket){
  const parsed=parseNote(row.note),amount=Number(row.amount_minor);
  if(!Number.isSafeInteger(amount)||amount<0)throw Error('金額無法精確統計，請核對紀錄');
  const key=parsed.currency+'/'+parsed.sub;
  let group=groups.get(key);
  if(!group){group={currency:parsed.currency,sub:parsed.sub,deposit:0,expense:0};groups.set(key,group)}
  const next=group[bucket]+amount;
  if(!Number.isSafeInteger(next))throw Error('統計金額超出可精確計算範圍');
  group[bucket]=next;
 }
 function renderPeriod(bridge, from, to){
  const rows=bridge.rows,inside=[],before=[];
  for(const row of rows){
   if(row.occurred_on<from)before.push(row);
   else if(row.occurred_on<=to)inside.push(row);
  }
  const fold=(list,bucket)=>[...list.reduce((map,row)=>{addCurrency(map,row,row.kind==='deposit'?'deposit':'expense');return map},new Map()).values()];
  const opening=fold(before),flow=fold(inside);
  const keys=new Map();
  for(const item of opening.concat(flow))keys.set(item.currency+'/'+item.sub,{currency:item.currency,sub:item.sub});
  const block=(key,item)=>{
   const open=opening.find(entry=>entry.currency===item.currency&&entry.sub===item.sub)||{deposit:0,expense:0};
   const moved=flow.find(entry=>entry.currency===item.currency&&entry.sub===item.sub)||{deposit:0,expense:0};
   const openNet=open.deposit-open.expense,change=moved.deposit-moved.expense,end=openNet+change;
   if(![openNet,change,end].every(Number.isSafeInteger))throw Error('統計金額超出可精確計算範圍');
   const money=amount=>formatByCurrency(item.currency,amount,item.sub);
   return '<section class="fund-period-currency" data-fund-period-currency="'+esc(item.currency)+'"><h4>'+esc(item.currency==='TWD'?'新台幣':item.currency)+'</h4><div class="fund-period-summary">'+
    [['期初帳面餘額',openNet],['期間存入（不算消費）',moved.deposit],['期間支出',moved.expense],['期間淨變動',change],['期末帳面餘額',end]].map(([label,amount])=>'<div class="entry"><div class="entry-text"><strong>'+label+'</strong></div><strong>'+esc(money(amount))+'</strong></div>').join('')+
    '</div></section>';
  };
  const ordered=[...keys.values()].sort((a,b)=>a.currency==='TWD'?-1:b.currency==='TWD'?1:a.currency.localeCompare(b.currency));
  const foreign=ordered.some(item=>item.currency!=='TWD');
  const list=inside.slice().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))).map(row=>bridge.ui.row(row.kind==='deposit'?'＋':'−',rowTitle(row),rowDetail(row,bridge.pets)+' · '+formatRecordAmount(row),bridge.ui.editButton('editFund',row.id))).join('');
  bridge.ui.modal('基金期間摘要','<p class="caption">'+esc(bridge.pet.name)+' · 記帳與醫療預備金，不保管資金，也不提供轉帳</p><form data-form="fundPeriod"><input type="hidden" name="scope" value="'+esc(bridge.scope)+'"><div class="time-row two"><div><label class="field" for="period-from">開始日期</label><input class="input" id="period-from" name="period_from" type="date" required value="'+esc(from)+'"></div><div><label class="field" for="period-to">結束日期</label><input class="input" id="period-to" name="period_to" type="date" required value="'+esc(to)+'"></div></div><button type="submit" class="button wide">更新摘要</button></form>'+
   (foreign?'<p data-fund-period-foreign>不同幣別沒有相加。有填匯率的紀錄只保留來源、日期與取整規則，不會換算後併入新台幣。</p>':'<p class="caption">目前這段都是新台幣。若以後出現其他幣別，不會直接相加。</p>')+
   ordered.map(item=>block(item.currency+'/'+item.sub,item)).join('')+bridge.ui.chart(from,to)+'<p class="smallprint">分類圖只統計新台幣支出，存入不算消費。共 '+inside.length+' 筆。</p>'+list);
 }

 global.PawDaysFundLedger={BUILTIN,PAGE_SIZE,readCatalog,activeLabels,catalogFromForm,catalogForm,parseNote,buildRecord,balances,formatRecordAmount,entryForm,renderPage,renderPeriod};
})(globalThis);
