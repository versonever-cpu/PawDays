# 模組 17 文件管理初版（PD-17-01～17-05）

2026-10-29 本機優先草案。**沒有任何一項可以勾成完成。** 本輪故意不改 `docs/COMPLETE_LAUNCH_CHECKLIST.md`、`docs/COMPLETE_LAUNCH_CHECKLIST.json`、`docs/STATUS.md`、`sw.js`、`ci.yml`，避免和其他開發線互相覆蓋。下面這份說明就是 PD-17 的證據與未完成項。

## 這輪實際做了什麼

- 新增 `features/documents.js`。健康頁多一顆「文件」，不改觀察、主題、保留期限或 i18n 核心。
- 本機可保存五種分類：疫苗證明、晶片登記、保險單、健檢、其他。
- 可上傳 PDF、JPG、PNG、WebP、UTF-8 純文字。圖片上限 5 MB、PDF 8 MB、純文字 512 KB。不符合的格式會出現繁中錯誤，不會存檔。
- 圖片與純文字可在 App 內預覽。PDF 顯示頁數，並可用上一頁／下一頁把瀏覽器內建檢視切到 `#page=`。若手機不顯示內嵌 PDF，須改按下載。
- 可改名稱、日期、備註、分類、所屬毛孩；可刪除；下載要再點一次真正的連結，不會在讀檔後自動下載。
- 檔案位元放在這台裝置的 IndexedDB（`pawdays-v2-documents`），索引放在 `pawdays-documents-v1`。不進毛孩紀錄表，也不進雲端寫入。
- 權限目前只有擁有者。`visibility` 不是 `owner`、路徑含 `http`／`//`、或其他帳號的索引，都不會顯示。沒有公開連結。
- 已登入時仍只寫本機，並標成 `storage-draft` 路徑 `draft:{帳號}/documents/{毛孩}/{文件}.副檔名`。不會呼叫 Storage，也不建立限時網址。
- 沒有文件時，完整 ZIP 維持第 3 或第 4 版。有文件時升為第 5 版，原檔放在 `documents/{編號}.副檔名`，中繼資料放在 `records.json`。空白本機試用可還原，舊版 ZIP 仍可還原。
- `supabase/patches/documents-draft-approval-required.sql` 只是草案：擁有者 RLS、私人 bucket 的 `documents` 路徑、不改既有照片政策、不改 bucket 容量。**未套用正式 Supabase。**

## 對照任務（皆未驗收完成）

| 任務 | 本輪狀態 | 還沒做到 |
|---|---|---|
| PD-17-01 文件類型 | 本機五種分類可保存 | 雲端資料表未套用、實機未驗 |
| PD-17-02 上傳與預覽 | 格式、容量、錯誤訊息、PDF 頁數與翻頁控制 | 不是自製 PDF 繪製；iPhone 是否真的畫得出多頁未驗 |
| PD-17-03 私密權限 | 單機擁有者模型與 SQL 草案 | 家庭共享未接。PD-13 的成員閱讀條款只寫在 SQL 註解，App 會拒絕 `household` |
| PD-17-04 文件資訊 | 改名、日期、備註、分類、換毛孩、下載、刪除 | 不能更換檔案本體；雲端擁有關係未以雙帳號實測 |
| PD-17-05 備份恢復 | 訪客完整 ZIP 含原檔與中繼資料，還原後可預覽 | 雲端 ZIP 仍不能匯入；非空白本機不能還原；沒有加密 |

## 明確限制

- 純文字 JSON 匯出**不含**文件原檔。要檔案請用完整 ZIP。
- Word、Excel、HTML、SVG 不接受。請先另存 PDF。
- 雲端模式的文件仍在這台裝置，路徑只是草案，**沒有上傳**。
- 正式 `pawdays-private` bucket 仍只允許圖片、單檔 5 MB。草案不放寬 bucket。PDF 8 MB 目前只存在本機。
- 文件腳本不在 Netlify 那十個公開檔裡，也沒有放進 `sw.js` 離線殼層。用倉庫根目錄開站才載得到 `features/documents.js`；離線殼層不會帶出文件頁。
- GitHub CI 這輪沒有加入新測試。本機已跑 `tests/test_documents.py` 與 `tests/test_documents_policy_draft.py`。
- 沒有兩帳號 RLS、沒有正式 Storage 上傳、沒有 iPhone 實機驗收。這些都還沒完成。

## 本機測試

- `node --check features/documents.js`、`app.js`、`backup.js`
- `python tests/test_documents_policy_draft.py`：只讀 SQL 草案，不連資料庫
- `python tests/test_documents.py`：偽資料。分類、預覽、翻頁、拒絕壞檔、改資料與換毛孩、他人索引不可見、ZIP 第 3 版與第 5 版、空白本機還原、非空白拒絕覆蓋、路徑穿越與過大純文字拒絕
