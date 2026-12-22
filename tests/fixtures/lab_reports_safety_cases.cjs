'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const repo=require('node:path').resolve(__dirname,'../..')+'/';
const L=require(repo+'features/lab-reports.js'),now='2026-11-17T04:00:00.000Z';
const ctx={mode:'guest',user_id:null,pet_id:'fake-pet-a',pets:[{id:'fake-pet-a'},{id:'fake-pet-b'}],documents:[{id:'fake-pdf-a',pet_id:'fake-pet-a',title:'FAKE PDF',file_name:'synthetic.pdf',mime_type:'application/pdf',doc_date:'2026-11-10',expires_on:''}]};
let seed=L.empty(ctx.pet_id);for(const q of [{kind:'parameter',id:'fake-parameter',values:{name:'FAKE PARAMETER',active:true}},{kind:'report',id:'fake-report',values:{title:'FAKE REPORT',lab:'FAKE LAB',when:'2026-11-10T09:30',utc_offset_minutes:480,source:L.captureDocument(ctx,'fake-pdf-a',now),manual_confirmed:true,results:[{id:'fake-row',parameter_id:'fake-parameter',parameter_version:1,parameter_name:'FAKE PARAMETER',status:'numeric',qualifier:'=',decimal:'0.00',text:'',unit:'mg/dL',reference:'RAW REFERENCE',note:'PRIVATE ROW'}],private_note:'PRIVATE NOTE',replaces_id:''}}])seed=L.apply(seed,ctx,{...q,op_id:'seed-'+q.kind,base:seed.revision},now);
function setup(){
 const fields=new Map(),files={innerHTML:'',replaceChildren(){this.innerHTML='';}};const listeners={};
 const dom={isConnected:true,querySelectorAll:()=>[...fields.values()],querySelector(selector){const m=selector.match(/data-lr-(field|check)="([^"]+)"/);if(m)return fields.get(m[2])||null;return files;},contains:()=>true};
 let uid=0,urlseq=0;const created=[],revoked=[],s={console,TextEncoder,Blob,CSS:{escape:x=>x},crypto:{randomUUID:()=> 'qa-op-'+(++uid)},URL:{createObjectURL:blob=>{const u='blob:qa-'+(++urlseq);created.push(u);return u;},revokeObjectURL:u=>revoked.push(u)},uiCopy:(z,e)=>e,esc:x=>String(x),modal:()=>{},handleAction:()=>{},render:()=>{},close:()=>{},MutationObserver:class{observe(){}},document:{addEventListener:(event,fn,capture)=>{(listeners[event]||=[]).push({fn,capture});},getElementById:()=>null,createElement:()=>({}),head:{append(){}},querySelector:()=>dom},addEventListener(){}};s.window=s;vm.createContext(s);
 vm.runInContext(fs.readFileSync(repo+'features/lab-reports.js','utf8'),s);
 const state={mode:'guest',user:null,tab:'qa',customViewSeq:1,state:{pets:[{id:ctx.pet_id,profile_details:{other_domain:{keep:'ORIGINAL'},lab_reports:seed}},{id:'fake-pet-b',profile_details:{untouched:'PET B'}}]}};
 vm.runInContext('meta=JSON.parse('+JSON.stringify(JSON.stringify(state))+');TABLES=["pets"];',s);
 s.petIndex=0;s.currentPet=()=>s.meta.state.pets[s.petIndex];s.sourceDocs=JSON.parse(JSON.stringify(ctx.documents));s.mcPetDocs=p=>s.sourceDocs.filter(d=>d.pet_id===p.id);s.write=async()=>false;
 const code=fs.readFileSync(repo+'features/lab-reports-ui.js','utf8').replace('const baseAction=handleAction;','root.__qa={setActive:u=>active=u,action,commit,fingerprint,signature,revoke};const baseAction=handleAction;');vm.runInContext(code,s);s.PawDaysLabReportsUI.install();
 const u={pet:ctx.pet_id,doc:s.currentPet().profile_details.lab_reports,mode:'view',selected:'fake-report',version:null,root:dom,view:1,tab:'qa',fingerprint:s.__qa.fingerprint()};s.__qa.setActive(u);return {s,u,dom,fields,files,listeners,created,revoked};
}
let checks=0;const ok=(x,msg)=>{checks++;assert.ok(x,msg);};
async function late(label,mutate,re){const x=setup();let resolve;x.s.docGet=()=>new Promise(r=>resolve=r);const p=x.s.__qa.action('original','');mutate(x);resolve(new Blob(['%PDF-FAKE'],{type:'application/pdf'}));await assert.rejects(p,re);checks++;ok(x.created.length===0,label+' creates no URL');console.log('PASS late PDF '+label);}
(async()=>{
 await late('form change',x=>x.fields.set('qa-input',{id:'qa-input',type:'text',value:'changed'}),/Input changed/);
 await late('view epoch',x=>x.s.meta.customViewSeq++,/view changed/);
 await late('pet switch',x=>x.s.petIndex=1,/view changed/);
 await late('account switch',x=>{x.s.meta.mode='cloud';x.s.meta.user={id:'fake-user-b'};},/view changed/);
 await late('closed editor',x=>x.dom.isConnected=false,/view changed/);
 await late('source metadata change',x=>x.s.sourceDocs[0].title='MODIFIED',/source changed/);
 {
  const x=setup();x.s.docGet=async()=>new Blob(['%PDF-FAKE'],{type:'application/pdf'});await x.s.__qa.action('original','');ok(x.created.length===1,'PDF URL created');ok(x.files.innerHTML.includes('target="_blank"'),'real tap link');
  const input={id:'qa-input',type:'text',value:'changed'};x.fields.set('qa-input',input);for(const {fn}of x.listeners.input)fn({target:input});ok(x.revoked.includes(x.created[0]),'input change revokes original PDF');ok(x.files.innerHTML==='','input clears anchor');console.log('PASS prepared PDF input invalidation');
 }
 {
  const x=setup();x.fields.set('share-fake-row',{id:'share',type:'checkbox',checked:true});x.fields.set('notes',{id:'notes',type:'checkbox',checked:false});x.fields.set('source-share',{id:'source',type:'checkbox',checked:false});await x.s.__qa.action('prepare','');ok(x.created.length===2,'CSV and JSON URLs');ok(!x.files.innerHTML.includes('PRIVATE'),'no private content in markup');x.fields.get('notes').checked=true;
  let prevented=false;for(const {fn,capture}of x.listeners.click)if(capture)fn({target:{closest:()=>({})},preventDefault(){prevented=true;},stopImmediatePropagation(){}});ok(prevented,'silent notes selection change blocks old link');ok(x.revoked.length===2,'silent change revokes both URLs');console.log('PASS share signature guard without change event');
 }
 {
  const x=setup(),base=fs.readFileSync(repo+'app.js','utf8'),from=base.indexOf('async function write(table,values,'),to=base.indexOf('\nasync function afterWrite(',from);ok(from>=0&&to>from,'actual base write located');vm.runInContext(base.slice(from,to),x.s);
  const original=JSON.stringify(x.s.meta.state),oldRevision=x.u.doc.revision;let saved=null,quota=true;const requests=[];x.s.saveGuest=()=>{if(quota)throw Error('FAKE_QUOTA');saved=JSON.stringify(x.s.meta.state);};const baseWrite=x.s.write;x.s.write=async(...args)=>{requests.push(JSON.parse(JSON.stringify(args)));return baseWrite(...args);};
  const values=vm.runInContext('({name:"AFTER QUOTA",active:true})',x.s);await assert.rejects(x.s.__qa.commit('parameter','fake-parameter',values),/FAKE_QUOTA/);checks++;ok(JSON.stringify(x.s.meta.state)===original,'quota rolls back all profile fields');ok(!x.s.meta.busy,'busy released');ok(x.u.doc.revision===oldRevision,'editor source unchanged');quota=false;ok(await x.s.__qa.commit('parameter','fake-parameter',values),'retry confirmed');
  const a=requests[0][1].profile_details.lab_reports,b=requests[1][1].profile_details.lab_reports;ok(a.receipts.at(-1).op_id===b.receipts.at(-1).op_id,'exact retry operation ID');ok(a.revision===b.revision,'one revision only');ok(x.s.currentPet().profile_details.other_domain.keep==='ORIGINAL','other domain preserved');ok(JSON.parse(saved).pets[1].profile_details.untouched==='PET B','other pet unchanged');console.log('PASS actual base guest write atomic rollback, retry and profile preservation');
 }
 console.log('PASS independent R07 source VM checks: '+checks+' assertions; synthetic VM only, not browser, IndexedDB or real-device acceptance.');
})().catch(e=>{console.error(e);process.exitCode=1;});
