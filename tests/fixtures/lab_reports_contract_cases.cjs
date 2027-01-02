'use strict';
/* R07 acceptance calls the real local contract. All documents/pets/results are synthetic. */
const assert=require('node:assert/strict'),L=require('../../features/lab-reports.js');
let checks=0,seq=0,s=L.empty('fake-pet-a');const now='2026-11-17T04:00:00.000Z',clone=x=>JSON.parse(JSON.stringify(x));
const ctx={mode:'guest',user_id:null,pet_id:'fake-pet-a',pets:[{id:'fake-pet-a'},{id:'fake-pet-b'}],documents:[{id:'pdf-a',pet_id:'fake-pet-a',title:'FAKE PDF A',file_name:'a.pdf',mime_type:'application/pdf',doc_date:'2026-11-10',expires_on:'2026-12-01'},{id:'pdf-b',pet_id:'fake-pet-b',title:'FOREIGN PRIVATE PDF',file_name:'b.pdf',mime_type:'application/pdf',doc_date:'2026-11-10',expires_on:''}]};
const eq=(a,b,msg)=>{checks++;assert.deepEqual(a,b,msg);},ok=(v,msg)=>{checks++;assert.ok(v,msg);},no=(fn,re=/./)=>{checks++;assert.throws(fn,re);};
function run(kind,id,values,context=ctx,op_id='lr-op-'+(++seq),base=s.revision){const q={op_id,base,kind,id,values};s=L.apply(s,context,q,now);return q;}
function reject(kind,id,values,re=/./,context=ctx,base=s.revision){const before=JSON.stringify(s);no(()=>run(kind,id,values,context,'rejected-'+(++seq),base),re);eq(JSON.stringify(s),before);}
const param=(id,name)=>run('parameter',id,{name,active:true});
param('glucose','Glucose');param('word','Observation');param('missing','Sample status');
const result=(id,parameter_id='glucose',extra={})=>({id,parameter_id,parameter_version:1,parameter_name:s.parameters.find(p=>p.id===parameter_id).versions[0].name,status:'numeric',qualifier:'=',decimal:'0.00',text:'',unit:'mmol/L',reference:'Printed 0–10 (not interpreted)',note:'PRIVATE ROW NOTE',...extra});
const report=(title='FAKE panel',results=[result('row-zero')],extra={})=>({title,lab:'FAKE Alpha Lab',when:'2026-11-10T09:30',utc_offset_minutes:480,source:null,manual_confirmed:false,results,private_note:'PRIVATE REPORT NOTE',replaces_id:'',...extra});

// F01: a panel is one event with one laboratory and original local time/zone.
const full=report('FAKE full panel',[result('zero'),result('qual','word',{status:'qualitative',qualifier:'',decimal:'',text:'未檢出，原文 <keep>'}),result('none','missing',{status:'not_tested',qualifier:'',decimal:'',text:''})]);
const first=run('report','panel-a',full);eq(s.reports.length,1);eq(L.latest(s,'panel-a').content,full);eq(s.reports[0].pet_id,'fake-pet-a');
reject('report','bad-zone',report('Invalid zone',undefined,{utc_offset_minutes:841}),/offset/);reject('report','bad-date',report('Invalid date',undefined,{when:'2026-02-30T09:30'}),/date/);reject('report','missing-lab',report('No lab',undefined,{lab:''}),/text/);
console.log('PASS R07-F01 complete multi-result report, original event date/time/offset and laboratory');

// F02: a source must be a known same-pet PDF with an explicit manual check.
const ref=L.captureDocument(ctx,'pdf-a',now);eq(ref.expires_on,'2026-12-01');no(()=>L.captureDocument(ctx,'pdf-b',now),/another pet/);no(()=>L.captureDocument(ctx,'absent',now),/missing/);
reject('report','unchecked',report('Unchecked',undefined,{source:ref,manual_confirmed:false}),/manually/);
run('report','panel-source',report('FAKE source panel',[result('source-zero')],{source:ref,manual_confirmed:true}));
const foreign=clone(ref);foreign.id='pdf-b';reject('report','foreign',report('Wrong pet',undefined,{source:foreign,manual_confirmed:true}),/another pet/);
const forged=clone(ref);forged.title='FORGED';reject('report','forged',report('Wrong metadata',undefined,{source:forged,manual_confirmed:true}),/metadata changed/);
console.log('PASS R07-F02 same-pet PDF references, frozen metadata and explicit manual cross-check');

