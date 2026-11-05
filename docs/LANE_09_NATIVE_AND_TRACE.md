# 原生路線 B：Capacitor 殼與小工具契約

日期：2026-11-05。對應 PD-09-05、PD-09-06、PD-09-07、PD-09-08。PD-09-01 至 PD-09-04 的行事曆匯入仍沿用 [日常提醒](DAILY_REMINDERS.md)，本輪沒有改那條流程。

**狀態：骨架與資料契約，不是驗收完成。** 草稿在 [PR #24](https://github.com/versonever-cpu/PawDays/pull/24)，分支 `cursor/lane-09-capacitor-widget-9955`，目標是 `develop`。沒有上架、沒有 TestFlight、沒有在 iPhone 上跑過 WidgetKit，也沒有把 PD-09 任一項勾成完成。清單檔與 `docs/STATUS.md` 本輪故意沒改，所以那些勾選維持原樣。

2026-10-29 的決策曾寫在未合併的 PR #12。本檔是目前 develop 上的說法：路線仍是持有人定的路線 B，這一輪補上可檢查的快照契約、假資料，以及尚未編譯的 iOS 來源。

## 這一輪實際加上的東西

- Capacitor 8.6.0 的 iOS 殼設定，放在 `native/capacitor/`。網頁本體仍用現有靜態檔，不重寫 Swift 畫面。
- 小工具優先序只寫在 `native/widget/snapshot-contract.mjs`。Swift 只顯示這份快照已經算好的字，不自己重排。
- 四份假資料在 `native/widget/fixtures/`。刷新前、刷新後、沒有提醒、提醒已完成，都有寫死的預期文案。
- Widget 擴充與 Capacitor plugin 的 Swift 骨架在 `native/ios-widget/`。沒有 Xcode 專案，也沒有加入任何 target。
- 本機檢查：`node native/widget/check-widget-contract.mjs`。沒有接進 `ci.yml` 或 `tests/run_all_local.sh`。

沒有改 `app.js`、`sw.js`、`index.html`、`style.css`、`backup.js`、推播的 v39 SQL、`push-dispatch`，也沒有改正式庫或 `main`。

## 已定案的路線

持有人在 2026-10-29 選定路線 B，並在 2026-11-05 維持這個選擇。

| | 路線 A｜只做網頁推播 | 路線 B｜Capacitor 殼＋必要的 Widget 擴充 | 路線 C｜整支用 Swift 重寫 |
|---|---|---|---|
| 主畫面／鎖定畫面小工具 | 沒有 WidgetKit | 要另寫擴充；只包網頁不算完成 | 做得到 |
| 提醒 | 只有加到主畫面的網頁能收推播 | 本機預排與推播都要。推播沿用既有網頁路線，本輪沒有改 | 同一套 iOS 能力，但畫面要重做 |
| 現有網頁與測試 | 全部留著 | 網頁留著，另外給小工具一份快照 | 現有瀏覽器測試不能直接當成品 |

路線 A 做不到小工具。路線 C 要重做已經測過的網頁。所以採用路線 B。外殼本身仍然不算 PD-09-05 完成；還要有真的小工具資料、權限、刷新與撤銷。

## 小工具顯示優先序

下面這段就是程式在做的事，假資料也照這個結果斷言。主畫面只顯示排序後的第一個。

1. 已到時間的項目，然後今天稍後的項目，然後未來的項目。
2. 同一層先比時間，再比 id。id 沿用首頁前綴，所以同一時間 `med:` 在 `obs:` 前面，`obs:` 在 `routine:` 前面。
3. 今日觀察不標成「已到時間」。它的排序時間固定為當天 23:59，和首頁待辦一樣。畫面上的時鐘與本機預排仍用飼主設的時間。
4. 已吃藥、已略過，都不算還需要提醒。
5. 完全沒有設立提醒時，主標題改成「已陪伴 N 天」。
6. 有設立提醒、但這一陣子沒有待辦時，主標題是「今天的提醒已完成」，不改成陪伴天數。
7. 群組不進小工具。快照只收一隻毛孩。
8. 小工具裡不能按完成。按一下只準備打開 App。完成用藥或照護仍要走 App 裡既有的儲存，避免繞過整筆交易。

陪伴天數沿用 App 既有算法，不另造一套：

- 還在身邊：由收編日起算，含當天。`2026-07-01` 到 `2026-11-05` 是 **128** 天。文案用持有人指定的「已陪伴 128 天」，不是畫面上的「相伴第 128 天」。
- 已有彩虹日：天數停在那一天，和首頁紀念天數一樣。假資料 `2024-01-01` 到 `2024-01-10` 是 10 天，副標註明紀念模式。

### 假資料：麻糬，2026-11-05 08:10（台北）

有這些提醒：08:00 心絲蟲（已到）、09:00 刷牙、21:00 關節保健、20:00 的今日觀察「食慾」、明天 08:00 腸胃。

刷新前（`fixtures/reminders-priority.json`，revision 1）：

- 順序：心絲蟲、刷牙、關節保健、食慾、腸胃。
- 主標題：**心絲蟲**。副標：`麻糬 · 08:00 已到時間`。
- 今天仍要處理 4 件。明天的腸胃不計入這 4 件。
- 鎖定畫面：`4 件 · 心絲蟲、關節保健`。

08:20 寫入 revision 2，心絲蟲已吃藥（`fixtures/reminders-after-refresh.json`）：

- 主標題改成 **刷牙**。
- 鎖定畫面：`3 件 · 關節保健`。件數仍含刷牙、關節保健、食慾；藥名只留還沒處理的藥。

若較新的 revision 2 已經在小工具上，再送一次 revision 1，畫面維持刷牙。這就是「可留舊資料直到刷新」：沒有較新的寫入，就不清空、也不退回舊版。

沒有任何提醒（`fixtures/companionship-only.json`）：

- 主標題：**已陪伴 128 天**。
- 鎖定畫面：`0 件 · 無藥名 · 已陪伴 128 天`。

有設立心絲蟲、但今天已吃完且沒有下一筆（`fixtures/reminders-all-done.json`）：

- 主標題：**今天的提醒已完成**。
- 鎖定畫面：`0 件 · 無藥名`。
- 不改成陪伴天數。快照裡仍帶 `companionshipDays: 128`，本輪版面不用它當標題。

## 鎖定畫面

預設樣式是 `count-and-names`：件數與藥名都要出現。

- 藥名是今天仍要處理的藥，依優先序、不重複。最多先列 3 個，其餘寫「等 N 種藥」。
- 今天沒有藥、但下一筆是藥時，件數是 0，藥名仍寫那一筆。例如 `0 件 · 腸胃`。
- 今天只有刷牙、沒有藥時，寫 `1 件 · 無藥名`。件數與藥名位置都在，藥名位置明示沒有。
- 2026-10-29 留的開關是 `count-only`。選了之後，畫面上的單行只剩 `4 件`，但快照裡的 `medicationNames` 仍保留藥名，方便再換回來。這不是預設。
- 圓形鎖定畫面（`accessoryCircular`）放不下藥名，只顯示件數。藥名在單行與方塊那兩種。這是版面限制，不是把預設改成只顯示件數。
- 方塊在有提醒時是兩行：件數，然後藥名。沒有提醒時第三行才是陪伴天數。

解鎖前，旁邊的人可能看到藥名。這是持有人要求預設顯示藥名時就已經知道的事。

## 主動更新與舊資料

快照帶著已經排好的 `timeline`。相鄰兩筆至少間隔 5 分鐘；中間隔太近的時間會併到前一筆之後 5 分鐘。假資料 08:10、08:12、09:00 會變成 08:10、08:15、09:00。

Swift 骨架用 `Timeline(policy: .after(nextRefreshAt))` 要求系統稍後再向 App 要新的時間表。這只是要求。WidgetKit 有預算，不保證準時，也不能寫成「固定每分鐘更新」或「通知永不延遲」。PD-09-07 因此仍未驗收。

`staleAllowed` 在契約第 1 版必須是 true。小工具不因為 `generatedAt` 是昨天就把畫面清成空白。登出、換帳號、家庭撤權、刪除毛孩要另寫一份更**新**的清空快照，理由分別是 `logout`、`account-switch`、`family-revoke`、`pet-deleted`。清空後只顯示「請開啟 PawDays」，不留毛孩名字與藥名。

比較舊的清空不會蓋掉比較新的快照。所以清空時 revision 必須往上加。App 目前還沒有在登出或撤權時呼叫這個寫入，PD-13-10 仍未做。

## App Group 契約

| 項目 | 值 | 狀態 |
|---|---|---|
| App Group | `group.app.pawdays.shared` | 佔位，尚未在 Apple 開發者帳號登記 |
| UserDefaults 鍵 | `pawdays.widget.snapshot.v1` | 與 Swift 常數相同，檢查會對這兩個字串 |
| 另一份檔名 | `widget-snapshot-v1.json` | 預留給超過 UserDefaults 體積時使用；本輪沒有寫檔 |
| Widget kind | `PawDaysTodayWidget` | 尚未加入 Xcode target |
| 深層連結 | `pawdays://today?petId=…&item=…` | App 與 Xcode 都還沒註冊，點了不會打開對應紀錄 |
| 快照上限 | 32KB | 不含照片、信箱、權杖、劑量、備註 |

`UserDefaults(suiteName:)` 回傳有值，也不代表 App Group 已經啟用。plugin 回傳的 `verifiedOnDevice` 固定是 false。

## 怎麼把現有網頁包進殼

網站仍由 Netlify 發那十個公開檔。殼只在自己的 `www/` 放一份複本，不改發布清單。

在 Mac 上：

```text
cd native/capacitor
npm install
npm run sync-web
npx cap add ios
```

`sync-web` 複製 `index.html`、`app.js`、`backup.js`、`sw.js`、`style.css`、`config.js`、`manifest.webmanifest` 與三張圖示，並把 `pawdays-widget-bridge.js`、`snapshot-contract.mjs` 放進殼。橋接用的那行 script 只寫進 `www/index.html` 複本，倉庫根目錄的首頁不會被改。`sw.js` 是原樣複製，推播監聽沒有在這輪修改。

然後才在 Xcode：

1. 建議部署目標 iOS 16.4。這個數字還沒寫進工程檔，因為工程檔還沒產生。16.4 是為了和既有「主畫面網頁推播」的系統要求對齊，不是已經測過。
2. 新增 Widget Extension，把 `native/ios-widget/` 的 Swift 檔加進這個 target。`Info.plist` 與 entitlements 是要併進去的片段，不是一支能直接編譯的完整 App。
3. App 與小工具兩個 target 都加上同一個 App Group。正式識別碼若不用佔位字串，要同時改 JavaScript 與 Swift 常數。
4. 不要把 `server.url` 指到正式網站。骨架用殼裡的複本。
5. `npx cap add ios` 產生的 `ios/`、`android/` 目錄已列入忽略，不要把 CocoaPods 產物提交進來。

先執行 `npx cap sync`、卻還沒執行 `sync-web` 時，包到的是佔位頁，不是 PawDays 本體。

網頁複本載入橋接之後，`PawDaysNative.publish(input)` 才會組快照。`app.js` 還沒有呼叫它。原生 plugin 不存在時，回傳 `native-plugin-missing`，不會假裝已經寫進小工具。

## 提醒：本機預排與推播分開

持有人要求兩種都要。

- **本機預排**：`buildSnapshot` 會產生未來 7 日、最多 64 筆的描述。識別碼固定為 `pawdays.local.v1:毛孩:種類:資料 id:日期:時間`，同一格再寫一次是取代，不是再加一筆。已經過去的時間不補排。預設通知標題是「PawDays 提醒」，內文是「有一項用藥提醒」這類通用文字，不含劑量。只有 `showNotificationDetail: true` 才把毛孩名與項目名放進內文。Swift 的 `syncLocalNotifications` **直接拒絕**，因為還沒接上 `UNUserNotificationCenter`。權限、改期、專注模式、低耗電都還沒測。
- **推播**：仍是既有網頁路線（v39、push-dispatch、service worker）。本輪沒有改那些檔案，也沒有在殼裡重做一套推播。Capacitor 的 WKWebView 能不能收到現有 Web Push，沒有實機證據，不能當成已接通。

行事曆匯入仍是飼主可另選的入口，不是唯一提醒。

## 本輪檢查了什麼

在 Linux、沒有 Xcode 的環境：

- `node --check` 通過：`snapshot-contract.mjs`、`pawdays-widget-bridge.js`、`check-widget-contract.mjs`、`sync-web-shell.mjs`、`tests/test_widget_snapshot_contract.cjs`。
- `node native/widget/check-widget-contract.mjs` 通過。內容包含上面的假資料刷新、舊 revision 留著、登出清空、5 分鐘併格、群組與 email 被拒絕，以及殼複本含十個網站檔與橋接腳本、根目錄首頁未被改寫。
- `cd native/capacitor && npm install` 安裝 `@capacitor/core`、`@capacitor/ios`、`@capacitor/cli` 8.6.0。
- `npx cap --version` 是 8.6.0。`npx cap ls` 與 `npx cap sync` 在還沒有 `ios/` 目錄時結束碼為 0。`cap sync` 當時只碰到佔位頁。

沒有做的檢查：Xcode 編譯、WidgetKit 模擬器或真機、鎖定畫面、通知授權、登出後小工具是否真的清掉、家庭撤權、App Store 與 TestFlight。

## 還沒做、不能勾選

- Apple 開發者帳號、憑證、已登記的 App Group、Push entitlement、TestFlight。
- 把 Swift 檔加進實際 target 並編譯。
- `app.js` 在待辦改變、登出、換帳號、撤權時呼叫 `publish`／`clearWidget`。
- `pawdays://` 打開對應的今日紀錄。
- 本機通知真的排進系統，以及和既有網頁推播同時存在時會不會重複響。
- WKWebView 裡的 Web Push。
- 小工具刷新預算的實測。PD-09-07 不能勾。
- 圓形以外的鎖定畫面，在真機上是否完整顯示件數與藥名。
- PD-09-05 至 PD-09-08、PD-13-10 的驗收。

只做出能打開網頁的殼，或只讓這份文件裡的假資料在 Node 裡印出正確句子，都不算這些項目完成。
