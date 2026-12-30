-- PawDays v50｜移交主照顧者只記一筆「移交」（Verso 2026-12-22 決定；工作板 6325 待決 3 選 B）。
-- 尚未套用。套用到正式庫前需要 Verso 另行核准。只在隔離資料庫、假帳號測過。
-- 建立在 v28＋v43 之上，排在 v49 之後（不依賴 v47b、v49）。只換兩個函式，不改表、不改權限、不改既有紀錄，可重複執行。
-- 現況：移交會先把接手的人從家人名單刪掉，觸發器因此多記一筆「移除」。
-- 改後：同一個交易裡只留「移交」，owner_id 是新主照顧者，member_id 與 actor_id 是原主照顧者。一般移除、退出、加入、改權限照舊。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 正式庫的函式若和 repo 的 v28／v43 不同（忽略空白），就停下來，不覆蓋別人的修改。
do $pre$
declare bad text;
begin
  select string_agg(w.name, ', ') into bad
    from (values ('pawdays_transfer_pet(uuid,uuid)', array['4b160173e0c7ee5325b3d6e2edcaf9f9', 'fb8d4f7d2d949834f173ee66af95ff9d']),
                 ('pawdays_member_event_log()', array['e51eaaacf9ceda210f1e8fac3cbb1f03', '7c76424277e9dba3d9b31af869c7e2f7'])) w(name, known)
    left join pg_proc p on p.oid = to_regprocedure('public.' || w.name)
   where p.oid is null or md5(regexp_replace(p.prosrc, '\s+', '', 'g')) <> all (w.known);
  if bad is not null then raise exception 'v50 pre-check: unexpected function body: %', bad; end if;
end $pre$;

create or replace function public.pawdays_member_event_log()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare
  areas text[] := array['can_diary', 'can_observe', 'can_dose', 'can_health', 'can_activity'];
  a text; changed jsonb := '{}'::jsonb; o jsonb; n jsonb;
  uid uuid := (select auth.uid());
begin
  if tg_op = 'INSERT' then
    insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
    values (new.pet_id, new.owner_id, new.member_id, uid,
            -- 邀請加入時五個開關全關；移交時原主照顧者以「全部開啟」加入，用這點區分
            case when new.can_diary and new.can_observe and new.can_dose and new.can_health and new.can_activity
                 then 'transferred' else 'joined' end);
    return new;
  elsif tg_op = 'UPDATE' then
    o := to_jsonb(old); n := to_jsonb(new);
    foreach a in array areas loop
      if o -> a is distinct from n -> a then changed := changed || jsonb_build_object(a, n -> a); end if;
    end loop;
    if changed <> '{}'::jsonb then
      insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind, detail)
      values (new.pet_id, new.owner_id, new.member_id, uid, 'permissions', changed);
    end if;
    return new;
  else
    -- 毛孩整個被刪除時（cascade）不記錄，紀錄會跟著毛孩一起刪
    -- v50：移交時由 INSERT 那一筆記「移交」，這裡不再多記「移除」
    if coalesce(current_setting('pawdays.transfer', true), '') <> old.pet_id::text || ':' || old.member_id::text
       and exists (select 1 from public.pets p where p.id = old.pet_id) then
      insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
      values (old.pet_id, old.owner_id, old.member_id, uid,
              case when uid = old.member_id then 'left' else 'removed' end);
    end if;
    return old;
  end if;
end $$;
revoke all on function public.pawdays_member_event_log() from public, anon, authenticated;

