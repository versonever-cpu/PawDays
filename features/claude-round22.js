/* Claude round 22 (2026-11-17): 🧾 pet-insurance claim tracker on the Fund page, see docs/CLAUDE_ROUND_20261117F.md.
   PD30 candidate R08 (insurance claim documents and progress). One tile in the Fund page's existing tool panel; nothing is
   sent to any insurer, nothing promises a payout, and nothing judges what a policy covers. Records only.
   Data lives in the pet's own profile (profile_details.claims) so it travels with backups exactly like supplies.
   Appended after CLAUDE ROUND 21 (node scripts/sync_claude_round22.cjs); no existing app.js line changes. */
const R22_MAX=40,R22_STATUS=[['prep','📝','準備中','Preparing'],['sent','📮','已送件','Sent'],['more','📎','補件中','More documents asked'],['ok','✅','已核准','Approved'],['paid','💰','已入帳','Paid'],['no','✖️','未核准','Not approved']];
const R22_DOCS=[['receipt','收據／發票正本','Paid receipt / invoice'],['detail','費用明細','Itemised bill'],['diag','診斷證明書','Diagnosis certificate'],['form','理賠申請書','Claim form'],['record','病歷影本','Medical record copy']];
const R22_OPEN=['prep','sent','more','ok'];
const r22Live={filter:'open',confirm:'',draft:null};
const r22T=(zh,en)=>uiCopy(zh,en);
function r22Report(e){try{insightReport(e)}catch{}}
function r22Day(v){const s=String(v||'');return validDate(s)&&s>='1990-01-01'&&s<='2100-12-31'?s:null}
function r22Minor(v){return Number.isInteger(v)&&v>=0&&v<=999999900?v:null}
function r22Str(v,max){return typeof v==='string'?[...v.normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim()].slice(0,max).join(''):''}
function r22St(k){return R22_STATUS.find(s=>s[0]===k)||R22_STATUS[0]}
function r22Clean(c){if(!c||typeof c!=='object'||Array.isArray(c))return null;const id=typeof c.id==='string'&&/^[\w-]{1,40}$/.test(c.id)?c.id:null,visit=r22Day(c.visit_on),title=r22Str(c.title,40),amount=r22Minor(c.amount);
 if(!id||!visit||!title||amount===null||amount<100)return null;const status=R22_STATUS.some(s=>s[0]===c.status)?c.status:'prep';
 const docs={};for(const [k] of R22_DOCS)docs[k]=c.docs?.[k]===true;
 return {id,visit_on:visit,title,amount,insurer:r22Str(c.insurer,30),claim_no:r22Str(c.claim_no,40),status,log:(Array.isArray(c.log)?c.log:[]).map(l=>({s:R22_STATUS.some(s=>s[0]===l?.s)?l.s:null,on:r22Day(l?.on)})).filter(l=>l.s&&l.on).slice(-20),
  docs,doc_other:r22Str(c.doc_other,30),doc_other_done:c.doc_other_done===true,due_on:r22Day(c.due_on),remind:c.remind===true&&!!r22Day(c.due_on),approved:r22Minor(c.approved),paid:r22Minor(c.paid),note:r22Str(c.note,200),fund_id:typeof c.fund_id==='string'?c.fund_id.slice(0,80):null}}
function r22List(p=currentPet()){const v=p?.profile_details?.claims;return Array.isArray(v)?v.map(r22Clean).filter(Boolean).slice(0,R22_MAX):[]}
function r22Need(c){const miss=R22_DOCS.filter(([k])=>!c.docs[k]).length;return miss+(c.doc_other&&!c.doc_other_done?1:0)}
function r22DueLeft(c){return c.due_on?dayNumber(c.due_on)-dayNumber(localDate()):null}
function r22SentDays(c){const s=[...c.log].reverse().find(l=>l.s==='sent');return s&&['sent','more'].includes(c.status)?dayNumber(localDate())-dayNumber(s.on):null}
async function r22Save(petId,list,message){const p=currentPet();if(!p||p.id!==petId)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 if(isMemorialPet(p))throw Error(r22T('紀念模式不記錄理賠','Claims are off in memorial mode'));
 const row=await write('pets',{profile_details:{...(p.profile_details||{}),claims:list}},'update',p.id);if(!row)return false;await afterWrite(message);return true}

