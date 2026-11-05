// PD-23-01: every SQL draft that is not yet in production carries a rollback, and that rollback really
// returns the database to the state before the draft. Isolated PGlite only; never production.
// Stack the drafts in order, then roll them back newest-first; after each rollback the catalog
// (tables, columns, constraints, indexes, policies, functions, triggers, grants, schemas) must equal the
// snapshot taken right before that draft, and the existing fake rows must be unchanged.
// Also checks each draft is re-runnable and wrapped in begin/commit.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=p=>readFileSync(new URL(p,root),'utf8');
const check=(n,ok,detail='')=>{assert.ok(ok,n+(detail?'\n'+detail:''));console.log('ok   '+n)};
await db.exec(`create role anon nologin;create role authenticated nologin;create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
// Already in production (per list_migrations on 2026-11-04): applied as the base, v29 last so its rollback is checked too.
const APPLIED=['v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal'];
for(const p of APPLIED)await db.exec(read(`supabase/patches/${p}.sql`));
// fake rows that must survive every apply + rollback
const A='00000000-0000-0000-0000-00000000000a',P='10000000-0000-0000-0000-000000000001',M='20000000-0000-0000-0000-000000000001',D='30000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}');insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','回退測試','cat','2025-01-01');
insert into public.diary_entries(id,pet_id,owner_id,occurred_on,note) values('${D}','${P}','${A}','2026-10-01','保留這篇');
insert into public.media_assets(pet_id,owner_id,diary_id,object_path,mime_type,size_bytes) values('${P}','${A}','${D}','${A}/${P}/a.jpg','image/jpeg',10);
insert into public.medications(id,pet_id,owner_id,name,reminder_time) values('${M}','${P}','${A}','保健品','08:00');
insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status) values('${P}','${A}','${M}','2026-11-01','08:00','taken');
insert into public.fund_transactions(pet_id,owner_id,kind,amount_minor,note,occurred_on) values('${P}','${A}','expense',12345,'看診','2026-10-02');`);
// compare only the columns that existed before any draft (a draft may add new nullable columns)
const BASE_COLS={};for(const t of ['pets','diary_entries','media_assets','medications','medication_logs','fund_transactions'])BASE_COLS[t]=(await db.query(`select column_name from information_schema.columns where table_schema='public' and table_name=$1 order by ordinal_position`,[t])).rows.map(r=>'"'+r.column_name+'"').join(',');
const rows=async()=>{const out={};for(const [t,cols] of Object.entries(BASE_COLS))out[t]=(await db.query(`select ${cols} from public.${t} order by id`)).rows;return JSON.stringify(out)};
const q=async s=>(await db.query(s)).rows;
const snapshot=async()=>JSON.stringify({
  schemas:await q(`select nspname from pg_namespace where nspname not like 'pg_%' and nspname<>'information_schema' order by 1`),
  columns:await q(`select table_schema,table_name,column_name,data_type,is_nullable,column_default from information_schema.columns where table_schema in ('public','pawdays_private','storage') order by 1,2,3`),
  constraints:await q(`select conrelid::regclass::text t,conname,pg_get_constraintdef(oid) d from pg_constraint where connamespace in (select oid from pg_namespace where nspname in ('public','pawdays_private','storage')) order by 1,2`),
  indexes:await q(`select schemaname,tablename,indexname,indexdef from pg_indexes where schemaname in ('public','pawdays_private','storage') order by 1,2,3`),
  policies:await q(`select schemaname,tablename,policyname,cmd,roles::text,qual,with_check from pg_policies order by 1,2,3`),
  functions:await q(`select n.nspname,p.proname,pg_get_function_identity_arguments(p.oid) a,md5(p.prosrc) src,p.proacl::text acl from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('public','pawdays_private') order by 1,2,3`),
  triggers:await q(`select tgrelid::regclass::text t,tgname from pg_trigger where not tgisinternal order by 1,2`),
  grants:await q(`select table_schema,table_name,grantee,privilege_type from information_schema.role_table_grants where table_schema in ('public','pawdays_private','storage') order by 1,2,3,4`),
  rls:await q(`select relname,relrowsecurity from pg_class where relnamespace='public'::regnamespace and relkind='r' order by 1`)});
const diff=(a,b)=>{const A=JSON.parse(a),B=JSON.parse(b),out=[];for(const k of Object.keys(A)){const x=A[k].map(r=>JSON.stringify(r)),y=new Set(B[k].map(r=>JSON.stringify(r))),xs=new Set(x);for(const r of x)if(!y.has(r))out.push(`${k} only before: ${r}`);for(const r of B[k].map(r=>JSON.stringify(r)))if(!xs.has(r))out.push(`${k} left over: ${r}`)}return out.slice(0,12).join('\n')};
// The rollback is the commented "-- 回滾" block at the end of each draft: "-- begin;" … "-- commit;"
const rollbackOf=name=>{const lines=read(`supabase/patches/${name}.sql`).split('\n');const i=lines.findIndex(l=>/^--\s*回滾/.test(l));if(i<0)return null;
  const out=[];for(const l of lines.slice(i+1)){if(!l.startsWith('--'))break;out.push(l.replace(/^--\s?/,''));if(/^--\s*commit;/.test(l))break}return out.join('\n')};
const DRAFTS=['v29-record-archive-approval-required','v28-family-sharing-approval-required','v30-offline-op-ledger-approval-required','v32-pet-groups-approval-required','v33-safe-deletion-approval-required','v34-media-diary-index-approval-required','v35-pet-documents-approval-required','v36-dose-actual-time-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required','v39-web-push-approval-required','v40-backup-snapshot-approval-required'];
const data0=await rows(),stack=[];
for(const name of DRAFTS){
  const sql=read(`supabase/patches/${name}.sql`),rb=rollbackOf(name);
  check(`${name}: has a rollback block`,!!rb&&/begin;/.test(rb)&&/commit;/.test(rb));
  check(`${name}: runs inside begin/commit`,/^begin;/m.test(sql)&&/^commit;/m.test(sql));
  const before=await snapshot();
  await db.exec(sql);const once=await snapshot();await db.exec(sql);
  check(`${name}: re-running changes nothing`,await snapshot()===once,diff(once,await snapshot()));
  check(`${name}: existing rows untouched`,await rows()===data0);
  stack.push({name,before,rb});
}
while(stack.length){
  const {name,before,rb}=stack.pop();
  await db.exec(rb);
  const after=await snapshot();
  check(`${name}: rollback returns the schema to before the draft`,after===before,diff(before,after));
  check(`${name}: rows still intact after rollback`,await rows()===data0);
}
// Storage buckets are left for the admin to remove after emptying (documented in v35); report, do not delete.
const buckets=(await q(`select id from storage.buckets order by 1`)).map(r=>r.id);
console.log('note storage buckets left for manual removal after emptying: '+(buckets.join(', ')||'none'));
console.log(`SQL draft rollbacks verified in PGlite: ${DRAFTS.length} drafts applied twice and rolled back newest-first`);
