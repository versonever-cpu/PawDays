// Isolated copy and HTML-generation checks; no DOM rewriting or real records.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('app.js','utf8');
let english=true,html='';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const context=vm.createContext({uiCopy:(zh,en)=>english?en:zh,ownText:v=>String(v??''),ownNote:v=>String(v??''),meta:{mode:'guest',user:null},esc,
 localDate:()=> '2026-11-04',hhmm:()=> '00:15',mdText:d=>d,dayNumber:()=>1,
 modal:(title,body)=>{html=title+'\n'+body},empty:m=>m,
 document:{querySelector:()=>null},medDueOn:()=>true,medSlots:()=>['08:00'],owned:()=>[],currentPet:()=>({id:'synthetic-pet'}),
 editOptions:(choices,value)=>choices.map(([v,label])=>'<option value="'+esc(v)+'">'+esc(label)+'</option>').join(''),
 field:(label,name,type,extra)=>'<label>'+esc(label)+'</label><input name="'+name+'" type="'+type+'" '+extra+'>',
 doseLog:()=>({status:'taken',given_at:'2026-11-04T00:15:00Z',note:'中文備註 <unsafe>',dose_on:'2026-11-04'})});
vm.runInContext(source.slice(source.indexOf('function doseDetailReady'),source.indexOf('async function saveDoseDetail')),context);
const medication={id:'synthetic-med',pet_id:'synthetic-pet',name:'中文藥名',active:true};context.med=medication;
vm.runInContext("doseDetailSheet(med,'2026-11-04','08:00')",context);
assert(html.includes('Save dose status'));assert(html.includes('Date given'));assert(html.includes('中文藥名'));assert(html.includes('中文備註 &lt;unsafe&gt;'));
assert(!/[\u3400-\u9fff]/u.test(html.replaceAll('中文藥名','').replaceAll('中文備註','')),html);
assert(html.includes('value="taken"'));assert(html.includes('value="skipped"'));assert(html.includes('value="unconfirmed"'));
context.meta.mode='cloud';vm.runInContext("doseDetailSheet(med,'2026-11-04','08:00')",context);
assert(html.includes('Cloud accounts currently support status changes only'));assert(!html.includes('name="given_time"'));
assert(!/[\u3400-\u9fff]/u.test(html.replaceAll('中文藥名','')),html);
context.meta.mode='guest';english=false;vm.runInContext("doseDetailSheet(med,'2026-11-04','08:00')",context);assert(html.includes('儲存用藥狀態'));
assert.deepEqual(medication,{id:'synthetic-med',pet_id:'synthetic-pet',name:'中文藥名',active:true});
console.log('PASS English guest/cloud dose forms, no untranslated owned text, escaped Chinese data, stable status values and Chinese fallback');