/* ---- List sheet: summary (C-R22-F12), filter (F11), cards ---- */
function r22Stats(list,cur){const y=localDate().slice(0,4),mine=list.filter(c=>c.visit_on.startsWith(y));if(!mine.length)return '';
 const sum=k=>mine.reduce((a,c)=>a+(c[k]||0),0);
 return '<p class="caption" data-r22-stats>'+esc(r22T(y+' 年：'+mine.length+' 件，申請 '+formatMoney(sum('amount'),cur)+'、核准 '+formatMoney(sum('approved'),cur)+'、已入帳 '+formatMoney(sum('paid'),cur),y+': '+mine.length+(mine.length===1?' claim':' claims')+', claimed '+formatMoney(sum('amount'),cur)+', approved '+formatMoney(sum('approved'),cur)+', paid '+formatMoney(sum('paid'),cur)))+'</p>'}
function r22Card(c,cur){const st=r22St(c.status),need=r22Need(c),due=r22DueLeft(c),sent=r22SentDays(c),open=R22_OPEN.includes(c.status),lines=[];
 lines.push('<p class="caption">'+esc(c.visit_on+' · '+formatMoney(c.amount,cur))+(c.insurer?' · <span data-no-translate>'+esc(c.insurer)+'</span>':'')+'</p>');
 if(open&&need)lines.push('<p class="caption r22-need" data-r22-need>📎 '+esc(r22T('文件還缺 '+need+' 項','Documents missing: '+need))+'</p>');
 if(open&&due!==null&&['prep','more'].includes(c.status))lines.push('<p class="caption r22-due" data-r22-due="'+(due<0?'over':due<=7?'soon':'ok')+'">'+(due<0?'⛔ ':due<=7?'⚠️ ':'📅 ')+esc(due<0?r22T('送件期限已過 '+(-due)+' 天（'+c.due_on+'）','Past the filing deadline by '+(-due)+(-due===1?' day':' days')+' ('+c.due_on+')'):r22T('送件期限 '+c.due_on+'（'+(due===0?'今天':'還有 '+due+' 天')+'）','File by '+c.due_on+' ('+(due===0?'today':due+(due===1?' day':' days')+' left')+')'))+'</p>');
 if(sent!==null)lines.push('<p class="caption" data-r22-sent>⏳ '+esc(r22T('已送件 '+sent+' 天',sent+(sent===1?' day':' days')+' since sending'))+'</p>');
 if(c.approved!==null||c.paid!==null){const pct=c.approved!==null&&c.amount?Math.round(c.approved/c.amount*100):null;
  lines.push('<p class="caption" data-r22-money>'+(c.approved!==null?esc(r22T('核准 ','Approved '))+'<span class="money-pos">'+esc(formatMoney(c.approved,cur))+'</span>'+(pct!==null?esc(r22T('（申請金額的 '+pct+'%）',' ('+pct+'% of the claim)')):''):'')+(c.paid!==null?(c.approved!==null?' · ':'')+esc(r22T('已入帳 ','Paid '))+'<span class="money-pos">'+esc(formatMoney(c.paid,cur))+'</span>':'')+'</p>')}
 return '<li class="r22-item" data-r22="'+esc(c.id)+'" data-status="'+c.status+'"><div class="r22-head"><span class="r22-title" data-no-translate>'+esc(c.title)+'</span><span class="r22-pill" data-status="'+c.status+'">'+st[1]+' '+esc(r22T(st[2],st[3]))+'</span></div>'+lines.join('')+
  '<div class="two-buttons r22-card-actions"><button type="button" class="button outline" data-action="r22Edit" data-id="'+esc(c.id)+'">'+esc(r22T('更新進度／編輯','Update / edit'))+'</button><button type="button" class="button outline" data-action="r22Share" data-id="'+esc(c.id)+'">📤 '+esc(r22T('複製／分享','Copy / share'))+'</button></div></li>'}
