'use strict';
/* Real P4-A contract acceptance. No reference implementation, browser, credentials or network. */
const assert=require('node:assert/strict');
const CT=require('../../features/custom-trackers.js');
let checks=0,sequence=0,s=CT.empty();
const now='2026-11-11T04:00:00.000Z';
const clone=v=>JSON.parse(JSON.stringify(v));
const eq=(a,b,msg)=>{checks++;assert.deepEqual(a,b,msg)};
const yes=(v,msg)=>{checks++;assert.ok(v,msg)};
const no=(fn,re=/./)=>{checks++;assert.throws(fn,re)};
const option=(id,label,active=true)=>({id,label,active});
const def=(name,options)=>({name,kind:'choice',unit:'',min:null,max:null,options});
const numeric={name:'Water',kind:'number',unit:'mL',min:null,max:null};
const val=(option_id,label)=>({option_id,label});
const ev=(value,note='')=>({occurred_on:'2026-11-11',occurred_at:'2026-11-11T03:30:00.000Z',utc_offset_minutes:480,value,note});
const p=(pet='pet-a')=>CT.pet(s,pet);
const d=(id='mood',pet='pet-a')=>p(pet).definitions.find(d=>d.id===id);
const r=(id,pet='pet-a')=>p(pet).records.find(r=>r.id===id);
function command(kind,id,base,values,pet='pet-a',op_id='p4-op-'+(++sequence)){
 const q={op_id,kind,id,base,values},result=CT.apply(s,pet,q,now);s=result.snapshot;return {q,result:result.result};
}
function rejected(kind,id,base,values,pattern=/./,pet='pet-a'){
 const before=JSON.stringify(s);no(()=>command(kind,id,base,values,pet),pattern);eq(JSON.stringify(s),before,'A rejected command must leave the original snapshot untouched');
}
const first=def('Mood',[option('good','Good'),option('normal','Normal'),option('bad','Bad')]);

// 1. The fifth input kind and stable per-option IDs; source v1 becomes v2 only when needed.
eq(CT.empty(),{schema:'pawdays-custom-trackers',version:1,pets:[]});
command('define','water',0,numeric);command('record','water-zero',1,{tracker_id:'water',definition_version:1,event:ev(0)});
const legacyText=JSON.stringify(CT.toPortable(s));const legacyCsv=CT.exportCsv(s,'pet-a');
eq(s.version,1);command('define','mood',0,first);eq(s.version,2);eq(d().versions[0].options,first.options);
eq(CT.choiceValue(d().versions[0],'normal'),val('normal','Normal'));
command('record','normal-old',1,{tracker_id:'mood',definition_version:1,event:ev(val('normal','Normal'),'original note')});
command('record','bad-old',1,{tracker_id:'mood',definition_version:1,event:ev(val('bad','Bad'))});
eq(r('normal-old').value,val('normal','Normal'));eq(r('normal-old').utc_offset_minutes,480);
console.log('PASS P4-01 choice definitions and value snapshots retain stable IDs and original event zone');

// 2. Canonical input normalization, uniqueness and bounded definitions.
const normalized=CT.normalizeDefinition(def('  Ｍｏｏｄ  ',[option('a',' Ｇｏｏｄ '),option('b',' 差 ')]));
eq(normalized.name,'Mood');eq(normalized.options[0].label,'Good');eq(normalized.options[1].label,'差');
for(const options of [[],[option('a','Only')],Array.from({length:21},(_,i)=>option('o'+i,'Option '+i)),[option('a','Good'),option('b','good')],[option('a','Good'),option('a','Bad')],[option('a',' A '),option('b','B')],[option('a','A\nB'),option('b','B')],[option('a','a'.repeat(21)),option('b','B')],[option('a','A',false),option('b','B',false)],[{id:'a',label:'A',active:'false'},option('b','B')],[{id:7,label:'A',active:true},option('b','B')],[{id:'a',label:'A',active:true,score:1},option('b','B')]]){
 rejected('define','bad-'+(++sequence),0,def('Invalid',options));
}
no(()=>CT.normalizeDefinition(def('Mixed',[option('a',' Ａ '),option('b','A')])));
no(()=>CT.normalizeDefinition({...numeric,options:[option('a','A'),option('b','B')]}));
eq(CT.normalizeDefinition({...numeric,options:null}),numeric);
console.log('PASS P4-02 strict counts, active state, labels, NFKC input normalization and duplicate rejection');

