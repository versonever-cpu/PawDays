# PawsDays｜低成本 Google／Apple／Email 註冊、登入、帳號綁定（2026-10-28）

## 決策

**先用 Google Sign-in 的瀏覽器直接回傳 ID Token，再由現有 Supabase Auth 核發 session。** 不新增登入寄信成本、不把帳號存放另一套資料庫、不跳往目前錯誤的 V2.1 正式站。Apple ID 與 Email 六位數登入保留架構但未啟用。

| 方法 | 必要外部準備 | 額外寄信成本 | PawsDays 現況 |
|---|---|---|---|
| Google Identity Services（GIS）官方按鈕 | Google Cloud OAuth Web Client ID + Supabase Google Provider | 每次登入不需 Email | 前端／Mock 測試已實作；2026-10-28 唯讀設定回報 Provider 尚未開啟 |
| Apple ID 網頁 Sign in with Apple | Apple Developer Program、App ID、Services ID、Supabase Apple Provider | 每次登入不需 Email | 尚未實作；Apple Developer Program 標準年費 US$99，個別地區以 Apple 實際收費為準 |
| Email 六位數 OTP | 已能自訂 Email Template 的寄信服務（新建 Supabase Free 預設寄信限制） | 依提供商／免費額度 | 前端已實作，`emailOtpEnabled:false`，不能誤稱可寄碼 |
| Email/password | 用戶端密碼登入、密碼重設流程、安全郵件驗證／寄送 | 不會自然省去所有驗證郵件 | **不建議繞過驗證來省成本**，未實作 |

官方參考：<https://supabase.com/docs/guides/auth/social-login/auth-google>、<https://developers.google.com/identity/gsi/web/guides/display-button>、<https://supabase.com/docs/reference/javascript/auth-signinwithidtoken>、<https://supabase.com/docs/guides/auth/auth-identity-linking>、<https://developer.apple.com/help/account/capabilities/configure-sign-in-with-apple-for-the-web>、<https://developer.apple.com/tw/help/account/membership/program-enrollment>。

## 實際產品範例

- **Canva**：其官方說明列有 Google、Apple、Email 等登入／註冊方式；Email 註冊以一次性數字驗證碼完成，而相同 Email 的既有帳號通常沿用登入。參考 https://www.canva.com/help/sign-up-log-in/ 。
- **Airbnb**：官方允許 Apple ID、Google、Email、手機等方式登入，但其協助頁特別指出多個 Airbnb 帳號不提供帳號合併。這正是 PawsDays 應避免「看似成功，實際分裂成兩個毛孩資料庫」的原因。參考 https://www.airbnb.com/help/article/3530 、https://www.airbnb.com/help/article/221 。

以上只參考使用者體驗與風險界線，不照搬其他產品的帳號、定價或後端設定。

## Google：與先前 iPhone Magic Link 不同的關鍵

Google Identity Services 官方 JavaScript 顯示**由 Google 製作、可信的按鈕**，以 `ux_mode:'popup'` 取得 Google 發出的 `credential`（JWT）。這份 JWT 只暫存在 JavaScript callback，直接交給 `supabase.auth.signInWithIdToken({provider:'google',token:credential})` 驗證，Supabase Auth 核驗後才可以建立雲端 session。**沒有** `signInWithOAuth` 的網站 redirect／`emailRedirectTo` 流程，因此不會使用舊的 Site URL 回跳。

每次開啟登入或明確綁定流程，前端使用安全隨機數產生一次性 nonce，將 SHA-256 雜湊傳給 Google，原始值只在當次流程中傳給 Supabase 驗證；失敗後需重新按下重試，以建立新的 nonce。這是降低 ID Token 重放風險的防護，不等於已完成真實 Google 登入驗收。參考 <https://supabase.com/docs/guides/auth/social-sign-in/auth-google> 及 <https://developers.google.com/identity/gsi/web/reference/js-reference>。

驗證送出後先等待結果；超過 15 秒仍無回應時可關閉視窗，但原驗證可能稍後完成。在原請求結束前，不啟動第二個 Google 驗證；可重新整理並檢查實際登入狀態，避免以為關閉視窗就一定取消伺服器請求。

iOS 主畫面 PWA 的 Google popup／Federated Credential Management 是否由真實 Safari 支援，必須最終手機實測，**Playwright WebKit 不足以保證**。Google 指出非 FedCM popup 在特定瀏覽器可能需要 Cross-Origin-Opener-Policy 調整；此處先不改動正式 Netlify HTTP 安全標頭或放寬第三方腳本安全政策。

**Google 官方登入**只要求基本 `openid/email/profile`，不得趁機要求 Gmail、Google Drive 或 Contacts 權限。Google Client ID 是**公開的網站識別子**，能放在 `config.js`；Google OAuth Client Secret 則**只能留在 Supabase 服務端設定**，不可進 GitHub／App／聊天。

## 啟用前的 Google Cloud 管理操作

1. 使用你自己的 Google Cloud 帳號建立或選取 Google Auth Platform 專案，設定 OAuth Branding、Audience，使用測試使用者名單階段驗證。建立 **Web application** Client ID。
2. Authorized JavaScript origins 精準加入：
   - `https://deploy-preview-6--cosmic-fairy-b02808.netlify.app`（預覽版）
   - 正式發行前另外規劃穩定的正式網域；不可隨意信任所有 `*.netlify.app`。
