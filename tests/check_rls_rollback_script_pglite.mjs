// Dry-runs supabase/checks/rls-two-account-rollback.sql on PGlite so the script itself is known to
// (1) run end to end, (2) report zero failures on correct policies, (3) catch a deliberately broken policy,
// and (4) leave nothing behind. The real check is meant for production Supabase with owner approval.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url);
const read=p=>readFileSync(new URL(p,root),'utf8');
const script=read('supabase/checks/rls-two-account-rollback.sql');
async function boot(){
 const db=new PGlite();
 await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key, aud text, role text, email text);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;grant usage on schema storage to anon,authenticated;grant select,insert,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
 await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
 for(const p of ['v25-features-approval-required','v261-observations-approval-required','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
 return db;
}
const run=async db=>{try{await db.exec(script);return null}catch(e){const m=/RLS_REPORT (.*)$/s.exec(e.message);if(!m)throw e;return JSON.parse(m[1])}};
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};

let db=await boot();
const before=(await db.query('select (select count(*) from auth.users)::int u,(select count(*) from public.pets)::int p')).rows[0];
const r=await run(db);
check('script ends with RLS_REPORT',r!==null);
check('A sees exactly its own row in every table',Object.values(r.a_visible).every(n=>n===1)&&Object.keys(r.a_visible).length===12);
check('no cross-account access on correct policies',r.failures.length===0);
const after=(await db.query('select (select count(*) from auth.users)::int u,(select count(*) from public.pets)::int p')).rows[0];
check('nothing persists after the run',JSON.stringify(before)===JSON.stringify(after));

// Mutation: a leaky policy must be reported.
db=await boot();
await db.exec(`create policy leaky on public.walk_sessions for select to authenticated using (true);`);
const leak=await run(db);
check('a leaky SELECT policy is detected',leak.failures.some(f=>f.startsWith('walk_sessions')));
db=await boot();
await db.exec(`create policy leaky_del on public.fund_transactions for delete to authenticated using (true);`);
const leak2=await run(db);
check('a leaky DELETE policy (exploitable by an unqualified delete) is detected',leak2.failures.some(f=>f.startsWith('fund_transactions')&&f.includes('無條件刪除')));
console.log('RLS rollback script PGlite dry-run passed');
