# PawDays — Claude 硬性規則

專案說明與安全規則：@AGENTS.md

（必須用 @ 匯入：repo 有 CLAUDE.md 時，Claude Code 不會再自動載入 AGENTS.md。）以下規則對所有 Claude session 一律適用，不是建議。

## 交付方式
- 只交付最終結果。不回報例行進度，不寫冗長說明。
- 只在三種情況中途回報：重大阻礙、需要授權、關鍵決策。

## 省 Token 模式
- 不重複搜尋、讀檔或測試同一件事。
- 精簡工具輸出，例如用 `tail`、`grep` 只取需要的部分。
- 不因省 Token 降低查證深度或工作品質。

## 只用免費工具
- 只用免費、官方來源、固定版本的工具。
- 遇到需付費、綁卡、`curl | bash` 安裝，或要關閉確認提示的工具，停下該項，並寫明原因。

## Git 與部署
- 除非另有明確指示，不推送、不合併、不部署。
- 改動一律在自己的新分支（`claude/…`），開 draft PR 到 `develop`；不直接推 `develop` 或 `main`。這條是 Claude 專用，優先於 AGENTS.md「Only commit to develop」。
- 未經人工核准，不改動正式 Supabase 資料庫或正式資料（見 AGENTS.md）。

## 範圍外的問題
- 範圍外的發現或待決事項，寫到工作板「研究與討論」分頁最底下一列。不要自行處理。
- 寫入工作板前先讀最後一列列號，用插入列後寫值，不用 A1 append。

## 金鑰防護
- `.claude/hookify.block-secret-*.local.md` 是 hookify 規則。檔案寫入或指令中出現疑似私密金鑰時會阻擋（例如 `sb_secret_`、`service_role` JWT、`sk_live_`、`ghp_`、`AKIA`、私鑰）。
- 這些規則需安裝官方外掛 hookify 才會生效。

## 環境重建後的工具
- 雲端環境重建後，執行 `bash .claude/setup.sh`，裝回 hookify、claude-md-management 與 HyperFrames skills（固定版本）。
- chrome-devtools-mcp 預設不載入。只有要測速時才執行 `bash .claude/setup.sh --with-chrome-devtools`。
- rea-video（影片逐鏡拆解）預設不載入。要拆影片時才執行 `bash .claude/setup.sh --with-rea-video`。只用離線模式：不加 `--vlm`、不設任何金鑰、不執行 `remake-run`。
- 使用 HyperFrames 時，先設 `HYPERFRAMES_NO_TELEMETRY=1`，關閉使用統計。
