'use strict';
/* CC3 uses the production pure contract and synthetic pets only. No browser/network/SQL. */
const assert=require('node:assert/strict'),CT=require('../../features/custom-trackers.js');
let checks=0,seq=0,s=CT.empty();
const now='2026-11-11T04:00:00.000Z',clone=v=>JSON.parse(JSON.stringify(v));
const eq=(a,b,message)=>{checks++;assert.deepEqual(a,b,message)},yes=(v,message)=>{checks++;assert.ok(v,message)},no=(fn,re=/./)=>{checks++;assert.throws(fn,re)};
const option=(id,label,active=true)=>({id,label,active}),choice=(option_id,label)=>({option_id,label});
const field=(id,name,kind='number',extra={})=>({id,name,kind,unit:kind==='number'?'mL':'',min:null,max:null,active:true,required:false,...extra});
const form=(name,fields)=>({name,kind:'form',unit:'',min:null,max:null,fields});
const ev=(value,note='')=>({occurred_on:'2026-11-11',occurred_at:'2026-11-11T03:30:00.000Z',utc_offset_minutes:480,value,note});
const p=(pet='pet-a')=>CT.pet(s,pet),d=(id='daily',pet='pet-a')=>p(pet).definitions.find(x=>x.id===id),r=(id,pet='pet-a')=>p(pet).records.find(x=>x.id===id);
function command(kind,id,base,values,pet='pet-a',op_id='cc3-op-'+(++seq)){
 const q={op_id,kind,id,base,values},out=CT.apply(s,pet,q,now);s=out.snapshot;return {q,result:out.result};
}
function rejected(kind,id,base,values,re=/./,pet='pet-a'){
 const before=JSON.stringify(s);no(()=>command(kind,id,base,values,pet),re);eq(JSON.stringify(s),before,'Rejected whole-form operations leave all source data unchanged');
}
const fields=[field('water','Water','number',{min:0,max:1000,required:true}),field('mass','Food','number',{unit:'g',min:0,max:100}),field('done','Completed','check',{required:true}),field('clock','Time','time'),field('words','Description','text'),field('mood','Mood','choice',{options:[option('okay','Okay'),option('rest','Resting'),option('old','Old',false)]})];
const initial=form('Daily observations',fields);

// CC3-01: 2–6 stable-ID fields and the v3 boundary, with no changes to scalar payloads.
command('define','legacy',0,{name:'Legacy water',kind:'number',unit:'mL',min:null,max:null});
command('record','legacy-zero',1,{tracker_id:'legacy',definition_version:1,event:ev(0)});
const legacyText=JSON.stringify(CT.toPortable(s)),legacyCsv=CT.exportCsv(s,'pet-a');
eq(s.version,1);command('define','daily',0,initial);eq(s.version,3);eq(d().versions[0].fields,fields);
command('define','two',0,form('Two fields',fields.slice(0,2)));
for(const bad of [[],fields.slice(0,1),[...fields,field('seventh','Seventh')]])no(()=>CT.normalizeDefinition(form('Bad count',bad)),/2～6/);
for(const alter of [x=>x.extra=true,x=>x.fields[0].extra=true,x=>x.fields[1].id='water',x=>x.fields[1].name='water',x=>x.fields[0].active='yes',x=>delete x.fields[0].required,x=>x.fields.forEach(f=>f.active=false),x=>x.fields[0].kind='form',x=>x.fields[0].fields=[]]){const bad=clone(initial);alter(bad);no(()=>CT.normalizeDefinition(bad))}
no(()=>CT.normalizeDefinition({name:'Bad scalar',kind:'text',unit:'',min:null,max:null,fields:[]}));
console.log('PASS CC3-01 bounded stable-ID form definitions, strict keys and v3 upgrade');

// CC3-02: one true record owns mixed typed fields, one event zone and one operation.
const full={water:0,mass:12.5,done:false,clock:'00:00',words:'原文 🐈 =not a formula',mood:choice('okay','Okay')};
const first=command('record','complete',1,{tracker_id:'daily',definition_version:1,event:ev(full,'=private note')});
eq(r('complete').value,full);eq(r('complete').definition_version,1);eq(r('complete').utc_offset_minutes,480);eq(p().records.filter(x=>x.tracker_id==='daily').length,1);
for(const values of [{...full,water:'0'},{...full,done:'false'},{...full,clock:'24:00'},{...full,words:''},{...full,mood:choice('okay','Forged')},{...full,mood:'Okay'},{...full,unexpected:1}])rejected('record','typed-'+(++seq),1,{tracker_id:'daily',definition_version:1,event:ev(values)});
console.log('PASS CC3-02 mixed number/check/time/text/choice values in one atomic record');

