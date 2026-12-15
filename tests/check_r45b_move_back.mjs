// R45b move-back safety (Node only, fake rows): the memorial copy is removed only after a regular row with the same
// id, the same pet and matching fields is confirmed. A duplicate key (23505) alone never removes it (board 1605/1608).
import {readFileSync} from 'node:fs';
const src=readFileSync(process.argv[2]||new URL('../app.js',import.meta.url),'utf8');
const pick=name=>{const i=src.indexOf('function '+name+'(');if(i<0)throw Error('missing '+name);const start=src.slice(i-6,i)==='async '?i-6:i;let d=0;for(let k=src.indexOf('{',i);k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'&&--d===0)return src.slice(start,k+1)}};
// Helpers are optional so the same check also runs (and fails) on the older version, as a baseline.
const keys=src.match(/const MEMORIAL_META_KEYS=[^\n]+/)?.[0]||'';const opt=n=>{try{return pick(n)}catch{return ''}};
const body=keys+'\n'+['memorialMovedId','memorialSameValue','memorialMovedMatches','memorialFindMoved'].map(opt).join('\n')+'\n'+pick('memorialMoveBack')+'\nreturn memorialMoveBack';
let pass=0,fail=0;const ok=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
const MEM={id:'aaaaaaaa-bbbb-4ccc-9ddd-eeeeeeeeeeee',pet_id:'pa',source_table:'fund_transactions',occurred_on:'2026-10-07',payload:{kind:'expense',amount_minor:7000,note:'假中斷',occurred_on:'2026-10-07'}};
const WALK={id:'local-17-abc',pet_id:'pa',source_table:'walk_sessions',occurred_on:'2026-10-08',payload:{started_at:'2026-10-08T09:00:00+08:00',ended_at:'2026-10-08T09:20:00+08:00',duration_seconds:1200}};
function run({mode='guest',rows=[MEM],state={},insert,remote=null,deleteFails=false,cloudSafe=(t,v)=>v}){
 const meta={mode,user:mode==='cloud'?{id:'u1'}:null,state:{memorial_records:rows.map(r=>({...r})),fund_transactions:[],walk_sessions:[],...state}};
 const calls=[];
 const write=async(t,v,m,id)=>{calls.push([t,m,id]);
  if(t==='memorial_records'&&m==='delete'){if(deleteFails)throw Error('fake removal failure');meta.state.memorial_records=meta.state.memorial_records.filter(x=>x.id!==id);return true}
  if(m==='insert'){if(insert)return insert(t,v,meta);const row={...v,created_at:'2026-12-15T00:00:00Z'};meta.state[t].push(row);return row}};
 const getClient=async()=>({from:t=>{const q={eq:()=>q,select:()=>q,maybeSingle:async()=>({data:remote?.(t)??null,error:null})};return q}});
 const memorialTarget=()=>null;
 const fn=new Function('meta','write','getClient','memorialTarget','cloudSafe',body)(meta,write,getClient,memorialTarget,cloudSafe);
 return fn('pa').then(res=>({res,meta,calls}));
}
const movedId=new Function((src.match(/function memorialMovedId[^\n]+/)||['function memorialMovedId(i){return i}'])[0]+';return memorialMovedId')();
ok(movedId('aaaaaaaa-bbbb-4ccc-9ddd-eeeeeeeeeeee')==='aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee'&&movedId('local-17-abc')==='mv-local-17-abc','moved id is fixed and derived');
ok(movedId('aaaaaaaa-bbbb-4ccc-9ddd-eeeeeeeeeeee')!=='aaaaaaaa-bbbb-4ccc-9ddd-eeeeeeeeeeee','moved id never equals the memorial id (backups need unique ids)');
const dup=()=>{const e=Error('duplicate key');e.code='23505';throw e};
const fundSum=m=>m.state.fund_transactions.filter(r=>r.pet_id==='pa').reduce((a,r)=>a+Number(r.amount_minor),0);
let o=await run({});ok(o.res.moved===1&&o.meta.state.memorial_records.length===0&&fundSum(o.meta)===7000,'guest: moved once');
o=await run({mode:'cloud',insert:dup});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&!o.calls.some(c=>c[0]==='memorial_records'),'cloud 23505, no row in target: copy kept, not removed');
o=await run({mode:'cloud',insert:dup,remote:()=>({id:'aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',pet_id:'pa',owner_id:'u1',kind:'expense',amount_minor:7000,note:'假中斷',occurred_on:'2026-10-07'})});
ok(o.res.moved===1&&o.meta.state.memorial_records.length===0,'cloud 23505, matching row read back: copy removed');
o=await run({mode:'cloud',insert:dup,remote:()=>({id:'aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',pet_id:'pa',kind:'expense',amount_minor:9999,note:'假中斷',occurred_on:'2026-10-07'})});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1,'cloud 23505, fields differ: copy kept');
o=await run({mode:'cloud',insert:dup,remote:()=>({id:'aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',pet_id:'pb',kind:'expense',amount_minor:7000,note:'假中斷',occurred_on:'2026-10-07'})});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1,'cloud 23505, other pet: copy kept');
o=await run({mode:'cloud',rows:[WALK],insert:dup,remote:()=>({id:'mv-local-17-abc',pet_id:'pa',started_at:'2026-10-08T01:00:00+00:00',ended_at:'2026-10-08T01:20:00+00:00',duration_seconds:1200})});
ok(o.res.moved===1,'cloud 23505, same instant in another offset: matches');
o=await run({insert:()=>{throw Error('disk full')}});ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&fundSum(o.meta)===0,'insert fails: copy kept, nothing counted');
o=await run({state:{fund_transactions:[{id:'aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',pet_id:'pa',kind:'expense',amount_minor:7000,note:'假中斷',occurred_on:'2026-10-07'}]}});
ok(o.res.moved===1&&!o.calls.some(c=>c[1]==='insert')&&fundSum(o.meta)===7000,'retry with confirmed local row: no second insert, 7,000 once');
o=await run({state:{fund_transactions:[{id:'aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',pet_id:'pa',kind:'expense',amount_minor:1,note:'別的',occurred_on:'2026-10-07'}]}});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&fundSum(o.meta)===1,'local row with same id but other fields: copy kept, no insert');
o=await run({deleteFails:true});ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&fundSum(o.meta)===7000,'removal fails: copy kept, regular written once');
// Missing-field rule (board 1659/1661/1678): absent, null or different required values keep the copy; absent is not 0.
const MID='aaaaaaaa-bbbb-8ccc-9ddd-eeeeeeeeeeee',base={id:MID,pet_id:'pa',kind:'expense',note:'假中斷',occurred_on:'2026-10-07'};
const dels=o=>o.calls.filter(c=>c[0]==='memorial_records'&&c[1]==='delete').length;
o=await run({mode:'cloud',insert:dup,remote:()=>({...base})});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&dels(o)===0,'cloud 23505, amount_minor missing on target: copy kept');
o=await run({mode:'cloud',insert:dup,remote:()=>({...base,amount_minor:null})});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&dels(o)===0,'cloud 23505, amount_minor null on target: copy kept');
o=await run({mode:'cloud',insert:dup,remote:()=>({...base,amount_minor:0})});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&dels(o)===0,'cloud 23505, amount_minor 0 vs 7000: copy kept');
o=await run({state:{fund_transactions:[{...base}]}});
ok(o.res.failed===1&&o.meta.state.memorial_records.length===1&&!o.calls.some(c=>c[1]==='insert'),'guest local row without amount_minor: copy kept, no insert');
const ZERO={...MEM,payload:{...MEM.payload,amount_minor:0}};
o=await run({mode:'cloud',rows:[ZERO],insert:dup,remote:()=>({...base,amount_minor:0})});
ok(o.res.moved===1&&dels(o)===1,'explicit 0 on both sides: matches, removed once');
o=await run({mode:'cloud',rows:[ZERO],insert:dup,remote:()=>({...base})});
ok(o.res.failed===1&&dels(o)===0,'expected 0, target missing: copy kept (missing is not 0)');
o=await run({mode:'cloud',rows:[ZERO],insert:dup,remote:()=>({...base,amount_minor:null})});
ok(o.res.failed===1&&dels(o)===0,'expected 0, target null: copy kept');
o=await run({mode:'cloud',rows:[ZERO],insert:dup,remote:()=>({...base,amount_minor:false})});
ok(o.res.failed===1&&dels(o)===0,'expected 0, target false: copy kept (no truthiness merge)');
o=await run({mode:'cloud',rows:[ZERO],insert:dup,remote:()=>({...base,amount_minor:''})});
ok(o.res.failed===1&&dels(o)===0,'expected 0, target empty string: copy kept');
o=await run({mode:'cloud',insert:dup,remote:()=>({...base,amount_minor:7000})});
ok(o.res.moved===1&&dels(o)===1&&o.meta.state.memorial_records.length===0,'all fields match: removed exactly once');
o=await run({mode:'cloud',insert:dup,remote:()=>{const x={...base,amount_minor:7000};delete x.note;return x},cloudSafe:(t,v)=>{const x={...v};delete x.note;return x}});
ok(o.res.moved===1&&dels(o)===1,'older cloud schema drops a field on write: absence of that field alone is accepted');
o=await run({mode:'cloud',insert:dup,remote:()=>{const x={...base};delete x.note;return x},cloudSafe:(t,v)=>{const x={...v};delete x.note;return x}});
ok(o.res.failed===1&&dels(o)===0,'older cloud schema: dropped field absent but amount_minor missing: copy kept');
console.log(`R45b move-back: ${pass} passed, ${fail} failed`);process.exit(fail?1:0);
