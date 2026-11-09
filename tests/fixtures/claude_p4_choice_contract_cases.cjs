'use strict';
/* P4-A「選項」欄位：可獨立重跑的合成資料與斷言（Claude，工作單 C02／C03，2026-11-10）。
   規格：docs/CLAUDE_P4_SPEC_DRAFT_20261110.md。執行：node tests/fixtures/claude_p4_choice_contract_cases.cjs

   這支檔案分三部分：
   1. 參考模型 ref*：把規格寫成可以執行的純函式，A1–A10 的斷言先對它跑，確認規格本身前後一致。
   2. 現在就能對真正的 features/custom-trackers.js 跑的案例（v1 相容、毛孩隔離、目前會拒絕 choice）。
   3. 接線區：custom-trackers 加入 TYPES.choice 之後，同一批斷言會改用 CT.apply 跑；在那之前印出「待接線」。
   只用假資料，不讀寫任何檔案或網路。A11（VoiceOver 朗讀）要在 iPhone 實機驗。 */
const assert=require('assert'),path=require('path');
const CT=require(path.join(__dirname,'..','..','features','custom-trackers.js'));
const out=[];const ok=(id,name)=>out.push('PASS '+id+' '+name),pending=(id,name)=>out.push('PENDING（待接線） '+id+' '+name);
const throws=(fn,re,msg)=>assert.throws(fn,e=>re.test(e.message),msg);

/* ---------- 合成資料 ---------- */
const opt=(id,label,active=true)=>({id,label,active});
const base=(name,options)=>({name,kind:'choice',unit:'',min:null,max:null,options});
const MOOD_V1=base('精神',[opt('o1','好'),opt('o2','普通'),opt('o3','差')]);
const MOOD_V2=base('精神',[opt('o1','好'),opt('o2','還可以'),opt('o3','差')]);              // o2 改名
const MOOD_V3=base('精神',[opt('o1','好'),opt('o2','還可以'),opt('o3','差',false)]);         // o3 停用
const MOOD_V4=base('精神',[opt('o1','好'),opt('o2','還可以'),opt('o3','差',false),opt('o4','很好')]); // 新增 o4
const val=(option_id,label)=>({option_id,label});

/* ---------- 1. 參考模型 ---------- */
const fail=m=>{throw Error(m)};
const KEYS=o=>Object.keys(o).sort().join(',');
function refDefinition(d){
 if(d.kind!=='choice'){if(d.options!=null)fail('只有選項項目可以設定選項');return d}
 if(d.unit!==''||d.min!==null||d.max!==null)fail('選項項目不能設定單位或上下限');
 if(!Array.isArray(d.options)||d.options.length<2||d.options.length>20)fail('選項要 2～20 個');
 const ids=new Set(),labels=new Set();
 for(const o of d.options){
  if(!o||KEYS(o)!=='active,id,label'||typeof o.active!=='boolean'||!/^[a-zA-Z0-9_-]{1,128}$/.test(String(o.id)))fail('選項格式不正確');
  if(typeof o.label!=='string'||!o.label||o.label.length>20||o.label!==o.label.normalize('NFKC').trim()||/[\u0000-\u001f\u007f]/u.test(o.label))fail('選項文字要 1～20 個字，不能換行或前後有空白');
  const k=o.label.toLowerCase();if(ids.has(o.id)||labels.has(k))fail('選項不能重複');ids.add(o.id);labels.add(k)}
 if(!d.options.some(o=>o.active))fail('至少要有一個啟用中的選項');return d}
/* 表單送出前的正規化：先去掉前後空白再驗證（A5） */
function refNormalize(d){return refDefinition({...d,options:d.options?.map(o=>({...o,label:String(o.label).normalize('NFKC').trim()}))})}
/* 改定義：建立新版本。任何紀錄用過的選項不能拿掉，只能停用（A3）。 */
function refRevise(tracker,next,records){refDefinition(next);const prev=tracker.versions.at(-1);
 if(prev.kind==='choice'&&next.kind==='choice')for(const r of records)if(!next.options.some(o=>o.id===r.value.option_id))fail('已有紀錄用過的選項不能刪除，請改用停用');
 if(prev.kind!==next.kind&&records.length&&!next.confirm_schema_change)fail('變更輸入方式前，請確認會建立新版本；舊紀錄不會換算');
 const {confirm_schema_change,...clean}=next;tracker.versions.push({version:prev.version+1,...clean});return tracker}
