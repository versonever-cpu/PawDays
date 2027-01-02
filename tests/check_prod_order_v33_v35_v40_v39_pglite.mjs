// Production-order compatibility for the owner-approved 2026-11-09 batch (v33 → v35 → v40 → v39).
// Applies exactly the migrations already in production (same order as list_migrations), then the batch,
// and checks the cross-patch interaction: v39 closes schema pawdays_private to app roles, while v33's
// account-wide delete calls pawdays_private.purge_account_ledgers() as the signed-in user.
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
// Production list_migrations order on 2026-11-09.
const PROD=['v25-features-approval-required','v261-observations-approval-required','v261-observations-fk-index','pet-profile-details',
  'v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal',
  'v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required'];
await db.exec(read('supabase/patches/fix-private-photo-policies-approval-required.sql')); // in production since 2026-10-27
for(const p of PROD)await db.exec(read(`supabase/patches/${p}.sql`));
const BATCH=(process.env.PAWDAYS_BATCH||'v33-safe-deletion,v35-pet-documents,v40-backup-snapshot,v39-web-push').split(',');
for(const p of BATCH)await db.exec(read(`supabase/patches/${p}-approval-required.sql`));
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const one=async sql=>(await db.query(sql)).rows[0];
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b';
const PA='10000000-0000-0000-0000-000000000001',PB='20000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${PA}','${A}','假橘','cat','2025-01-01'),('${PB}','${B}','假黑','dog','2025-01-01');
insert into public.media_assets(pet_id,owner_id,object_path,mime_type,size_bytes) values('${PA}','${A}','${A}/${PA}/a.jpg','image/jpeg',100),('${PB}','${B}','${B}/${PB}/b.jpg','image/jpeg',100);`);

const verify=(await db.query(read('supabase/checks/v39-v40-verify.sql'))).rows;
check('v39/v40 verify rows all ok except pg_cron (absent in PGlite)',verify.filter(r=>!/pg_cron/.test(r.item)).every(r=>r.ok===true));

await as(A);
const snap=(await one(`select public.pawdays_backup_snapshot(null) j`)).j;
check('v40 snapshot runs for a signed-in owner after v39',!!snap);
const pp=(await one(`select public.pawdays_delete_pet_preview('${PA}') j`)).j;
check('v33 pet preview works after v39',pp.name==='假橘');
// Cloud photo deletion as the app does it, with the production Storage rules: row → queue → file → confirm.
await db.exec(`reset role;grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
insert into public.media_assets(pet_id,owner_id,object_path,mime_type,size_bytes) values('${PA}','${A}','${A}/${PA}/own.jpg','image/jpeg',100);
insert into public.media_assets(pet_id,owner_id,recorded_by,object_path,mime_type,size_bytes) values('${PA}','${A}','${B}','${B}/${PA}/family.jpg','image/jpeg',100);
insert into storage.objects(bucket_id,name) values('pawdays-private','${A}/${PA}/own.jpg'),('pawdays-private','${B}/${PB}/b.jpg');`);
await as(A);
const confirmPath=async p=>(await one(`select public.pawdays_storage_cleanup_confirm(array['${p}']) j`)).j,dropFile=async p=>(await db.query(`delete from storage.objects where name='${p}' returning name`)).rows.length;
await db.exec(`delete from public.media_assets where object_path='${A}/${PA}/own.jpg'`);
check('photo row deleted, file still there: confirm refuses to clear the queue',(await confirmPath(`${A}/${PA}/own.jpg`)).still_present.length===1);
check('owner can remove the file after the row is gone, then confirm clears the queue',await dropFile(`${A}/${PA}/own.jpg`)===1&&(await confirmPath(`${A}/${PA}/own.jpg`)).removed.length===1);
check('another account\'s file cannot be removed',await dropFile(`${B}/${PB}/b.jpg`)===0);
// Known v33 gap (why the app refuses these): the queue only accepts paths in the owner's own folder.
let fam=null;try{await db.exec(`delete from public.media_assets where object_path='${B}/${PA}/family.jpg'`)}catch(e){fam=e.code}
check('family-uploaded photo: v33 rejects the whole delete and keeps the row',fam==='23514'&&(await one(`select count(*)::int c from public.media_assets where object_path='${B}/${PA}/family.jpg'`)).c===1);
await db.exec(`reset role;alter table public.media_assets disable trigger pawdays_media_cleanup;delete from public.media_assets where object_path='${B}/${PA}/family.jpg';alter table public.media_assets enable trigger pawdays_media_cleanup;`);await as(A);
let mp=(await one('select public.pawdays_delete_my_data_preview() j')).j;
let err=null;try{await db.query(`select public.pawdays_delete_my_data('刪除全部資料','${mp.fingerprint}')`)}catch(e){err=e.message}
check('v33 account-wide delete works after v39 closed pawdays_private (got: '+(err||'ok')+')',err===null);
await db.exec('reset role');
check('other account untouched',(await one(`select count(*)::int c from public.pets where owner_id='${B}'`)).c===1);
check('anon still cannot use pawdays_private',!(await one(`select has_schema_privilege('anon','pawdays_private','usage') p`)).p);
console.log('production-order batch checks passed');
