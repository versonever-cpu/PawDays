// Isolated family-sharing database: every repo migration, in dependency order, on in-memory Postgres (PGlite).
// Fake accounts only; nothing here can reach a real Supabase project.
import {readFileSync} from 'node:fs';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('../..',import.meta.url),read=f=>readFileSync(new URL(f,root),'utf8');
// Same order as the CC-12 PG16 kit (workboard row 3009), then the approved R45 patch.
export const ORDER=['fix-private-photo-policies-approval-required','pet-profile-details','v25-features-approval-required','v27-care-routines-approval-required','v30-offline-op-ledger-approval-required','v32-pet-groups-approval-required','v33-safe-deletion-approval-required','v34-media-diary-index-approval-required','v35-pet-documents-approval-required','v36-dose-actual-time-approval-required','v40-backup-snapshot-approval-required','v41-document-expiry-approval-required','v42-pet-profile-keys-approval-required','v261-observations-approval-required','v261-observations-fk-index','care-brushing-fixed-anchor','frequency-and-care-reversal','h25-observation-withdrawal-approval-required','routine-atomic-transactions','v28-family-sharing-approval-required','v29-record-archive-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required','v39-web-push-approval-required','v43-family-sharing-approved-20261128','v44-push-housekeeping-approved-20261128','v45-subscription-entitlements-approved-20261128','r45-memorial-records-PREPARED-ONLY'];
export const GUARDS=['v47b-pet-members-guard-v2-approval-required','v49-pet-invites-one-use-approval-required'];
// Decision 2026-12-22 (workboard 6325, item 3 B): a hand-over is logged once.
export const TRANSFER='v50-member-transfer-event-approval-required';
// Unlike the minimal stubs, this reproduces Supabase's default privileges: new public tables are fully granted to
// the app roles, so only RLS, explicit revokes and triggers protect them.
const STUB=`create role anon nologin;create role authenticated nologin;create role service_role nologin bypassrls;
create schema auth;create schema storage;create schema extensions;
grant usage on schema auth,storage,public,extensions to anon,authenticated,service_role;
alter default privileges in schema public grant all on tables to anon,authenticated,service_role;
alter default privileges in schema public grant execute on functions to anon,authenticated,service_role;
alter default privileges in schema public grant usage on sequences to anon,authenticated,service_role;
create table auth.users(id uuid primary key,email text,email_confirmed_at timestamptz,created_at timestamptz default now(),raw_user_meta_data jsonb default '{}');
create table auth.identities(id uuid primary key default gen_random_uuid(),user_id uuid references auth.users(id) on delete cascade,provider text,provider_id text,email text,identity_data jsonb,created_at timestamptz default now(),updated_at timestamptz default now(),last_sign_in_at timestamptz);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
create function auth.role() returns text language sql stable as $$select current_setting('request.jwt.claim.role',true)$$;
create function auth.jwt() returns jsonb language sql stable as $$select coalesce(nullif(current_setting('request.jwt.claims',true),''),'{}')::jsonb$$;
grant execute on all functions in schema auth to anon,authenticated,service_role;
create table storage.buckets(id text primary key,name text,public boolean default false,file_size_limit bigint,allowed_mime_types text[],created_at timestamptz default now());
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid,created_at timestamptz default now());
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;
grant select,insert,update,delete on storage.objects to authenticated;`;
export const patchSQL=p=>read(`supabase/patches/${p}.sql`);
export async function createDb({guards=true,transfer=guards}={}){
 const db=new PGlite({parsers:{1082:v=>v}});await db.exec(STUB);
 await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
 for(const p of ORDER)try{await db.exec(patchSQL(p).replace(/create extension if not exists pgcrypto[^;]*;/ig,''))}catch(e){throw Error(p+': '+e.message)}
 if(guards)for(const p of GUARDS)await db.exec(patchSQL(p));
 if(transfer)await db.exec(patchSQL(TRANSFER));
 return db}
// One request = one transaction as the signed-in app role, the way PostgREST runs it.
export const asUser=(db,uid,fn)=>db.transaction(async tx=>{
 await tx.exec('set local role '+(uid?'authenticated':'anon'));
 await tx.query("select set_config('request.jwt.claim.sub',$1,true),set_config('request.jwt.claim.role',$2,true)",[uid||'',uid?'authenticated':'anon']);
 return fn(tx)});
