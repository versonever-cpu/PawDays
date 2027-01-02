// v45 (approved 2026-11-28, switch off) (subscription entitlements, downgrade without freeloading). Isolated PGlite only; never production.
// Base = production order through v44 (v28 sharing, v29 archive, v37 photos, v38 indexes, v39 push, v43, v44).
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
await db.exec(`insert into auth.users(id,email,email_confirmed_at) select ('00000000-0000-0000-0005-'||lpad(g::text,12,'0'))::uuid,'user'||g||'@example.test',now() from generate_series(0,9) g`);
const A=u(0),B=u(1),C=u(2),D=u(3);
// before v45: A has 2 pets (current cap), B is a family member of A's first pet
await as(A,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(1)}','${A}','假狗一','dog','2025-01-01',now()-interval '3 days')`);
await as(A,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(2)}','${A}','假貓二','cat','2025-01-01',now()-interval '2 days')`);
await db.exec(`insert into public.pet_members(pet_id,owner_id,member_id,created_at) values('${p(1)}','${A}','${B}',now()-interval '2 days'),('${p(1)}','${A}','${C}',now()-interval '1 day')`);

// 1. apply twice (idempotent); billing switch OFF → nobody's behaviour changes
for(let i=0;i<2;i++)await db.exec(V45);
assert.equal((await as(A,`select public.pawdays_my_entitlements()->>'plan' p`))[0].p,'subscriber','switch off = current behaviour');
await assert.rejects(as(A,`insert into public.pets(owner_id,name,species,joined_on) values('${A}','第三隻','dog','2025-01-01')`),/pet quota/,'v43 cap of 2 still holds while switch off');
assert.equal((await as(C,`select count(*)::int n from public.pets`))[0].n,1,'members unaffected while switch off');

// 2. users can read only their own subscription and can never write it
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${A}','subscriber','monthly','active',true,now()+interval '20 days','web')`);
assert.equal((await as(A,`select count(*)::int n from public.subscriptions`))[0].n,1);
assert.equal((await as(B,`select count(*)::int n from public.subscriptions`))[0].n,0,'cannot see others');
await assert.rejects(as(B,`insert into public.subscriptions(user_id,plan,status) values('${B}','subscriber','active')`),'user cannot grant self');
await assert.rejects(as(A,`update public.subscriptions set current_period_end=now()+interval '10 years'`),'user cannot extend');
await assert.rejects(as(A,`select pawdays_private.apply_entitlements('${A}')`));
await assert.rejects(as(A,`select public.pawdays_effective_plan('${A}')`),'internal helpers not callable');
// one trial per account
await assert.rejects(svc(`update public.subscriptions set trial_used=false where user_id='${A}'`),/trial already used/);

// 3. turn billing ON (as the future "start charging" change would)
await db.exec(`create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select true $$`);
// subscriber A: quota 10, adds pets 3..5, family up to 5
for(const i of [3,4,5])await as(A,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(i)}','${A}','假毛孩${i}','dog','2025-01-01',now()-interval '${10-i} hours')`);
await db.exec(`update public.pet_members set can_diary=true where member_id='${B}'`);
await as(A,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,created_at) values('${A}','${p(1)}',current_date,'降級前的日記',now()-interval '1 hour')`);
await as(B,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by,created_at) values('${A}','${p(1)}',current_date,'家人降級前記的',  '${B}',now()-interval '1 hour')`);
assert.equal((await as(A,`select (public.pawdays_my_entitlements()->>'pet_quota')::int q`))[0].q,10);

