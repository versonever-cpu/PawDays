# V30｜登入帳號離線佇列（PD-20-02 草案，approval-required）

狀態：**未套用正式庫（持有人 2026-10-30 定案維持未套用）。** 和 PR #13 的家庭版 SQL 是不同檔案，家庭版改名 v31。 前端佇列是獨立模組，還沒接到 App。 畫面行為完全沒變，登入帳號離線時仍然不能寫入。2026-10-29（Claude）。
落實 [離線同步與冪等寫入設計.md](離線同步與冪等寫入設計.md) 第 1～4、7、8 點；照片（第 5 點）不在本草案。

| 部分 | 檔案 | 驗證 |
|---|---|---|
| 伺服器帳本與冪等 RPC | `supabase/patches/v30-offline-op-ledger-approval-required.sql` | `tests/check_offline_ops_pglite.mjs` 36 項，已加入 `npm run test:database` |
| 本機佇列 | `offline-queue.js`（`window.PawDaysOfflineQueue`） | `tests/test_offline_queue.py`，用真實 IndexedDB 跑；CI 跑 Chromium 和 WebKit |

## 伺服器：`pawdays_apply_op(op_id, table, op, row, base)`
- **冪等**：`client_operations` 以（帳號, op_id）為主鍵。同一個操作重送 10 次只寫入一筆，每次都回傳第一次的結果。同一個 op_id 換了內容再送會被拒絕。
- **不覆寫**：修改和刪除必須附上最後看到的整列（base）。雲端目前那列和 base 不同時，回傳 `conflict` 加上目前內容，不做「最後寫入者勝」。
- **用藥衝突**：兩台裝置記同一個用藥時段時，第二筆會回傳 `conflict`（原因 `unique_slot`），第一筆維持原樣。
- **邊界**：
  - 只接受 6 張表：日記、健康紀錄、基金、散步、日常觀察、用藥紀錄。毛孩、藥物、例行照護、照片走各自的專用 RPC。
  - 紀錄 ID 必須由前端先產生；不可以指定別的帳號；不認識的欄位會被拒絕。
  - `id`、`owner_id`、`pet_id`、`created_at`、`revision` 這類欄位不能改。
- **原子性**：資料寫入和帳本寫在同一個交易裡。帳本寫入失敗時，資料寫入也會一起還原（測試裡有用 trigger 模擬）。
- **權限**：security invoker、`search_path=''`、anon 不能呼叫、各表 RLS 照常生效。帳本只能新增、讀取、刪除，不能修改；超過 30 天的帳本紀錄會在下次操作時順手清掉。
- **帳號隔離**：B 帳號看不到 A 的帳本；即使 B 用了同一個 op_id，也是 B 自己的命名空間；B 無法寫入或修改 A 的資料。

## 本機：`offline-queue.js`
- 每個帳號一個 IndexedDB 資料庫，名稱含帳號 UUID。重開 App 後佇列還在；換帳號看不到前一個帳號的待同步資料，也不會把它送出去。
- 加入佇列時就產生 op_id，之後每次重送都用同一個。
- 送出時依加入順序，每筆送出前都確認目前登入的帳號沒變：
  - 網路錯誤就停在原處，資料保留。
  - 伺服器回應格式不對也停下，資料保留。
  - 某筆回傳 conflict 時，這筆留在佇列；同一筆紀錄後面的操作暫停，其他紀錄照常送出。
- 不會自動丟棄資料。只有使用者明確「放棄這筆」或「清除此帳號佇列」才會刪除，而且只影響那個帳號。
- 上限 2000 筆、每筆 20 KB，超過時拒絕加入並提示。

## 接上 App 前還要做的事（依序）
1. **持有人核准**後，以 migration 把 v30 套到正式庫，讀回 RLS 和函式權限。
2. 在 `index.html` 和 `sw.js` 加入 `offline-queue.js`。sw.js 要換快取名稱，這兩個是共用檔，需和 Grok、ChatGPT 協調時段。
3. `app.js` 的 cloud `write()`：
   - 離線或網路錯誤時改成加入佇列，畫面標示「只存在這台裝置」。
   - 連線後依序送出，畫面依序顯示「傳送中」、「雲端已確認」、「衝突待處理」。
   - 不可以在還有未送出的操作時顯示「已同步」。
