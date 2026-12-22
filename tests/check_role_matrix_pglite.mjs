// PD-13-02: family-sharing permission matrix (v28 draft, v2 model) — owner / member with every area on / member with
// diary + dose on / read-only member / stranger × every pet table × read / add / change / delete (of the owner's row). Isolated PGlite only; the v28 draft is NOT in production.
// A denial must be a real permission error (42501) or zero affected rows; any other error fails the test.
// Every cell is attempted for real inside a transaction that is rolled back, and compared with docs/ROLE_PERMISSION_MATRIX.md.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=p=>readFileSync(new URL(p,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);alter table storage.objects enable row level security;
grant usage on schema storage to authenticated;grant select on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',F='00000000-0000-0000-0000-00000000000b',H='00000000-0000-0000-0000-00000000000e',V='00000000-0000-0000-0000-00000000000c',S='00000000-0000-0000-0000-00000000000d';
const P='10000000-0000-0000-0000-000000000001',M='20000000-0000-0000-0000-000000000001',D='30000000-0000-0000-0000-000000000001';
await db.exec(`insert into auth.users values('${A}'),('${F}'),('${H}'),('${V}'),('${S}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','矩陣貓','cat','2025-01-01');
insert into public.pet_members(pet_id,owner_id,member_id,can_diary,can_observe,can_dose,can_health,can_activity) values('${P}','${A}','${F}',true,true,true,true,true),('${P}','${A}','${H}',true,false,true,false,false),('${P}','${A}','${V}',false,false,false,false,false);
insert into public.diary_entries(id,pet_id,owner_id,occurred_on,note) values('${D}','${P}','${A}','2026-10-01','假日記');
insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values('${P}','${A}','weight','2026-10-01','4.2 kg');
insert into public.medications(id,pet_id,owner_id,name,reminder_time) values('${M}','${P}','${A}','假保健品','08:00');
insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status,recorded_by) values('${P}','${A}','${M}','2026-11-01','08:00','taken','${A}');
insert into public.fund_transactions(pet_id,owner_id,kind,amount_minor,note,occurred_on) values('${P}','${A}','expense',500,'假支出','2026-10-02');
insert into public.walk_sessions(pet_id,owner_id,started_at,ended_at,duration_seconds) values('${P}','${A}','2026-10-03 08:00+08','2026-10-03 08:20+08',1200);
insert into public.media_assets(pet_id,owner_id,diary_id,object_path,mime_type,size_bytes) values('${P}','${A}','${D}','${A}/${P}/a.jpg','image/jpeg',10);
insert into public.health_observations(pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes) values('${P}','${A}','${A}','appetite','finished','2026-10-04 08:00+08','2026-10-04',480);
insert into public.care_routines(pet_id,owner_id,kind,title,repeat_unit,next_due_on) values('${P}','${A}','bath','假洗澡','month','2026-12-01');`);
const TABLES=['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'];
// a valid new row for each table, cloned from the seed with fresh unique values; recorded_by = the actor
const seed={};for(const t of TABLES)seed[t]=(await db.query(`select to_jsonb(x) j from public.${t} x limit 1`)).rows[0].j;
const fresh=(t,actor,i)=>{const r={...seed[t],id:crypto.randomUUID()};
  if(t==='media_assets')r.object_path=`${A}/${P}/n${i}.jpg`;if(t==='medication_logs'){r.dose_on=new Date(Date.UTC(2026,0,1+i)).toISOString().slice(0,10);r.recorded_by=actor}
  if('recorded_by' in r&&t!=='medication_logs')r.recorded_by=actor;if(t==='pets'){r.name='新貓'+i;r.owner_id=A}return r};
