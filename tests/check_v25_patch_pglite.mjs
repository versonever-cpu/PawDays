// Local verification of supabase/patches/v25-features-approval-required.sql WITHOUT touching production.
// Builds the schema from supabase/001_init.sql on PGlite (Postgres in WebAssembly) with minimal
// auth/storage stand-ins, applies the patch twice (re-runnable), then checks compatibility and safety.
// Run:  npm i --no-save @electric-sql/pglite  &&  node tests/check_v25_patch_pglite.mjs
import { readFileSync } from 'node:fs';
import { PGlite } from '@electric-sql/pglite';

const root = new URL('..', import.meta.url);
const init = readFileSync(new URL('supabase/001_init.sql', root), 'utf8')
  .replace(/create extension if not exists pgcrypto;/i, '');
const patch = readFileSync(new URL('supabase/patches/v25-features-approval-required.sql', root), 'utf8');

const db = new PGlite();
await db.exec(`
  create role anon nologin; create role authenticated nologin;
  create schema auth; create table auth.users (id uuid primary key);
  create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
  grant usage on schema auth to anon, authenticated; grant execute on function auth.uid() to anon, authenticated;
  create schema storage;
  create table storage.buckets (id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
  create table storage.objects (id uuid primary key default gen_random_uuid(), bucket_id text, name text, owner uuid);
  alter table storage.objects enable row level security;
  create function storage.foldername(name text) returns text[] language sql immutable as $$ select string_to_array(name, '/') $$;
`);
await db.exec(init);

const A = '00000000-0000-0000-0000-00000000000a', B = '00000000-0000-0000-0000-00000000000b';
await db.exec(`insert into auth.users values ('${A}'), ('${B}');
  insert into public.pets (id, owner_id, name, species, joined_on) values
    ('10000000-0000-0000-0000-000000000001', '${A}', '小黑', 'dog', '2025-01-01'),
    ('10000000-0000-0000-0000-000000000002', '${A}', '咪咪', 'cat', '2025-01-01'),
    ('20000000-0000-0000-0000-000000000001', '${B}', '別人的狗', 'dog', '2025-01-01');
  insert into public.walk_sessions (pet_id, owner_id, started_at, ended_at, duration_seconds)
    values ('10000000-0000-0000-0000-000000000001', '${A}', now() - interval '20 min', now(), 1200);
  insert into public.medications (pet_id, owner_id, name, reminder_time)
    values ('10000000-0000-0000-0000-000000000001', '${A}', '舊版藥', '20:00');
  insert into public.media_assets (id, pet_id, owner_id, object_path, mime_type, size_bytes) values
    ('30000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', '${A}', '${A}/10000000-0000-0000-0000-000000000001/a.jpg', 'image/jpeg', 10),
    ('30000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001', '${B}', '${B}/20000000-0000-0000-0000-000000000001/b.jpg', 'image/jpeg', 10);`);
await db.exec(`insert into public.medication_logs (pet_id,owner_id,medication_id,dose_on,status)
 select pet_id,owner_id,id,'2026-10-28','taken' from public.medications;`);

await db.exec(patch);
await db.exec(patch); // must be re-runnable

const results = [];
const check = (name, ok, detail = '') => { results.push([name, ok]); console.log((ok ? 'ok   ' : 'FAIL ') + name + (detail ? ' — ' + detail : '')); };
const one = async (sql) => (await db.query(sql)).rows[0];
const rejects = async (sql) => { try { await db.exec(sql); return false; } catch { return true; } };

const walk = await one(`select activity_type, entry_mode, note from public.walk_sessions`);
check('existing walk rows read as walk/timer', walk.activity_type === 'walk' && walk.entry_mode === 'timer' && walk.note === '', JSON.stringify(walk));
const med = await one(`select id, repeat_kind, repeat_interval, alarm_offsets, dose from public.medications`);
check('existing medication gets daily / interval 1 / alarm {0}', med.repeat_kind === 'daily' && med.repeat_interval === 1 && JSON.stringify(med.alarm_offsets) === '[0]' && med.dose === '', JSON.stringify(med));
const legacy=await one(`select count(*)::int n from public.medication_logs where dose_time is null`);
check('existing daily logs preserved with unassigned time',legacy.n===1);
await db.exec(`insert into public.medication_logs (pet_id,owner_id,medication_id,dose_on,dose_time,status)
 select pet_id,owner_id,id,'2026-10-28',t::time,'taken' from public.medications cross join unnest(array['08:00','20:00']) t;`);