// 3. Rename produces a new immutable definition, never rewriting historical values.
const v1=clone(d().versions[0]);
const renamed=def('Mood',[option('good','Good'),option('normal','Fine'),option('bad','Bad')]);
command('revise','mood',1,{definition:renamed,confirm_schema_change:false});
eq(d().versions[0],v1);eq(r('normal-old').definition_version,1);eq(r('normal-old').value,val('normal','Normal'));
rejected('record','forged-old-label',2,{tracker_id:'mood',definition_version:2,event:ev(val('normal','Normal'))},/不一致/);
command('record','normal-new',2,{tracker_id:'mood',definition_version:2,event:ev(val('normal','Fine'))});
eq(CT.lastValue(s,'pet-a','mood').value.option_id,'bad'); // Stable ordering chooses bad-old first; it remains active.
const onlyOld=clone(s);onlyOld.pets[0].records=onlyOld.pets[0].records.filter(x=>x.id==='normal-old');
eq(CT.lastValue(onlyOld,'pet-a','mood').value,val('normal','Fine'),'Same-last follows the current label without changing history');
eq(r('normal-old').value.label,'Normal');
console.log('PASS P4-03 rename preserves immutable history and resolves same-last by stable option ID');

// 4. Deactivate/reactivate is a version change; inactive choices cannot be newly selected.
const inactive=def('Mood',[option('good','Good'),option('normal','Fine'),option('bad','Bad',false)]);
command('revise','mood',2,{definition:inactive,confirm_schema_change:false});
rejected('record','inactive-new',3,{tracker_id:'mood',definition_version:3,event:ev(val('bad','Bad'))},/停用/);
eq(CT.lastValue(s,'pet-a','mood').value.option_id,'normal');
no(()=>CT.choiceValue(d().versions.at(-1),'bad'),/停用/);eq(CT.choiceValue(d().versions.at(-1),'bad',{allowInactive:true}),val('bad','Bad'));
command('revise','mood',3,{definition:renamed,confirm_schema_change:false});eq(d().versions.at(-1).options[2].active,true);
console.log('PASS P4-04 deactivation blocks new values, supports current same-last and can be reversed');

// 5. Reorder and append retain IDs; old definition arrays remain untouched.
const v4=clone(d().versions.at(-1));
const reordered=def('Mood',[option('excellent','Excellent'),option('bad','Bad'),option('normal','Fine'),option('good','Good')]);
command('revise','mood',4,{definition:reordered,confirm_schema_change:false});
eq(d().versions[3],v4);eq(d().versions.at(-1).options.map(x=>x.id),['excellent','bad','normal','good']);
eq(r('normal-old').value,val('normal','Normal'));
console.log('PASS P4-05 reorder and append create a version while preserving IDs and prior arrays');

// 6. A used option remains present even when every referring record is withdrawn.
command('withdraw','bad-old',1,null);
const removed=def('Mood',[option('excellent','Excellent'),option('normal','Fine'),option('good','Good')]);
rejected('revise','mood',5,{definition:removed,confirm_schema_change:false},/不能刪除/);
command('define','unused-options',0,def('Unused',[option('a','A'),option('b','B'),option('c','C')]));
command('revise','unused-options',1,{definition:def('Unused',[option('a','A'),option('b','B')]),confirm_schema_change:false});
eq(d('unused-options').versions.at(-1).options.length,2);
console.log('PASS P4-06 recorded option IDs cannot be removed, including withdrawn history');

// 7. Old edits use their original version; changing dates/notes does not silently rebind.
const originalCreated=r('normal-old').created_at;
command('edit','normal-old',1,ev(val('normal','Normal'),'note corrected'));
eq(r('normal-old').definition_version,1);eq(r('normal-old').created_at,originalCreated);
rejected('edit','normal-old',2,ev(val('normal','Fine')),/不一致/);
command('edit','normal-old',2,ev(val('good','Good'),'original-version alternative'));
eq(r('normal-old').definition_version,1);eq(r('normal-old').value,val('good','Good'));
rejected('edit','normal-old',3,ev(val('excellent','Excellent')),/找不到/);
console.log('PASS P4-07 old edits keep their original version and reject new or forged snapshot labels');

