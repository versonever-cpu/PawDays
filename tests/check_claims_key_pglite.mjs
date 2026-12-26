// v51 draft: insurance claims can be stored with a cloud pet. Isolated Postgres (WASM) and fake data only; never production.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=p=>readFileSync(new URL(p,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create role service_role nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required','v261-observations-fk-index','pet-profile-details',
  'v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal',
  'v29-record-archive-approval-required','v28-family-sharing-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
let n=0;const check=(name,ok)=>{assert.ok(ok,name);n++;console.log('ok   '+name)};
const V51=read('supabase/patches/v51-insurance-claims-key-approval-required.sql'),BACK=read('supabase/checks/v51-insurance-claims-key-rollback.sql');
const id=(p,x)=>p+'0000000-0000-0000-0000-00000000000'+x,A=id(0,'a'),B=id(0,'b'),F=id(0,'f'),P1=id(1,1),P2=id(1,2),PB=id(2,1);
// profile_details in use before the patch: all ten v42 keys on one pet
const FULL={color:'#aabbcc',joined_label:'到家日',memo:'假資料',stopped_on:null,emergency:{vet:'假診所'},currency:'USD',age_estimate:{months:24},memorial_words:[],supplies:[{id:'sup-1'}],care_profile:{note:'假資料'}};
const err=async sql=>{try{await db.exec(sql);return ''}catch(e){try{await db.exec('rollback')}catch{}return e.message}};
const def=async()=>(await db.query(`select pg_get_constraintdef(oid) d from pg_constraint where conrelid='public.pets'::regclass and pg_get_constraintdef(oid) ilike '%profile_details%'`)).rows.map(r=>r.d);
const admin=()=>db.exec('reset role'),as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const all=async()=>{await admin();return JSON.stringify((await db.query('select to_jsonb(p) j from public.pets p order by id')).rows)};
const set=async(pet,d)=>{try{return (await db.query(`update public.pets set profile_details=$1::jsonb where id=$2 returning id`,[JSON.stringify(d),pet])).rows.length}catch(e){return e.message}};
await db.exec(`insert into auth.users values('${A}'),('${B}'),('${F}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','假橘','cat','2025-01-01'),('${P2}','${A}','假白','dog','2025-01-01'),('${PB}','${B}','別人的狗','dog','2025-01-01');`);
check('stops when v42 is not there',/v42\) is missing/.test(await err(V51)));
await db.exec(read('supabase/patches/v42-pet-profile-keys-approval-required.sql'));
await as(A);check('ten existing keys saved before the patch',await set(P1,FULL)===1);
// the shape the app writes (r22Submit)
const claim=(o={})=>({id:'clm-abc1234567',visit_on:'2026-12-01',title:'看診',amount:120000,insurer:'假保險',claim_no:'T-1',status:'prep',log:[{s:'prep',on:'2026-12-01'}],docs:{receipt:true},doc_other:'',doc_other_done:false,due_on:null,remind:false,approved:null,paid:null,note:'假資料',fund_id:null,...o});
check('today: a claim is refused (the bug)',/check constraint/.test(await set(P1,{...FULL,claims:[claim()]})));
const v42=await def(),before=await all();
await db.exec(V51);const once=await def();await db.exec(V51);
check('runs twice with the same result, one rule left',JSON.stringify(once)===JSON.stringify(await def())&&once.length===1);
check('every existing row is unchanged',await all()===before);
await as(A);
check('a claim is saved next to the ten keys',await set(P1,{...FULL,claims:[claim()]})===1);
check('and read back the same',JSON.stringify((await db.query(`select profile_details->'claims' c from public.pets where id='${P1}'`)).rows[0].c.map(x=>[x.id,x.title,x.amount]))==='[["clm-abc1234567","看診",120000]]');
check('the other pet of the same owner has none',(await db.query(`select profile_details ? 'claims' c from public.pets where id='${P2}'`)).rows[0].c===false);
check('update, empty list, 40 claims',await set(P1,{...FULL,claims:[claim({status:'paid',paid:90000})]})===1&&await set(P1,{...FULL,claims:[]})===1&&await set(P1,{...FULL,claims:Array.from({length:40},(_,i)=>claim({id:'clm-'+i}))})===1);
check('other keys still save without claims',await set(P2,FULL)===1);
const kept=await all();await as(A);
for(const [name,c] of [['41 claims',Array.from({length:41},(_,i)=>claim({id:'clm-'+i}))],['not a list',{a:1}],['null',null],['text',"x"],['a list of text',['x']],['a list in a list',[[claim()]]],['one good, one broken',[claim(),{}]],['no id',[claim({id:undefined})]],['id is a number',[claim({id:5})]],['amount is text',[claim({amount:'1200'})]],['amount is null',[claim({amount:null})]],['over 64 KB',[claim({note:'字'.repeat(30000)})]]])
  check('refused: '+name,/violates check constraint/.test(await set(P1,{...FULL,claims:c})));
