// v33 (PD-21-03/04): safe pet/account-data deletion + storage cleanup queue. Isolated PGlite only.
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
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
// Apply everything that adds pet-scoped tables, so the preview must count them.
for(const p of ['v25-features-approval-required','v261-observations-approval-required','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v30-offline-op-ledger-approval-required','v32-pet-groups-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b';
const P1='10000000-0000-0000-0000-000000000001',P2='10000000-0000-0000-0000-000000000002',PB='20000000-0000-0000-0000-000000000001';
const D1='30000000-0000-0000-0000-000000000001',D2='30000000-0000-0000-0000-000000000002';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','大橘','cat','2025-01-01'),('${P2}','${A}','小黑','cat','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');
insert into public.diary_entries(id,pet_id,owner_id,occurred_on,note) values('${D1}','${P1}','${A}','2026-10-01','有照片的日記'),('${D2}','${P2}','${A}','2026-10-01','小黑的日記');
insert into public.media_assets(pet_id,owner_id,diary_id,object_path,mime_type,size_bytes) values
 ('${P1}','${A}','${D1}','${A}/${P1}/a.jpg','image/jpeg',1000),('${P1}','${A}',null,'${A}/${P1}/b.jpg','image/jpeg',2000),
 ('${P2}','${A}','${D2}','${A}/${P2}/c.jpg','image/jpeg',3000),('${PB}','${B}',null,'${B}/${PB}/z.jpg','image/jpeg',500);
insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P1}','${A}','weight','2026-10-01','體重');
update public.pets set avatar_media_id=(select id from public.media_assets where object_path='${A}/${P1}/b.jpg') where id='${P1}';`);
const oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
const patch=read('supabase/patches/v33-safe-deletion-approval-required.sql');await db.exec(patch);await db.exec(patch);
const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const cnt=async(t,w='true')=>(await one(`select count(*)::int c from public.${t} where ${w}`)).c;
const queue=async()=>(await db.query('select object_path from public.storage_cleanup_queue order by 1')).rows.map(r=>r.object_path);

check('re-runnable; other policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename<>'storage_cleanup_queue' order by schemaname,tablename,policyname")).rows)===oldPolicies);
check('queue: RLS on, anon nothing, users cannot insert/update/truncate',(await one("select relrowsecurity r from pg_class where oid='public.storage_cleanup_queue'::regclass")).r
 &&!(await one("select has_table_privilege('anon','public.storage_cleanup_queue','select,insert,update,delete,truncate') p")).p
 &&!(await one("select has_table_privilege('authenticated','public.storage_cleanup_queue','insert,update,truncate') p")).p);
check('trigger function cannot be called by users',!(await one("select has_function_privilege('authenticated','public.pawdays_queue_storage_cleanup()','execute') p")).p);
check('RPCs invoker and closed to anon',(await one("select bool_and(not prosecdef) i from pg_proc where proname in ('pawdays_delete_pet_preview','pawdays_delete_pet','pawdays_delete_my_data_preview','pawdays_delete_my_data')")).i
 &&!(await one("select has_function_privilege('anon','public.pawdays_delete_pet(uuid,text,text)','execute') p")).p);

await as(A);
// Existing orphan bug: deleting a diary cascades its photo row. Now the path is queued.
await db.exec(`delete from public.diary_entries where id='${D1}'`);
check('deleting a diary queues its photo for Storage cleanup',JSON.stringify(await queue())===JSON.stringify([`${A}/${P1}/a.jpg`]));
check('user cannot forge queue entries',await fails(()=>db.exec(`insert into public.storage_cleanup_queue(object_path,owner_id,reason) values('${B}/${PB}/z.jpg','${B}','media_deleted')`)));

const pv=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
check('pet preview counts every pet-scoped table incl. photos',pv.name==='大橘'&&pv.counts.health_records===1&&pv.counts.media_assets===1&&pv.counts.diary_entries===0&&'record_archive' in pv.counts&&'pet_group_members' in pv.counts&&pv.photo_bytes===2000);
check('preview changed nothing',await cnt('pets')===2);
check('wrong name rejected',await fails(()=>db.query(`select public.pawdays_delete_pet('${P1}','大橘 ','${pv.fingerprint}')`)));
await db.exec(`insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P1}','${A}','other','2026-10-02','預覽後新增')`);
check('records added after preview -> must review again',await fails(()=>db.query(`select public.pawdays_delete_pet('${P1}','大橘','${pv.fingerprint}')`))&&await cnt('pets',`id='${P1}'`)===1);
const pv2=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
const del=(await one(`select public.pawdays_delete_pet('${P1}','大橘','${pv2.fingerprint}') j`)).j;
check('pet deleted with all records; its photos queued',del.deleted&&await cnt('pets',`id='${P1}'`)===0&&await cnt('health_records',`pet_id='${P1}'`)===0&&(await queue()).includes(`${A}/${P1}/b.jpg`));
check('other pet untouched',await cnt('pets',`id='${P2}'`)===1&&await cnt('media_assets',`pet_id='${P2}'`)===1);

await as(B);
check('other account cannot preview, delete or see A queue',await fails(()=>db.query(`select public.pawdays_delete_pet_preview('${P2}')`))&&await fails(()=>db.query(`select public.pawdays_delete_pet('${P2}','小黑','x')`))&&(await queue()).length===0);
check('other account deleting A queue rows affects nothing',(await db.exec('delete from public.storage_cleanup_queue'),true));
await as(A);
check('A queue still intact',(await queue()).length===2);
// App processes queue: Storage API delete succeeded -> remove rows.
await db.exec(`delete from public.storage_cleanup_queue where object_path='${A}/${P1}/a.jpg'`);
check('owner can clear processed queue rows',(await queue()).length===1);

// Delete all my data.
const mp=(await one('select public.pawdays_delete_my_data_preview() j')).j;
check('account preview counts pets and photos',mp.pets===1&&mp.photos===1&&mp.confirm_phrase==='刪除全部資料');
check('wrong phrase rejected',await fails(()=>db.query(`select public.pawdays_delete_my_data('刪除','${mp.fingerprint}')`)));
const md=(await one(`select public.pawdays_delete_my_data('刪除全部資料','${mp.fingerprint}') j`)).j;
check('all my pets and records deleted; photos queued',md.deleted&&await cnt('pets')===0&&await cnt('diary_entries')===0&&md.photos_queued===2);
await db.exec('reset role');
check('other account data untouched (incl. its photo)',await cnt('pets',`owner_id='${B}'`)===1&&await cnt('media_assets',`owner_id='${B}'`)===1&&await cnt('storage_cleanup_queue',`owner_id='${B}'`)===0);
// Auth user removal (admin step) must not erase pending cleanup rows.
await db.exec(`delete from auth.users where id='${A}'`);
check('queue rows survive Auth user deletion for admin cleanup',await cnt('storage_cleanup_queue',`owner_id='${A}'`)===2);
console.log('v33 safe deletion PGlite checks passed');
