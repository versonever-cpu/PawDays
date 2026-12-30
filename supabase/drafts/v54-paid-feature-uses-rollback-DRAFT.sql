-- v54 回滾（只在站長要求時執行）。會刪除免費次數紀錄；臨時照顧者的授權與稽核都保留。
begin;
drop trigger if exists pet_sitter_grants_plan_accept on public.pet_sitter_grants;
drop trigger if exists pet_sitter_grants_plan_insert on public.pet_sitter_grants;
drop function if exists public.pawdays_sitter_plan_accept();
drop function if exists public.pawdays_sitter_plan_insert();
drop function if exists public.pawdays_use_vet_report(uuid, date, date);
drop function if exists public.pawdays_my_paid_features();
drop table if exists public.paid_feature_uses;
notify pgrst, 'reload schema';
commit;
