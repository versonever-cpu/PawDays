-- PawDays v42：毛孩資料延伸欄位可存到雲端（Claude，2026-11-09）
-- 狀態：**已於 2026-11-10 套用到正式庫**（站長要求「修正照護檔案無法儲存的問題」；Claude 以 migration v42_pet_profile_keys 套用，
--       之後唯讀查 pg_constraint 確認 pets_profile_details_shape 已生效、舊的四鍵檢查已移除）。檔名保留原樣方便對照，不要再重跑。
-- 問題：正式庫 pets 的檢查條件（pet-profile-details.sql）只允許 profile_details 有 color、joined_label、memo、stopped_on 四個鍵。
--       App 之後新增的 emergency（緊急資訊）、currency（基金幣別）、age_estimate（估計年齡）、memorial_words（想說的話）、
--       supplies（用品補貨）、care_profile（照護檔案）在雲端帳號保存時都會被資料庫拒絕（check violation），本機試用模式不受影響。
-- 做法：只換掉這一條檢查條件，原本四個鍵的規則一字不改；新增五個鍵只檢查型別與大小，內容格式仍由 App 驗證。
--       不改任何舊資料、不改 RLS、不新增欄位。回復：supabase/checks/v42-pet-profile-keys-rollback.sql。
-- 測試：tests/check_pet_profile_keys_pglite.mjs。
begin;
do $$ declare c record; begin
  for c in select conname from pg_constraint where conrelid='public.pets'::regclass and contype='c'
           and pg_get_constraintdef(oid) ilike '%profile_details%' and conname<>'pets_profile_details_shape' loop
    execute format('alter table public.pets drop constraint %I', c.conname);
  end loop;
  if not exists (select 1 from pg_constraint where conrelid='public.pets'::regclass and conname='pets_profile_details_shape') then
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
  end if;
end $$;
commit;
