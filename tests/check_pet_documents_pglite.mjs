// v35 (PD-17): pet documents table, private documents bucket policies, cleanup queue hook. Isolated PGlite only.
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
grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
grant execute on function storage.foldername(text) to authenticated;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','fix-private-photo-policies-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b';
const P1='10000000-0000-0000-0000-000000000001',P2='10000000-0000-0000-0000-000000000002',PB='20000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','大橘','cat','2025-01-01'),('${P2}','${A}','小黑','cat','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');`);
const oldPolicies=JSON.stringify((await db.query("select * from pg_policies where policyname not like 'pawdays_doc_%' order by schemaname,tablename,policyname")).rows);
const photoBucket=JSON.stringify((await db.query("select * from storage.buckets where id='pawdays-private'")).rows);
const patch=read('supabase/patches/v35-pet-documents-approval-required.sql');await db.exec(patch);await db.exec(patch);
const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const cnt=async(t,w='true')=>(await one(`select count(*)::int c from ${t} where ${w}`)).c;

check('re-runnable; other policies and the photo bucket unchanged',JSON.stringify((await db.query("select * from pg_policies where policyname not like 'pawdays_doc_%' and tablename<>'pet_documents' order by schemaname,tablename,policyname")).rows)===oldPolicies&&JSON.stringify((await db.query("select * from storage.buckets where id='pawdays-private'")).rows)===photoBucket);
const bk=await one("select * from storage.buckets where id='pawdays-documents'");
check('documents bucket is private, 10 MB, PDF+images only',bk.public===false&&Number(bk.file_size_limit)===10485760&&JSON.stringify(bk.allowed_mime_types)===JSON.stringify(['application/pdf','image/jpeg','image/png','image/webp']));
check('table: RLS on, anon nothing, authenticated no truncate/references/trigger',(await one("select relrowsecurity r from pg_class where oid='public.pet_documents'::regclass")).r
 &&!(await one("select has_table_privilege('anon','public.pet_documents','select,insert,update,delete,truncate') p")).p
 &&!(await one("select has_table_privilege('authenticated','public.pet_documents','truncate,references,trigger') p")).p);
check('trigger functions not callable by users',!(await one("select has_function_privilege('authenticated','public.pawdays_queue_document_cleanup()','execute') p")).p&&!(await one("select has_function_privilege('authenticated','public.pawdays_pet_documents_guard()','execute') p")).p);

const D1='30000000-0000-0000-0000-000000000001';
const ins=(id,pet,owner,extra={})=>{const r={id,pet_id:pet,owner_id:owner,category:'vaccine',title:'狂犬病疫苗',mime_type:'application/pdf',size_bytes:1000,object_path:`${owner}/${pet}/${id}.pdf`,...extra};
 const cols=Object.keys(r);return db.query(`insert into public.pet_documents(${cols.join(',')}) select ${cols.join(',')} from jsonb_populate_record(null::public.pet_documents,$1)`,[JSON.stringify(r)])};
await as(A);
await ins(D1,P1,A);
check('owner can add a document for own pet',await cnt('public.pet_documents')===1);
check('cannot attach a document to another account\'s pet',await fails(()=>ins('30000000-0000-0000-0000-000000000002',PB,A,{object_path:`${A}/${PB}/30000000-0000-0000-0000-000000000002.pdf`})));
check('cannot write a row owned by someone else',await fails(()=>ins('30000000-0000-0000-0000-000000000003',PB,B)));
check('path must be <owner>/<pet>/<id>.<ext of mime>',await fails(()=>ins('30000000-0000-0000-0000-000000000004',P1,A,{object_path:`${A}/${P2}/30000000-0000-0000-0000-000000000004.pdf`}))&&await fails(()=>ins('30000000-0000-0000-0000-000000000005',P1,A,{mime_type:'image/png'})));
check('limits: 10 MB, allowed types, title 1-60, note 500, category list',await fails(()=>ins('30000000-0000-0000-0000-000000000006',P1,A,{size_bytes:10485761}))&&await fails(()=>ins('30000000-0000-0000-0000-000000000007',P1,A,{mime_type:'text/html',object_path:`${A}/${P1}/30000000-0000-0000-0000-000000000007.html`}))
 &&await fails(()=>ins('30000000-0000-0000-0000-000000000008',P1,A,{title:' '}))&&await fails(()=>ins('30000000-0000-0000-0000-000000000009',P1,A,{note:'x'.repeat(501)}))&&await fails(()=>ins('30000000-0000-0000-0000-00000000000a',P1,A,{category:'secret'})));
await db.query(`update public.pet_documents set title='狂犬病疫苗 2026',category='checkup',note='下次 2027' where id='${D1}'`);
const r1=await one(`select * from public.pet_documents where id='${D1}'`);
check('name/category/note editable; revision bumps',r1.title==='狂犬病疫苗 2026'&&r1.category==='checkup'&&r1.revision===2);
for(const [col,val] of [['pet_id',P2],['object_path',`${A}/${P1}/other.pdf`],['size_bytes',5],['mime_type','image/png'],['owner_id',B]])
 check(`file identity column ${col} cannot change`,await fails(()=>db.query(`update public.pet_documents set ${col}=$1 where id='${D1}'`,[val])));
// Storage policies on the documents bucket.
await db.query(`insert into storage.objects(bucket_id,name,owner) values('pawdays-documents','${A}/${P1}/${D1}.pdf','${A}')`);
check('owner can upload into own pet folder of the documents bucket',await cnt('storage.objects',"bucket_id='pawdays-documents'")===1);
check('cannot upload into another pet/account folder',await fails(()=>db.query(`insert into storage.objects(bucket_id,name,owner) values('pawdays-documents','${B}/${PB}/x.pdf','${A}')`))&&await fails(()=>db.query(`insert into storage.objects(bucket_id,name,owner) values('pawdays-documents','${A}/${PB}/x.pdf','${A}')`)));
await as(B);
check('other account sees no document rows or files',await cnt('public.pet_documents')===0&&await cnt('storage.objects',"bucket_id='pawdays-documents'")===0);
await db.exec(`update public.pet_documents set title='偷改' where id='${D1}';delete from public.pet_documents where id='${D1}';delete from storage.objects where bucket_id='pawdays-documents';`);
await as(A);
check('other account cannot change or delete A documents/files',(await one(`select title from public.pet_documents where id='${D1}'`)).title==='狂犬病疫苗 2026'&&await cnt('storage.objects',"bucket_id='pawdays-documents'")===1);
// With v33 installed, deletions queue the file for verified cleanup (bucket-aware).
await db.exec('reset role');
for(const p of ['v261-observations-approval-required','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v33-safe-deletion-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
await as(A);
const pv=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
check('v33 pet deletion preview counts documents',pv.counts.pet_documents===1);
await db.exec(`update public.pet_documents set note='預覽後改' where id='${D1}'`);
check('editing a document after preview invalidates the deletion confirmation',await fails(()=>db.query(`select public.pawdays_delete_pet('${P1}','大橘','${pv.fingerprint}')`)));
const pv2=(await one(`select public.pawdays_delete_pet_preview('${P1}') j`)).j;
await db.query(`select public.pawdays_delete_pet('${P1}','大橘','${pv2.fingerprint}')`);
const q=await one(`select * from public.storage_cleanup_queue where object_path='${A}/${P1}/${D1}.pdf'`);
check('pet deletion cascades the document row and queues its file in the documents bucket',await cnt('public.pet_documents')===0&&q&&q.bucket_id==='pawdays-documents'&&q.reason==='document_deleted');
let cf=(await one(`select public.pawdays_storage_cleanup_confirm(array['${A}/${P1}/${D1}.pdf']) j`)).j;
check('queue entry stays while the file still exists in the documents bucket',cf.still_present.length===1&&await cnt('public.storage_cleanup_queue')===1);
await db.exec('reset role');await db.exec(`delete from storage.objects where bucket_id='pawdays-documents'`);await as(A);
cf=(await one(`select public.pawdays_storage_cleanup_confirm(array['${A}/${P1}/${D1}.pdf']) j`)).j;
check('after the file is really gone the queue entry is removed',cf.removed.length===1&&await cnt('public.storage_cleanup_queue')===0);
console.log('v35 pet documents PGlite checks passed');
