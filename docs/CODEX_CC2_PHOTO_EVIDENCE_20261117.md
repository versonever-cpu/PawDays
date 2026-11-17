# CC2 照片與看診提醒橋接驗證（2026-11-17）

這是既有十五項照片能力中 **CC2-06 說明文字與原檔 CSV 對照**的補齊，以及看診提醒橋接的整合回歸；沒有新增第十六項功能。root 修改產品來源，本代理只擴照片 fixture 的原檔包下載段、保留其餘斷言，並執行本機 Chromium／WebKit。以下通過只對應列明來源，不能代表真 iPhone 或正式雲端通過。

## 已完成的同版結果：798f1867 候選

四次實際執行均 exit code 0，受測 app.js SHA-256 相同：

`798f1867d2109ebb6c7b0dfee6c2e73660a5d92fd55639ec0a9a44f74547b7e8`

| 案例 | 引擎 | 結果 | 原始日誌 |
|---|---|---|---|
| 完整 record_photo_cases，含新 CSV／三原檔核對及原有全部斷言 | Chromium | PASS，exit 0 | `/tmp/cc2-photo-evidence-20261117/record-photos-full-chromium-attempt1.log` |
| 同一完整 fixture | WebKit | PASS，exit 0 | `/tmp/cc2-photo-evidence-20261117/record-photos-full-webkit-attempt1.log` |
| 完整 agenda_reminder_bridge_cases | Chromium | PASS，exit 0 | `/tmp/cc2-photo-evidence-20261117/agenda-bridge-chromium-attempt1.log` |
| 同一完整 fixture | WebKit | PASS，exit 0 | `/tmp/cc2-photo-evidence-20261117/agenda-bridge-webkit-attempt1.log` |

當時本機 HEAD 是 `dc93a2dd8a6ec58c021acc628a7938251e412cd5`，另有未提交產品／測試修改，因此不能只引用 HEAD 當受測內容。精確來源如下。

| 路徑 | SHA-256 |
|---|---|
| `features/record-photo-links.js` | `c7a539ae1100068512619508cd03c5021fbd8baecc16d271a91556b1606527cb` |
| `features/record-photo-ui.js` | `5c363b9823ea7666118f473abc594f4bbc3a9c6ec7df6f12978674fa355b33d8` |
| `features/agenda-reminder-bridge.js` | `452df1be1f82768adc1c454c6651ecf455aec5af0cb4a35de0e22b57c3e1e029` |
| `features/visit-agenda.js` | `7969bc08e5a59fc9d7a96c111e0f7a6906a92811ae014ee56c07582774c42392` |
| `features/temporary-care.js` | `bd07331efb9d57c73f962a89a14c786695709e8a591c38238ef317766eb8bb3e` |
| `tests/fixtures/record_photo_cases.py` | `f77e7df64bfb82edc9f6c13e499860297ca465e637f88d46869037fafe464b52` |
| `tests/fixtures/agenda_reminder_bridge_cases.py` | `e642849f5e2f516b88bacd6f6c76fa33e87f6783875bf9a3321dd831628fb14b` |

## CC2-06 實際核對

先沿用原 fixture 的兩張已保存附件，再從正常相簿入口加第三張、實填 `=SUM(1,2) "OWNER RAW"`，保存後真正點按下載原檔 ZIP。合成原 metadata 明確指定第三張 `created_at=2026-11-01T08:09:10.123Z`，與目前固定時鐘的附加時間不同，用以防止把 added_at 當原始時間。

Python 標準 zipfile 解開真正下載檔、csv.DictReader 解析其中 `relationships.csv`，逐項斷言：

- CSV 使用 UTF-8 BOM、CRLF、每欄完整雙引號及內部雙引號逸出。
- 三列與 JSON 三個 photos 的順序、pet_id、table、record_id、asset_id、position、path 完全對應。
- 原始 `original_created_at` 與附加 `added_at` 分別和來源比對；沒有用其中一個冒充另一個。
- 原檔路徑是穩定 asset ID 加真 MIME 的副檔名；ZIP 只有三個對應原檔及兩份 manifest；逐個原檔 bytes 等於 IndexedDB 讀出的原檔。
- CSV 公式字首加防護單引號；JSON caption 仍是完全相同的使用者原文，不把 CSV 的防護字元寫回原資料。

下載核對後，從正常兩步拆下入口移除這次第三張關聯，恢復原本兩張狀態，再接續原 fixture 的比較、拆下、上傳／重試、其他來源種類、完整 ZIP／空訪客還原、重載、配額與非同步來源案例。沒有刪掉或放寬既有斷言。

現有完整 fixture 亦實際通過：PNG 部分失敗重試不重複保存、健康／支出／追蹤三種來源、說明／順序／封面、更換取消、副本旋轉裁切、原圖取回、雙圖並看、兩步拆關聯、原商業資料／CT 不重記、20 主題與窄版、錯寵拒絕、實際完整備份／偽造跨寵拒絕／空訪客恢復及重載、延遲開啟不覆蓋新視窗、上傳時關閉不重開、quota 保留原 profile，以及直接相簿刪除 helper 的 metadata／關聯回滾和 bytes 清除。

## 提醒橋接實際核對

第一個議程後續事項經正常 UI 新增、保存、確認連結；在首頁／健康頁實際看見卡片，確認沒有為了顯示提醒而虛構 health_records。測試固定日期為台灣 2026-11-09，未更改產品的過期篩選。

實際點按下載 ICS，檢查穩定 UID、UTC 正負偏移與跨日、私人 notes 預設不輸出、明確勾選後才輸出；取消 notes 會撤銷舊私人 Blob URL、移除下載連結，重新準備不含 DESCRIPTION。使用真正 CRLF 的合成原文測試注入，確認只有一組 VEVENT；中文字與 emoji 逐實際 UTF-8 bytes 折行，每行不超過 75 octets。