function refCheck(value,version,isNew){
 if(!value||KEYS(value)!=='label,option_id')fail('選項紀錄格式不正確');
 const o=version.options.find(x=>x.id===value.option_id);if(!o)fail('找不到這個選項');
 if(o.label!==value.label)fail('選項文字和當時的定義不一致');            // 偽造快照
 if(isNew&&!o.active)fail('這個選項已停用，不能用來新增紀錄');return value}
function refRecord(tracker,value){const v=tracker.versions.at(-1);refCheck(value,v,true);return {definition_version:v.version,value:{...value}}}
/* C03：編輯舊紀錄。
   - 沒有帶 rebind：照紀錄原本綁定的版本驗證。保留原值一定可以（即使那個選項現在已停用）；
     要換成別的選項，只能換成「原版本裡當時啟用」的選項。
   - 帶 rebind=最新版本號：改綁到最新版本，值必須是最新版本啟用中的選項，文字用最新版的。
     舊值不再保留在紀錄上（操作紀錄仍留有原請求），所以介面要先讓使用者確認。 */
function refEdit(tracker,record,value,rebind=null){
 if(rebind===null){const v=tracker.versions.find(x=>x.version===record.definition_version);
  if(value.option_id===record.value.option_id){if(value.label!==record.value.label)fail('選項文字和當時的定義不一致');return record}
  refCheck(value,v,true);record.value={...value};return record}
 const latest=tracker.versions.at(-1);if(rebind!==latest.version)fail('只能改綁到最新版本，請重新開啟');
 refCheck(value,latest,true);record.definition_version=latest.version;record.value={...value};return record}
function refDisplay(tracker,record){const cur=tracker.versions.at(-1).options?.find(o=>o.id===record.value.option_id);return record.value.label+(!cur||!cur.active?'（已停用）':'')}
/* 統計依 option_id 分組，顯示最新版的文字（A2） */
function refSummary(tracker,records){const latest=tracker.versions.at(-1),m=new Map();
 for(const r of records){const id=r.value.option_id;m.set(id,(m.get(id)||0)+1)}
 return [...m].map(([id,count])=>({option_id:id,label:latest.options.find(o=>o.id===id)?.label??records.find(r=>r.value.option_id===id).value.label,count}))}
