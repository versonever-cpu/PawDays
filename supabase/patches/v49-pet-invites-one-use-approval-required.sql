-- PawDays v49｜邀請只能用一次、最長 7 天（決策 id134：已用邀請不可逆，要再邀請就撤銷後重發；工作板 2915）。
-- 尚未套用。套用到正式庫前需要 Verso 另行核准。只在隔離的 PGlite、假帳號測過。
-- 建立在 v28＋v43 之上；不改既有資料，可重複執行。
-- 補三個缺口（tests/check_family_invites_pglite.mjs 可重現）：
--   1. 主照顧者能把 used_at 改回 null，舊連結又能用。
--   2. 主照顧者能刪掉已用的邀請，再用同一個碼重新建立。
--   3. 建立邀請時可以自填未來的 created_at，繞過 7 天上限。
-- App 不受影響：App 只新增 pet_id、code_hash、expires_at，也只取消還沒用過的邀請。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

revoke all on public.pet_invites from public, anon;
revoke insert, update, truncate, references, trigger on public.pet_invites from authenticated;
grant select, delete on public.pet_invites to authenticated;
grant insert (id, pet_id, owner_id, code_hash, expires_at) on public.pet_invites to authenticated;

-- 原本一條「主照顧者全部可做」拆成三條；刪除只限還沒用過的邀請。
drop policy if exists pet_invites_owner on public.pet_invites;
create policy pet_invites_owner on public.pet_invites for select to authenticated
  using (owner_id = (select auth.uid()));
drop policy if exists pet_invites_owner_insert on public.pet_invites;
create policy pet_invites_owner_insert on public.pet_invites for insert to authenticated
  with check (owner_id = (select auth.uid()) and used_at is null and used_by is null);
drop policy if exists pet_invites_owner_cancel on public.pet_invites;
create policy pet_invites_owner_cancel on public.pet_invites for delete to authenticated
  using (owner_id = (select auth.uid()) and used_at is null);

-- 第二層：任何角色都不能把已用的邀請改回未用。加入者刪除帳號時 used_by 變空白仍然允許。
create or replace function public.pawdays_pet_invites_guard()
returns trigger language plpgsql set search_path = ''
as $$
begin
  if old.used_at is not null and new.used_at is distinct from old.used_at then
    raise exception 'pet_invites: a used invite cannot be reopened' using errcode = '42501';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_pet_invites_guard() from public, anon, authenticated;
drop trigger if exists pet_invites_guard on public.pet_invites;
create trigger pet_invites_guard before update on public.pet_invites
  for each row execute function public.pawdays_pet_invites_guard();
commit;

-- 回滾（會重新打開上面三個缺口，只在核准後執行）：去掉每行開頭的「-- 」再跑。
-- ROLLBACK BEGIN
-- begin;
-- drop trigger if exists pet_invites_guard on public.pet_invites;
-- drop function if exists public.pawdays_pet_invites_guard();
-- drop policy if exists pet_invites_owner_cancel on public.pet_invites;
-- drop policy if exists pet_invites_owner_insert on public.pet_invites;
-- drop policy if exists pet_invites_owner on public.pet_invites;
-- create policy pet_invites_owner on public.pet_invites for all to authenticated
--   using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()) and used_at is null and used_by is null);
-- revoke insert on public.pet_invites from authenticated;
-- grant select, insert, delete on public.pet_invites to authenticated;
-- commit;
-- ROLLBACK END