// CC3-03: absent optional fields are not zero/false/null; required errors name the field.
command('record','minimal',1,{tracker_id:'daily',definition_version:1,event:ev({water:0,done:false})});
eq(Object.keys(r('minimal').value),['water','done']);yes(!Object.hasOwn(r('minimal').value,'mass'));eq(r('minimal').value.done,false);
rejected('record','missing-required',1,{tracker_id:'daily',definition_version:1,event:ev({water:0})},/Completed/);
rejected('record','missing-water',1,{tracker_id:'daily',definition_version:1,event:ev({done:false})},/Water/);
for(const value of [null,undefined])rejected('record','optional-null-'+(++seq),1,{tracker_id:'daily',definition_version:1,event:ev({...full,mass:value})});
console.log('PASS CC3-03 optional omission, explicit zero/false and field-specific required failures');

// CC3-04: distinct original units/bounds do not convert or total across fields.
for(const value of [-0.1,1000.000001])rejected('record','water-bound-'+(++seq),1,{tracker_id:'daily',definition_version:1,event:ev({...full,water:value})},/Water.*上下限/);
rejected('record','food-bound',1,{tracker_id:'daily',definition_version:1,event:ev({...full,mass:101})},/Food.*上下限/);
let summaries=CT.fieldSummary(s,'pet-a','2026-11-11','daily');eq(summaries.find(x=>x.field_id==='water').total,0);eq(summaries.find(x=>x.field_id==='mass').total,12.5);eq(summaries.find(x=>x.field_id==='water').unit,'mL');eq(summaries.find(x=>x.field_id==='mass').unit,'g');eq(summaries.find(x=>x.field_id==='done').no,2);
const untouched=clone(d().versions[0]),reordered=form('Daily observations',[fields[5],fields[3],fields[2],fields[1],fields[4],fields[0]]);
console.log('PASS CC3-04 independent units, per-field limits and separate numeric summaries');

// CC3-05: reordering changes only the definition order, not field-to-value assignment.
command('revise','daily',1,{definition:reordered,confirm_schema_change:false});eq(d().versions[0],untouched);eq(d().versions.at(-1).fields.map(f=>f.id),['mood','clock','done','mass','words','water']);eq(r('complete').value,full);
eq(CT.history(s,'pet-a',{trackerId:'daily'}).rows.find(x=>x.id==='complete').definition.fields[0].id,'water');
console.log('PASS CC3-05 reordered fields preserve IDs and original record definitions');

// CC3-06: renamed field/choice labels remain immutable in old records.
const renamed=clone(reordered);renamed.fields.find(f=>f.id==='water').name='Drinking water';renamed.fields.find(f=>f.id==='mood').options[0].label='Comfortable';
command('revise','daily',2,{definition:renamed,confirm_schema_change:false});eq(d().versions[0].fields[0].name,'Water');eq(r('complete').value.mood.label,'Okay');eq(d().versions.at(-1).fields.find(f=>f.id==='mood').options[0].label,'Comfortable');
rejected('record','stale-form',1,{tracker_id:'daily',definition_version:1,event:ev(full)},/版本/);
console.log('PASS CC3-06 immutable historical field and choice labels with stale-form rejection');

// CC3-07: adding a field never backfills older values; unused fields can be replaced.
command('define','growing',0,form('Growing form',[field('a','A','check'),field('b','B','text')]));
command('record','growing-old',1,{tracker_id:'growing',definition_version:1,event:ev({a:false})});
const grown=form('Growing form',[field('a','A','check'),field('b','B','text'),field('c','C','number',{unit:'min',required:true})]);
command('revise','growing',1,{definition:grown,confirm_schema_change:false});yes(!Object.hasOwn(r('growing-old').value,'c'));eq(CT.history(s,'pet-a',{trackerId:'growing'}).rows[0].definition.fields.length,2);
const grown2=form('Growing form',[field('a','A','check'),field('c','C','number',{unit:'min',required:true})]);command('revise','growing',2,{definition:grown2,confirm_schema_change:false});eq(d('growing').versions.at(-1).fields.length,2);
console.log('PASS CC3-07 appended fields do not backfill older events or omitted values');