// 8. Rebind is explicit, current-version-only, CAS guarded and replaces only the chosen record.
const rebind=(version,choice,confirm=true)=>({definition_version:version,event:ev(choice,'explicitly rebound'),confirm_definition_change:confirm});
rejected('rebind','normal-old',3,rebind(5,val('excellent','Excellent'),false),/確認/);
rejected('rebind','normal-old',3,rebind(4,val('normal','Fine')),/最新/);
rejected('rebind','normal-old',2,rebind(5,val('excellent','Excellent')),/其他操作/);
const beforeOther=clone(r('normal-new')),rebound=command('rebind','normal-old',3,rebind(5,val('excellent','Excellent')));
eq(r('normal-old').definition_version,5);eq(r('normal-old').value,val('excellent','Excellent'));eq(r('normal-old').id,'normal-old');
eq(r('normal-old').created_at,originalCreated);eq(r('normal-old').occurred_at,ev(null).occurred_at);eq(r('normal-old').utc_offset_minutes,480);eq(r('normal-old').revision,4);eq(r('normal-new'),beforeOther);
command('active','mood',5,{active:false});rejected('rebind','normal-new',1,rebind(5,val('excellent','Excellent')),/最新/);command('active','mood',6,{active:true});
console.log('PASS P4-08 explicit rebind validates current choice, confirmation, CAS and stable record identity');

// 9. Retry uses the exact operation receipt; no duplicate write or changed retry payload.
const beforeRetry=JSON.stringify(s),retry=CT.apply(s,'pet-a',rebound.q,now);
yes(retry.result.replayed);eq(JSON.stringify(retry.snapshot),beforeRetry);
no(()=>CT.apply(s,'pet-a',{...rebound.q,values:rebind(5,val('good','Good'))},now),/同一操作/);
yes(p().operations.some(o=>o.id===rebound.q.op_id&&JSON.parse(o.request).kind==='rebind'));
console.log('PASS P4-09 exact rebind retry receipts do not duplicate or reinterpret a command');

// 10. Counts use option IDs across renamed versions; ordinary display values remain text.
command('record','normal-another-old',7,{tracker_id:'mood',definition_version:5,event:ev(val('normal','Fine'))});
const summary=CT.summary(s,'pet-a','2026-11-11').find(x=>x.tracker_id==='mood');
eq(summary.count,3);eq(summary.choices.find(x=>x.option_id==='normal').count,2);yes(summary.values.every(x=>typeof x==='string'));
eq(CT.summary(s,'pet-a','2026-11-10').find(x=>x.tracker_id==='mood').choices,[]);
console.log('PASS P4-10 summaries count stable choices without scores or object-to-text corruption');

// 11. CSV exports historical labels and an option ID column, with formula guards.
command('define','formula',0,def('Formula',[option('fx','=1+1'),option('at','@SUM(A1)'),option('ok','Plain')]));
command('record','formula-row',1,{tracker_id:'formula',definition_version:1,event:ev(val('fx','=1+1'),'=PRIVATE')});
const csv=CT.exportCsv(s,'pet-a');yes(csv.startsWith('\ufeff'));yes(csv.includes('"選項編號"'));yes(csv.includes('"\'=1+1"'));yes(csv.includes('"\'=PRIVATE"'));yes(csv.includes('"fx"'));yes(!csv.includes('[object Object]'));
eq(legacyCsv.split('\r\n')[0],'\ufeff"紀錄編號","項目編號","項目名稱","輸入方式","定義版本","單位","日期","原事件時間 UTC","當時時區分鐘","數值或內容","備註","狀態","修改版本"');
console.log('PASS P4-11 CSV carries labels and IDs, blocks formulas and preserves the v1 column layout');

