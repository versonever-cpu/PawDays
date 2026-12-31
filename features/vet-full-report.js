/* 完整看診報告 (docs/SPEC_PAID_REPORT_AND_SITTER_DRAFT.md §二, step 1: preview and A4 layout only).
   Weight curve, day-by-day medication table, observation timeline and chosen photos in one A4 document, built on this
   device and never uploaded. It opens inside the 看診準備包 sheet, so text already typed there is kept.
   Not here yet: use counting, plan screens and saved reports. PD_BILLING_ON is false, so nothing is counted or blocked. */
const VR_MAX_DAYS=90,VR_MAX_PHOTOS=12,VR_MED_COLS=4;
const vrTr=s=>pdIsEn()&&typeof PawDaysEnglishNative==='object'?PawDaysEnglishNative.translate(String(s??'')):String(s??'');
const vrSheet=()=>document.querySelector('.modal');
function vrDays(from,to){const out=[];for(let d=from;d<=to;d=addDays(d,1))out.push(d);return out}
function vrRange(from,to){
 if(!validRecordDate(from)||!validRecordDate(to))throw Error(pdT('請填寫今天或之前的有效日期','Choose valid dates up to today'));
 if(from>to)throw Error(pdT('開始日期不可晚於結束日期','The start date must not be after the end date'));
 if(dayNumber(to)-dayNumber(from)+1>VR_MAX_DAYS)throw Error(pdT('一份報告最多 '+VR_MAX_DAYS+' 天，請縮短期間','A report covers up to '+VR_MAX_DAYS+' days. Choose a shorter period'));
}
/* Owner text stays as typed; only labels that PawDays wrote itself are translated. */
function vrObsText(r){const brand=foodBrandParts(r),d=observationAttributes({...r,note:brand.note});
 return [vrTr(observationStatus(r)),...Object.values(d.attrs).map(vrTr),r.food_type||'',brand.brand?pdT('品牌：','Brand: ')+brand.brand:'',r.amount!=null?Number(r.amount)+' '+r.unit:'',r.event_count!=null?pdT(r.event_count+' 次','×'+r.event_count):'',d.note||''].filter(Boolean).join(' · ')}