// F03: preserve every printed qualifier and decimal spelling without numeric conversion.
for(const [index,q]of L.QUALIFIERS.entries()){const value=['000.00','0.000000000001','999999999999999999.000001','-0.00','-12.5000'][index];run('report','qualified-'+index,report('Qualifier '+q,[result('q-'+index,'glucose',{qualifier:q,decimal:value})]));eq(L.latest(s,'qualified-'+index).content.results[0].decimal,value);eq(L.latest(s,'qualified-'+index).content.results[0].qualifier,q);}
for(const value of ['',0,null,'1e3','+1','1,000','Infinity','0.1234567890123','1234567890123456789'])no(()=>L.decimal(value));
console.log('PASS R07-F03 exact decimal text and < ≤ = ≥ > qualifiers');

// F04: qualitative text is retained verbatim, separate from numeric fields.
eq(L.latest(s,'panel-a').content.results[1].text,'未檢出，原文 <keep>');reject('report','mixed-text',report('Mixed',[result('mix','word',{status:'qualitative',text:'Negative',decimal:'0',qualifier:''})]),/qualitative/);reject('report','blank-text',report('Blank',[result('blank','word',{status:'qualitative',text:'',decimal:'',qualifier:''})]),/text/);
console.log('PASS R07-F04 original qualitative result text without classification');

// F05: three explicit missing statuses remain distinct from printed zero.
for(const status of ['not_tested','not_provided','unable_to_sample']){const row=result('status-'+status,'missing',{status,qualifier:'',decimal:'',text:''});run('report','missing-'+status,report(status,[row]));eq(L.latest(s,'missing-'+status).content.results[0].status,status);reject('report','zero-missing-'+status,report('Invalid',[{...row,decimal:'0'}]),/unmeasured/);}
eq(L.latest(s,'panel-a').content.results[0].decimal,'0.00');
console.log('PASS R07-F05 not tested/not provided/unable to sample versus explicit zero');

// F06: units/reference text are copied literally; no automatic interpretation field exists.
eq(L.latest(s,'panel-a').content.results[0].reference,'Printed 0–10 (not interpreted)');reject('report','judgement',report('Invalid',[{...result('bad'),abnormal:true}]),/fields/);
run('report','different-units',report('Different printed units',[result('different','glucose',{unit:'mg/dL',reference:'as printed only'})]));eq(L.latest(s,'different-units').content.results[0].decimal,'0.00');
run('report','no-units',report('No printed units',[result('no-unit','glucose',{unit:''})]));run('report','space-units',report('Whitespace units',[result('space-unit','glucose',{unit:'   '})]));
console.log('PASS R07-F06 original laboratory units and printed reference text without interpretation');

// F07: catalog renames are immutable; current labels cannot silently rewrite a saved identity.
run('parameter','glucose',{name:'Glucose (owner label)',active:true});eq(s.parameters[0].versions[0].name,'Glucose');eq(L.latest(s,'panel-a').content.results[0].parameter_name,'Glucose');
reject('report','new-old-label',report('Stale',[result('stale')]),/current parameter/);
run('report','current-label',report('New label',[result('new-label','glucose',{parameter_version:2,parameter_name:'Glucose (owner label)'})]));
run('parameter','glucose',{name:'Glucose (owner label)',active:false});reject('report','inactive-new',report('Inactive',[result('inactive','glucose',{parameter_version:2,parameter_name:'Glucose (owner label)'})]),/active/);
run('parameter','glucose',{name:'Glucose (owner label)',active:true});
console.log('PASS R07-F07 stable parameter IDs, immutable labels and active catalog selection');

// F08: templates copy only structure; no values/time/PDF/lab/notes/reference or printed unit.
const structure=L.templateFrom(s,'panel-a');ok(structure.every(f=>f.unit===''&&f.reference===''));ok(!JSON.stringify(structure).includes('PRIVATE'));run('template','template-a',{name:'FAKE blank panel',fields:structure});let rowSeq=0;const draft=L.templateDraft(s,'template-a',()=>'template-row-'+(++rowSeq));eq(draft.length,3);ok(draft.every(r=>r.status==='not_provided'&&r.decimal===''&&r.text===''&&r.note===''&&r.unit===''&&r.reference===''));ok(draft.every(r=>!full.results.some(old=>old.id===r.id)));no(()=>L.templateDraft(s,'template-a',()=>'duplicate'),/twice/);
reject('template','value-template',{name:'Bad',fields:[{...structure[0],decimal:'3'}]},/fields/);
console.log('PASS R07-F08 structure-only templates generate fresh result IDs and empty results');

