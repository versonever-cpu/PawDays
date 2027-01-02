// PD-103 測試共用：隔離 PGlite，照正式順序套用到 v45，再加上 PD-103（可選故意改壞的版本）。只給測試用。
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
export const root=new URL('../..',import.meta.url),db=new PGlite(),read=f=>readFileSync(new URL(f,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin bypassrls;
create schema auth;create table auth.users(id uuid primary key,email text,created_at timestamptz default now(),email_confirmed_at timestamptz);
create table auth.identities(id uuid primary key default gen_random_uuid(),user_id uuid references auth.users(id) on delete cascade,provider text not null,provider_id text not null,created_at timestamptz default now(),unique(provider,provider_id));
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid,created_at timestamptz default now());
alter table storage.objects enable row level security;grant usage on schema storage to authenticated;grant select,insert,update,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;
grant usage on schema public to anon,authenticated,service_role;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['fix-private-photo-policies-approval-required','v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required','v39-web-push-approval-required','v35-pet-documents-approval-required','v42-pet-profile-keys-approval-required','v43-family-sharing-approved-20261128','v44-push-housekeeping-approved-20261128','v45-subscription-entitlements-approved-20261128'])await db.exec(read(`supabase/patches/${p}.sql`));

export let patch=read('supabase/patches/pd103-temporary-sitter-approval-required.sql');
const MUTATIONS={
 'days-15':[/days > 14/,'days > 15'],'no-expiry':[/x\.starts_at <= t and x\.ends_at > t order/,'x.starts_at <= t order'],
 'end-inclusive':[/r\.ends_at > t then g/,'r.ends_at >= t then g'],'no-start':[/x\.starts_at <= t and x\.ends_at > t order/,'x.ends_at > t order'],
 'no-revoke':[/and x\.sitter_id = me and x\.revoked_at is null\n     and x\.accepted_at/,'and x.sitter_id = me\n     and x.accepted_at'],
 'any-pet':[/where x\.pet_id = target_pet and x\.sitter_id = me and x\.revoked_at is null\n/,'where x.sitter_id = me and x.revoked_at is null\n'],
 'editable-audit':[/create trigger pet_sitter_events_guard[\s\S]*?;/,'select 1;'],
 'no-role':[/op, me, 'temporary_sitter', task/,"op, me, 'owner', task"],
 'client-writes':[/grant select on public\.pet_sitter_events to authenticated;/,'grant select,insert,update,delete on public.pet_sitter_events to authenticated;drop policy if exists x on public.pet_sitter_events;create policy x on public.pet_sitter_events for all to authenticated using(true) with check(true);'],
 'leak-chip':[/'contact_phone', em->>'contact_phone'\)/,"'contact_phone', em->>'contact_phone','chip',em->>'chip')"],
 'reusable-code':[/g\.accepted_at is not null or g\.revoked_at/,'g.revoked_at'],
};
if(process.env.PD103_MUTATE){const m=MUTATIONS[process.env.PD103_MUTATE];assert(m&&m[0].test(patch),'mutation must apply');patch=patch.replace(m[0],m[1])}
export const id=(n,k='0')=>`${k}0000000-0000-4000-8000-${String(n).padStart(12,'0')}`;
// 只有測試能替換伺服器時鐘；t 為 null 時回到真實時間
export const clock=async t=>{await db.exec(`create or replace function pawdays_private.sitter_now() returns timestamptz language sql volatile set search_path='' as $$select ${t?`'${t}'::timestamptz`:'pg_catalog.clock_timestamp()'}$$`)};
