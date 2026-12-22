# Dot｜發版驗收證據盤點（2026-11-30 台灣時間）

- 工作代號：DOT-RV-20261130-01；負責：Dot；狀態：首批盤點完成／發版未驗收。
- 基準：[`f43dc04d95d1625b00d3b97367a4fc391ece63f6`](https://github.com/versonever-cpu/PawDays/commit/f43dc04d95d1625b00d3b97367a4fc391ece63f6)。只新增本證據文件；未修改程式、既有工作板列、其他代理的鎖、產品範圍、正式庫或部署。沒有觸發測試工作流程。

| 項目 | 證據與適用範圍 | 下一步與負責 |
|---|---|---|
| Chromium／Demo V3 | [Claude `24f9df4`](https://github.com/versonever-cpu/PawDays/commit/24f9df4) 交接記載本機全套 114/114、R30 682 項。該提交至盤點基準的 17 個提交未改 App 的公開資產、R30 程式或既有 fixture，故可保留為指定 Chromium 路徑的歷史證據；新增 v46 草稿/測試不由這批覆蓋。 | Claude 沿用有相同測試條件的證據，不重跑無關路徑。 |
| WebKit | [Codex `5e92b22`](https://github.com/versonever-cpu/PawDays/commit/5e92b22) 交接中 WebKit 合計 62/62，另有更早候選的 R30 658 項。對比盤點基準，`app.js`、R30 模組與 fixture 都有改動。不能合算成與 Claude 同版的雙引擎通過。 | Codex 在既有工作範圍補 Demo V3 五條定向 WebKit 路徑；不要啟用另一套 CI 排程。 |
| 發版範圍檢查 | 舊批次 158/159；當時 `check_release_scope.cjs` 擋方案文案。最新基準 App 檔案未能完整取回，不能因此判定錯誤已修或仍存在。基準無 GitHub workflow 執行紀錄。 | 以已有工作樹重跑 `node scripts/check_release_scope.cjs`；發版候選另跑 `--release`。不要把文件提交或無紀錄當綠燈。 |
| 真雙帳號 | [11/28 雲端報告](CLOUD_E2E_RESULT_20261128.md) 記錄 Supabase REST／Storage 假資料帳號 30/30；不涵蓋所有 App UI 的邀請、撤權或匯出。 | 待對應候選逐條補既有測試缺口；不接正式庫、不用真人資料。 |
| 家庭方案 v46 草稿 | **本輪獨立複驗通過**：21 個輸入檔的 Git blob SHA 全數核對。Node `24.22.3`／PGlite `0.3.14`，在記憶體、使用合成資料執行 `node tests/check_v46_pglite.mjs`，exit 0。涵蓋席位及名額、邀請與撤銷、容量去重、退出即撤權、寬限／凍結、恢復、隱私及回滾。 | 不是正式庫、雙帳號 UI、iPhone、付款或可上線證明；無正式套用。 |
| 實機／發版 | 本輪沒有真 iPhone、Windows Excel、正式 Netlify 預覽或點數證據。 | iPhone Safari／Home Screen、鍵盤、VoiceOver、Files 等保留單獨驗收；不安排正式發布。 |
| 研究 #26 | [Issue #26](https://github.com/versonever-cpu/PawDays/issues/26) 與 [Google 站長審核](https://docs.google.com/spreadsheets/d/1J3RkKqisNfmpGC5it53QtPGBRN4hZrr6F16Ll0AZ0i4/edit#gid=11003) 仍待站長審核；本輪未更動 A–F 設計或舊功能去留。 | 先分開已存在但需驗、已確認缺口與新提案；產品決定由站長確認。 |

參考：[Claude 到目前基準的差異](https://github.com/versonever-cpu/PawDays/compare/24f9df4...f43dc04d95d1625b00d3b97367a4fc391ece63f6)、[Codex 到目前基準的差異](https://github.com/versonever-cpu/PawDays/compare/5e92b22...f43dc04d95d1625b00d3b97367a4fc391ece63f6)、[共用開發工作板](AGENT_WORKBOARD.md)。

接續條件：先確認免費期間、執行環境及有無既有續接，並重新核對 develop 和精確鎖。這次沒有建立新的 PawDays 排程。
