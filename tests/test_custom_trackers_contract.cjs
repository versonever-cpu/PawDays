/* Real contract tests: no browser, external services or private records. */
const assert=require('node:assert/strict'),CT=require('../features/custom-trackers.js');
let state=CT.empty(),sequence=0,checks=0;
const now='2026-10-31T04:00:00.000Z',event=(value,note='')=>({occurred_on:'2026-10-30',occurred_at:'2026-10-30T04:30:00.000Z',utc_offset_minutes:480,value,note});
const def=(name,kind='number',unit='ml',min=null,max=null)=>({name,kind,unit:kind==='number'?unit:'',min,max});
function run(kind,id,base,values,pet='p1',op='op-'+(++sequence)){const q={op_id:op,kind,id,base,values},out=CT.apply(state,pet,q,now);state=out.snapshot;return {q,result:out.result}}
function rejects(fn,pattern){checks++;assert.throws(fn,pattern)}
function ok(value,message){checks++;assert.ok(value,message)}
function equal(a,b){checks++;assert.deepEqual(a,b)}
const pet=()=>CT.pet(state,'p1'),definition=id=>pet().definitions.find(d=>d.id===id),row=id=>pet().records.find(r=>r.id===id);
// Preserve the legacy four-type fixture; choice definitions require their own options.
for(const kind of ['number','check','time','text'])run('define','d-'+kind,0,def(CT.TYPES[kind],kind));
run('define','other-owner-pet',0,def('數值'), 'p2');
equal(pet().definitions.length,4);equal(CT.pet(state,'p2').definitions.length,1);
const zero=run('record','zero',1,{tracker_id:'d-number',definition_version:1,event:event(0)});
run('record','false',1,{tracker_id:'d-check',definition_version:1,event:event(false)});
run('record','midnight',1,{tracker_id:'d-time',definition_version:1,event:event('00:00')});
run('record','note',1,{tracker_id:'d-text',definition_version:1,event:event('今天精神不錯 🐈','=SUM(1,1)')});
equal(row('zero').value,0);equal(row('false').value,false);equal(row('midnight').value,'00:00');
for(const bad of ['', '1e2','1E-2','+1','01','0x10','1,000','NaN','Infinity','0.1234567',{},[],null,Infinity,NaN])rejects(()=>CT.decimal(bad));
equal(CT.decimal('-0.5'),-0.5);equal(CT.decimal('0.000001'),0.000001);
for(const values of [def('x','bogus'),def('x','time','',1,2),def('x','number','ml',2,1),def('x','number','a\nb'),def('x','number','ml',NaN,null)])rejects(()=>run('define','bad-'+(++sequence),0,values));
rejects(()=>CT.normalizeDefinition({...def('x'),name:undefined}));rejects(()=>run('define','duplicate-name',0,def('數值')));
for(const value of ['yes',0,null])rejects(()=>run('record','bad-check-'+(++sequence),1,{tracker_id:'d-check',definition_version:1,event:event(value)}));
for(const value of ['24:00','12:60','9:00'])rejects(()=>run('record','bad-time-'+(++sequence),1,{tracker_id:'d-time',definition_version:1,event:event(value)}));
console.log('PASS C1/C2 all four types; explicit zero/false/midnight; decimal, bounds, names and typed values');

const before=JSON.stringify(row('zero'));
rejects(()=>run('revise','d-number',1,{definition:def('新單位','number','g'),confirm_schema_change:false}),/新版本/);
run('revise','d-number',1,{definition:def('新單位','number','g',1,100),confirm_schema_change:true});
equal(JSON.stringify(row('zero')),before);equal(definition('d-number').versions[0].unit,'ml');
run('record','new-unit',2,{tracker_id:'d-number',definition_version:2,event:event(5)});
rejects(()=>run('record','old-form',1,{tracker_id:'d-number',definition_version:1,event:event(3)}),/版本/);
run('edit','zero',1,event(0.3,'舊版仍依 ml'));
equal(row('zero').definition_version,1);equal(CT.history(state,'p1').rows.find(r=>r.id==='zero').definition.unit,'ml');
rejects(()=>run('record','too-low',2,{tracker_id:'d-number',definition_version:2,event:event(0)}),/上下限/);
console.log('PASS C3 immutable definition versions and original units; schema-change acknowledgement; stale form refusal');

