# Supabase 安全建議唯讀檢查（2026-11-16，Claude）

用 Supabase 官方 security advisor 讀正式專案 `hxcupkvuadxtdhmfrhbh`，再用唯讀 SQL 讀出相關函式內容逐一核對。**沒有改任何正式設定、資料或函式。**

## 結論
| 建議 | 數量 | 判斷 | 要做什麼 |
|---|---|---|---|
| Leaked Password Protection Disabled | 1 | **確認仍未開啟**（advisor 11/16 仍列出） | 站長已授權開啟；等站長登入 Supabase 儀表板後由 Claude 點開關。不涉及機密。 |
| 登入使用者可執行 SECURITY DEFINER 函式 | 9 | **都是刻意設計**，每個函式都先檢查 `auth.uid()`，只動自己或自己有權限的毛孩 | 不需改 |
| Anonymous Access Policies | 23 張表 | 這條規則提醒「若開了匿名登入，匿名使用者也算 authenticated」。正式庫匿名使用者 **0 人** | 保持匿名登入關閉即可；之後若要開，需先把這些政策加上非匿名條件 |
| pg_net 裝在 public schema | 1 | v39 推播排程用的擴充。搬 schema 需重建排程 | 低風險，暫不動；列入正式發布前清單 |

## 9 個函式逐一核對
| 函式 | 權限檢查 |
|---|---|
| `pawdays_accept_invite` | 需登入；邀請碼雜湊比對、未使用、未過期；不能加入自己的毛孩；成員上限 15 |
| `pawdays_pet_can`／`pawdays_pet_owner`／`pawdays_pet_role` | 只對自己的毛孩或自己是成員的毛孩回傳結果；其他人的毛孩回傳 false／空值 |
| `pawdays_purge_account_ledgers` | 只刪自己的操作紀錄，而且要先刪光自己的毛孩 |
| `pawdays_push_public_key` | 只回傳推播公開金鑰（本來就是公開的） |
| `pawdays_push_register` | 需登入；見下方備註 |
| `pawdays_storage_cleanup_confirm` | 只處理自己清理佇列裡的路徑，1～100 筆 |
| `pawdays_transfer_pet` | 只有擁有者能轉；新擁有者必須是目前成員；有文件時拒絕 |

### 備註：推播訂閱換帳號
`pawdays_push_register` 同一個推播網址（endpoint）若由另一個帳號註冊，會改歸新帳號，並清掉舊的詳細內容與勿擾設定。這是為了「同一台手機換帳號登入」設計的。要搶走別人的訂閱，必須先拿到對方瀏覽器產生的推播網址，實際上等於已經在對方裝置上；最壞情況是對方收不到提醒，不會洩漏紀錄內容。判斷為可接受，**不提 SQL 修改**，記錄在此供正式發布前再看一次。

## 未驗證
- Manual account linking 是否已開啟：advisor 不檢查這項，`config.js` 的 `googleLinkEnabled` 目前是 `false`（App 的綁定入口仍關閉）。要等站長登入儀表板後確認。
- 真實雙帳號 RLS 實測仍待做。
