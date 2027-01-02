-- PD-103 回滾（只在站長要求時執行）。會刪除所有臨時保姆授權與稽核紀錄；保姆回報過的 medication_logs 會保留。
begin;
drop function if exists public.pawdays_sitter_check(uuid, uuid, text, text, uuid, date, time, boolean);
drop function if exists public.pawdays_sitter_card(uuid);
drop function if exists public.pawdays_sitter_mine();
drop function if exists public.pawdays_sitter_revoke(uuid, text);
drop function if exists public.pawdays_sitter_accept(text, text, text);
drop function if exists public.pawdays_sitter_invite(uuid, text, integer, timestamptz, text);
drop table if exists public.pet_sitter_events;
drop table if exists public.pet_sitter_grants;
drop function if exists public.pawdays_sitter_handover_guard();
drop function if exists public.pawdays_sitter_event_guard();
drop function if exists pawdays_private.sitter_now();
notify pgrst, 'reload schema';
commit;
