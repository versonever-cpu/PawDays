# 十輪功能、英文介面與驗證（2026-11-09）

站長要求總共十輪，每輪至少十項新增能力，實際用偽資料操作欄位與按鈕、改善操作與英文、修正發現的BUG。第一、二輪延續本輪已完成成果，接續八輪，合計100個唯一能力ID；研究提案及Claude既有功能不重複計數。個別能力、驗收條件、來源與分輪文件見[100項執行清單](TEN_CYCLES_EXECUTION_20261109.json)。

入口：本機試用 → 選毛孩 → Account → Plans and record checks。工具只整理已載入的這隻毛孩資料，或檢查使用者明確選取的本機檔案；預演不寫入、合併或刪除商業紀錄。下載檔案代表準備當時的快照，不是可恢復備份或雲端同步承諾。

| 輪次 | 工具與主要用途 | 個別10項及證據 |
|---|---|---|
| 1 | Tracking record explorer：原始定義版本、原單位、原時區與撤回狀態檢視 | [第一、二輪](CODEX_TWO_CYCLES_20261109.md) |
| 2 | Tracking period insights：分版本統計、空白日、前期與星期／時段比較 | 同上 |
| 3 | Dose history review：實際／預定時刻、未確認與時段候選分開 | [第三、四輪](CODEX_TEN_CYCLES_03_04.md) |
| 4 | Care completion receipts：完成憑據、原快照與現行項目差異 | 同上 |
| 5 | Activity interval insights：跨日、暫停差額、重疊候選與未知時長 | [第五、六輪](CODEX_TEN_CYCLES_05_06.md) |
| 6 | Recorded fund statement：期初、逐筆／每日期末與外部輸入核對 | 同上 |
| 7 | Calendar file review：本機ICS時刻種類、修訂候選與提醒檢查 | [第七、八輪](CODEX_TEN_CYCLES_07_08.md) |
| 8 | CSV mapping preview：欄位／日期／單位對照、錯誤及相似候選預演 | 同上 |
| 9 | Selected profile sharing：逐欄分享、明確聯絡人／晶片選擇與資料截至日 | [第九、十輪](CODEX_TEN_CYCLES_09_10.md) |
| 10 | Backup coverage and local footprint：原檔參照、未知用量、格式涵蓋與錄音排除說明 | 同上 |

## 操作、英文與BUG

十輪都接入既有`tests/test_preferences_and_fund.py`，Chromium／WebKit既有CI入口會執行所有fixture。真正操作事件、下載、手機尺寸與20主題由分輪fixture記錄；全站走訪另記已操作範圍，不能宣稱有限的自動走訪涵蓋所有可能資料組合。

主要修正包括：來源漂移後仍可重設、過期準備失敗不清掉新檔案、CSV毛孩名字分享一致、數值精度界線、活動時長不悄悄取整、收據拒絕2月30日／缺時區、CSV體重與金額使用主表單同一驗證規則、本機用量讀取可恢復並避免舊操作解鎖新讀取。分享欄位、原備註與原名字預設不輸出，使用者原文保留。Build preview為主要按鈕，工具僅顯示有支援的匯出格式。

Claude的市場照護11項已接到`test_record_delete.py`，同時補晚到文件連結、跨帳號／毛孩上傳、清理結果誤報、家人撤銷來源及Google晚到導向保護。自有紀錄／本機一鍵撤銷保留。詳見[Claude功能QA](CODEX_CLAUDE_QA_20261109.md)、[獨立互審](CODEX_TEN_CYCLES_REVIEW_20261109.md)。按鈕第二版與觀察功能保留Claude來源，透過工作板協作。

## 研究與執行清單

[補充研究](CODEX_TEN_CYCLES_RESEARCH_20261109.md)核對10個新來源，形成16個具體驗收提案；前輪19來源／24提案保留，不把同串留言當獨立樣本，不把廠商說明當親測。兩份研究與100項增量已連回原執行清單，177個原任務的內容／狀態完整保留。

## 驗證狀態

個別工具雙引擎驗證收尾中；最終固定來源全套、英文走訪與20主題結果將寫入[結構化證據](CODEX_TEN_CYCLES_EVIDENCE_20261109.json)。首輪舊Claude快照的整批144/151及87/92失敗紀錄保留，不能當作最終通過。

尚未完成的真實驗收包括：正式Auth session的PDF上傳／兩帳號隔離／Google綁定、iPhone Safari／Files／背景推播／實體麥克風、平台每日備份與還原。Manual linking由持有人回報已開啟保存；App既有入口已開，真正OAuth仍待驗。HIBP目前受Free方案限制，未升級付費。具體步驟及有效假PDF見[Auth與裝置驗收](CODEX_AUTH_ACCEPTANCE_20261109.md)。

程式整合僅develop，PR #6維持草稿，#13～#18仍開啟中的草稿。本輪未改main、正式資料、SQL、費用或正式發布。