// 4. downgrade: subscription expires → oldest 2 kept, others archived; sharing frozen at downgrade time
await svc(`update public.subscriptions set status='expired',current_period_end=now()-interval '1 day' where user_id='${A}'`);
const pets=async()=>(await db.query(`select id,archived_at is not null a from public.pets where owner_id='${A}' order by created_at`)).rows.map(r=>r.a?'A':'.').join('');
assert.equal(await pets(),'..AAA','oldest two stay active');
assert.equal((await db.query(`select count(*)::int n from public.pets where owner_id='${A}' and share_frozen_at is not null`)).rows[0].n,1,'shared pet frozen');
assert.equal((await as(C,`select count(*)::int n from public.pets`))[0].n,1,'members keep read access');
assert.equal((await as(B,`select count(*)::int n from public.diary_entries`))[0].n,2,'members see data up to downgrade');
// owner keeps recording on active pet; members don't see new rows and cannot write/edit/delete
await as(A,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,created_at) values('${A}','${p(1)}',current_date,'降級後的日記',now()+interval '1 second')`);
assert.equal((await as(A,`select count(*)::int n from public.diary_entries`))[0].n,3,'owner sees all');
assert.equal((await as(B,`select count(*)::int n from public.diary_entries`))[0].n,2,'member frozen view');
await assert.rejects(as(B,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by) values('${A}','${p(1)}',current_date,'家人新記','${B}')`),'member cannot add while frozen');
await as(B,`update public.diary_entries set note='改' where recorded_by='${B}'`);
await as(B,`delete from public.diary_entries where recorded_by='${B}'`);
assert.equal((await db.query(`select note from public.diary_entries where recorded_by='${B}'`)).rows.map(r=>r.note).join(),'家人降級前記的','member edits/deletes are blocked');
await assert.rejects(as(B,`insert into storage.objects(bucket_id,name,owner) values('pawdays-private','${B}/${p(1)}/m.jpg','${B}')`),'member cannot upload while frozen');
// archived pet: readable, exportable, deletable; no new records / edits / uploads / invites
assert.equal((await as(A,`select count(*)::int n from public.pets where id='${p(5)}'`))[0].n,1,'archived readable');
await assert.rejects(as(A,`insert into public.health_records(owner_id,pet_id,occurred_on,kind,note,weight_kg) values('${A}','${p(5)}',current_date,'weight','假體重',4.2)`),'no new record on archived pet');
await assert.rejects(as(A,`update public.pets set name='改名' where id='${p(5)}'`).then(async()=>{const n=(await db.query(`select name from public.pets where id='${p(5)}'`)).rows[0].name;if(n==='改名')throw new Error('edited');throw new Error('noop')}).catch(e=>{if(e.message==='noop')return;throw e}).then(()=>{throw new Error('blocked')}),/blocked/,'archived profile not editable (silently filtered)');
await assert.rejects(as(A,`insert into storage.objects(bucket_id,name,owner) values('pawdays-private','${A}/${p(5)}/x.jpg','${A}')`),'no upload to archived pet');
// active pet still fully usable
await as(A,`insert into storage.objects(bucket_id,name,owner) values('pawdays-private','${A}/${p(1)}/x.jpg','${A}')`);
// delete + re-add does not reset: A has 5 pets ≥ free 2 → blocked
await assert.rejects(as(A,`insert into public.pets(owner_id,name,species,joined_on) values('${A}','新的','dog','2025-01-01')`),/pet quota/);
await as(A,`delete from public.pets where id='${p(5)}'`);
assert.equal((await db.query(`select count(*)::int n from public.pets where id='${p(5)}'`)).rows[0].n,0,'archived pet deletable');
await assert.rejects(as(A,`insert into public.pets(owner_id,name,species,joined_on) values('${A}','又新的','dog','2025-01-01')`),/pet quota/,'still 4 ≥ 2');
// free owner cannot take new family members (sharing frozen)
const {createHash}=await import('node:crypto');const hash=c=>createHash('sha256').update(c).digest('hex');
await db.exec(`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${p(1)}','${A}','${hash('FreeCap'.padEnd(24,'q'))}',now()+interval '1 day')`);
await assert.rejects(as(D,`select public.pawdays_accept_invite('${'FreeCap'.padEnd(24,'q')}','家人')`),/member limit/);
// push: free cannot add device/reminder
await assert.rejects(as(A,`insert into public.push_reminders(pet_id,kind,slot_on,fire_at) values('${p(1)}','daily',current_date,now()+interval '1 hour')`),'free has no push');

// 5. choose active pets: first pick after downgrade is free, then 30-day cooldown
await assert.rejects(as(A,`select public.pawdays_set_active_pets(array['${p(1)}','${p(3)}','${p(4)}']::uuid[])`),/too many/);
await assert.rejects(as(B,`select public.pawdays_set_active_pets(array['${p(1)}']::uuid[])`),/not your pet/);
await as(A,`select public.pawdays_set_active_pets(array['${p(3)}','${p(4)}']::uuid[])`);
assert.equal(await pets(),'AA..','picked pets active');
await assert.rejects(as(A,`select public.pawdays_set_active_pets(array['${p(1)}','${p(2)}']::uuid[])`),/cooldown/,'second swap within 30 days blocked');
await db.exec(`update public.subscriptions set active_pets_changed_at=now()-interval '31 days' where user_id='${A}'`);
await as(A,`select public.pawdays_set_active_pets(array['${p(1)}','${p(2)}']::uuid[])`);
assert.equal(await pets(),'..AA','swap allowed after 30 days');

// 6. storage quota (free = 100 photo/document files)
await db.exec(`alter table public.media_assets disable trigger user`);
await db.exec(`insert into public.media_assets(owner_id,pet_id,object_path,mime_type,size_bytes) select '${A}','${p(1)}','${A}/${p(1)}/f'||g||'.jpg','image/jpeg',1000 from generate_series(1,100) g`);
await db.exec(`alter table public.media_assets enable trigger user`);
await assert.rejects(as(A,`insert into public.media_assets(owner_id,pet_id,object_path,mime_type,size_bytes) values('${A}','${p(1)}','${A}/${p(1)}/101.jpg','image/jpeg',1000)`),/storage quota/,'101st file rejected on free');
await db.exec(`delete from public.media_assets where object_path='${A}/${p(1)}/f1.jpg'`);
await as(A,`insert into public.media_assets(owner_id,pet_id,object_path,mime_type,size_bytes) values('${A}','${p(1)}','${A}/${p(1)}/100b.jpg','image/jpeg',1000)`);

