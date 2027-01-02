// PD-103 UI 測試用的假雲端：把 App 送出的 select／rpc 用「該使用者的身分」跑在隔離 PGlite 上，RLS 與函式都是真的 SQL。
// 不是 PostgREST：狀態碼依 PostgREST 的對照（42501→403）自行換算。只聽 127.0.0.1，只有假資料。
import {createServer} from 'node:http';
import {db,patch,id,clock,read} from './pd103_db.mjs';
if(!process.env.PD103_NO_PATCH)await db.exec(patch);
// 收費前置測試：只在這個隔離資料庫套用 v54 並打開收費開關
if(process.env.PAWDAYS_TEST_BILLING){await db.exec(read('supabase/drafts/v54-paid-feature-uses-DRAFT.sql'));await db.exec(`create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select true $$`)}
const O=id(1),S=id(2),X=id(3),P=id(1,'1'),P2=id(2,'1'),M=id(1,'2');
await db.exec(`insert into auth.users(id) values('${O}'),('${S}'),('${X}');
insert into public.pets(id,owner_id,name,species,joined_on,breed,allergies,care_notes,microchip_no,profile_details) values
('${P}','${O}','假狗豆豆','dog','2025-01-01','柴犬','雞肉','一天兩餐，散步要牽繩','900000000000001','{"emergency":{"chip":"CHIP-SECRET","clinic":"假動物醫院","clinic_phone":"02-0000-0000","contact_name":"假聯絡人","contact_phone":"0900-000-000"}}'),
('${P2}','${X}','別家的貓','cat','2025-01-01','','','',null,'{}');
insert into public.medications(id,pet_id,owner_id,name,dose,instructions,dose_times,reminder_time) values('${M}','${P}','${O}','假保健品','一顆','飯後','{08:00,20:00}','08:00');
insert into public.diary_entries(pet_id,owner_id,note,occurred_on) values('${P}','${O}','DIARY-SECRET','2026-12-01');`);
const q=n=>{if(!/^[a-z_0-9]+$/.test(n))throw Error('bad name '+n);return '"'+n+'"'};
const STATUS={'42501':403,'22023':400,'23514':400,'23505':409,'42P01':404,'42883':404};
let calls=[];
async function run(b){
 if(b.sql)return {data:(await db.query(b.sql)).rows,error:null};
 if('clock' in b){await clock(b.clock);return {data:null,error:null}}
 if(b.calls){const out=calls;calls=[];return {data:out,error:null}}
 const act=async()=>{
  if(b.rpc){const ks=Object.keys(b.args||{}),r=await db.query(`select to_jsonb(public.${q(b.rpc)}(${ks.map((k,i)=>q(k)+'=>$'+(i+1)).join(',')})) v`,ks.map(k=>b.args[k]));return r.rows[0].v}
  const w=(b.eq||[]).map(([k],i)=>q(k)+'=$'+(i+1)),cols=b.cols==='*'?'*':b.cols.split(',').map(c=>q(c.trim())).join(',');
  return (await db.query(`select to_jsonb(t) v from (select ${cols} from public.${q(b.table)}${w.length?' where '+w.join(' and '):''}${(b.order||[]).length?' order by '+b.order.map(([k,asc])=>q(k)+(asc?'':' desc')).join(','):''} limit ${Number(b.limit??1000)} offset ${Number(b.offset||0)}) t`,(b.eq||[]).map(x=>x[1]))).rows.map(r=>r.v)};
 let out;await db.exec(`reset role;set role ${b.user?'authenticated':'anon'};select set_config('request.jwt.claim.sub','${b.user?id(Number(b.user)):''}',false);`);
 try{out={data:await act(),error:null,status:200}}catch(e){const code=e.code==='42P01'?'PGRST205':e.code==='42883'?'PGRST202':e.code;out={data:null,error:{code,message:e.message},status:STATUS[e.code]||400}}finally{await db.exec('reset role')}
 calls.push({user:b.user,rpc:b.rpc,table:b.table,args:b.args,status:out.status,code:out.error?.code});return out}
let chain=Promise.resolve();
const srv=createServer((req,res)=>{let body='';req.on('data',d=>body+=d);req.on('end',()=>{chain=chain.then(async()=>{let out;try{out=await run(JSON.parse(body))}catch(e){out={data:null,error:{code:'TEST',message:e.message},status:500}}res.end(JSON.stringify(out))})})});
srv.listen(0,'127.0.0.1',()=>console.log('READY '+srv.address().port));