for(const invalid of [{...event(4),occurred_on:'2026-10-29'},{...event(4),utc_offset_minutes:841},{...event(4),utc_offset_minutes:480.5},{...event(4),occurred_at:'2026-02-30T04:30:00.000Z'},{...event(4),occurred_on:'2026-02-30'},{...event(4),occurred_at:'2026-11-03T04:30:00.000Z',occurred_on:'2026-11-03'}])rejects(()=>run('record','bad-event-'+(++sequence),2,{tracker_id:'d-number',definition_version:2,event:invalid}));
equal(row('zero').occurred_on,'2026-10-30');equal(row('zero').utc_offset_minutes,480);
for(let i=0;i<24;i++)run('record','page-'+String(i).padStart(2,'0'),1,{tracker_id:'d-text',definition_version:1,event:event('同時段 '+i)});
const page1=CT.history(state,'p1',{limit:20}),page2=CT.history(state,'p1',{limit:20,cursor:page1.next});
equal(new Set([...page1.rows,...page2.rows].map(r=>r.id)).size,pet().records.length);equal(CT.history(state,'p2').total,0);
equal(CT.history(state,'p1',{from:'2026-10-31',to:'2026-10-31'}).total,0);rejects(()=>CT.history(state,'p1',{from:'2026-10-31',to:'2026-10-30'}));
console.log('PASS C4/C5 date/time/offset integrity and invalid events; stable 20-row paging without duplicate or cross-pet rows');

run('active','d-number',2,{active:false});rejects(()=>run('record','paused',3,{tracker_id:'d-number',definition_version:2,event:event(4)}),/停用/);
run('active','d-number',3,{active:true});rejects(()=>run('drop','d-number',4,null),/歷史/);
run('define','unused',0,def('未使用'));run('drop','unused',1,null);ok(!definition('unused'));
const frozen=JSON.stringify(state),replay=CT.apply(state,'p1',zero.q,now);ok(replay.result.replayed);equal(JSON.stringify(replay.snapshot),frozen);
rejects(()=>CT.apply(state,'p1',{...zero.q,values:{...zero.q.values,event:event(1)}},now),/同一操作/);
rejects(()=>run('define','zero',0,def('編號撞車')),/編號/);
equal(CT.lastValue(state,'p1','d-check').value,false);equal(CT.lastValue(state,'p1','d-number').value,5);
console.log('PASS C6/C7 deactivate/reactivate, history-safe deletion, fixed-operation retries and same-last false/compatible-unit values');

run('withdraw','zero',2,null);ok(row('zero').withdrawn);equal(CT.history(state,'p1').total,pet().records.length-1);
rejects(()=>run('restore','zero',2,null),/其他操作/);run('restore','zero',3,null);equal(row('zero').withdrawn,false);
rejects(()=>run('edit','zero',1,event(9)),/其他操作/);equal(row('zero').value,0.3);
run('define','fraction',0,def('小數合計','number','次'));run('define','unknown',0,def('尚未填寫'));
run('record','fraction-a',1,{tracker_id:'fraction',definition_version:1,event:event(0.1)});run('record','fraction-b',1,{tracker_id:'fraction',definition_version:1,event:event(0.2)});
const summary=CT.summary(state,'p1','2026-10-30');equal(summary.find(g=>g.tracker_id==='fraction').total,0.3);equal(summary.find(g=>g.tracker_id==='unknown').total,null);
equal(summary.filter(g=>g.tracker_id==='d-number').map(g=>g.unit).sort(),['g','ml']);equal(summary.find(g=>g.kind==='check').no,1);ok(summary.find(g=>g.kind==='text').values.includes('今天精神不錯 🐈'));
console.log('PASS C8/C9 CAS edit/withdraw/restore, withdrawn filtering, exact decimal totals, unknown != zero and separate units/types');