// F09: each correction appends a frozen revision and uses whole-document CAS/retry receipts.
const oldVersion=clone(L.latest(s,'panel-a')),edit=clone(full);edit.results[0].decimal='0.10';edit.when='2026-11-10T10:15';const revised=run('report','panel-a',edit);eq(L.latest(s,'panel-a',1),oldVersion);eq(L.latest(s,'panel-a').version,2);eq(L.latest(s,'panel-a').content.results[0].decimal,'0.10');
const before=JSON.stringify(s);eq(L.apply(s,ctx,revised,now),s);eq(JSON.stringify(s),before);no(()=>L.apply(s,ctx,{...revised,values:{...edit,title:'Changed retry'}},now),/operation ID/);reject('report','stale-cas',report(),/changed/,ctx,s.revision-1);
console.log('PASS R07-F09 immutable revisions, fixed-ID exact retries and CAS');

// F10: explicit replacement creates a separate identity; originals and old revisions remain readable.
run('report','replacement',report('FAKE replacement',[result('replacement-row','glucose',{parameter_version:2,parameter_name:'Glucose (owner label)'})],{replaces_id:'panel-a'}));eq(L.filter(s).find(r=>r.id==='panel-a').replaced_by,'replacement');eq(L.latest(s,'panel-a',1),oldVersion);
reject('report','replacement-duplicate',report('Duplicate',undefined,{replaces_id:'panel-a'}),/already replaced/);const altered=L.latest(s,'replacement').content;altered.replaces_id='panel-source';reject('report','replacement',altered,/cannot be changed/);
console.log('PASS R07-F10 explicit separate replacement reports with readable originals');

// F11: same-unit exact values are distinct from limits, missing results and different units.
eq(L.compare(s,'panel-a','panel-source','glucose').reason,'same_unit_exact');eq(L.compare(s,'panel-a','qualified-0','glucose').reason,'qualified');eq(L.compare(s,'panel-a','different-units','glucose').reason,'different_units');eq(L.compare(s,'panel-a','missing-not_tested','glucose').reason,'missing_parameter');eq(L.compare(s,'panel-a','missing-not_tested','missing').reason,'non_numeric');no(()=>L.compare(s,'panel-a','panel-a','glucose'),/different/);
ok(!Object.hasOwn(L.compare(s,'panel-a','qualified-0','glucose'),'delta'));
eq(L.compare(s,'no-units','space-units','glucose').reason,'missing_units');eq(L.compare(s,'no-units','space-units','glucose').exact_numeric,false);eq(L.compare(s,'panel-a','no-units','glucose').reason,'missing_units');eq(L.compare(s,'no-units','space-units','glucose').left.result.decimal,'0.00');
console.log('PASS R07-F11 explicit two-report view without treating limits/units as equivalents');

// F12: parameter histories preserve stable IDs and provide the original report/revision route.
const hist=L.history(s,'glucose','2026-11-10','2026-11-10');ok(hist.length>=8);eq(hist.find(x=>x.report_id==='panel-a').result.parameter_name,'Glucose');ok(hist.every(r=>r.report_version>=1&&r.when.startsWith('2026-11-10')));eq(L.history(s,'glucose','2026-11-11','2026-11-12'),[]);no(()=>L.history(s,'glucose','2026-11-12','2026-11-10'),/Start date/);
console.log('PASS R07-F12 bounded date-period parameter history and original report routes');

// F13: selected rows only, with notes and source metadata independently off by default.
const choice={version:null,item_ids:['source-zero'],include_notes:false,include_source:false},privateView=L.share(s,'panel-source',choice);eq(privateView.results.length,1);ok(!JSON.stringify(privateView).includes('PRIVATE'));ok(!Object.hasOwn(privateView,'source'));ok(!Object.hasOwn(privateView.results[0],'note'));
const publicView=L.share(s,'panel-source',{...choice,include_notes:true,include_source:true});eq(publicView.source.id,'pdf-a');eq(publicView.private_note,'PRIVATE REPORT NOTE');eq(publicView.results[0].note,'PRIVATE ROW NOTE');no(()=>L.share(s,'panel-source',{...choice,item_ids:[]}),/Select explicit/);no(()=>L.share(s,'panel-source',{...choice,item_ids:['not-a-row']}),/missing/);
console.log('PASS R07-F13 explicit row/notes/source sharing selections');

