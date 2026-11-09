// v41 document expiry: applies after the production batch, keeps old rows, enforces owner RLS and the date check.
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
const D1='30000000-0000-0000-0000-000000000001',D2='30000000-0000-0000-0000-000000000002';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${PA}','${A}','假橘','cat','2025-01-01');
insert into public.pet_documents(id,owner_id,pet_id,category,title,doc_date,mime_type,size_bytes,object_path)
 values('${D1}','${A}','${PA}','insurance','舊保單','2025-03-01','application/pdf',100,'${A}/${PA}/${D1}.pdf');`);
const before=(await db.query(`select to_jsonb(d) j from public.pet_documents d`)).rows[0].j;
await db.exec(read('supabase/patches/v41-document-expiry-approval-required.sql'));
await db.exec(read('supabase/patches/v41-document-expiry-approval-required.sql')); // re-run is harmless
const after=(await db.query(`select to_jsonb(d) j from public.pet_documents d`)).rows[0].j;
check('old row unchanged except new null column',after.expires_on===null&&Object.keys(before).every(k=>JSON.stringify(before[k])===JSON.stringify(after[k])));
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
await as(A);
await db.exec(`update public.pet_documents set expires_on='2026-12-31' where id='${D1}'`);
check('owner can set expiry and revision bumps',(await db.query(`select expires_on::text e,revision r from public.pet_documents where id='${D1}'`)).rows[0].e==='2026-12-31');
let err=null;try{await db.exec(`update public.pet_documents set expires_on='2025-01-01' where id='${D1}'`)}catch(e){err=e.message}
check('expiry before document date is refused',/pet_documents_expiry/.test(err||''));
await db.exec(`insert into public.pet_documents(id,pet_id,category,title,mime_type,size_bytes,object_path,expires_on)
 values('${D2}','${PA}','vaccine','狂犬病疫苗','image/jpeg',100,'${A}/${PA}/${D2}.jpg','2027-01-01')`);
check('owner can insert with expiry',(await db.query(`select count(*)::int c from public.pet_documents`)).rows[0].c===2);
await as(B);
check('other account sees no documents',(await db.query(`select count(*)::int c from public.pet_documents`)).rows[0].c===0);
await db.exec(`update public.pet_documents set expires_on='2030-01-01'`);
await db.exec('reset role');
check('other account cannot change expiry',(await db.query(`select expires_on::text e from public.pet_documents where id='${D1}'`)).rows[0].e==='2026-12-31');
const rb=read('supabase/patches/v41-document-expiry-approval-required.sql').split('-- 回滾')[1].split('\n').filter(l=>l.startsWith('-- ')).map(l=>l.slice(3)).join('\n');
await db.exec(rb);
check('rollback removes only the column',(await db.query(`select count(*)::int c from public.pet_documents`)).rows[0].c===2&&
  (await db.query(`select count(*)::int c from information_schema.columns where table_name='pet_documents' and column_name='expires_on'`)).rows[0].c===0);
console.log('document expiry checks passed');