// 7. shared pets eat the member's own slots on downgrade
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${B}','subscriber','yearly','active',true,now()+interval '1 day','web')`);
await as(B,`insert into public.pets(id,owner_id,name,species,joined_on) values('${p(6)}','${B}','B的狗','dog','2025-01-01')`);
await as(B,`insert into public.pets(id,owner_id,name,species,joined_on) values('${p(7)}','${B}','B的貓','cat','2025-01-01')`);
await svc(`update public.subscriptions set status='canceled',current_period_end=now()-interval '1 hour' where user_id='${B}'`);
assert.equal((await db.query(`select count(*)::int n from public.pets where owner_id='${B}' and archived_at is null`)).rows[0].n,1,'1 shared + 1 own = 2');

// 8. past_due inside 24h grace keeps subscriber (resubscribe restores everything); after 24h it's free again
await svc(`update public.subscriptions set status='past_due',current_period_end=now()-interval '20 hours' where user_id='${A}'`);
assert.equal(await pets(),'....','grace period restores');
assert.equal((await db.query(`select count(*)::int n from public.pets where share_frozen_at is not null`)).rows[0].n,0,'sharing unfrozen');
assert.equal((await as(B,`select count(*)::int n from public.diary_entries`))[0].n,3,'member sees new rows again');
await as(B,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by) values('${A}','${p(1)}',current_date,'恢復後家人記','${B}')`);
await svc(`update public.subscriptions set current_period_end=now()-interval '25 hours' where user_id='${A}'`);
assert.equal(await pets(),'..AA','grace over → archived again (free re-pick pending)');
assert.equal((await db.query(`select free_pick_pending f from public.subscriptions where user_id='${A}'`)).rows[0].f,true);
// daily sweep catches expiry without webhook
await svc(`update public.subscriptions set status='active',current_period_end=now()+interval '1 day' where user_id='${A}'`);
await db.exec(`update public.subscriptions set current_period_end=now()-interval '1 day' where user_id='${A}'`);   // time passes, no webhook trigger column change… (same column, so trigger fires; simulate missing webhook below)
await db.exec(`alter table public.subscriptions disable trigger subscriptions_apply;update public.subscriptions set status='active',current_period_end=now()+interval '1 day' where user_id='${A}';`);
await db.exec(`select pawdays_private.apply_entitlements('${A}')`);
await db.exec(`update public.subscriptions set current_period_end=now()-interval '1 day' where user_id='${A}';alter table public.subscriptions enable trigger subscriptions_apply;`);
assert.equal(await pets(),'....','still active before sweep');
assert.equal((await db.query(`select pawdays_private.entitlement_sweep() n`)).rows[0].n>=1,true);
assert.equal(await pets(),'..AA','sweep archives');
await assert.rejects(as(A,`select pawdays_private.entitlement_sweep()`));

// 9. free family-share trial: 1 member, 14 days from first join, one per owner, can't swap/reset
const E=u(4),F=u(5),G=u(6),PE=p(8);
await as(E,`insert into public.pets(id,owner_id,name,species,joined_on) values('${PE}','${E}','E的狗','dog','2025-01-01')`);
const inv=async(code)=>db.exec(`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${PE}','${E}','${hash(code.padEnd(24,'z'))}',now()+interval '1 day')`);
const acc=(who,code)=>as(who,`select public.pawdays_accept_invite('${code.padEnd(24,'z')}','家人')`);
await inv('Tr1');await acc(F,'Tr1');
assert.ok((await db.query(`select family_trial_started_at from public.subscriptions where user_id='${E}'`)).rows[0].family_trial_started_at,'trial starts at first join');
await db.exec(`update public.pet_members set can_diary=true where member_id='${F}'`);
await as(F,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by) values('${E}','${PE}',current_date,'試用中家人記','${F}')`);
await inv('Tr2');await assert.rejects(acc(G,'Tr2'),/member limit/,'only 1 member on free');
await as(E,`delete from public.pet_members where member_id='${F}'`);
await inv('Tr3');await assert.rejects(acc(G,'Tr3'),/member limit/,'cannot swap invitee after removal');
await inv('Tr4');await acc(F,'Tr4');                                   // same member may come back inside the window
await db.exec(`update public.pet_members set can_diary=true where member_id='${F}'`);
await assert.rejects(svc(`update public.subscriptions set family_trial_started_at=null where user_id='${E}'`),/family trial already used/,'cannot reset trial');
// 15 days later: frozen at day 14
await db.exec(`alter table public.subscriptions disable trigger user;update public.subscriptions set family_trial_started_at=now()-interval '15 days' where user_id='${E}';alter table public.subscriptions enable trigger user;`);
await db.exec(`update public.diary_entries set created_at=now()-interval '10 days' where pet_id='${PE}'`);
await as(E,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note) values('${E}','${PE}',current_date,'試用後主人記')`);
assert.equal((await as(F,`select count(*)::int n from public.diary_entries where pet_id='${PE}'`))[0].n,1,'member sees only data up to day 14');
await assert.rejects(as(F,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by) values('${E}','${PE}',current_date,'到期後家人記','${F}')`),'member cannot write after trial');
await inv('Tr5');await assert.rejects(acc(F,'Tr5'),/member limit|invalid/,'no new members after trial');
// owner subscribes → sharing back to normal
await svc(`update public.subscriptions set plan='subscriber',period='monthly',status='trialing',trial_used=true,current_period_end=now()+interval '14 days' where user_id='${E}'`);
assert.equal((await as(F,`select count(*)::int n from public.diary_entries where pet_id='${PE}'`))[0].n,2,'resubscribe restores sync');
await as(F,`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,recorded_by) values('${E}','${PE}',current_date,'續訂後家人記','${F}')`);

// 10. email-bound single trial + friend referral with activation, anti-abuse layers, reward tiers
const H=u(7),I=u(8),J='00000000-0000-0000-0006-000000000001';
const newUser=async(id,email,verified=true)=>db.exec(`insert into auth.users(id,email,email_confirmed_at) values('${id}','${email}',${verified?'now()':'null'})`);
const plan=async x=>(await db.query(`select coalesce((select status||'/'||coalesce(source,'') from public.subscriptions where user_id='${x}'),'none') s`)).rows[0].s;
const activate=async(x,pet,days=3)=>{await db.exec(`insert into public.pets(id,owner_id,name,species,joined_on) values('${pet}','${x}','好友的狗','dog','2025-01-01')`);
  for(let d=0;d<days;d++)await db.exec(`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,created_at) values('${x}','${pet}',current_date,'第${d}天',now()+interval '${d} days'+interval '1 minute')`);
  return (await as(x,`select public.pawdays_referral_check() r`))[0].r;};
await db.exec(`update auth.users set created_at=now()-interval '30 days' where id='${I}'`);
const code=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
assert.match(code,/^[0-9A-F]{20}$/);
await assert.rejects(as(H,`select code_hash from public.referral_codes`),'hash not readable');
await assert.rejects(as(H,`insert into public.referral_codes(inviter_id,code_hash,expires_at) values('${H}',repeat('a',64),now()+interval '1 day')`),'no direct insert');
await assert.rejects(as(H,`select public.pawdays_redeem_referral('${code}')`),/yourself/);
await assert.rejects(as(I,`select public.pawdays_redeem_referral('${code}')`),/not a new account/,'existing account rejected');
await newUser(J,'friend.j@example.test',false);
await assert.rejects(as(J,`select public.pawdays_redeem_referral('${code}')`),/email not verified/);
await assert.rejects(as(J,`select public.pawdays_create_referral_code()`),/email not verified/,'inviter needs verified email');
const Dz='00000000-0000-0000-0006-000000000009';await newUser(Dz,'x@Mailinator.com');
await assert.rejects(as(Dz,`select public.pawdays_redeem_referral('${code}')`),/disposable email/);
await db.exec(`update auth.users set email_confirmed_at=now() where id='${J}'`);
await assert.rejects(as(J,`select public.pawdays_redeem_referral('WRONGCODE0WRONGCODE0')`),/invalid code/);
await as(J,`select public.pawdays_redeem_referral('${code.toLowerCase()}','device-J')`);
assert.equal(await plan(J),'trialing/referral','invitee trial starts at verified sign-up');
assert.equal(await plan(H),'none','inviter not rewarded before invitee is active');
await assert.rejects(as(J,`select public.pawdays_redeem_referral('${code}')`),/invalid code/,'single use');
assert.equal(await activate(J,p(30),2),'pending','2 active days not enough');
await db.exec(`insert into public.diary_entries(owner_id,pet_id,occurred_on,note,created_at) values('${J}','${p(30)}',current_date,'第三天',now()+interval '5 days')`);
assert.equal((await as(J,`select public.pawdays_referral_check() r`))[0].r,'activated');
assert.equal(await plan(H),'trialing/referral','first activated invite → inviter 14 days');
await assert.rejects(as(J,`select pawdays_private.grant_referral_trial('${J}')`),'grant only by server');
await assert.rejects(as(J,`select pawdays_private.check_referral(gen_random_uuid())`),'internal only');
await assert.rejects(as(J,`insert into public.referral_rewards(user_id,invite_no,kind) values('${J}',1,'badge')`),'no self rewards');
// normalized email tombstone: gmail dots/+tag/googlemail, deleted + recreated
const K='00000000-0000-0000-0006-000000000002',L='00000000-0000-0000-0006-000000000003';
await newUser(K,'John.Doe+pets@gmail.com');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${K}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`);
await db.exec(`delete from auth.users where id='${K}'`);
await newUser(L,'johndoe@googlemail.com');
const code2=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
await assert.rejects(as(L,`select public.pawdays_redeem_referral('${code2}')`),/not a new account/,'recycled normalized email rejected');
await assert.rejects(svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${L}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`),/not a new account/,'no second normal trial');
assert.equal((await db.query(`select pawdays_private.email_norm('A.B+x@Outlook.com') a, pawdays_private.email_norm('a.b+x@example.test') b`)).rows.map(r=>r.a+'|'+r.b)[0],'a.b@outlook.com|a.b+x@example.test');
// paid subscription needs no verification at all
const P0='00000000-0000-0000-0006-000000000010';await newUser(P0,'payer@example.test',false);
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${P0}','subscriber','monthly','active',false,now()+interval '30 days','web')`);
// one trial total: normal trial used → no referral trial
const M='00000000-0000-0000-0006-000000000004';await newUser(M,'m@example.test');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${M}','subscriber','yearly','trialing',true,now()+interval '14 days','web')`);
await assert.rejects(as(M,`select public.pawdays_redeem_referral('${code2}')`),/trial already used/);
await assert.rejects(svc(`update public.subscriptions set trial_used=false where user_id='${J}'`),/trial already used/);
// Google / Apple identities: one lifetime trial across all linked identities (sub is the key; Apple relay emails differ)
const Y='00000000-0000-0000-0006-000000000050';await newUser(Y,'inviter-y@example.test');
const yCode=async()=>(await as(Y,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
const link=(uid,prov,sub)=>db.exec(`insert into auth.identities(user_id,provider,provider_id) values('${uid}','${prov}','${sub}')`);
const G1='00000000-0000-0000-0006-000000000051',G2='00000000-0000-0000-0006-000000000052';
await newUser(G1,'g1@example.test');await link(G1,'google','google-sub-1');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${G1}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`);
await db.exec(`delete from auth.users where id='${G1}'`);
await newUser(G2,'brand-new-g2@example.test');await link(G2,'google','google-sub-1');
let yc=await yCode();
await assert.rejects(as(G2,`select public.pawdays_redeem_referral('${yc}')`),/not a new account/,'same Google account on a new user is not new');
const AP1='00000000-0000-0000-0006-000000000053',AP2='00000000-0000-0000-0006-000000000054';
await newUser(AP1,'r1@privaterelay.appleid.com',false);await link(AP1,'apple','apple-sub-1');
await as(AP1,`select public.pawdays_redeem_referral('${yc}','dev-ap1')`);
assert.equal(await plan(AP1),'trialing/referral','Apple identity counts as verified');
await db.exec(`delete from auth.users where id='${AP1}'`);
await newUser(AP2,'r2-different@privaterelay.appleid.com',false);await link(AP2,'apple','apple-sub-1');
yc=await yCode();
await assert.rejects(as(AP2,`select public.pawdays_redeem_referral('${yc}','dev-ap2')`),/not a new account|trial already used/,'Apple sub is the key even with a new relay email');
await assert.rejects(link(AP2,'apple','apple-sub-1'),'an identity links to one account only');
// linking an identity to an account that already used its trial marks that identity as used too
await link(J,'google','google-sub-J');
assert.equal((await db.query(`select trial_used_at is not null u from pawdays_private.identity_registry where key_hash=pawdays_private.provider_key('google','google-sub-J')`)).rows[0].u,true);
// an account whose linked identity consumed a trial elsewhere is blocked even if its email is fresh
const Q1='00000000-0000-0000-0006-000000000055';await newUser(Q1,'fresh-q1@example.test');
await db.exec(`update pawdays_private.identity_registry set first_user_id='${Q1}' where key_hash=pawdays_private.provider_key('google','google-sub-J')`); // simulate J deleted and the Google account re-linked to Q1
await db.exec(`delete from auth.identities where provider_id='google-sub-J'`);await link(Q1,'google','google-sub-J');
await assert.rejects(svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${Q1}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`),/trial already used/,'identity that used a trial blocks the account');
// device limit: max 2 trial claims per device per 30 days (J already used device-J once)
const N1='00000000-0000-0000-0006-000000000005',N2='00000000-0000-0000-0006-000000000006';
await newUser(N1,'n1@example.test');await newUser(N2,'n2@example.test');
await as(N1,`select public.pawdays_redeem_referral('${code2}','device-J')`);
const code4=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
await assert.rejects(as(N2,`select public.pawdays_redeem_referral('${code4}','device-J')`),/too many trials on this device/);
// same network > 2 → flagged for review (trial still granted, inviter reward withheld)
await db.exec(`select set_config('request.headers','{"x-forwarded-for":"203.0.113.7, 10.0.0.1"}',false)`);
const ipUsers=[7,8,9].map(n=>`00000000-0000-0000-0006-00000000002${n}`);
for(const [k,x] of ipUsers.entries()){await newUser(x,`ip${k}@example.test`);const c=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;await as(x,`select public.pawdays_redeem_referral('${c}','dev-ip-${k}')`);}
await db.exec(`select set_config('request.headers','',false)`);
assert.deepEqual((await db.query(`select status from public.referral_redemptions where invitee_id in ('${ipUsers.join("','")}') order by redeemed_at,invitee_id`)).rows.map(r=>r.status).sort(),['flagged','pending','pending']);
const flaggedUser=(await db.query(`select invitee_id from public.referral_redemptions where status='flagged'`)).rows[0].invitee_id;
assert.equal(await plan(flaggedUser),'trialing/referral','flagged invitee still gets own trial');
assert.equal(await activate(flaggedUser,p(31)),'flagged','flagged never auto-activates');
// pending invite cap: 10 per inviter (open codes + pending invitees)
const X='00000000-0000-0000-0006-000000000040';await newUser(X,'x40@example.test');
for(let k=0;k<10;k++)await as(X,`select public.pawdays_create_referral_code()`);
await assert.rejects(as(X,`select public.pawdays_create_referral_code()`),/too many pending invites/);
// inactive invitee expires after 14 days (sweep)
await db.exec(`update public.referral_redemptions set redeemed_at=now()-interval '15 days' where invitee_id='${N1}'`);
await db.exec(`select pawdays_private.referral_sweep()`);
assert.equal((await db.query(`select status from public.referral_redemptions where invitee_id='${N1}'`)).rows[0].status,'expired');
// activated invites #2..#10 → tier rewards for H (no second trial)
const pend=(await db.query(`select invitee_id from public.referral_redemptions where inviter_id='${H}' and status='pending'`)).rows.map(r=>r.invitee_id);
let k=0;for(const x of pend){assert.equal(await activate(x,`30000000-0000-0000-0000-${String(++k).padStart(12,'0')}`),'activated');}
let activated=(await db.query(`select count(*)::int n from public.referral_redemptions where inviter_id='${H}' and status='activated'`)).rows[0].n;
for(let n=activated+1;n<=10;n++){const id=`00000000-0000-0000-0007-${String(n).padStart(12,'0')}`;await newUser(id,`friend${n}@example.test`);
  const c=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
  await as(id,`select public.pawdays_redeem_referral('${c}','dev-${n}')`);
  assert.equal(await activate(id,`40000000-0000-0000-0000-${String(n).padStart(12,'0')}`),'activated');}
