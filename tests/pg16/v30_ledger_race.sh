#!/usr/bin/env bash
# v30 offline op ledger: real two-connection races on a scratch local PostgreSQL 16 (never Supabase).
# Needs a running local cluster: PGHOST (socket dir) and PGPORT, superuser "postgres", trust auth.
#   initdb -A trust -U postgres -D /tmp/pgmvcc && pg_ctl -D /tmp/pgmvcc -o "-p 55432 -k /tmp/pgmvcc -c listen_addresses=" start
#   PGHOST=/tmp/pgmvcc PGPORT=55432 bash tests/pg16/v30_ledger_race.sh
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd); export PGHOST=${PGHOST:-/tmp/pgmvcc} PGPORT=${PGPORT:-55432}
W=$(mktemp -d)
q(){ psql -X -q -v ON_ERROR_STOP=1 -U postgres -d v30race "$@"; }
psql -X -q -U postgres -c "drop database if exists v30race" -c "create database v30race"
q <<SQL
do \$\$begin if not exists(select 1 from pg_roles where rolname='anon') then create role anon nologin; end if; if not exists(select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if; end\$\$;
create schema auth; create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as \$\$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid\$\$;
grant usage on schema auth to anon,authenticated; grant execute on function auth.uid() to anon,authenticated;
create schema storage; create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid); alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as \$\$select string_to_array(name,'/')\$\$;
alter default privileges in schema public grant all on tables to anon, authenticated;
SQL
sed 's/create extension if not exists pgcrypto;//I' "$R/supabase/001_init.sql" | q
for p in v25-features-approval-required v261-observations-approval-required v30-offline-op-ledger-approval-required; do q -f "$R/supabase/patches/$p.sql"; done
A=00000000-0000-0000-0000-00000000000a; P=10000000-0000-0000-0000-000000000001; D=60000000-0000-0000-0000-000000000001
q -c "insert into auth.users values('$A'); insert into public.pets(id,owner_id,name,species,joined_on) values('$P','$A','測試狗','dog','2025-01-01');"
AS="set role authenticated; select set_config('request.jwt.claim.sub','$A',false);"
ROW="{\"id\":\"$D\",\"pet_id\":\"$P\",\"occurred_on\":\"2026-10-29\",\"mood\":\"happy\",\"note\":\"同時送出\"}"
O=90000000-0000-0000-0000-000000000001
# Race 1: the same op id from two connections while the first transaction is still open.
( q -tA <<SQL >"$W/s1" 2>&1 ) &
$AS begin; select public.pawdays_apply_op('$O','diary_entries','insert','$ROW'::jsonb)->>'status'; select pg_sleep(3); commit;
SQL
sleep 1
( q -tA <<SQL >"$W/s2" 2>&1 || echo "ERROR-EXIT" >>"$W/s2" ) &
$AS select public.pawdays_apply_op('$O','diary_entries','insert','$ROW'::jsonb)->>'status';
SQL
wait
RETRY=$(q -tA -c "$AS select (public.pawdays_apply_op('$O','diary_entries','insert','$ROW'::jsonb))->>'replayed'" | tail -1)
ROWS=$(q -tA -c "select count(*) from public.diary_entries where id='$D'"); LEDGER=$(q -tA -c "select count(*) from public.client_operations where op_id='$O'")
echo "race1 session1: $(grep -v '^$' "$W/s1" | tr '\n' ' ')"
echo "race1 session2: $(grep -v '^$' "$W/s2" | tr '\n' ' ' | cut -c1-160)"
echo "race1 after retry: replayed=$RETRY diary_rows=$ROWS ledger_rows=$LEDGER"
[ "$ROWS" = 1 ] && [ "$LEDGER" = 1 ] && [ "$RETRY" = true ] && grep -q "ERROR" "$W/s2" || { echo "FAIL race1"; exit 1; }
# Race 2: two different op ids update the same row from the same base; exactly one may win.
BASE=$(q -tA -c "select to_jsonb(d) from public.diary_entries d where id='$D'")
U1=90000000-0000-0000-0000-000000000011; U2=90000000-0000-0000-0000-000000000012
( q -tA <<SQL >"$W/u1" 2>&1 ) &
$AS begin; select public.pawdays_apply_op('$U1','diary_entries','update','{"id":"$D","note":"手機A"}'::jsonb,'$BASE'::jsonb)->>'status'; select pg_sleep(3); commit;
SQL
sleep 1
( q -tA <<SQL >"$W/u2" 2>&1 ) &
$AS select (public.pawdays_apply_op('$U2','diary_entries','update','{"id":"$D","note":"手機B"}'::jsonb,'$BASE'::jsonb))->>'reason';
SQL
wait
NOTE=$(q -tA -c "select note from public.diary_entries where id='$D'")
echo "race2 session1: $(grep -v '^$' "$W/u1" | tr '\n' ' ')  session2 reason: $(grep -v '^$' "$W/u2" | tr '\n' ' ')  final note: $NOTE"
grep -q applied "$W/u1" && grep -q changed_elsewhere "$W/u2" && [ "$NOTE" = 手機A ] || { echo "FAIL race2"; exit 1; }
# Forgery through a real authenticated connection (not superuser).
if q -c "$AS insert into public.client_operations(owner_id,op_id,target_table,target_id,op,payload_md5,status,result) values('$A','90000000-0000-0000-0000-0000000000ff','diary_entries','$D','insert','00000000000000000000000000000000','applied','{}')" 2>/dev/null; then echo "FAIL forged insert accepted"; exit 1; fi
q -tA -c "$AS delete from public.client_operations" >/dev/null 2>&1 || true
[ "$(q -tA -c "select count(*) from public.client_operations")" = 3 ] || { echo "FAIL ledger rows changed by direct delete"; exit 1; }
echo "forgery: direct insert refused, direct delete removed nothing"
psql -X -q -U postgres -c "drop database v30race"; rm -rf "$W"
echo "PASS v30 ledger two-connection races on PostgreSQL $(psql -X -tA -U postgres -c 'show server_version')"