const portable=CT.toPortable(state,['p1','p2']);ok(!JSON.stringify(portable).includes('operations'));const restored=CT.fromPortable(portable,['p1','p2']);equal(CT.toPortable(restored),portable);
for(const mutate of [p=>p.owner_id='other',p=>p.pets[0].owner_id='other',p=>p.pets[0].records[0].definition_version=999,p=>p.pets[0].records[0].value=NaN,p=>p.pets[0].definitions[0].versions.reverse(),p=>p.pets.push({...p.pets[0]}),p=>p.pets[0].records.push({...p.pets[0].records[0]})]){const bad=structuredClone(portable);mutate(bad);rejects(()=>CT.fromPortable(bad,['p1','p2']))}
const proto=JSON.parse(JSON.stringify(portable).replace('"schema":','"__proto__":{},"schema":'));rejects(()=>CT.fromPortable(proto,['p1','p2']));rejects(()=>CT.fromPortable(portable,['p2']));
const huge=structuredClone(portable);huge.pets[0].records=Array.from({length:700},(_,i)=>({...huge.pets[0].records.find(r=>r.id==='zero'),id:'huge-'+i,note:'a'.repeat(1000)}));rejects(()=>CT.fromPortable(huge,['p1','p2']),/512 KB/);
let csv=CT.exportCsv(state,'p1');ok(csv.startsWith('\ufeff'));ok(csv.includes("'=SUM(1,1)"));ok(csv.includes('"0.3"'));ok(csv.includes('"480"'));ok(csv.includes('"數值"'));
run('record','negative',1,{tracker_id:'fraction',definition_version:1,event:event(-0.5,'\u200b=HYPERLINK("bad")')});csv=CT.exportCsv(state,'p1');ok(csv.includes('"-0.5"'));ok(csv.includes("'\u200b=HYPERLINK"));
equal(CT.scopeKey('guest',null),'pawdays-custom-trackers:["guest",null]');ok(CT.scopeKey('cloud','u1')!==CT.scopeKey('cloud','u2'));rejects(()=>CT.scopeKey('guest','u1'));rejects(()=>CT.scopeKey('cloud',null));
console.log('PASS C10 separate portable block, strict forged-payload rejection, receipt exclusion and safe version/unit/zone-preserving CSV');
console.log('PASS custom tracker contract: '+checks+' assertions across the ten assigned tasks');

// P4 choice uses its own definitions; every legacy assertion above remains intact.
require("./fixtures/p4_choice_contract_cases.cjs");
require("node:child_process").execFileSync(process.execPath,["scripts/sync_tracker_choice_ui.cjs","--check"],{stdio:"inherit"});

require("./fixtures/record_photo_contract_cases.cjs");
require("./fixtures/composite_tracker_contract_cases.cjs");
require("./fixtures/visit_agenda_contract_cases.cjs");
require("./fixtures/temporary_care_contract_cases.cjs");
require("node:child_process").execFileSync(process.execPath,["-e",require("node:fs").readFileSync("tests/fixtures/fund_original_currency_contract_cases.cjs","utf8"),"features/fund-original-currency.js"],{stdio:"inherit"});
require("node:child_process").execFileSync(process.execPath,["scripts/sync_continuation.cjs","--check"],{stdio:"inherit"});
require("node:child_process").execFileSync(process.execPath,["scripts/sync_record_photos.cjs","--check"],{stdio:"inherit"});
require("./fixtures/lab_reports_contract_cases.cjs");
require("node:child_process").execFileSync(process.execPath,["scripts/sync_lab_reports.cjs","--check"],{stdio:"inherit"});
require("node:child_process").execFileSync(process.execPath,["tests/fixtures/lab_reports_safety_cases.cjs"],{stdio:"inherit"});
