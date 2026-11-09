# Claude 站長授權輪（2026-11-09）

站長指示：「把需要我授權的部分先給我授權之後在進行一次」。先收齊授權，再做一整輪開發。

## 一、授權紀錄（站長在對話中選擇）
| 項目 | 站長決定 | 狀態 |
|---|---|---|
| 正式庫 SQL v33／v35／v40／v39 | 同意套用 | 已套用、已讀回驗證（見 CLAUDE_V39_V40_RUNBOOK.md） |
| 正式庫 SQL v41 文件到期日 | 「授權套用 v41，雲端保存」 | 已套用；PGlite 測試 `tests/check_document_expiry_pglite.mjs` |
| 匯出／備份 | 永遠免費 | 寫入 DATA_PROMISE.md 與 App |
| 隱私政策 | 定稿 | PRIVACY_TERMS_DRAFT_20261104.md 標頭已更新（未經律師審閱） |
| 定價 | 免費 2 隻、付費最多 5 隻、超過加購；紀念毛孩不算；超過上限仍可看可匯出；收費前建立沿用舊條件；家人共享毛孩每個能看到的帳號都算隻數 | 原則文件；**付費尚未實作** |
| Google 登入 | 本輪；站長自己登入、自己貼機密 | 正式庫已有 Google 身分登入紀錄 |
| 外洩密碼防護、手動帳號綁定 | 同意開啟，並做「綁定 Google」按鈕 | 按鈕已做；**Supabase 後台兩個開關等站長登入儀表板後由 Claude 點選**（不涉及機密） |
| 物種擴充 | 之後再說 | 未動 |

## 二、本輪 11 項新功能（`features/claude-market-care.js`，產生區塊在 app.js 尾端）
| # | 功能 | 測試（假資料） |
|---|---|---|
| 1 | 雲端毛孩文件：清單、新增（上傳私有 bucket）、開啟（2 分鐘簽名網址）、編輯（revision 防覆蓋）、刪除（兩段確認＋檔案清理） | 假雲端用戶端 Chromium ✅ |
| 2 | 文件到期日欄位（雲端寫 `expires_on`；本機寫裝置對照表）；到期日早於文件日期會擋下 | ✅ |
| 3 | 首頁文件到期提醒（30 天內或已過期） | ✅（本機與雲端） |
| 4 | 取消「已吃藥」前先確認，顯示記錄時間與記錄者，提醒避免家人重複給藥 | ✅ 保留／確認兩條路徑 |
| 5 | 「今天做了什麼」：用藥、觀察、照護、活動依時間排列，共享時顯示記錄者 | ✅ |
| 6 | 同名毛孩提醒：第一次儲存只提示，第二次才建立 | ✅ |
| 7 | 追蹤範本：喝水 ml、食量 g、濕食、尿團、嘔吐、排便、睡眠呼吸、血糖（只填名稱單位，不代表正常範圍） | ✅ 喝水範本 |
| 8 | 「接下來」：下一個用藥時段、照護、回診、文件到期 | ✅ |
| 9 | 資料承諾頁（匯出備份永遠免費），附備份／匯出按鈕 | ✅ |
| 10 | 所有毛孩今天：每隻已完成／待完成／已到時間，可直接切換 | ✅ |
| 11 | 帳號頁「綁定 Google 帳號」＋已連結登入方式清單 | ✅ 假 `linkIdentity` |

全部新介面都有中英文（uiCopy），英文已實測首頁捷徑、到期徽章、取消已吃藥確認。

## 三、BUG 修正
- `tests/fixtures/claude_insights_cases.py`：範本防覆蓋步驟讀可見 toast 文字，在慢機器上 toast 淡出時誤判失敗（未改功能也會失敗，已用基準版重現）；改讀 toast 文字內容並把兩個條件拆開。

## 四、未驗證
- 正式庫真實上傳 PDF、簽名網址開啟、iPhone Safari 開啟 PDF。
- Google 綁定的真實 OAuth 往返（需後台開啟 manual linking）。
- iPhone 背景推播送達、真實雙帳號 RLS、Supabase 每日備份儀表板。
- WebKit：本機沙箱未安裝 WebKit，交給 CI。

## 五、請 GPT 協助（GPT 鎖定檔）
- `tests/test_record_delete.py` 加一行 `runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_market_care_cases.py'),run_name='__main__')`。
- `tests/run_all_local.sh` 加 `node scripts/sync_claude_market_care.cjs --check`。
