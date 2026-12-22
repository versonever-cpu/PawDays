# 舊分支清理清單（2026-11-05）

這個工作階段的 GitHub 連線**不允許刪除分支或建立標籤**（git push 與 REST API 都回 403），所以由你在 GitHub 網頁刪除。下表的完整 SHA 是保險：分支刪掉後，用 SHA 就能重建。有 PR 的分支，刪除後也可以在 PR 頁按「Restore branch」還原。

保留：`main`、`develop`（PR #6 develop→main 不動）。

| 分支 | 最後提交 | 完整 SHA | PR | develop 是否已含內容 | 建議 |
|---|---|---|---|---|---|
| `claude/archive-snapshot-20261030` | 2026-10-29 draft: consistent backup snapshot RPC (review-only) with PGl | `0763b969b1877e5d566a4ba19a0d6b4ecdbb9163` |  | 已含（提交內容相同） | 可刪 |
| `claude/bugfix-proposals-20261030` | 2026-10-29 fix(proposal): reject 1e3-style numbers; disable activity sa | `872821d6a7eebe4f3c63049b0738a3776ed27118` |  | 已含（提交內容相同） | 可刪 |
| `codex-oss-readiness-20261029` | 2026-10-29 docs(oss): make standalone README publishable with honest ma | `d462cfba6a9d3823e4c3aa0b48f1c546d6142aa4` |  | **開源版照片備份套件 develop 沒有** | 你決定：不開源就刪 |
| `cursor/dose-actual-health-cues-b8eb` | 2026-10-29 feat: record actual dose times and non-diagnostic health cue | `9a4ec464d027de5d31d22693dece2dc4820de32e` | #14 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/family-sharing-mvp-665d` | 2026-10-29 feat(family): draft v30 actor trail on the v28 sharing model | `ac0d9c7f038e5ca9247f63ad715d6239bc09e2a3` | #13 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/fund-visit-export-9ad2` | 2026-10-29 feat: add fund ledger fields and vet-pack CSV/PDF export | `99c6ed825fa2e250ca4bdaad9243de244c5da2bd` | #16 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/i18n-numpad-themes-e994` | 2026-10-29 feat: draft six languages, gram keypad and optional dark col | `f7cba64e9476705a3d8b62d51be36e1f3b767a19` | #10 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/lane-12-custom-track-ccd2` | 2026-10-29 Add a flag-off custom tracking lab after a spec conflict. | `ac0bf14a88e84387e75dbab9e9b15da60f09e44c` | #18 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/lane-17-documents-8591` | 2026-10-29 feat(documents): add a local document vault for PD-17 | `c2430d1c6833e499e6a717b93736c41bb6226036` | #15 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/launch-spec-retention-180-7fe7` | 2026-10-29 docs: record owner decisions without marking tasks done | `a4748452d465a24e65da894cd98e4f500e30fc59` | #9 | **開機音效（splash-sound）草稿 develop 沒有** | 你決定：不要音效就刪 |
| `cursor/merge-handoff-readme-version-d98b` | 2026-10-29 docs: merge the two handoffs and align README with V2.6.2 | `a855a3d3101488f9a0a7348a8dad379e50e4e359` | #7 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/native-route-trace-42ed` | 2026-10-29 docs: record the widget display rules | `36619c43ab57008b3b2954dbec2e5fc93d158d63` | #12 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/observation-daily-quicklog-4d33` | 2026-10-29 feat: store dry and wet food separately from the brand name | `792ca0ab0b63171473010f37baf0daf384852e5d` | #8 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/pending-task-color-2f6a` | 2026-10-29 fix: color open task boxes apart from completed ones | `6ed03a5280a2e1d8aa6f3a6abbeeaba55a4a0619` | #17 | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `cursor/privacy-network-audit-a9c0` | 2026-10-29 docs: note the privacy audit script is not yet a CI step | `616cd3b9368a1a73ec84194ebae6d69b430eca66` | #11 | 隱私網路稽核腳本已原樣移植進 develop 並加入 CI | 可刪 |
| `fix/pawdays-source-and-tests` | 2026-10-26 Restore PawDays website source and fix session and walk isol | `5d63793cf442d7e96a6a0ad1740c0f31a03103fe` |  | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |
| `pr8` | 2026-10-29 feat: add daily observation totals, food categories and quic | `3b6289e6a115b04baff31b28f7be8cd41a235e06` |  | 未直接合併；功能已在 develop 以不同方式重做或被取代 | 可刪 |

## 刪除前要知道的事

- `fix/pawdays-source-and-tests`、`codex-oss-readiness-20261029`、`pr8` 沒有 PR，刪除後只能靠上表 SHA 還原（GitHub 會保留一段時間，但不保證永久）。
- `codex-oss-readiness-20261029` 有獨立的開源版照片備份套件草稿（`oss/pawdays-photo-backup/`），develop 沒有。若之後還想開源這部分，先別刪。
- `fix/pawdays-source-and-tests` 有早期的中文說明檔（開始使用_先讀我.txt 等），develop 已有新版說明。
- cursor/* 的功能（家人共享、文件、自訂追蹤、吃藥實際時間等）develop 都已用新設計完成並有測試，這些分支是舊草稿。

## 舊 ZIP 匯入流程（import-pawdays.yml）

- 這個工作流程有 `contents: write` 權限，會在 main 被推送 ZIP 時把內容提交到 main。是一次性的舊入口，已不需要。
- develop 已刪除這個檔案（之後 develop 合併到 main 時會一起移除）。
- **但 main 上的檔案仍在，GitHub 仍可手動觸發它。** 這個工作階段無法停用工作流程（權限被擋）。請你：GitHub → Actions → 左側「Import PawDays source」→ 右上「⋯」→ **Disable workflow**。
- 根目錄的 `PawDays_V2_1_登入按鈕修正版.zip` 沒動；要不要刪由你決定（只剩歷史參考價值）。
