-- PawDays v38｜家人共享相關外鍵索引（雲端草稿，APPROVAL REQUIRED，尚未套用）
-- 來源：v28 套用後 Supabase 效能建議列出「外鍵沒有索引」（recorded_by、pet_invites.used_by）。
-- 影響：目前資料量很小，沒有實際效能問題；刪除帳號時 ON DELETE SET NULL 需要掃描這些欄位，資料變多後才有感。
-- 只新增索引，不改資料、不改政策。可重複執行。
begin;
create index if not exists diary_entries_recorded_by_idx on public.diary_entries(recorded_by) where recorded_by is not null;
create index if not exists health_records_recorded_by_idx on public.health_records(recorded_by) where recorded_by is not null;
create index if not exists medication_logs_recorded_by_idx on public.medication_logs(recorded_by) where recorded_by is not null;
create index if not exists walk_sessions_recorded_by_idx on public.walk_sessions(recorded_by) where recorded_by is not null;
create index if not exists media_assets_recorded_by_idx on public.media_assets(recorded_by) where recorded_by is not null;
create index if not exists pet_invites_used_by_idx on public.pet_invites(used_by) where used_by is not null;
commit;

-- 回滾（rollback）：
-- begin;
-- drop index if exists public.diary_entries_recorded_by_idx;
-- drop index if exists public.health_records_recorded_by_idx;
-- drop index if exists public.medication_logs_recorded_by_idx;
-- drop index if exists public.walk_sessions_recorded_by_idx;
-- drop index if exists public.media_assets_recorded_by_idx;
-- drop index if exists public.pet_invites_used_by_idx;
-- commit;