assert.deepEqual((await db.query(`select invite_no from public.referral_redemptions where inviter_id='${H}' and status='activated' order by invite_no`)).rows.map(r=>r.invite_no),[1,2,3,4,5,6,7,8,9,10]);
const rw=(await as(H,`select invite_no,kind,amount,expires_at is not null exp,expires_at<now()+interval '91 days' and expires_at>now()+interval '89 days' d90 from public.referral_rewards order by invite_no,kind`)).map(r=>`${r.invite_no}:${r.kind}:${r.amount}:${r.exp?(r.d90?'90d':'bad'):'-'}`);
assert.deepEqual(rw,['1:trial_days:14:-','2:photo_slots:20:-','3:coupon_first_payment:20:90d','5:paid_bonus_month:1:-','10:badge:0:-','10:coupon_yearly_first_year:30:90d']);
await as(H,`update public.referral_rewards set used_at=now() where kind='coupon_first_payment'`).catch(()=>{});
assert.equal((await db.query(`select used_at is null u from public.referral_rewards where user_id='${H}' and kind='coupon_first_payment'`)).rows[0].u,true,'user cannot mark coupon');
await svc(`update public.referral_rewards set used_at=now() where user_id='${H}' and kind='coupon_first_payment'`);
// at expiry H's extra pets are archived and free photo quota = 100 + 20
for(const i of [20,21,22])await as(H,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(i)}','${H}','試用毛孩${i}','dog','2025-01-01',now()+interval '${i} seconds')`);
await svc(`update public.subscriptions set current_period_end=now()-interval '1 minute' where user_id='${H}'`);
assert.equal((await db.query(`select count(*)::int n from public.pets where owner_id='${H}' and archived_at is not null`)).rows[0].n,1,'3rd pet archived after referral trial');
assert.equal((await as(H,`select count(*)::int n from public.pets`))[0].n,3,'still viewable');
assert.equal((await as(H,`select (public.pawdays_my_entitlements()->>'storage_quota_files')::int q`))[0].q,120,'+20 photo slots');