// CC3-08: used field/choice IDs survive deactivation, withdrawal and attempted deletion.
const inactive=clone(renamed);inactive.fields.find(f=>f.id==='words').active=false;inactive.fields.find(f=>f.id==='mood').options[0].active=false;
command('revise','daily',3,{definition:inactive,confirm_schema_change:false});
rejected('record','inactive-field',4,{tracker_id:'daily',definition_version:4,event:ev({...full,mood:choice('rest','Resting')})},/停用/);
const activeValues={water:0,done:false,mood:choice('rest','Resting')};command('record','active-only',4,{tracker_id:'daily',definition_version:4,event:ev(activeValues)});
rejected('record','inactive-option',4,{tracker_id:'daily',definition_version:4,event:ev({water:0,done:false,mood:choice('okay','Comfortable')})},/停用/);
command('withdraw','complete',1,null);const removed=clone(inactive);removed.fields=removed.fields.filter(f=>f.id!=='words');rejected('revise','daily',4,{definition:removed,confirm_schema_change:false},/欄位不能刪除/);
const removedChoice=clone(inactive);removedChoice.fields.find(f=>f.id==='mood').options=removedChoice.fields.find(f=>f.id==='mood').options.filter(o=>o.id!=='okay');rejected('revise','daily',4,{definition:removedChoice,confirm_schema_change:false},/選項不能刪除/);
command('restore','complete',2,null);command('revise','daily',4,{definition:renamed,confirm_schema_change:false});eq(d().versions.at(-1).fields.find(f=>f.id==='words').active,true);
console.log('PASS CC3-08 deactivation/reactivation and history-safe field/choice retention');

// CC3-09: clone structure creates new IDs without copying any source event/history.
let ids=0;const sourceBefore=JSON.stringify(d().versions.at(-1)),copied=CT.cloneDefinition(d().versions.at(-1),{name:'Copy observations',idFactory:()=>'copy-'+(++ids)});
eq(JSON.stringify(d().versions.at(-1)),sourceBefore);yes(copied.fields.every(f=>!fields.some(old=>old.id===f.id)));yes(copied.fields.find(f=>f.kind==='choice').options.every(o=>!fields[5].options.some(old=>old.id===o.id)));
command('define','copy-daily',0,copied);eq(p().records.filter(x=>x.tracker_id==='copy-daily').length,0);no(()=>CT.cloneDefinition(d().versions.at(-1),{idFactory:()=>fields[0].id}),/全新/);no(()=>CT.cloneDefinition(d().versions.at(-1),{idFactory:()=> 'repeat'}),/全新/);
console.log('PASS CC3-09 structure-only cloning with fresh field/option IDs');

// CC3-10: a complete form commits/retries as one CAS receipt; invalid fields commit nothing.
const committed=JSON.stringify(s),replayed=CT.apply(s,'pet-a',first.q,now);yes(replayed.result.replayed);eq(JSON.stringify(replayed.snapshot),committed);
no(()=>CT.apply(s,'pet-a',{...first.q,values:{...first.q.values,event:ev({...full,water:1})}},now),/同一操作/);
rejected('record','bad-last-field',5,{tracker_id:'daily',definition_version:5,event:ev({water:0,done:false,mood:choice('rest','Resting'),clock:'29:00'})});
eq(p().operations.filter(o=>o.id===first.q.op_id).length,1);eq(r('complete').revision,3);eq(r('complete').occurred_at,ev(null).occurred_at);
console.log('PASS CC3-10 all-field atomic validation, one fixed retry receipt and stable event metadata');

// CC3-11: same-last produces a partial compatible draft, using current stable-choice labels.
const onlyComplete=clone(s);onlyComplete.pets[0].records=onlyComplete.pets[0].records.filter(x=>x.tracker_id!=='daily'||x.id==='complete');
let last=CT.lastValue(onlyComplete,'pet-a','daily');eq(last.value.mood,choice('okay','Comfortable'));eq(last.value.water,0);eq(last.value.done,false);eq(last.value.clock,'00:00');yes(!Object.hasOwn(last,'occurred_at'));eq(last.note,'=private note');
const noDefaults=CT.lastValue(s,'pet-a','growing');eq(noDefaults.value,{a:false});yes(!Object.hasOwn(noDefaults.value,'c'));
const changedUnits=clone(renamed);changedUnits.fields.find(f=>f.id==='water').unit='L';
rejected('revise','daily',5,{definition:changedUnits,confirm_schema_change:false},/確認/);
command('revise','daily',5,{definition:changedUnits,confirm_schema_change:true});last=CT.lastValue(s,'pet-a','daily');yes(!Object.hasOwn(last.value,'water'));eq(last.value.done,false);
console.log('PASS CC3-11 current-compatible drafts preserve false/zero and never copy old event time');

