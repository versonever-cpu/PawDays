// Local check of supabase/patches/dose-actual-approval-required.sql. Does not touch production.
import { readFileSync } from 'node:fs';
import { PGlite } from '@electric-sql/pglite';

const root = new URL('..', import.meta.url);
const init = readFileSync(new URL('supabase/001_init.sql', root), 'utf8').replace(/create extension if not exists pgcrypto;/i, '');
const patch = readFileSync(new URL('supabase/patches/dose-actual-approval-required.sql', root), 'utf8');
if (/pawdays_pet_role|family_members|add column[^;]*recorded_by|create policy/i.test(patch)) throw Error('dose-actual patch must not add policies, family sharing, or recorded_by');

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
const A = '00000000-0000-0000-0000-00000000000a';
await db.exec(`insert into auth.users values ('${A}');
  insert into public.pets (id, owner_id, name, species, joined_on) values ('10000000-0000-0000-0000-000000000001','${A}','小黑','dog','2025-01-01');
  insert into public.medications (id, pet_id, owner_id, name, reminder_time) values ('11000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','${A}','舊藥','08:00');
  insert into public.medication_logs (pet_id, owner_id, medication_id, dose_on, status) values ('10000000-0000-0000-0000-000000000001','${A}','11000000-0000-0000-0000-000000000001','2026-10-28','taken');`);
const policiesBefore = (await db.query(`select count(*)::int n from pg_policies where tablename='medication_logs'`)).rows[0].n;
await db.exec(patch);
await db.exec(patch);
const check = (name, ok, detail='') => { if (!ok) { console.error('FAIL', name, detail); process.exitCode = 1; } else console.log('ok  ', name); };
const rejects = async sql => { try { await db.exec(sql); return false; } catch { return true; } };
check('existing taken row kept', (await db.query(`select status, actual_time from public.medication_logs`)).rows[0].status==='taken');
check('policies unchanged', (await db.query(`select count(*)::int n from pg_policies where tablename='medication_logs'`)).rows[0].n===policiesBefore && policiesBefore===4);
await db.exec(`insert into public.medication_logs (pet_id, owner_id, medication_id, dose_on, status, actual_time, actual_note)
  values ('10000000-0000-0000-0000-000000000001','${A}','11000000-0000-0000-0000-000000000001','2026-10-29','delayed','09:40','晚一點')`);
check('delayed actual time stored', (await db.query(`select status, to_char(actual_time,'HH24:MI') t, actual_note from public.medication_logs where dose_on='2026-10-29'`)).rows[0].t==='09:40');
check('unknown status rejected', await rejects(`insert into public.medication_logs (pet_id, owner_id, medication_id, dose_on, status) values ('10000000-0000-0000-0000-000000000001','${A}','11000000-0000-0000-0000-000000000001','2026-10-27','maybe')`));
check('skipped with a clock rejected', await rejects(`insert into public.medication_logs (pet_id, owner_id, medication_id, dose_on, status, actual_time) values ('10000000-0000-0000-0000-000000000001','${A}','11000000-0000-0000-0000-000000000001','2026-10-26','skipped','08:00')`));
check('long note rejected', await rejects(`insert into public.medication_logs (pet_id, owner_id, medication_id, dose_on, status, actual_note) values ('10000000-0000-0000-0000-000000000001','${A}','11000000-0000-0000-0000-000000000001','2026-10-25','taken',repeat('註',201))`));
check('no family-sharing function added', (await db.query(`select count(*)::int n from pg_proc where proname='pawdays_pet_role'`)).rows[0].n===0);
if (process.exitCode) process.exit(process.exitCode);
console.log('PASS dose actual schema');