3. 為 Supabase Google Provider 建立 Google OAuth Web Client：Supabase callback 需填入 Google Authorized redirect URI `https://hxcupkvuadxtdhmfrhbh.supabase.co/auth/v1/callback`，並將正確的 Client ID 和 **Secret 只貼進 Supabase Authentication → Providers → Google**。即使前端採 JWT 直接驗證，也應依 Supabase 官方指南確認 Provider 設定完整。
4. 在 Google OAuth Audience 中，確認要測試的 Google 帳號已被允許；應用尚未完成發布與資料政策前，不應冒充正式公開服務。
5. **在以上設定可實際驗證後**，才於 `develop/config.js` 更新以下純公開資訊：
   ```js
   "googleLoginEnabled": true,
   "googleClientId": "<實際 Google 網頁 OAuth Client ID>",
   "googleLinkEnabled": false
   ```
   此時客戶端才出現可用的官方 Google 按鈕。從 iPhone 主畫面 PWA 使用同一瀏覽器原地驗證。

Google 設定目前**沒有可用的連結工具直接修改 Google Auth Platform 帳號或 Supabase Auth Provider 配置**；未經使用者授權，不動正式外部提供商設定、不新增計費或發布產品。OAuth 自動化 Mock 不代表真實登入成功。

## 多種登入身分與綁定：先決條件與資料隔離

- Supabase Auth 的同一個 `user.id` 才是真正的飼主資料所有權（8 表的 `owner_id` 等 RLS 欄位）。**不可以把兩個使用者的毛孩資料單純按照名稱或 Email 字串合併。**
- 當 Google 與既有 Email 身分提供**相同且受驗證的 Email**，Supabase 有自動 Identity Linking 規則，但不把「相同字串」單獨當作前端認證依據。
- 若 Google Email 不同，或 Apple 使用 `privaterelay.appleid.com` 隱藏郵箱，**不會保證自動連到同一個用戶**。登入後才可提供「綁定 Google／Apple」，需明確授權與服務端 Identity Linking。
- 本次備有被 `googleLinkEnabled:false` 禁止的「綁定 Google」前端，僅在使用者已登入、再次明確確認、Supabase **手動 Linking 啟用**時可用 `linkIdentity({provider:'google',token:Google ID token})`；需要取得原用戶 session、綁定後再讀 `getUser()` 和 `getUserIdentities()` 核對 `user.id` 不變且有 Google identity。
- **不實作自動 unlink 或更改主要 Email**；以免失去唯一登入途徑。App 切帳、登入、讀取失敗的流程均不得清空訪客 ZIP，也不能把另一位使用者的私人照片帶入。

## Apple ID：第二階段

Apple Web Sign in 需要 Apple Developer 身分、Primary App ID、Services ID 與關聯的網域。Apple Developer Program 年費 US$99 為官方標準；PawsDays 尚未取得必要管理設定，**不應先花費或展示可用的 Apple 登入按鈕**。對 PWA 更應單獨檢查 Apple JS 與 iOS 的返回 Session 行為，避免再發生另開網站／帳號分裂。

## 2026-11-10 驗收交接

| 層級 | 已有證據 | 通過條件 |
|---|---|---|
| 預覽版設定 | `develop/config.js` 有公開 Google Client ID，登入旗標開啟，手動綁定旗標關閉 | 先比對當前預覽來源、Google Client 設定與 Supabase Provider，並確認兩邊服務的設定生效 |
| 自動化模擬 | `tests/test_google_social_auth.py` 在 Chromium／WebKit 通過。驗證 nonce、過期回呼、明確綁定、Provider 關閉及本機毛孩保留 | 後續更動登入程式時維持雙引擎通過 |
| 正式庫唯讀 | 11/09 已查有 Google 身分紀錄，並確認受查表啟用 RLS。見 [工作看板](AGENT_WORKBOARD.md) | 另外回讀 Supabase 手動綁定開關。使用者已授權開啟；需要使用者本人登入管理台，機密由本人輸入 |
| 雙帳號隔離 | 待真實 session | 用兩個獨立瀏覽器環境和測試帳號 A／B。A 建假毛孩、日記和照片，A 重新登入仍能讀。B 的列表及直接用 A 的資料 ID／私人圖片路徑請求都須無法讀取，不分享 A 的簽名網址。登出並切帳後再檢查畫面和快取 |
| 帳號綁定 | 待功能開關及真實 OAuth | 已登入測試帳號主動綁一個未被其他帳號使用的 Google 身分，驗證原 `user.id`、毛孩和照片仍一致，再用 Google 登入同一帳號。另驗證已歸屬其他帳號的身分被拒，兩邊資料仍各自保留 |
| iPhone | 待實機 | 在 Safari 驗證後，再由主畫面 PWA 使用同一預覽版驗登入、取消、重開 session、讀取假毛孩及照片。測試過程保留本機資料 |

## 完成定義與待實機驗收

- [ ] Google Cloud Client + Supabase Google Provider 已由專案擁有者設定，並以非敏感測試帳號實際登入一次。
- [ ] iPhone **主畫面 PWA** 直接收到登入完成結果，右上角顯示「雲端帳號」而非仍是「本機試用」；Safari／Brave／PWA 的本機資料不互相假定共用。
- [ ] 用 Google 建立假毛孩、假日記及假照片，重新啟動後仍能由同帳號下載；再登入第二個真實測試帳號，確認不能看到第一個使用者的表格資料和私人圖片。
- [ ] 僅在 Admin 已開通 manual identity linking 後，單獨測「已登入用戶明確綁定 Google」，確認原 user.id 不變且未合併其他帳號的毛孩紀錄。
- [ ] 後續再評估 Apple Developer 成本及 Email 自訂 SMTP 免費方案；未完成真實試驗前不宣稱有可用的 Apple ID／Email OTP 登入。
- [x] 在 `develop` 使用完全虛構的 JWT、帳號和 localStorage 驗證 Google callback、權限切換、關閉視窗後失效、手動綁定的模式及功能旗標。

**既有實機本機 ZIP、相簿及離線記錄測試已通過，請保留所有本機備份。正式 `main` 不變，私有 PR #6 維持草稿。**