// CC3-12: old edits stay in their original schema/units and retain source record identity.
const originalCreated=r('complete').created_at;command('edit','complete',3,ev({...full,water:0.1},'Old version corrected'));eq(r('complete').definition_version,1);eq(r('complete').created_at,originalCreated);eq(r('complete').value.mood.label,'Okay');
rejected('edit','complete',4,ev({...full,mood:choice('okay','Comfortable')}),/不一致/);
rejected('edit','complete',3,ev(full),/其他操作/);eq(CT.history(s,'pet-a',{trackerId:'daily'}).rows.find(x=>x.id==='complete').definition.fields[0].unit,'mL');
console.log('PASS CC3-12 CAS edits keep the original complete field version and original units');

// CC3-13: explicit stable-ID rebind previews never guess names or silently keep incompatible units.
const preview=CT.formRebindPreview(s,'pet-a','complete');eq(preview.definition_version,6);yes(!Object.hasOwn(preview.value,'water'));eq(preview.fields.find(f=>f.id==='water').status,'unmapped');eq(preview.value.mood,choice('okay','Comfortable'));
const growingPreview=CT.formRebindPreview(s,'pet-a','growing-old');eq(growingPreview.fields.find(f=>f.id==='c').status,'new');eq(growingPreview.fields.find(f=>f.id==='b').status,'unmapped');eq(growingPreview.value,{a:false});
const rebind=(value,confirm=true,version=6)=>({definition_version:version,event:ev(value,'Confirmed rebind'),confirm_definition_change:confirm});
rejected('rebind','complete',4,rebind({...preview.value,water:0.2},false),/確認/);rejected('rebind','complete',4,rebind({...preview.value,water:0.2},true,5),/最新/);
rejected('rebind','complete',3,rebind({...preview.value,water:0.2}),/其他操作/);
const rebound=command('rebind','complete',4,rebind({...preview.value,water:0.2}));eq(r('complete').definition_version,6);eq(r('complete').id,'complete');eq(r('complete').created_at,originalCreated);eq(r('minimal').definition_version,1);
const retry=CT.apply(s,'pet-a',rebound.q,now);yes(retry.result.replayed);eq(retry.snapshot,s);command('active','daily',6,{active:false});no(()=>CT.formRebindPreview(s,'pet-a','complete'));rejected('rebind','complete',5,rebind(r('complete').value),/最新/);command('active','daily',7,{active:true});
console.log('PASS CC3-13 explicit latest-version rebind with stable-ID preview, confirmation and CAS');

// CC3-14: per-field history/summary keeps original names, missing values and unit groups separate.
summaries=CT.fieldSummary(s,'pet-a','2026-11-11','daily');eq(summaries.filter(x=>x.field_id==='water').map(x=>x.unit).sort(),['L','mL']);eq(summaries.find(x=>x.field_id==='water'&&x.unit==='L').total,0.2);eq(summaries.find(x=>x.field_id==='water'&&x.unit==='mL').total,0);eq(summaries.find(x=>x.field_id==='mass').total,12.5);eq(summaries.find(x=>x.field_id==='mood').choices.reduce((n,x)=>n+x.count,0),2);
const ordinary=CT.summary(s,'pet-a','2026-11-11').find(x=>x.tracker_id==='daily'&&x.kind==='form');eq(ordinary.count,3);eq(ordinary.values,[]);yes(ordinary.fields.some(x=>x.field_id==='done'&&x.no===3));
eq(CT.fieldSummary(s,'pet-b','2026-11-11'),[]);eq(CT.fieldSummary(s,'pet-a','2026-11-10','growing').find(x=>x.field_id==='c').total,null);
command('define','foreign',0,form('Foreign form',[field('water','Foreign water'),field('done','Foreign check','check')]),'pet-b');command('record','foreign-row',1,{tracker_id:'foreign',definition_version:1,event:ev({water:999})},'pet-b');yes(!CT.exportCsv(s,'pet-a').includes('Foreign water'));
console.log('PASS CC3-14 original full history and per-field summaries without mixed units or scores');

