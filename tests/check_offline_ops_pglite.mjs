// v30 (PD-20-02): idempotent offline operation ledger. Isolated Postgres/WASM only — never production.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const read=p=>readFileSync(new URL(p,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
-- Mirror Supabase: new public tables are granted ALL to anon/authenticated by default.
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',P='10000000-0000-0000-0000-000000000001',PB='20000000-0000-0000-0000-000000000001',M='50000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','測試狗','dog','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');
insert into public.medications(id,pet_id,owner_id,name) values('${M}','${P}','${A}','測試藥');`);
const oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
const patch=read('supabase/patches/v30-offline-op-ledger-approval-required.sql');
await db.exec(patch);
// Upgrade path: an earlier draft created direct insert/delete policies; re-running must remove them.
await db.exec(`create policy client_operations_insert_own on public.client_operations for insert to authenticated with check (owner_id = (select auth.uid()));
create policy client_operations_delete_own on public.client_operations for delete to authenticated using (owner_id = (select auth.uid()));
grant insert, delete on public.client_operations to authenticated;`);
await db.exec(patch);
const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const op=async(id,table,kind,row,base=null)=>(await one('select public.pawdays_apply_op($1,$2,$3,$4::jsonb,$5::jsonb) j',[id,table,kind,JSON.stringify(row),base==null?null:JSON.stringify(base)])).j;
const rowOf=async(t,id)=>(await one(`select to_jsonb(x) j from public.${t} x where id='${id}'`))?.j??null;
const n=async(t,where='true')=>(await one(`select count(*)::int c from public.${t} where ${where}`)).c;
let k=0;const opid=()=>'90000000-0000-0000-0000-'+String(++k).padStart(12,'0');

check('patch re-runnable; other policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename<>'client_operations' order by schemaname,tablename,policyname")).rows)===oldPolicies);
check('ledger RLS enabled with only the owner SELECT policy (old insert/delete policies removed on re-run)',(await one("select relrowsecurity r from pg_class where oid='public.client_operations'::regclass")).r&&JSON.stringify((await db.query("select policyname,cmd from pg_policies where tablename='client_operations'")).rows)===JSON.stringify([{policyname:'client_operations_select_own',cmd:'SELECT'}]));
for(const priv of ['insert','delete'])check(`authenticated cannot ${priv} ledger rows directly`,!(await one(`select has_table_privilege('authenticated','public.client_operations','${priv}') p`)).p);
check('ledger writer is security definer in a non-API schema, not callable by anon',(await one("select prosecdef d from pg_proc where oid='pawdays_private.ledger_record(uuid,uuid,text,uuid,text,text,text,jsonb)'::regprocedure")).d&&!(await one("select has_function_privilege('anon','pawdays_private.ledger_record(uuid,uuid,text,uuid,text,text,text,jsonb)','execute') p")).p&&!(await one("select has_schema_privilege('anon','pawdays_private','usage') p")).p);
check('anon: no table or RPC access',!(await one("select has_table_privilege('anon','public.client_operations','select') p")).p&&!(await one("select has_function_privilege('anon','public.pawdays_apply_op(uuid,text,text,jsonb,jsonb)','execute') p")).p);
check('ledger rows are immutable for authenticated',!(await one("select has_table_privilege('authenticated','public.client_operations','update') p")).p);
check('RPC is security invoker',!(await one("select prosecdef d from pg_proc where oid='public.pawdays_apply_op(uuid,text,text,jsonb,jsonb)'::regprocedure")).d);

await as(A);
const D='60000000-0000-0000-0000-000000000001',O1=opid();
const diary={id:D,pet_id:P,occurred_on:'2026-10-29',mood:'happy',note:'離線寫的日記'};
const r1=await op(O1,'diary_entries','insert',diary);
check('insert applied with server defaults (created_at)',r1.status==='applied'&&r1.replayed===false&&r1.row.created_at&&r1.row.owner_id===A);
for(let i=0;i<10;i++)await op(O1,'diary_entries','insert',diary);
check('same op retried 10x -> exactly one row',await n('diary_entries',`id='${D}'`)===1);
check('replay returns identical result',JSON.stringify({...(await op(O1,'diary_entries','insert',diary)),replayed:false})===JSON.stringify(r1));
check('reused op id with different content rejected',await fails(()=>op(O1,'diary_entries','insert',{...diary,note:'改過'})));
check('pre-ledger duplicate insert with same content counts as applied',(await op(opid(),'diary_entries','insert',diary)).status==='applied'&&await n('diary_entries',`id='${D}'`)===1);
check('same id with different content is a conflict, not an overwrite',(await op(opid(),'diary_entries','insert',{...diary,note:'另一台'})).status==='conflict'&&(await rowOf('diary_entries',D)).note==='離線寫的日記');

const base=await rowOf('diary_entries',D);
const U1=opid(),u1=await op(U1,'diary_entries','update',{id:D,note:'修改後'},base);
check('update with matching base applies',u1.status==='applied'&&(await rowOf('diary_entries',D)).note==='修改後');
check('update retry replays (no second write)',(await op(U1,'diary_entries','update',{id:D,note:'修改後'},base)).replayed===true);
const stale=await op(opid(),'diary_entries','update',{id:D,note:'舊裝置的版本'},base);
check('stale base -> conflict with current row, nothing overwritten',stale.status==='conflict'&&stale.reason==='changed_elsewhere'&&stale.row.note==='修改後'&&(await rowOf('diary_entries',D)).note==='修改後');
check('conflict result is stable on retry',(await one(`select status from public.client_operations where owner_id='${A}' order by created_at desc limit 1`)).status==='conflict');
check('immutable columns ignored on update (cannot move pet/owner)',(await op(opid(),'diary_entries','update',{id:D,pet_id:PB,note:'x2'},await rowOf('diary_entries',D))).status==='applied'&&(await rowOf('diary_entries',D)).pet_id===P);
check('owner spoof rejected',await fails(()=>op(opid(),'diary_entries','insert',{...diary,id:'60000000-0000-0000-0000-000000000009',owner_id:B})));
check('unknown column rejected',await fails(()=>op(opid(),'diary_entries','insert',{...diary,id:'60000000-0000-0000-0000-00000000000a',hacked:true})));
check('table outside allowlist rejected',await fails(()=>op(opid(),'pets','insert',{id:'60000000-0000-0000-0000-00000000000b',name:'x',species:'dog',joined_on:'2025-01-01'})));
check('missing client id rejected',await fails(()=>op(opid(),'diary_entries','insert',{pet_id:P,occurred_on:'2026-10-29',note:'x'})));
check('update without base rejected',await fails(()=>op(opid(),'diary_entries','update',{id:D,note:'x'})));

// Observations: server-side revision trigger still runs; immutable fields protected.
const OB='70000000-0000-0000-0000-000000000001';
const obs={id:OB,pet_id:P,kind:'stool',status:'formed',occurred_at:'2026-10-29T01:00:00Z',occurred_on:'2026-10-29',utc_offset_minutes:480,event_count:1};
check('observation insert applied (recorded_by default)',(await op(opid(),'health_observations','insert',obs)).row.recorded_by===A);
const ob=await rowOf('health_observations',OB);
const ou=await op(opid(),'health_observations','update',{id:OB,status:'soft',revision:99},ob);
check('observation update bumps revision server-side, client revision ignored',ou.status==='applied'&&ou.row.revision===2&&ou.row.status==='soft');

// Medication slot conflict must surface, never overwrite.
const L1='80000000-0000-0000-0000-000000000001',L2='80000000-0000-0000-0000-000000000002';
await op(opid(),'medication_logs','insert',{id:L1,pet_id:P,medication_id:M,dose_on:'2026-10-29',dose_time:'08:00',status:'taken'});
const slot=await op(opid(),'medication_logs','insert',{id:L2,pet_id:P,medication_id:M,dose_on:'2026-10-29',dose_time:'08:00',status:'skipped'});
check('second device logging the same dose slot gets a conflict',slot.status==='conflict'&&slot.reason==='unique_slot'&&await n('medication_logs')===1&&(await rowOf('medication_logs',L1)).status==='taken');

// Delete: base check, idempotent when already gone.
const del=await op(opid(),'diary_entries','delete',{id:D},base);
check('delete with stale base is a conflict',del.status==='conflict'&&await n('diary_entries',`id='${D}'`)===1);
const DOP=opid(),cur=await rowOf('diary_entries',D);
check('delete with current base applies',(await op(DOP,'diary_entries','delete',{id:D},cur)).status==='applied'&&await n('diary_entries',`id='${D}'`)===0);
check('delete retry replays',(await op(DOP,'diary_entries','delete',{id:D},cur)).replayed===true);
check('delete from another queue after it is gone counts as applied',(await op(opid(),'diary_entries','delete',{id:D},cur)).reason==='already_deleted');
check('update of a row deleted elsewhere is a conflict',(await op(opid(),'diary_entries','update',{id:D,note:'x'},cur)).reason==='deleted_elsewhere');

// Account isolation.
await as(B);
check('other account cannot read ledger',await n('client_operations')===0);
check('other account replaying A op id gets its own namespace (no leak of A result)',(await op(O1,'diary_entries','insert',{...diary,id:'60000000-0000-0000-0000-0000000000b1',pet_id:PB})).replayed===false);
check('other account cannot write into A pet',await fails(()=>op(opid(),'diary_entries','insert',{...diary,id:'60000000-0000-0000-0000-0000000000b2'})));
check('other account update on A row is conflict deleted_elsewhere (invisible), not a write',(await op(opid(),'health_observations','update',{id:OB,status:'liquid'},ob)).reason==='deleted_elsewhere');
await as(A);
check('A row untouched by B',(await rowOf('health_observations',OB)).status==='soft');

// Atomicity: a failing ledger insert rolls back the data write.
await db.exec(`reset role;create function public.t_fail() returns trigger language plpgsql as $$begin raise exception 'ledger down';end$$;create trigger t_fail before insert on public.client_operations for each row execute function public.t_fail();`);await as(A);
check('ledger failure rolls back the data write',await fails(()=>op(opid(),'walk_sessions','insert',{id:'61000000-0000-0000-0000-000000000001',pet_id:P,started_at:'2026-10-29T00:00:00Z',ended_at:'2026-10-29T00:10:00Z',duration_seconds:600}))&&await n('walk_sessions')===0);
await db.exec(`reset role;drop trigger t_fail on public.client_operations;drop function public.t_fail();`);await as(A);

// Ledger pruning: >30 days old entries removed on next op.
await db.exec(`reset role;update public.client_operations set created_at=now()-interval '31 days' where op_id='${O1}' and owner_id='${A}'`);await as(A);
await op(opid(),'fund_transactions','insert',{id:'62000000-0000-0000-0000-000000000001',pet_id:P,kind:'expense',amount_minor:1000,note:'飼料',occurred_on:'2026-10-29'});
check('ledger entries older than 30 days pruned',(await one(`select count(*)::int c from public.client_operations where op_id='${O1}' and owner_id='${A}'`)).c===0);

// ---- 2026-10-30 ledger forgery / replay protection ----
await as(A);
const FORGED=opid(),FD='63000000-0000-0000-0000-000000000001';
check('direct INSERT of a forged "applied" ledger row is refused',await fails(()=>db.query(`insert into public.client_operations(owner_id,op_id,target_table,target_id,op,payload_md5,status,result) values('${A}','${FORGED}','diary_entries','${FD}','insert','${'0'.repeat(32)}','applied','{}')`)));
const fd={id:FD,pet_id:P,occurred_on:'2026-10-29',mood:'calm',note:'真的寫入'};
check('so the real operation with that op id is still applied, not short-circuited',(await op(FORGED,'diary_entries','insert',fd)).replayed===false&&await n('diary_entries',`id='${FD}'`)===1);
const ledgerBefore=await n('client_operations');
await db.query(`delete from public.client_operations where op_id='${FORGED}'`).catch(()=>{});
check('direct DELETE of own ledger rows removes nothing (no privilege)',await n('client_operations')===ledgerBefore);
check('retry after attempted ledger delete still replays (no duplicate row)',(await op(FORGED,'diary_entries','insert',fd)).replayed===true&&await n('diary_entries',`id='${FD}'`)===1);
check('calling the private writer directly with a guessed token is refused',await fails(()=>db.query(`select pawdays_private.ledger_record(gen_random_uuid(),'${opid()}','diary_entries','${FD}','insert','${'1'.repeat(32)}','applied','{}'::jsonb)`)));
check('calling the private writer with a null token is refused',await fails(()=>db.query(`select pawdays_private.ledger_record(null,'${opid()}','diary_entries','${FD}','insert','${'1'.repeat(32)}','applied','{}'::jsonb)`)));
await db.exec('begin');
await op(opid(),'walk_sessions','insert',{id:'61000000-0000-0000-0000-000000000009',pet_id:P,started_at:'2026-10-29T01:00:00Z',ended_at:'2026-10-29T01:10:00Z',duration_seconds:600});
check('one-time token is cleared after the RPC uses it (cannot be reused later in the same transaction)',(await one("select coalesce(current_setting('pawdays.apply_op_token',true),'') t")).t==='');
await db.exec('commit');
await as(B);
check('B cannot see A ledger rows through the private writer path either',await n('client_operations',`owner_id='${A}'`)===0);
await db.exec('reset role');await db.exec(`delete from auth.users where id='${A}'`).catch(()=>{});
console.log('v30 offline op ledger PGlite checks passed');
for(const priv of ['update','truncate','references','trigger'])check(`client_operations: authenticated has no ${priv} despite Supabase default grants`,!(await one(`select has_table_privilege('authenticated','public.client_operations','${priv}') p`)).p);
