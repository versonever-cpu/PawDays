# 十輪整合獨立審查（2026-11-09）

本次只讀審查八個新增 workbench 模組與共用核心、Claude 按鈕規格／稽核，以及市場照護的非同步防護修正。審查代理只新增本文件及 `tests/test_control_accessibility_audit.cjs` 的隔離回歸；沒有修改產品來源、工作板、正式庫或瀏覽器流程。以下「已修來源」不等於雙引擎／真機驗收，最終執行證據由 root 統一記錄。

| ID／程度 | 確認問題 | 修正及驗收責任 |
|---|---|---|
| IR-01／P1 | CSV 體重預演原先接受大於 0、至 500 kg 與六位小數，但原 App `parseWeight` 只接受 0.01 至 499.99 kg、每 0.01 kg／10 g。500、0.001、1.001 kg 被誤標為格式可用；原 fixture 也把 500 當正例。 | 已交循環 7／8 代理。來源改為直接呼叫原 `parseWeight`，fixture 補 0.01／499.99 正例及 500／0.001／1.001、1／10／1001 g 邊界；待 root 重建並完成雙引擎。 |
| IR-02／P1 | CSV 基金預演原上限 100000000000 最小單位，高於原 App `fundAmountMinor` 的 99999999900；10 億台幣及 999999999.01 美元會被誤標可用。 | 已交循環 7／8 代理。改為呼叫原 `fundAmountMinor`；保留所選幣別精度與無換匯規則，補最大值、超限及 0.01 美元案例。 |
| IR-03／P1 | 新 `mcLinkGoogle` 在 `await linkIdentity()` 後才檢查來源，但 SDK 預設先於 Promise 回傳執行重新導向。等待期間切換帳號／畫面，外層檢查無法阻止晚到的 OAuth 導向。 | 已交市場照護修正代理。改 `skipBrowserRedirect:true`，保留來源檢查後才由 App 導向 HTTPS、無帳密的回傳 URL；補延遲成功與來源切換案例。這是前端防護，未驗證真人 Google 綁定。 |
| IR-04／P1 | 新 `mcOrigin` 將無毛孩記為 `null`，但 `mcSameIdentity` 直接比較 `currentPet()?.id`，使無毛孩雲端帳號得到 `undefined !== null`，綁定入口與動作均被錯擋。 | 已交市場照護修正代理。兩側統一空值為 null；補沒有毛孩的已登入帳號案例。 |
| IR-05／P2 | 用量稽核的 IndexedDB cursor 原先先取每筆 value，才按 key 排除別隻毛孩的照片／文件。未輸出外部資料，但可不必要地反序列化大附件。 | 已交循環 9／10 代理。照片／文件改依目前參照 ID 直接 readonly get；追蹤只讀三個已知 scope key。錄音保留既有版型所需的有界 cursor。 |

IR-03 已核對專案實際使用版本的官方來源：[`supabase-js v2.118.0` 的 `linkIdentityOAuth`](https://github.com/supabase/supabase-js/blob/v2.118.0/packages/core/auth-js/src/GoTrueClient.ts)。該版本在沒有 `skipBrowserRedirect` 時，於回傳前呼叫 `window.location.assign`。另查[官方 linkIdentity 參考](https://supabase.com/docs/reference/javascript/auth-linkidentity)；沒有臆測 OAuth URL 必定屬於哪個 Google 網域，未擅改 provider／redirect 設定。

## 按鈕稽核互審

Claude 的三種文字識別例外是有底線的無框連結、可讀標籤的底部分頁，以及有 3:1 底軌邊界的分段按鈕；文字仍須 4.5:1。一般無框、淡色按鈕不能僅因有文字而通過。這種限定例外符合目前產品排版方向，不必恢復每顆按鈕的黑框。

底部分頁還保留 `style.css` 的 `.tabbar button.selected:before`：22×3 px、`currentColor` 的選中標記，並有較粗字重；新樣式沒有移除此標記。因此沒有將淡膠囊底色本身未達 3:1 判為已確認缺陷。分段選中狀態則由實際按鈕 fixture 核對填色 3:1。

新增的隔離測試直接呼叫真正 `PawDaysControlAudit.inspect`，並非複寫判斷式。涵蓋普通淡邊按鈕必須失敗、三種可讀例外成功、三種淡字例外均失敗，以及淡色分段底軌必須失敗。已執行 `node tests/test_control_accessibility_audit.cjs` 通過；該指令目前屬本機 runner，不冒稱新增 CI 執行證據。

## 已檢查的保護與界線

- 核心在產生、準備及真正下載時比對帳號／毛孩、原紀錄快照與表單；取消或輸入變更會撤銷舊 Blob 連結，並以序號排除晚到結果。
- 給藥及收據工具只讀目前毛孩資料；收據遇其他毛孩的巢狀快照會排除原值，不補造完整歷史、不修改排程或自動連結。
- 活動只加總已知時長，未知不變成零；暫停差額、跨日及重疊是描述。帳本以 BigInt 累加最小單位、不同幣別分開，未標幣別的歷史限制有說明。
- ICS／CSV 都有檔案、列及欄位上限；不執行外部網址、提醒、重複規則或實際匯入。匯出文字採公式前綴防護與 HTML escaping。
- 個人分享稿的聯絡人、電話、晶片與自由健康／照護原文預設不選；搜尋不會將未選內容加入。覆蓋工具只報可量得的大小；錄音不在 ZIP、讀取失敗及未解碼均有明示。
- 新研究 JSON 可解析，登錄 10 個來源、10 循環對照、16 個補充列及 8 類待真實流程。文件已區分廠商聲明、個人經驗與技術標準；研究列、操作次數及主題掃描均不能當作新增功能或已完成主項。

本次沒有真人帳號、正式 PDF 上傳、iPhone 麥克風／背景推播或每日備份驗收。市場照護的前端防護不能取消已發出的請求，亦不能取代後端原子條件、孤立檔案整理及真正雙帳號測試。