function r22Open(){const p=currentPet();if(!p)return;const cur=petCurrency(p),all=r22List(p).sort((a,b)=>b.visit_on.localeCompare(a.visit_on)),pick={open:c=>R22_OPEN.includes(c.status),done:c=>!R22_OPEN.includes(c.status),all:()=>true};
 if(!pick[r22Live.filter])r22Live.filter='open';const list=all.filter(pick[r22Live.filter]);r22Live.confirm='';
 const seg=all.length?'<div class="segmented r22-filter" role="group" aria-label="'+esc(r22T('篩選','Filter'))+'">'+[['open','進行中','Open'],['done','已結案','Closed'],['all','全部','All']].map(([k,z,e])=>'<button type="button" data-action="r22Filter" data-id="'+k+'" aria-pressed="'+(r22Live.filter===k)+'">'+esc(r22T(z,e))+' '+all.filter(pick[k]).length+'</button>').join('')+'</div>':'';
 const body='<div data-r22-sheet data-pet="'+esc(p.id)+'" data-no-translate><p class="caption">'+esc(r22T('自己記錄送保險理賠的文件和進度。App 不會替你送件，也不判斷保單理不理賠。','Keep track of your own insurance claims: documents and progress. The app does not file anything for you or judge what your policy covers.'))+'</p>'+
  r22Stats(all,cur)+seg+(list.length?'<ul class="r22-list">'+list.map(c=>r22Card(c,cur)).join('')+'</ul>':'<p class="empty-hint" data-r22-empty>'+esc(all.length?r22T('這個篩選沒有案件。','Nothing matches this filter.'):r22T('還沒有理賠紀錄。看完醫生要申請保險時，在這裡記下來。','No claims yet. After a vet visit you want to claim for, record it here.'))+'</p>')+
  (isMemorialPet(p)?'':'<div class="r22-foot">'+(all.length<R22_MAX?'<button type="button" class="button wide" data-action="r22New">'+esc(r22T('＋ 新增理賠','＋ New claim'))+'</button><button type="button" class="button outline wide" data-action="r22FromFund">'+esc(r22T('從基金支出帶入','Start from a Fund expense'))+'</button>':'<p class="caption">'+esc(r22T('最多 '+R22_MAX+' 件','Up to '+R22_MAX+' claims'))+'</p>')+'</div>')+'</div>';
 modal(r22T(p.name+' 保險理賠',p.name+': insurance claims'),body)}

/* ---- C-R22-F02: pick a recent Fund expense of this pet to start a claim (the expense itself is not changed) ---- */
function r22FromFund(){const p=currentPet();if(!p)return;const cur=petCurrency(p),from=addDays(localDate(),-180),used=new Set(r22List(p).map(c=>c.fund_id).filter(Boolean));
 const rows=(meta.state.fund_transactions||[]).filter(r=>r.pet_id===p.id&&r.kind==='expense'&&String(r.occurred_on||'')>=from&&!used.has(r.id)&&(!r.record_currency||r.record_currency===cur)).sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))).slice(0,15);
 const label=r=>{let t='';try{const x=fundParts(r);t=[x.cat,x.note].filter(Boolean).join(' ')}catch{t=String(r.note||'')}return r22Str(t,40)||r22T('支出','Expense')};
 modal(r22T('從基金支出帶入','Start from a Fund expense'),'<div data-no-translate data-r22-sheet><p class="caption">'+esc(r22T('最近 180 天、還沒建立理賠的支出（只看這隻毛孩、同幣別）。點一筆帶入日期和金額，原本的支出不會改。','Expenses from the last 180 days that have no claim yet (this pet, same currency). Tap one to fill in the date and amount; the expense itself is not changed.'))+'</p>'+
  (rows.length?'<div class="r22-pick">'+rows.map(r=>'<button type="button" class="button outline wide r22-pick-btn" data-action="r22UseFund" data-id="'+esc(r.id)+'"><span>'+esc(String(r.occurred_on))+' · '+esc(label(r))+'</span><span class="money-neg">'+esc(formatMoney(Math.abs(Number(r.amount_minor)||0),cur))+'</span></button>').join('')+'</div>':'<p class="empty-hint" data-r22-nofund>'+esc(r22T('最近 180 天沒有可以帶入的支出。','No expenses to use from the last 180 days.'))+'</p>')+
  '<button type="button" class="button outline wide" data-action="r22Back">'+esc(r22T('← 返回理賠清單','← Back to claims'))+'</button></div>')}
function r22UseFund(id){const p=currentPet(),r=(meta.state.fund_transactions||[]).find(x=>x.id===id&&x.pet_id===p?.id);if(!r)return r22FromFund();
 let t='';try{const x=fundParts(r);t=[x.cat,x.note].filter(Boolean).join(' ')}catch{t=String(r.note||'')}
 r22Live.draft={visit_on:r22Day(r.occurred_on)||localDate(),title:r22Str(t,40),amount:Math.abs(Number(r.amount_minor)||0),fund_id:r.id};return r22Form('')}