// 11. owner-approved review fixes (11/28)
const {createHmac}=await import('node:crypto');
assert.equal((await db.query(`select encode(pawdays_private.hmac_sha256(convert_to('k3y','UTF8'),convert_to('msg','UTF8')),'hex') h`)).rows[0].h,
  createHmac('sha256','k3y').update('msg').digest('hex'),'HMAC-SHA256 matches RFC 2104');
assert.equal((await db.query(`select encode(pawdays_private.hmac_sha256(convert_to(repeat('x',100),'UTF8'),convert_to('m','UTF8')),'hex') h`)).rows[0].h,
  createHmac('sha256','x'.repeat(100)).update('m').digest('hex'),'long key hashed first');
assert.notEqual((await db.query(`select pawdays_private.salted_hash('a@b.test') h`)).rows[0].h,createHash('sha256').update('a@b.test').digest('hex'),'keyed, not plain sha256');
assert.equal((await db.query(`select pawdays_private.email_norm('a+x@yahoo.com') a, pawdays_private.email_norm('a+x@proton.me') b`)).rows.map(r=>r.a+'|'+r.b)[0],'a+x@yahoo.com|a@proton.me','+tag only for known providers');
await assert.rejects(as(A,`select pawdays_private.hmac_sha256('a','b')`),'hmac not callable by app');
// canceled but not expired → still subscriber until period end
const RK='00000000-0000-0000-0007-000000000001',RL='00000000-0000-0000-0007-000000000002',RM='00000000-0000-0000-0007-000000000003';
await db.exec(`insert into auth.users(id,email,email_confirmed_at) values('${RK}','k@example.test',now()),('${RL}','ll@gmail.com',now()),('${RM}','l.l+promo@gmail.com',now())`);
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${RK}','subscriber','monthly','canceled',false,now()+interval '5 days','web')`);
assert.equal((await as(RK,`select public.pawdays_my_entitlements()->>'plan' p`))[0].p,'subscriber','canceled keeps access until period end');
await svc(`update public.subscriptions set current_period_end=now()-interval '1 minute' where user_id='${RK}'`);
assert.equal((await as(RK,`select public.pawdays_my_entitlements()->>'plan' p`))[0].p,'free','free after period end');
// separate free quotas: documents 30 (photos counted separately)
const RPK=p(40);
await as(RK,`insert into public.pets(id,owner_id,name,species,joined_on) values('${RPK}','${RK}','K的狗','dog','2025-01-01')`);
await db.exec(`alter table public.pet_documents disable trigger user`);
await db.exec(`insert into public.pet_documents(id,owner_id,pet_id,category,title,mime_type,size_bytes,object_path) select d,'${RK}','${RPK}','other','假文件',
  'application/pdf',1000,'${RK}/${RPK}/'||d||'.pdf' from (select gen_random_uuid() d from generate_series(1,30)) x`);