const as=u=>`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`;
const attempt=async(actor,sql)=>{await db.exec('begin');try{await db.exec(as(actor));const r=await db.query(sql);return r.rows.length>0}catch(e){if(e.code!=='42501')throw Error(`unexpected error (not a permission denial) for ${actor}: ${e.message}\n${sql.slice(0,120)}`);return false}finally{await db.exec('rollback')}};
const idOf=async t=>(await db.query(`select id from public.${t} limit 1`)).rows[0].id;
let i=0;const actual={};const ROLES=[['owner',A],['full',F],['diaryDose',H],['readonly',V],['stranger',S]];
for(const [role,u] of ROLES){
  actual[role]={};
  for(const t of TABLES){
    const id=await idOf(t),row=fresh(t,u,i++);
    actual[role][t]={
      read:await attempt(u,`select id from public.${t} where id='${id}'`),
      add:await attempt(u,`insert into public.${t} select * from jsonb_populate_record(null::public.${t},'${JSON.stringify(row).replace(/'/g,"''")}'::jsonb) returning id`),
      change:await attempt(u,`update public.${t} set ${t==='pets'?"name=name":"created_at=created_at"} where id='${id}' returning id`),
      delete:await attempt(u,`delete from public.${t} where id='${id}' returning id`)};
  }
}
// expected matrix (docs/ROLE_PERMISSION_MATRIX.md); members change/delete only rows they recorded, so the owner's row stays read-only
const AREA={diary_entries:'diary',media_assets:'diary',health_observations:'observe',medication_logs:'dose',health_records:'health',walk_sessions:'activity'};
const ON={full:['diary','observe','dose','health','activity'],diaryDose:['diary','dose'],readonly:[]};
const all={read:true,add:true,change:true,delete:true},none={read:false,add:false,change:false,delete:false};
const expected={owner:{},stranger:{}};for(const r of Object.keys(ON))expected[r]={};
for(const t of TABLES){expected.owner[t]=all;expected.stranger[t]=none;for(const r of Object.keys(ON))expected[r][t]={read:true,add:ON[r].includes(AREA[t]),change:false,delete:false}}
const bad=[];for(const r of Object.keys(expected))for(const t of TABLES)for(const op of ['read','add','change','delete'])if(actual[r][t][op]!==expected[r][t][op])bad.push(`${r} ${t} ${op}: expected ${expected[r][t][op]}, got ${actual[r][t][op]}`);
assert.deepEqual(bad,[],'permission matrix mismatch:\n'+bad.join('\n'));
console.log(`ok   ${ROLES.length*TABLES.length*4} cells match (${ROLES.length} roles × ${TABLES.length} tables × read/add/change/delete)`);
// fine print: a member changes and deletes only rows they recorded; never records as someone else
for(const t of Object.keys(AREA)){
  const mine=fresh(t,F,100+i++);await db.exec('begin');await db.exec(as(F));
  await db.query(`insert into public.${t} select * from jsonb_populate_record(null::public.${t},'${JSON.stringify(mine)}'::jsonb)`);
  const ch=(await db.query(`update public.${t} set created_at=created_at where id='${mine.id}' returning id`)).rows.length,del=(await db.query(`delete from public.${t} where id='${mine.id}' returning id`)).rows.length;await db.exec('rollback');
  assert.equal(ch+del,2,`${t}: member edits/deletes own row`);
  assert.equal(await attempt(F,`insert into public.${t} select * from jsonb_populate_record(null::public.${t},'${JSON.stringify(fresh(t,A,200+i++))}'::jsonb) returning id`),false,`${t}: recorded as owner`);
}
console.log('ok   members edit and delete only their own entries and cannot record under the owner\'s name');
// sharing administration: only the owner changes permissions or invites; a member can only leave
assert.equal(await attempt(F,`update public.pet_members set can_diary=true where member_id='${V}' returning pet_id`),false);
assert.equal(await attempt(V,`update public.pet_members set can_diary=true where member_id='${V}' returning pet_id`),false);
assert.equal(await attempt(A,`update public.pet_members set can_diary=true where member_id='${V}' returning pet_id`),true);
assert.equal(await attempt(V,`delete from public.pet_members where member_id='${F}' returning pet_id`),false);
assert.equal(await attempt(V,`delete from public.pet_members where member_id='${V}' returning pet_id`),true);
assert.equal(await attempt(A,`delete from public.pet_members where member_id='${F}' returning pet_id`),true);
assert.equal(await attempt(S,`select pet_id from public.pet_members`),false);
assert.equal(await attempt(F,`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${P}','${A}','${'a'.repeat(64)}',now()+interval '1 day') returning id`),false);
console.log('ok   only the owner changes permissions, invites or removes; a member may leave but not remove others; strangers see no members');
await db.exec('reset role');await db.close();
console.log('PASS: v28 role permission matrix verified in PGlite (draft, not production)');