/* ---- Edit / new form (F01, F03-F10, F13, F14) ---- */
function r22MoneyIn(minor,cur){return minor===null||minor===undefined?'':cur==='USD'?(minor/100).toFixed(2):String(Math.round(minor/100))}
function r22Form(id){const p=currentPet();if(!p||isMemorialPet(p))return;const cur=petCurrency(p),c=id?r22List(p).find(x=>x.id===id):null;if(id&&!c){toast(r22T('找不到這件理賠，可能已刪除','That claim no longer exists'),'warning');return r22Open()}
 const d=c||{visit_on:localDate(),title:'',amount:null,insurer:'',claim_no:'',status:'prep',log:[],docs:{},doc_other:'',doc_other_done:false,due_on:null,remind:false,approved:null,paid:null,note:'',fund_id:null,...(r22Live.draft||{})};r22Live.draft=null;
 const insurers=[...new Set(r22List(p).map(x=>x.insurer).filter(Boolean))].slice(0,6),asking=c&&r22Live.confirm==='del:'+c.id;
 const chip=(name,val,label,on)=>'<label class="r17-chip"><input type="radio" name="'+name+'" value="'+esc(val)+'"'+(on?' checked':'')+'><span>'+esc(label)+'</span></label>';
 const known=d.insurer&&insurers.includes(d.insurer);
 const html='<form data-form="r22Claim" data-pet="'+esc(p.id)+'" data-id="'+esc(c?.id||'')+'" data-fund="'+esc(d.fund_id||'')+'">'+
  '<label class="field">'+esc(r22T('看診日期','Vet visit date'))+'</label><input class="input" type="date" name="visit_on" required min="1990-01-01" max="'+localDate()+'" value="'+esc(d.visit_on)+'">'+
  '<label class="field">'+esc(r22T('看什麼（例如 皮膚炎回診）','What it was for (e.g. skin check-up)'))+'</label><input class="input" name="title" maxlength="40" required autocomplete="off" value="'+esc(d.title)+'">'+
  '<label class="field">'+esc(r22T('花了多少（'+moneySymbol(cur)+'）','Amount paid ('+moneySymbol(cur)+')'))+'</label><input class="input" name="amount" inputmode="decimal" maxlength="12" data-no-quick required autocomplete="off" value="'+esc(r22MoneyIn(d.amount,cur))+'">'+
  '<label class="field">'+esc(r22T('保險公司（可略過）','Insurer (optional)'))+'</label><div class="r17-chips" role="radiogroup">'+chip('insurer','',r22T('不填','Skip'),!d.insurer)+insurers.map(n=>chip('insurer',n,n,d.insurer===n)).join('')+'<label class="r17-chip"><input type="radio" name="insurer" value="__custom"'+(d.insurer&&!known?' checked':'')+'><span>✏️ '+esc(r22T('自填','Custom'))+'</span></label></div><input class="input r17-custom" name="insurer_custom" maxlength="30" placeholder="'+esc(r22T('保險公司名稱','Insurer name'))+'" value="'+esc(d.insurer&&!known?d.insurer:'')+'"'+(d.insurer&&!known?'':' hidden')+'>'+
  '<label class="field">'+esc(r22T('理賠案件編號（保險公司給的，可略過）','Claim number from the insurer (optional)'))+'</label><input class="input" name="claim_no" maxlength="40" autocomplete="off" value="'+esc(d.claim_no)+'">'+
  '<p class="field">'+esc(r22T('進度','Progress'))+'</p><div class="r17-chips r22-status" role="radiogroup">'+R22_STATUS.map(([k,e,z,en])=>chip('status',k,e+' '+r22T(z,en),d.status===k)).join('')+'</div>'+
  (d.log.length?'<div class="r22-log" data-r22-log>'+d.log.slice().reverse().map(l=>{const s=r22St(l.s);return '<p>'+esc(l.on+' '+s[1]+' '+r22T(s[2],s[3]))+'</p>'}).join('')+'</div>':'')+
  '<p class="field">'+esc(r22T('送件文件（準備好就打勾）','Documents (tick when ready)'))+'</p><div class="r22-docs">'+R22_DOCS.map(([k,z,e])=>'<label class="r17-check"><input type="checkbox" name="doc_'+k+'"'+(d.docs[k]?' checked':'')+'><span>'+esc(r22T(z,e))+'</span></label>').join('')+
  '<label class="field">'+esc(r22T('其他文件（自填，可略過）','Other document (optional)'))+'</label><input class="input" name="doc_other" maxlength="30" autocomplete="off" value="'+esc(d.doc_other)+'"><label class="r17-check"><input type="checkbox" name="doc_other_done"'+(d.doc_other_done?' checked':'')+'><span>'+esc(r22T('其他文件已準備','Other document ready'))+'</span></label></div>'+
  '<label class="field">'+esc(r22T('送件期限（看保單規定，可留空）','Filing deadline (from your policy, optional)'))+'</label><input class="input" type="date" name="due_on" min="1990-01-01" max="'+addDays(localDate(),1100)+'" value="'+esc(d.due_on||'')+'">'+
  '<div class="r22-due-chips" role="group" aria-label="'+esc(r22T('從看診日起算','From the visit date'))+'">'+[[30,'看診後 30 天','30 days after'],[90,'看診後 90 天','90 days after'],[180,'看診後 180 天','180 days after'],[0,'清除','Clear']].map(([n,z,e])=>'<button type="button" class="button outline chip" data-r22-due="'+n+'">'+esc(r22T(z,e))+'</button>').join('')+'</div>'+
  '<label class="reminder-toggle"><span>'+esc(r22T('期限前 7 天在首頁提醒（預設關）','Remind me on Home 7 days before (off by default)'))+'</span><input type="checkbox" role="switch" name="remind"'+(d.remind?' checked':'')+'></label>'+
  '<p class="caption">'+esc(r22T('只在打開 App 時顯示在首頁，不會發通知，也不會替你送件。','Shown on Home only when you open the app; no notifications, nothing is filed for you.'))+'</p>'+
  '<label class="field">'+esc(r22T('核准金額（'+moneySymbol(cur)+'，可留空）','Approved amount ('+moneySymbol(cur)+', optional)'))+'</label><input class="input" name="approved" inputmode="decimal" maxlength="12" data-no-quick autocomplete="off" value="'+esc(r22MoneyIn(d.approved,cur))+'">'+
  '<label class="field">'+esc(r22T('實際入帳金額（'+moneySymbol(cur)+'，可留空）','Amount received ('+moneySymbol(cur)+', optional)'))+'</label><input class="input" name="paid" inputmode="decimal" maxlength="12" data-no-quick autocomplete="off" value="'+esc(r22MoneyIn(d.paid,cur))+'">'+
  '<label class="field">'+esc(r22T('備註（例如補件內容，可略過）','Note (e.g. what was asked for, optional)'))+'</label><input class="input" name="note" maxlength="200" autocomplete="off" value="'+esc(d.note)+'">'+
  '<div class="r21-pair r22-actions"><button type="button" class="button outline" data-action="r22Back">'+esc(r22T('← 返回清單','← Back to list'))+'</button><button type="submit" class="button">'+esc(r22T('儲存','Save'))+'</button></div></form>'+
  (c?'<button type="button" class="button outline wide" data-action="r22Copy" data-id="'+esc(c.id)+'">'+esc(r22T('📋 複製這件理賠的摘要','📋 Copy this claim’s summary'))+'</button>'+
   (c.paid?'<button type="button" class="button outline wide" data-action="r22Deposit" data-id="'+esc(c.id)+'">'+esc(r22T('💰 把入帳金額記到基金存入','💰 Record the payout as a Fund deposit'))+'</button>':'')+
   '<div class="r21-danger"><button type="button" class="button outline wide r21-del" data-action="r22Del" data-id="'+esc(c.id)+'"'+(asking?' data-confirm="1"':'')+'>'+esc(asking?r22T('再按一次確認刪除','Tap again to delete'):r22T('刪除這件理賠','Delete this claim'))+'</button></div>':'');
 modal(r22T(c?'編輯理賠':'新增理賠',c?'Edit claim':'New claim'),'<div data-no-translate data-r22-sheet>'+html+'</div>');
 const f=document.querySelector('.modal form[data-form=r22Claim]');f?.addEventListener('click',e=>{const b=e.target.closest('[data-r22-due]');if(!b)return;const n=Number(b.dataset.r22Due),v=f.elements.visit_on.value;
  if(!n){const previous=f.elements.due_on,empty=previous.cloneNode(true);empty.defaultValue='';empty.value='';empty.removeAttribute('aria-invalid');previous.replaceWith(empty);f.elements.remind.checked=false;return}if(validDate(v))f.elements.due_on.value=addDays(v,n)})}
