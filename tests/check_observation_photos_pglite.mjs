// v37 draft: health observation photos (media_assets.observation_id). Isolated PGlite only; never production.
// Base matches production order through v29 plus v28 family sharing.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite(),read=f=>readFileSync(new URL(f,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;grant usage on schema storage to authenticated;grant select,insert,delete on storage.objects to authenticated;
create function storage.foldername(name text) returns text[] language sql immutable as $$select (string_to_array(name,'/'))[1:array_length(string_to_array(name,'/'),1)-1]$$;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v25-features-approval-required','v261-observations-approval-required','pet-profile-details','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal','v29-record-archive-approval-required','v28-family-sharing-approval-required'])await db.exec(read(`supabase/patches/${p}.sql`));
const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',P='10000000-0000-0000-0000-000000000001',PB='10000000-0000-0000-0000-000000000002',O='60000000-0000-0000-0000-000000000001',OB='60000000-0000-0000-0000-000000000002';
const media=i=>`70000000-0000-0000-0000-00000000000${i}`;
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','假狗','dog','2025-01-01'),('${PB}','${A}','假貓','cat','2025-01-01');
insert into public.health_observations(id,pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes) values
 ('${O}','${P}','${A}','${A}','stool','soft','2026-10-04 08:00+08','2026-10-04',480),('${OB}','${PB}','${A}','${A}','stool','formed','2026-10-04 08:00+08','2026-10-04',480);
insert into public.media_assets(id,pet_id,owner_id,object_path,mime_type,size_bytes) select ('70000000-0000-0000-0000-00000000000'||g)::uuid,'${P}','${A}','${A}/${P}/'||g||'.jpg','image/jpeg',10 from generate_series(1,5) g;`);
const snap=async()=>JSON.stringify((await db.query('select * from public.media_assets order by id')).rows);
const pol=async()=>JSON.stringify((await db.query('select * from pg_policies order by tablename,policyname')).rows);
const before=[await snap(),await pol()];
const patch=read('supabase/patches/v37-observation-photos-approval-required.sql');await db.exec(patch);await db.exec(patch);
const check=(n,ok)=>{assert.ok(ok,n);console.log('ok   '+n)};
const fails=async sql=>{try{await db.exec(sql);return false}catch{return true}};
const one=async sql=>(await db.query(sql)).rows[0];
const after=JSON.parse(await snap());
check('re-runnable; existing photo rows unchanged apart from a null observation_id; policies unchanged',
 JSON.stringify(after.map(({observation_id,...r})=>r))===before[0]&&after.every(r=>r.observation_id===null)&&await pol()===before[1]);
const as=u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
await as(A);
await db.exec(`update public.media_assets set observation_id='${O}' where id in ('${media(1)}','${media(2)}','${media(3)}')`);
check('owner links up to 3 photos',(await one(`select count(*)::int n from public.media_assets where observation_id='${O}'`)).n===3);
check('4th photo refused',await fails(`update public.media_assets set observation_id='${O}' where id='${media(4)}'`));
check('photo cannot point at another pet\'s observation',await fails(`update public.media_assets set observation_id='${OB}' where id='${media(4)}'`));
await as(B);
await db.exec(`update public.media_assets set observation_id=null where id='${media(1)}'`);
await db.exec('reset role');
check('another account cannot unlink (RLS)',(await one(`select observation_id from public.media_assets where id='${media(1)}'`)).observation_id===O);
await as(A);
const h25=read('supabase/patches/h25-observation-withdrawal-approval-required.sql');
await db.exec('reset role');
await db.exec(h25);await db.exec(h25);
check('H25 patch preserves existing rows, associations and policies',
 (await one(`select revision,withdrawn_at from public.health_observations where id='${O}'`)).withdrawn_at===null&&await pol()===before[1]);
await as(B);
check('H25 another account cannot withdraw the observation',
 (await db.query(`update public.health_observations set withdrawn_at=now() where id='${O}' returning id`)).rows.length===0);
await as(A);
const withdrawn=await one(`update public.health_observations set withdrawn_at=now() where id='${O}' and revision=1 returning *`);
check('H25 withdrawal preserves the original observation and photos',
 Boolean(withdrawn.withdrawn_at)&&withdrawn.revision===2&&(await one(`select count(*)::int n from public.media_assets where observation_id='${O}'`)).n===3);
check('H25 stale restore does not overwrite the newer revision',
 (await db.query(`update public.health_observations set withdrawn_at=null where id='${O}' and revision=1 returning id`)).rows.length===0);
const restored=await one(`update public.health_observations set withdrawn_at=null where id='${O}' and revision=2 returning *`);
check('H25 restore clears the marker on the same observation with the same photos',
 restored.id===O&&restored.recorded_by===A&&String(restored.occurred_on)===String(withdrawn.occurred_on)&&restored.withdrawn_at===null&&restored.revision===3&&(await one(`select count(*)::int n from public.media_assets where observation_id='${O}'`)).n===3);
await db.exec(`delete from public.health_observations where id='${O}'`);
await db.exec('reset role');
check('deleting the observation keeps all photos and clears the link',(await one(`select count(*)::int n from public.media_assets`)).n===5&&(await one(`select count(*)::int n from public.media_assets where observation_id is not null`)).n===0);
check('limit trigger function not callable by app roles',(await one(`select has_function_privilege('authenticated','public.pawdays_media_observation_limit()','execute') x`)).x===false);
console.log('v37 observation photos PGlite checks passed');