await db.exec(`alter table public.pet_documents enable trigger user`);
const did='50000000-0000-0000-0000-000000000031';
await assert.rejects(as(RK,`insert into public.pet_documents(id,owner_id,pet_id,category,title,mime_type,size_bytes,object_path) values('${did}','${RK}','${RPK}','other','第31份','application/pdf',1000,'${RK}/${RPK}/${did}.pdf')`),/storage quota/,'31st document rejected on free');
await as(RK,`insert into public.media_assets(owner_id,pet_id,object_path,mime_type,size_bytes) values('${RK}','${RPK}','${RK}/${RPK}/ph.jpg','image/jpeg',1000)`);
const ent=(await as(RK,`select public.pawdays_my_entitlements() e`))[0].e;
assert.deepEqual([ent.storage_quota_files,ent.storage_used_files,ent.document_quota_files,ent.document_used_files],[100,1,30,30],'photos and documents counted separately');
// share freeze covers attachments: members cannot rename/delete files, and see only files from before the freeze
assert.ok((await db.query(`select share_frozen_at from public.pets where id='${p(1)}'`)).rows[0].share_frozen_at,'p1 sharing frozen');
await db.exec(`insert into storage.objects(bucket_id,name,owner,created_at) values('pawdays-private','${A}/${p(1)}/old.jpg','${A}',now()-interval '30 days'),('pawdays-private','${A}/${p(1)}/new.jpg','${A}',now()+interval '1 minute')`);
await db.exec(`update public.pet_members set can_photo=true where member_id='${B}'`).catch(()=>{});
assert.equal((await as(B,`select count(*)::int n from storage.objects where name='${A}/${p(1)}/old.jpg'`))[0].n,1,'member still sees pre-freeze file');
assert.equal((await as(B,`select count(*)::int n from storage.objects where name='${A}/${p(1)}/new.jpg'`))[0].n,0,'member cannot see files added after freeze');
await as(B,`delete from storage.objects where name='${A}/${p(1)}/old.jpg'`);
await as(B,`update storage.objects set name='${A}/${p(1)}/renamed.jpg' where name='${A}/${p(1)}/old.jpg'`);
assert.equal((await db.query(`select count(*)::int n from storage.objects where name='${A}/${p(1)}/old.jpg'`)).rows[0].n,1,'member file delete/rename blocked while frozen');
// no pet existence/archive probing with arbitrary UUIDs
assert.equal((await as(D,`select public.pawdays_pet_archived('${p(3)}') a`))[0].a,false,'outsider learns nothing');
assert.equal((await as(A,`select public.pawdays_pet_archived('${p(3)}') a`))[0].a,true,'owner sees own archive flag');
// backup restore / app cannot write entitlements, rewards or identity data
await assert.rejects(as(A,`insert into public.referral_rewards(user_id,invite_no,kind,amount) values('${A}',5,'paid_bonus_month',1)`),'no reward self-grant');
await assert.rejects(as(A,`select * from pawdays_private.identity_registry`),'identity registry private');
await assert.rejects(as(A,`select public.pawdays_grant_first_paid_bonus('${A}')`),'bonus only via payment backend');
// first subscription +1 month: once per identity, idempotent, not stacked with referral #5 bonus
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${RL}','subscriber','monthly','active',false,'2027-01-01T00:00:00Z','web')`);
await db.exec(`insert into public.referral_rewards(user_id,invite_no,kind,amount) values('${RL}',5,'paid_bonus_month',1)`);
assert.equal((await svc(`select public.pawdays_grant_first_paid_bonus('${RL}') n`))[0].n,1);
assert.equal((await svc(`select public.pawdays_grant_first_paid_bonus('${RL}') n`))[0].n,0,'idempotent');
assert.equal((await db.query(`select to_char(current_period_end at time zone 'UTC','YYYY-MM-DD') d from public.subscriptions where user_id='${RL}'`)).rows[0].d,'2027-02-01','exactly one extra month');
assert.equal((await db.query(`select used_at is not null u from public.referral_rewards where user_id='${RL}' and kind='paid_bonus_month'`)).rows[0].u,true,'referral bonus consumed, not stacked');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${RM}','subscriber','yearly','active',false,'2027-06-01T00:00:00Z','web')`);
assert.equal((await svc(`select public.pawdays_grant_first_paid_bonus('${RM}') n`))[0].n,0,'same normalized email cannot get a second bonus');
await svc(`insert into public.subscriptions(user_id,plan,status,trial_used,current_period_end,source) values('${u(9)}','subscriber','trialing',true,now()+interval '3 days','referral')`).catch(()=>{});
assert.equal((await svc(`select public.pawdays_grant_first_paid_bonus('${u(9)}') n`))[0].n,0,'trials do not earn the paid bonus');