function r22Money(v,cur,zh,en,required=false){const s=String(v??'').normalize('NFKC').replace(/[,\s]/g,'');if(!s){if(required)throw Error(r22T('請填寫'+zh,'Please enter '+en));return null}
 if(cur==='USD'?!/^\d+(?:\.\d{1,2})?$/.test(s):!/^\d+$/.test(s))throw Error(cur==='USD'?r22T(zh+'請填數字（美元最多 2 位小數）',en+' must be a number (up to 2 decimals)'):r22T(zh+'請填整數（新台幣不用小數）',en+' must be a whole number (no decimals for NT$)'));
 const m=Math.round(Number(s)*100);if(m<(required?100:0)||m>999999900)throw Error(r22T(zh+'要在 '+(required?1:0)+'～9,999,999 之間',en+' must be between '+(required?1:0)+' and 9,999,999'));return m}
async function r22Submit(form){const p=currentPet(),petId=form.dataset.pet,id=form.dataset.id,v=Object.fromEntries(new FormData(form)),cur=petCurrency(p);
 if(!p||p.id!==petId)throw Error(uiCopy('目前毛孩已切換，這次沒有保存，請重新開啟','The current pet changed, so nothing was saved. Please open it again.'));
 const visit=String(v.visit_on||'');if(!validDate(visit)||visit<'1990-01-01'||visit>localDate())throw Error(r22T('看診日期不正確，也不能是未來','The visit date is not valid or is in the future'));
 const title=r22Str(v.title,41);if(!title)throw Error(r22T('請填寫看什麼','Please fill in what it was for'));if([...title].length>40)throw Error(r22T('看什麼最多 40 個字','At most 40 characters'));
 const amount=r22Money(v.amount,cur,'花費金額','The amount',true),approved=r22Money(v.approved,cur,'核准金額','The approved amount'),paid=r22Money(v.paid,cur,'入帳金額','The amount received');
 const insurer=v.insurer==='__custom'?r22Str(v.insurer_custom,30):r22Str(v.insurer,30);if(v.insurer==='__custom'&&!insurer)throw Error(r22T('選了自填，請寫保險公司名稱','You chose Custom; type the insurer name'));
 const status=R22_STATUS.some(s=>s[0]===v.status)?v.status:null;if(!status)throw Error(r22T('請選擇進度','Choose the progress'));
 if(status==='paid'&&paid===null)throw Error(r22T('進度選「已入帳」時，請填實際入帳金額','For “Paid”, enter the amount received'));
 if(status==='no'&&(paid||approved))throw Error(r22T('「未核准」時不用填核准或入帳金額','For “Not approved”, leave the approved and received amounts empty'));
 const due=String(v.due_on||'');if(due&&(!validDate(due)||due<visit||due>addDays(localDate(),1100)))throw Error(r22T('送件期限不能早於看診日，也要在 3 年內','The deadline cannot be before the visit and must be within 3 years'));
 const remind=v.remind==='on';if(remind&&!due)throw Error(r22T('要在首頁提醒，請先填送件期限','Enter a deadline to turn on the Home reminder'));
 const list=r22List(p),old=id?list.find(c=>c.id===id):null;if(id&&!old)throw Error(r22T('找不到這件理賠，可能已刪除','That claim no longer exists'));if(!id&&list.length>=R22_MAX)throw Error(r22T('最多 '+R22_MAX+' 件','Up to '+R22_MAX+' claims'));
 const docs={};for(const [k] of R22_DOCS)docs[k]=v['doc_'+k]==='on';
 const log=[...(old?.log||[])];if(!old||old.status!==status)log.push({s:status,on:localDate()});
 const item={id:old?.id||('clm-'+uuid().replace(/[^a-z0-9]/gi,'').slice(-10)),visit_on:visit,title,amount,insurer,claim_no:r22Str(v.claim_no,40),status,log:log.slice(-20),docs,doc_other:r22Str(v.doc_other,30),doc_other_done:v.doc_other_done==='on'&&!!r22Str(v.doc_other,30),due_on:due||null,remind,approved,paid,note:r22Str(v.note,200),fund_id:old?.fund_id||form.dataset.fund||null};
 const next=old?list.map(c=>c.id===id?item:c):[...list,item];
 if(await r22Save(p.id,next,r22T(old?'已更新理賠「'+title+'」':'已新增理賠「'+title+'」',old?'Updated claim “'+title+'”':'Added claim “'+title+'”')))r22Open()}
