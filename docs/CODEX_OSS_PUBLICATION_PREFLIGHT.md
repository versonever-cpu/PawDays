# Codex for Open Source — 公開前安全檢查（2026-10-29）

> 狀態：**僅內部準備；尚未公開、尚未申請**。此文件不構成發布授權，也不應將本檔視作已符合 OpenAI 審核資格的證據。
>
> 目前 PawDays 為私人產品開發倉庫；正式 `main`、Netlify 部署、Supabase 真實資料及付費設定保持原狀。原有開發仍在 `develop` 進行。

## 已核對事實
- GitHub 主要維護者：`versonever-cpu`，具有 PawDays 管理權限。
- 申請網址：https://openai.com/zh-Hant/form/codex-for-oss/
- OpenAI 表單要求 **GitHub 個人檔案公開、申請用程式庫公開**，並說明專案採用率、生態重要性、實際維護工作。
- 本倉庫仍屬 Private；在未有獨立開源專案以前，**不得填稱已是公開開源專案**。
- 尚未觀察到足以申報的實際公開下載量、stars 或第三方使用者；不可虛構。

## 公開全倉庫的阻礙
1. `develop/config.js` 已含正式 Supabase Project URL 與 publishable key、Google OAuth Client ID 等部署用公開識別值；雖然屬前端可公開配置，仍不應把它們不經檢查地當作開源範例發布。**切勿把 secret 或 service_role 金鑰放進公開原始碼。**
2. `docs/隱私政策草案-待審核.md` 明確標示不可公開發布；其他交接文件包含正式資源、部署資訊與內部審核紀錄。
3. `PawDays_V2_1_*.zip` 是歷史封存程式碼；尚未核實檔案內及舊版提交紀錄、工作流程日誌是否含不適合公開的資訊。單純刪掉現行分支檔案不能移除 Git 歷史。
4. 公開倉庫將讓 GitHub Actions 歷史、程式碼與其他可見紀錄供外部檢視及 fork。後續改回 Private 無法收回既有副本。
5. PawDays 核心產品仍在開發，且首次正式公開發布需完成 174 項清單與真機驗證；此處不等於 App 上線授權。

## 安全發布的建議路線（需正式評估）
- 保留本倉庫 Private。從既有程式中選取**真正可獨立運作並有可靠測試**的通用工具，例如用戶端備份工具或離線佇列；重新整理對外的 API，移除 PawDays 實際專案 ID、正式配置、內部文件和用戶資料。
- **另外建立全新的、沒有私人歷史的新公開 GitHub repo**。僅複製經過核實的必要原始碼及合成測試資料，不 fork／import 整個私人 repo。
- 必須先確定授權條款（MIT／Apache-2.0 等），並確認有權公開該段原始碼；發布之前準備 README、安裝及測試說明、授權、CONTRIBUTING、SECURITY。
- 公開後用未登入瀏覽器核對真正可以讀取；確認 GitHub 使用者個人檔案並非 Private。
- 申請表填真實的 Stars、下載量、維護工作與對外使用案例。沒有已知數據時坦承尚無數據。
- OpenAI Organization ID 與 ChatGPT 綁定信箱由持有人在官方平台自行確認；不把識別碼貼在公開 GitHub、文件或 issues。

## 禁止事項
- 不改 `main`；不合併 PR #6／#9／#10；不觸發 Netlify 額外付費部署。
- 不清除任何真實使用者資料、不修改正式 Supabase 權限、不發布私人檔案、不向公開專案上傳密鑰。
- 不把新增零使用量的空殼 repo 描述為已有廣泛使用或重要採用的開源項目。

## 目前缺少的帳號層級操作
目前連接的 GitHub 功能可讀取倉庫並建立檔案／分支，但**沒有建立新 repo、修改 repo Private/Public、切換個人 profile 隱私的功能**。這些動作需要所有者透過 GitHub 設定頁操作，且應以完成公開前安全檢查為前提。

官方：https://developers.openai.com/community/codex-for-oss
GitHub 可見性說明：https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