const vrObsLabel=r=>vrTr(OBSERVATIONS[r.kind].label);
/* One medication on one day. A slot with no log is 沒有紀錄, never "given" or "missed". A medication without a start date counts from the day it was added. */
function vrDoses(m,date){
 const since=m.start_on||(m.created_at?localDate(new Date(m.created_at)):''),due=medDueOn(m,date)&&(!since||date>=since),rows=new Map();
 if(due)for(const slot of medSlots(m,date))rows.set(slot,doseLog(m,date,slot)||null);
 const used=new Set([...rows.values()].filter(Boolean).map(l=>l.id)),extra=[];
 for(const l of owned('medication_logs'))if(l.medication_id===m.id&&l.dose_on===date&&!used.has(l.id)){const s=String(l.dose_time||'').slice(0,5);if(rows.has(s)&&!rows.get(s))rows.set(s,l);else extra.push([s,l])}
 return [...rows,...extra].sort((a,b)=>a[0].localeCompare(b[0])).map(([slot,log])=>({slot,log,state:!log?'none':log.status==='taken'?'taken':'skipped'}));
}
function vrMedData(days){return owned('medications').map(m=>{const byDay=new Map(days.map(d=>[d,vrDoses(m,d)])),all=[...byDay.values()].flat();return {m,byDay,all}}).filter(x=>x.all.length)}
function vrWeightSvg(rows,from,to){
 const W=680,H=230,L=52,R=16,T=20,B=34,v=rows.map(r=>Number(r.weight_kg)),min=Math.min(...v),max=Math.max(...v),pad=Math.max((max-min)*.2,max*.02,.05),lo=Math.max(0,min-pad),hi=max+pad,span=Math.max(1,dayNumber(to)-dayNumber(from));
 const x=d=>L+(from===to?.5:(dayNumber(d)-dayNumber(from))/span)*(W-L-R),y=n=>T+(hi-n)/(hi-lo)*(H-T-B),pts=rows.map(r=>[x(r.occurred_on),y(Number(r.weight_kg))]);
 const ticks=[0,1,2,3].map(i=>lo+(hi-lo)*i/3),mid=addDays(from,Math.round(span/2)),dates=span>=4?[from,mid,to]:from===to?[from]:[from,to];
 const labelAll=rows.length<=8;
 return '<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(pdT('體重曲線，單位公斤，共 '+rows.length+' 筆','Weight curve in kilograms, '+rows.length+' records'))+'">'+
  ticks.map(n=>'<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(n).toFixed(1)+'" y2="'+y(n).toFixed(1)+'" stroke="#d9dfda"/><text x="'+(L-6)+'" y="'+(y(n)+4).toFixed(1)+'" text-anchor="end">'+esc(n.toFixed(2))+'</text>').join('')+
  dates.map((d,i)=>'<text x="'+x(d).toFixed(1)+'" y="'+(H-10)+'" text-anchor="'+(dates.length===1?'middle':i===0?'start':i===dates.length-1?'end':'middle')+'">'+esc(d)+'</text>').join('')+
  (pts.length>1?'<polyline fill="none" stroke="#2f5a43" stroke-width="2" points="'+pts.map(p=>p.map(n=>n.toFixed(1)).join(',')).join(' ')+'"/>':'')+
  pts.map((p,i)=>'<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="3.5" fill="#2f5a43"/>'+(labelAll||i===0||i===pts.length-1?'<text class="v" x="'+p[0].toFixed(1)+'" y="'+(p[1]-8).toFixed(1)+'" text-anchor="'+(p[0]<L+20?'start':p[0]>W-R-20?'end':'middle')+'">'+esc(weightNumber(rows[i].weight_kg))+'</text>':'')).join('')+'</svg>';
}
const vrNone=()=>pdT('沒有紀錄','No record');
function vrWeightHtml(o){
 const rows=weightRecords().filter(r=>r.occurred_on>=o.from&&r.occurred_on<=o.to);if(!rows.length)return '<p>'+esc(vrNone())+'</p>';
 const diff=Number(rows.at(-1).weight_kg)-Number(rows[0].weight_kg);
 return '<div class="keep">'+vrWeightSvg(rows,o.from,o.to)+(rows.length>1?'<p>'+esc(pdT('第一筆到最後一筆：','First to last record: ')+(diff>0?'+':diff<0?'−':'')+weightNumber(Math.abs(diff))+' kg')+'</p>':'')+'</div>'+
  '<table><thead><tr><th class="d">'+esc(pdT('日期','Date'))+'</th><th class="n">'+esc(pdT('體重（kg）','Weight (kg)'))+'</th><th>'+esc(pdT('備註','Note'))+'</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+esc(r.occurred_on)+'</td><td>'+esc(weightNumber(r.weight_kg))+'</td><td>'+esc(r.note||'')+'</td></tr>').join('')+'</tbody></table>';
}
function vrDoseCell(list,date){
 if(!list.length)return '<td class="off">'+esc(pdT('未排定','Not scheduled'))+'</td>';
 const word={taken:pdT('已給','Given'),skipped:pdT('略過','Skipped'),none:date===localDate()?pdT('尚未記錄','Not logged yet'):vrNone()};
 return '<td>'+list.map(d=>{const at=d.state==='taken'&&d.log.given_at?new Date(d.log.given_at):null,on=at&&localDate(at),hm=at&&(on===date?'':shortMd(on)+' ')+String(at.getHours()).padStart(2,'0')+':'+String(at.getMinutes()).padStart(2,'0');
  return '<div class="'+d.state+'">'+esc((d.slot?d.slot+' ':'')+word[d.state])+(hm&&hm!==d.slot?'<small> '+esc(pdT('實際 ','at ')+hm)+'</small>':'')+(d.log?.note?'<small class="note">'+esc(d.log.note)+'</small>':'')+'</div>'}).join('')+'</td>';
}
function vrMedHtml(days){
 const meds=vrMedData(days);if(!meds.length)return '<p>'+esc(pdT('這段期間沒有排定的用藥，也沒有用藥紀錄。','No scheduled medication and no medication records in this period.'))+'</p>';
 const count=(x,s)=>x.all.filter(d=>d.state===s).length;let out='<ul>'+meds.map(x=>'<li><b>'+esc(x.m.name)+'</b>'+(x.m.dose?'｜'+esc(x.m.dose):'')+'｜'+esc(vrTr(medScheduleText(x.m)))+(x.m.instructions?'｜'+esc(x.m.instructions):'')+(x.m.active?'':'｜'+esc(pdT('已停用','Stopped')))+'<br><small>'+esc(pdT('已給 '+count(x,'taken')+'、略過 '+count(x,'skipped')+'、沒有紀錄 '+count(x,'none'),'Given '+count(x,'taken')+', skipped '+count(x,'skipped')+', no record '+count(x,'none')))+'</small></li>').join('')+'</ul><p><small>'+esc(pdT('排定時段依目前設定回推；期間內改過用藥時間的話，請以有紀錄的為準。「沒有紀錄」不代表沒有給藥。','Scheduled times follow the current settings. If they changed during this period, rely on the logged entries. “No record” does not mean the dose was missed.'))+'</small></p>';
 for(let i=0;i<meds.length;i+=VR_MED_COLS){const part=meds.slice(i,i+VR_MED_COLS);
  out+='<table class="med"><thead><tr><th class="d">'+esc(pdT('日期','Date'))+'</th>'+part.map(x=>'<th>'+esc(x.m.name)+'</th>').join('')+'</tr></thead><tbody>'+days.map(d=>'<tr><td>'+esc(d)+'</td>'+part.map(x=>vrDoseCell(x.byDay.get(d),d)).join('')+'</tr>').join('')+'</tbody></table>'}
 return out;
}
function vrTimelineHtml(days){
 const by=new Map();for(const r of observationRows())if(r.occurred_on>=days[0]&&r.occurred_on<=days.at(-1))(by.get(r.occurred_on)||by.set(r.occurred_on,[]).get(r.occurred_on)).push(r);
 let rows='',gap=[];const flush=()=>{if(gap.length)rows+='<tr class="gap"><td>'+esc(gap[0])+(gap.length>1?'<br>～ '+esc(gap.at(-1)):'')+'</td><td colspan="3">'+esc(vrNone())+(gap.length>1?esc(pdT('（'+gap.length+' 天）',' ('+gap.length+' days)')):'')+'</td></tr>';gap=[]};
 for(const d of days){const list=by.get(d);if(!list){gap.push(d);continue}flush();
  rows+=list.slice().reverse().map((r,i)=>'<tr><td>'+(i?'':esc(d))+'</td><td>'+esc(observationTime(r))+'</td><td>'+esc(vrObsLabel(r))+'</td><td>'+esc(vrObsText(r))+'</td></tr>').join('')}
 flush();
 return '<table class="tl"><thead><tr><th class="d">'+esc(pdT('日期','Date'))+'</th><th class="t">'+esc(pdT('時間','Time'))+'</th><th class="k">'+esc(pdT('項目','Item'))+'</th><th>'+esc(pdT('紀錄','Record'))+'</th></tr></thead><tbody>'+rows+'</tbody></table>';
}
function vrHealthHtml(o){
 const rows=owned('health_records').filter(h=>h.kind!=='weight'&&h.occurred_on>=o.from&&h.occurred_on<=o.to).sort((a,b)=>a.occurred_on.localeCompare(b.occurred_on));if(!rows.length)return '<p>'+esc(vrNone())+'</p>';
 return '<table><thead><tr><th class="d">'+esc(pdT('日期','Date'))+'</th><th class="k">'+esc(pdT('類型','Type'))+'</th><th>'+esc(pdT('內容','Details'))+'</th></tr></thead><tbody>'+rows.map(h=>'<tr><td>'+esc(h.occurred_on)+'</td><td>'+esc(vrTr(labelKind[h.kind]||'其他'))+'</td><td>'+esc([h.note,h.weight_kg?weightNumber(h.weight_kg)+' kg':'',h.clinic_name].filter(Boolean).join('｜'))+'</td></tr>').join('')+'</tbody></table>';
}
function vrPetHtml(p,o){
 const e=p.profile_details?.emergency||{},rows=[[pdT('種類','Species'),[p.species==='cat'?pdT('貓','Cat'):pdT('狗','Dog'),p.breed].filter(Boolean).join('・')],[pdT('性別','Sex'),[p.sex==='male'?pdT('公','Male'):p.sex==='female'?pdT('母','Female'):'',p.neutered===true?pdT('已結紮','Neutered'):p.neutered===false?pdT('未結紮','Not neutered'):''].filter(Boolean).join('・')],[pdT('年齡','Age'),vrTr(petAgeText(p)||'')],[pdT('生日','Birthday'),p.birthday||''],[pdT('過敏／不能吃','Allergies / must not eat'),p.allergies||'']];
 if(o.chip)rows.push([pdT('晶片號碼','Microchip'),p.microchip_no||e.chip||'']);
 if(o.contact)rows.push([pdT('聯絡人','Contact'),[e.contact_name,e.contact_phone].filter(Boolean).join(' ')],[pdT('常去的醫院','Usual clinic'),[e.clinic,e.clinic_phone].filter(Boolean).join(' ')]);
 return '<dl>'+rows.filter(r=>r[1]).map(([k,v])=>'<div><dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd></div>').join('')+'</dl>';
}
const VR_PARTS=[['weight',()=>pdT('體重曲線','Weight curve')],['meds',()=>pdT('逐日用藥表','Daily medication table')],['timeline',()=>pdT('觀察時間軸','Observation timeline')],['health',()=>pdT('就醫、疫苗與檢查','Vet visits, vaccines and tests')],['questions',()=>pdT('想問獸醫的事','Questions for the vet')]];
const VR_CSS='*{box-sizing:border-box}body{font-family:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif;color:#1f2b24;background:#fff;width:794px;max-width:100%;margin:0 auto;padding:40px;font-size:13px;line-height:1.55;overflow-wrap:anywhere;-webkit-print-color-adjust:exact;print-color-adjust:exact}h1{font-size:24px;margin:0;line-height:1.3}h2{font-size:17px;margin:24px 0 8px;padding-bottom:4px;border-bottom:2px solid #2f5a43;break-after:avoid;page-break-after:avoid}p{margin:6px 0}small{color:#4d5c53;font-size:11px}.note{display:block}.pre{white-space:pre-wrap}ul{padding-left:18px;margin:6px 0}dl{display:grid;grid-template-columns:1fr 1fr;gap:4px 20px;margin:12px 0 0}dl div{display:flex;gap:8px}dt{color:#4d5c53;flex:none}dd{margin:0;min-width:0}table{width:100%;border-collapse:collapse;margin:8px 0 14px;table-layout:fixed}thead{display:table-header-group}tr,figure,.keep{break-inside:avoid;page-break-inside:avoid}th,td{border:1px solid #c9d2cc;padding:4px 6px;text-align:left;vertical-align:top}th{background:#eef3ef}.d{width:92px}.t{width:56px}.k{width:96px}.n{width:110px}.off,.gap td,.none{color:#5d6b62}.taken{font-weight:600}svg{display:block;width:100%;height:auto}svg text{font-size:11px;fill:#4d5c53}svg .v{fill:#1f2b24;font-weight:600}.photos{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}figure img{display:block;width:100%;height:240px;object-fit:contain;background:#f4f6f4;border:1px solid #c9d2cc}figcaption{font-size:11px;padding-top:3px}footer{margin-top:22px;padding-top:8px;border-top:1px solid #c9d2cc}.bar{position:sticky;top:0;background:#fff;padding:8px 0 14px}.bar button{font:inherit;font-size:16px;font-weight:700;min-height:48px;width:100%;border:0;border-radius:12px;background:#2f5a43;color:#fff}@page{size:A4;margin:14mm;@bottom-right{content:counter(page) " / " counter(pages);font-size:9pt;color:#4d5c53}}@media print{body{width:auto;margin:0;padding:0}.bar{display:none}}';
/* photos: [{src,caption}] with src already a data: URL, so the finished file has no links to private storage. */
function vrHtml(p,o,photos,bar){
 const days=vrDays(o.from,o.to),questions=o.parts.includes('questions')?vqList(p):[],title=pdT('看診報告','Vet report')+'｜'+p.name,body={weight:()=>vrWeightHtml(o),meds:()=>vrMedHtml(days),timeline:()=>vrTimelineHtml(days),health:()=>vrHealthHtml(o),questions:()=>questions.length?'<ol>'+questions.map(q=>'<li>'+esc(q)+'</li>').join('')+'</ol>':''};
 return '\ufeff<!doctype html><html lang="'+(pdIsEn()?'en':'zh-Hant')+'"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'</title><style>'+VR_CSS+'</style></head><body>'+
  (bar?'<div class="bar"><button type="button" onclick="print()">'+esc(pdT('列印或存成 PDF','Print or save as PDF'))+'</button></div>':'')+
  '<header><h1>'+esc(title)+'</h1><p>'+esc(o.from+' ～ '+o.to+pdT('（'+days.length+' 天）',' ('+days.length+(days.length===1?' day)':' days)')))+' · '+esc(pdT('製作日期 ','Made on ')+localDate())+'</p>'+vrPetHtml(p,o)+'</header>'+
  (o.now?'<section><h2>'+esc(pdT('這次的狀況','What’s going on this time'))+'</h2><p class="pre">'+esc(o.now)+'</p></section>':'')+
  VR_PARTS.filter(([k])=>o.parts.includes(k)).map(([k,name])=>{const h=body[k]();return h?'<section data-part="'+k+'"><h2>'+esc(name())+'</h2>'+h+'</section>':''}).join('')+
  (photos.length?'<section data-part="photos"><h2>'+esc(pdT('照片','Photos'))+'</h2><div class="photos">'+photos.map(x=>'<figure><img alt="" src="'+esc(x.src)+'"><figcaption>'+esc(x.caption)+'</figcaption></figure>').join('')+'</div></section>':'')+
  '<footer><small>'+esc(pdT('本報告只整理飼主自己填寫的紀錄，不判斷正常或異常，也不提供診斷、用藥或劑量建議。沒有紀錄不代表正常。','This report only gathers what the owner logged. It does not judge what is normal and gives no diagnosis, medication or dosing advice. No record does not mean normal.'))+'</small></footer></body></html>';
}
/* Shrinks to 1000 px JPEG so 12 photos stay a reasonable size to print or send. */
async function vrPhotoData(m){
 const url=await photoUrlFor(m);if(!url)return null;let u=null;
 try{const res=await fetch(url);if(!res.ok)return null;u=URL.createObjectURL(await res.blob());const img=new Image();await new Promise((ok,bad)=>{img.onload=ok;img.onerror=()=>bad(Error('photo'));img.src=u});
  const k=Math.min(1,1000/Math.max(img.naturalWidth,img.naturalHeight)),c=document.createElement('canvas');c.width=Math.max(1,Math.round(img.naturalWidth*k));c.height=Math.max(1,Math.round(img.naturalHeight*k));const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(img,0,0,c.width,c.height);return c.toDataURL('image/jpeg',.82)}
 catch{return null}finally{if(u)URL.revokeObjectURL(u)}
}
const vrCaption=r=>r.occurred_on+' '+observationTime(r)+'｜'+vrObsLabel(r)+'｜'+vrObsText(r);
function vrAlive(sheet){if(!sheet?.isConnected||!shareSheetAlive(sheet))throw Error(pdT('帳號或毛孩已切換，請重新開啟看診準備包','The account or pet changed. Open the vet visit pack again'))}
function vrView(sheet,name){
 sheet.classList.toggle('vr-on',name!=='pack');for(const v of ['form','preview']){const e=sheet.querySelector('[data-vr-view='+v+']');if(e)e.hidden=v!==name}
 sheet.querySelector('.modal-top h3').textContent=name==='pack'?sheet._vrTitle:name==='form'?pdT('完整看診報告','Full vet report'):pdT('報告預覽','Report preview');sheet.scrollTop=0;
}
/* The text already typed under 【這次的狀況】 in the pack, without the empty prompts. */
function vrNow(text){const lines=String(text).split('\n'),i=lines.findIndex(l=>/^【(這次的狀況|What’s going on this time)】/.test(l));if(i<0)return '';const out=[];for(const l of lines.slice(i+1)){if(/^【/.test(l))break;if(l.trim()&&!/^•[^：:]*[：:]\s*$/.test(l))out.push(l.trim())}return out.join('\n')}
function vrPhotoList(sheet){
 const from=sheet.querySelector('#vr-from').value,to=sheet.querySelector('#vr-to').value,box=sheet.querySelector('[data-vr-photos]'),keep=new Set([...box.querySelectorAll('input:checked')].map(i=>i.value));
 const items=validDate(from)&&validDate(to)?vetObservationPhotos(from,to):[];
 box.innerHTML=items.length?'<div class="vr-grid">'+items.map(({m,r})=>'<label><input type="checkbox" value="'+esc(m.id)+'"'+(keep.has(m.id)?' checked':'')+'><img alt="" data-vr-thumb="'+esc(m.id)+'"><span>'+esc(shortMd(r.occurred_on)+' '+vrObsLabel(r))+'</span></label>').join('')+'</div>':'<p class="caption">'+esc(pdT('這段期間的觀察沒有附照片。','No photos are attached to observations in this period.'))+'</p>';
 vrPhotoCount(sheet);const run=sheet._vrThumbs=(sheet._vrThumbs||0)+1;
 (async()=>{for(const img of box.querySelectorAll('[data-vr-thumb]')){const url=await photoUrlFor(meta.state.media_assets.find(x=>x.id===img.dataset.vrThumb));if(run!==sheet._vrThumbs||!img.isConnected)return;if(url)img.src=url}})();
}
function vrPhotoCount(sheet){const n=sheet.querySelectorAll('[data-vr-photos] input:checked').length;sheet.querySelector('[data-vr-count]').textContent=pdT('已選 '+n+'／'+VR_MAX_PHOTOS+' 張',n+' of '+VR_MAX_PHOTOS+' chosen')}
function vrPeriod(sheet){const f=sheet.querySelector('#vr-from').value,t=sheet.querySelector('#vr-to').value;sheet.querySelectorAll('[data-vr=days]').forEach(b=>b.setAttribute('aria-pressed',String(t===localDate()&&f===addDays(t,1-Number(b.dataset.n)))));vrPhotoList(sheet)}
function vrOpen(sheet){
 vrAlive(sheet);if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error(pdT('雲端資料尚未讀取完成','Cloud data has not finished loading'));
 if(!sheet.querySelector('[data-vr-view=form]')){
  sheet._vrTitle=sheet.querySelector('.modal-top h3').textContent;const to=sheet.querySelector('#vet-to')?.value||localDate(),from=sheet.querySelector('#vet-from')?.value||addDays(to,-13);
  const check=(attr,label,on)=>'<label><input type="checkbox" '+attr+(on?' checked':'')+'> '+esc(label)+'</label>',view=pdEl('div','vr');view.dataset.vrView='form';
  view.innerHTML='<p class="caption">'+esc(pdT('把體重曲線、用藥表、觀察和照片排成一份 A4。只在這支手機產生，不會上傳。','Puts the weight curve, medication table, observations and photos into one A4 report. Made on this phone and not uploaded.'))+'</p>'+
   '<h4>'+esc(pdT('期間','Period'))+'</h4><div class="vr-days" role="group" aria-label="'+esc(pdT('期間','Period'))+'">'+[7,14,30,90].map(n=>'<button type="button" class="mini-button" data-vr="days" data-n="'+n+'">'+esc(pdT('近 '+n+' 天',n+' days'))+'</button>').join('')+'</div>'+
   '<div class="vr-two"><div><label class="field" for="vr-from">'+esc(pdT('從','From'))+'</label><input class="input" type="date" data-r29-date="" id="vr-from" max="'+localDate()+'" value="'+esc(from)+'"></div><div><label class="field" for="vr-to">'+esc(pdT('到','To'))+'</label><input class="input" type="date" data-r29-date="" id="vr-to" max="'+localDate()+'" value="'+esc(to)+'"></div></div>'+
   '<label class="field" for="vr-now">'+esc(pdT('這次的狀況（可略過）','What’s going on this time (optional)'))+'</label><textarea class="input" id="vr-now" rows="3" maxlength="1000">'+esc(vrNow(sheet.querySelector('#care-handoff-text').value))+'</textarea>'+
   '<h4>'+esc(pdT('要放哪些內容','What to include'))+'</h4><div class="vr-checks">'+VR_PARTS.map(([k,name])=>check('data-vr-part="'+k+'"',name(),true)).join('')+'</div>'+
   '<h4>'+esc(pdT('個人資料（預設不放）','Personal details (left out by default)'))+'</h4><div class="vr-checks">'+check('data-vr-chip',pdT('晶片號碼','Microchip number'))+check('data-vr-contact',pdT('聯絡人與醫院電話','Contact and clinic phone numbers'))+'</div>'+
   '<h4>'+esc(pdT('照片','Photos'))+' <small data-vr-count role="status"></small></h4><div data-vr-photos></div>'+
   '<div class="two-buttons vr-actions"><button type="button" class="button secondary" data-vr="pack">'+esc(pdT('返回','Back'))+'</button><button type="button" class="button" data-vr="preview">'+esc(pdT('看預覽','Preview'))+'</button></div>';
  sheet.append(view);const pv=pdEl('div','vr');pv.dataset.vrView='preview';pv.hidden=true;sheet.append(pv);
 }
 vrView(sheet,'form');vrPeriod(sheet);
}
function vrOptions(sheet){
 const o={from:sheet.querySelector('#vr-from').value,to:sheet.querySelector('#vr-to').value,now:sheet.querySelector('#vr-now').value.trim(),parts:[...sheet.querySelectorAll('[data-vr-part]:checked')].map(i=>i.dataset.vrPart),chip:sheet.querySelector('[data-vr-chip]').checked,contact:sheet.querySelector('[data-vr-contact]').checked,photos:[...sheet.querySelectorAll('[data-vr-photos] input:checked')].map(i=>i.value)};
 vrRange(o.from,o.to);if(!o.parts.length&&!o.photos.length&&!o.now)throw Error(pdT('請至少選一項內容','Choose at least one thing to include'));return o;
}
function vrDropUrl(sheet){if(sheet._customExportURL)URL.revokeObjectURL(sheet._customExportURL);sheet._customExportURL=null}
function vrFit(sheet){const box=sheet.querySelector('.vr-paper'),f=box?.querySelector('iframe'),d=f?.contentDocument;if(!d?.body||!box.clientWidth)return;const k=box.clientWidth/794*(box.classList.contains('big')?2:1),h=Math.ceil(d.documentElement.getBoundingClientRect().height);f.style.height=h+'px';f.style.transform='scale('+k+')';f.parentElement.style.height=Math.ceil(h*k)+'px';f.parentElement.style.width=Math.floor(794*k)+'px'}
async function vrPreview(sheet,button){
 vrAlive(sheet);const p=currentPet(),o=vrOptions(sheet),chosen=vetObservationPhotos(o.from,o.to).filter(x=>o.photos.includes(x.m.id)).reverse(),photos=[];let missing=0;
 button.disabled=true;try{for(const {m,r} of chosen){const src=await vrPhotoData(m);vrAlive(sheet);if(src)photos.push({src,caption:vrCaption(r)});else missing++}}finally{button.disabled=false}
 vrDropUrl(sheet);const url=sheet._customExportURL=URL.createObjectURL(new Blob([vrHtml(p,o,photos,true)],{type:'text/html;charset=utf-8'})),view=sheet.querySelector('[data-vr-view=preview]');
 view.innerHTML=(missing?'<p class="card-note" role="alert">'+esc(pdT('有 '+missing+' 張照片讀不到，沒有放進報告。',missing+' photo(s) could not be read and are not in the report.'))+'</p>':'')+
  '<button type="button" class="button outline wide" data-vr="zoom" aria-pressed="false">'+esc(pdT('放大預覽','Zoom in'))+'</button><div class="vr-paper" tabindex="0" role="region" aria-label="'+esc(pdT('報告內容','Report content'))+'"><div><iframe sandbox="allow-same-origin" title="'+esc(pdT('報告預覽','Report preview'))+'"></iframe></div></div>'+
  '<p class="smallprint">'+esc(pdT('按下後會開新頁，再按頁面上的「列印或存成 PDF」。沒有開新頁時，請改用「下載檔案」。','This opens a new page; tap “Print or save as PDF” there. If no page opens, use “Download file”.'))+'</p>'+
  '<a class="button outline wide" data-vr-out="file" href="'+url+'" download="PawDays_vet_report_'+esc(o.from)+'_'+esc(o.to)+'.html">'+esc(pdT('下載檔案','Download file'))+'</a>'+
  '<div class="two-buttons vr-actions"><button type="button" class="button secondary" data-vr="form">'+esc(pdT('返回修改','Back to edit'))+'</button><a class="button" data-vr-out="print" target="_blank" rel="noopener noreferrer" href="'+url+'">'+esc(pdT('列印或存成 PDF','Print or save as PDF'))+'</a></div>';
 vrView(sheet,'preview');const f=view.querySelector('iframe');f.onload=()=>vrFit(sheet);f.srcdoc=vrHtml(p,o,photos,false);
}
function vrButton(){const m=vrSheet(),ta=m?.querySelector('#care-handoff-text');if(!ta||!m.querySelector('[data-action=vetSummaryFilter]')||m.querySelector('[data-vr=open]'))return;
 const b=pdEl('button','button outline wide');b.type='button';b.dataset.vr='open';b.innerHTML=pdIc('book')+esc(pdT('做成完整報告','Make a full report'));(m.querySelector('[data-pd-vet-note]')||m.querySelector('[data-action=shareCareText]').parentElement).after(b)}
{const base=pdVetUi;pdVetUi=function(){base();vrButton()}}
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-vr]');if(!b)return;e.preventDefault();e.stopPropagation();const sheet=b.closest('.modal'),k=b.dataset.vr;
 (async()=>{if(k==='open')vrOpen(sheet);else if(k==='days'){const t=localDate();sheet.querySelector('#vr-to').value=t;sheet.querySelector('#vr-from').value=addDays(t,1-Number(b.dataset.n));vrPeriod(sheet)}
  else if(k==='preview')await vrPreview(sheet,b);else if(k==='zoom'){const on=sheet.querySelector('.vr-paper').classList.toggle('big');b.setAttribute('aria-pressed',String(on));b.textContent=on?pdT('縮回整頁寬度','Fit to width'):pdT('放大預覽','Zoom in');vrFit(sheet)}
  else{if(k==='form'){vrDropUrl(sheet);sheet.querySelector('[data-vr-view=preview]').replaceChildren()}vrView(sheet,k)}})().catch(err=>toast(err.message||String(err),'error'))},true);