async function r22Delete(id){const p=currentPet(),c=r22List(p).find(x=>x.id===id);if(!p||!c)return;
 if(r22Live.confirm!=='del:'+id){r22Live.confirm='del:'+id;return r22Form(id)}r22Live.confirm='';
 if(await r22Save(p.id,r22List(p).filter(x=>x.id!==id),r22T('已刪除理賠「'+c.title+'」','Deleted claim “'+c.title+'”')))r22Open()}
/* C-R22-F13 plain-text summary for the insurer's hotline or a family member. */
function r22Text(p,c){const cur=petCurrency(p),st=r22St(c.status),miss=R22_DOCS.filter(([k])=>!c.docs[k]).map(([,z,e])=>r22T(z,e));
 return [r22T(p.name+' 保險理賠：'+c.title,p.name+' insurance claim: '+c.title),r22T('看診日期：','Visit: ')+c.visit_on,r22T('金額：','Amount: ')+formatMoney(c.amount,cur),c.insurer?r22T('保險公司：','Insurer: ')+c.insurer:'',c.claim_no?r22T('案件編號：','Claim number: ')+c.claim_no:'',
  r22T('進度：','Progress: ')+r22T(st[2],st[3]),miss.length&&R22_OPEN.includes(c.status)?r22T('還缺文件：','Still missing: ')+miss.join(r22T('、',', ')):'',c.approved!==null?r22T('核准：','Approved: ')+formatMoney(c.approved,cur):'',c.paid!==null?r22T('已入帳：','Received: ')+formatMoney(c.paid,cur):'',c.note?r22T('備註：','Note: ')+c.note:''].filter(Boolean).join('\n')}