// CC3-15: v3 portable/CSV preserves field IDs, historical names, omitted values and old bytes.
command('record','export-formula',8,{tracker_id:'daily',definition_version:6,event:ev({water:0,done:false,mood:choice('okay','Comfortable')},'=private note')});
const csv=CT.exportCsv(s,'pet-a');yes(csv.includes('"欄位編號","當時欄位名稱","欄位填寫狀態"'));yes(csv.includes('"water","Water","已填寫"'));yes(csv.includes('"mass","Food","未填寫"'));yes(csv.includes('"mood","Mood","已填寫"'));yes(csv.includes('"okay"'));yes(csv.includes('"false"'));yes(csv.includes('"0"'));yes(csv.includes('"\'=private note"'));yes(!csv.includes('[object Object]'));
const portable=CT.toPortable(s),encoded=JSON.stringify(portable);eq(portable.version,3);yes(!encoded.includes('operations'));eq(CT.toPortable(CT.fromPortable(portable,['pet-a','pet-b'])),portable);
const changes=[v=>v.version=2,v=>v.pets[0].definitions.find(x=>x.id==='daily').versions[0].fields[0].extra='x',v=>v.pets[0].definitions.find(x=>x.id==='daily').versions[0].fields[0].kind='form',v=>v.pets[0].definitions.find(x=>x.id==='daily').versions[0].fields[0].active=0,v=>v.pets[0].records.find(x=>x.id==='minimal').value.extra=1,v=>v.pets[0].records.find(x=>x.id==='minimal').value.done=null,v=>v.pets[0].records.find(x=>x.id==='complete').value.mood.label='Tampered'];
for(const change of changes){const bad=clone(portable);change(bad);const before=JSON.stringify(bad);no(()=>CT.fromPortable(bad,['pet-a','pet-b']));eq(JSON.stringify(bad),before);eq(JSON.stringify(portable),encoded)}
const old=CT.fromPortable(JSON.parse(legacyText),['pet-a']);eq(JSON.stringify(CT.toPortable(old)),legacyText);eq(CT.exportCsv(old,'pet-a'),legacyCsv);yes(!JSON.stringify(old).includes('fields'));
const scalar=clone(old);scalar.version=3;no(()=>CT.validate(scalar),/缺少/);
command('define','after-form-choice',0,{name:'Choice after form',kind:'choice',unit:'',min:null,max:null,options:[option('a','A'),option('b','B')]});eq(s.version,3);
// Acknowledged units are not repeatedly reconfirmed by later naming-only versions.
const renameOnly=clone(changedUnits);renameOnly.fields.find(f=>f.id==='mass').name='Food amount';command('revise','daily',8,{definition:renameOnly,confirm_schema_change:false});eq(s.version,3);eq(d().versions.at(-1).fields.find(f=>f.id==='water').unit,'L');
// Historical form definitions keep portable v3 even after a confirmed scalar migration.
rejected('revise','daily',9,{definition:{name:'Daily observations',kind:'text',unit:'',min:null,max:null},confirm_schema_change:false},/確認/);
command('revise','daily',9,{definition:{name:'Daily observations',kind:'text',unit:'',min:null,max:null},confirm_schema_change:true});eq(CT.toPortable(s).version,3);eq(r('complete').definition_version,6);
// A dropped never-used form has only a local operation receipt; portable removes that receipt.
let temporary=CT.apply(CT.empty(),'temporary-pet',{op_id:'temp-define',kind:'define',id:'temp',base:0,values:form('Temporary',[field('first','First','check'),field('second','Second','text')])},now).snapshot;
temporary=CT.apply(temporary,'temporary-pet',{op_id:'temp-drop',kind:'drop',id:'temp',base:1,values:null},now).snapshot;eq(temporary.version,3);eq(CT.toPortable(temporary),{schema:'pawdays-custom-trackers-backup',version:1,pets:[]});
// An authentic v2 choice payload retains its exact JSON/CSV bytes with no form defaults.
let choiceOnly=CT.apply(CT.empty(),'v2-pet',{op_id:'v2-define',kind:'define',id:'v2',base:0,values:{name:'Choice',kind:'choice',unit:'',min:null,max:null,options:[option('a','A'),option('b','B')]}},now).snapshot;
choiceOnly=CT.apply(choiceOnly,'v2-pet',{op_id:'v2-record',kind:'record',id:'v2-row',base:1,values:{tracker_id:'v2',definition_version:1,event:ev(choice('a','A'))}},now).snapshot;
const oldV2Text=JSON.stringify(CT.toPortable(choiceOnly)),oldV2Csv=CT.exportCsv(choiceOnly,'v2-pet'),restoredV2=CT.fromPortable(JSON.parse(oldV2Text),['v2-pet']);eq(JSON.stringify(CT.toPortable(restoredV2)),oldV2Text);eq(CT.exportCsv(restoredV2,'v2-pet'),oldV2Csv);yes(!JSON.stringify(restoredV2).includes('fields'));
console.log('PASS CC3-15 strict v3 portable, per-field CSV and byte-exact legacy preservation');
console.log('PASS CC3 composite tracker contract: '+checks+' assertions across fifteen capabilities');