// 12. Legacy portable payloads remain exactly v1, without invented options/null keys.
const originalLegacy=JSON.parse(legacyText),restoredLegacy=CT.fromPortable(originalLegacy,['pet-a']);
eq(JSON.stringify(CT.toPortable(restoredLegacy,['pet-a'])),legacyText);
eq(CT.exportCsv(restoredLegacy,'pet-a'),legacyCsv);eq(restoredLegacy.version,1);
yes(!JSON.stringify(restoredLegacy).includes('options'));
console.log('PASS P4-12 legacy v1 JSON and CSV round-trip byte-for-byte');

// 13. Portable v2 excludes operations and rejects forged snapshots as a whole.
const portable=CT.toPortable(s),encoded=JSON.stringify(portable);eq(portable.version,2);yes(!encoded.includes('operations'));
const restored=CT.fromPortable(portable,['pet-a']);eq(CT.toPortable(restored),portable);eq(CT.pet(restored,'pet-a').operations,[]);
const alterations=[v=>v.version=1,v=>v.version=3,v=>v.pets[0].records.find(x=>x.id==='normal-new').value.label='Tampered',v=>v.pets[0].records.find(x=>x.id==='normal-new').value.option_id='absent',v=>v.pets[0].records.find(x=>x.id==='normal-new').value.extra='private',v=>v.pets[0].records.find(x=>x.id==='normal-new').value='Fine',v=>v.pets[0].definitions.find(x=>x.id==='mood').versions[0].options[0].active='yes',v=>v.pets[0].definitions.find(x=>x.id==='mood').versions[0].options[1].id='good',v=>v.pets[0].definitions.find(x=>x.id==='mood').versions[0].options[1].label='good',v=>delete v.pets[0].definitions.find(x=>x.id==='mood').versions[0].options,v=>v.pets[0].records.find(x=>x.id==='normal-new').definition_version=999];
for(const change of alterations){const invalid=clone(portable);change(invalid);const before=JSON.stringify(invalid);no(()=>CT.fromPortable(invalid,['pet-a']));eq(JSON.stringify(invalid),before);eq(JSON.stringify(portable),encoded)}
no(()=>CT.fromPortable(portable,['pet-b']));
console.log('PASS P4-13 v2 portable round-trip and atomic forged option/version rejection');

// 14. Choices remain scoped to a tracker and pet, including identical local option IDs.
command('define','pet-b-mood',0,def('Mood',[option('normal','Different pet normal'),option('good','Different pet good')]),'pet-b');
const beforeB=JSON.stringify(p('pet-b'));
rejected('record','foreign-row',1,{tracker_id:'mood',definition_version:5,event:ev(val('normal','Fine'))},/停用|版本|項目/,'pet-b');
command('record','pet-b-row',1,{tracker_id:'pet-b-mood',definition_version:1,event:ev(val('normal','Different pet normal'))},'pet-b');
yes(beforeB!==JSON.stringify(p('pet-b')));eq(r('normal-new').value,val('normal','Fine'));
yes(!CT.exportCsv(s,'pet-a').includes('Different pet normal'));eq(CT.summary(s,'pet-b','2026-11-11').find(x=>x.tracker_id==='pet-b-mood').count,1);
console.log('PASS P4-14 tracker/pet isolation preserves independent choices and excludes foreign exports');

// 15. Input-kind migration requires acknowledgement and retains every historical definition.
const beforeChoiceHistory=clone(d().versions);
rejected('revise','mood',7,{definition:{name:'Mood',kind:'text',unit:'',min:null,max:null},confirm_schema_change:false},/確認/);
command('revise','mood',7,{definition:{name:'Mood',kind:'text',unit:'',min:null,max:null},confirm_schema_change:true});
eq(d().versions.slice(0,5),beforeChoiceHistory);eq(r('normal-new').definition_version,2);eq(CT.toPortable(s).version,2);
rejected('rebind','normal-new',1,rebind(6,val('normal','Fine')),/最新/);
const frozen=JSON.stringify(s);CT.validate(s);eq(JSON.stringify(s),frozen);
console.log('PASS P4-15 type migration preserves all choice history and never silently downgrades v2');
console.log('PASS P4 choice contract: '+checks+' assertions across fifteen real capabilities');
