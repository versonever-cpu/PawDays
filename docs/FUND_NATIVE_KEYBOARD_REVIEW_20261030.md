# iPhone 金額輸入與分攤零錢覆核（2026-10-30）

本輪產品程式提交：`7e9b9ee7129fd5e51ddb96beac519928ad614bc6`；測試等待修正：`3b14486bb899c28d7cc7cab9f33646284d961e67`。基於 `6ee9adafcea45a8ba59fc1991fdbe11f06965448`。PR #6 維持 Draft。只在 develop，未改 main 或正式資料、未套 SQL、未變更登入與付費設定。

## 問題與修正

持有人提供 iPhone 畫面：一般基金上方金額欄無法直接叫出數字鍵盤，表單下方卻有自製鍵盤，需要捲動才能輸入。既有 develop 已將一般支出、存入、編輯、目標改為原生數字欄位，透過 `data-native-keypad=1` 排除自製鍵盤；Claude 的 `030e8bd` 同步修正共同支出。本輪保留這些修改，新增手機觸控焦點的獨立驗證。

回歸時另重現：共同支出平均分攤會產生 333.34 元或 0.33 元等紀錄，原本一般編輯欄位卻只接受至少 1 元的整數，導致只改備註也無法保存。本輪對已有分角的紀錄使用原生 `inputmode=decimal`、`min=0.01`、`step=0.01`；以字串拆解成整數分計算，保留原額，不使用浮點乘法取整。一般整數新增與目標仍沿用既有整數規則。

`app.js` 的離線診斷與 `sw.js` 的程式殼快取版本同步更新，確保同一份公開程式資產可更新；不快取帳號資料或私密照片。

## 實際驗證

- `tests/run_all_local.sh` 完整 93/93 通過，包括隔離 PGlite、舊備份／照片、帳號競態、基金、CSV、觀察與群組測試。此輪完整本機 Chromium 使用 Playwright 1.56.0／Chromium 141；後續對齊 CI 的 Playwright 1.64.1／WebKit 27.2。
- `test_fund_native_keyboard.py` 使用手機與觸控模式，實際 `tap()` 上方欄位取得焦點，確認沒有下方自製鍵盤，驗證支出 369、存入 1000、編輯、目標，並保留其他表單的既有鍵盤。
- 新增 333.34／0.33 元只改備註、精確修改 1.15 元、0.01／0.29 元邊界；拒絕科學記號、十六進位、三位小數、零、負數、超額；另一筆分攤紀錄不變。舊程式在新案例失敗，修正後 Chromium 與 WebKit 通過。
- 日期評估表測試先前在 WebKit 讀取錯誤提示太早；`test_pet_detail.py` 改以 Playwright expectation 等待指定提示，兩引擎都通過。產品的日期規則不變。
- 完整 WebKit 初輪使用舊版時，離線重開得到引擎內部錯誤；對齊 CI 1.64.1 後，同一離線案例通過，未刪除案例。較新版完整回歸另抓到 `test_observations_cloud.py` 對「已寫入、重新讀取失敗」提示的立即斷言；後續等待指定提示，原 4 筆資料與帳號競態檢查保留，獨立重驗通過。
- 公開發布建置精確只有既定 10 個資產；174 項清單一致性檢查為 0 錯誤。未將未完成的上架項目勾成完成。

本機 Playwright 1.64.1 的 WebKit 完整 55 支初輪 54 支通過；雲端觀察提示等待修正後，該支獨立重跑通過；ZIP 損壞／還原案例另以 WebKit 重驗通過。

GitHub 首輪 `40942015400` 的 WebKit 全綠，但 Chromium 的 ZIP 損壞檔檢查依賴固定 300 毫秒，讀取結果過早。後續 `test_guest_restore.py` 改為等待成功畫面或表單錯誤／指定提示，再核對資料沒有改變；沒有放寬 CRC、檔案路徑、照片原始 bytes、空白本機與回滾的斷言。

最終 GitHub CI 結果：[GitHub Actions 40943145541](https://github.com/versonever-cpu/PawDays/actions/runs/40943145541)，受測 SHA `3b14486bb899c28d7cc7cab9f33646284d961e67`，browser-smoke 與 Safari-engine mobile testing 均 completed/success。兩份工作日誌確認基金原生數字欄位與雲端觀察案例實際執行；Chromium 日誌另確認 ZIP 損壞／空白本機還原案例通過。

測試環境補註：本機 WebKit 所需的 Ubuntu 函式庫下載、解壓至工作區使用；啟動包裝器保留該函式庫路徑。系統 ldconfig 不含工作區路徑，因此略過的是套件的主機函式庫預檢；實際瀏覽器及所有測試仍有執行，沒有跳過測試案例。CI 使用其原有正常瀏覽器環境。

## 與 Claude 的邊界與剩餘驗收

Codex 負責一般基金輸入與編輯、觀察日期／小時／日總量／品牌、快速範本／再記、基金分頁／分類、CSV 與相應測試。Claude 繼續負責群組、`backup.js`、v29/v30/v32/v33 草案及安全測試；本輪相對最新 parent 沒有改動那些 SQL 或群組區段。已保留其 `7832ebc`、`030e8bd` 與 `6ee9ada` 報告。

後續可延續原十項工作單與最新 [Claude 回報](CLAUDE_GROUP_REPORT_20261030.md)，以原始碼與新測試為準，不重做已完成的本機功能。Cloud 群組仍未開通，自訂基金分類／觀察範本的本機偏好仍未納入完整 ZIP；正式 SQL 套用、可信照片清理執行者及正式登入 API 端到端驗證不在本輪完成範圍。

實機仍須確認：Safari／主畫面 App 點金額欄後的原生鍵盤、鍵盤佔用空間與收起、系統分享／存檔。WebKit 的 DOM 與觸控驗證不等於 iPhone 系統鍵盤實測。Netlify 預覽狀態 success，但未登入的程式資產請求回 401；沒有宣稱已從遠端預覽驗證畫面。

數字鍵盤模式依 [HTML inputmode 規範](https://html.spec.whatwg.org/multipage/interaction.html#attr-inputmode) 提示瀏覽器選擇；實際鍵盤由裝置決定。

## 收尾時的並行提交

CI 完成後讀回 develop 已前進到 Claude 的 `63785fa8afc24005b4e411eb4aef1c1f9ddacd8b`：PD-17 本機文件、ZIP v7 與未套用 v35 草案。全部保留。本輪逐段比對確認原生基金欄位、零錢解析、基金編輯保存及自製鍵盤排除仍與受測程式相同。上述成功 CI 對應 `3b14486`，不能當成新 PD-17／ZIP v7 的驗收證據；該新模組由 Claude 繼續回歸。此文件的最後提交只補文件，不覆寫其程式。
