// PD-05/21/23: execute the approval-required SQL ONLY in isolated Postgres/WASM.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const init=readFileSync(new URL('supabase/001_init.sql',root),'utf8').replace(/create extension if not exists pgcrypto;/i,'');
const patch=readFileSync(new URL('supabase/patches/v261-observations-approval-required.sql',root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;`);
await db.exec(init);
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',P='10000000-0000-0000-0000-000000000001',P2='10000000-0000-0000-0000-000000000002',PB='20000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','測試狗','dog','2025-01-01'),('${P2}','${A}','另一隻','cat','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');
insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P}','${A}','weight','2025-01-01','舊資料保留');`);
const one=async sql=>(await db.query(sql)).rows[0];
const before=JSON.stringify((await db.query('select * from public.health_records order by id')).rows);
const oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
await db.exec(patch);
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const rejects=async sql=>{try{await db.exec(sql);return false}catch{return true}};
const base=`pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes`;
const values=(kind,status,pet=P,owner=A)=>`'${pet}','${owner}','${owner}','${kind}','${status}','2026-01-01T02:00:00Z','2026-01-01',480`;
check('existing records unchanged',JSON.stringify((await db.query('select * from public.health_records order by id')).rows)===before);
check('existing RLS policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename<>'health_observations' order by schemaname,tablename,policyname")).rows)===oldPolicies);
check('RLS enabled',(await one("select relrowsecurity r from pg_class where oid='public.health_observations'::regclass")).r);
check('four owner policies',(await one("select count(*)::int n from pg_policies where tablename='health_observations'")).n===4);
check('anon has no table privileges',!(await one("select has_table_privilege('anon','public.health_observations','select') p")).p);
await db.exec(`set role authenticated;select set_config('request.jwt.claim.sub','${A}',false);`);
for(const [kind,status] of [['appetite','finished'],['water','unknown'],['stool','formed'],['urine','usual'],['vomit','happened'],['energy','tired']])await db.exec(`insert into public.health_observations(${base}) values(${values(kind,status)})`);
// 有喝水 (stored as 'usual' plus a first note line) and 沒有喝 both save without a number under the current rule; a stored 0 does not.
await db.exec(`begin;insert into public.health_observations(${base},note) values(${values('water','usual')},'喝水：有喝水（沒有和平常比較）⁣');insert into public.health_observations(${base},note,amount,unit) values(${values('water','usual')},'喝水：有喝水（沒有和平常比較）⁣',120.5,'mL');insert into public.health_observations(${base}) values(${values('water','none')});`);
check('water: 有喝水 with or without a number and 沒有喝 are accepted',(await one("select count(*)::int as n from public.health_observations where kind='water' and (note='喝水：有喝水（沒有和平常比較）⁣' or status='none')")).n===3);
await db.exec('rollback');
check('water: 0 mL is still refused',await rejects(`insert into public.health_observations(${base},amount,unit) values(${values('water','none')},0,'mL')`));
check('six kinds save with unknown amounts',(await one('select count(*)::int n from public.health_observations where amount is null')).n===6);
check('no observation inferred from no rows',(await one(`select count(*)::int n from public.health_observations where pet_id='${P2}'`)).n===0);
await db.exec(`insert into public.health_observations(${base},event_count) values(${values('vomit','none')},0),(${values('stool','soft')},2);`);
check('same-day multiple events retained',(await one("select count(*)::int n from public.health_observations where kind='stool'")).n===2);
const bad=[
 ['kind/status mismatch',`insert into public.health_observations(${base}) values(${values('energy','finished')})`],
 ['unknown has no count',`insert into public.health_observations(${base},event_count) values(${values('urine','unknown')},0)`],
 ['none requires explicit zero',`insert into public.health_observations(${base}) values(${values('vomit','none')})`],
 ['none cannot have positive count',`insert into public.health_observations(${base},event_count) values(${values('vomit','none')},1)`],
 ['negative count',`insert into public.health_observations(${base},event_count) values(${values('stool','soft')},-1)`],
 ['fractional quantity rejected, never rounded',`insert into public.health_observations(${base},amount,unit) values(${values('water','usual')},1.234,'mL')`],
 ['wrong quantity unit',`insert into public.health_observations(${base},amount,unit) values(${values('water','usual')},10,'g')`],
 ['unknown quantity cannot be zero',`insert into public.health_observations(${base},amount,unit) values(${values('water','unknown')},0,'mL')`],
 ['refused food has no positive amount',`insert into public.health_observations(${base},amount,unit) values(${values('appetite','refused')},10,'g')`],
 ['null amount cannot keep unit',`insert into public.health_observations(${base},unit) values(${values('water','usual')},'mL')`],
 ['NaN quantity rejected',`insert into public.health_observations(${base},amount,unit) values(${values('water','usual')},'NaN','mL')`],
 ['unrelated food type',`insert into public.health_observations(${base},food_type) values(${values('water','usual')},'罐頭')`],
 ['note size bounded',`insert into public.health_observations(${base},note) values(${values('energy','usual')},repeat('x',2001))`],
 ['origin date mismatch',`insert into public.health_observations(${base}) values('${P}','${A}','${A}','energy','usual','2026-01-01T23:00:00Z','2026-01-01',480)`],
 ['invalid offset',`insert into public.health_observations(${base}) values('${P}','${A}','${A}','energy','usual','2026-01-01T00:00:00Z','2026-01-01',900)`],
 ['foreign owner pet blocked',`insert into public.health_observations(${base}) values(${values('energy','usual',PB,A)})`],
 ['spoofed recorder blocked',`insert into public.health_observations(${base}) values('${P}','${A}','${B}','energy','usual','2026-01-01T00:00:00Z','2026-01-01',480)`],
 ['spoofed owner blocked by RLS',`insert into public.health_observations(${base}) values(${values('energy','usual',PB,B)})`]
];
for(const [name,sql] of bad)check(name,await rejects(sql));
const row=await one("select * from public.health_observations where kind='energy' limit 1");
await db.exec(`update public.health_observations set note='updated',revision=999 where id='${row.id}' and revision=1`);
check('server owns revision increment',(await one(`select revision from public.health_observations where id='${row.id}'`)).revision===2);
check('stale revision cannot overwrite',(await db.query(`update public.health_observations set note='stale' where id='${row.id}' and revision=1 returning id`)).rows.length===0);
check('immutable pet identity',await rejects(`update public.health_observations set pet_id='${P2}' where id='${row.id}'`));
check('immutable recorded time',await rejects(`update public.health_observations set created_at=now() where id='${row.id}'`));
await db.exec(`select set_config('request.jwt.claim.sub','${B}',false);`);
check('other account reads zero',(await one('select count(*)::int n from public.health_observations')).n===0);
check('other account cannot update',(await db.query(`update public.health_observations set note='attack' where id='${row.id}' returning id`)).rows.length===0);
check('other account cannot delete',(await db.query(`delete from public.health_observations where id='${row.id}' returning id`)).rows.length===0);
await db.exec(`reset role;`);
const saved=JSON.stringify((await db.query('select * from public.health_observations order by id')).rows);
await db.exec(patch);
check('repeat patch preserves every new record/version',saved===JSON.stringify((await db.query('select * from public.health_observations order by id')).rows));
check('repeat patch preserves existing rows',before===JSON.stringify((await db.query('select * from public.health_records order by id')).rows));
await db.close();console.log('PASS: isolated SQL constraints, rerun preservation, CAS and two-role owner isolation');
