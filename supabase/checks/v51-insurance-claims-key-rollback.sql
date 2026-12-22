-- 回復 v51：把檢查條件換回 v42 的十個鍵。已有雲端毛孩存了理賠時，這段會停止並保持原狀，不會刪資料。
-- 先看有幾隻：select count(*) from public.pets where profile_details ? 'claims';
begin;
do $$ begin
  if exists (select 1 from public.pets where profile_details ? 'claims') then raise exception 'v51 rollback: some pets already hold claims; nothing changed'; end if;
end $$;
alter table public.pets drop constraint if exists pets_profile_details_shape;
alter table public.pets add constraint pets_profile_details_shape check (
      jsonb_typeof(profile_details)='object' and octet_length(profile_details::text)<=65536
      and (profile_details - array['color','joined_label','memo','stopped_on','emergency','currency','age_estimate','memorial_words','supplies','care_profile'])='{}'::jsonb
      and (not(profile_details?'color') or profile_details->>'color' ~ '^#[0-9a-fA-F]{6}$')
      and (not(profile_details?'joined_label') or char_length(profile_details->>'joined_label') between 1 and 20)
      and (not(profile_details?'memo') or char_length(profile_details->>'memo')<=2000)
      and (profile_details->>'stopped_on' is null or (profile_details->>'stopped_on')::date between joined_on and current_date)
      and (not(profile_details?'emergency') or jsonb_typeof(profile_details->'emergency') in ('object','null'))
      and (not(profile_details?'currency') or profile_details->>'currency' in ('TWD','USD'))
      and (not(profile_details?'age_estimate') or jsonb_typeof(profile_details->'age_estimate') in ('object','null'))
      and (not(profile_details?'memorial_words') or (jsonb_typeof(profile_details->'memorial_words')='array' and jsonb_array_length(profile_details->'memorial_words')<=200))
      and (not(profile_details?'supplies') or (jsonb_typeof(profile_details->'supplies')='array' and jsonb_array_length(profile_details->'supplies')<=20))
      and (not(profile_details?'care_profile') or jsonb_typeof(profile_details->'care_profile')='object'));
commit;
