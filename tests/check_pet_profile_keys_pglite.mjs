// v42: lets the five newer profile_details keys save in the cloud; the original four-key rules stay; rollback works.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const read=p=>readFileSync(new URL(p,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required','v261-observations-fk-index','pet-profile-details',
  'v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal',
  'v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required',
  'v33-safe-deletion-approval-required','v35-pet-documents-approval-required','v40-backup-snapshot-approval-required','v39-web-push-approval-required'])
  await db.exec(read(`supabase/patches/${p}.sql`));
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',PA='10000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on,profile_details) values('${PA}','${A}','假橘','cat','2025-01-01','{"color":"#aabbcc","memo":"假資料"}');`);
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const tryUpdate=async(json)=>{try{await db.exec(`update public.pets set profile_details='${json}'::jsonb where id='${PA}'`);return null}catch(e){return e.message}};
await as(A);
check('before v42: supplies key is refused (the cloud bug)',/check/i.test(await tryUpdate('{"supplies":[]}')||''));
check('before v42: emergency key is refused (the cloud bug)',/check/i.test(await tryUpdate('{"emergency":{"vet":"假診所"}}')||''));
await db.exec('reset role');
const before=(await db.query(`select to_jsonb(p) j from public.pets p`)).rows[0].j;
await db.exec(read('supabase/patches/v42-pet-profile-keys-approval-required.sql'));
await db.exec(read('supabase/patches/v42-pet-profile-keys-approval-required.sql')); // re-run is harmless
const after=(await db.query(`select to_jsonb(p) j from public.pets p`)).rows[0].j;
check('existing row unchanged',JSON.stringify(before)===JSON.stringify(after));
check('exactly one profile_details check remains',(await db.query(`select count(*)::int c from pg_constraint where conrelid='public.pets'::regclass and pg_get_constraintdef(oid) ilike '%profile_details%'`)).rows[0].c===1);
await as(A);
const full=JSON.stringify({color:'#aabbcc',memo:'假資料',emergency:{vet:'假診所'},currency:'USD',age_estimate:{months:24,precision:'year',as_of:'2026-01-01'},memorial_words:[],supplies:[{id:'sup-1',name:'假飼料',kind:'food',opened_on:'2026-11-01',days:30,history:[]}],care_profile:{baseline:{body:'標準'},health:{conditions:['關節']},note:'假資料',as_of:'2026-11-09'}});
check('all nine app keys save',await tryUpdate(full)===null);
for(const [name,json] of [['unknown key',{x:1}],['bad color',{color:'red'}],['bad currency',{currency:'JPY'}],['supplies not array',{supplies:{}}],['care_profile not object',{care_profile:[]}],
  ['21 supplies',{supplies:Array.from({length:21},()=>({}))}],['memo too long',{memo:'a'.repeat(2001)}],['oversized',{memo:'a',emergency:{x:'b'.repeat(70000)}}]])
  check('still refused: '+name,!!(await tryUpdate(JSON.stringify(json))));
await as(B);
check('other account cannot read or change the pet',(await db.query(`select count(*)::int c from public.pets`)).rows[0].c===0);
await db.exec('reset role');
await db.exec(`update public.pets set profile_details='{"color":"#aabbcc"}' where id='${PA}'`);
await db.exec(read('supabase/checks/v42-pet-profile-keys-rollback.sql'));
let err=null;try{await db.exec(`update public.pets set profile_details='{"supplies":[]}' where id='${PA}'`)}catch(e){err=e.message}
check('rollback restores the original four-key rule',/check/i.test(err||''));
console.log('PASS v42 pet profile keys');