async function r22Copy(id){const p=currentPet(),c=r22List(p).find(x=>x.id===id);if(!p||!c)return;const text=r22Text(p,c);
 try{if(!navigator.clipboard?.writeText)throw Error('no clipboard');await navigator.clipboard.writeText(text);toast(r22T('已複製理賠摘要','Claim summary copied'),'success')}
 catch{modal(r22T('理賠摘要','Claim summary'),'<p class="caption">'+esc(r22T('這個瀏覽器無法自動複製，請長按文字自行複製。','This browser cannot copy automatically. Long-press the text below to copy it.'))+'</p><textarea readonly rows="8" data-r22-copy data-no-translate>'+esc(text)+'</textarea>')}}
/* Owner 2026-11-21: copy or share one claim from its card, with an editable preview (shared sheet from round 18). */
function r22Share(id){const p=currentPet(),c=r22List(p).find(x=>x.id===id);if(!p||!c){toast(r22T('找不到這件理賠，可能已刪除','That claim no longer exists'),'warning');return r22Open()}
 return r18ShareSheet(r22T(p.name+' 保險理賠',p.name+': insurance claim'),r22Text(p,c),'r22Back')}
/* C-R22-F08: opens the normal Fund deposit form with the payout filled in; nothing is saved until the owner taps Save there. */
async function r22Deposit(id){const p=currentPet(),c=r22List(p).find(x=>x.id===id);if(!p||!c?.paid)return;const cur=petCurrency(p);await handleAction('fundDeposit');
 const f=document.querySelector('.modal form[data-form=fund]');if(!f)return;if(f.elements.amount){f.elements.amount.value=r22MoneyIn(c.paid,cur);f.elements.amount.dispatchEvent(new Event('input',{bubbles:true}))}
 if(f.elements.note&&!f.elements.note.value)f.elements.note.value=r22T('保險理賠入帳：'+c.title,'Insurance payout: '+c.title);
 f.insertAdjacentHTML('afterbegin','<p class="caption" data-r22-deposit-note>'+esc(r22T('已帶入理賠入帳金額，確認後按儲存才會記到基金。','The payout is filled in; it is added to the Fund only when you tap Save.'))+'</p>')}

/* ---- Fund page tile (inside the existing Fund tools panel) and Home reminder (F06, off by default) ---- */
function r22Paint(){const s=document.getElementById('screen'),p=currentPet();if(!s||!p)return;
 if(meta.tab==='fund'&&!isMemorialPet(p)){const grid=s.querySelector('[data-r18-panel=fund] .cl-tools');if(grid&&!grid.querySelector('[data-action=r22Claims]')){
   const open=r22List(p).filter(c=>R22_OPEN.includes(c.status)).length,b=document.createElement('button');b.type='button';b.className='button outline cl-tile';b.dataset.clTile='';b.dataset.action='r22Claims';
   b.innerHTML='<span class="cl-ic" aria-hidden="true">🧾</span>'+esc(r22T('保險理賠','Insurance claims'))+(open?'<span class="cl-sub">'+esc(r22T(open+' 件進行中',open+' open'))+'</span>':'');grid.append(b);
   const panel=grid.closest('[data-r18-panel]');panel?.classList.remove('fi-panel');grid.removeAttribute('data-n')}}
 if(meta.tab==='home'){const old=s.querySelector('[data-r22-home]'),due=r22List(p).filter(c=>c.remind&&['prep','more'].includes(c.status)&&r22DueLeft(c)!==null&&r22DueLeft(c)<=7&&r22DueLeft(c)>=-30).sort((a,b)=>r22DueLeft(a)-r22DueLeft(b));
  const key=p.id+'|'+uiCopy('zh','en')+'|'+due.map(c=>c.id+':'+r22DueLeft(c)).join(',');if(old&&old.dataset.key===key)return;old?.remove();if(!due.length)return;
  const html='<div class="card-note r22-home" data-r22-home data-key="'+esc(key)+'" data-no-translate><p><strong>'+esc(r22T('🧾 保險理賠送件期限','🧾 Claim filing deadlines'))+'</strong></p>'+due.slice(0,3).map(c=>{const l=r22DueLeft(c);return '<p>'+(l<0?'⛔ ':'⚠️ ')+esc(ownTitle(c.title)+'：'+(l<0?r22T('已過期 '+(-l)+' 天','past by '+(-l)+(-l===1?' day':' days')):l===0?r22T('今天','today'):r22T('還有 '+l+' 天',l+(l===1?' day':' days')+' left')))+'</p>'}).join('')+'<button type="button" class="button outline wide" data-action="r22Claims">'+esc(r22T('查看理賠','View claims'))+'</button></div>';
  const at=s.querySelector('section.pet-overview');if(at)at.insertAdjacentHTML('afterend',html);else s.insertAdjacentHTML('beforeend',html)}}
