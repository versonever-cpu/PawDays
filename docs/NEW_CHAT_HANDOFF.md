# PawDays｜新 ChatGPT 對話交接（持續更新的入口）

> 更新：2026-10-27（Asia/Taipei）。用途：新對話、Codex 或其他代理直接讀取並延續工作，**不是已獲得超越原授權的永久授權**。所有狀態須重新查驗最新 GitHub/Supabase/Netlify 真實資料，不能把歷史快照說成即時狀態。

## 1. 專案與工作方式

- 使用者正在開發 **PawDays｜毛孩日子**，目標是以 **iPhone App 操作優先**的毛孩日記/健康/基金/散步/照片產品；目前實作是手機 PWA / Web App，**不是 App Store 已上架的原生 App**。
- 全程使用繁體中文，使用者希望代理能完成的開發、GitHub 修改、隔離測試、自動化、安全檢查就自行完成，**不要因非必要事項中途停工**；需要真正手機、第二個帳號、計費/對外發布/正式資料變更時才一次性提出必要請求。
- 私人 GitHub：`versonever-cpu/PawDays`。開發僅在 **`develop` 分支**；`main` 不得自行更新或合併，除非專案所有者明確批准。PR：<https://github.com/versonever-cpu/PawDays/pull/6>（維持草稿，尚未合併）。
- 重要文件：`AGENTS.md`、`README.md`、`docs/STATUS.md`、`docs/驗收清單.md`。新聊天先讀取這些與本檔，並核對實際 HEAD / CI / Netlify 預覽部署。
- Netlify 正式站 `https://cosmic-fairy-b02808.netlify.app/` 仍是 **V2.2**；2026-10-27 Netlify 寄信表示免費方案 300/300 credits 用盡，正式 Production Deploy 暫停；**不要擅自升級/付款**。開發預覽網址：<https://deploy-preview-6--cosmic-fairy-b02808.netlify.app/>，目前曾確認 V2.4 可用。
- Supabase project id `hxcupkvuadxtdhmfrhbh`，已配置 8 個 public 資料表（含 32 條 RLS policies）及 3 條私人照片 Storage policies，仍需未來驗證真正雙帳號隔離與雲端照片。**不得在未經明確授權下變更 Production schema/RLS/Auth、刪除真實資料、批次匯入或上傳使用者私人內容。**
- 外部授權界線與紀錄：<https://github.com/versonever-cpu/PawDays/issues/4>；Netlify credits 和分支部署安排：<https://github.com/versonever-cpu/PawDays/issues/5>。

## 2. 目前可驗證的程式功能與歷史測試證據

- **GitHub develop V2.4，main V2.2**；2026-10-27 GitHub Actions 完整通過：<https://github.com/versonever-cpu/PawDays/actions/runs/40496005254>，包含 Chromium + WebKit (Safari-engine) 兩個工作。部署預覽曾由 GitHub 回報 success。**新的程式變更後需要重新驗證，不可沿用歷史綠燈宣稱新 HEAD 已通過。**
- 手機六分頁：首頁、日記、健康、基金、散步、相簿。建立與編輯毛孩、日記照片、健康/用藥、基金、散步與本機資料持久化；獨立訪客/雲端模式。
- 本機資料：localStorage 儲存紀錄、IndexedDB 保存照片；新照片以位元陣列存放，舊 Blob 照片仍可讀取；損毀資料拒絕無聲清空且可下載原始救援文字。
- 備份採 **手機優先**：先準備完整 ZIP，再提供使用者點擊「下載完整備份 ZIP」與有支援時的 iPhone 分享/儲存到「檔案」。ZIP 內有 `records.json`、`photos/`。可用 iPhone 檔案挑選器直接選 ZIP **還原到完全空白本機試用環境**；不需要手動解壓縮，但 **尚未支援雲端 ZIP 還原或有資料時合併**。ZIP 未加密，不能當正式醫療資料備援保證。
- PWA `sw.js` 只快取公開 HTML/JS/icons、線上優先、離線使用已快取本機 App；**不快取私人 Supabase API、照片、Auth token**，離線雲端寫入會失敗並明確提示，未有可靠背景同步佇列。
- Safari/Brave/主畫面 Web App 的本機資料可能彼此獨立，**不可以清除原本 Brave 資料來測試 Safari**。
- 雲端曾經由使用者 iPhone 成功建立一筆 `PawDays測試` 毛孩並在 Supabase 查到；但登出重新登入時 Supabase SMTP 達 `over_email_send_rate_limit`（HTTP 429）。已加上登入節流與登出二次確認；未完成真正雙帳號/雲端私人照片真實驗收。

