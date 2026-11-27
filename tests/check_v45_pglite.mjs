// v45 DRAFT (subscription entitlements, downgrade without freeloading). Isolated PGlite only; never production.
// Base = production order through v44 (v28 sharing, v29 archive, v37 photos, v38 indexes, v39 push, v43, v44).
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=f=>readFileSync(new URL(f,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin bypassrls;
create schema auth;create table auth.users(id uuid primary key,email text,phone text,created_at timestamptz default now(),email_confirmed_at timestamptz,phone_confirmed_at timestamptz);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated,service_role;grant execute on function auth.uid() to anon,authenticated,service_role;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;
grant usage on schema public to anon,authenticated,service_role;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['fix-private-photo-policies-approval-required','v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required','v39-web-push-approval-required','v43-family-sharing-approved-20261128','v44-push-housekeeping-approved-20261128'])await db.exec(read(`supabase/patches/${p}.sql`));
const V45=read('supabase/drafts/v45-subscription-entitlements-DRAFT.sql');
const as=async(u,sql)=>{await db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
const svc=async sql=>{await db.exec(`reset role;set role service_role;`);try{return (await db.query(sql)).rows}finally{await db.exec('reset role')}};
await db.exec(`grant select,insert,update,delete on all tables in schema public to service_role;`);
const u=i=>`00000000-0000-0000-0005-${String(i).padStart(12,'0')}`,p=i=>`20000000-0000-0000-0000-${String(i).padStart(12,'0')}`;
await db.exec(`insert into auth.users(id,phone,phone_confirmed_at) select ('00000000-0000-0000-0005-'||lpad(g::text,12,'0'))::uuid,'+886 900-000-'||lpad(g::text,3,'0'),now() from generate_series(0,9) g`);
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

// 10. phone-bound trial + friend referral (invite #1 → 14-day trial; #2+ → other perks)
const H=u(7),I=u(8),J='00000000-0000-0000-0006-000000000001';
const newUser=async(id,phone,verified=true)=>db.exec(`insert into auth.users(id,phone,phone_confirmed_at) values('${id}','${phone}',${verified?'now()':'null'})`);
await db.exec(`update auth.users set created_at=now()-interval '30 days' where id='${I}'`);
const code=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
assert.match(code,/^[0-9A-F]{20}$/);
await assert.rejects(as(H,`select code_hash from public.referral_codes`),'hash not readable');
await assert.rejects(as(H,`insert into public.referral_codes(inviter_id,code_hash,expires_at) values('${H}',repeat('a',64),now()+interval '1 day')`),'no direct insert');
await assert.rejects(as(H,`select public.pawdays_redeem_referral('${code}')`),/yourself/);
await assert.rejects(as(I,`select public.pawdays_redeem_referral('${code}')`),/not a new account/,'existing account rejected');
await newUser(J,'0911-111-111',false);
await assert.rejects(as(J,`select public.pawdays_redeem_referral('${code}')`),/phone not verified/);
await assert.rejects(as(J,`select public.pawdays_create_referral_code()`),/phone not verified/,'inviter needs verified phone');
await db.exec(`update auth.users set phone_confirmed_at=now() where id='${J}'`);
await assert.rejects(as(J,`select public.pawdays_redeem_referral('WRONGCODE0WRONGCODE0')`),/invalid code/);
await as(J,`select public.pawdays_redeem_referral('${code.toLowerCase()}')`);
for(const x of [H,J]){const r=(await db.query(`select plan,status,source,trial_used,current_period_end>now()+interval '13 days' ok from public.subscriptions where user_id='${x}'`)).rows[0];
  assert.deepEqual([r.plan,r.status,r.source,r.trial_used,r.ok],['subscriber','trialing','referral',true,true],'first invite: both get 14 days');}
await assert.rejects(as(J,`select public.pawdays_redeem_referral('${code}')`),/invalid code/,'single use');
await assert.rejects(as(J,`select pawdays_private.grant_referral_trial('${J}')`),'grant only by server');
await assert.rejects(as(J,`insert into public.referral_rewards(user_id,invite_no,kind) values('${J}',1,'badge')`),'no self rewards');
// one trial per phone: deleted + recreated with same phone (different formatting) is not new; normal trial also blocked
const K='00000000-0000-0000-0006-000000000002',L='00000000-0000-0000-0006-000000000003';
await newUser(K,'+886-922-222-222');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${K}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`);
await db.exec(`delete from auth.users where id='${K}'`);
await newUser(L,'886922222222');
const code2=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
await assert.rejects(as(L,`select public.pawdays_redeem_referral('${code2}')`),/not a new account/,'recycled phone rejected');
await assert.rejects(svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${L}','subscriber','monthly','trialing',true,now()+interval '14 days','web')`),/not a new account/,'recycled phone gets no normal trial');
// referral and normal trial are mutually exclusive: J already used its trial via referral
await assert.rejects(svc(`update public.subscriptions set trial_used=false where user_id='${J}'`),/trial already used/);
const M='00000000-0000-0000-0006-000000000004';await newUser(M,'0933-333-333');
await svc(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${M}','subscriber','yearly','trialing',true,now()+interval '14 days','web')`);
const code3=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
await assert.rejects(as(M,`select public.pawdays_redeem_referral('${code3}')`),/trial already used/,'normal trial used → no referral trial');
// expired code
await db.exec(`update public.referral_codes set created_at=now()-interval '31 days',expires_at=now()-interval '1 day' where id=(select id from public.referral_codes where inviter_id='${H}' and used_at is null order by created_at limit 1)`);
await assert.rejects(as(L,`select public.pawdays_redeem_referral('${code2}')`),/invalid code/);
// invites #2..#10 → perks for H; first-invite trial is not repeated
for(let n=2;n<=10;n++){const id=`00000000-0000-0000-0007-${String(n).padStart(12,'0')}`;await newUser(id,`09${String(n).padStart(8,'5')}`);
  const c=(await as(H,`select public.pawdays_create_referral_code()->>'code' c`))[0].c;
  assert.equal((await as(id,`select (public.pawdays_redeem_referral('${c}')->>'invite_no')::int n`))[0].n,n);}
const rw=(await as(H,`select invite_no,kind,amount,expires_at is not null exp,expires_at<now()+interval '91 days' and expires_at>now()+interval '89 days' d90 from public.referral_rewards order by invite_no,kind`)).map(r=>`${r.invite_no}:${r.kind}:${r.amount}:${r.exp?(r.d90?'90d':'bad'):'-'}`);
assert.deepEqual(rw,['1:trial_days:14:-','2:photo_slots:20:-','3:coupon_first_payment:20:90d','5:paid_bonus_month:1:-','10:badge:0:-','10:coupon_yearly_first_year:30:90d']);
// coupon single-use (payment backend marks it); user cannot
await as(H,`update public.referral_rewards set used_at=now() where kind='coupon_first_payment'`).catch(()=>{});
assert.equal((await db.query(`select used_at is null u from public.referral_rewards where user_id='${H}' and kind='coupon_first_payment'`)).rows[0].u,true,'user cannot mark coupon');
await svc(`update public.referral_rewards set used_at=now() where user_id='${H}' and kind='coupon_first_payment'`);
// during the trial H uses subscriber limits; at expiry extra pets are archived and free photo quota = 100 + 20
for(const i of [20,21,22])await as(H,`insert into public.pets(id,owner_id,name,species,joined_on,created_at) values('${p(i)}','${H}','試用毛孩${i}','dog','2025-01-01',now()+interval '${i} seconds')`);
await svc(`update public.subscriptions set current_period_end=now()-interval '1 minute' where user_id='${H}'`);
assert.equal((await db.query(`select count(*)::int n from public.pets where owner_id='${H}' and archived_at is not null`)).rows[0].n,1,'3rd pet archived after referral trial');
assert.equal((await as(H,`select count(*)::int n from public.pets`))[0].n,3,'still viewable');
assert.equal((await as(H,`select (public.pawdays_my_entitlements()->>'storage_quota_files')::int q`))[0].q,120,'+20 photo slots');

// 9. rollback restores v43 behaviour and clears flags
await db.exec(read('supabase/drafts/v45-subscription-entitlements-rollback-DRAFT.sql'));
assert.equal((await db.query(`select to_regclass('public.subscriptions') t`)).rows[0].t,null);
assert.equal((await db.query(`select count(*)::int n from information_schema.columns where table_name='pets' and column_name='archived_at'`)).rows[0].n,0);
assert.match((await db.query(`select prosrc from pg_proc where proname='pawdays_accept_invite'`)).rows[0].prosrc,/>= 5/);
assert.equal((await as(C,`select count(*)::int n from public.pets`))[0].n,1);
console.log('v45 DRAFT PGlite ok (switch off = no change, user cannot write subscription, one trial, downgrade archive + share freeze, archived read-only, delete+re-add, free re-pick + 30-day cooldown, 100-file free storage, shared slots, grace, sweep, free family-share trial 14d, phone-bound single trial, referral tiers, rollback)');
