-- PawDays v37｜健康觀察附照片（雲端草稿，APPROVAL REQUIRED，尚未套用到正式資料庫）
-- 目的：media_assets 加上 observation_id，讓每筆日常觀察最多附 3 張照片（便便、皮膚、傷口給獸醫看）。
-- 本機試用版已可使用；雲端在套用本檔且 App 偵測到欄位前，不顯示選照片欄位。
-- 安全設計：
--   * (observation_id, pet_id) 外鍵指向 health_observations(id, pet_id)，照片不能掛到別隻毛孩的觀察。
--   * 刪除觀察時只把 observation_id 設為 null（ON DELETE SET NULL (observation_id)，PostgreSQL 15+），
--     照片原檔與相簿紀錄保留；不刪 Storage 物件。
--   * 每筆觀察最多 3 張，由觸發器檢查（併發插入以 advisory lock 排隊）。
--   * 不改任何 RLS 政策：既有 media_assets 政策照舊決定誰能新增／修改照片列。
-- 可重複執行。不搬動、不刪除既有資料。

begin;

alter table public.media_assets add column if not exists observation_id uuid;

do $$ begin
  if not exists (select 1 from pg_constraint where conname='health_observations_id_pet_uq') then
    alter table public.health_observations add constraint health_observations_id_pet_uq unique (id, pet_id);
  end if;
  if not exists (select 1 from pg_constraint where conname='media_observation_fk') then
    alter table public.media_assets add constraint media_observation_fk
      foreign key (observation_id, pet_id) references public.health_observations(id, pet_id)
      on update cascade on delete set null (observation_id);
  end if;
end $$;

create index if not exists media_assets_observation_idx on public.media_assets(observation_id, pet_id) where observation_id is not null;

create or replace function public.pawdays_media_observation_limit() returns trigger
language plpgsql set search_path = '' as $$
begin
  if new.observation_id is null then return new; end if;
  if tg_op = 'UPDATE' and old.observation_id is not distinct from new.observation_id then return new; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays-obs-photo:' || new.observation_id::text, 0));
  if (select count(*) from public.media_assets m where m.observation_id = new.observation_id and m.id <> new.id) >= 3 then
    raise exception 'observation photo limit reached' using errcode = 'check_violation';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_media_observation_limit() from public, anon, authenticated;

drop trigger if exists media_observation_limit on public.media_assets;
create trigger media_observation_limit before insert or update of observation_id on public.media_assets
  for each row execute function public.pawdays_media_observation_limit();

commit;

-- 回滾（rollback）：
-- begin;
-- drop trigger if exists media_observation_limit on public.media_assets;
-- drop function if exists public.pawdays_media_observation_limit();
-- drop index if exists public.media_assets_observation_idx;
-- alter table public.media_assets drop constraint if exists media_observation_fk;
-- alter table public.health_observations drop constraint if exists health_observations_id_pet_uq;
-- alter table public.media_assets drop column if exists observation_id;
-- commit;
