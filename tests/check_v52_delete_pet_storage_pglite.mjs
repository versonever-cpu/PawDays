// v52 draft: photo and document files can be cleaned after a pet is deleted, including files a family member uploaded.
// Reproduces the v33 gaps first, using the production patch order. Isolated PGlite only; never applied to Supabase.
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
const one=async sql=>(await db.query(sql)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const code=async sql=>{try{await db.exec(sql);return null}catch(e){return e.code}};
const O='00000000-0000-0000-0000-00000000000a',M='00000000-0000-0000-0000-00000000000b',X='00000000-0000-0000-0000-00000000000c';
const pid=n=>`10000000-0000-0000-0000-00000000000${n}`,P1=pid(1),P2=pid(2),P3=pid(3),PX='20000000-0000-0000-0000-000000000001',DOC='30000000-0000-0000-0000-000000000001';
await db.exec(`grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
insert into auth.users values('${O}'),('${M}'),('${X}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${O}','假一','cat','2025-01-01'),('${P2}','${O}','假二','cat','2025-01-01'),('${P3}','${O}','假三','cat','2025-01-01'),('${PX}','${X}','假外','dog','2025-01-01');`);
const photo=(uploader,pet,name,owner=O)=>db.exec(`reset role;insert into public.media_assets(pet_id,owner_id,recorded_by,object_path,mime_type,size_bytes) values('${pet}','${owner}','${uploader}','${uploader}/${pet}/${name}','image/jpeg',100);insert into storage.objects(bucket_id,name) values('pawdays-private','${uploader}/${pet}/${name}')`);
const drop=async p=>(await db.query(`delete from storage.objects where name='${p}' returning name`)).rows.length;
const see=async p=>(await one(`select count(*)::int c from storage.objects where name='${p}'`)).c;
const confirm=async p=>(await one(`select public.pawdays_storage_cleanup_confirm(array['${p}']) j`)).j;
const erase=async(pet,name)=>{const f=(await one(`select public.pawdays_delete_pet_preview('${pet}') j`)).j.fingerprint;return (await one(`select public.pawdays_delete_pet('${pet}','${name}','${f}') j`)).j};
await photo(O,P1,'own.jpg');await photo(O,P2,'own.jpg');await photo(M,P2,'fam.jpg');await photo(M,P3,'fam.jpg');await photo(X,PX,'x.jpg',X);

// Reproduce both problems before the patch.
await as(O);await erase(P1,'假一');
const lost=`${O}/${P1}/own.jpg`;
check('before: after the pet is deleted its photo file cannot be removed and stays queued',await drop(lost)===0&&(await confirm(lost)).still_present.length===1);
check('before: deleting a family-uploaded photo is rejected (23514)',await code(`delete from public.media_assets where object_path='${M}/${P3}/fam.jpg'`)==='23514');
let e=null;try{await erase(P2,'假二')}catch(x){e=x.code}
check('before: deleting a pet with a family photo is rejected and keeps everything',e==='23514'&&(await one(`select count(*)::int c from public.media_assets where pet_id='${P2}'`)).c===2);

const patch=read('supabase/patches/v52-delete-pet-storage-approval-required.sql');
await db.exec('reset role;');await db.exec(patch);await db.exec(patch);
check('patch is re-runnable and adds exactly two policies',(await one("select count(*)::int c from pg_policies where policyname like 'pawdays_queued_file_%'")).c===2);
await as(X);check('another account cannot see or remove the queued file',await see(lost)===0&&await drop(lost)===0);
await as(O);check('after: the leftover file from the earlier delete can now be cleaned',await drop(lost)===1&&(await confirm(lost)).removed.length===1);

await db.exec(`reset role;insert into public.pet_documents(id,pet_id,owner_id,category,title,mime_type,size_bytes,object_path) values('${DOC}','${P2}','${O}','other','假文件','application/pdf',10,'${O}/${P2}/${DOC}.pdf');insert into storage.objects(bucket_id,name) values('pawdays-documents','${O}/${P2}/${DOC}.pdf')`);
await as(O);await erase(P2,'假二');
const left=[`${O}/${P2}/own.jpg`,`${M}/${P2}/fam.jpg`,`${O}/${P2}/${DOC}.pdf`];
let n=0;for(const p of left)n+=await drop(p);
let done=0;for(const p of left)done+=(await confirm(p)).removed.length;
check('after: pet with own photo, family photo and document deletes, and all three files are cleaned',n===3&&done===3&&(await one(`select count(*)::int c from public.storage_cleanup_queue`)).c===0);
await db.exec(`delete from public.media_assets where object_path='${M}/${P3}/fam.jpg'`);
check('after: owner can delete one family photo and its file',await drop(`${M}/${P3}/fam.jpg`)===1&&(await confirm(`${M}/${P3}/fam.jpg`)).removed.length===1);
check('files that are not queued stay protected across accounts',await see(`${X}/${PX}/x.jpg`)===0&&await drop(`${X}/${PX}/x.jpg`)===0);
check('users still cannot write the queue themselves',await code(`insert into public.storage_cleanup_queue(object_path,owner_id,reason) values('${X}/${PX}/x.jpg','${O}','media_deleted')`)==='42501');
await db.exec('reset role');
check('anon has no new access',(await one("select bool_and(roles::text='{authenticated}') ok from pg_policies where policyname like 'pawdays_queued_file_%'")).ok);
check('the other account keeps its file and row',(await one(`select count(*)::int c from storage.objects where name='${X}/${PX}/x.jpg'`)).c===1&&(await one(`select count(*)::int c from public.media_assets where owner_id='${X}'`)).c===1);
await db.exec(patch.split('\n').slice(patch.split('\n').findIndex(l=>l.startsWith('-- 回滾'))+1).map(l=>l.replace(/^-- ?/,'')).join('\n'));
check('rollback restores the old rule and removes the policies',(await one("select count(*)::int c from pg_policies where policyname like 'pawdays_queued_file_%'")).c===0);
console.log('v52 delete-pet storage checks passed');
