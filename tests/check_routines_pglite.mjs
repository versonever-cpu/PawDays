// PD-07: execute the approval-required care routine SQL ONLY in isolated Postgres/WASM.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const init=readFileSync(new URL('supabase/001_init.sql',root),'utf8').replace(/create extension if not exists pgcrypto;/i,'');
const patch=readFileSync(new URL('supabase/patches/v27-care-routines-approval-required.sql',root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;`);
await db.exec(init);
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',P='10000000-0000-0000-0000-000000000001',PB='20000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','測試狗','dog','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');
insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P}','${A}','weight','2025-01-01','舊資料保留');`);
const one=async sql=>(await db.query(sql)).rows[0];
const before=JSON.stringify((await db.query('select * from public.health_records order by id')).rows);
const oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
await db.exec(patch);await db.exec(patch); // re-runnable
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const rejects=async sql=>{try{await db.exec(sql);return false}catch{return true}};
check('existing records unchanged',JSON.stringify((await db.query('select * from public.health_records order by id')).rows)===before);
check('existing policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename<>'care_routines' order by schemaname,tablename,policyname")).rows)===oldPolicies);
check('RLS enabled',(await one("select relrowsecurity r from pg_class where oid='public.care_routines'::regclass")).r);
check('four owner policies',(await one("select count(*)::int n from pg_policies where tablename='care_routines'")).n===4);
check('anon has no privileges',!(await one("select has_table_privilege('anon','public.care_routines','select') p")).p);
await db.exec(`set role authenticated;select set_config('request.jwt.claim.sub','${A}',false);`);
const ins=(cols,vals)=>`insert into public.care_routines(pet_id,kind,title,repeat_unit,repeat_every,next_due_on${cols}) values('${P}',${vals})`;
await db.exec(ins('',`'heartworm','心絲蟲預防','month',1,'2026-11-01'`));
check('owner insert with default owner_id',(await one('select count(*)::int n from public.care_routines')).n===1);
for(const [name,sql] of [
 ['unknown kind',ins('',`'magic','x','month',1,'2026-11-01'`)],
 ['empty title',ins('',`'bath','  ','week',2,'2026-11-01'`)],
 ['month interval too big',ins('',`'bath','x','month',30,'2026-11-01'`)],
 ['once must be 1',ins('',`'bath','x','once',2,'2026-11-01'`)],
 ['end before next',ins(',end_on',`'bath','x','week',2,'2026-11-01','2026-10-01'`)],
 ['other users pet',`insert into public.care_routines(pet_id,kind,title,repeat_unit,repeat_every,next_due_on) values('${PB}','bath','x','week',2,'2026-11-01')`],
])check('rejects '+name,await rejects(sql));
check('ended routine may keep end before next when paused',!(await rejects(ins(',end_on,paused',`'bath','洗澡','week',2,'2026-11-01','2026-10-01',true`))));
check('identity immutable',await rejects(`update public.care_routines set pet_id='${PB}'`));
await db.exec(`update public.care_routines set last_done_on='2026-10-28',next_due_on='2026-11-25' where kind='heartworm'`);
check('owner update works + updated_at touched',(await one(`select (updated_at>created_at) t from public.care_routines where kind='heartworm'`)).t);
await db.exec(`select set_config('request.jwt.claim.sub','${B}',false);`);
check('other user sees nothing',(await one('select count(*)::int n from public.care_routines')).n===0);
check('other user cannot update',(await db.query(`update public.care_routines set title='hacked' returning id`)).rows.length===0);
check('other user cannot delete',(await db.query(`delete from public.care_routines returning id`)).rows.length===0);
await db.exec('reset role');
check('deleting pet cascades routines',(await (async()=>{await db.exec(`delete from public.pets where id='${P}'`);return (await one('select count(*)::int n from public.care_routines')).n===0})()));
console.log('PASS: care routine SQL isolated checks');await db.close();
