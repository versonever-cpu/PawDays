# V2.6.2 空窗暫代變更覆核

僅 develop、PR #6 維持草稿。工作中再次讀到 Claude 的 84929fb 更新，已保留該提交的 SQL／權限測試與狀態文件；本輪未自行新增或套用 SQL。初始起點為 develop `d9d7b9ac4d71952cd7997fb0dfba7fb0d2fa2dd2`，135 檔來源逐 blob 核對。PR #9／#10 均是指向 develop 的未合併草稿；本輪比對後採納 #10 的相關前端，不直接覆蓋分支或合併 main。

## 已核實的舊 CI

WebKit blur 修正 `f5749fbe6e0bdae7893ebb567d0f70f7815ace14`：[Actions 40866478052](https://github.com/versonever-cpu/PawDays/actions/runs/40866478052) completed/success。browser-smoke 與 Safari-engine mobile testing 均 success，兩工作中的維護與保留新測試確實執行成功。

## 差異與修正

| 項目 | 覆核結果與改良 |
| --- | --- |
| PR #9 的 180 天 | develop 已有預設 180，但儲存「關閉」仍寫 90；修正關閉再開的循環並補回歸 |
| PR #10 的體重換算 | 重現 4.2499 kg 切公克被取整為 4250 g；改為字串精確位移，過細數值持續拒絕，不能藉切單位成為可保存值 |
| 大數字鍵盤 | 重現選取文字仍尾端附加、隱藏／停用欄位仍顯示鍵盤；支持游標、選取取代、退格、清除、完成輸入、正確目標與儲存中停用 |
| 數值限制 | 文字鍵盤仍須遵守原 min／max／step；測試活動時長及自訂圖界線，錯誤保留輸入 |
| 手機排版 | 日期與單位並排、精簡重複說明、單位符號放前；完整鍵盤與儲存鍵可見，保留精度與測量日期 |
| 主題與未完成框 | 保留所有新增色系與深色底；以 20 組偽資料完成／未完成往返、綠色及收合測試，框線另檢查 3:1 對比 |
| 六語骨架 | 66 鍵及插值一致，損壞／原型屬性名稱一律安全回退繁中，逐句改善用語；明示部分介面未翻譯，不改使用者名字／紀錄，不宣稱已獲真人母語者簽核 |
| v29 保留前端 | 只保存 enabled:false 的待啟用計畫；說明先封存與 30 天緩衝後才可永久刪除，正式啟用前仍需核對筆數、範圍與備份 |

語言原始參考與詳細入口：[I18N_AND_DISPLAY.md](I18N_AND_DISPLAY.md)。目前仍未全站翻譯、未做實體 iPhone 或正式 Auth 端對端驗收。

## 其他協作者內容保留

- Claude 的 v29／v30 SQL 及測試、封存 ZIP v5 防漏／拒絕不支援恢復等內容保留。84929fb 的文件回報 v29 已由 Claude 套用、v30 尚未套用；本輪未自行操作正式庫，也未因後端出現而啟用任何保留計畫。
- 不恢復已由 Claude v29 取代的舊 `completed-retention-review-only.sql`；本輪沒有修改或套用任何 SQL／RLS。
- offline-queue.js 仍是未接入 App 的既有獨立草案，沒有新增離線寫入／啟用器。家庭共享與其他未授權模組沒有開發。
- 主題、鍵盤與多語採納 PR #10 的原方向，並在最新 develop 內容上做必要修正；PR #9 的其他波次／進場動畫草案未帶入。

## 本輪驗證紀錄

本機第一輪 70/71：ZIP 恢復的既有瀏覽器 click timeout；單獨同來源重跑通過，未改產品或放寬測試。六語全尺寸測試初次亦在長表單 click timeout；精簡排版後完整往返通過。最終前端本機整組 71/71 通過；其後追加損壞語言設定的安全回退檢查。同步 84929fb 後，兩項新增權限 PGlite 測試另跑通過。CI 已通過，詳見下方最終證據。

測試均為隔離偽資料，沒有正式帳號資料改寫。沒有要求持有人按 iPhone 按鈕。


## 最終證據

- 受測程式 SHA：`c71150ee965a61ffe2ec8c815296b63028410054`。
- [Actions 40893470403](https://github.com/versonever-cpu/PawDays/actions/runs/40893470403)：completed/success；`browser-smoke` 與 `Safari-engine mobile testing` 兩工作均成功。
- 兩引擎的 `Reviewed frontend handoff boundaries`、`Locale drafts, gram keypad and optional dark colors`、既有 V2.6.2 維護與保留設定測試確實執行成功，未以 skipped 當通過。
- 本機 71/71；追加損壞語言設定的安全回退檢查成功。同步 Claude 84929fb 的兩項權限 PGlite 檢查亦成功，沒有修改 SQL。
- 本輪遠端 diff 僅 11 個前端／測試／文件路徑，SQL 變更數為 0；新來源的 11 個 blob 與本機一致，Claude 的 SQL 與測試保持原樣。main 仍為 `bc9a1deb6a887c5035c5e396243a0d47fd0c1ef1`。
- 相同 SHA 的 Netlify deploy-preview 狀態 success。瀏覽器實際顯示 Netlify Team protection／私人站，要求受邀帳號登入，無法進入 App 畫面；沒有嘗試登入或請持有人處理。來源頁首為 V2.6.2，不能把部署成功狀態當成部署畫面已驗證。
- PR #6 全程草稿；一次性 CI 標記已在兩工作啟動後移除。後續僅補本節等驗證文件，瀏覽器程式與已測 SHA 一致。