// secret: generated in-db, 64 hex, private, never readable by app roles; auth triggers never block sign-up
assert.match((await db.query(`select value from pawdays_private.config where key='hash_salt'`)).rows[0].value,/^[0-9a-f]{64}$/);
await assert.rejects(as(A,`select value from pawdays_private.config`),'secret not readable by app');
await assert.rejects(as(A,`select pawdays_private.identity_secret()`),'secret fn not callable by app');
await db.exec(`alter table pawdays_private.identity_registry rename to identity_registry_x`);
await db.exec(`insert into auth.users(id,email,email_confirmed_at) values('00000000-0000-0000-0008-000000000001','failopen@example.test',now())`);
await db.exec(`insert into auth.identities(user_id,provider,provider_id) values('00000000-0000-0000-0008-000000000001','google','failopen-sub')`);
await db.exec(`alter table pawdays_private.identity_registry_x rename to identity_registry`);
// 9. rollback restores v43 behaviour and clears flags
await db.exec(read('supabase/checks/v45-subscription-rollback.sql'));
assert.equal((await db.query(`select to_regclass('public.subscriptions') t`)).rows[0].t,null);
assert.equal((await db.query(`select count(*)::int n from information_schema.columns where table_name='pets' and column_name='archived_at'`)).rows[0].n,0);
assert.match((await db.query(`select prosrc from pg_proc where proname='pawdays_accept_invite'`)).rows[0].prosrc,/>= 5/);
assert.equal((await as(C,`select count(*)::int n from public.pets`))[0].n,1);
console.log('v45 approved PGlite ok (switch off = no change, user cannot write subscription, one trial, downgrade archive + share freeze, archived read-only, delete+re-add, free re-pick + 30-day cooldown, 100-file free storage, shared slots, grace, sweep, free family-share trial 14d, identity-bound single trial (email/Google/Apple), disposable block, device/IP limits, activation-gated referral tiers, canceled-until-period-end, HMAC identity keys, +tag allowlist, photo 100 / document 30, attachment freeze, no UUID probing, first-subscription bonus once & non-stacking, rollback)');
