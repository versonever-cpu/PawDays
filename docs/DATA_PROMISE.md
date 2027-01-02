# PawDays 資料承諾（Data promise）

站長 2026-11-09 決定，App 內「毛孩管理 → 📜 資料承諾」顯示同一份內容（中英文）。

| 承諾 | 中文 | English |
|---|---|---|
| 1 | **匯出與備份永遠免費**：文字 JSON、CSV 與含照片的完整備份，不會放進付費方案。 | **Export and backup are always free**: text JSON, CSV and full backups with photos never move behind a paid plan. |
| 2 | **超過方案上限也不鎖資料**：就算之後方案有隻數上限，已記錄的資料仍可閱讀與匯出。 | **Your records are never locked**: even with a future pet limit, existing records stay readable and exportable. |
| 3 | **不賣資料、不追蹤廣告**。 | **No selling, no ad tracking.** |
| 4 | **不做醫療判斷**：提醒與紀錄都是你輸入的內容，不提供診斷或劑量建議。 | **No medical judgement**: reminders and records are what you entered; no diagnosis or dosing advice. |

## 為什麼
競品調查（[CLAUDE_COMPETITOR_COMMUNITY_20261109.md](CLAUDE_COMPETITOR_COMMUNITY_20261109.md)）裡最強的負面社群訊號，是改版後「既有資料被付費牆鎖住」。這份承諾就是針對這一點。

## 與定價的關係
定價原則見 [CLAUDE_PRICING_PRINCIPLES_20261109.md](CLAUDE_PRICING_PRINCIPLES_20261109.md)（免費 2 隻、付費最多 5 隻、再多加購；紀念毛孩不算隻數；收費前建立的毛孩沿用舊條件；家人共享的毛孩每個能看到的帳號都算隻數）。**付費功能尚未實作**，App 目前仍是測試版兩隻限制。

## 程式依據
- `features/claude-market-care.js` 的 `mcPromiseSheet()`（按鈕直接接既有 `exportFull`／`export`）。
- 測試：`tests/fixtures/claude_market_care_cases.py`「PASS 9」。
