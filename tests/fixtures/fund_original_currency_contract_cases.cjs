const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const context={crypto:require('node:crypto').webcrypto};
vm.createContext(context);vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.F=PawDaysFundOriginalCurrency;',context);
const F=context.F,eq=(a,b)=>assert.equal(JSON.stringify(a),JSON.stringify(b)),raises=fn=>assert.throws(fn);
const now='2026-11-16T04:00:00.000Z',day='2026-11-16';let seq=0;
let state={pets:[{id:'mochi',name:'Synthetic Mochi',fund_target_minor:99999,profile_details:{currency:'TWD',emergency:{phone:'PRIVATE PHONE'},visit_agendas:{secret:'PRIVATE AGENDA'}}},{id:'biscuit',name:'Synthetic Biscuit',profile_details:{currency:'USD'}}],fund_transactions:[{id:'legacy-split',pet_id:'mochi',kind:'expense',occurred_on:day,amount_minor:125,note:'legacy split cents'},{id:'legacy-unknown',pet_id:'mochi',kind:'deposit',occurred_on:day,amount_minor:555,note:'unknown currency'}]};
function run(kind,values={},record_id,operation_id='op-'+(++seq)){const before=JSON.stringify(state),result=F.change(state,'mochi',{kind,record_id,values,operation_id},now,day);assert.equal(JSON.stringify(state),before,'pure changes must not mutate source');if(result.next)state=result.next;return result;}
// CC4-01: create owns its currency; invalid amount/date/currency inputs reject.
eq(F.amount('１２．３４','USD'),1234);raises(()=>F.amount('1e3','USD'));raises(()=>F.amount('1,200','TWD'));raises(()=>F.amount('1.5','TWD'));raises(()=>F.amount('0','USD'));raises(()=>F.amount('1.234','USD'));
raises(()=>run('entry',{currency:'JPY',amount_minor:100,kind:'deposit',date:day,note:''}));raises(()=>run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:'2026-02-30',note:''}));raises(()=>run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:'2026-11-17',note:''}));
const first=run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:day,note:'=SUM(1,2)'}).receipt.record_ids[0];assert.equal(state.fund_transactions.find(r=>r.id===first).record_currency,'USD');
// CC4-02: future default, never a history rewrite.
run('default',{currency:'USD'});run('default',{currency:'TWD'});assert.equal(state.fund_transactions.find(r=>r.id===first).record_currency,'USD');assert.equal(state.fund_transactions.find(r=>r.id===first).amount_minor,100);
// CC4-03: explicitly review a legacy fractional TWD amount, exact units retained.
raises(()=>run('review',{currency:'TWD',original_minor:126,confirm:true},'legacy-split'));raises(()=>run('review',{currency:'TWD',original_minor:125,confirm:false},'legacy-split'));
run('review',{currency:'TWD',original_minor:125,confirm:true},'legacy-split');assert.equal(state.fund_transactions.find(r=>r.id==='legacy-split').amount_minor,125);assert.equal(state.fund_transactions.find(r=>r.id==='legacy-unknown').record_currency,undefined);
// CC4-04: known same-currency balances exclude unknown.
eq(F.totals(F.known(state.fund_transactions,'mochi','TWD')),{deposit:0,expense:125,net:-125});eq(F.totals(F.known(state.fund_transactions,'mochi','USD')),{deposit:100,expense:0,net:100});
// CC4-05: currency-pinned goal + achievement survive default changes.
run('goal',{currency:'USD',amount_minor:100});run('default',{currency:'USD'});const g=F.settings(state.pets[0]).goals[0];assert.equal(g.currency,'USD');assert.equal(g.history.length,1);assert.equal(g.history[0].currency,'USD');
// CC4-06: correction preserves row ID, changes no amount without explicit input.
raises(()=>run('edit',{currency:'TWD',amount_minor:200,kind:'deposit',date:day,note:'correction'},first));run('edit',{currency:'TWD',amount_minor:200,kind:'deposit',date:day,note:'correction',confirm_currency_change:true},first);assert.equal(state.fund_transactions.find(r=>r.id===first).amount_minor,200);
// CC4-07: classifications can be calculated only after explicit currency scope.
run('entry',{currency:'USD',amount_minor:250,kind:'expense',date:day,note:'分類：Vet\ncheckup'});run('entry',{currency:'TWD',amount_minor:500,kind:'expense',date:day,note:'分類：Vet\ncheckup'});assert.equal(F.totals(F.known(state.fund_transactions,'mochi','USD')).expense,250);
// CC4-08: period grouping retains each transaction's currency despite pet default.
const period=F.known(state.fund_transactions,'mochi','TWD').filter(r=>r.occurred_on>=day&&r.occurred_on<=day);assert.equal(F.totals(period).expense,625);
// CC4-09: scheduled template is pinned to USD; future default doesn't change use.
run('template',{currency:'USD',amount_minor:125,name:'Pinned food',category:'Food',repeat:'month',start:day,time:'09:30',count:2});const tid=F.settings(state.pets[0]).templates[0].id;run('default',{currency:'TWD'});const templateRow=run('template_use',{date:day},tid).receipt.record_ids[0];assert.equal(state.fund_transactions.find(r=>r.id===templateRow).record_currency,'USD');raises(()=>run('template_use',{date:day},tid));
// CC4-10: exact household shares, with fractional TWD preserved.
const splitId=run('split',{currency:'TWD',amount_minor:100,kind:'expense',date:day,note:'shared',names:['A','B','C'],weights:[1,1,1]}).receipt.record_ids[0];eq(state.fund_transactions.find(r=>r.id===splitId).record_household.shares.map(r=>r.amount_minor),[34,33,33]);
// CC4-11: paired manual exchange is one atomic pure result with shared source.
const fx={from_currency:'TWD',to_currency:'USD',from_minor:30000,to_minor:1000,date:day,rate:'0.03333333',rate_source:'Synthetic receipt',rate_date:day,rounding:'half-up',note:'manual exchange'};
const made=run('exchange',fx),fxIds=made.receipt.record_ids,fxGroup=state.fund_transactions.find(r=>r.id===fxIds[0]).record_fx.group_id;assert.equal(fxIds.length,2);eq(state.fund_transactions.filter(r=>fxIds.includes(r.id)).map(r=>r.record_currency),['TWD','USD']);raises(()=>run('edit',{currency:'TWD',amount_minor:100,kind:'expense',date:day,note:''},fxIds[0]));
// CC4-12: both endpoints corrected under their original stable IDs.
raises(()=>run('exchange_edit',{...fx,from_minor:31000},fxGroup));run('exchange_edit',{...fx,from_minor:31000,confirm:true},fxGroup);eq(state.fund_transactions.filter(r=>r.record_fx?.group_id===fxGroup).map(r=>r.id),fxIds);assert.equal(state.fund_transactions.find(r=>r.id===fxIds[0]).amount_minor,31000);
// CC4-13: withdrawal retains both originals but excludes both from active totals.
raises(()=>run('exchange_withdraw',{confirm:false},fxGroup));run('exchange_withdraw',{confirm:true},fxGroup);assert(state.fund_transactions.filter(r=>fxIds.includes(r.id)).every(r=>r.record_withdrawn_at===now));assert(!F.known(state.fund_transactions,'mochi','USD').some(r=>fxIds.includes(r.id)));
// CC4-14: deterministic entered-rate conversion is reference only.
const saved=JSON.stringify(state);assert.equal(F.converted(100,'0.335','half-up'),34);assert.equal(F.converted(100,'0.335','floor'),33);assert.equal(F.converted(100,'0.335','ceil'),34);raises(()=>F.converted(100,'0','floor'));assert.equal(JSON.stringify(state),saved);
// CC4-15: portable fund projection, safe CSV, exact cents and FX survive validation.
const fund=F.portable(state,'mochi'),encoded=JSON.stringify(fund);assert(!encoded.includes('PRIVATE PHONE'));assert(!encoded.includes('PRIVATE AGENDA'));eq(F.validatePortable(JSON.parse(encoded)),fund);assert(encoded.includes('legacy-unknown'));assert(encoded.includes('record_fx'));assert(encoded.includes('"amount_minor":125'));
const exported=F.csv([{...state.fund_transactions.find(r=>r.id===first),note:'=SUM(1,2)'}]);assert(exported.includes("'"+'=SUM(1,2)'));assert(exported.includes('record_currency'));assert(exported.includes('currency_metadata'));
// P1: same operation ID is accepted only with the exact canonical request.
const op='fixed-replay',req={currency:'USD'};run('default',req,undefined,op);const replay=run('default',{currency:'USD'},undefined,op);assert(replay.replayed);raises(()=>run('default',{currency:'TWD'},undefined,op));raises(()=>run('goal',{currency:'USD',amount_minor:0},undefined,op));
// P1: explicit household currency and all required metadata keys, no legacy bypass.
const bad=JSON.parse(JSON.stringify(state));const sh=bad.fund_transactions.find(r=>r.id===splitId);delete sh.record_household.currency;raises(()=>F.validateRows(bad.fund_transactions,bad.pets));const untagged=JSON.parse(JSON.stringify(state));const u=untagged.fund_transactions.find(r=>r.id==='legacy-unknown');u.record_household={version:1,total_minor:555,shares:[{name:'A',weight:1,amount_minor:555}]};raises(()=>F.validateRows(untagged.fund_transactions,untagged.pets));
const missing=JSON.parse(JSON.stringify(state));delete missing.fund_transactions.find(r=>r.id===first).record_currency_meta.operation_id;raises(()=>F.validateRows(missing.fund_transactions,missing.pets));const foreign=JSON.parse(JSON.stringify(state));foreign.fund_transactions.find(r=>r.id===first).pet_id='not-in-file';raises(()=>F.validateRows(foreign.fund_transactions,foreign.pets));
const missingPair=JSON.parse(JSON.stringify(state));missingPair.fund_transactions=missingPair.fund_transactions.filter(r=>r.id!==fxIds[0]);raises(()=>F.validateRows(missingPair.fund_transactions,missingPair.pets));
const privacy=JSON.parse(encoded);privacy.pet.profile_details={emergency:'leak'};raises(()=>F.validatePortable(privacy));
// Existing record-review source now honors original currency without BASE guessing.
const review={meta:{mode:'guest',user:null,busy:false,state},currentPet:()=>state.pets[0],uiCopy:(_z,en)=>en,petCurrency:p=>p.profile_details.currency,localDate:()=>day};
vm.createContext(review);vm.runInContext(fs.readFileSync(process.argv[2]||require('node:path').join(require('node:path').dirname(process.argv[1]),'record-review.js'),'utf8')+';globalThis.R=PawDaysRecordReview;',review);
const snapshot=review.R.snapshot(),unknown=snapshot.rows.find(r=>r.key.includes('legacy-unknown'));
assert.equal(unknown.currency,'UNKNOWN');assert.equal(review.R.project(unknown,{}).currency,'unknown');
const reviewed=review.R.fundStats(snapshot.rows),scoped=F.totals(F.known(state.fund_transactions,'mochi',state.pets[0].profile_details.currency));assert.equal(reviewed.deposit,String(scoped.deposit));assert.equal(reviewed.expense,String(scoped.expense));assert.equal(reviewed.unknown,1);
const originallyUsd=snapshot.rows.find(r=>r.key.includes(templateRow));assert.equal(originallyUsd.currency,'USD');assert.equal(review.R.project(snapshot.rows.find(r=>r.key.includes(fxIds[0])),{}).status,'Withdrawn');
assert(!review.R.categoryStats(snapshot.rows).some(r=>r.category==='manual exchange'));
// Native multi-pet shared expenses remain one atomic known-currency batch.
const gs={pets:[{id:'ga',name:'A',profile_details:{currency:'TWD'}},{id:'gb',name:'B',profile_details:{currency:'TWD'}},{id:'gc',name:'C',profile_details:{currency:'TWD'}}],fund_transactions:[]},gp={currency:'TWD',confirm:true,amount_minor:100,split:'even',date:day,group_name:'Synthetic pets',category:'Food',note:'group test'};
const untouched=JSON.stringify(gs),gr=F.petGroupChange(gs,['ga','gb','gc'],gp,'group-op',now,day);assert.equal(JSON.stringify(gs),untouched);eq(gr.shares,[34,33,33]);assert.equal(gr.record_ids.length,3);assert(gr.next.fund_transactions.every(r=>r.record_currency==='TWD'));assert.equal(gr.next.fund_transactions.reduce((n,r)=>n+r.amount_minor,0),100);
raises(()=>F.petGroupChange(gs,['ga','gb'],{...gp,confirm:false},'group-unreviewed',now,day));const mixed=JSON.parse(untouched);mixed.pets[1].profile_details.currency='USD';raises(()=>F.petGroupChange(mixed,['ga','gb'],gp,'group-mixed',now,day));assert.equal(mixed.fund_transactions.length,0);raises(()=>F.petGroupChange(gs,['ga','missing'],gp,'group-foreign',now,day));raises(()=>F.petGroupChange(gs,['ga','ga'],gp,'group-duplicatepet',now,day));raises(()=>F.petGroupChange(gs,['ga','gb'],{...gp,amount_minor:1},'group-tiny',now,day));
const same=F.petGroupChange(gr.next,['ga','gb','gc'],gp,'group-op',now,day);assert.equal(same.next.fund_transactions.length,3);raises(()=>F.petGroupChange(gr.next,['ga','gb','gc'],{...gp,amount_minor:200},'group-op',now,day));
const firstOnly=F.petGroupChange(gs,['ga','gb'],{...gp,split:'first'},'group-first',now,day);assert.equal(firstOnly.record_ids.length,1);assert.equal(firstOnly.next.fund_transactions[0].amount_minor,100);
console.log('CC4 pure contract: 15 capabilities + invalid inputs, exact replay, privacy, strict metadata, scope, paired exchange and existing record-review unknown/original currency PASS; browser NOT RUN by this contract.');
