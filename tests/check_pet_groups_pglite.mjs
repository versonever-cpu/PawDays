// v32 (PD-24-01): pet groups. Isolated Postgres/WASM only — never production.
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
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b';
const P1='10000000-0000-0000-0000-000000000001',P2='10000000-0000-0000-0000-000000000002',P3='10000000-0000-0000-0000-000000000003',PB='20000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','大橘','cat','2025-01-01'),('${P2}','${A}','小黑','cat','2025-01-01'),('${P3}','${A}','旺財','dog','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');`);
const snap=async()=>JSON.stringify((await db.query(`select (select jsonb_agg(to_jsonb(x) order by id) from public.pets x) p,(select count(*) from public.fund_transactions) f`)).rows);
const before=await snap(),oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
const patch=read('supabase/patches/v32-pet-groups-approval-required.sql');await db.exec(patch);
// Upgrade path: the earlier draft let users insert batches and delete old ones directly.
await db.exec(`create policy pet_group_batches_insert_own on public.pet_group_batches for insert to authenticated with check (owner_id = (select auth.uid()));
create policy pet_group_batches_delete_old_own on public.pet_group_batches for delete to authenticated using (owner_id = (select auth.uid()) and created_at < now() - interval '30 days');
grant insert, delete on public.pet_group_batches to authenticated;`);
await db.exec(patch);
const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const rec=async(g,b,t,tpl,split=null)=>(await one('select public.pawdays_group_record($1,$2,$3,$4::jsonb,$5) j',[g,b,t,JSON.stringify(tpl),split])).j;
const cnt=async(t,w='true')=>(await one(`select count(*)::int c from public.${t} where ${w}`)).c;

check('re-runnable; existing data and policies unchanged',await snap()===before&&JSON.stringify((await db.query("select * from pg_policies where tablename not like 'pet_group%' order by schemaname,tablename,policyname")).rows)===oldPolicies);
for(const t of ['pet_groups','pet_group_members','pet_group_batches']){
 check(`${t}: RLS on`,(await one(`select relrowsecurity r from pg_class where oid='public.${t}'::regclass`)).r);
 check(`${t}: anon has nothing`,!(await one(`select has_table_privilege('anon','public.${t}','select,insert,update,delete,truncate') p`)).p);
 check(`${t}: authenticated has no truncate`,!(await one(`select has_table_privilege('authenticated','public.${t}','truncate') p`)).p);
}
check('batch ledger is read-only for users (old insert/delete policies removed on re-run)',JSON.stringify((await db.query("select policyname from pg_policies where tablename='pet_group_batches'")).rows.map(r=>r.policyname))==='["pet_group_batches_select_own"]'&&!(await one("select has_table_privilege('authenticated','public.pet_group_batches','insert') p")).p&&!(await one("select has_table_privilege('authenticated','public.pet_group_batches','delete') p")).p);
check('batch writer is definer in non-API schema, anon cannot use it',(await one("select prosecdef d from pg_proc where oid='pawdays_private.group_batch_record(uuid,uuid,uuid,text,text,uuid[],uuid[])'::regprocedure")).d&&!(await one("select has_function_privilege('anon','pawdays_private.group_batch_record(uuid,uuid,uuid,text,text,uuid[],uuid[])','execute') p")).p);
check('batch ledger cannot be updated by users',!(await one("select has_table_privilege('authenticated','public.pet_group_batches','update') p")).p);
check('RPC invoker, anon cannot execute',!(await one("select prosecdef d from pg_proc where proname='pawdays_group_record'")).d&&!(await one("select has_function_privilege('anon','public.pawdays_group_record(uuid,uuid,text,jsonb,text)','execute') p")).p);

await as(A);
const G=(await one(`insert into public.pet_groups(name) values('貓咪們') returning id`)).id;
await db.exec(`insert into public.pet_group_members(group_id,pet_id,sort_order) values('${G}','${P2}',1),('${G}','${P1}',0)`);
check('owner creates a group with own pets',await cnt('pet_group_members')===2);
check('cannot add another account\'s pet',await fails(()=>db.exec(`insert into public.pet_group_members(group_id,pet_id) values('${G}','${PB}')`)));
check('blank name rejected',await fails(()=>db.exec(`insert into public.pet_groups(name) values('   ')`)));
check('group owner cannot be changed',await fails(()=>db.exec(`update public.pet_groups set owner_id='${B}' where id='${G}'`)));

const B1='90000000-0000-0000-0000-000000000001';
const obs={kind:'appetite',status:'finished',occurred_at:'2026-10-29T01:00:00Z',occurred_on:'2026-10-29',utc_offset_minutes:480,food_type:'乾糧'};
const r1=await rec(G,B1,'health_observations',obs);
check('group record writes one row per member, in member order',r1.record_ids.length===2&&r1.pet_ids[0]===P1&&r1.pet_ids[1]===P2&&await cnt('health_observations')===2);
check('each row belongs to exactly one pet and to the caller',(await one(`select count(distinct pet_id)::int p,bool_and(owner_id='${A}') o,bool_and(recorded_by='${A}') r from public.health_observations`)).p===2);
for(let i=0;i<5;i++)await rec(G,B1,'health_observations',obs);
check('retrying the same batch never duplicates',await cnt('health_observations')===2);
await db.exec(`insert into public.pet_group_members(group_id,pet_id) values('${G}','${P3}')`);
const replay=await rec(G,B1,'health_observations',obs);
check('retry after membership change replays original pets only',replay.replayed===true&&replay.pet_ids.length===2&&await cnt('health_observations')===2);
await db.exec(`delete from public.pet_group_batches where batch_id='${B1}'`).catch(()=>{});
check('recent batch records cannot be deleted by the user (keeps retry protection)',await cnt('pet_group_batches',`batch_id='${B1}'`)===1);
const FB='90000000-0000-0000-0000-0000000000f1';
check('forged batch row via direct INSERT refused',await fails(()=>db.exec(`insert into public.pet_group_batches(owner_id,batch_id,group_id,target_table,payload_md5,pet_ids,record_ids) values('${A}','${FB}','${G}','diary_entries','${'0'.repeat(32)}','{${P1}}','{${P1}}')`)));
check('forged batch via the private writer without the RPC token refused',await fails(()=>db.query(`select pawdays_private.group_batch_record(gen_random_uuid(),'${FB}','${G}','diary_entries','${'0'.repeat(32)}','{${P1}}'::uuid[],'{${P1}}'::uuid[])`)));
check('so the real batch with that id still writes its records',(await rec(G,FB,'diary_entries',{occurred_on:'2026-10-29',note:'真的一起寫'})).replayed===false&&await cnt('diary_entries',"note='真的一起寫'")===3);
check('reused batch id with different content rejected',await fails(()=>rec(G,B1,'health_observations',{...obs,status:'left'})));
check('template cannot set pet/owner/id',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000002','diary_entries',{occurred_on:'2026-10-29',note:'x',pet_id:PB})));
check('unknown column rejected',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000003','diary_entries',{occurred_on:'2026-10-29',note:'x',evil:1})));
check('medication logs not allowed through groups',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000004','medication_logs',{dose_on:'2026-10-29',status:'taken'})));
check('invalid row aborts the whole batch (no partial writes)',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000005','diary_entries',{occurred_on:'2026-10-29',note:'   '}))&&await cnt('diary_entries',"note<>'真的一起寫'")===0);

// Expenses: even split with deterministic remainder, or all on the first pet.
const E1='90000000-0000-0000-0000-000000000010';
const exp={kind:'expense',amount_minor:100000,note:'分類：飼料零食\n群組：貓咪們',occurred_on:'2026-10-29'};
check('expense requires an explicit split choice',await fails(()=>rec(G,E1,'fund_transactions',exp)));
const e=await rec(G,E1,'fund_transactions',exp,'even');
const parts=(await db.query(`select pet_id,amount_minor::int a from public.fund_transactions order by amount_minor desc,pet_id`)).rows;
check('even split of 1000.00 over 3 pets sums exactly to the total',parts.length===3&&parts.reduce((s,p)=>s+p.a,0)===100000);
check('remainder cents go to the first pets in order (33334, 33333, 33333)',parts.map(p=>p.a).join()==='33334,33333,33333'&&parts[0].pet_id===P1);
const E2='90000000-0000-0000-0000-000000000011';
const f=await rec(G,E2,'fund_transactions',{...exp,amount_minor:5000},'first');
check('"first" puts the whole amount on the first pet only',f.record_ids.length===1&&f.pet_ids[0]===P1&&(await cnt('fund_transactions',`amount_minor=5000`))===1);
check('amount smaller than member count cannot be split',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000012','fund_transactions',{...exp,amount_minor:2},'even')));
check('split option rejected outside expenses',await fails(()=>rec(G,'90000000-0000-0000-0000-000000000013','walk_sessions',{started_at:'2026-10-29T00:00:00Z',ended_at:'2026-10-29T00:10:00Z',duration_seconds:600},'even')));
const w=await rec(G,'90000000-0000-0000-0000-000000000014','walk_sessions',{started_at:'2026-10-29T00:00:00Z',ended_at:'2026-10-29T00:10:00Z',duration_seconds:600});
check('shared walk recorded for every member',w.record_ids.length===3&&await cnt('walk_sessions')===3);

// Isolation.
await as(B);
check('other account sees no groups, members or batches',await cnt('pet_groups')+await cnt('pet_group_members')+await cnt('pet_group_batches')===0);
check('other account cannot record via A group',await fails(()=>rec(G,'90000000-0000-0000-0000-0000000000b1','diary_entries',{occurred_on:'2026-10-29',note:'x'})));
check('other account cannot add own pet to A group',await fails(()=>db.exec(`insert into public.pet_group_members(group_id,pet_id,owner_id) values('${G}','${PB}','${B}')`)));
await as(A);

// Limits.
const G2=(await one(`insert into public.pet_groups(name) values('上限測試') returning id`)).id;
await db.exec('reset role');
for(let i=0;i<10;i++)await db.exec(`insert into public.pets(id,owner_id,name,species,joined_on) values('30000000-0000-0000-0000-0000000000${String(i).padStart(2,'0')}','${A}','p${i}','cat','2025-01-01')`);
await as(A);
for(let i=0;i<10;i++)await db.exec(`insert into public.pet_group_members(group_id,pet_id) values('${G2}','30000000-0000-0000-0000-0000000000${String(i).padStart(2,'0')}')`);
check('11th pet in a group rejected',await fails(()=>db.exec(`insert into public.pet_group_members(group_id,pet_id) values('${G2}','${P1}')`)));
for(let i=2;i<20;i++)await db.exec(`insert into public.pet_groups(name) values('g${i}')`);
check('21st group rejected',await fails(()=>db.exec(`insert into public.pet_groups(name) values('one too many')`)));

// Deleting groups or members never deletes records; deleting a pet only removes membership.
const recordsBefore=await cnt('health_observations')+await cnt('fund_transactions')+await cnt('walk_sessions');
await db.exec(`delete from public.pet_group_members where group_id='${G}' and pet_id='${P2}'`);
await db.exec(`delete from public.pet_groups where id='${G}'`);
check('deleting a group keeps every record',await cnt('health_observations')+await cnt('fund_transactions')+await cnt('walk_sessions')===recordsBefore&&await cnt('pet_group_members',`group_id='${G}'`)===0);
await db.exec(`delete from public.pets where id='30000000-0000-0000-0000-000000000000'`);
check('deleting a pet removes only its membership',await cnt('pet_group_members',`group_id='${G2}'`)===9&&await cnt('pet_groups',`id='${G2}'`)===1);
console.log('v32 pet groups PGlite checks passed');
