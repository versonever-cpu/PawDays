-- v43 回滾（只在站長要求時執行）。恢復 v28 的接受邀請（15 位、不檢查毛孩數），移除異動紀錄與上限觸發器。
-- 注意：pet_member_events 的異動紀錄會一起刪掉。
begin;
drop trigger if exists pets_quota_guard on public.pets;
drop function if exists public.pawdays_pets_quota_guard();
drop trigger if exists pet_members_event_log on public.pet_members;
drop function if exists public.pawdays_member_event_log();
drop function if exists pawdays_private.prune_pet_invites();
drop table if exists public.pet_member_events;
create or replace function public.pawdays_accept_invite(invite_code text, member_name text default '')
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  inv public.pet_invites%rowtype;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) < 22 or char_length(invite_code) > 128 then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  select * into inv from public.pet_invites
    where code_hash = encode(pg_catalog.sha256(convert_to(invite_code, 'UTF8')), 'hex')
    for update;
  if not found or inv.used_at is not null or inv.expires_at < now() then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if inv.owner_id = me then raise exception 'owner cannot join own pet' using errcode = '22023'; end if;
  if (select count(*) from public.pet_members where pet_id = inv.pet_id) >= 15 then
    raise exception 'member limit reached' using errcode = '22023';
  end if;
  insert into public.pet_members(pet_id, owner_id, member_id, display_name)
    values (inv.pet_id, inv.owner_id, me, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do nothing;
  update public.pet_invites set used_at = now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;
drop function if exists public.pawdays_pet_count(uuid);
drop function if exists public.pawdays_pet_quota();
commit;
