// v46 DRAFT (family plan: seats, shared pool, revoke on exit, cooldowns, expiry grace + freeze, rollback). Isolated PGlite only; never production.
// Base = production order through v45 (v43/v44/v45 applied). Billing switch is turned ON inside the test only.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=f=>readFileSync(new URL(f,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin bypassrls;
create schema auth;create table auth.users(id uuid primary key,email text,created_at timestamptz default now(),email_confirmed_at timestamptz);
create table auth.identities(id uuid primary key default gen_random_uuid(),user_id uuid references auth.users(id) on delete cascade,provider text not null,provider_id text not null,created_at timestamptz default now(),unique(provider,provider_id));
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated,service_role;grant execute on function auth.uid() to anon,authenticated,service_role;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid,created_at timestamptz default now());
alter table storage.objects enable row level security;grant usage on schema storage to authenticated;grant select,insert,update,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;
grant usage on schema public to anon,authenticated,service_role;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['fix-private-photo-policies-approval-required','v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required','v39-web-push-approval-required','v35-pet-documents-approval-required','v43-family-sharing-approved-20261128','v44-push-housekeeping-approved-20261128'])await db.exec(read(`supabase/patches/${p}.sql`));
const V45=read('supabase/patches/v45-subscription-entitlements-approved-20261128.sql'),V46=read('supabase/drafts/v46-family-plan-DRAFT.sql'),RB=read('supabase/drafts/v46-family-plan-rollback-DRAFT.sql');
const as=async(u,sql)=>{await db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
const svc=async sql=>{await db.exec(`reset role;set role service_role;`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
await db.exec(`grant select,insert,update,delete on all tables in schema public to service_role;`);
const u=i=>`00000000-0000-0000-0005-${String(i).padStart(12,'0')}`,p=i=>`20000000-0000-0000-0000-${String(i).padStart(12,'0')}`;
await db.exec(`insert into auth.users(id,email,email_confirmed_at) select ('00000000-0000-0000-0005-'||lpad(g::text,12,'0'))::uuid,'user'||g||'@example.test',now() from generate_series(0,9) g`);
const A=u(0),B=u(1),C=u(2),D=u(3),E=u(4),F=u(5),G=u(6);
const q=async sql=>(await db.query(sql)).rows;
const code=async(who)=>(await as(who,`select public.pawdays_family_invite_create()->>'code' c`))[0].c;
const fresh=async()=>{await as(A,`select public.pawdays_family_invite_revoke()`);return code(A)};
const sha=c=>`encode(pg_catalog.sha256(convert_to('${c}','UTF8')),'hex')`;
const diary=(who,pet,owner,note,at='now()')=>as(who,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by,created_at) values('${owner}','${pet}',current_date,'${note}','${who}',${at})`);
const seen=async(who,pet)=>(await as(who,`select count(*)::int n from public.pets where id='${pet}'`))[0].n;

// 0. v45 as in production, then v46 twice (idempotent); switch still OFF
await db.exec(V45);for(let i=0;i<2;i++)await db.exec(V46);
assert.equal((await q(`select to_regclass('public.families') t`))[0].t,'families');

// 1. only a paying family manager can create a family; one family per manager; no direct writes from the app
await assert.rejects(as(B,`select public.pawdays_family_create('x')`),/family plan required/);
await svc(`insert into public.subscriptions(user_id,plan,period,status,current_period_end,source,tier) values('${A}','subscriber','monthly','active',now()+interval '20 days','web','family')`);
const fid=(await as(A,`select public.pawdays_family_create('假家庭') id`))[0].id;
await assert.rejects(as(A,`select public.pawdays_family_create('again')`),/already in a family/);
await assert.rejects(as(A,`insert into public.families(manager_id) values('${B}')`),'app cannot write families');
await assert.rejects(as(A,`select * from public.family_invites`),'invite hashes not readable');
await assert.rejects(as(A,`update public.family_members set role='manager' where member_id='${A}'`),'app cannot write members');

// 2. switch ON (the future billing change); invites: 7 days, single use, revocable, seat-capped (5 incl. manager)
await db.exec(`create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select true $$`);
const i1=await code(A),i2=await code(A),i3=await code(A),i4=await code(A);
await assert.rejects(as(A,`select public.pawdays_family_invite_create()`),/seats full/);
assert.equal((await q(`select count(*)::int n from public.family_invites where expires_at between now()+interval '6 days 23 hours' and now()+interval '7 days 1 hour'`))[0].n,4,'invite valid 7 days');
await as(B,`select public.pawdays_family_join('${i1}')`);
await assert.rejects(as(C,`select public.pawdays_family_join('${i1}')`),/invalid invite/,'single use');
await as(C,`select public.pawdays_family_join('${i2}')`);
assert.equal((await as(A,`select public.pawdays_family_invite_revoke() n`))[0].n,2,'revoke pending');
await assert.rejects(as(D,`select public.pawdays_family_join('${i3}')`),/invalid invite/,'revoked');
const i5=await code(A);await svc(`update public.family_invites set expires_at=now()-interval '1 day' where code_hash=${sha(i5)}`);
await assert.rejects(as(E,`select public.pawdays_family_join('${i5}')`),/invalid invite/,'expired after 7 days');
await as(D,`select public.pawdays_family_join('${await code(A)}')`);
await as(E,`select public.pawdays_family_join('${await code(A)}')`);
await assert.rejects(as(F,`select public.pawdays_family_join('${await (async()=>{try{return await code(A)}catch{return 'X'.repeat(24)}})()}')`),/invalid invite|seats full/,'family full at 5');
assert.equal((await q(`select count(*)::int n from public.family_members where family_id='${fid}'`))[0].n,5);
await assert.rejects(as(B,`select public.pawdays_family_join('${i4}')`),/invalid invite|already in a family/,'one family per account');

// 3. family-shared pets do not use the member's own pet quota; members keep their own plan for own pets
for(const i of [1,2,3])await as(A,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(i)}','${A}','假毛孩${i}','dog','2025-01-01',now()-interval '${10-i} days')`);
await as(A,`select public.pawdays_family_share_pet('${p(1)}',true)`);
assert.equal(await seen(B,p(1)),1,'member sees the family pet');
for(const i of [11,12])await as(B,`insert into public.pets(id,owner_id,name,species,joined_on) values('${p(i)}','${B}','B的毛孩${i}','cat','2025-01-01')`);
assert.equal(Number((await q(`select public.pawdays_pet_count('${B}') n`))[0].n),2,'shared pet not counted for B');
await assert.rejects(as(B,`insert into public.pets(owner_id,name,species,joined_on) values('${B}','第三隻','cat','2025-01-01')`),/pet quota/,'B own quota still 2');
await diary(B,p(1),A,'家人記的');
await as(A,`select public.pawdays_family_share_pet('${p(1)}',true)`);   // idempotent
await assert.rejects(as(B,`select public.pawdays_family_share_pet('${p(1)}',false)`),/not your pet/,'only the pet owner un-shares');

// 4. shared storage pool: attachment counted once, in the pool not the owner's personal quota; full pool blocks only new uploads
await db.exec(`create or replace function public.pawdays_family_pool_bytes() returns bigint language sql immutable set search_path='' as $$ select 8000000::bigint $$`);
const media=n=>as(A,`insert into public.media_assets(owner_id,pet_id,object_path,mime_type,size_bytes) values('${A}','${p(1)}','${A}/${p(1)}/m${n}.jpg','image/jpeg',5000000)`);
await media(1);
await assert.rejects(media(2),/pool full/,'second 5 MB exceeds the 8 MB test pool');
assert.equal(Number((await q(`select public.pawdays_family_pool_used_bytes('${fid}') n`))[0].n),5000000,'counted once');
assert.equal(Number((await q(`select public.pawdays_storage_used_bytes('${A}') n`))[0].n),0,'not in owner personal quota');
assert.equal((await as(A,`select count(*)::int n from public.media_assets`))[0].n,1,'existing data still readable');
await db.exec(`create or replace function public.pawdays_family_pool_bytes() returns bigint language sql immutable set search_path='' as $$ select 10737418240::bigint $$`);

// 5. member-owned pet placed in the family; exit revokes only family-derived access
await as(B,`select public.pawdays_family_share_pet('${p(11)}',true)`);
assert.equal(await seen(C,p(11)),1);
await svc(`insert into public.pet_members(pet_id,owner_id,member_id,display_name,can_diary) values('${p(2)}','${A}','${B}','',true)`);   // explicit share (not via family)
await as(B,`select public.pawdays_family_leave()`);
assert.equal(await seen(B,p(1)),0,'family-derived access gone immediately');
assert.equal(await seen(B,p(2)),1,'explicit share untouched');
assert.equal(await seen(C,p(11)),0,"leaver's own pet leaves the family");
assert.equal((await q(`select count(*)::int n from public.family_pets where pet_id='${p(11)}'`))[0].n,0);
assert.equal((await q(`select count(*)::int n from public.family_members where member_id='${B}'`))[0].n,0);
await assert.rejects(as(A,`select public.pawdays_family_leave()`),/manager cannot leave/);

// 6. cooldowns: member max 2 joins / 30 days (= 1 switch); exit is never blocked
await as(B,`select public.pawdays_family_join('${await fresh()}')`);
await as(B,`select public.pawdays_family_leave()`);
await assert.rejects(as(B,`select public.pawdays_family_join('${await fresh()}')`),/switch cooldown/,'third join within 30 days');
await assert.rejects(as(D,`select public.pawdays_family_remove('${C}')`),/not a family manager/);
await assert.rejects(as(A,`select public.pawdays_family_remove('${A}')`),/cannot remove manager/);
await as(A,`select public.pawdays_family_remove('${C}')`);
assert.equal(await seen(C,p(1)),0,'removal revokes immediately');
// manager seat refill: after day 30 only 2 joins per 30 days (first 30 days: fill freely)
await svc(`update public.families set created_at=now()-interval '40 days' where id='${fid}'`);
await assert.rejects(as(F,`select public.pawdays_family_join('${await fresh()}')`),/seat refill cooldown/);
await svc(`update public.family_events set created_at=now()-interval '31 days' where kind='join'`);
await as(F,`select public.pawdays_family_join('${await fresh()}')`);
assert.equal(await seen(F,p(1)),1,'new member gets the family pets');

// 7. privacy
assert.equal((await as(D,`select count(*)::int n from public.family_members`))[0].n,1,'member sees only own row');
assert.equal((await as(A,`select count(*)::int n from public.family_members`))[0].n,4,'manager sees the family');
const mine=(await as(D,`select public.pawdays_my_family() r`))[0].r;
assert.equal(mine.role,'member');assert.equal(mine.members,undefined,'no member list for members');
assert.equal((await as(A,`select public.pawdays_my_family() r`))[0].r.members.length,3);
assert.equal((await as(G,`select public.pawdays_my_family() r`))[0].r.in_family,false);
await assert.rejects(db.exec(`reset role;set role anon;select public.pawdays_family_create('x')`),'anon cannot call family functions');
await db.exec('reset role');

// 8. expiry: 24h grace keeps everything; after grace the family is inactive: read-only frozen view, no invites/joins, exit still works; personal subscribers stay subscribers
await svc(`insert into public.subscriptions(user_id,plan,period,status,current_period_end,source) values('${D}','subscriber','monthly','active',now()+interval '20 days','web')`);
await svc(`update public.subscriptions set status='past_due',current_period_end=now()-interval '1 hour' where user_id='${A}'`);
await diary(E,p(1),A,'寬限內還能記');
await svc(`update public.subscriptions set current_period_end=now()-interval '2 days' where user_id='${A}'`);
await assert.rejects(diary(E,p(1),A,'失效後不能新增'),'frozen after grace');
await as(A,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,created_at) values('${A}','${p(1)}',current_date,'失效後主人記的',now()+interval '1 second')`);
const before=(await as(E,`select count(*)::int n from public.diary_entries where pet_id='${p(1)}'`))[0].n;
assert.equal((await as(A,`select count(*)::int n from public.diary_entries where pet_id='${p(1)}'`))[0].n,before+1,'frozen view hides data after the lapse');
assert.ok(before>=2,'members can still read (and export) history up to the lapse');
await assert.rejects(as(A,`select public.pawdays_family_invite_create()`),/family not active/);
assert.equal((await q(`select public.pawdays_effective_plan('${D}') p`))[0].p,'subscriber','personal subscriber keeps own plan');
assert.equal((await q(`select archived_at is not null a from public.pets where id='${p(3)}'`))[0].a,true,'manager own pets follow the free plan');
await as(E,`select public.pawdays_family_leave()`);
assert.equal(await seen(E,p(1)),0,'exit still works while inactive');
// resubscribe: everything resumes
await svc(`update public.subscriptions set status='active',current_period_end=now()+interval '20 days' where user_id='${A}'`);
await diary(D,p(1),A,'續訂後恢復');
assert.equal((await q(`select archived_at is null a from public.pets where id='${p(3)}'`))[0].a,true,'archived pet restored');
assert.equal((await q(`select share_frozen_at is null a from public.pets where id='${p(1)}'`))[0].a,true);

// 9. rollback restores v43/v45 behaviour; v46 can be re-applied afterwards
await db.exec(RB);await db.exec(V45);
assert.equal((await q(`select to_regclass('public.families') t`))[0].t,null);
assert.equal((await q(`select count(*)::int n from information_schema.columns where table_name='pet_members' and column_name='via_family_id'`))[0].n,0);
assert.equal((await q(`select count(*)::int n from information_schema.columns where table_name='subscriptions' and column_name='tier'`))[0].n,0);
assert.equal(Number((await q(`select public.pawdays_pet_count('${B}') n`))[0].n),3,'v43 counting back (2 own + 1 explicit share)');
assert.equal((await as(A,`select public.pawdays_my_entitlements()->>'plan' p`))[0].p,'subscriber');
await db.exec(V46);await db.exec(V46);
console.log('v46 family plan DRAFT PGlite ok (one family per account, 5 seats incl manager, 7-day single-use revocable invites, shared pets not in member quota, pool counted once, revoke on exit, cooldowns, grace + frozen read-only, resubscribe resumes, privacy, rollback round trip)');
