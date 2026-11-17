# CC1～CC6 開發檢查點（2026-11-17）

這是可接續的開發成果，**不是30輪完成、完整回歸全過或正式發布**。原十輪100項、CC1十五項、CC2～CC6各十五項分開計數；不因改名、測試、語言或瀏覽器重算新功能。

## 已實作與本機定向證據

| 範圍 | 能力數 | 主要證據 |
|---|---:|---|
| CC1 版本化單選追蹤 | 15 | CODEX_P4_CHOICE_EVIDENCE_20261111.json；97舊+152新契約、兩引擎UI/ZIP/20主題 |
| CC2 紀錄附圖與原檔 | 15 | CODEX_CC2_PHOTO_EVIDENCE_20261117.md；三類紀錄、真PNG/CSV原檔包/ZIP還原與競態 |
| CC3 一筆多欄位追蹤 | 15 | CODEX_CC3_COMPOSITE_UI_20261111.md；193新契約、兩引擎新UI及舊tracker/choice相容 |
| CC4 原幣別帳本 | 15 | CODEX_CC4_ORIGINAL_CURRENCY_20261111.md；兩引擎真收支/多寵原子共同支出/換匯/CSV/JSON/ZIP與未知幣別 |
| CC5 看診議程與後續事項 | 15 | CODEX_CC5_VISIT_AGENDA_20261111.md；兩引擎真表單/TXT/JSON、來源快照、首頁提醒與手動ICS |
| CC6 有限期間照護交接 | 15 | CODEX_CC6_TEMPORARY_CARE_20261111.md；兩引擎多寵交接/回報審閱/TXT/JSON/PDF ZIP與來源隔離 |

CC2/5/6完整定向副本曾同為app SHA256 `798f1867d2109ebb6c7b0dfee6c2e73660a5d92fd55639ec0a9a44f74547b7e8`。CC3的原UI及相容版號、CC1版號分別保存在其證據文件，不能將全部誤稱同一版。

最新整合Claude ROUND20後，CC4另確證並修正舊通用數字增減器對新正數幅度欄位誤加±1，以及支出按鈕被舊CSS覆蓋成綠色/低對比。最後CC4在app `9734e67c5de54269da6d20be4c08cd1e31b305cc65c612c23b28caae34e59f10` 的Chromium/WebKit整份fixture通過：15項能力、20主題實際正負色與文字對比≥4.5、320/390/430px、200%、44px、五頁明暗及真正下載。

## 整批回歸仍進行中

- 舊798f完整快照在建立時混入後續canonical來源，來源同步檢查失敗；環境重啟另中斷瀏覽器。這份結果保留失敗，不能當完整綠燈。
- 新完整固定副本 `continuation-full-final-20261117` 以app `c769a4a4f89eb6fd057e109aedb6b1932461e7f89ac15f56dda35ebcdd0a33c8` 跑原Chromium156/WebKit92清單；已完成的45項純檢查通過，瀏覽器仍執行中。
- 9734相對c769僅CC4的支出配色selector差異。該修正已定向雙引擎通過，完整受影響的preferences入口另在9734補驗；保留不同SHA證據，不宣稱所有測試同版全過。
- CC2/bridge的新整合版複驗、全站英文/每個控制項實際掃描，以及Claude ROUND20互審還在收尾；後續更新各自文件。

## 續作

依OWNER_PREFERENCES第19條，先驗現有全部功能並修錯，再開始R06等尚未開發的輪次。30輪索引見THIRTY_CYCLE_CONTINUATION_20261117.md；候選範圍仍需逐輪查重，並保留Claude ROUND21與其他Codex的ROUND18日期修正鎖。完整回歸失敗逐項分流，不放寬斷言。

工作樹 `/workspace/work/two-cycle-development-20261109`；勿覆蓋其未提交修改。只推develop、不force、不動main、不合併PR6；Actions90%維持本機。正式雲端PDF/Google OAuth/兩真帳號隔離/iPhone背景通知與每日備份還原仍無本輪實機證據。新模組目前本機訪客保存，不能稱雲端功能已驗收。
