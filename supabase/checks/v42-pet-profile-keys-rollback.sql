-- 回復 v42：先確認沒有雲端毛孩用到新增的五個鍵，否則回復會失敗（不會刪資料）。
-- select count(*) from public.pets where profile_details ?| array['emergency','currency','age_estimate','memorial_words','supplies','care_profile'];
begin;
alter table public.pets drop constraint if exists pets_profile_details_shape;
alter table public.pets add constraint pets_check check (jsonb_typeof(profile_details)='object' and octet_length(profile_details::text)<=5000 and (profile_details - array['color','joined_label','memo','stopped_on'])='{}'::jsonb and (not(profile_details?'color') or profile_details->>'color' ~ '^#[0-9a-fA-F]{6}$') and (not(profile_details?'joined_label') or char_length(profile_details->>'joined_label') between 1 and 20) and (not(profile_details?'memo') or char_length(profile_details->>'memo')<=2000) and (profile_details->>'stopped_on' is null or (profile_details->>'stopped_on')::date between joined_on and current_date));
commit;