4. 衝突處理畫面：並列「這台的版本」和「雲端目前的版本」，提供三個選擇：保留雲端、用我的版本再送一次（以目前雲端內容當 base、產生新的 op_id）、放棄這筆。用藥衝突要特別標示，不能預設覆蓋。
5. 登出時：佇列保留但鎖住，不顯示內容；提供「匯出後清除」。這牽涉個資政策，需持有人決定。
6. 真機驗收：iPhone 主畫面 PWA 斷網記錄、重開、恢復連線；兩台裝置交錯修改；切換帳號。

## 已知限制
- 照片和 Storage 不在本草案範圍（需要另外的補償清理設計）。
- 家人共享（v28）啟用後，照顧者的寫入權限要重新檢查。目前 RPC 一律以 `owner_id = auth.uid()` 為準，照顧者會被拒絕，這是安全的預設。
- 帳本 30 天後會清除。超過 30 天才重送的操作就沒有冪等保護了：新增會因為 ID 已存在而走 `id_exists` 判斷（內容相同視為已套用），修改和刪除仍受 base 檢查保護，所以不會重複寫入，但結果可能顯示為 conflict。

## 2026-10-30 安全修補（Claude，仍是草案、未套用）
**問題**：舊草案讓登入者可以直接對 `client_operations` 做 INSERT／DELETE。
- 直接 INSERT 一筆假的「已套用」紀錄，之後真正送出同一個 op_id 會被當成重送，資料就不會寫入。
- 直接 DELETE 帳本，30 天內的舊操作重送時就失去冪等保護。

**修法**（`supabase/patches/v30-offline-op-ledger-approval-required.sql`）：
- 登入者對帳本只剩 SELECT（只看得到自己的列）。重跑時會移除舊的 insert／delete 政策和權限。
- 寫入與 30 天清理改由 `pawdays_private.ledger_record` 執行：security definer，放在 API 不公開的 `pawdays_private` schema，而且必須持有 `pawdays_apply_op` 在同一交易內產生的一次性憑證（用過就清掉）。
- `pawdays_apply_op` 本身仍是 security invoker，資料寫入照樣受各表 RLS 約束。

**驗證**：
- PGlite（`tests/check_offline_ops_pglite.mjs`）：
  - 偽造 INSERT 被拒，同一個 op_id 的真實操作照常寫入。
  - 直接 DELETE 刪不到任何列，重送仍然回傳 replay。
  - 猜憑證或不帶憑證直接呼叫私有函式都被拒。
  - 同一交易內，憑證用過就清空。
  - 從舊草案升級時，舊政策會被移除。
- 反向測試：把 INSERT 權限加回去、或拿掉憑證檢查，測試都會失敗。
- **本機 PostgreSQL 16 真雙連線**（`tests/pg16/v30_ledger_race.sh`，2026-10-30 實跑通過）：
  - 同一個 op_id 兩條連線同時送出：第一條 applied；第二條因帳本主鍵衝突整筆回滾（拿到錯誤，不是假的 conflict）。重送後拿到 `replayed=true`，日記 1 列、帳本 1 列。
  - 兩個不同 op_id 用同一個 base 改同一列：一條 applied，另一條 `changed_elsewhere`，最後內容是先完成的那一條。
  - 以 authenticated 身分直接 INSERT 被拒，DELETE 刪不到任何列。
- `offline-queue.js` 遇到伺服器錯誤時，操作保持 pending、下次再送，正好會拿到 replay，前端不必修改。

**限制**：私有函式靠「schema 不公開＋一次性憑證」防護。能直接連資料庫執行任意 SQL 的人（不是透過 API 的 App 使用者）理論上可以自己設定憑證；這類連線本來就不該提供給一般使用者。