## 3. 使用者的真實 iPhone 驗收（分別於 2026-10-27）

- Brave 預覽 V2.3：可建立毛孩、切換六分頁、基金存入 NT$1,246／支出 NT$56／餘額 NT$1,190；散步計時與完成紀錄；日記照片出現在相簿，重新整理後照片仍保留。
- 更新 V2.4 後，使用者回覆原毛孩與相簿照片**還在**，原始資料未出現可見損失。
- 使用者最後上傳的 iPhone 螢幕錄影是 `ScreenRecording_10-27-2026 20-20-19_1.mp4`（約 48 秒）；已在原對話人工檢視：**V2.4 備份介面顯示完成 1 張照片、約 0.71 MB；iPhone「檔案」App 有 PawDays ZIP 下載項目，已解壓的 ZIP 內容可見 `photos/` 和 `records.json`，能預覽 JSON 文字。** 這支影片**沒有演示**「在 PawDays 選取 ZIP 並還原到 Safari」，不能宣稱 iOS 還原已通過。原影片若新對話需要重新查看，請使用者重新上傳（檔案不保證直接跨對話可取得）。
- Netlify 預覽時偶有底部黑色「Make public」工具列，是 Netlify 的預覽工具；不要點「Make public」，可關閉浮動工具列。

## 4. 最新工作銜接點

**下一項需要真實 iPhone 配合的核心驗收：**
1. **不要刪除或重設原 Brave 本機資料。** 確認 ZIP 已在 iPhone「檔案」App 且是最新可用的 `.zip`，可維持原封不動。
2. 在 **完全沒有既有 PawDays 紀錄的 iPhone Safari** 開啟 V2.4 開發預覽，點「本機試用」→「從備份檔還原（只限空白本機）」→ 從 iPhone「檔案」選 ZIP → 確認驗證並還原；檢查毛孩、日記、相簿照片、基金；重新整理後再看是否存在。**Safari 若有任何現存資料就停止該步，絕不清除它。**
3. 之後才在 Safari 連網預熱 PWA，開飛航模式測離線本機日記與照片、恢復網路；最後視情況測加入主畫面模式。
4. 實際 Supabase 雲端雙帳號 RLS、真實私人照片端對端、Email SMTP 額度改善、雲端資料還原/刪帳、原生 iOS App Store 與收費仍需額外授權，不屬 V2.4 本機驗收通過範圍。

**使用者目前的問題是「對話太長，如何換新對話延續」**。可請使用者在新對話貼：
> 請延續私人 GitHub `versonever-cpu/PawDays` 專案。先讀取 `develop` 分支的 `docs/NEW_CHAT_HANDOFF.md`、`AGENTS.md`、`docs/STATUS.md`、`docs/驗收清單.md`，重新核對最新 CI、Netlify Deploy Preview 和 Supabase 的唯讀狀態。不得擅自碰 `main`、正式資料庫或付費。使用繁體中文、iPhone App 優先，能自主開發測試的直接處理，別重複詢問已知答案。V2.4 在 iPhone Brave 已確認資料保留、ZIP 已下載並可在「檔案」App 開啟；下一項待驗收為 Safari 空白本機直接選 ZIP 還原，且不能清除 Brave 原資料。

## 5. 重要限制

- GitHub 與 Supabase connector 是否在新聊天可用，依實際帳號授權與工具為準；遇連線問題再告知，不要假裝讀到了檔案。
- 此交接不轉移 ChatGPT 隱藏上下文、對話附件或帳號權限，也不代表代理能在你不開啟對話期間持續工作。
- 每次新聊天先交叉核對 `develop` 真實 GitHub HEAD、CI 及部署，並保留準確的「真實手機／模擬 WebKit／雲端查核」區分。
