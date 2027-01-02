# PawDays｜Email 六位數驗證碼登入開通條件

**狀態（2026-10-28）：前端程式已實作，後端寄送尚未啟用。不能將 App 當成可寄六位數驗證碼使用。**

## 為何現有信件只有「Sign in」連結

PawDays 目前使用 Supabase Auth 的 `signInWithOtp`。此 API 同時支援 Magic Link 和六位數 Email OTP，**實際寄哪一種由 Supabase Auth 的 Magic Link Email Template 決定**。預設範本用 `{{ .ConfirmationURL }}`，寄送點擊連結；若改成 `{{ .Token }}`，才會顯示六位數代碼。

官方：
- https://supabase.com/docs/guides/auth/auth-email-passwordless
- https://supabase.com/docs/reference/javascript/auth-verifyotp
- https://supabase.com/changelog/46599-changes-to-email-template-customisation-on-free-tier

## 已確認的專案限制

Supabase 專案 `hxcupkvuadxtdhmfrhbh` 於 **2026-10-26** 建立，屬於 **Free**。Supabase 自 **2026-06-03** 起，**新建立的免費專案使用 Supabase 預設寄信服務時無法自行修改 Auth Email Templates**；若希望不升級付費方案而寄送代碼，需要先設定可用的**自訂 SMTP 寄信服務**（是否收費、寄送額度、寄件網域與驗證視提供商而定）。這不是前端程式可以直接繞過的限制。

目前連接 Supabase 的操作介面也**沒有 Authentication Email Templates / SMTP 的讀寫動作**。不應假裝已完成設定、不要求用戶重寄現有 Magic Link、也不擅自開通外部付費 SMTP。

## 安全、可驗證的實際開通流程

1. 取得使用者授權的自訂 SMTP 設定：可用的服務商、免費額度、驗證寄件地址／網域，登入憑證**只輸入 Supabase 後台，不進 GitHub `config.js`、聊天或前端程式**。
2. 在 Supabase Authentication → SMTP Settings 綁定並測試可寄送的寄件服務。
3. 在 Supabase Authentication → Email Templates → **Magic Link**，將範本改成 `supabase/templates/magic_link_otp.html`；其內容只使用 `{{ .Token }}`，不能同時放 `{{ .ConfirmationURL }}` 造成混淆。
4. 使用一次有限度的測試信件，在自己的信箱**不點任何連結**即可看到六位數字；此時才將公開（不含任何機密）的前端開關 `config.js` 的 `emailOtpEnabled` 設為 `true`，仍只在 `develop` 預覽測試。
5. 回到同一 iPhone PWA，輸入 Email、點「寄送六位數驗證碼」，將收到的代碼填進 App。由 `supabase.auth.verifyOtp({ email, token, type: 'email' })` 驗證；伺服器會處理一次性及過期判斷。
6. 完成真實帳號雲端讀寫和雙帳號私人照片／RLS 隔離測試，才能考慮正式釋出。

**開通安全門檻：** 未經真正郵件範本與寄送測試，`emailOtpEnabled` 預設必須是 `false`。App 應顯示「六位數驗證碼登入尚未開通」而**不是**誤導性「寄送驗證碼」按鈕。舊式登入連結保留在收合的開發備援中，不再作為 iPhone 主要 UX。

## 已實作的 App 端保障

- 單一六位數字輸入欄，iOS `inputmode=numeric`、`autocomplete=one-time-code`。
- 使用者在同一個 App 輸入 Email 和六位碼，**不需要長按 Sign in 或跳到其他瀏覽器**。
- 代碼不寫入 localStorage、IndexedDB、PawDays ZIP、GitHub 或 URL；只傳到自己的 Supabase Auth API。
- 前端連續 5 次錯誤暫停 2 分鐘，仍需依賴 Supabase 伺服器端的正式限速策略。
- 只在伺服器回傳已驗證 session 時切換為雲端；雲端讀取失敗與 OTP 驗證失敗會分開提示。
- 本機試用資料不會自動搬移到雲端，原始完整 ZIP 應妥善保存。

**尚未驗證：** 真正六位數 Email 寄送、真實 iPhone 輸入 OTP、真正兩個 Supabase 帳號隔離與跨裝置持久化。CI 使用假 Email／假 Token，不能替代上述真實驗收。
