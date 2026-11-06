# PawDays｜Supabase 正式庫唯讀顧問與函式邊界核查（2026-11-07）

## 操作範圍
只呼叫 Supabase 專案內建顧問（security/performance）及唯讀系統目錄 SELECT（pg_proc / pg_namespace / pg_get_functiondef / has_function_privilege）。**沒有修改表、資料、Auth 設定、權限、資料列、RLS 或 migration；沒有查詢真實使用者紀錄。** 本文件為顧問結果與手動原始碼比對，不等同兩帳號實際攻擊測試。

## Security Advisor：6 個 WARN（五個函式、一個 Auth 配置）
1. `public.pawdays_accept_invite(invite_code,member_name)`：security definer、signed-in 可執行，anon 不可；函式先驗證 auth.uid，再檢查邀請碼雜湊、有效期、是否已使用、不可加入自己的毛孩及成員數上限。是加入邀請需要的有權操作。
2. `public.pawdays_pet_can(target_pet,area)`：只以 auth.uid 所有權或具有該 area 權限的 pet_members 返回布林值；unknown area 為 false。signed-in 可執行、anon 不可。
3. `public.pawdays_pet_owner(target_pet)`：只在呼叫者為飼主或成員時返回 owner_id；非成員看不到。signed-in 可執行、anon 不可。
4. `public.pawdays_pet_role(target_pet)`：只按 auth.uid 對目標毛孩的所有權或會員身分返回 owner/member；signed-in 可執行、anon 不可。
5. `public.pawdays_transfer_pet(target_pet,new_owner)`：先驗證登入且呼叫者是目前飼主，再確認 new_owner 是現有成員且不同於本人，才執行資料異動。會牽涉 archive、群組、邀請、頭像與共享身分，因此**禁止未經獨立驗證就改動或撤銷**。signed-in 可執行、anon 不可。

上述五函式都是 postgres 所有的 SECURITY DEFINER、`search_path=''`、authenticated EXECUTE=true、anon EXECUTE=false。Security Advisor 所報的是**高權限函式對 signed-in 開放的設計風險提示**，經函式本文核對均有身份/所有權範圍限制；**不等同已證實漏洞**。如需調整，先以兩個隔離測試帳號測 owner、member、被移除、完全陌生第三人、錯誤邀請、重用邀請和轉讓邊界，並維持原有 RLS 行為。

6. Supabase Auth 的 **Leaked Password Protection Disabled** 警告仍在。尚未核對此配置的計費限制、目前 Google/Email 登入優先序與開啟對測試帳號的影響，故未直接更動設定。參考 [官方說明](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)。

安全提醒參照 [Supabase Database Advisor 0029](https://supabase.com/docs/guides/database/database-linter?lint=0029_authenticated_security_definer_function_executable)。

## Performance Advisor
- 14 個 foreign key 覆蓋索引警告（INFO），包含 diary、health、fund、walk、medication、care_routines、media_assets、record_archive、pet_members、invites 等；未等同資料洩漏，但資料量成長後可能造成刪除／查詢負擔。應先檢查現有複合索引與執行計畫，再在測試 DB 產生 additive migration。**本輪未套用 SQL。**
- 9 個 unused index 提示（INFO）：低流量或測試版不常使用的索引可能被標示未使用，**不得據此直接刪索引**。
- 28 個 multiple permissive policies 警告：家人共享與飼主權限採多條 OR 類型 permissive RLS，屬效能提醒；合併政策會影響授權語義，必須先通過雙帳號/多角色反例測試。
- 此次顧問取樣時間：2026-11-07 台灣時間 03:10 左右（Supabase 原始顧問 observed_at 2026-11-06T19:10Z）。

## 待驗證的安全邊界
- 由 member → revoked member 時既有 CDN 簽名 URL 在到期前可能仍可用；依歷史測試記錄該窗口約數分鐘，不能承諾即時銷毀所有先前已開啟的 URL。
- Auth 兩測試帳號重新驗證 Google OAuth/Email、跨帳戶連結、Storage 路徑猜測、簽名 URL 及權限轉讓，均需要當次可用的測試憑證和正式流程確認。
- 不呼叫具副作用的 `pawdays_accept_invite`、`pawdays_transfer_pet` 測試正式資料。涉及設定更新須另行取得核准。

判定：本輪只發現**需評估的安全與效能警告**；未確認新的資料隔離漏洞。保留原有保護措施，不作破壞性簡化。
