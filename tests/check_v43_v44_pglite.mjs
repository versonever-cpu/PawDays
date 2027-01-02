// v43/v44 (family-sharing audit log + 5-member cap + pet quota incl. shared pets, push housekeeping). Isolated PGlite only; never production.
// Base = production order through v38 (v28 sharing, v29 archive, v37 photos, v38 indexes).
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=f=>readFileSync(new URL(f,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;
grant usage on schema public to anon,authenticated,service_role;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',C='00000000-0000-0000-0000-00000000000c';
const PA='10000000-0000-0000-0000-000000000001',PB='10000000-0000-0000-0000-000000000002';
await db.exec(`insert into auth.users values('${A}'),('${B}'),('${C}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${PA}','${A}','假狗','dog','2025-01-01'),('${PB}','${B}','假貓','cat','2025-01-01');
insert into public.pet_members(pet_id,owner_id,member_id,display_name) values('${PA}','${A}','${C}','家人');`);
const patch=read('supabase/patches/v39-web-push-approval-required.sql');await db.exec(patch);
const P=PA;
for(let i=0;i<2;i++){await db.exec(read('supabase/patches/v43-family-sharing-approved-20261128.sql'));await db.exec(read('supabase/patches/v44-push-housekeeping-approved-20261128.sql'));}
const as=async(u,sql)=>{await db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
// B and C join (as accept_invite would: insert by definer)
await db.exec(`insert into public.pet_members(pet_id,owner_id,member_id) values('${P}','${A}','${B}')`);
await as(A,`update public.pet_members set can_dose=true where member_id='${B}'`);
// B plans a reminder for the shared pet, then leaves
await as(B,`insert into public.push_reminders(pet_id,kind,slot_on,fire_at) values('${P}','daily',current_date,now()+interval '1 hour')`);
assert.equal((await db.query(`select count(*)::int n from public.push_reminders where owner_id='${B}'`)).rows[0].n,1);
await as(B,`delete from public.pet_members where member_id='${B}'`);
assert.equal((await db.query(`select count(*)::int n from public.push_reminders where owner_id='${B}'`)).rows[0].n,0,'leave clears reminders');
await as(A,`delete from public.pet_members where member_id='${C}'`);
const ev=(await db.query(`select kind,member_id,detail from public.pet_member_events order by id`)).rows.map(r=>r.kind+':'+r.member_id.slice(-1)+':'+JSON.stringify(r.detail));
assert.deepEqual(ev,['joined:b:{}','permissions:b:{"can_dose":true}','left:b:{}','removed:c:{}']);
// visibility: owner sees all, B sees own rows only, C sees own, stranger none
assert.equal((await as(A,`select count(*)::int n from public.pet_member_events`))[0].n,4);
assert.equal((await as(B,`select count(*)::int n from public.pet_member_events`))[0].n,3);
assert.equal((await as(C,`select count(*)::int n from public.pet_member_events`))[0].n,1);
// app role cannot write events or call private functions
await assert.rejects(as(A,`insert into public.pet_member_events(pet_id,owner_id,member_id,kind) values('${P}','${A}','${B}','joined')`));
await assert.rejects(as(A,`delete from public.pet_member_events`).then(r=>{throw 0}).catch(e=>{if(e===0)return db.query(`select count(*)::int n from public.pet_member_events`).then(x=>{if(x.rows[0].n!==4)throw 1;throw 2});throw e}));
await assert.rejects(as(A,`select pawdays_private.push_housekeeping()`));
await assert.rejects(as(A,`select pawdays_private.prune_pet_invites()`));
// housekeeping
await db.exec(`insert into public.push_reminders(owner_id,pet_id,kind,slot_on,fire_at,sent_at) values('${A}','${P}','daily',current_date-40,now()-interval '40 days',now()-interval '40 days'),('${A}','${P}','daily',current_date-2,now()-interval '2 days',null),('${A}','${P}','daily',current_date,now()+interval '2 hours',null);
insert into public.push_subscriptions(owner_id,endpoint,p256dh,auth_key,fail_count,created_at) values('${A}','https://x/1',repeat('a',87),repeat('b',22),25,now()-interval '60 days'),('${A}','https://x/2',repeat('a',87),repeat('b',22),25,now());`);
const hk=(await db.query(`select pawdays_private.push_housekeeping() r`)).rows[0].r;
assert.deepEqual(hk,{sent:1,missed:1,devices:1});
await db.exec(`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at,created_at) values('${P}','${A}',repeat('a',64),now()-interval '40 days',now()-interval '45 days'),('${P}','${A}',repeat('b',64),now()+interval '1 day',now())`);
assert.equal((await db.query(`select pawdays_private.prune_pet_invites() n`)).rows[0].n,1);
// pet deletion cascades without logging
await db.exec(`insert into public.pet_members(pet_id,owner_id,member_id) values('${P}','${A}','${B}');delete from public.pets where id='${P}'`);
assert.equal((await db.query(`select count(*)::int n from public.pet_member_events`)).rows[0].n,0);

// ---- owner decisions 11/28: 5 family members per pet; shared pets count toward the member's own quota (2) ----
const {createHash}=await import('node:crypto');const hash=c=>createHash('sha256').update(c).digest('hex');
const u=i=>`00000000-0000-0000-0002-${String(i).padStart(12,'0')}`;
const Q='10000000-0000-0000-0000-0000000000a1',Q2='10000000-0000-0000-0000-0000000000a2';
await db.exec(`insert into auth.users select ('00000000-0000-0000-0002-'||lpad(g::text,12,'0'))::uuid from generate_series(0,9) g`);
await as(u(0),`insert into public.pets(id,owner_id,name,species,joined_on) values('${Q}','${u(0)}','上限狗','dog','2025-01-01')`);
const invite=async(pet,owner,code)=>db.exec(`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${pet}','${owner}','${hash(code)}',now()+interval '1 day')`);
const join=(who,code)=>as(who,`select public.pawdays_accept_invite('${code}','家人')`);
for(let i=1;i<=5;i++){const c=`Cap${i}`.padEnd(24,'q');await invite(Q,u(0),c);await join(u(i),c)}
await invite(Q,u(0),'Cap6'.padEnd(24,'q'));
await assert.rejects(join(u(6),'Cap6'.padEnd(24,'q')),/member limit/,'6th family member rejected');
// u(1) already has 1 shared pet: may own 1 more, then can't own a 3rd nor join another
await as(u(1),`insert into public.pets(id,owner_id,name,species,joined_on) values('${Q2}','${u(1)}','自己的貓','cat','2025-01-01')`);
await assert.rejects(as(u(1),`insert into public.pets(owner_id,name,species,joined_on) values('${u(1)}','第三隻','cat','2025-01-01')`),/pet quota/,'own+shared quota blocks new pet');
const Q3='10000000-0000-0000-0000-0000000000a3';
await as(u(7),`insert into public.pets(id,owner_id,name,species,joined_on) values('${Q3}','${u(7)}','別家狗','dog','2025-01-01')`);
await invite(Q3,u(7),'Quota1'.padEnd(24,'q'));
await assert.rejects(join(u(1),'Quota1'.padEnd(24,'q')),/pet quota/,'member at quota cannot join another pet');
// someone with room can still join; owner with 2 own pets can't join
await join(u(8),'Quota1'.padEnd(24,'q'));
assert.equal((await db.query(`select public.pawdays_pet_count('${u(8)}') n`)).rows[0].n,1);
await assert.rejects(as(u(1),`select public.pawdays_pet_count('${u(1)}')`),'app role cannot call pet_count');
// rollbacks
await db.exec(read('supabase/checks/v44-push-housekeeping-rollback.sql'));await db.exec(read('supabase/checks/v43-family-sharing-rollback.sql'));
assert.match((await db.query(`select prosrc from pg_proc where proname='pawdays_accept_invite'`)).rows[0].prosrc,/>= 15/,'rollback restores v28 invite');
assert.equal((await db.query(`select to_regproc('public.pawdays_pet_quota') t`)).rows[0].t,null);
assert.equal((await db.query(`select to_regclass('public.pet_member_events') t`)).rows[0].t,null);
console.log('v43/v44 PGlite ok (audit log, 5-member cap, pet quota incl. shared, push housekeeping, rollback)');