function refCsvCell(v){const s=String(v??''),guard=/^[\s\u0000-\u001f\u007f​-‏‪-‮⁠-⁯﻿]*[=+\-@]/u.test(s)?"'"+s:s;return '"'+guard.replace(/"/g,'""')+'"'}
function refCsvRow(tracker,record){return [refCsvCell(tracker.versions.at(-1).name),refCsvCell('選項'),refCsvCell(record.value.label),refCsvCell(record.value.option_id)].join(',')}
const refPortableVersion=trackers=>trackers.some(t=>t.versions.some(v=>v.kind==='choice'))?2:1;
/* 匯入 v2：每一筆紀錄的快照都要在它綁定的版本裡找得到，否則整份拒絕（A8） */
function refImport(doc){if(![1,2].includes(doc.version))fail('備份版本不支援');
 for(const t of doc.trackers){t.versions.forEach(v=>{if(doc.version===1&&v.options!=null)fail('v1 備份不能有選項');refDefinition(v)})}
 for(const r of doc.records){const t=doc.trackers.find(x=>x.id===r.tracker_id),v=t?.versions.find(x=>x.version===r.definition_version);if(!v)fail('紀錄缺少對應的項目版本');if(v.kind==='choice')refCheck(r.value,v,false)}
 return doc}
const tracker=def=>({id:'t1',versions:[{version:1,...refDefinition(def)}]});

/* ---------- A1–A10 對參考模型 ---------- */
(function(){
 // A1 新增選項項目並記一筆
 const t=tracker(MOOD_V1),r1=refRecord(t,val('o2','普通'));
 assert.deepStrictEqual(r1,{definition_version:1,value:{option_id:'o2',label:'普通'}});assert.strictEqual(refDisplay(t,r1),'普通');ok('A1','新增選項項目、記一筆，值是 {option_id,label} 快照');
 // A2 改名：新版本、舊紀錄保留原文字、新紀錄用新文字、統計算同一個選項
 refRevise(t,MOOD_V2,[r1]);assert.strictEqual(t.versions.length,2);assert.strictEqual(refDisplay(t,r1),'普通');
 const r2=refRecord(t,val('o2','還可以'));assert.strictEqual(r2.definition_version,2);throws(()=>refRecord(t,val('o2','普通')),/不一致/,'新紀錄不能用舊文字');
 assert.deepStrictEqual(refSummary(t,[r1,r2]),[{option_id:'o2',label:'還可以',count:2}]);ok('A2','改名建立新版本；舊紀錄顯示原文字；統計依選項編號合併');
 // A3 停用：新增看不到、舊紀錄標示已停用、用過的選項不能刪
 const r3=refRecord(t,val('o3','差'));refRevise(t,MOOD_V3,[r1,r2,r3]);
 throws(()=>refRecord(t,val('o3','差')),/已停用/);assert.strictEqual(refDisplay(t,r3),'差（已停用）');
 throws(()=>refRevise(t,base('精神',[opt('o1','好'),opt('o2','還可以')]),[r1,r2,r3]),/不能刪除/);
 assert.doesNotThrow(()=>refRevise(tracker(MOOD_V1),base('精神',[opt('o1','好'),opt('o2','普通')]),[]),'沒被用過的選項可以拿掉');ok('A3','停用後不能再選；舊紀錄標示已停用；用過的選項不能刪');
 // A4 選項數量
 throws(()=>refDefinition(base('x',[opt('o1','只有一個')])),/2～20/);throws(()=>refDefinition(base('x',Array.from({length:21},(_,i)=>opt('o'+i,'選項'+i)))),/2～20/);
 assert.doesNotThrow(()=>refDefinition(base('x',Array.from({length:20},(_,i)=>opt('o'+i,'選項'+i)))));throws(()=>refDefinition(base('x',[opt('o1','甲',false),opt('o2','乙',false)])),/至少要有一個啟用/);ok('A4','選項 2～20 個，至少一個啟用');
 // A5 重複與空白
 throws(()=>refDefinition(base('x',[opt('o1','Good'),opt('o2','good')])),/重複/);throws(()=>refDefinition(base('x',[opt('o1','好'),opt('o1','壞')])),/重複/);
 throws(()=>refDefinition(base('x',[opt('o1',' 好 '),opt('o2','壞')])),/空白/);throws(()=>refNormalize(base('x',[opt('o1',' 好 '),opt('o2','好')])),/重複/,'去掉空白後重複也要擋');
 assert.strictEqual(refNormalize(base('x',[opt('o1',' 好 '),opt('o2','壞')])).options[0].label,'好');throws(()=>refDefinition(base('x',[opt('o1','好\n壞'),opt('o2','乙')])),/換行/);
 throws(()=>refDefinition({name:'體溫',kind:'number',unit:'°C',min:null,max:null,options:[opt('o1','甲'),opt('o2','乙')]}),/只有選項項目/);ok('A5','同名（不分大小寫）、同編號、前後空白、換行、非選項項目帶選項都會擋');
 // A6 CSV 公式注入
 const evil=tracker(base('備註',[opt('o1','=1+1'),opt('o2','@SUM(A1)'),opt('o3','正常')])),re=refRecord(evil,val('o1','=1+1'));
 assert.ok(refCsvRow(evil,re).includes('"\'=1+1"'));assert.ok(refCsvCell('@SUM(A1)').startsWith('"\'@'));assert.strictEqual(refCsvCell('正常'),'"正常"');assert.ok(refCsvRow(evil,re).endsWith('"o1"'));ok('A6','CSV 寫當時文字和選項編號；=+-@ 開頭加上單引號');
 // A7 版本號：沒有選項項目就是 v1
 assert.strictEqual(refPortableVersion([{versions:[{kind:'number'}]}]),1);assert.strictEqual(refPortableVersion([t]),2);ok('A7','沒有選項項目輸出 v1，有才輸出 v2');
 // A8 匯入：快照對不上就整份拒絕
 const good={version:2,trackers:[JSON.parse(JSON.stringify(t))],records:[{tracker_id:'t1',...r1},{tracker_id:'t1',...r3}]};assert.doesNotThrow(()=>refImport(JSON.parse(JSON.stringify(good))));
 const bad=id=>{const d=JSON.parse(JSON.stringify(good));id(d);return d};
 throws(()=>refImport(bad(d=>d.records[0].value.option_id='nope')),/找不到這個選項/);throws(()=>refImport(bad(d=>d.records[0].value.label='偽造的文字')),/不一致/);
 throws(()=>refImport(bad(d=>d.records[1].definition_version=9)),/缺少對應/);throws(()=>refImport(bad(d=>d.version=1)),/v1 備份不能有選項/);throws(()=>refImport(bad(d=>d.version=3)),/不支援/);
 assert.doesNotThrow(()=>refImport(bad(d=>{})),'已停用選項的舊紀錄可以匯入');ok('A8','選項編號不存在、文字被改、版本不存在、v1 夾帶選項都整份拒絕；停用選項的舊紀錄可匯入');
 // C03 編輯舊紀錄：保留舊值、原版本內換選項、改綁最新版本
 const keep=refEdit(t,{...r3,value:{...r3.value}},val('o3','差'));assert.deepStrictEqual(keep.value,val('o3','差'));assert.strictEqual(keep.definition_version,r3.definition_version);
 const within=refEdit(t,{...r1,value:{...r1.value}},val('o1','好'));assert.strictEqual(within.definition_version,1);assert.deepStrictEqual(within.value,val('o1','好'));
 throws(()=>refEdit(t,{...r1,value:{...r1.value}},val('o2','還可以')),/不一致/,'沒有改綁就不能用新版文字');
 refRevise(t,MOOD_V4,[r1,r2,r3]);throws(()=>refEdit(t,{...r1,value:{...r1.value}},val('o4','很好')),/找不到這個選項/,'舊版本沒有的選項要先改綁');
 const moved=refEdit(t,{...r1,value:{...r1.value}},val('o4','很好'),4);assert.strictEqual(moved.definition_version,4);assert.deepStrictEqual(moved.value,val('o4','很好'));
 throws(()=>refEdit(t,{...r1,value:{...r1.value}},val('o4','很好'),3),/只能改綁到最新版本/);throws(()=>refEdit(t,{...r1,value:{...r1.value}},val('o3','差'),4),/已停用/);
 throws(()=>refEdit(t,{...r3,value:{...r3.value}},val('o3','被改過')),/不一致/,'保留原值時文字也不能被改');ok('C03','編輯舊紀錄：保留原值（含已停用）、原版本內換選項、改綁最新版本、不能綁舊版或停用選項');
 // A10（契約部分）：選項文字照使用者原文保存，不翻譯
 const en=tracker(base('Mood',[opt('o1','好'),opt('o2','Fine')]));assert.strictEqual(refRecord(en,val('o1','好')).value.label,'好');ok('A10','選項文字原樣保存（介面英文的部分要接線後在瀏覽器驗）');
})();

/* ---------- 2. 現在就能對真正的 custom-trackers.js 跑 ---------- */
(function(){
 const T='2026-11-01T02:00:00.000Z',ev=(value)=>({occurred_on:'2026-11-01',occurred_at:T,utc_offset_minutes:0,value,note:''});
 let s=CT.empty();
 s=CT.apply(s,'petA',{op_id:'op1',kind:'define',id:'trkA',base:0,values:{name:'體溫',kind:'number',unit:'°C',min:null,max:null}},T).snapshot;
 s=CT.apply(s,'petA',{op_id:'op2',kind:'record',id:'recA',base:1,values:{tracker_id:'trkA',definition_version:1,event:ev(38.5)}},T).snapshot;
 // A7：v1 可攜備份來回一次，內容逐位元組相同
 const p1=JSON.stringify(CT.toPortable(s,['petA'])),p2=JSON.stringify(CT.toPortable(CT.fromPortable(JSON.parse(p1),['petA']),['petA']));
 assert.strictEqual(p1,p2);assert.strictEqual(JSON.parse(p1).version,1);ok('A7-real','真模組：沒有選項項目時，v1 備份來回一次逐位元組相同');
 // A9：對 A 毛孩的操作不會動到 B 毛孩
 let two=CT.apply(s,'petB',{op_id:'op3',kind:'define',id:'trkB',base:0,values:{name:'呼吸',kind:'number',unit:'次',min:null,max:null}},T).snapshot;
 const beforeB=JSON.stringify(CT.pet(two,'petB'));two=CT.apply(two,'petA',{op_id:'op4',kind:'active',id:'trkA',base:1,values:{active:false}},T).snapshot;
 assert.strictEqual(JSON.stringify(CT.pet(two,'petB')),beforeB);throws(()=>CT.apply(two,'petB',{op_id:'op5',kind:'record',id:'recX',base:1,values:{tracker_id:'trkA',definition_version:1,event:ev(38)}},T),/停用|版本|項目/);ok('A9-real','真模組：A 毛孩的操作不影響 B；B 不能記到 A 的項目');
 if(!Object.hasOwn(CT.TYPES,'choice')){
  // 舊版行為：看到 choice 或 options 就拒絕。接線後這一段會自動改跑下面的接線區。
  throws(()=>CT.apply(CT.empty(),'petA',{op_id:'op9',kind:'define',id:'trkC',base:0,values:{name:'精神',kind:'choice',unit:'',min:null,max:null}},T),/./);
  throws(()=>CT.apply(CT.empty(),'petA',{op_id:'op9',kind:'define',id:'trkC',base:0,values:{...MOOD_V1}},T),/./);
  const v2=JSON.parse(p1);v2.version=2;throws(()=>CT.fromPortable(v2,['petA']),/./);ok('OLD-real','真模組（目前版本）：choice、options 鍵、v2 備份都會被拒絕，不會默默丟掉資料');
 }
})();

/* ---------- 3. 接線區：custom-trackers 支援 choice 之後跑 ---------- */
(function(){
 const WIRED=['A1','A2','A3','A4','A5','A6','A8','C03'];
 if(!Object.hasOwn(CT.TYPES,'choice')){WIRED.forEach(id=>pending(id+'-real','等 features/custom-trackers.js 加入 TYPES.choice 後，用 CT.apply 重跑同一組資料'));pending('A11','VoiceOver 朗讀選單名稱：iPhone 實機');return}
 /* 接線草稿（還沒有實作可以對，尚未驗證）：預期的請求形狀如下，實作若不同請 GPT 直接改這一段。
    define ：values={name,kind:'choice',unit:'',min:null,max:null,options:[{id,label,active}]}
    revise ：values={definition:{...含 options},confirm_schema_change}
    record ：values.event.value={option_id,label}
    edit   ：values={...event,value:{option_id,label}}；改綁時多一個 definition_version=最新版本號 */
 const T='2026-11-01T02:00:00.000Z',ev=(value)=>({occurred_on:'2026-11-01',occurred_at:T,utc_offset_minutes:0,value,note:''});let n=0;const op=()=>'w'+(++n);
 let s=CT.apply(CT.empty(),'petA',{op_id:op(),kind:'define',id:'mood',base:0,values:{...MOOD_V1}},T).snapshot;
 s=CT.apply(s,'petA',{op_id:op(),kind:'record',id:'r1',base:1,values:{tracker_id:'mood',definition_version:1,event:ev(val('o2','普通'))}},T).snapshot;
 assert.deepStrictEqual(CT.pet(s,'petA').records[0].value,val('o2','普通'));ok('A1-real','真模組：選項紀錄是快照');
 s=CT.apply(s,'petA',{op_id:op(),kind:'revise',id:'mood',base:1,values:{definition:{...MOOD_V2},confirm_schema_change:false}},T).snapshot;
 assert.deepStrictEqual(CT.pet(s,'petA').records[0].value,val('o2','普通'));throws(()=>CT.apply(s,'petA',{op_id:op(),kind:'record',id:'r2',base:2,values:{tracker_id:'mood',definition_version:2,event:ev(val('o2','普通'))}},T),/./);ok('A2-real','真模組：改名後舊紀錄不變，新紀錄不能用舊文字');
 throws(()=>CT.apply(s,'petA',{op_id:op(),kind:'revise',id:'mood',base:2,values:{definition:base('精神',[opt('o1','好'),opt('o3','差')]),confirm_schema_change:false}},T),/./);ok('A3-real','真模組：用過的選項不能刪');
 throws(()=>CT.apply(CT.empty(),'petA',{op_id:op(),kind:'define',id:'x1',base:0,values:base('x',[opt('o1','只有一個')])},T),/./);ok('A4-real','真模組：選項數量下限');
 throws(()=>CT.apply(CT.empty(),'petA',{op_id:op(),kind:'define',id:'x2',base:0,values:base('x',[opt('o1','Good'),opt('o2','good')])},T),/./);ok('A5-real','真模組：重複選項');
 assert.ok(CT.exportCsv(s,'petA').includes('普通'));ok('A6-real','真模組：CSV 含當時文字（公式注入另由 csvCell 既有測試涵蓋）');
 const port=CT.toPortable(s,['petA']);assert.strictEqual(port.version,2);const forged=JSON.parse(JSON.stringify(port));forged.pets[0].records[0].value.label='偽造';throws(()=>CT.fromPortable(forged,['petA']),/./);ok('A8-real','真模組：v2 匯出，偽造快照整份拒絕');
 pending('C03-real','改綁請求的鍵名待實作決定後補上');pending('A11','VoiceOver 朗讀選單名稱：iPhone 實機');
})();

console.log(out.join('\n'));
console.log('P4-A choice contract: '+out.filter(l=>l.startsWith('PASS')).length+' passed, '+out.filter(l=>l.startsWith('PENDING')).length+' pending wiring');