const R22_ACTIONS={r22Claims:()=>{r22Live.filter='open';return r22Open()},r22Back:()=>r22Open(),r22Filter:id=>{r22Live.filter=['open','done','all'].includes(id)?id:'open';return r22Open()},r22New:()=>{r22Live.draft=null;r22Live.confirm='';return r22Form('')},
 r22Edit:id=>{r22Live.confirm='';return r22Form(id)},r22FromFund:()=>r22FromFund(),r22UseFund:id=>r22UseFund(id),r22Del:id=>r22Delete(id),r22Copy:id=>r22Copy(id),r22Share:id=>r22Share(id),r22Deposit:id=>r22Deposit(id)};
const r22BaseAction=handleAction,r22BaseSubmit=handleSubmit,r22BaseRender=render;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R22_ACTIONS,action))return R22_ACTIONS[action](id);return r22BaseAction(action,id,...rest)};
handleSubmit=async function(form,submitter=null){if(form?.dataset?.form==='r22Claim')return r22Submit(form);return r22BaseSubmit(form,submitter)};
render=function(...args){const r=r22BaseRender.apply(this,args);try{r22Paint()}catch(e){r22Report(e)}return r};
(function(){if(document.getElementById('r22-css'))return;const s=document.createElement('style');s.id='r22-css';s.textContent=
 '.r22-list{list-style:none;margin:8px 0;padding:0;display:grid;gap:10px}.r22-item{border:1.5px solid var(--btn-edge,var(--line));border-radius:14px;padding:12px;background:var(--paper)}'+
 '.r22-head{display:flex;justify-content:space-between;gap:8px;align-items:center}.r22-title{font-weight:800;overflow-wrap:anywhere}.r22-item p{margin:4px 0 0;overflow-wrap:anywhere}.r22-item .button{margin-top:8px;min-height:44px}'+
 '.r22-pill{flex:none;font-size:12px;font-weight:800;padding:3px 10px;border-radius:999px;border:1.5px solid var(--line);color:var(--ink);background:transparent}.r22-pill[data-status=paid],.r22-pill[data-status=ok]{border-color:var(--money-pos);color:var(--money-pos)}.r22-pill[data-status=no]{border-color:var(--sup-out,#a1262b);color:var(--sup-out,#a1262b)}'+
 '.r22-due[data-r22-due=soon]{color:var(--sup-soon,#8a5300);font-weight:700}.r22-due[data-r22-due=over]{color:var(--sup-out,#a1262b);font-weight:700}.r22-need{font-weight:700}'+
 '.r22-filter{margin:0 0 8px}.r22-foot{display:grid;gap:8px;margin-top:8px}.r22-foot .button{margin:0;min-height:44px}'+
 '.r22-status{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.r22-status .r17-chip{flex:none;min-width:0}'+
 '.r22-docs{display:grid;gap:4px}.r22-due-chips{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0}.r22-due-chips>.chip{width:100%;margin:0;min-height:44px;justify-content:center;text-align:center}'+
 '.r22-log{margin:4px 0 8px;font-size:14px;color:var(--muted,#6b6b6b)}.r22-log p{margin:0}'+
 '.r22-pick{display:grid;gap:8px;margin:8px 0}.r22-pick-btn{display:flex;justify-content:space-between;gap:8px;text-align:left;min-height:48px}.r22-pick-btn>span:first-child{min-width:0;overflow-wrap:anywhere}'+
 '[data-r22-sheet] .wide{margin-top:8px}[data-r22-copy]{width:100%;font-size:16px}.r22-home{border-left:6px solid var(--sup-soon,#8a5300)}.r22-home p{margin:0 0 4px}'+
 /* 「＋記一筆」 covers the last 56px + 16px of the page and the panel ends 18px from the edge: keep the Fund tool tiles out of that column so none of them (願望清單、保險理賠…) can sit under it at any scroll position. */
 'html[data-pd-fab] #screen [data-pd-group=fund-tools]>.pd-grid{margin-right:60px;border-right:1px solid var(--cl-div)}'+
 /* the same column on this page, inside cards (their content ends 36px from the edge, so 42px is enough): 最大筆支出、自訂快捷金額 and 新增常用或固定支出 */
 'html[data-pd-fab] #screen .fi-panel[data-cl-tools=fund]{margin-right:42px}html[data-pd-fab] #screen .fund-recurring>.ft-manage.ft-manage{width:calc(100% - 42px)}';
 document.head.append(s)})();
try{r22Paint()}catch(e){r22Report(e)}
