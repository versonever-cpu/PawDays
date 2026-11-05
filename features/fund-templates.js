/* PawDays recurring fund templates (PD-15-07).
   A template never enters the balance. The owner confirms each posted expense.
   Launch currency is TWD only. Pet groups are not a sharing roster. */
(function(global){
 'use strict';
 const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const UNITS={week:'週',month:'月',year:'年'};

 function emptyBook(){return {version:1,items:[]}}
 function newId(){
  const raw=global.crypto?.randomUUID?.()||('x'+Date.now()+Math.random().toString(16).slice(2));
  return 't_'+String(raw).replace(/[^A-Za-z0-9]/g,'').slice(0,32);
 }
 function validDate(value){
  const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value||''));
  if(!match)return false;
  const year=Number(match[1]),month=Number(match[2]),day=Number(match[3]);
  const date=new Date(Date.UTC(year,month-1,day));
  return date.getUTCFullYear()===year&&date.getUTCMonth()===month-1&&date.getUTCDate()===day;
 }
 function addPeriod(date, unit, every){
  if(!validDate(date)||!Object.hasOwn(UNITS,unit))throw Error('週期或日期不正確');
  const count=Number(every);
  if(!Number.isInteger(count)||count<0||count>360)throw Error('週期不正確');
  const [year,month,day]=date.split('-').map(Number);
  if(count===0)return date;
  if(unit==='week')return new Date(Date.UTC(year,month-1,day+7*count)).toISOString().slice(0,10);
  const months=(unit==='year'?count*12:count),total=month-1+months;
  const nextYear=year+Math.floor(total/12),nextMonth=((total%12)+12)%12;
  const dim=new Date(Date.UTC(nextYear,nextMonth+1,0)).getUTCDate();
  return nextYear+'-'+String(nextMonth+1).padStart(2,'0')+'-'+String(Math.min(day,dim)).padStart(2,'0');
 }
 function validTitle(value){return typeof value==='string'&&value.length>=1&&value.length<=20&&!/[;⟦⟧<>\n\r]/.test(value)}
 function validLabel(value){return typeof value==='string'&&value.length>=1&&value.length<=12&&!/[;⟦⟧<>\n\r]/.test(value)}
 function twdAmount(text){
  const source=String(text??'').trim();
  if(!/^\d{1,9}(?:\.\d{1,2})?$/.test(source))throw Error('請填寫新台幣金額');
  const [whole,fraction='']=source.split('.');
  const minor=Number(whole)*100+Number((fraction+'00').slice(0,2));
  if(!Number.isSafeInteger(minor)||minor<1||minor>99999999999)throw Error('請填寫新台幣金額');
  return source;
 }
 function cleanItem(item){
  if(!item||typeof item.id!=='string'||!/^t_[A-Za-z0-9]{8,40}$/.test(item.id))return null;
  if(!validTitle(item.title)||!Object.hasOwn(UNITS,item.unit)||!Number.isInteger(item.every)||item.every<1||item.every>12)return null;
  if(!validLabel(item.category)||!validDate(item.anchor_on)||!validDate(item.next_on))return null;
  if(item.group!==''&&item.group!=='home')return null;
  if(item.pet_id!=null&&typeof item.pet_id!=='string')return null;
  try{twdAmount(item.amount)}catch{return null}
  const step=Number(item.step);
  if(!Number.isInteger(step)||step<0||step>360)return null;
  return {id:item.id,title:item.title,unit:item.unit,every:item.every,amount:String(item.amount).trim(),category:item.category,pet_id:item.pet_id||'',group:item.group,note:String(item.note||'').slice(0,120),paused:item.paused===true,anchor_on:item.anchor_on,step,next_on:item.next_on,last_posted_on:validDate(item.last_posted_on)?item.last_posted_on:''};
 }
 function read(raw){
  try{
   const data=JSON.parse(raw||'null');
   if(!data||data.version!==1||!Array.isArray(data.items))return emptyBook();
   return {version:1,items:data.items.map(cleanItem).filter(Boolean).slice(0,30)};
  }catch{return emptyBook()}
 }
 function schedule(anchor, unit, every, step){return step?addPeriod(anchor,unit,every*step):anchor}
 function readEditor(form, ctx){
  const title=String(form.elements.name?.value||'').trim();
  const unit=String(form.elements.unit?.value||'');
  const every=Number(form.elements.every?.value);
  const amount=twdAmount(form.elements.amount?.value);
  const category=String(form.elements.category?.value||'').trim();
  const petId=String(form.elements.pet_id?.value||'');
  const group=String(form.elements.group?.value||'');
  const anchor=String(form.elements.anchor_on?.value||'');
  const note=String(form.elements.note?.value||'').replace(/[⟦⟧]/g,'').trim();
  const id=String(form.elements.template_id?.value||'');
  if(!validTitle(title))throw Error('請為範本取 1 到 20 個字的名稱');
  if(!Object.hasOwn(UNITS,unit)||!Number.isInteger(every)||every<1||every>12)throw Error('請選擇每幾週、月或年');
  if(!validLabel(category))throw Error('請選擇支出分類');
  if(petId&&!(ctx.pets||[]).some(pet=>pet.id===petId))throw Error('請重新選擇毛孩，或改成記帳時再用目前毛孩');
  if(group!==''&&group!=='home')throw Error('群組只能留空或標成家庭共同');
  if(!validDate(anchor))throw Error('請填寫第一次日期');
  if(note.length>120)throw Error('備註請再短一點');
  if(id&&!/^t_[A-Za-z0-9]{8,40}$/.test(id))throw Error('範本不正確');
  return {id,title,unit,every,amount,category,pet_id:petId,group,anchor_on:anchor,note,paused:Boolean(form.elements.paused?.checked)};
 }
 function upsert(raw, form, ctx){
  const book=read(raw),data=readEditor(form,ctx);
  const index=data.id?book.items.findIndex(item=>item.id===data.id):-1;
  if(data.id&&index<0)throw Error('找不到這個範本');
  const existing=index>=0?book.items[index]:null;
  const labels=global.PawDaysFundLedger?.activeLabels?.(ctx.catalog)||[];
  if(labels.length&&!labels.includes(data.category)&&data.category!==existing?.category)throw Error('請選擇目前可用的分類');
  const changed=!existing||existing.anchor_on!==data.anchor_on||existing.unit!==data.unit||existing.every!==data.every;
  const step=changed?0:(existing.step||0);
  const item={...data,id:existing?.id||newId(),step,next_on:schedule(data.anchor_on,data.unit,data.every,step),last_posted_on:existing?.last_posted_on||''};
  delete item.keepCategory;
  if(existing)book.items[index]=item;
  else{if(book.items.length>=30)throw Error('重複支出範本最多 30 個');book.items.push(item)}
  return book;
 }
 function advance(item){
  item.step+=1;
  item.next_on=schedule(item.anchor_on,item.unit,item.every,item.step);
 }
 function apply(raw, action, id){
  const book=read(raw),item=book.items.find(entry=>entry.id===id);
  if(!item)throw Error('找不到這個範本');
  if(action==='queue'){
   if(item.paused)throw Error('暫停中的範本不會產生待記');
   if(!item.next_on){item.next_on=item.anchor_on;return {store:book,message:'已產生待記 '+item.next_on+'，尚未入帳'}}
   return {store:book,message:'下次待記是 '+item.next_on+'，尚未入帳'};
  }
  if(action==='skip'){
   if(item.paused)throw Error('暫停中的範本不能跳過');
   advance(item);
   return {store:book,message:'這次不記。下次待記是 '+item.next_on+'，沒有新增支出'};
  }
  if(action==='pause'){
   item.paused=!item.paused;
   return {store:book,message:item.paused?'已暫停這個範本，不會自動入帳':'已恢復這個範本'};
  }
  throw Error('無法處理這個範本');
 }
 function markPosted(raw, id, occurred){
  const book=read(raw),item=book.items.find(entry=>entry.id===id);
  if(!item)throw Error('找不到這個範本');
  if(item.paused)throw Error('暫停中的範本不能入帳');
  if(!validDate(occurred))throw Error('入帳日期不正確');
  item.last_posted_on=occurred;
  advance(item);
  return book;
 }
 function remove(raw, id){
  const book=read(raw);
  const next=book.items.filter(item=>item.id!==id);
  if(next.length===book.items.length)throw Error('找不到這個範本');
  return {version:1,items:next};
 }
 function postValues(v){
  return {kind:'expense',amount:v.amount,category:v.category,note:v.note,occurred_on:v.occurred_on,ledger_pet:v.ledger_pet,attribution:v.attribution==='home'?'home':'pet',currency:'TWD',currency_other:'',fx_rate:'',fx_source:'',fx_asof:'',fx_round:''};
 }
 function stamp(note, id){
  if(!/^t_[A-Za-z0-9]{8,40}$/.test(id)||!/⟧$/.test(String(note||'')))throw Error('範本不正確');
  const next=String(note).replace(/⟧$/,';tpl='+id+'⟧');
  if(next.length>300)throw Error('備註太長，請縮短後再從範本記帳');
  return next;
 }
 function chips(catalog, current){
  const labels=global.PawDaysFundLedger?.activeLabels?.(catalog)||[];
  const choices=labels.slice();
  if(current&&!choices.includes(current))choices.push(current);
  if(!choices.length)throw Error('請先到管理支出分類，保留至少一個分類');
  const picked=choices.includes(current)?current:choices[0];
  return '<label class="field">支出分類</label><div class="batch-chips fund-cats">'+choices.map(label=>{
   const emoji=(global.PawDaysFundLedger.BUILTIN.find(([name])=>name===label)||[,'🏷️'])[1];
   return '<label><input type="radio" name="category" value="'+esc(label)+'"'+(label===picked?' checked':'')+' required><span>'+emoji+' '+esc(label)+'</span></label>';
  }).join('')+'</div>';
 }
 function petOptions(pets, selected, blank){
  const current=selected||'';
  return (blank?'<option value=""'+(current?'':' selected')+'>記這一筆時再用當時的毛孩</option>':'')+(pets||[]).map(pet=>'<option value="'+esc(pet.id)+'"'+(pet.id===current?' selected':'')+'>'+esc(pet.name)+'</option>').join('');
 }
 function editorHtml(options){
  const item=options.item,today=options.today;
  return '<form data-form="fundTemplate" class="fund-template-form"><input type="hidden" name="template_id" value="'+esc(item?.id||'')+'"><p class="smallprint">首發只記新台幣。存成範本不會入帳，也不算進餘額。寵物群組名冊還沒有做好，這裡不能新增照顧群組。</p>'+
   '<label class="field" for="fund-template-name">範本名稱</label><input class="input" id="fund-template-name" name="name" maxlength="20" required value="'+esc(item?.title||'')+'" placeholder="例如：每月飼料">'+
   '<div class="time-row two"><div><label class="field" for="fund-template-every">每</label><select class="input" id="fund-template-every" name="every">'+Array.from({length:12},(_,i)=>'<option value="'+(i+1)+'"'+((item?.every||1)===i+1?' selected':'')+'>'+(i+1)+'</option>').join('')+'</select></div><div><label class="field" for="fund-template-unit">週期</label><select class="input" id="fund-template-unit" name="unit">'+Object.entries(UNITS).map(([value,label])=>'<option value="'+value+'"'+((item?.unit||'month')===value?' selected':'')+'>'+label+'</option>').join('')+'</select></div></div>'+
   '<label class="field" for="fund-template-amount">金額（新台幣）</label><input class="input" id="fund-template-amount" name="amount" type="number" min="0" max="999999999" step="0.01" inputmode="decimal" required value="'+esc(item?.amount||'')+'">'+
   chips(options.catalog, item?.category)+
   '<label class="field" for="fund-template-pet">毛孩（可略過）</label><select class="input" id="fund-template-pet" name="pet_id">'+petOptions(options.pets, item?.pet_id||'', true)+'</select>'+
   '<label class="field" for="fund-template-group">群組（可略過）</label><select class="input" id="fund-template-group" name="group"><option value=""'+(item?.group==='home'?'':' selected')+'>不指定</option><option value="home"'+(item?.group==='home'?' selected':'')+'>家庭共同</option></select>'+
   '<p class="smallprint">留空就在記帳時用當時的毛孩。家庭共同仍記在所選毛孩的帳本，不會變成沒有歸屬。</p>'+
   '<label class="field" for="fund-template-note">備註（可略過）</label><input class="input" id="fund-template-note" name="note" maxlength="120" value="'+esc(item?.note||'')+'">'+
   '<label class="field" for="fund-template-anchor">第一次日期</label><input class="input" id="fund-template-anchor" name="anchor_on" type="date" required value="'+esc(item?.anchor_on||today)+'">'+
   (item?'<label class="fund-template-pause"><input type="checkbox" name="paused"'+(item.paused?' checked':'')+'> 暫停這個範本</label>':'')+
   '<button class="button wide" type="submit">'+(item?'儲存範本':'建立範本')+'</button>'+
   (item?'<button class="button outline wide" type="button" data-action="fundTemplateDelete" data-id="'+esc(item.id)+'">刪除範本</button>':'')+
   '</form>';
 }
 function postHtml(item, options){
  const today=options.today,date=item.next_on<=today?item.next_on:today;
  const petId=item.pet_id||options.pet.id;
  return '<form data-form="fundTemplatePost"><input type="hidden" name="template_id" value="'+esc(item.id)+'"><p class="smallprint">'+esc(item.title)+' · 每 '+item.every+' '+UNITS[item.unit]+' · 首發只記新台幣。按下去才會入帳。</p>'+
   (item.next_on>today?'<p class="caption">預定日 '+esc(item.next_on)+' 還沒到。這筆先用今天，確認後下次待記仍往後推一期。</p>':'<p class="caption">這次待記 '+esc(item.next_on)+'。確認後才寫進基金，範本本身仍不計入餘額。</p>')+
   '<label class="field" for="fund-post-amount">金額（新台幣）</label><input class="input" id="fund-post-amount" name="amount" type="number" min="0" max="999999999" step="0.01" inputmode="decimal" required value="'+esc(item.amount)+'">'+
   chips(options.catalog, item.category)+
   '<label class="field" for="fund-post-pet">記入哪一隻毛孩的帳本</label><select class="input" id="fund-post-pet" name="ledger_pet" required>'+petOptions(options.pets, petId, false)+'</select>'+
   '<label class="field">這筆歸屬</label><div class="batch-chips fund-attribution"><label><input type="radio" name="attribution" value="pet"'+(item.group==='home'?'':' checked')+' required><span>這隻毛孩</span></label><label><input type="radio" name="attribution" value="home"'+(item.group==='home'?' checked':'')+' required><span>家庭共同支出</span></label></div>'+
   '<label class="field" for="fund-post-note">備註（可略過）</label><input class="input" id="fund-post-note" name="note" maxlength="120" value="'+esc(item.note||'')+'">'+
   '<label class="field" for="fund-post-date">日期</label><input class="input" id="fund-post-date" name="occurred_on" type="date" required max="'+esc(today)+'" value="'+esc(date)+'">'+
   '<button class="button wide" type="submit">確認記這一筆</button></form>';
 }
 function deleteHtml(item){
  return '<form data-form="fundTemplateDelete"><input type="hidden" name="template_id" value="'+esc(item.id)+'"><p>刪除「'+esc(item.title)+'」以後不再產生待記。已經記過的支出會留下。</p><button class="button danger wide" type="submit">刪除範本</button></form>';
 }
 function money(amount){
  const [whole,fraction='']=String(amount).split('.');
  const minor=Number(whole)*100+Number((fraction+'00').slice(0,2));
  return 'NT$'+(minor/100).toLocaleString('zh-TW',{maximumFractionDigits:2});
 }
 function sectionHtml(bridge){
  let book=emptyBook();
  try{book=read(localStorage.getItem(bridge.templateKey))}catch{return '<p class="caption" data-fund-recurring>這台裝置讀不到重複支出範本。已記過的支出還在。</p>'}
  const today=bridge.today;
  const cards=book.items.map(item=>{
   const pet=item.pet_id?(bridge.pets.find(entry=>entry.id===item.pet_id)?.name||'找不到的毛孩'):'記帳時用目前毛孩';
   const due=item.paused?'已暫停':(item.next_on<=today?'待記 '+item.next_on:'下次待記 '+item.next_on);
   const actions=item.paused?'<button type="button" class="button wide" data-action="fundTemplatePause" data-id="'+esc(item.id)+'">恢復範本</button>':'<button type="button" class="button wide" data-action="fundTemplatePost" data-id="'+esc(item.id)+'">記下一筆</button><button type="button" class="button outline wide" data-action="fundTemplateQueue" data-id="'+esc(item.id)+'">產生下次待記</button><button type="button" class="button secondary wide" data-action="fundTemplateSkip" data-id="'+esc(item.id)+'">這次不記</button><button type="button" class="button outline wide" data-action="fundTemplatePause" data-id="'+esc(item.id)+'">暫停</button>';
   return '<article class="fund-template" data-fund-template="'+esc(item.id)+'"><strong>'+esc(item.title)+'</strong><small>每 '+item.every+' '+UNITS[item.unit]+' · '+esc(money(item.amount))+' · '+esc(item.category)+' · '+esc(pet)+(item.group==='home'?' · 家庭共同':'')+'</small><small data-fund-template-due>'+esc(due)+'</small><div class="fund-template-actions">'+actions+'<button type="button" class="button outline wide" data-action="fundTemplateEdit" data-id="'+esc(item.id)+'">修改範本</button></div></article>';
  }).join('');
  return '<section class="fund-templates" data-fund-templates data-fund-recurring><h3>重複支出範本</h3><p class="caption">首發只記新台幣。範本不會自動入帳，也沒有確認前不算進餘額。要入帳請按「記下一筆」。</p><p class="caption">寵物群組名冊尚未完成。毛孩與群組都可留空；群組目前只能標成家庭共同，不會建立新的照顧群組。</p>'+
   (cards||'<p class="caption">還沒有範本。</p>')+'<button type="button" class="button outline wide" data-action="fundTemplateEdit">＋ 建立重複支出範本</button></section>';
 }

 global.PawDaysFundTemplates={addPeriod,read,upsert,apply,markPosted,remove,postValues,stamp,editorHtml,postHtml,deleteHtml,sectionHtml};
})(globalThis);
