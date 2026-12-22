/* Cycle 9: field-level, current-pet profile sharing. Never changes the saved profile. */
(()=>{
 'use strict';
 const {cv,html,input,select,check,button,value,checked,picked,bad,csv}=PawDaysWorkbench.helpers;
 const fields=[
  ['name','identity','名字','Name',p=>p.name],['species','identity','物種','Species',p=>p.species],['breed','identity','品種','Breed',p=>p.breed],['sex','identity','性別','Sex',p=>p.sex],
  ['birthday','dates','原生日','Saved birthday',p=>p.birthday],['joined','dates','到家日期','Joined date',p=>p.joined_on],['memorial','dates','紀念日期','Memorial date',p=>p.profile_details?.stopped_on],
  ['age','age','參考日年齡與來源','Age and evidence at reference date',()=>null],['neutered','health','結紮狀態','Neutering status',p=>p.neutered],['allergies','health','原過敏文字','Saved allergy text',p=>p.allergies],
  ['care','care','照護原備註','Saved care notes',p=>p.care_notes],['memo','memo','個人原備忘','Saved profile memo',p=>p.profile_details?.memo],
  ['clinic','contact','常去醫院','Usual clinic',p=>p.profile_details?.emergency?.clinic],['clinic_phone','contact','醫院電話','Clinic phone',p=>p.profile_details?.emergency?.clinic_phone],['contact_name','contact','聯絡人','Contact name',p=>p.profile_details?.emergency?.contact_name],['contact_phone','contact','聯絡電話','Contact phone',p=>p.profile_details?.emergency?.contact_phone],
  ['chip_profile','chip','晶片號碼','Microchip number',p=>petChips(p).list[0]],['chip_emergency','chip','另一個晶片號碼','Other microchip number',p=>petChips(p).list[1]]
 ];
 const present=v=>v!==null&&v!==undefined&&String(v).trim()!=='';
 const choices=[['identity','識別資料','Identity'],['dates','原始日期','Saved dates'],['age','有來源的年齡','Age with evidence'],['health','主人填的健康資料','Owner-entered health details'],['care','照護原文','Care instructions'],['memo','個人備忘','Profile memo'],['contact','電話與聯絡資料（私人）','Phone and contact details (private)'],['chip','晶片號碼（私人）','Microchip numbers (private)']];
 function age(p,reference){
  const stop=p.profile_details?.stopped_on,end=validDate(stop||'')&&stop<reference?stop:reference;
  let months=null,precision='',source='',reason='';
  if(validDate(p.birthday||'')){
   if(p.birthday>end)reason=cv('原生日晚於參考日，請核對原資料。','The saved birthday is after the reference date. Review the saved data.');
   else{const [y,m,d]=end.split('-').map(Number),[by,bm,bd]=p.birthday.split('-').map(Number);months=(y-by)*12+m-bm-(d<bd?1:0);precision='calendar_month';source=p.birthday;}
  }else{
   const e=p.profile_details?.age_estimate;
   if(e&&Number.isInteger(e.months)&&e.months>=0&&e.months<=1200&&['year','month'].includes(e.precision)&&validDate(e.as_of||'')&&e.as_of<=end){
    const [y,m,d]=end.split('-').map(Number),[ey,em,ed]=e.as_of.split('-').map(Number);months=e.months+(y-ey)*12+m-em-(d<ed?1:0);precision='estimated_'+e.precision;source=e.as_of;
   }else reason=cv('沒有可用的原生日或更早年齡估計，不推算生日。','No usable saved birthday or earlier age estimate. No birthday is inferred.');
  }
  if(months!==null&&months<0){months=null;reason=cv('沒有可用的參考年齡。','No usable age at this reference date.');}
  const approximate=precision.startsWith('estimated_');
  let text=reason;
  if(months!==null){const years=Math.floor(months/12),rest=months%12;const en=precision==='estimated_year'?(years===0?'under 1 year':years+' '+(years===1?'year':'years')):[years?years+' '+(years===1?'year':'years'):'',rest||!years?rest+' '+(rest===1?'month':'months'):''].filter(Boolean).join(', ');text=(approximate?cv('約','About '):'')+cv((years?years+'歲':'')+(rest||!years?rest+'個月':''),en);}
  return {text,months,precision:precision||'unknown',source_date:source||null,reference_date:end,approximate,reason};
 }
 function label(f){return cv(f[2],f[3]);}
 function draft(u){
  const reference=value(u,'reference');if(!validDate(reference)||reference< '1900-01-01'||reference>localDate())bad('reference','請選1900年起、今天或之前的有效參考日期。','Choose a valid reference date from 1900 through today.');
  const selected=new Set(picked(u,'section'));if(!selected.size)bad('section','請至少選擇一種資料。','Choose at least one section.');
  const p=u.data.pet,ageResult=age(p,reference),query=value(u,'query').normalize('NFKC').toLowerCase();
  let rows=[],omitted=[];
  for(const f of fields){
   if(!selected.has(f[1])){omitted.push({field:label(f),reason:cv('未選擇此類資料','Section not selected')});continue;}
   let raw=f[0]==='age'?ageResult.months:f[4](p),shown=raw,state='provided',extra={};
   if(f[0]==='age'){shown=ageResult.text;state=raw===null?'unknown':'provided';extra={precision:ageResult.precision,source_date:ageResult.source_date,reference_date:ageResult.reference_date};}
   else if(f[0]==='species'&&['cat','dog'].includes(raw))shown=raw==='cat'?cv('貓','Cat'):cv('狗','Dog');
   else if(f[0]==='sex'&&['male','female'].includes(raw))shown=raw==='male'?cv('公','Male'):cv('母','Female');
   else if(f[0]==='neutered'){if(raw===true)shown=cv('已結紮','Yes');else if(raw===false)shown=cv('未結紮','No');else{raw=null;shown=cv('未填','Not provided');state='unknown';}}
   else if(!present(raw)){raw=null;shown=cv('未填','Not provided');state='unknown';}
   else if(['birthday','joined','memorial'].includes(f[0])&&!validDate(String(raw))){shown=String(raw);state='review_date';}
   else if(f[1]==='chip'&&petChips(p).list.length>1){shown=raw+cv('（待確認）',' (unconfirmed)');state='review_chip';}
   if(f[0]==='chip_emergency'&&raw===null||state==='unknown'&&!checked(u,'empty'))continue;
   if(query&&!([label(f),String(raw??''),String(shown??'')].join('\n').normalize('NFKC').toLowerCase().includes(query)))continue;
   rows.push({section:f[1],field:label(f),value:String(shown??''),raw_value:raw,state,...extra,...(checked(u,'sources')?{source_key:f[0]}:{})});
  }
  const note=value(u,'message');if(note.length>1000)bad('message','分享留言請在1000字內。','Keep the draft message within 1,000 characters.');
  if(checked(u,'message-included')&&note&&(!query||note.normalize('NFKC').toLowerCase().includes(query)))rows.push({section:'message',field:cv('這次的分享留言','Message for this share'),value:note,raw_value:note,state:'draft',...(checked(u,'sources')?{source_key:'unsaved_message'}:{})});
  const order=value(u,'order'),sequence=order==='care'?['care','health','identity','age','dates','memo','contact','chip','message']:order==='contact'?['contact','identity','chip','health','care','age','dates','memo','message']:['identity','dates','age','health','care','memo','contact','chip','message'];
  rows.sort((a,b)=>sequence.indexOf(a.section)-sequence.indexOf(b.section));
  return {rows,omitted,reference,age:ageResult,sections:[...selected]};
 }
 const group={id:'profilepack',formats:['txt','csv','json','html'],title:['私人欄位分享稿','Private profile sharing draft'],
  fields(){return '<p>'+html(cv('這是欄位層級的分享稿，不是原有完整看診包或備份。電話、晶片、照護及健康原文預設不分享；先選內容再檢查預覽，檔案只由你點選下載。','This is a field-level sharing draft, separate from the full vet pack or backup. Phone, microchip, care and health text are private by default. Select fields, review the preview, then tap to download.'))+'</p><div class="wb-actions">'+button('preset-basic','基本識別','Basic identity')+button('preset-care','照顧者稿','Caregiver draft')+button('preset-vet','就醫資料稿','Vet details draft')+'</div><fieldset><legend>'+html(cv('明確選擇分享範圍','Choose what to share'))+'</legend>'+choices.map(([k,z,e])=>check('section',z,e,['identity','dates','age'].includes(k),'value="'+k+'"')).join('')+'</fieldset>'+input('reference','年齡參考日','Age reference date',localDate(),'date')+select('order','內容順序','Section order',[['identity','識別資料在前','Identity first'],['care','照護資料在前','Care instructions first'],['contact','聯絡資料在前','Contact details first']])+input('query','僅分享符合文字的已選欄位','Share matching selected fields only','','search','maxlength="200"')+check('empty','列出已選但未填的欄位','Show selected fields that are not provided')+check('sources','檔案附上欄位來源標記','Include field-source keys in files')+'<label class="field" for="wb-profile-message">'+html(cv('這次的分享留言（不存回資料）','Message for this share (not saved to records)'))+'</label><textarea id="wb-profile-message" class="input" name="wb_message" data-wb-input="message" rows="3" maxlength="1000"></textarea>'+check('message-included','包含這次的分享留言','Include this draft message');},
  action(u,key){const presets={'preset-basic':['identity','dates','age'],'preset-care':['identity','age','health','care'],'preset-vet':['identity','dates','age','health']};if(presets[key])for(const n of u.form.querySelectorAll('[data-wb-input=section]'))n.checked=presets[key].includes(n.value);},
  build(u){const result=draft(u),headers=['section','field','value','state',...(checked(u,'sources')?['source_key']:[])],data=result.rows.map(r=>headers.map(h=>r[h]??''));
   const text=[cv('PawDays 私人欄位分享稿','PawDays private profile sharing draft'),cv('年齡參考日：','Age reference date: ')+result.reference,...result.rows.map(r=>r.field+': '+r.value),cv('唯讀分享快照；不會更新原資料，不是可還原備份。','Read-only sharing snapshot; original records are unchanged. Not a restorable backup.')].join('\n');
   const report={schema:'pawdays-profile-sharing-draft',version:1,created_at:new Date().toISOString(),reference_date:result.reference,selected_sections:result.sections,fields:result.rows,omitted_fields:result.omitted,notice:'Only selected matching fields are shared. Omitted fields contain labels only. This is not a backup, diagnosis or verified medical report.'};
   const document='<!doctype html><html lang="'+(currentLocale?.()==='zh-TW'?'zh-Hant':'en')+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PawDays profile draft</title><style>body{font-family:system-ui,sans-serif;max-width:44rem;margin:2rem auto;padding:1rem;color:#17271f;background:#fff}dt{font-weight:700;margin-top:1rem}dd{margin:.25rem 0;white-space:pre-wrap;overflow-wrap:anywhere}footer{margin-top:2rem}</style><body><h1>'+html(cv('私人欄位分享稿','Private profile sharing draft'))+'</h1><p>'+html(cv('參考日期：','Reference date: ')+result.reference)+'</p><dl>'+result.rows.map(r=>'<dt>'+html(r.field)+'</dt><dd>'+html(r.value)+'</dd>').join('')+'</dl><footer>'+html(cv('主人選擇的原資料與這次留言；不是醫療報告，也不會更新原紀錄。','Owner-selected saved details and draft message; not a medical report. Original records are unchanged.'))+'</footer></body></html>';
   const states={provided:cv('已填','Provided'),unknown:cv('未填或未知','Not provided or unknown'),review_date:cv('請核對原日期','Review the saved date'),review_chip:cv('兩個號碼不同，待確認','Two numbers differ; unconfirmed'),draft:cv('這次留言','Draft message')};
   return {note:cv('分享 '+result.rows.length+' 個欄位。未選的電話、晶片或備註不會因搜尋而被加入。年齡保留精度與來源，不建立假的生日。','Sharing '+result.rows.length+' fields. Search never adds unselected phone, microchip or note fields. Age keeps its evidence and precision; no birthday is invented.'),sections:[[cv('實際分享內容','Fields that will be shared'),[cv('欄位','Field'),cv('內容','Value'),cv('狀態','State')],result.rows.map(r=>[r.field,r.value,states[r.state]])],[cv('隱藏範圍檢查（不顯示原值）','Omitted-field review (values are never shown)'),[cv('欄位','Field'),cv('原因','Reason')],result.omitted.map(r=>[r.field,r.reason])]],files:result.rows.length?{txt:{type:'text/plain;charset=utf-8',text},csv:{type:'text/csv;charset=utf-8',text:csv(headers,data)},json:{type:'application/json',text:JSON.stringify(report,null,2)},html:{type:'text/html;charset=utf-8',text:document}}:{}};}
 };
 PawDaysWorkbench.register(group);
})();
