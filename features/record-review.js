/* PD-05-08, PD-06-04, PD-06-08, PD-08-05, PD-14-04, PD-15-05,
   PD-16-01, PD-16-02, PD-16-03, PD-16-04, PD-16-06,
   PD-12-05, PD-12-06, PD-22-01, PD-22-02, PD-22-03, PD-22-05.
   Read-only record review. No database writes, uploads, clinical assessment or restore. */
const PawDaysRecordReview = (() => {
  'use strict';
  let BASE = 'TWD'; // fund currency of the reviewed pet (profile_details.currency); amounts are never converted
  const SOURCES = [
    ['observations', 'health_observations', '日常觀察', 'Observations'],
    ['health', 'health_records', '健康與體重', 'Health and weight'],
    ['medication', 'medication_logs', '實際用藥紀錄', 'Medication logs'],
    ['activity', 'walk_sessions', '活動', 'Activities'],
    ['fund', 'fund_transactions', '基金收支', 'Fund transactions'],
    ['diary', 'diary_entries', '日記', 'Journal']
  ];
  const KINDS = [['appetite','食慾','Appetite'],['water','喝水','Water'],['stool','便便','Stool'],['urine','尿尿','Urine'],['vomit','嘔吐','Vomiting'],['energy','精神','Energy']];
  const KNOWN_STATUS={appetite:['finished','left','refused'],water:['usual','less','more','none'],stool:['formed','soft','liquid','hard','none'],urine:['usual','less','more','none'],vomit:['happened','none'],energy:['usual','lively','tired']};
  const MAX_ROWS = 10000, MAX_DAYS = 366, MAX_BYTES = 2 * 1024 * 1024, PAGE = 20;
  const cv = (zh,en) => typeof uiCopy === 'function' ? uiCopy(zh,en) : zh;
  const text = value => value == null || typeof value === 'object' || typeof value === 'function' ? '' : String(value);
  const escHTML = value => text(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const sourceName = key => { const s=SOURCES.find(s=>s[0]===key); return s?cv(s[2],s[3]):cv('其他','Other'); };
  const kindName = key => { const k=KINDS.find(k=>k[0]===key);return k?cv(k[1],k[2]):cv('其他','Other'); };
  const numberText = n => Number.isFinite(n)?n.toLocaleString('en-US',{maximumFractionDigits:6}):cv('未提供','Not provided');
  function validDay(value){
    if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return false;
    const d=new Date(value+'T12:00:00Z');return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===value&&value>='1900-01-01'&&value<='2199-12-31';
  }
  const dayNumber = day => Date.parse(day+'T12:00:00Z')/86400000;
  const shift = (day,n) => new Date(Date.parse(day+'T12:00:00Z')+n*86400000).toISOString().slice(0,10);
  const localDay = () => typeof localDate==='function'?localDate():new Date().toISOString().slice(0,10);
  function invalid(zh,en,fields){const error=Error(cv(zh,en));error.reviewFields=fields;return error;}
  function decimal(value,integer=false){
    if(typeof value!=='number'&&typeof value!=='string')return null;
    const raw=String(value).trim();if(!/^\d+(?:\.\d+)?$/.test(raw))return null;
    const n=Number(raw),fraction=(raw.split('.')[1]||'').replace(/0+$/,'');
    return Number.isFinite(n)&&n>=0&&n<=Number.MAX_SAFE_INTEGER&&!(n===0&&/[1-9]/.test(raw))&&fraction.length<=6&&(!integer||Number.isSafeInteger(n))?n:null;
  }
  function filters(value){
    const from=text(value.from),to=text(value.to),sources=Array.isArray(value.sources)?[...new Set(value.sources)]:[];
    if(!validDay(from)||!validDay(to)||from<'1990-01-01'||to>localDay()||from>to)throw invalid('請填入 1990 年起、今天以前且先後正確的起訖日期。','Enter a valid date range from 1990 through today, with the start before the end.',['review_from','review_to']);
    if(dayNumber(to)-dayNumber(from)+1>MAX_DAYS)throw invalid('一次最多整理 366 天，請縮短日期範圍。','Review up to 366 days at a time. Choose a shorter range.',['review_from','review_to']);
    if(!sources.length||sources.some(k=>!SOURCES.some(s=>s[0]===k)))throw invalid('請至少選取一種可整理的紀錄。','Select at least one record type.',['review_source']);
    return {from,to,sources:SOURCES.map(s=>s[0]).filter(k=>sources.includes(k))};
  }
  function identity(){
    if(typeof meta==='undefined'||typeof currentPet!=='function')throw Error(cv('請先開啟毛孩紀錄。','Open a pet’s records first.'));
    const p=currentPet();if(!p)throw Error(cv('請先選擇毛孩。','Select a pet first.'));
    return JSON.stringify([meta.mode,meta.user?.id||null,p.id,p.owner_id||null]);
  }
  function snapshot(){
    if(typeof csvExportReady==='function')csvExportReady();
    if(meta.busy)throw Error(cv('目前仍在儲存資料，請完成後更新預覽。','Records are still being saved. Update the preview after saving finishes.'));
    const scope=identity(),p=currentPet(),owner=meta.mode==='cloud'?meta.user?.id:null;BASE=typeof petCurrency==='function'?petCurrency(p):'TWD';
    if(meta.mode==='cloud'&&(!owner||p.owner_id&&p.owner_id!==owner))throw Error(cv('這份整理報告目前限主照顧者產生；共享紀錄仍可由原入口查看。','Only the primary carer can create this report. Shared records remain available in their usual views.'));
    const rows=[],issues=[],seen=new Map(),meds=new Map();
    if(meta.state.medications!=null&&!Array.isArray(meta.state.medications))throw Error(cv('用藥來源格式需要核對，請先保存完整備份或原始資料救援檔。','The medication source has an invalid format. Save a full backup or the original recovery file first.'));
    for(const m of meta.state.medications||[])if(m&&m.pet_id===p.id&&(!owner||!m.owner_id||m.owner_id===owner))meds.set(m.id,m);
    const issue=(code,type,day,key='')=>issues.push({code,type,day:validDay(day)?day:'',key});
    for(const [type,table] of SOURCES){
      if(meta.state[table]!=null&&!Array.isArray(meta.state[table]))throw Error(cv('紀錄來源格式需要核對，沒有產生檔案；請先保存原始資料救援檔。','A record source has an invalid format. No file was created. Save the original recovery file first.'));
      for(const [index,raw] of (meta.state[table]||[]).entries()){
        if(!raw||typeof raw!=='object')continue;
        const med=type==='medication'?meds.get(raw.medication_id):null;
        if(raw.pet_id!==p.id&&!(type==='medication'&&!raw.pet_id&&med))continue;
        if(type==='observations'&&raw.withdrawn_at!=null)continue; // H25: withdrawn observations stay out of the review and its exports
        if(owner&&raw.owner_id&&raw.owner_id!==owner){issue('scope',type,'');continue;}
        const id=text(raw.id)||'missing-'+index,base=type+':'+id,n=seen.get(base)||0;seen.set(base,n+1);
        const key=base+':'+n;
        if(!raw.id)issue('missing-id',type,raw.occurred_on,key);
        if(n)issue('duplicate',type,raw.occurred_on,key);
        let day=text(type==='medication'?raw.dose_on:raw.occurred_on);
        if(type==='activity'&&!validDay(day)&&Number.isFinite(Date.parse(raw.started_at)))day=localDate(new Date(raw.started_at));
        if(!validDay(day))issue('date',type,day,key);
        let note=text(raw.note),category='',brand='';
        if(type==='fund'&&typeof fundParts==='function'){const f=fundParts(raw);category=text(typeof dataLabel==='function'?dataLabel(f.cat):f.cat);note=text(f.note);}
        if(typeof noteForLocale==='function')note=noteForLocale(note);
        if(type==='observations'&&typeof foodBrandParts==='function'){const f=foodBrandParts(raw);brand=text(f.brand);note=text(typeof waterDrank==='function'&&waterDrank(raw)?observationAttributes(raw).note:f.note);}
        const row={key,type,day:validDay(day)?day:'',kind:text(raw.kind),status:text(raw.status),note,category,brand,food:text(raw.food_type),
          unit:text(raw.unit),quantity:decimal(raw.amount),quantityRaw:text(raw.amount),events:decimal(raw.event_count,true),eventsRaw:text(raw.event_count),
          drank:type==='observations'&&typeof waterDrank==='function'&&waterDrank(raw),weight:null,minor:null,currency:type==='fund'?text(Object.hasOwn(raw,'record_currency')?raw.record_currency:raw.currency||raw.currency_code||'unknown').toUpperCase():'',duration:null,
          fundWithdrawnAt:type==='fund'?text(raw.record_withdrawn_at):'',
          scheduled:text(raw.dose_time),given:text(raw.given_at),started:text(raw.started_at),created:text(raw.created_at),
          clinic:text(raw.clinic_name),name:type==='medication'?text(med?.name):'',
          recorder:text(raw.recorded_by_name||raw.recorder_name)||(owner&&raw.recorded_by===owner?cv('本人','You'):''),
          version:text(raw.revision||raw.updated_at)};
        if(type==='health'&&(raw.kind==='weight'||raw.weight_kg!=null)){
          const value=raw.weight_kg??raw.value,v=decimal(value),fraction=(String(value).split('.')[1]||'').slice(2).replace(/0/g,'');
          if(v==null||v<=0||v>=500||fraction)issue('weight',type,day,key);else row.weight=v;
        }
        if(type==='activity'){row.duration=decimal(raw.duration_seconds,true);if(row.duration==null)issue('duration',type,day,key);row.kind=raw.activity_type==='play'?'play':'walk';}
        if(type==='fund'){row.minor=decimal(raw.amount_minor,true);if(row.minor==null||!['deposit','expense'].includes(row.kind))issue('money',type,day,key);if(!['TWD','USD'].includes(row.currency))issue('currency',type,day,key);}
        if(type==='medication'){
          if(!med)issue('medication-parent',type,day,key);
          if(row.given&&!Number.isFinite(Date.parse(row.given)))issue('actual-time',type,day,key);
        }
        if(type==='observations'){
          if(!KINDS.some(k=>k[0]===row.kind))issue('observation-kind',type,day,key);
          if(![...(KNOWN_STATUS[row.kind]||[]),'unknown','unobserved'].includes(row.status))issue('observation-status',type,day,key);
          if(raw.amount!=null&&(row.quantity==null||!row.unit))issue('quantity',type,day,key);
          if(raw.event_count!=null&&row.events==null)issue('event-count',type,day,key);
        }
        rows.push(row);
        if(rows.length>MAX_ROWS)throw Error(cv('這隻毛孩的紀錄超過本次整理上限，請使用原有分類匯出或完整備份。','This pet has more records than this review supports. Use the existing category export or full backup.'));
      }
    }
    rows.sort((a,b)=>b.day.localeCompare(a.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key));
    const result={scope,pet:{name:text(p.name),species:text(p.species)},rows,issues,observationsAvailable:typeof observationsReady==='function'?observationsReady():true};
    result.fingerprint=JSON.stringify(result);return result;
  }
  const within = (rows,from,to,sources) => rows.filter(r=>r.day&&r.day>=from&&r.day<=to&&sources.includes(r.type));
  const known = row => (KNOWN_STATUS[row.kind]||[]).includes(row.status);
  function coverage(rows,from,to){
    const map=new Map();for(const r of rows.filter(r=>r.type==='observations')){const key=r.day+':'+r.kind,list=map.get(key)||[];list.push(r);map.set(key,list);}
    const days=[];
    for(let d=from;d<=to;d=shift(d,1)){
      const kinds=KINDS.map(([kind])=>{const values=map.get(d+':'+kind)||[];return {kind,known:values.filter(known).length,uncertain:values.filter(r=>!known(r)).length};});
      days.push({day:d,kinds,missing:kinds.filter(k=>!k.known).map(k=>k.kind)});
    }
    return days;
  }
  function weightStats(rows){
    const values=rows.filter(r=>r.type==='health'&&r.weight!=null).slice().sort((a,b)=>a.day.localeCompare(b.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key));
    return {count:values.length,first:values[0]||null,last:values.at(-1)||null,min:values.length?Math.min(...values.map(r=>r.weight)):null,max:values.length?Math.max(...values.map(r=>r.weight)):null};
  }
  function activityStats(rows){
    return ['walk','play'].map(kind=>{const rs=rows.filter(r=>r.type==='activity'&&r.kind===kind),valid=rs.filter(r=>r.duration!=null);return {kind,count:rs.length,unknown:rs.length-valid.length,seconds:valid.reduce((n,r)=>n+BigInt(r.duration),0n).toString()};});
  }
  function fundStats(rows){
    const rs=rows.filter(r=>r.type==='fund'&&!r.fundWithdrawnAt),good=rs.filter(r=>r.currency===BASE&&r.minor!=null&&['deposit','expense'].includes(r.kind));
    const sum=kind=>good.filter(r=>r.kind===kind).reduce((n,r)=>n+BigInt(r.minor),0n);
    return {deposit:sum('deposit').toString(),expense:sum('expense').toString(),net:(sum('deposit')-sum('expense')).toString(),unknown:rs.filter(r=>r.minor==null||!['deposit','expense'].includes(r.kind)||!['TWD','USD'].includes(r.currency)).length,otherCurrency:rs.filter(r=>['TWD','USD'].includes(r.currency)&&r.currency!==BASE).length};
  }
  function categoryStats(rows){
    const groups=new Map();for(const r of rows.filter(r=>r.type==='fund'&&!r.fundWithdrawnAt&&r.kind==='expense'&&r.currency===BASE&&r.minor!=null)){
      const key=r.category||cv('未分類','Uncategorized'),g=groups.get(key)||{category:key,minor:0n,count:0};g.minor+=BigInt(r.minor);g.count++;groups.set(key,g);
    }
    return [...groups.values()].map(g=>({...g,minor:g.minor.toString()})).sort((a,b)=>BigInt(a.minor)>BigInt(b.minor)?-1:BigInt(a.minor)<BigInt(b.minor)?1:a.category.localeCompare(b.category));
  }
  function observationStats(rows){
    const rs=rows.filter(r=>r.type==='observations');
    return KINDS.map(([kind])=>{const list=rs.filter(r=>r.kind===kind),quantities=new Map();for(const r of list.filter(known)){
      if(r.quantity==null||!r.unit)continue;const key=JSON.stringify([r.unit,r.food,r.brand]),q=quantities.get(key)||{unit:r.unit,food:r.food,brand:r.brand,amount:0,count:0};q.amount+=r.quantity;q.count++;quantities.set(key,q);
    }return {kind,records:list.length,known:list.filter(known).length,uncertain:list.filter(r=>!known(r)).length,days:new Set(list.filter(known).map(r=>r.day)).size,quantities:[...quantities.values()]};});
  }
  function analyze(s,f){
    f=filters(f);
    if(s.observationsAvailable===false&&f.sources.includes('observations'))throw Error(cv('日常觀察來源尚未完整提供，請先重新同步或取消這個來源。','Observation data is unavailable. Sync again or deselect that source.'));
    const n=dayNumber(f.to)-dayNumber(f.from)+1,previous={from:shift(f.from,-n),to:shift(f.from,-1)},rows=within(s.rows,f.from,f.to,f.sources),prior=within(s.rows,previous.from,previous.to,f.sources);
    return {filters:f,previous,rows,prior,coverage:coverage(rows,f.from,f.to),observations:[observationStats(rows),observationStats(prior)],weights:[weightStats(rows),weightStats(prior)],activities:[activityStats(rows),activityStats(prior)],funds:[fundStats(rows),fundStats(prior)],categories:[categoryStats(rows),categoryStats(prior)]};
  }
  function money(value){const n=BigInt(value),abs=n<0n?-n:n;return (n<0n?'−':'')+(BASE==='USD'?'US$':'NT$')+(abs/100n).toLocaleString('en-US')+'.'+String(abs%100n).padStart(2,'0');}
  function duration(value){const n=BigInt(value);return String(n/60n)+cv(' 分 ',' min ')+String(n%60n)+cv(' 秒',' sec');}
  function statusName(row){
    if(row.type==='medication')return row.status==='taken'?cv('已給','Given'):row.status==='skipped'?cv('略過','Skipped'):cv('未確認','Unconfirmed');
    if(row.type==='fund')return row.kind==='deposit'?cv('存入','Deposit'):row.kind==='expense'?cv('支出','Expense'):cv('未確認','Unconfirmed');
    if(row.type==='observations'){
      if(row.drank)return cv('有喝水','Drank');
      const en={finished:'Finished',left:'Some left',refused:'Did not eat',usual:'As usual',less:'Less than usual',more:'More than usual',none:'Explicitly none',unobserved:'Not observed',unknown:'Uncertain',formed:'Formed',soft:'Soft',liquid:'Liquid',hard:'Hard',happened:'Observed',lively:'Lively',tired:'Tired'};
      const zh=typeof OBSERVATIONS!=='undefined'?OBSERVATIONS[row.kind]?.choices.find(c=>c[0]===row.status)?.[1]:null;
      return cv(zh||'未確認',en[row.status]||'Unconfirmed');
    }
    return '';
  }
  const privacyDefaults=()=>({notes:false,names:false,clinic:false,recorder:false});
  function project(row,privacy){
    const value=row.type==='activity'?row.duration:row.type==='health'?row.weight:row.quantity??row.events;
    return {type:sourceName(row.type),date:row.day,item:row.type==='observations'?kindName(row.kind):row.type==='medication'?(privacy.names&&row.name?row.name:cv('用藥紀錄','Medication log')):row.type==='activity'?(row.kind==='play'?cv('玩耍','Play'):cv('散步','Walk')):row.type==='fund'?(row.kind==='deposit'?cv('基金存入','Fund deposit'):row.category||cv('未分類','Uncategorized')):sourceName(row.type),
      status:row.type==='fund'&&row.fundWithdrawnAt?cv('已撤回','Withdrawn'):statusName(row),value:value??'',unit:row.type==='activity'?cv('秒','seconds'):row.type==='health'&&row.weight!=null?'kg':row.quantity!=null?row.unit:row.events!=null?cv('次','events'):'',amount_minor:row.type==='fund'?(row.minor??''):'',currency:row.type==='fund'?(row.currency==='UNKNOWN'?'unknown':row.currency):'',scheduled_time:row.scheduled,actual_time:row.given,original_time:row.started,
      note:privacy.notes?row.note:'',clinic:privacy.clinic?row.clinic:'',recorder:privacy.recorder?row.recorder:'',original_kind:row.kind,original_status:row.status,food_type:row.food,food_brand:row.brand};
  }
  function csvCell(value){
    let raw=text(value);if(typeof value!=='number'&&/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(raw))raw="'"+raw;
    return '"'+raw.replace(/"/g,'""')+'"';
  }
  function csv(rows,privacy){
    const headers=[['類別','Type'],['日期','Date'],['項目','Item'],['狀態','Status'],['數值','Value'],['單位','Unit'],['金額','Amount'],['金額最小單位','Amount in minor units'],['幣別','Currency'],['預定時段','Scheduled slot'],['實際給藥時間','Actual medication time'],['原始活動時間','Original activity time'],['備註','Note'],['院所','Clinic'],['記錄者','Recorder'],['原始類型','Original kind'],['原始狀態','Original status'],['食物','Food'],['品牌','Brand']].map(([zh,en])=>cv(zh,en));
    // Give an amount only for a known currency; unknown ones keep the raw minor units.
    const amount=r=>r.type==='fund'&&r.minor!=null&&['TWD','USD'].includes(r.currency)?r.minor/100:'';
    const cells=r=>Object.entries(project(r,privacy)).flatMap(([key,value])=>key==='amount_minor'?[amount(r),value]:[value]);
    return '\ufeff'+[headers,...rows.map(cells)].map(row=>row.map(csvCell).join(',')).join('\r\n')+'\r\n';
  }
  function json(s,f,rows,privacy){return JSON.stringify({schema:'pawdays-record-review',version:1,generated_at:new Date().toISOString(),pet:s.pet,period:{from:f.from,to:f.to},included_sources:f.sources,privacy,notice:cv('這是選取紀錄的整理檔，不含照片或文件原檔，也不能用於還原。','Selected records only. Photo and document files are not included. This file cannot restore a backup.'),records:rows.map(r=>project(r,privacy))},null,2);}
  function presetKey(){return 'pawdays-record-review-presets:'+identity();}
  function readPresets(){
    const raw=localStorage.getItem(presetKey());if(raw==null)return {raw:null,items:[]};
    let data;try{data=JSON.parse(raw)}catch{throw Error(cv('範本資料讀取異常，原始範本保留，請先重新開啟。','The saved presets could not be read. They have been kept unchanged. Reopen this view.'));}
    const object=v=>v&&typeof v==='object'&&!Array.isArray(v);
    if(!object(data)||data.version!==1||Object.keys(data).some(k=>!['version','items'].includes(k))||!Array.isArray(data.items)||data.items.length>8)throw Error(cv('範本格式不相容，沒有覆寫。','The preset format is incompatible and was not overwritten.'));
    const names=new Set();
    for(const p of data.items){
      if(!object(p)||Object.keys(p).some(k=>!['name','range','from','to','sources','privacy'].includes(k))||typeof p.name!=='string'||!p.name.trim()||p.name.length>40||!['7','30','custom'].includes(p.range)||!validDay(p.from)||!validDay(p.to)||p.from>p.to||dayNumber(p.to)-dayNumber(p.from)>=MAX_DAYS||!Array.isArray(p.sources)||!p.sources.length||p.sources.length>6||new Set(p.sources).size!==p.sources.length||p.sources.some(k=>!SOURCES.some(s=>s[0]===k))||!object(p.privacy)||Object.keys(p.privacy).some(k=>!Object.hasOwn(privacyDefaults(),k))||Object.keys(privacyDefaults()).some(k=>typeof p.privacy[k]!=='boolean'))throw Error(cv('範本內容不完整，沒有覆寫。','A saved preset is incomplete and was not overwritten.'));
      const name=p.name.normalize('NFKC').toLowerCase();if(names.has(name))throw Error(cv('範本名稱重複，沒有覆寫。','Duplicate preset names were not overwritten.'));names.add(name);
    }
    return {raw,items:data.items};
  }
  // UI is installed from the same exact source block embedded by sync_record_review.cjs.
  let ui=null,observer=null,installed=false;
  const STYLES=`.record-review-entry{display:block;width:100%;min-height:48px;margin:16px 0}.record-review-root{min-width:0;color:var(--ink)}.record-review-root *{min-width:0;box-sizing:border-box}.review-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.review-check{display:flex;align-items:center;gap:10px;min-height:44px;line-height:1.45;overflow-wrap:anywhere}.review-check input{flex:0 0 22px;width:22px;height:22px}.review-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.record-review-root button,.record-review-root a.button{min-height:44px;white-space:normal;overflow-wrap:anywhere;touch-action:manipulation}.record-review-root .review-actions .button{flex:1 1 130px;margin:0}.review-tabs{display:flex;overflow-x:auto;gap:7px;margin:16px 0;padding:3px}.review-tabs button{flex:0 0 auto;min-height:44px}.review-tabs [aria-selected=true]{outline:2px solid var(--green);outline-offset:-2px;font-weight:750}.review-scroll{max-width:100%;overflow-x:auto;margin:12px 0}.review-table{border-collapse:collapse;min-width:100%;font-size:.875em}.review-table th,.review-table td{border-bottom:1px solid var(--line);padding:10px;text-align:left;overflow-wrap:anywhere}.review-table th{white-space:nowrap}.review-entry{border-bottom:1px solid var(--line);padding:12px 0;overflow-wrap:anywhere}.review-detail summary{min-height:44px;padding:10px 0;cursor:pointer}.review-detail dd{margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere}.review-detail dt{font-weight:700}.review-entry small{display:block;line-height:1.6}.review-error{color:var(--danger);margin:12px 0;line-height:1.6}.review-results:focus{outline:none}.review-ready:empty{display:none}.review-ready{border:1px solid var(--line);padding:12px;border-radius:12px;margin:12px 0}.review-ready a{display:block;margin:8px 0}.review-presets input{width:100%}.review-stats p{line-height:1.7;margin:10px 0}.record-review-root .field{font-size:.875em}.record-review-root .input{font-size:1em}.record-review-root button,.record-review-root a.button{font-size:.9em}.record-review-root .caption,.record-review-root .smallprint{font-size:.875em}.record-review-root fieldset{border:1px solid var(--line);border-radius:12px;margin:14px 0;padding:12px}.record-review-root legend{padding:0 6px;font-weight:700}.record-review-root .caption,.record-review-root .smallprint{color:var(--ink)}@media(max-width:420px){.review-grid{grid-template-columns:minmax(0,1fr)}.record-review-root input[type=date]{width:100%;max-width:100%}}`;
  const ISSUE_TEXT={scope:['不同擁有者的紀錄已排除','Records with a different owner were excluded'],date:['日期無法辨識，未納入期間統計','Unrecognized dates were excluded from period statistics'],duplicate:['有重複的紀錄編號，請到原紀錄核對','Duplicate record IDs; check the original records'], 'missing-id':['有紀錄缺少編號','A record ID is missing'],weight:['有體重數值無法統計','A weight cannot be summarized'],duration:['有活動時長無法統計','An activity duration cannot be summarized'],money:['有金額或收支類型無法統計','An amount or transaction type cannot be summarized'],currency:['有幣別無法辨識','A currency is unrecognized'],'medication-parent':['有用藥紀錄找不到目前毛孩的藥品','A medication log has no matching medication for this pet'],'actual-time':['有實際給藥時間無法辨識','An actual medication time is unrecognized'],'observation-kind':['有觀察類型無法辨識','An observation type is unrecognized'],'observation-status':['有觀察狀態無法辨識，未算入已確認','An unrecognized observation status was not counted as confirmed'],quantity:['有觀察數量或單位不完整','An observation amount or unit is incomplete'],'event-count':['有觀察次數無法統計','An observation count cannot be summarized']};
  const button=(action,label,extra='')=>'<button type="button" class="button outline" data-review-action="'+action+'" '+extra+'>'+escHTML(label)+'</button>';
  const table=(heads,rows)=>'<div class="review-scroll" role="region" tabindex="0" aria-label="'+escHTML(cv('可左右捲動的資料表','Scrollable data table'))+'"><table class="review-table"><thead><tr>'+heads.map(h=>'<th scope="col">'+escHTML(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map((v,i)=>'<'+(i?'td':'th scope="row"')+'>'+escHTML(v)+'</'+(i?'td':'th')+'>').join('')+'</tr>').join('')+'</tbody></table></div>';
  function revoke(){if(!ui)return;for(const url of ui.urls)URL.revokeObjectURL(url);ui.urls=[];ui.root.querySelector('[data-review-ready]')?.replaceChildren();}
  function dispose(){if(ui){revoke();ui.seq++;ui=null;}}
  function freshness(){
    if(!ui||!ui.root.isConnected)throw Error(cv('請重新開啟紀錄整理。','Reopen the record review.'));
    if(identity()!==ui.scope){dispose();if(typeof close==='function')close();throw Error(cv('帳號或毛孩已切換，請重新開啟整理。','The account or pet changed. Reopen the review.'));}
    const fresh=snapshot();if(fresh.fingerprint!==ui.snapshot.fingerprint)throw Error(cv('紀錄已變更，請按「更新預覽」後再輸出。','Records changed. Choose “Update preview” before exporting.'));
    filters(ui.filters);
    if(ui.dirty)throw Error(cv('篩選尚未套用，請先按「更新預覽」。','Apply the changed filters with “Update preview” first.'));
    return fresh;
  }
  function errorMessage(error){
    if(!ui){if(typeof toast==='function')toast(error.message);return;}
    revoke();const el=ui.root.querySelector('[data-review-error]');el.textContent=error.message;el.hidden=false;el.focus({preventScroll:false});
    for(const input of ui.root.querySelectorAll('input')){
      input.removeAttribute('aria-invalid');
      if(Array.isArray(error.reviewFields)&&error.reviewFields.includes(input.name)){input.setAttribute('aria-describedby','record-review-error');input.setAttribute('aria-invalid','true');}
    }
  }
  function clearError(){if(ui){const e=ui.root.querySelector('[data-review-error]');e.textContent='';e.hidden=true;for(const input of ui.root.querySelectorAll('[aria-invalid]')){input.removeAttribute('aria-invalid');input.removeAttribute('aria-describedby');}}}
  function open(){
    const s=snapshot();dispose();
    const f={from:shift(localDay(),-6),to:localDay(),sources:SOURCES.map(s=>s[0]).filter(k=>k!=='observations'||s.observationsAvailable)};
    modal(cv('紀錄整理與比較','Record review and comparison'),'<div class="record-review-root" data-record-review-root></div>');
    ui={root:document.querySelector('[data-record-review-root]'),scope:s.scope,snapshot:s,filters:f,analysis:analyze(s,f),privacy:privacyDefaults(),selected:new Set(),view:'records',page:0,coveragePage:0,urls:[],seq:0,busy:false,dirty:false,range:'7',query:'',order:'newest',onlySelected:false};
    ui.selected=new Set(ui.analysis.rows.map(r=>r.key));render();
  }
  function render(){
    if(!ui)return;const u=ui;
    u.root.innerHTML='<p class="smallprint">'+escHTML(u.snapshot.pet.name)+' · '+escHTML(cv('只整理目前載入的紀錄，不會修改原始資料。活動日期採目前裝置時區；觀察保留原記錄日期。','Reviews currently loaded records without changing them. Activities use this device’s time zone; observations retain their recorded dates.'))+'</p>'+
      '<form data-record-review-filters><div class="review-grid"><label class="field">'+escHTML(cv('開始日期','Start date'))+'<input class="input" type="date" name="review_from" min="1990-01-01" max="'+localDay()+'" required value="'+u.filters.from+'"></label><label class="field">'+escHTML(cv('結束日期','End date'))+'<input class="input" type="date" name="review_to" min="1990-01-01" max="'+localDay()+'" required value="'+u.filters.to+'"></label></div><div class="review-actions">'+button('range',cv('最近 7 天','Last 7 days'),'data-review-range="7"')+button('range',cv('最近 30 天','Last 30 days'),'data-review-range="30"')+button('range',cv('今天','Today'),'data-review-range="today"')+button('range',cv('本月','This month'),'data-review-range="month"')+button('period',cv('前一期間','Previous period'),'data-review-direction="-1"'+(shift(u.filters.from,-(dayNumber(u.filters.to)-dayNumber(u.filters.from)+1))<'1990-01-01'?' disabled':''))+button('period',cv('後一期間','Next period'),'data-review-direction="1"'+(shift(u.filters.to,dayNumber(u.filters.to)-dayNumber(u.filters.from)+1)>localDay()?' disabled':''))+'</div><fieldset><legend>'+escHTML(cv('整理哪些紀錄','Record types'))+'</legend><div class="review-grid">'+SOURCES.map(([k,,zh,en])=>'<label class="review-check"><input type="checkbox" name="review_source" value="'+k+'"'+(u.filters.sources.includes(k)?' checked':'')+(k==='observations'&&!u.snapshot.observationsAvailable?' disabled':'')+'>'+escHTML(cv(zh,en))+'</label>').join('')+'</div></fieldset><button type="submit" class="button wide">'+escHTML(cv('更新預覽','Update preview'))+'</button></form>'+
      '<fieldset><legend>'+escHTML(cv('輸出前審閱欄位','Review fields before exporting'))+'</legend><p class="caption">'+escHTML(cv('檔案會包含目前毛孩名稱。下列敏感欄位預設不帶出；選取後才顯示與輸出。','Files include this pet’s name. The sensitive fields below are omitted unless selected.'))+'</p><div class="review-grid">'+[['notes','備註','Notes'],['names','藥品名稱','Medication names'],['clinic','院所名稱','Clinic names'],['recorder','記錄者稱呼','Recorder names']].map(([k,zh,en])=>'<label class="review-check"><input type="checkbox" data-review-privacy="'+k+'"'+(u.privacy[k]?' checked':'')+'>'+escHTML(cv(zh,en))+'</label>').join('')+'</div></fieldset>'+
      '<p id="record-review-error" data-review-error class="review-error" role="alert" tabindex="-1" hidden></p><p class="caption" data-review-selection></p><div class="review-actions">'+button('prepare',cv('準備勾選紀錄 CSV','Prepare selected CSV'),'data-review-export="csv"')+button('prepare',cv('準備勾選紀錄 JSON','Prepare selected JSON'),'data-review-export="json"')+button('prepare',cv('準備期間列印版','Prepare period printout'),'data-review-export="html"')+'</div><p class="smallprint">'+escHTML(cv('CSV／JSON 只含勾選明細；期間統計比較使用全部篩選結果。輸出不含照片或文件原檔，不能還原備份；不會自動上傳。','CSV/JSON contain selected details. Period comparisons use all filtered records. Files exclude photo and document originals, cannot restore backups, and are not uploaded automatically.'))+'</p><div data-review-ready class="review-ready" role="status"></div>'+
      '<div class="review-tabs" role="tablist" aria-label="'+escHTML(cv('整理工具','Review tools'))+'">'+[['records','勾選明細','Select records'],['coverage','觀察覆蓋與待補日期','Observation coverage'],['compare','前後期間比較','Compare periods'],['medication','用藥清冊','Medication list'],['quality','完整性檢查','Integrity checks'],['presets','範本','Presets']].map(([k,zh,en])=>button('tab',cv(zh,en),'id="review-tab-'+k+'" role="tab" aria-controls="review-panel" tabindex="'+(u.view===k?'0':'-1')+'" aria-selected="'+(u.view===k)+'" data-review-tab="'+k+'"')).join('')+'</div><div class="review-results" id="review-panel" role="tabpanel" data-review-panel tabindex="-1"></div>';
    renderPanel();selectionCount();
  }
  function selectionCount(){if(ui){ui.root.querySelector('[data-review-selection]').textContent=cv('篩選 '+ui.analysis.rows.length+' 筆；勾選 '+ui.selected.size+' 筆。','Filtered: '+ui.analysis.rows.length+'; selected: '+ui.selected.size+'.');}}
  function rowValue(r){if(r.type==='fund')return (r.fundWithdrawnAt?cv('已撤回 · ','Withdrawn · '):'')+(r.minor==null?cv('金額未確認','Amount unconfirmed'):!['TWD','USD'].includes(r.currency)?cv('幣別未知；原最小單位：','Unknown currency; original minor units: ')+r.minor:r.currency===BASE?money(r.minor):r.currency+' '+r.minor+' '+cv('最小單位','minor units'));if(r.type==='health'&&r.weight!=null)return numberText(r.weight)+' kg';if(r.type==='activity')return r.duration==null?cv('時長未確認','Duration unconfirmed'):duration(r.duration);if(r.type==='observations')return (r.quantity!=null?numberText(r.quantity)+' '+r.unit+' · ':r.events!=null?numberText(r.events)+cv(' 次 · ',' events · '):'')+statusName(r);return statusName(r);}
  // Display search is deliberately based on the same privacy projection as exports.
  const searchText=value=>text(value).normalize('NFKC').toLocaleLowerCase('en-US');
  function displayRows(){
    const q=searchText(ui.query).trim();
    return ui.analysis.rows.filter(r=>(!ui.onlySelected||ui.selected.has(r.key))&&(!q||Object.values(project(r,ui.privacy)).some(v=>searchText(v).includes(q))))
      .slice().sort((a,b)=>{const n=a.day.localeCompare(b.day)||a.created.localeCompare(b.created)||a.key.localeCompare(b.key);return ui.order==='oldest'?n:-n;});
  }
  function pageRows(){const rows=displayRows();ui.page=Math.max(0,Math.min(Math.max(0,Math.ceil(rows.length/PAGE)-1),ui.page));return {rows,start:ui.page*PAGE,shown:rows.slice(ui.page*PAGE,(ui.page+1)*PAGE)};}
  function detailMarkup(p){
    const fields=[['date','日期','Date'],['item','項目','Item'],['status','狀態','Status'],['value','數值','Value'],['unit','單位','Unit'],['amount_minor','金額最小單位','Amount in minor units'],['currency','幣別','Currency'],['scheduled_time','預定時段','Scheduled slot'],['actual_time','實際給藥時間','Actual medication time'],['original_time','原始活動時間','Original activity time'],['note','完整備註','Full note'],['clinic','院所','Clinic'],['recorder','記錄者','Recorder'],['food_type','食物','Food'],['food_brand','品牌','Brand']];
    return '<details class="review-detail" data-review-detail><summary>'+escHTML(cv('展開完整明細','Show full details'))+'</summary><dl>'+fields.filter(([key])=>p[key]!==''&&p[key]!=null).map(([key,zh,en])=>'<dt>'+escHTML(cv(zh,en))+'</dt><dd>'+escHTML(p[key])+'</dd>').join('')+'</dl></details>';
  }
  function recordsPanel(){
    const {rows,start,shown}=pageRows();
    const tools='<div class="review-grid"><label class="field">'+escHTML(cv('搜尋目前可見欄位','Search visible fields'))+'<input class="input" type="search" maxlength="120" data-review-query value="'+escHTML(ui.query)+'" placeholder="'+escHTML(cv('日期、項目或已允許的備註','Date, item or allowed notes'))+'"></label><label class="field">'+escHTML(cv('日期排序','Date order'))+'<select class="input" data-review-order><option value="newest"'+(ui.order==='newest'?' selected':'')+'>'+escHTML(cv('新到舊','Newest first'))+'</option><option value="oldest"'+(ui.order==='oldest'?' selected':'')+'>'+escHTML(cv('舊到新','Oldest first'))+'</option></select></label></div><label class="review-check"><input type="checkbox" data-review-only-selected'+(ui.onlySelected?' checked':'')+'>'+escHTML(cv('只看已勾選','Show selected only'))+'</label><p class="caption" role="status" data-review-matches>'+escHTML(cv('顯示符合 '+rows.length+' 筆；搜尋只檢查已允許顯示的欄位。','Matching: '+rows.length+'. Search only checks fields you allow to be shown.'))+'</p><p class="smallprint">'+escHTML(cv('搜尋與排序只改畫面；CSV／JSON 仍輸出全部已勾選明細，包含其他頁與搜尋隱藏的勾選。期間比較不受影響。','Search and order change this view only. CSV/JSON still include all selected details, including other pages and records hidden by search. Period comparisons are unchanged.'))+'</p>';
    return '<h4>'+escHTML(cv('篩選明細','Filtered records'))+'</h4>'+tools+'<div class="review-actions">'+button('select-page',cv('勾選本頁','Select this page'),shown.length?'':'disabled')+button('clear-page',cv('清除本頁勾選','Clear this page'),shown.length?'':'disabled')+button('invert-results',cv('反選搜尋結果','Invert matching records'),rows.length?'':'disabled')+button('select-all',cv('勾選全部篩選結果','Select all filtered'))+button('select-none',cv('清除勾選','Clear selection'))+'</div>'+(rows.length?shown.map(r=>{const p=project(r,ui.privacy);return '<div class="review-entry" data-review-row="'+escHTML(r.key)+'"><label class="review-check"><input type="checkbox" data-review-item="'+escHTML(r.key)+'"'+(ui.selected.has(r.key)?' checked':'')+'><span><strong>'+escHTML(p.item)+'</strong><small>'+escHTML(r.day+' · '+sourceName(r.type)+' · '+rowValue(r))+'</small>'+(p.note?'<small>'+escHTML(p.note.length>120?p.note.slice(0,120)+'…':p.note)+'</small>':'')+(p.clinic?'<small>'+escHTML(p.clinic)+'</small>':'')+(p.recorder?'<small>'+escHTML(p.recorder)+'</small>':'')+'</span></label>'+detailMarkup(p)+'</div>';}).join('')+'<p class="caption" data-review-page-count>'+(start+1)+'–'+(start+shown.length)+' / '+rows.length+'</p><div class="review-actions">'+button('page',cv('上一頁','Previous page'),'data-review-delta="-1"'+(!ui.page?' disabled':''))+button('page',cv('下一頁','Next page'),'data-review-delta="1"'+(start+PAGE>=rows.length?' disabled':''))+'</div>':'<div class="card-note">'+escHTML(cv('沒有符合的明細。可清除搜尋、取消「只看已勾選」，或調整日期與類別。','No matching details. Clear search, turn off selected-only, or change the dates and record types.'))+'</div>');
  }
  function coveragePanel(){
    if(!ui.filters.sources.includes('observations'))return '<p>'+escHTML(cv('請先勾選日常觀察來源並更新預覽。','Select observations as a source and update the preview.'))+'</p>';
    if(!ui.snapshot.observationsAvailable)return '<p>'+escHTML(cv('日常觀察目前尚未完整提供，無法判定這段期間的紀錄覆蓋。','Observation data is unavailable; coverage cannot be determined.'))+'</p>';
    const days=ui.analysis.coverage,gaps=days.filter(d=>d.missing.length),shown=days.slice(ui.coveragePage*PAGE,(ui.coveragePage+1)*PAGE);
    return '<h4>'+escHTML(cv('每日六類觀察覆蓋','Daily coverage of six observation types'))+'</h4><p class="smallprint">'+escHTML(cv('未記錄、未觀察及不確定不算已確認；缺漏只表示紀錄不完整，不代表健康異常。表格可左右捲動。','No record, not observed and uncertain are not confirmed observations. Gaps indicate incomplete records, not a health problem. The table scrolls horizontally.'))+'</p>'+table([cv('日期','Date'),...KINDS.map(k=>cv(k[1],k[2]))],shown.map(d=>[d.day,...d.kinds.map(k=>k.known?cv('已記錄 ','Recorded ')+k.known+(k.uncertain?' / '+cv('未確認 ','Unconfirmed ')+k.uncertain:''):k.uncertain?cv('未確認 ','Unconfirmed ')+k.uncertain:cv('未記錄','No record'))]))+'<div class="review-actions">'+button('coverage-page',cv('前 20 天','Previous 20 days'),'data-review-delta="-1"'+(!ui.coveragePage?' disabled':''))+button('coverage-page',cv('後 20 天','Next 20 days'),'data-review-delta="1"'+((ui.coveragePage+1)*PAGE>=days.length?' disabled':''))+'</div><h4>'+escHTML(cv('待補記日期','Dates with gaps'))+'</h4><p>'+escHTML(cv(gaps.length+' 天有尚未確認的項目。',gaps.length+' days have unconfirmed items.'))+'</p>'+gaps.slice(ui.coveragePage*PAGE,(ui.coveragePage+1)*PAGE).map(d=>'<div class="review-entry"><strong>'+d.day+'</strong><p>'+escHTML(d.missing.map(kindName).join('、'))+'</p>'+button('day',cv('查看這天的紀錄','View this day’s records'),'data-review-day="'+d.day+'"')+'</div>').join('');
  }
  function comparisonRows(current,prior,make){return current.map((g,i)=>make(g,prior[i]));}
  function comparePanel(){
    const a=ui.analysis;let out='<h4>'+escHTML(cv('相同天數的前後期間比較','Compare equal-length periods'))+'</h4><p class="smallprint">'+escHTML(cv('本期 ','Current ')+ui.filters.from+' ～ '+ui.filters.to+'；'+cv('前期 ','Previous ')+a.previous.from+' ～ '+a.previous.to)+'</p><p class="smallprint">'+escHTML(cv('使用全部篩選結果，不受明細勾選影響；只描述已記錄內容，不作健康判斷。','Uses all filtered records, independently of detail selections. Describes recorded data without assessing health.'))+'</p>';
    if(!ui.filters.sources.includes('observations'))out+='<p class="caption">'+escHTML(cv('本次沒有納入日常觀察來源，未提供該類比較。','Observations are not included in this review. No observation comparison is provided.'))+'</p>';
    else out+='<h4>'+escHTML(cv('觀察紀錄比較','Observation comparison'))+'</h4>'+table([cv('項目','Item'),cv('本期明確／未確認／涵蓋日','Current confirmed / uncertain / days'),cv('前期明確／未確認／涵蓋日','Previous confirmed / uncertain / days')],comparisonRows(...a.observations,(c,p)=>[kindName(c.kind),c.known+' / '+c.uncertain+' / '+c.days,p.known+' / '+p.uncertain+' / '+p.days]));
    for(let period=0;period<2;period++){const groups=a.observations[period].flatMap(g=>g.quantities.map(q=>[kindName(g.kind),q.food,q.brand,numberText(q.amount)+' '+q.unit,String(q.count)]));if(groups.length)out+='<p>'+escHTML(period?cv('前期已填數量（同單位／食物／品牌才合計）','Previous amounts, grouped by unit, food and brand'):cv('本期已填數量（同單位／食物／品牌才合計）','Current amounts, grouped by unit, food and brand'))+'</p>'+table([cv('觀察','Observation'),cv('食物','Food'),cv('品牌','Brand'),cv('數量','Amount'),cv('筆數','Records')],groups);}
    out+='<h4>'+escHTML(cv('體重比較','Weight comparison'))+'</h4>'+table([cv('期間','Period'),cv('筆數','Records'),cv('第一筆 → 最後一筆','First → last'),cv('最小 → 最大 kg','Min → max kg')],a.weights.map((w,i)=>[i?cv('前期','Previous'):cv('本期','Current'),String(w.count),w.count?w.first.day+' '+numberText(w.first.weight)+' → '+w.last.day+' '+numberText(w.last.weight):cv('未提供','Not provided'),w.count?numberText(w.min)+' → '+numberText(w.max):cv('未提供','Not provided')]));
    out+='<p class="caption">'+escHTML(cv('同日多筆全部保留，首末依日期、建立時間與固定順序；不以平均值覆蓋原紀錄。','All same-day records are kept. First and last use date, creation time and a stable order. No averages replace records.'))+'</p>';
    out+='<h4>'+escHTML(cv('活動比較','Activity comparison'))+'</h4>'+table([cv('類型','Type'),cv('本期筆數／已知時間／未知時長','Current records / known duration / unknown'),cv('前期筆數／已知時間／未知時長','Previous records / known duration / unknown')],comparisonRows(...a.activities,(c,p)=>[c.kind==='play'?cv('玩耍','Play'):cv('散步','Walk'),c.count+' / '+duration(c.seconds)+' / '+c.unknown,p.count+' / '+duration(p.seconds)+' / '+p.unknown]));
    out+='<h4>'+escHTML(cv('基金收支比較','Fund cash-flow comparison'))+'</h4>'+table([cv('期間','Period'),cv('存入（不是消費）','Deposits (not spending)'),cv('支出','Expenses'),cv('淨變動','Net change')],a.funds.map((m,i)=>[i?cv('前期','Previous'):cv('本期','Current'),money(m.deposit),money(m.expense),money(m.net)]))+'<p class="caption">'+escHTML((BASE==='USD'?cv('只合計已核對的美元金額；未知、已撤回與其他幣別不混加，也不換算。','Only reviewed USD amounts are summed. Unknown, withdrawn and other currencies are excluded; nothing is converted.'):cv('只合計已核對的新台幣金額；未知、已撤回與其他幣別不混加，也不換算。','Only reviewed TWD amounts are summed. Unknown, withdrawn and other currencies are excluded; nothing is converted.')))+' '+a.funds.map((m,i)=>(i?cv('前期','Previous'):cv('本期','Current'))+': '+cv('無法統計 ','Unusable amounts ')+m.unknown+'；'+cv('其他幣別 ','Other currencies ')+m.otherCurrency).join(' / ')+'</p>';
    const cats=[...new Set(a.categories.flat().map(g=>g.category))];out+='<h4>'+escHTML(cv('支出分類變化','Expense category changes'))+'</h4>'+table([cv('分類','Category'),cv('本期支出','Current expenses'),cv('前期支出','Previous expenses'),cv('差額','Change')],cats.map(cat=>{const c=a.categories[0].find(g=>g.category===cat)?.minor||'0',p=a.categories[1].find(g=>g.category===cat)?.minor||'0';return [cat,money(c),money(p),money((BigInt(c)-BigInt(p)).toString())];}));
    return '<div class="review-stats">'+out+'</div>';
  }
  function medicationPanel(){
    const rows=ui.analysis.rows.filter(r=>r.type==='medication'),missing=rows.filter(r=>!r.given||!Number.isFinite(Date.parse(r.given))).length;
    return '<h4>'+escHTML(cv('實際給藥紀錄清冊','Actual medication log'))+'</h4><p class="smallprint">'+escHTML(cv('只列實際存在的紀錄；沒有打卡不推斷已給、略過或尚未給藥。未填實際時間不從建立時間猜測。','Lists existing logs only. Missing logs do not establish whether medication was given, skipped or is pending. Missing actual times are never inferred from creation times.'))+'</p><p>'+escHTML(cv('已給 ','Given ')+rows.filter(r=>r.status==='taken').length+' / '+cv('略過 ','Skipped ')+rows.filter(r=>r.status==='skipped').length+' / '+cv('未確認 ','Unconfirmed ')+rows.filter(r=>!['taken','skipped'].includes(r.status)).length+' / '+cv('實際時間未提供或無效 ','Actual time missing or invalid ')+missing)+'</p>'+table([cv('日期／項目','Date / item'),cv('狀態','Status'),cv('預定時段','Scheduled slot'),cv('實際時間（原值）','Actual time (original)')],rows.slice(ui.page*PAGE,(ui.page+1)*PAGE).map(r=>[r.day+' '+project(r,ui.privacy).item,statusName(r),r.scheduled||cv('未提供','Not provided'),r.given||cv('未提供','Not provided')]))+'<div class="review-actions">'+button('page',cv('上一頁','Previous page'),'data-review-delta="-1"'+(!ui.page?' disabled':''))+button('page',cv('下一頁','Next page'),'data-review-delta="1"'+((ui.page+1)*PAGE>=rows.length?' disabled':''))+'</div>';
  }
  function qualityPanel(){
    const groups=new Map();for(const i of ui.snapshot.issues){const k=i.code+':'+i.type,g=groups.get(k)||{...i,count:0};g.count++;groups.set(k,g);}
    return '<h4>'+escHTML(cv('唯讀完整性檢查','Read-only integrity checks'))+'</h4><p class="smallprint">'+escHTML(cv('不修復、不刪除、不覆寫任何紀錄。日期不明的資料不會出現在期間表；無效數值不補成零。請由原本編輯入口核對，或先保存完整備份。','Does not repair, delete or overwrite records. Undated data is excluded from period tables; invalid values are never replaced with zero. Check original records or save a full backup first.'))+'</p>'+(groups.size?table([cv('來源','Source'),cv('需核對事項','Check'),cv('筆數','Count')],[...groups.values()].map(g=>[sourceName(g.type),cv(...(ISSUE_TEXT[g.code]||['資料需要核對','Review this data'])),String(g.count)])):'<div class="card-note">'+escHTML(cv('目前載入的資料沒有發現上述格式或關聯問題；不代表雲端權限或健康狀況已驗收。','No listed format or relationship issues were found in loaded data. This does not verify cloud permissions or assess health.'))+'</div>');
  }
  function presetsPanel(){
    const presets=readPresets();ui.presetsRaw=presets.raw;ui.presets=presets.items;
    return '<h4>'+escHTML(cv('這台裝置的整理範本','Review presets on this device'))+'</h4><p class="smallprint">'+escHTML(cv('依帳號與毛孩分開；只存篩選與分享欄位，不存紀錄、選取編號或登入資料。最近 7／30 天會隨今天更新，自訂日期則保留原範圍。最多 8 個，未包含於既有 ZIP 偏好備份。','Separate for each account and pet. Stores filters and field choices only, not records, selected IDs or login data. Relative 7/30-day ranges follow today; custom dates stay fixed. Up to 8 presets, not included in existing ZIP preference backups.'))+'</p><form data-record-review-preset class="review-presets"><label class="field">'+escHTML(cv('範本名稱','Preset name'))+'<input class="input" name="review_preset_name" maxlength="40" required autocomplete="off"></label><button type="submit" class="button wide">'+escHTML(cv('保存目前範本','Save current preset'))+'</button></form><div class="review-actions">'+button('presets-reload',cv('重新讀取範本','Reload presets'))+'</div>'+presets.items.map((p,i)=>'<div class="review-entry"><strong>'+escHTML(p.name)+'</strong><div class="review-actions">'+button('preset-load',cv('套用範本','Apply preset'),'data-review-index="'+i+'"')+button('preset-delete',cv('移除範本','Remove preset'),'data-review-index="'+i+'"')+'</div></div>').join('');
  }
  function renderPanel(){
    if(!ui)return;const panel=ui.root.querySelector('[data-review-panel]');
    panel.setAttribute('aria-labelledby','review-tab-'+ui.view);
    try{panel.innerHTML=ui.view==='coverage'?coveragePanel():ui.view==='compare'?comparePanel():ui.view==='medication'?medicationPanel():ui.view==='quality'?qualityPanel():ui.view==='presets'?presetsPanel():recordsPanel();}catch(e){errorMessage(e);}
  }
  function applyFilters(f,range='custom'){
    const s=snapshot(),checked=filters(f);revoke();ui.seq++;ui.snapshot=s;ui.filters=checked;ui.analysis=analyze(s,checked);ui.selected=new Set(ui.analysis.rows.map(r=>r.key));ui.page=0;ui.coveragePage=0;ui.dirty=false;ui.range=range;ui.query='';ui.onlySelected=false;render();
  }
  function printable(s,a,rows,privacy){
    const headings=['type','date','item','status','value','unit','amount_minor','currency','scheduled_time','actual_time','original_time','note','clinic','recorder','original_kind','original_status','food_type','food_brand'];
    const tableRows=rows.map(r=>{const p=project(r,privacy);return '<tr>'+headings.map(k=>'<td>'+escHTML(p[k])+'</td>').join('')+'</tr>';}).join('');
    return '<!doctype html><html lang="'+(typeof currentLocale==='function'&&currentLocale()==='en'?'en':'zh-Hant')+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\';"><title>'+escHTML(s.pet.name+' '+cv('期間整理','Period review'))+'</title><style>body{font:16px/1.6 system-ui,sans-serif;margin:24px;color:#111;background:#fff}table{width:100%;border-collapse:collapse;table-layout:fixed}td,th{border:1px solid #888;padding:6px;vertical-align:top;overflow-wrap:anywhere;white-space:pre-wrap;font-size:10px}h1{font-size:24px}thead{display:table-header-group}tr{break-inside:avoid}@media print{body{margin:8mm}a{color:inherit}}</style><h1>'+escHTML(s.pet.name)+' · '+escHTML(cv('期間整理','Period review'))+'</h1><p>'+a.filters.from+' ～ '+a.filters.to+'<br>'+escHTML(cv('產生時間：','Generated: '))+new Date().toISOString()+'</p><p>'+escHTML(cv('期間統計使用全部篩選結果；明細僅含勾選紀錄。不含照片或文件原檔，不可用於恢復。','Statistics cover all filtered records; details include selected records only. Photo and document originals are excluded. This is not a recovery file.'))+'</p><h2>'+escHTML(cv('篩選紀錄／勾選明細','Filtered / selected records'))+'</h2><p>'+a.rows.length+' / '+rows.length+'</p><h2>'+escHTML(cv('新台幣期間收支','Period cash flow in TWD'))+'</h2><p>'+escHTML(cv('存入 ','Deposits ')+money(a.funds[0].deposit)+'；'+cv('支出 ','Expenses ')+money(a.funds[0].expense)+'；'+cv('淨變動 ','Net change ')+money(a.funds[0].net))+'</p><p>'+escHTML(cv('無法統計金額 ','Unusable amounts ')+a.funds[0].unknown+'；'+cv('未混加其他幣別 ','Other currencies excluded ')+a.funds[0].otherCurrency)+'</p><h2>'+escHTML(cv('勾選明細','Selected details'))+'</h2><table><thead><tr>'+headings.map(h=>'<th>'+escHTML(h)+'</th>').join('')+'</tr></thead><tbody>'+tableRows+'</tbody></table><p>'+escHTML(cv('請使用瀏覽器列印功能；裝置是否已存為 PDF 需自行確認。','Use the browser’s print command. Confirm on your device whether a PDF was saved.'))+'</p></html>';
  }
  async function prepare(kind){
    freshness();if(ui.busy)return;
    const u=ui,seq=++u.seq,rows=u.analysis.rows.filter(r=>u.selected.has(r.key)),privacy={...u.privacy};
    if(!rows.length)throw Error(cv('請先勾選要輸出的紀錄。','Select records to export first.'));
    u.busy=true;revoke();clearError();for(const b of u.root.querySelectorAll('[data-review-export]')){b.disabled=true;b.setAttribute('aria-busy','true');}
    try{
      await new Promise(resolve=>requestAnimationFrame(resolve));
      if(ui!==u||seq!==u.seq)return;freshness();
      const body=kind==='csv'?csv(rows,privacy):kind==='json'?json(u.snapshot,u.filters,rows,privacy):kind==='html'?printable(u.snapshot,u.analysis,rows,privacy):null;
      if(body==null)throw Error(cv('輸出類型不正確。','Invalid export type.'));
      const blob=new Blob([body],{type:kind==='csv'?'text/csv;charset=utf-8':kind==='json'?'application/json;charset=utf-8':'text/html;charset=utf-8'});
      if(blob.size>MAX_BYTES)throw Error(cv('輸出超過 2 MB，請縮短日期或減少勾選，原始紀錄沒有變動。','The export exceeds 2 MB. Shorten the period or select fewer records. Original records are unchanged.'));
      freshness();if(ui!==u||seq!==u.seq)return;
      const url=URL.createObjectURL(blob);u.urls.push(url);
      const filename='PawDays_review_'+u.filters.from+'_'+u.filters.to+'.'+kind;
      const ready=u.root.querySelector('[data-review-ready]');ready.innerHTML='<p>'+escHTML(cv('檔案已準備好，請親自點擊下載，再確認裝置儲存位置。','File ready. Tap the download link, then confirm the saved location on your device.'))+'</p><a class="button wide backup-save-link" data-review-download href="'+url+'" download="'+filename+'">'+escHTML(cv('下載 ','Download ')+kind.toUpperCase())+'</a>'+(kind==='html'?'<a class="button outline wide" data-review-download href="'+url+'" target="_blank" rel="noopener">'+escHTML(cv('開啟列印預覽','Open print preview'))+'</a>':'');
    }finally{if(ui===u){u.busy=false;for(const b of u.root.querySelectorAll('[data-review-export]')){b.disabled=false;b.removeAttribute('aria-busy');}}}
  }
  async function savePreset(name){
    freshness();name=text(name).trim();if(!name||name.length>40||!name.replace(/[\s\u0000-\u001f\u200b-\u200f\ufeff]/g,''))throw Error(cv('請填入 1 到 40 字的範本名稱。','Enter a preset name from 1 to 40 characters.'));
    const u=ui,write=()=>{if(ui!==u||!u.root.isConnected||identity()!==u.scope)throw Error(cv('帳號或毛孩已切換，這次範本沒有保存。','The account or pet changed. This preset was not saved.'));freshness();const p=readPresets();if(p.raw!==u.presetsRaw)throw Error(cv('其他分頁已更新範本，請重新讀取再儲存。','Another tab changed the presets. Reload them before saving.'));if(p.items.length>=8)throw Error(cv('最多保存 8 個範本，請先移除不需要的範本。','Save up to 8 presets. Remove one before adding another.'));if(p.items.some(p=>p.name.normalize('NFKC').toLowerCase()===name.normalize('NFKC').toLowerCase()))throw Error(cv('已有同名範本，請使用不同名稱。','That preset name already exists. Choose a different name.'));const item={name,range:u.range,from:u.filters.from,to:u.filters.to,sources:u.filters.sources.slice(),privacy:{...u.privacy}};try{localStorage.setItem(presetKey(),JSON.stringify({version:1,items:[...p.items,item]}));}catch{throw Error(cv('範本未能保存，請確認裝置空間；輸入仍保留。','The preset could not be saved. Check device storage. Your input is retained.'));}};
    if(navigator.locks?.request)await navigator.locks.request('pawdays-review-presets:'+u.scope,write);else write();if(ui===u){clearError();renderPanel();}
  }
  async function act(action,node){
    if(action==='open'){open();return;}
    if(!ui)return;if(identity()!==ui.scope){freshness();return;}
    if(action==='range'){const key=node.dataset.reviewRange,today=localDay(),n=Number(key);if(![7,30].includes(n)&&!['today','month'].includes(key))return;applyFilters({from:key==='today'?today:key==='month'?today.slice(0,8)+'01':shift(today,1-n),to:today,sources:ui.filters.sources},[7,30].includes(n)?String(n):'custom');return;}
    if(action==='tab'){revoke();ui.seq++;ui.view=node.dataset.reviewTab;ui.page=0;render();ui.root.querySelector('[data-review-panel]').focus({preventScroll:true});return;}
    if(action==='prepare'){await prepare(node.dataset.reviewExport);return;}
    if(action==='presets-reload'){clearError();renderPanel();return;}
    if(action==='preset-load'||action==='preset-delete'){
      const p=readPresets();if(p.raw!==ui.presetsRaw)throw Error(cv('範本已變更，請先重新讀取。','Presets changed. Reload them first.'));const index=Number(node.dataset.reviewIndex),item=p.items[index];if(!Number.isInteger(index)||!item)throw Error(cv('找不到這個範本，請重新讀取。','That preset is missing. Reload presets.'));
      if(action==='preset-load'){ui.privacy={...item.privacy};applyFilters({from:item.range==='custom'?item.from:shift(localDay(),1-Number(item.range)),to:item.range==='custom'?item.to:localDay(),sources:item.sources},item.range);return;}
      const origin=ui,remove=()=>{if(ui!==origin||!origin.root.isConnected||identity()!==origin.scope)throw Error(cv('帳號或毛孩已切換，沒有移除範本。','The account or pet changed. No preset was removed.'));const fresh=readPresets();if(fresh.raw!==origin.presetsRaw)throw Error(cv('範本已變更，請先重新讀取。','Presets changed. Reload them first.'));const items=fresh.items.filter((_,i)=>i!==index);try{localStorage.setItem(presetKey(),JSON.stringify({version:1,items}));}catch{throw Error(cv('範本未能移除，原範本仍保留。','The preset could not be removed. It has been kept.'));}};
      if(navigator.locks?.request)await navigator.locks.request('pawdays-review-presets:'+origin.scope,remove);else remove();if(ui===origin)renderPanel();return;
    }
    freshness();
    if(action==='period'){const n=Number(node.dataset.reviewDirection);if(![-1,1].includes(n))return;const days=dayNumber(ui.filters.to)-dayNumber(ui.filters.from)+1;applyFilters({from:shift(ui.filters.from,n*days),to:shift(ui.filters.to,n*days),sources:ui.filters.sources});return;}
    if(['select-page','clear-page','invert-results'].includes(action)){const {rows,shown}=pageRows();for(const r of action==='invert-results'?rows:shown){if(action==='clear-page'||action==='invert-results'&&ui.selected.has(r.key))ui.selected.delete(r.key);else ui.selected.add(r.key);}revoke();ui.seq++;clearError();renderPanel();selectionCount();return;}
    if(action==='select-all'||action==='select-none'){ui.selected=action==='select-all'?new Set(ui.analysis.rows.map(r=>r.key)):new Set();revoke();ui.seq++;renderPanel();selectionCount();return;}
    if(action==='page'){const count=ui.view==='medication'?ui.analysis.rows.filter(r=>r.type==='medication').length:displayRows().length;ui.page=Math.max(0,Math.min(Math.ceil(count/PAGE)-1,ui.page+Number(node.dataset.reviewDelta)));renderPanel();return;}
    if(action==='coverage-page'){ui.coveragePage=Math.max(0,Math.min(Math.ceil(ui.analysis.coverage.length/PAGE)-1,ui.coveragePage+Number(node.dataset.reviewDelta)));renderPanel();return;}
    if(action==='day'){const day=node.dataset.reviewDay;if(!validDay(day))return;ui.view='records';applyFilters({from:day,to:day,sources:ui.filters.sources});}
  }
  function mountEntry(){
    if(ui&&!ui.root.isConnected)dispose();
    if(ui){let current=false;try{current=identity()===ui.scope;}catch{}if(!current){const root=ui.root;dispose();if(root.isConnected)close();}}
    const screen=document.getElementById('screen');if(!screen||typeof meta==='undefined'||meta.tab!=='health'||!currentPet()||screen.querySelector('[data-record-review-entry]'))return;
    const b=document.createElement('button');b.type='button';b.className='button outline record-review-entry';b.dataset.reviewAction='open';b.dataset.recordReviewEntry='';b.textContent=cv('紀錄整理與比較','Record review and comparison');
    const before=screen.querySelector('.weight-trend');if(before)before.before(b);else screen.append(b);
  }
  function install(){
    if(installed||typeof document==='undefined')return;installed=true;
    const style=document.createElement('style');style.dataset.recordReviewStyle='';style.textContent=STYLES;document.head.append(style);
    document.addEventListener('click',event=>{
      const download=event.target.closest?.('[data-review-download]');if(download){try{freshness();}catch(e){event.preventDefault();errorMessage(e);}return;}
      const node=event.target.closest?.('[data-review-action]');if(!node)return;event.preventDefault();event.stopImmediatePropagation();if(node.disabled)return;const origin=ui,opening=node.dataset.reviewAction==='open';Promise.resolve(act(node.dataset.reviewAction,node)).catch(e=>{if(opening||ui===origin||!ui)errorMessage(e)});
    },true);
    document.addEventListener('keydown',event=>{
      const tab=event.target.closest?.('[data-review-tab]');if(!tab||!ui||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
      event.preventDefault();const tabs=[...ui.root.querySelectorAll('[data-review-tab]')],at=tabs.indexOf(tab),index=event.key==='Home'?0:event.key==='End'?tabs.length-1:(at+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length,key=tabs[index].dataset.reviewTab;
      tabs[index].click();ui?.root.querySelector('[data-review-tab="'+key+'"]').focus({preventScroll:true});
    },true);
    document.addEventListener('submit',event=>{
      const form=event.target;if(!form.matches('[data-record-review-filters],[data-record-review-preset]'))return;event.preventDefault();event.stopImmediatePropagation();
      try{if(form.matches('[data-record-review-preset]')){const origin=ui;Promise.resolve(savePreset(form.elements.review_preset_name.value)).catch(e=>{if(ui===origin)errorMessage(e)});return;}const v=new FormData(form);applyFilters({from:v.get('review_from'),to:v.get('review_to'),sources:v.getAll('review_source')});}catch(e){errorMessage(e);}
    },true);
    document.addEventListener('change',event=>{
      const n=event.target;if(!ui||!ui.root.contains(n))return;
      if(n.matches('[data-review-item]')){if(n.checked)ui.selected.add(n.dataset.reviewItem);else ui.selected.delete(n.dataset.reviewItem);revoke();ui.seq++;if(ui.onlySelected){renderPanel();ui.root.querySelector('[data-review-item],[data-review-only-selected]')?.focus({preventScroll:true});}selectionCount();}
      if(n.matches('[data-review-order],[data-review-only-selected]')){try{freshness();const order=n.matches('[data-review-order]');if(order)ui.order=n.value==='oldest'?'oldest':'newest';else ui.onlySelected=n.checked;ui.page=0;clearError();renderPanel();ui.root.querySelector(order?'[data-review-order]':'[data-review-only-selected]')?.focus({preventScroll:true});}catch(e){errorMessage(e);}}
      if(n.matches('[data-review-privacy]')){ui.privacy[n.dataset.reviewPrivacy]=n.checked;revoke();ui.seq++;ui.page=0;renderPanel();}
    },true);
    document.addEventListener('input',event=>{const n=event.target;if(ui&&ui.root.contains(n)&&n.matches('[data-review-query]')){event.stopImmediatePropagation();if(event.isComposing)return;try{freshness();ui.query=n.value.slice(0,120);ui.page=0;const start=n.selectionStart,end=n.selectionEnd;clearError();renderPanel();const next=ui.root.querySelector('[data-review-query]');next.focus({preventScroll:true});if(start!=null)next.setSelectionRange(start,end);}catch(e){errorMessage(e);}return;}if(ui&&event.target.closest?.('[data-record-review-filters]')){ui.dirty=true;ui.range='custom';ui.seq++;revoke();}},true);
    document.addEventListener('compositionend',event=>{if(ui&&ui.root.contains(event.target)&&event.target.matches('[data-review-query]'))event.target.dispatchEvent(new Event('input',{bubbles:true}));},true);
    observer=new MutationObserver(mountEntry);for(const id of ['screen','overlay']){const root=document.getElementById(id);if(root)observer.observe(root,{childList:true,subtree:true});}mountEntry();
    window.addEventListener('pagehide',()=>{if(ui){ui.seq++;revoke();}});
    window.addEventListener('pageshow',()=>{
      if(!ui||!ui.root.isConnected)return;
      ui.busy=false;for(const b of ui.root.querySelectorAll('[data-review-export]')){b.disabled=false;b.removeAttribute('aria-busy');}
      try{if(identity()!==ui.scope){dispose();close();return;}if(snapshot().fingerprint!==ui.snapshot.fingerprint)throw Error(cv('紀錄已變更，請按「更新預覽」後再輸出。','Records changed. Choose “Update preview” before exporting.'));}catch(e){errorMessage(e);}
    });
  }
  return {install,open,snapshot,analyze,filters,project,csv,json,coverage,weightStats,activityStats,fundStats,categoryStats,observationStats,validDay,shift,MAX_BYTES};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=PawDaysRecordReview;