document.addEventListener('change',e=>{const sheet=e.target.closest?.('.modal');if(!sheet||!e.target.closest('[data-vr-view=form]'))return;
 if(e.target.matches('#vr-from,#vr-to'))vrPeriod(sheet);
 else if(e.target.closest('[data-vr-photos]')){if(sheet.querySelectorAll('[data-vr-photos] input:checked').length>VR_MAX_PHOTOS){e.target.checked=false;toast(pdT('一份報告最多 '+VR_MAX_PHOTOS+' 張照片','A report holds up to '+VR_MAX_PHOTOS+' photos'),'error')}vrPhotoCount(sheet)}});
window.addEventListener('resize',()=>{const s=vrSheet();if(s?.querySelector('.vr-paper'))vrFit(s)});
(function(){const s=document.createElement('style');s.id='vr-css';s.textContent='.modal.vr-on>:not(.modal-top):not(.vr):not([data-draft-warning]){display:none!important}.vr[hidden]{display:none}.vr h4{font-size:16px;margin:18px 0 8px}.vr h4 small{font-weight:400;color:var(--muted)}.vr-days{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.vr-days .mini-button{min-height:44px;width:100%;margin:0;padding:4px}.vr-days [aria-pressed=true]{background:var(--action-bg);color:var(--action-ink)}.vr-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.vr-two .input{min-width:0;width:100%}.vr-checks{display:grid;gap:4px}.vr-checks label{display:flex;align-items:center;gap:10px;min-height:44px}.vr input[type=checkbox]{width:22px;height:22px;flex:none;margin:0}.vr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.vr-grid label{position:relative;display:block;min-height:44px}.vr-grid input{position:absolute;top:6px;left:6px}.vr-grid img{display:block;width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;background:var(--line)}.vr-grid span{display:block;font-size:12px;overflow-wrap:anywhere}.vr-actions{position:sticky;bottom:0;background:var(--paper);padding:8px 0 max(8px,env(safe-area-inset-bottom));z-index:2;box-shadow:0 40px 0 var(--paper)}.vr-actions>*{margin:0;min-height:48px}.vr .button.wide{margin:8px 0;min-height:48px}.vr a.button{text-decoration:none;display:flex;align-items:center;justify-content:center;text-align:center}.vr-paper{max-height:60vh;overflow:auto;border:1px solid var(--line);border-radius:10px;background:#fff;overscroll-behavior:contain}.vr-paper>div{overflow:hidden}.vr-paper iframe{border:0;width:794px;transform-origin:0 0;display:block;pointer-events:none}';document.head.append(s)})();
