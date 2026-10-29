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
const patch=read('supabase/patches/v33-safe-deletion-approval-required.sql');await db.exec(patch);
// Upgrade path: the earlier draft let users delete queue rows directly; re-running must remove that.
await db.exec(`create policy storage_cleanup_delete_own on public.storage_cleanup_queue for delete to authenticated using (owner_id = (select auth.uid()));grant delete on public.storage_cleanup_queue to authenticated;`);
await db.exec(patch);
const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const cnt=async(t,w='true')=>(await one(`select count(*)::int c from public.${t} where ${w}`)).c;
const queue=async()=>(await db.query('select object_path from public.storage_cleanup_queue order by 1')).rows.map(r=>r.object_path);

check('re-runnable; other policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename<>'storage_cleanup_queue' order by schemaname,tablename,policyname")).rows)===oldPolicies);
check('queue: only the owner SELECT policy remains; users have no DELETE',JSON.stringify((await db.query("select policyname from pg_policies where tablename='storage_cleanup_queue'")).rows.map(r=>r.policyname))==='["storage_cleanup_select_own"]'&&!(await one("select has_table_privilege('authenticated','public.storage_cleanup_queue','delete') p")).p);
check('cleanup confirm is definer, closed to anon',(await one("select prosecdef d from pg_proc where oid='public.pawdays_storage_cleanup_confirm(text[])'::regprocedure")).d&&!(await one("select has_function_privilege('anon','public.pawdays_storage_cleanup_confirm(text[])','execute') p")).p);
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
// Same row count, different content: the old count-only fingerprint missed these.
let pvx=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
await db.exec(`update public.health_records set note='預覽後改內容' where pet_id='${P1}' and kind='weight'`);
const pvy=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
check('same-count content edit changes the fingerprint and blocks the stale confirmation',JSON.stringify(pvx.counts)===JSON.stringify(pvy.counts)&&pvx.fingerprint!==pvy.fingerprint&&await fails(()=>db.query(`select public.pawdays_delete_pet('${P1}','大橘','${pvx.fingerprint}')`))&&await cnt('pets',`id='${P1}'`)===1);
pvx=pvy;
await db.exec(`reset role;update public.media_assets set object_path='${A}/${P1}/b2.jpg' where object_path='${A}/${P1}/b.jpg';`);await as(A);
const pvz=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
check('photo swapped for one of identical size/count changes the fingerprint',pvz.photo_bytes===pvx.photo_bytes&&pvz.counts.media_assets===pvx.counts.media_assets&&pvz.fingerprint!==pvx.fingerprint&&await fails(()=>db.query(`select public.pawdays_delete_pet('${P1}','大橘','${pvx.fingerprint}')`)));
await db.exec(`reset role;update public.media_assets set object_path='${A}/${P1}/b.jpg' where object_path='${A}/${P1}/b2.jpg';`);await as(A);
await db.exec(`update public.pets set name='大橘' where id='${P1}'`);
const pv2=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
const del=(await one(`select public.pawdays_delete_pet('${P1}','大橘','${pv2.fingerprint}') j`)).j;
check('pet deleted with all records; its photos queued',del.deleted&&await cnt('pets',`id='${P1}'`)===0&&await cnt('health_records',`pet_id='${P1}'`)===0&&(await queue()).includes(`${A}/${P1}/b.jpg`));
check('other pet untouched',await cnt('pets',`id='${P2}'`)===1&&await cnt('media_assets',`pet_id='${P2}'`)===1);

await as(B);
check('other account cannot preview, delete or see A queue',await fails(()=>db.query(`select public.pawdays_delete_pet_preview('${P2}')`))&&await fails(()=>db.query(`select public.pawdays_delete_pet('${P2}','小黑','x')`))&&(await queue()).length===0);
check('other account deleting A queue rows affects nothing',await fails(()=>db.exec('delete from public.storage_cleanup_queue')));
check('other account cannot confirm A paths away',(await one(`select public.pawdays_storage_cleanup_confirm(array['${A}/${P1}/a.jpg']) j`)).j.ignored.length===1);
await as(A);
check('A queue still intact',(await queue()).length===2);
check('owner cannot shortcut the queue with a direct DELETE',await fails(()=>db.exec(`delete from public.storage_cleanup_queue where object_path='${A}/${P1}/a.jpg'`))&&(await queue()).length===2);
// b.jpg still exists in Storage (the App's Storage delete failed or was skipped): must stay queued.
await db.exec(`reset role;insert into storage.objects(bucket_id,name,owner) values('pawdays-private','${A}/${P1}/b.jpg','${A}');`);await as(A);
const cf=(await one(`select public.pawdays_storage_cleanup_confirm(array['${A}/${P1}/a.jpg','${A}/${P1}/b.jpg','${B}/${PB}/z.jpg']) j`)).j;
check('confirm removes only paths whose file is really gone; existing file stays queued with a check count',JSON.stringify(cf.removed)===JSON.stringify([`${A}/${P1}/a.jpg`])&&JSON.stringify(cf.still_present)===JSON.stringify([`${A}/${P1}/b.jpg`])&&cf.ignored.length===1&&(await queue()).length===1&&(await one(`select checks from public.storage_cleanup_queue where object_path='${A}/${P1}/b.jpg'`)).checks===1);
check('confirm rejects empty or oversized path lists',await fails(()=>db.query("select public.pawdays_storage_cleanup_confirm('{}'::text[])"))&&await fails(()=>db.query("select public.pawdays_storage_cleanup_confirm(array_fill('x'::text,array[101]))")));
await db.exec(`reset role;delete from storage.objects where name='${A}/${P1}/b.jpg';`);await as(A);

// Delete all my data.
await db.query(`select public.pawdays_apply_op('90000000-0000-0000-0000-000000000001','diary_entries','insert',$1::jsonb)`,[JSON.stringify({id:'30000000-0000-0000-0000-0000000000aa',pet_id:P2,occurred_on:'2026-10-02',mood:'calm',note:'離線佇列送來的'})]);
check('ledger purge refused while the account still has pets',await fails(()=>db.query('select pawdays_private.purge_account_ledgers()'))&&await cnt('client_operations')===1);
let mp=(await one('select public.pawdays_delete_my_data_preview() j')).j;
await db.exec(`update public.diary_entries set note='帳號預覽後改內容' where id='${D2}'`);
check('account-wide preview is content-based too (same counts, edited note -> stale)',await fails(()=>db.query(`select public.pawdays_delete_my_data('刪除全部資料','${mp.fingerprint}')`))&&await cnt('pets')===1);
mp=(await one('select public.pawdays_delete_my_data_preview() j')).j;
check('account preview counts pets and photos',mp.pets===1&&mp.photos===1&&mp.confirm_phrase==='刪除全部資料');
check('wrong phrase rejected',await fails(()=>db.query(`select public.pawdays_delete_my_data('刪除','${mp.fingerprint}')`)));
const md=(await one(`select public.pawdays_delete_my_data('刪除全部資料','${mp.fingerprint}') j`)).j;
check('offline ledger copies of deleted records are purged with the data',await cnt('client_operations')===0);
check('all my pets and records deleted; photos queued',md.deleted&&await cnt('pets')===0&&await cnt('diary_entries')===0&&md.photos_queued===2);
await db.exec('reset role');
check('other account data untouched (incl. its photo)',await cnt('pets',`owner_id='${B}'`)===1&&await cnt('media_assets',`owner_id='${B}'`)===1&&await cnt('storage_cleanup_queue',`owner_id='${B}'`)===0);
// Auth user removal (admin step) must not erase pending cleanup rows.
await db.exec(`delete from auth.users where id='${A}'`);
check('queue rows survive Auth user deletion for admin cleanup',await cnt('storage_cleanup_queue',`owner_id='${A}'`)===2);
console.log('v33 safe deletion PGlite checks passed');