check('two dose times accepted alongside historical daily log',(await one(`select count(*)::int n from public.medication_logs`)).n===3);
check('duplicate dose time rejected',await rejects(`insert into public.medication_logs (pet_id,owner_id,medication_id,dose_on,dose_time,status) select pet_id,owner_id,id,'2026-10-28','08:00','taken' from public.medications`));
check('duplicate legacy daily log still rejected',await rejects(`insert into public.medication_logs (pet_id,owner_id,medication_id,dose_on,status) select pet_id,owner_id,id,'2026-10-28','taken' from public.medications`));
check('four daily times rejected',await rejects(`update public.medications set dose_times='{08:00,12:00,16:00,20:00}'`));
check('null dose time array element rejected',await rejects(`update public.medications set dose_times='{NULL}'`));
check('null alarm array element rejected',await rejects(`update public.medications set alarm_offsets='{NULL}'`));
check('weekly schedule needs start and weekdays',await rejects(`update public.medications set repeat_kind='weekly'`));
check('breed over 80 characters rejected',await rejects(`update public.pets set breed=repeat('x',81)`));
check('V2.4-style insert (no new columns) still works', !(await rejects(`insert into public.walk_sessions (pet_id, owner_id, started_at, ended_at, duration_seconds) values ('10000000-0000-0000-0000-000000000002', '${A}', now() - interval '5 min', now(), 300)`)));
check('activity type is restricted', await rejects(`update public.walk_sessions set activity_type = 'fly'`));
check('repeat kind is restricted', await rejects(`update public.medications set repeat_kind = 'hourly'`));
check('three alarms rejected', await rejects(`update public.medications set alarm_offsets = '{0,10,30}'`));
check('end before start rejected', await rejects(`update public.medications set start_on = '2026-11-10', end_on = '2026-11-01'`));
check('weekday 8 rejected', await rejects(`update public.medications set weekdays = '{1,8}'`));
check('bad microchip rejected', await rejects(`update public.pets set microchip_no = '12AB'`));
check('bad clinic phone rejected', await rejects(`insert into public.health_records (pet_id, owner_id, kind, occurred_on, note, clinic_phone) values ('10000000-0000-0000-0000-000000000001', '${A}', 'visit', '2026-10-01', 'x', 'call me')`));
check('valid schedule accepted', !(await rejects(`update public.medications set repeat_kind = 'weekly', weekdays = '{1,4}', dose_times = '{08:00,20:00}', alarm_offsets = '{0,10}', start_on = '2026-11-02', end_on = '2026-12-01', dose = '1 顆'`)));

check("avatar can't use another pet's photo", await rejects(`update public.pets set avatar_media_id = '30000000-0000-0000-0000-000000000001' where id = '10000000-0000-0000-0000-000000000002'`));
check("avatar can't use another user's photo", await rejects(`update public.pets set avatar_media_id = '30000000-0000-0000-0000-000000000002' where id = '10000000-0000-0000-0000-000000000001'`));
check('avatar with own photo accepted', !(await rejects(`update public.pets set avatar_media_id = '30000000-0000-0000-0000-000000000001' where id = '10000000-0000-0000-0000-000000000001'`)));
await db.exec(`delete from public.media_assets where id = '30000000-0000-0000-0000-000000000001'`);
const kept = await one(`select count(*)::int n, max(avatar_media_id::text) avatar, max(owner_id::text) owner from public.pets where id = '10000000-0000-0000-0000-000000000001'`);
check('deleting the photo keeps the pet and only clears the avatar', kept.n === 1 && kept.avatar === null && kept.owner === A, JSON.stringify(kept));

// RLS is unchanged: user B still cannot see or edit user A's pets through the new columns
await db.exec(`set role authenticated; select set_config('request.jwt.claim.sub', '${B}', false);`);
const visible = await one(`select count(*)::int n from public.pets`);
check('RLS: user B sees only their own pet', visible.n === 1, JSON.stringify(visible));
const upd = await db.query(`update public.pets set care_notes = 'hacked' where owner_id = '${A}' returning id`);
check("RLS: user B can't write user A's care notes", upd.rows.length === 0);
check('RLS: user B cannot read user A dose logs',(await one(`select count(*)::int n from public.medication_logs`)).n===0);
check('cross-owner medication log rejected',await rejects(`insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status)
 values ('20000000-0000-0000-0000-000000000001','${B}','${med.id}','2026-10-29','08:00','taken')`));
await db.exec(`reset role;`);

const failed = results.filter(([, ok]) => !ok);
console.log(`${results.length - failed.length}/${results.length} checks passed`);
await db.close();
process.exit(failed.length ? 1 : 0);