create or replace function public.pawdays_transfer_pet(target_pet uuid, new_owner uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  pet public.pets%rowtype;
  avatar uuid;
  arch jsonb;
  has_docs boolean := false;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select * into pet from public.pets where id = target_pet and owner_id = me for update;
  if not found then raise exception 'not the owner' using errcode = '42501'; end if;
  if new_owner is null or new_owner = me
     or not exists (select 1 from public.pet_members where pet_id = target_pet and member_id = new_owner) then
    raise exception 'new owner must be a current member' using errcode = '22023';
  end if;
  avatar := pet.avatar_media_id;
  update public.pets set avatar_media_id = null where id = target_pet;
  -- archive rows keep a snapshot that names the owner; move them by delete + re-insert
  if to_regclass('public.pet_documents') is not null then
    execute 'select exists (select 1 from public.pet_documents where pet_id = $1)' into has_docs using target_pet;
    if has_docs then raise exception 'move or delete the pet documents first' using errcode = '22023'; end if;
  end if;
  if to_regclass('public.record_archive') is not null then
    execute 'select jsonb_agg(to_jsonb(a)) from public.record_archive a where a.pet_id = $1' into arch using target_pet;
    execute 'delete from public.record_archive where pet_id = $1' using target_pet;
  end if;
  -- pet groups belong to one account: the pet leaves the old owner's groups
  if to_regclass('public.pet_group_members') is not null then
    execute 'delete from public.pet_group_members where pet_id = $1' using target_pet;
  end if;
  delete from public.pet_invites where pet_id = target_pet;
  -- v50：接手的人從家人名單移出屬於移交的一部分，不另記「移除」；記號只在這個交易裡有效，刪完立刻清掉
  perform set_config('pawdays.transfer', target_pet::text || ':' || new_owner::text, true);
  delete from public.pet_members where pet_id = target_pet and member_id = new_owner;
  perform set_config('pawdays.transfer', '', true);
  update public.pets set owner_id = new_owner where id = target_pet;   -- cascades to every pet table
  insert into public.pet_members(pet_id, owner_id, member_id, can_diary, can_observe, can_dose, can_health, can_activity)
    values (target_pet, new_owner, me, true, true, true, true, true);
  if arch is not null then
    execute $q$insert into public.record_archive(source_table, id, pet_id, owner_id, record_on, row_data, archived_at, run_id, purge_after, restored_at)
      select r.source_table, r.id, r.pet_id, $2, r.record_on, jsonb_set(r.row_data, '{owner_id}', to_jsonb($2::text)),
             r.archived_at, r.run_id, r.purge_after, r.restored_at
        from jsonb_populate_recordset(null::public.record_archive, $1) r$q$ using arch, new_owner;
  end if;
  update public.pets set avatar_media_id = avatar where id = target_pet;
end $$;
revoke all on function public.pawdays_transfer_pet(uuid, uuid) from public, anon;
grant execute on function public.pawdays_transfer_pet(uuid, uuid) to authenticated;
commit;

-- 回滾（恢復 v28／v43 原本的兩個函式，不改紀錄；只在核准後執行）：去掉每行開頭的「-- 」再跑。
-- ROLLBACK BEGIN
-- begin;
-- create or replace function public.pawdays_member_event_log()
-- returns trigger language plpgsql security definer set search_path = ''
-- as $$
-- declare
--   areas text[] := array['can_diary', 'can_observe', 'can_dose', 'can_health', 'can_activity'];
--   a text; changed jsonb := '{}'::jsonb; o jsonb; n jsonb;
--   uid uuid := (select auth.uid());
-- begin
--   if tg_op = 'INSERT' then
--     insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
--     values (new.pet_id, new.owner_id, new.member_id, uid,
--             -- 邀請加入時五個開關全關；移交時原主照顧者以「全部開啟」加入，用這點區分
--             case when new.can_diary and new.can_observe and new.can_dose and new.can_health and new.can_activity
--                  then 'transferred' else 'joined' end);
--     return new;
--   elsif tg_op = 'UPDATE' then
--     o := to_jsonb(old); n := to_jsonb(new);
--     foreach a in array areas loop
--       if o -> a is distinct from n -> a then changed := changed || jsonb_build_object(a, n -> a); end if;
--     end loop;
--     if changed <> '{}'::jsonb then
--       insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind, detail)
--       values (new.pet_id, new.owner_id, new.member_id, uid, 'permissions', changed);
--     end if;
--     return new;
--   else
--     -- 毛孩整個被刪除時（cascade）不記錄，紀錄會跟著毛孩一起刪
--     if exists (select 1 from public.pets p where p.id = old.pet_id) then
--       insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
--       values (old.pet_id, old.owner_id, old.member_id, uid,
--               case when uid = old.member_id then 'left' else 'removed' end);
--     end if;
--     return old;
--   end if;
-- end $$;
-- create or replace function public.pawdays_transfer_pet(target_pet uuid, new_owner uuid)
-- returns void language plpgsql volatile security definer set search_path = ''
-- as $$
-- declare
--   me uuid := (select auth.uid());
--   pet public.pets%rowtype;
--   avatar uuid;
--   arch jsonb;
--   has_docs boolean := false;
-- begin
--   if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
--   select * into pet from public.pets where id = target_pet and owner_id = me for update;
--   if not found then raise exception 'not the owner' using errcode = '42501'; end if;
--   if new_owner is null or new_owner = me
--      or not exists (select 1 from public.pet_members where pet_id = target_pet and member_id = new_owner) then
--     raise exception 'new owner must be a current member' using errcode = '22023';
--   end if;
--   avatar := pet.avatar_media_id;
--   update public.pets set avatar_media_id = null where id = target_pet;
--   -- archive rows keep a snapshot that names the owner; move them by delete + re-insert
--   if to_regclass('public.pet_documents') is not null then
--     execute 'select exists (select 1 from public.pet_documents where pet_id = $1)' into has_docs using target_pet;
--     if has_docs then raise exception 'move or delete the pet documents first' using errcode = '22023'; end if;
--   end if;
--   if to_regclass('public.record_archive') is not null then
--     execute 'select jsonb_agg(to_jsonb(a)) from public.record_archive a where a.pet_id = $1' into arch using target_pet;
--     execute 'delete from public.record_archive where pet_id = $1' using target_pet;
--   end if;
--   -- pet groups belong to one account: the pet leaves the old owner's groups
--   if to_regclass('public.pet_group_members') is not null then
--     execute 'delete from public.pet_group_members where pet_id = $1' using target_pet;
--   end if;
--   delete from public.pet_invites where pet_id = target_pet;
--   delete from public.pet_members where pet_id = target_pet and member_id = new_owner;
--   update public.pets set owner_id = new_owner where id = target_pet;   -- cascades to every pet table
--   insert into public.pet_members(pet_id, owner_id, member_id, can_diary, can_observe, can_dose, can_health, can_activity)
--     values (target_pet, new_owner, me, true, true, true, true, true);
--   if arch is not null then
--     execute $q$insert into public.record_archive(source_table, id, pet_id, owner_id, record_on, row_data, archived_at, run_id, purge_after, restored_at)
--       select r.source_table, r.id, r.pet_id, $2, r.record_on, jsonb_set(r.row_data, '{owner_id}', to_jsonb($2::text)),
--              r.archived_at, r.run_id, r.purge_after, r.restored_at
--         from jsonb_populate_recordset(null::public.record_archive, $1) r$q$ using arch, new_owner;
--   end if;
--   update public.pets set avatar_media_id = avatar where id = target_pet;
-- end $$;
-- commit;
-- ROLLBACK END
