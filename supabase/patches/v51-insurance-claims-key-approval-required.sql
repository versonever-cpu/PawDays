-- PawDays v51：保險理賠可存到雲端（草案，2026-12-23）
-- 狀態：**未套用。要站長核准才能在正式庫執行。**
-- 問題：App 把理賠存在 pets.profile_details.claims，但 v42 的檢查條件 pets_profile_details_shape 沒有允許 claims 這個鍵，
--       所以雲端帳號存理賠會被資料庫拒絕（check violation）；本機試用不受影響。
-- 做法：只換掉這一條檢查條件。原本十個鍵的規則一字不改，多允許 claims：陣列、最多 40 件（App 的上限）、
--       每件是物件，id 是文字、amount 是數字。其他內容格式仍由 App 驗證，和 v42 的做法相同。
--       不改舊資料、不改 RLS、不新增欄位。整個毛孩資料仍以 65536 bytes 為限。
-- 保護：找不到 v42 的檢查條件、或它的允許清單和 v42 不同時，直接停止，不會蓋掉別人後來加的規則。可重複執行。
-- 測試：tests/check_claims_key_pglite.mjs（隔離資料庫）、tests/test_claims_cloud_refused.py（被拒時畫面不誤報）。
begin;
do $$ declare def text; begin
  select pg_get_constraintdef(oid) into def from pg_constraint where conrelid='public.pets'::regclass and conname='pets_profile_details_shape';
  if def is null then raise exception 'v51: pets_profile_details_shape (v42) is missing; nothing changed'; end if;
  if def like '%''claims''%' then return; end if;
  if (select array_agg(m[1] order by m[1]) from regexp_matches(substring(def from 'ARRAY\[(.*?)\]'),'''([a-z_]+)''','g') m)
     is distinct from array['age_estimate','care_profile','color','currency','emergency','joined_label','memo','memorial_words','stopped_on','supplies']
  then raise exception 'v51: the allowed keys differ from v42; nothing changed'; end if;
  alter table public.pets drop constraint pets_profile_details_shape;
  alter table public.pets add constraint pets_profile_details_shape check (
    jsonb_typeof(profile_details)='object' and octet_length(profile_details::text)<=65536
    and (profile_details - array['color','joined_label','memo','stopped_on','emergency','currency','age_estimate','memorial_words','supplies','care_profile','claims'])='{}'::jsonb
    and (not(profile_details?'color') or profile_details->>'color' ~ '^#[0-9a-fA-F]{6}$')
    and (not(profile_details?'joined_label') or char_length(profile_details->>'joined_label') between 1 and 20)
    and (not(profile_details?'memo') or char_length(profile_details->>'memo')<=2000)
    and (profile_details->>'stopped_on' is null or (profile_details->>'stopped_on')::date between joined_on and current_date)
    and (not(profile_details?'emergency') or jsonb_typeof(profile_details->'emergency') in ('object','null'))
    and (not(profile_details?'currency') or profile_details->>'currency' in ('TWD','USD'))
    and (not(profile_details?'age_estimate') or jsonb_typeof(profile_details->'age_estimate') in ('object','null'))
    and (not(profile_details?'memorial_words') or (jsonb_typeof(profile_details->'memorial_words')='array' and jsonb_array_length(profile_details->'memorial_words')<=200))
    and (not(profile_details?'supplies') or (jsonb_typeof(profile_details->'supplies')='array' and jsonb_array_length(profile_details->'supplies')<=20))
    and (not(profile_details?'care_profile') or jsonb_typeof(profile_details->'care_profile')='object')
    and (not(profile_details?'claims') or (jsonb_typeof(profile_details->'claims')='array' and jsonb_array_length(profile_details->'claims')<=40
      and jsonb_array_length(jsonb_path_query_array(profile_details->'claims','strict $[*] ? (@.type()=="object" && @.id.type()=="string" && @.amount.type()=="number")'))=jsonb_array_length(profile_details->'claims'))));
end $$;
commit;
