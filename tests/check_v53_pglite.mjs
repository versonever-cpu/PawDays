// v53 draft (one free family member with no time limit, replaces the v45 14-day trial). Isolated PGlite only; never production.
// Base = production order through v45; v46 family-plan draft is added later to prove both orders work.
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
const V45=read('supabase/patches/v45-subscription-entitlements-approved-20261128.sql');
const as=async(u,sql)=>{await db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
const svc=async sql=>{await db.exec(`reset role;set role service_role;`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
await db.exec(`grant select,insert,update,delete on all tables in schema public to service_role;`);
const u=i=>`00000000-0000-0000-0005-${String(i).padStart(12,'0')}`,p=i=>`20000000-0000-0000-0000-${String(i).padStart(12,'0')}`;
const V53=read('supabase/drafts/v53-free-one-family-DRAFT.sql'),RB53=read('supabase/drafts/v53-free-one-family-rollback-DRAFT.sql');
const V46=read('supabase/drafts/v46-family-plan-DRAFT.sql'),RB46=read('supabase/drafts/v46-family-plan-rollback-DRAFT.sql');
const {createHash}=await import('node:crypto');const sha=x=>createHash('sha256').update(x).digest('hex');
await db.exec(`insert into auth.users(id,email,email_confirmed_at) select ('00000000-0000-0000-0005-'||lpad(g::text,12,'0'))::uuid,'user'||g||'@example.test',now() from generate_series(0,9) g`);
const [A,B,C,D,E,F,G,H]=[0,1,2,3,4,5,6,7].map(u);let seq=0;
const one=async(sql)=>(await db.query(sql)).rows[0];
const pet=(o,i,arch=false)=>db.exec(`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(i)}','${o}','假毛孩${i}','dog','2025-01-01',now()-interval '${40-i} days')`);
const join=async(who,o,i)=>{const code=('Code'+(++seq)).padEnd(24,'z');
  await db.exec(`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${p(i)}','${o}','${sha(code)}',now()+interval '1 day')`);
  await as(who,`select public.pawdays_accept_invite('${code}','家人')`);
  await db.exec(`update public.pet_members set can_diary=true where member_id='${who}'`)};
const write=(who,o,i,note)=>as(who,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note${who===o?'':',recorded_by'}) values('${o}','${p(i)}',current_date,'${note}'${who===o?'':`,'${who}'`})`);
const sees=async(who,i)=>(await as(who,`select note from public.diary_entries where pet_id='${p(i)}' order by created_at,note`)).map(r=>r.note);
const upload=(who,o,i)=>as(who,`insert into storage.objects(bucket_id,name,owner) values('pawdays-private','${who}/${p(i)}/${++seq}.jpg','${who}')`);
const sub=async(o,active)=>{const s=active?'active':'expired',e=`now()+interval '${active?'20 days':'-1 day'}'`;
  if((await one(`select count(*)::int n from public.subscriptions where user_id='${o}'`)).n)return svc(`update public.subscriptions set status='${s}',current_period_end=${e} where user_id='${o}'`);
  return svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${o}','subscriber','monthly','${s}',true,${e},'web')`)};
const pick=async(o,m)=>(await as(o,`select public.pawdays_set_free_member(${m?`'${m}'`:'null'}) r`))[0].r;
const mine=async o=>(await as(o,`select public.pawdays_my_free_member() r`))[0].r;
const billing=on=>db.exec(`create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select ${on} $$`);

// 1. switch OFF: applying (twice) changes nobody
await db.exec(V45);for(let i=0;i<2;i++)await db.exec(V53);
await pet(A,1);await pet(A,2);
for(const m of [B,C,D])await join(m,A,1);
for(const m of [B,C,D])await write(m,A,1,'開關關閉');
assert.equal((await mine(A)).applies,false);
assert.equal((await pick(A,C)).reason,'subscriber','picker is a no-op while the switch is off');
await db.exec(`delete from public.diary_entries;delete from public.pet_members`);

// 2. switch ON, free owner: 1 member, no time limit, any of the owner's pets
await billing(true);
await pet(E,3);await pet(E,4);
await join(F,E,3);await join(F,E,4);
await assert.rejects(join(G,E,3),/member limit/,'second person refused on the same pet');
await assert.rejects(join(G,E,4),/member limit/,'limit is per account, not per pet');
await db.exec(`update public.pet_members set created_at=now()-interval '400 days' where member_id='${F}'`);
await write(F,E,3,'第400天');await upload(F,E,3);
assert.deepEqual(await sees(F,3),['第400天'],'still shared after 400 days');
await as(E,`delete from public.pet_members where member_id='${F}'`);
await assert.rejects(write(F,E,3,'被移除後'),'removed member loses access');
await join(G,E,3);await write(G,E,3,'換人後');
// archived pet cannot be joined by a newcomer
await db.exec(`update public.pets set archived_at=now(),archived_reason='downgrade' where id='${p(4)}'`);
await assert.rejects(join(G,E,4),/pet archived/);

// 3. downgrade: earliest member stays, others read-only from the freeze; nothing deleted
await sub(A,true);
for(const m of [B,C,D])await join(m,A,1);await join(C,A,2);
await db.exec(`update public.pet_members set created_at=now()-interval '9 days' where member_id='${C}' and pet_id='${p(1)}';update public.pet_members set created_at=now()-interval '5 days' where member_id='${B}'`);
await write(A,A,1,'a 降級前');const members=(await one(`select count(*)::int n from public.pet_members where owner_id='${A}'`)).n;
await sub(A,false);
assert.equal((await mine(A)).active_member,C,'earliest joined is kept by default');
await write(C,A,1,'b C降級後');await upload(C,A,1);
for(const m of [B,D]){
  await assert.rejects(write(m,A,1,'不該成功'),'frozen member cannot add');
  await assert.rejects(upload(m,A,1),'frozen member cannot upload');
  assert.deepEqual(await sees(m,1),['a 降級前'],'frozen member keeps old data only');
  assert.equal((await as(m,`update public.diary_entries set note='改' where pet_id='${p(1)}' returning id`)).length,0);
  assert.equal((await as(m,`delete from public.diary_entries where pet_id='${p(1)}' returning id`)).length,0);
}
assert.equal((await one(`select count(*)::int n from public.pet_members where owner_id='${A}'`)).n,members,'no member removed');
await assert.rejects(join(H,A,2),/member limit/,'no newcomer while members remain');
await assert.rejects(join(B,A,2),/member limit/,'frozen member cannot get in through another pet');

// 4. owner picks someone else: first pick free, then 30 days
await assert.rejects(pick(A,H),/not your member/);await assert.rejects(pick(A,null),/not your member/);
await assert.rejects(as(B,`select public.pawdays_set_free_member('${B}')`),/not your member/,'a member cannot promote themself');
assert.equal((await pick(A,C)).reason,'same');
assert.equal((await pick(A,B)).changed,true);
await write(B,A,1,'c B被選');
await assert.rejects(write(C,A,1,'不該成功'),'previous member is frozen');
assert.deepEqual(await sees(C,1),['a 降級前','b C降級後'],'swapped-out member still sees what they wrote before the swap');
await assert.rejects(pick(A,D),/cooldown/);
await db.exec(`update pawdays_private.free_family_choice set picked_at=now()-interval '31 days'`);
assert.equal((await pick(A,D)).changed,true);
// chosen member leaves → earliest remaining takes over, and the owner may pick again at once
await as(A,`delete from public.pet_members where member_id='${D}'`);
assert.equal((await mine(A)).active_member,C);
assert.equal((await pick(A,B)).changed,true);

// 5. resubscribe restores everyone and clears the choice; next downgrade starts from the default again
await sub(A,true);
for(const m of [B,C])await write(m,A,1,'d 續訂後');
assert.equal((await one(`select (select count(*) from pawdays_private.free_family_choice where owner_id='${A}')+(select count(*) from pawdays_private.free_family_freezes where owner_id='${A}') n`)).n,0);
await sub(A,false);assert.equal((await mine(A)).active_member,C);
// expiry noticed by nobody yet (no sweep): writes already refused
await sub(A,true);
await db.exec(`alter table public.subscriptions disable trigger user;update public.subscriptions set current_period_end=now()-interval '1 hour' where user_id='${A}';alter table public.subscriptions enable trigger user;`);
await assert.rejects(write(B,A,1,'排程前'),'fails closed before the sweep');await write(C,A,1,'e 排程前');

// 6. internals are closed to the app roles
for(const q of [`select * from pawdays_private.free_family_choice`,`select pawdays_private.free_family_member('${A}')`,`select public.pawdays_family_quota_for('${A}')`])
  await assert.rejects(as(B,q),/permission denied/);
await db.exec(`set role anon`);
for(const q of [`select public.pawdays_my_free_member()`,`select public.pawdays_set_free_member('${B}')`,`select public.pawdays_accept_invite('x','y')`])await assert.rejects(db.query(q),/permission denied/);
await db.exec(`reset role`);
// account deletion is not blocked by the new tables
await db.exec(`insert into auth.users(id,email) values('${u(20)}','gone@example.test')`);
await db.exec(`insert into pawdays_private.free_family_choice values('${u(20)}','${B}');insert into pawdays_private.free_family_freezes values('${u(20)}','${B}');delete from auth.users where id='${u(20)}'`);

// 7. v46 after v53, then v53 again: active family members do not use the free place; a lapsed family keeps one person
await db.exec(V46);await db.exec(V53);
await billing(true);
assert.equal((await mine(A)).active_member,C,'v53 rules survive v46 + re-run');
await assert.rejects(write(B,A,1,'v46後'));await write(C,A,1,'f v46後');
await assert.rejects(db.exec(RB53),/roll back v46 before v53/);await db.exec('rollback');
const fam='30000000-0000-0000-0000-000000000001';
await pet(H,9);
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source,tier) values('${H}','subscriber','monthly','active',true,now()+interval '9 days','web','family')`);
await db.exec(`insert into public.families(id,manager_id,name) values('${fam}','${H}','假家庭')`);
await db.exec(`insert into public.pet_members(pet_id,owner_id,member_id,via_family_id,can_diary) values('${p(3)}','${E}','${F}','${fam}',true);insert into public.family_pets(family_id,pet_id,shared_by) values('${fam}','${p(3)}','${E}')`);
assert.equal((await one(`select public.pawdays_family_active('${fam}') a`)).a,true);
assert.equal((await mine(E)).member_count,1,'family member not counted while the family is active');
await write(F,E,3,'家庭有效');await write(G,E,3,'家庭有效');
await svc(`update public.subscriptions set status='expired',current_period_end=now()-interval '2 days' where user_id='${H}'`);
assert.equal((await mine(E)).member_count,2);
await write(G,E,3,'家庭失效後');await assert.rejects(write(F,E,3,'家庭失效後'),'lapsed family member is frozen');

// 8. rollback: v46 → v53 rollback gives back v45 behaviour, records untouched, and v53 can be applied again
const notes=(await one(`select count(*)::int n from public.diary_entries`)).n;
await db.exec(RB46);await db.exec(RB53);await db.exec(V45);await billing(true);
assert.equal((await one(`select to_regclass('pawdays_private.free_family_choice') t`)).t,null);
assert.equal((await one(`select public.pawdays_family_trial_days() d`)).d,14);
assert.equal((await one(`select count(*)::int n from public.diary_entries`)).n,notes);
await db.exec(V53);assert.equal((await mine(A)).active_member,C);
await db.close();
console.log('PASS v53 free one family member (draft): no time limit, account-wide 1, downgrade default + owner pick + 30-day cooldown, resubscribe, fail-closed, v46 both states, rollback');