已完成後續事項、取消議程、封存議程、A→B→A 換寵時，舊連結不能下載且原 URL 失效；首頁／健康頁狀態相符。另以真原檔、真正下載的完整 ZIP，讓 inspectGuestArchive 拒絕兩新模組共十種跨寵引用：議程來源／前次就醫／圖表／文件、交接文件／照片／用藥／大頭照、交付版本照片／文件。真正缺失的歷史來源仍可讀保存的原文快照，沒有把缺失當另一隻毛孩。

開始紀錄 pageerror 後再 reload，實際觀察完整啟動／整合程序無 pageerrors；沒有靠載入後才掛監聽忽略 bootstrap 例外。

## 實際命令與環境

工作目錄 `/workspace/work/two-cycle-development-20261109`。沿用已安裝 Playwright **1.64.1**，Python package 在 `/workspace/work/playwright164/playwright/__init__.py`；WebKit 位於 `/workspace/work/pw-browsers`。未重新下載依賴，測試只允許各自 localhost origin，使用合成資料及真正本機 IndexedDB／localStorage。

完整照片 runner `/tmp/cc2-photo-evidence-20261117/run_record_photos.py` 的內容是：

```python
from pathlib import Path
from playwright.sync_api import sync_playwright
from fixtures.record_photo_cases import run_record_photo_cases

with sync_playwright() as pw:
    run_record_photo_cases(pw, Path('/workspace/work/two-cycle-development-20261109'))
```

實際四個命令（每個獨立執行，沒有把一個引擎的結果沿用到另一個）：

```bash
env PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 PAWDAYS_BROWSER=chromium PAWDAYS_EVIDENCE_DIR=/tmp/cc2-photo-evidence-20261117/chromium python3 /tmp/cc2-photo-evidence-20261117/run_record_photos.py > /tmp/cc2-photo-evidence-20261117/record-photos-full-chromium-attempt1.log 2>&1

env PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 PAWDAYS_BROWSER=webkit PAWDAYS_EVIDENCE_DIR=/tmp/cc2-photo-evidence-20261117/webkit python3 /tmp/cc2-photo-evidence-20261117/run_record_photos.py > /tmp/cc2-photo-evidence-20261117/record-photos-full-webkit-attempt1.log 2>&1

env PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 PAWDAYS_BROWSER=chromium python3 tests/fixtures/agenda_reminder_bridge_cases.py > /tmp/cc2-photo-evidence-20261117/agenda-bridge-chromium-attempt1.log 2>&1

env PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 PAWDAYS_BROWSER=webkit python3 tests/fixtures/agenda_reminder_bridge_cases.py > /tmp/cc2-photo-evidence-20261117/agenda-bridge-webkit-attempt1.log 2>&1
```

`python3 -m py_compile tests/fixtures/record_photo_cases.py` 及 bridge fixture 的 Python 編譯亦通過。`PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` 會印出略過 host requirements 的訊息；那不是略過任何產品 fixture。

## 真正下載產物指紋

各引擎目錄都保存 `record-photos.zip`、`relationships.csv`、`relationships.json`、`app.sha256`。兩引擎的合成副本 asset ID 不同，所以 ZIP／manifest 不應被要求逐檔 hash 相等；兩邊都已逐原檔和各自原始 bytes 比對。

| 產物 | Chromium SHA-256 | WebKit SHA-256 |
|---|---|---|
| record-photos.zip | `e9f063a088d4a977e6512ed32b1638b30637d9cb78828bfd6179a682134c4b35` | `9745d596efabe6e939aba4d1958e2410affcf14e8c300a55166a0e37cf42fc4b` |
| relationships.csv | `c1f07b3e6fd00432707109f206e73723b4cbd31be051ad863e7efe2830023e85` | `5c942a9762727a7ea8c7bfdbde76e02cf9aeed521c22d106f726caa56ffe7177` |
| relationships.json | `4c3eb3ac9ce84d1ea6bfdb58c0cfb3e7e71e61fb7b11104ab241553db1cf1261` | `4a3da7917b2824d65cd2296351f86cb450553c995949870178ca55e59d731231` |

## 歷次失敗與證據保留

本次使用新目錄及 attempt1 檔名，沒有覆寫之前 root 保存的 fail logs。新 PASS 不反寫舊失敗狀態。

先前 bridge 建測時遇過 sandbox 無法開 localhost socket、預設 Playwright 找不到 WebKit、共用 seed 故意包含不合法用藥日期而被完整備份拒絕；已分別以授權的 localhost 執行方式、既有 1.64.1 環境及本 fixture 合成用藥前置資料修正。它們不是產品成功，也沒有靠放寬保存／日期驗證取得綠燈。曾發現「取消私人 notes 後仍可下載舊私人檔」產品問題，已由 root 修正並被上列正常 UI 回歸覆蓋。

## 新整合候選的後續驗證

root 在上述完成後合併新 Claude 內容並恢復環境，指示以本機 `05f7182`／新 app `c769a4a4…33c8` 再驗。**此段建立時尚未執行新候選，不把 798f 的 PASS 沿用到它；結果待下一段追加。** 新回合使用另一目錄保存，798f 日誌與產物保持原樣。

## 尚未驗證的範圍

本證據沒有啟動雲端 CI、操作正式 Supabase／Auth、真實帳號或推播，也未執行真 iPhone Safari／Files／照片 picker／麥克風／Calendar／VoiceOver。WebKit 不等於真 iPhone。這兩份 fixture 通過不代表全站每項功能、177 主清單、公開發行或正式雲端驗收完成。
