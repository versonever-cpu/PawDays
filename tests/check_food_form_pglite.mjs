// Isolated check for the approval-required food_form draft. Does not touch production.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const init=readFileSync(new URL('supabase/001_init.sql',root),'utf8').replace(/create extension if not exists pgcrypto;/i,'');
const observations=readFileSync(new URL('supabase/patches/v261-observations-approval-required.sql',root),'utf8');
const patch=readFileSync(new URL('supabase/patches/food-form-approval-required.sql',root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;`);
await db.exec(init);
await db.exec(observations);
const A='00000000-0000-0000-0000-00000000000a',P='10000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','測試狗','dog','2025-01-01');
insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P}','${A}','weight','2025-01-01','舊資料保留');`);
const beforeHealth=JSON.stringify((await db.query('select * from public.health_records order by id')).rows);
const beforePolicies=JSON.stringify((await db.query('select policyname from pg_policies order by policyname')).rows);
const base=`pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes,food_type`;
await db.exec(`set role authenticated;select set_config('request.jwt.claim.sub','${A}',false);
insert into public.health_observations(${base}) values
('${P}','${A}','${A}','appetite','finished','2026-01-01T02:00:00Z','2026-01-01',480,'乾糧'),
('${P}','${A}','${A}','appetite','finished','2026-01-01T03:00:00Z','2026-01-01',480,'罐頭／濕食'),
('${P}','${A}','${A}','appetite','finished','2026-01-01T04:00:00Z','2026-01-01',480,'皇家幼貓'),
('${P}','${A}','${A}','water','usual','2026-01-01T05:00:00Z','2026-01-01',480,'');`);
await db.exec('reset role;');
const namesBefore=JSON.stringify((await db.query("select food_type from public.health_observations order by occurred_at")).rows);
await db.exec(patch);
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const one=async sql=>(await db.query(sql)).rows[0];
const rejects=async sql=>{try{await db.exec(sql);return false}catch{return true}};
check('legacy dry copied without renaming', (await one("select food_form,food_type from public.health_observations where food_type='乾糧'")).food_form==='dry');
check('legacy wet copied', (await one("select food_form from public.health_observations where food_type='罐頭／濕食'")).food_form==='wet');
check('brand is not guessed', (await one("select food_form,food_type from public.health_observations where food_type='皇家幼貓'")).food_form==='');
check('food names unchanged', namesBefore===JSON.stringify((await db.query("select food_type from public.health_observations order by occurred_at")).rows));
check('water stays unclassified', (await one("select food_form from public.health_observations where kind='water'")).food_form==='');
check('health records unchanged', beforeHealth===JSON.stringify((await db.query('select * from public.health_records order by id')).rows));
check('policies unchanged', beforePolicies===JSON.stringify((await db.query('select policyname from pg_policies order by policyname')).rows));
await db.exec(`set role authenticated;select set_config('request.jwt.claim.sub','${A}',false);`);
check('bad form rejected', await rejects(`update public.health_observations set food_form='damp' where food_type='皇家幼貓'`));
check('water cannot take a food form', await rejects(`update public.health_observations set food_form='dry' where kind='water'`));
await db.exec(`update public.health_observations set food_form='dry' where food_type='皇家幼貓'`);
check('brand can be dry without renaming', (await one("select food_form,food_type from public.health_observations where food_type='皇家幼貓'")).food_form==='dry');
await db.exec('reset role;');
const saved=JSON.stringify((await db.query('select id,food_type,food_form from public.health_observations order by occurred_at')).rows);
await db.exec(patch);
check('rerun keeps classified rows', saved===JSON.stringify((await db.query('select id,food_type,food_form from public.health_observations order by occurred_at')).rows));
await db.close();
console.log('PASS: food_form draft backfills exact category labels and leaves brands alone');