// F14: one export capability emits true CSV/JSON preserving exact fields and safe raw text.
const csv=L.exportCsv(s,'panel-source',choice);ok(csv.startsWith('\ufeff'));ok(csv.includes('"qualifier","decimal_as_printed"'));ok(csv.includes('"=","0.00"'));ok(!csv.includes('PRIVATE'));eq(JSON.parse(JSON.stringify(privateView)),privateView);
const malicious=clone(L.latest(s,'panel-source').content);malicious.title='=HYPERLINK("bad")';malicious.results[0].note='\u200b@SUM(1,2)';run('report','panel-source',malicious);const guarded=L.exportCsv(s,'panel-source',{...choice,include_notes:true});ok(guarded.includes('"\'=HYPERLINK'));ok(guarded.includes('"\'\u200b@SUM'));
const negative=L.exportCsv(s,'qualified-4',{...choice,item_ids:['q-4']});ok(negative.includes('"-12.5000"'));ok(!negative.includes('"\'-12.5000"'));
console.log('PASS R07-F14 genuine CSV/JSON contents, exact qualifiers/decimal text and CSV formula guards');

// F15: all five filters combine on report snapshots; source ownership/portable guards fail closed.
eq(L.filter(s,{lab:'Alpha',parameter_id:'glucose',source:'pdf-a'}).map(r=>r.id),['panel-source']);ok(L.filter(s,{source:'none'}).every(r=>!r.content.source));ok(L.filter(s,{query:'owner label'}).every(r=>r.content.results.some(x=>x.parameter_name.includes('owner label'))));no(()=>L.filter(s,{extra:true}),/filter/);
const portable=L.portable(s,'fake-pet-a',{documents:ctx.documents});eq(portable.receipts,[]);eq(portable.reports,s.reports);const missingCtx={...ctx,documents:ctx.documents.filter(d=>d.id!=='pdf-a')};ok(L.portable(s,'fake-pet-a',missingCtx).reports.length>0);const retained=L.latest(s,'panel-source').content;run('report','panel-source',retained,missingCtx);reject('report','new-missing',report('New missing',[result('new-missing-row','glucose',{parameter_version:2,parameter_name:'Glucose (owner label)'})],{source:ref,manual_confirmed:true}),/missing/,missingCtx);
const moved={...ctx,documents:ctx.documents.map(d=>d.id==='pdf-a'?{...d,pet_id:'fake-pet-b'}:d)};no(()=>L.portable(s,'fake-pet-a',moved),/another pet/);no(()=>L.portable(s,'fake-pet-b',ctx),/wrong pet/);no(()=>L.portable(s,'fake-pet-a'),/context/);
reject('parameter','cloud',{name:'Cloud rejected',active:true},/guest/,{...ctx,mode:'cloud',user_id:'fake-user'});
for(const alter of [x=>x.version=2,x=>x.pending_ops=[],x=>x.reports[0].pet_id='fake-pet-b',x=>x.reports[0].versions[0].content.results[0].decimal=0,x=>x.reports[0].versions[0].content.results[0].parameter_name='FORGED',x=>x.reports[0].versions[0].content.results[0].extra=true,x=>x.reports[0].versions[0].content.source={id:'missing'},x=>x.receipts.push({op_id:'bad',request:'{}'})]){const bad=clone(s);alter(bad);const before=JSON.stringify(bad);no(()=>L.validate(bad));eq(JSON.stringify(bad),before);}
const huge=clone(s);huge.reports=Array.from({length:81},(_,i)=>({...clone(s.reports[0]),id:'large-'+i}));no(()=>L.validate(huge),/limit/);
const bytes=clone(s);bytes.receipts=[];bytes.reports=Array.from({length:80},(_,i)=>{const r={...clone(s.reports[0]),id:'bytes-'+i,revision:1};r.versions=r.versions.slice(0,1);r.versions[0].content.private_note='x'.repeat(3000);r.versions[0].content.results.forEach(x=>{x.note='x'.repeat(1000);x.reference='x'.repeat(500);if(x.status==='qualitative')x.text='x'.repeat(1000);});return r;});no(()=>L.validate(bytes),/512 KB/);
const fewer=L.latest(s,'panel-a').content;fewer.results=fewer.results.slice(0,2);run('report','panel-a',fewer);eq(L.templateFrom(s,'panel-a',1).length,3);eq(L.templateFrom(s,'panel-a').length,2);
console.log('PASS R07-F15 date/lab/parameter/source/search filters, strict portable and foreign/missing-source matrix');
console.log('PASS R07 laboratory report contract: '+checks+' assertions across fifteen capabilities');