for(const [name,d] of [['unknown key',{x:1}],['bad color',{color:'red'}],['bad currency',{currency:'JPY'}],['21 supplies',{supplies:Array.from({length:21},()=>({}))}],['long memo',{memo:'a'.repeat(2001)}],['care_profile not an object',{care_profile:[]}],['stopped before joining',{stopped_on:'2020-01-01'}]])
  check('v42 rule still holds: '+name,/violates check constraint/.test(await set(P1,{...d,claims:[claim()]})));
check('a refused save leaves every row as it was',await all()===kept);
// access: another account, a family member, no login
await as(B);
check("another account changes nothing on A's pet",await set(P1,{claims:[claim({title:'越權'})]})===0);
check("another account cannot read A's claims",(await db.query(`select count(*)::int c from public.pets where profile_details ? 'claims'`)).rows[0].c===0);
check('another account cannot add a pet under A',/row-level security/.test(await db.query(`insert into public.pets(owner_id,name,species,joined_on,profile_details) values('${A}','假','cat','2025-01-01','{"claims":[]}')`).then(()=>'',e=>e.message)));
check('and can use claims on its own pet',await set(PB,{claims:[claim({title:'自己的'})]})===1);
await admin();
await db.exec(`insert into public.pet_members(pet_id,owner_id,member_id) values('${P1}','${A}','${F}')`);
const shared=await all();await as(F);
check('a family member can see the pet',(await db.query(`select count(*)::int c from public.pets where id='${P1}'`)).rows[0].c===1);
check('but cannot change its claims',await set(P1,{claims:[]})===0);
await db.exec(`reset role;set role anon;select set_config('request.jwt.claim.sub','',false);`);
const none=await set(P1,{claims:[]});check('without login nothing changes',none===0||/permission denied/.test(none));
check('rows are the same after every attempt',await all()===shared);
// rollback
check('rollback stops while claims exist and keeps them',/already hold claims/.test(await err(BACK))&&await all()===shared&&JSON.stringify(await def())===JSON.stringify(once));
await db.exec(`update public.pets set profile_details=profile_details-'claims'`);await db.exec(BACK);
check('rollback returns the exact v42 rule',JSON.stringify(await def())===JSON.stringify(v42));
await as(A);check('after rollback a claim is refused again',/check constraint/.test(await set(P1,{claims:[claim()]})));
// a rule someone changed later is not overwritten
await admin();await db.exec(`alter table public.pets drop constraint pets_profile_details_shape;alter table public.pets add constraint pets_profile_details_shape check ((profile_details - array['color','later_key'])='{}'::jsonb) not valid`);
const later=await def();check('stops when the rule is no longer v42',/differ from v42/.test(await err(V51))&&JSON.stringify(await def())===JSON.stringify(later));
console.log(`PASS v51 insurance claims key: ${n} checks`);
