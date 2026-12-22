-- PawDays v40 一致備份快照｜回滾草稿（APPROVAL REQUIRED，只在持有人明確同意後於正式庫執行）
-- 只刪除 public.pawdays_backup_snapshot(uuid)。不碰任何資料表、v29 封存區或其他函式。
-- 影響：App 偵測不到快照函式時，若雲端已有封存資料，完整 ZIP 備份會停止（避免漏資料），
--       並且不允許新開啟「完成紀錄保留」。已封存的紀錄仍可在 App 內還原。
-- 測試：tests/check_archive_snapshot_pglite.mjs（套用→回滾→再套用，資料不變）。

begin;
do $pre$ begin
  raise notice 'PAWDAYS_V40_ROLLBACK installed=% archive_rows=%',
    to_regprocedure('public.pawdays_backup_snapshot(uuid)') is not null,
    case when to_regclass('public.record_archive') is null then 0 else (select count(*) from public.record_archive) end;
end $pre$;
drop function if exists public.pawdays_backup_snapshot(uuid);
commit;
