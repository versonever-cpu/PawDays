# 完整備份一致快照：現況、方案與驗證（Claude，2026-10-30）

依 `docs/CLAUDE_WORK_ORDER_20261030.md` 的分工，本輪只新增三個檔案。起點是 develop `33fbbbc32249c820281b93c80a673bd1fe521ea2`（內含 Codex `16dee8e`／`35655f5`）。

| 檔案 | 用途 |
|---|---|
| `supabase/patches/v40-backup-snapshot-approval-required.sql` | **review-only 草案，未套用、沒有正式版號**；不修改 v29／v30 的任何物件 |
| `tests/check_archive_snapshot_pglite.mjs` | PGlite 偽資料測試，會實際載入草案 |
| 本文件 | 現況重現、選案、API 契約、限制、驗證結果，附真實多連線測試腳本 |

`app.js`、`backup.js`、SQL patches、CI、STATUS、package.json 都沒有動。這支測試也還沒加進 `test:database`，交給 Codex 整合時再加。

## 1. 現況（依 app.js 原始碼，`33fbbbc`）

`exportPhotosAndRecords()` 的資料來自兩個不同的時間點：
- **主表**：`meta.state` 的複本（app.js 第 2811 行）。這是**上一次 `loadCloud()`** 讀進來的，可能是幾分鐘、甚至幾小時前的資料。`loadCloud()` 本身也是一張表接一張表、每 500 筆一頁地讀，跨表、跨頁都不在同一個時間點。
- **封存區**：備份當下才呼叫 `readArchiveForBackup()`（第 2817 行），同樣每 500 筆一頁讀取。
- **既有防線**：主表和未還原的封存列重疊時，會拒絕產生 ZIP（第 2822 行）。

依資料移動的方向分開看。這幾種情況不是同一個 bug：

| # | 兩次讀取之間發生什麼 | 舊流程的結果 | 有沒有被偵測到 |
|---|---|---|---|
| A | 封存執行，把主表的列搬進封存區 | 同一筆同時出現在主表和封存區 | ✅ 會被重疊檢查擋下，要求重新讀取雲端 |
| B | 另一台裝置**還原**某筆封存列 | 主表快照裡沒有它，封存區只剩 tombstone，**兩邊都沒有，等於漏掉** | ❌ 沒有偵測，ZIP 照常產生 |
| C | 延後刪除到期，被清除 | 兩邊都沒有，和現實一致 | 不需要處理 |
| D | 封存區分頁讀取時，前面的頁剛好有列被搬入或還原 | 用 offset 分頁會**跳過或重複**某些列 | ❌ 同一份封存區內的重複沒有檢查 |
| E | 其他裝置新增、修改、刪除主表紀錄 | 備份用的是舊的 `meta.state`，跟雲端不同時間點 | 部分：只有跟封存區重疊的情況會被擋 |

B 已在 PGlite 用「兩個分開的陳述式＋中間插入一次還原」重現：還原的那一筆在兩邊都找不到。D 和 E 是由程式結構推導出來的；後面 §4 的真實多連線測試，涵蓋了 A、B 兩種方向。

**為什麼「最後刪掉重複的列」不夠**：那只能處理 A。B 和 D 是**漏掉**資料，刪重複補不回來。

## 2. 選案

**方案：一個 STABLE、security invoker 的 RPC `pawdays_backup_snapshot(p_pet_id uuid default null)`。在同一個 SQL 陳述式裡，讀出呼叫者擁有的全部主表和封存區，回傳一份 JSON。**

- **一致性從哪來**：PostgreSQL 在 READ COMMITTED 下，每個陳述式取一份快照；STABLE 函式裡的所有查詢（包含動態 `EXECUTE`）都沿用呼叫它那個陳述式的快照。所以主表和封存區保證是同一個時間點。「只發一次 HTTP 請求」本身不代表一致，這點在 §4 用 VOLATILE 版本對照證明：同樣只呼叫一次，結果還是會漏或重複。
- **為什麼不分頁**：ZIP 的 `records.json` 本來就有 2 MB 上限（app.js 匯出和還原兩端都檢查）。超過 2 MB 的資料本來就做不出能還原的 ZIP，所以一次回傳就夠用。分頁會拆成多個陳述式，反而失去一致性。
- **否決的其他做法**：
  - 讀兩次比對、不一致就重試：還是可能剛好錯過，也無法保證最後會成功。
  - REPEATABLE READ 交易：PostgREST 不讓前端控制交易隔離層級。
  - 加版本號或觸發器：要修改 v29 的資料表，超出這次「不改 v29」的範圍。

## 3. API 契約

**呼叫方式**：`rpc('pawdays_backup_snapshot', {p_pet_id: null})`
- 只開放 authenticated；anon 沒有執行權限。
- security invoker，各表的 RLS 照常生效；查詢裡另外加上 `owner_id = auth.uid()` 當第二道防線。
- `p_pet_id` 可省略；有填時必須是自己的毛孩。

**成功時回傳**：
```json
{"format":"pawdays-backup-snapshot","version":1,"owner_id":"…","pet_id":null,"taken_at":"…",
 "tables":{"pets":[…],"diary_entries":[…],"health_records":[…],"medications":[…],"medication_logs":[…],
          "fund_transactions":[…],"walk_sessions":[…],"media_assets":[…],"health_observations":[…],"care_routines":[…]},
 "missing_tables":[],
 "archive":{"status":"included"|"not_installed","rows":[…record_archive 原欄位，含 tombstone 與 purge_after…]},
 "counts":{…},"bytes":123456}
```
- `tables` 每一列都是 `select *` 的原欄位，和現在 `readCloudTable` 讀到的形狀相同。
- `archive.rows` 和現在 `readArchiveForBackup` 讀到的形狀相同，所以既有的 `validateArchiveRow` 可以直接沿用。
- `missing_tables` 列出還沒安裝的選用表，例如舊環境沒有 `health_observations`。

**錯誤碼與建議的繁中訊息**：

| SQLSTATE／訊息 | 情況 | 建議顯示 |
|---|---|---|
| 42501 `SNAPSHOT_LOGIN_REQUIRED` | 沒有登入 | 請先登入再備份 |
| 42501 `SNAPSHOT_PET_DENIED` | 毛孩不是自己的，或不存在 | 找不到這隻毛孩，或你沒有權限 |
| 54000 `SNAPSHOT_TABLE_TOO_LARGE`（detail＝表名） | 單一表超過 10,000 筆 | 這一類紀錄超過單次備份上限，請先匯出純文字 JSON |
| 54000 `SNAPSHOT_ARCHIVE_TOO_LARGE` | 封存區超過 10,000 筆 | 封存紀錄超過單次備份上限 |
| 54000 `SNAPSHOT_TOO_LARGE`（detail＝位元組數） | 整份 JSON 超過 1,900,000 位元組 | 文字紀錄超過單次 ZIP 的 2 MB 上限，請先匯出純文字 JSON |
| 40001 `SNAPSHOT_INCONSISTENT` | 同一份快照裡主表和封存區重疊；理論上不會發生，這是防線 | 資料正在變動，請稍後再試 |
| PGRST202／42883（函式不存在） | 正式庫還沒套用這個草案 | 見下方降級規則 |

所有錯誤都是**整份拒絕**，不會回傳部分資料。

**上限**：
- 單一表 10,000 筆，和 `readCloudTable` 一致。
- 整份 1,900,000 位元組，給 manifest 外框留空間，確保 records.json 低於 2 MB。
- 一筆散步紀錄的 JSON 約 312 位元組（本機實測），所以大約 6 千筆就會先碰到位元組上限，所以實際上起作用的是 2 MB 這一關。這和現在 ZIP 的限制相同，沒有放寬也沒有繞過。
- 照片仍然受 50 MB 上限管，邏輯不變。

## 4. 驗證結果

### 4.1 PGlite 資料契約：`node tests/check_archive_snapshot_pglite.mjs`
實際結果全部 `ok`，最後一行是「archive snapshot PGlite checks passed」。涵蓋：
- **不改既有物件**：草案可以重複載入；v29／v30 的函式原始碼、權限，以及所有政策都沒被改寫；既有資料不變；保留設定預設仍是 180 天、緩衝 30 天、enabled=false。
- **權限**：STABLE、invoker；anon 不能呼叫；登入狀態但沒有身分時回 `SNAPSHOT_LOGIN_REQUIRED`。
- **資料情境**：
  - 空帳號：每張表都是空陣列。
  - 一般資料：ID 集合和擁有者實際擁有的完全相同。
  - 用真實 v29 RPC 搬移 11 筆後：主表＋未還原封存列的 ID 集合，和另外直接查資料庫得到的答案逐筆相同，沒有重複也沒有漏。
  - 還原過的紀錄：在主表恰好出現一次，tombstone 保留在封存區，而且只剩身分三個欄位。
  - 刪除緩衝中的列：會帶著 `purge_after` 一起包含進來。
- **隔離**：
  - A 的快照完全不含 B 的資料；B 的也不含 A 的。
  - 指定毛孩時只回那一隻；指定別人的毛孩或亂填的毛孩 ID 都會被拒絕。
  - 比對方式是逐筆比 ID，不是只比總筆數。
- **重現舊問題**：用兩個分開的陳述式，中間插入一次還原，那一筆在兩邊都找不到；同樣情況下快照裡恰好出現一次。
- **上限**：
  - 10,001 筆會回 `SNAPSHOT_TABLE_TOO_LARGE`。
  - 10,000 筆小紀錄已超過 2 MB，回 `SNAPSHOT_TOO_LARGE`。
  - 400 篇 5,000 字的日記會被拒絕；刪到 350 篇時成功，而且回報的位元組數不超過 1,900,000。
- **沒裝 v29 的環境**：`archive.status='not_installed'`，主表仍然完整。
- **反向測試**：
  - 從表清單拿掉 `walk_sessions` → 測試失敗。
  - 把封存查詢的擁有者條件拿掉，並以會繞過 RLS 的身分執行，模擬 definer 寫錯的情況 → 測試失敗。
- **舊 ZIP 契約**：app.js 沒有改，`test_archive_backup`、`test_guest_restore`、`test_profile_backup`、`test_observations_backup` 本機都通過。這代表 v1～v4、v5 封存欄位、本機還原拒絕含封存的 ZIP、雲端匯入仍未開通，這些現況都保留。

### 4.2 真實 PostgreSQL 16 兩條連線（本機免費，非 Supabase、非正式庫）
PGlite 只有一條連線，證明不了 MVCC。所以我在本機的 PostgreSQL 16.15 開了一個暫存資料庫，用兩條 psql 連線實測：
- 連線 1 呼叫快照函式。為了讓另一條連線有時間插進來，測試版在「讀完主表、還沒讀封存區」之間加了 `pg_sleep(3)`。
- 連線 2 在第 1 秒提交一次還原，或一次封存執行。
- 同時對照一個 VOLATILE 複本：它每個查詢都取新快照，等於「分多次讀取」的效果。

實際輸出：
```
VOLATILE (fresh snapshot per query), restore commits mid-read -> restored id appears 0 time(s)
STABLE (drafted),                     restore commits mid-read -> restored id appears 1 time(s)
VOLATILE, archive run commits mid-read -> snapshot refused: … at RAISE   （＝SNAPSHOT_INCONSISTENT 防線擋下重複）
STABLE,   archive run commits mid-read -> moved id appears 1 time(s)
```
- 結論：草案的 STABLE 版本，在兩個方向的並行變動下，每筆都恰好出現一次；換成多次快照，就會漏掉或被迫拒絕。
- 這是本機 PostgreSQL 16 的結果。Supabase 是 PostgreSQL 17，快照語意相同，但**還沒在 Supabase 上實測**，而且依規定不能在正式庫測。

可重現腳本（需要本機 PostgreSQL 16 的 `initdb`／`pg_ctl`／`psql`，連接埠 55432，資料放在 `/tmp/pgmvcc`；先用 postgres 使用者執行 `initdb -A trust` 並啟動，再跑這段）：

```bash
#!/usr/bin/env bash
# Two-connection MVCC check for pawdays_backup_snapshot on a scratch local PostgreSQL. No Supabase.
set -euo pipefail
R=/home/claude/pawdays; H=/tmp/pgmvcc; P=55432
q(){ psql -X -q -v ON_ERROR_STOP=1 -h $H -p $P -U postgres -d mvcc "$@"; }
psql -X -q -h $H -p $P -U postgres -c "drop database if exists mvcc" -c "create database mvcc"
q <<SQL
do \$\$begin if not exists(select 1 from pg_roles where rolname='anon') then create role anon nologin; end if; if not exists(select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if; end\$\$;
create schema auth; create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as \$\$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid\$\$;
grant usage on schema auth to anon,authenticated; grant execute on function auth.uid() to anon,authenticated;
create schema storage; create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid); alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as \$\$select string_to_array(name,'/')\$\$;
alter default privileges in schema public grant all on tables to anon, authenticated;
SQL
sed 's/create extension if not exists pgcrypto;//I' $R/supabase/001_init.sql | q
for p in v25-features-approval-required v261-observations-approval-required v27-care-routines-approval-required routine-atomic-transactions care-brushing-fixed-anchor frequency-and-care-reversal v29-record-archive-approval-required v30-offline-op-ledger-approval-required; do q -f $R/supabase/patches/$p.sql; done
q -f $R/supabase/patches/v40-backup-snapshot-approval-required.sql
# Test-only variants with a 3 s pause between the main-table reads and the archive read.
# STABLE (as drafted) vs. a VOLATILE copy that takes a fresh snapshot per query (what multi-request clients effectively do).
python3 - "$R/supabase/patches/v40-backup-snapshot-approval-required.sql" > /tmp/pgmvcc/variants.sql <<'PY'
import sys
s=open(sys.argv[1],encoding='utf-8').read()
s=s.split('revoke all on function')[0]
anchor="  -- 3) 封存區（v29）"
assert anchor in s
paused=s.replace(anchor,"  perform pg_sleep(3);\n"+anchor)
st=paused.replace('public.pawdays_backup_snapshot(','public.snap_stable_paused(')
vo=paused.replace('public.pawdays_backup_snapshot(','public.snap_volatile_paused(').replace('\nstable\n','\nvolatile\n')
print(st);print(vo)
print("grant execute on function public.snap_stable_paused(uuid), public.snap_volatile_paused(uuid) to authenticated;")
PY
q -f /tmp/pgmvcc/variants.sql
A=00000000-0000-0000-0000-00000000000a; P1=10000000-0000-0000-0000-000000000001; M1=50000000-0000-0000-0000-000000000001
q <<SQL
insert into auth.users values('$A');
insert into public.pets(id,owner_id,name,species,joined_on) values('$P1','$A','大橘','cat','2020-01-01');
insert into public.medications(id,pet_id,owner_id,name) values('$M1','$P1','$A','藥');
insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status,dose_time)
  select '$P1','$A','$M1',d::date,'taken','08:00' from generate_series('2024-01-01'::date,'2024-01-05'::date,'1 day') d;
SQL
AS="set role authenticated; select set_config('request.jwt.claim.sub','$A',false);"
FP=$(q -tA -c "$AS select public.pawdays_retention_preview('$P1',180,array['medication'],'Asia/Taipei')->>'fingerprint'" | tail -1)
q -tA -c "$AS select public.pawdays_save_retention('$P1',0,true,'archive',180,30,array['medication'],'Asia/Taipei','$FP','80000000-0000-0000-0000-000000000001',true)" >/dev/null
q -tA -c "$AS select (public.pawdays_run_retention('$P1',1,'90000000-0000-0000-0000-000000000001'))->>'archived'" | tail -1 | sed 's/^/archived: /'
# Count how many times each medication_logs id appears across main + live archive in a snapshot result.
COUNT="select coalesce(jsonb_object_agg(id,c),'{}') from (select id,count(*) c from (
   select e->>'id' id from jsonb_array_elements((select j from r)->'tables'->'medication_logs') e
   union all select e->>'id' from jsonb_array_elements((select j from r)->'archive'->'rows') e where e->>'restored_at' is null) z group by id) y"
scenario(){ # $1=function  $2=label  $3=concurrent action sql
  RID=$(q -tA -c "select id from public.record_archive where restored_at is null order by record_on limit 1")
  ( q -tA -c "$AS create temp table r as select public.$1(null) j; $COUNT" | tail -1 > /tmp/pgmvcc/out_$1 ) &
  sleep 1
  q -tA -c "$AS ${3//RID/$RID}" >/dev/null
  wait
  echo "$2 -> restored id appears $(python3 -c "import json,sys;d=json.load(open('/tmp/pgmvcc/out_$1'));print(d.get('$RID',0))") time(s)"
}
scenario snap_volatile_paused "VOLATILE (fresh snapshot per query), restore commits mid-read" "select public.pawdays_restore_archived('$P1','[{\"table\":\"medication_logs\",\"id\":\"RID\"}]'::jsonb)"
scenario snap_stable_paused   "STABLE (drafted),                     restore commits mid-read" "select public.pawdays_restore_archived('$P1','[{\"table\":\"medication_logs\",\"id\":\"RID\"}]'::jsonb)"
# Reverse direction: a retention run moves rows main -> archive while the snapshot is reading.
scenario2(){ # $1=function $2=label $3=run id
  q -c "insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status,dose_time) values('$P1','$A','$M1','2023-0$4-01','taken','09:00')" 
  MID=$(q -tA -c "select id from public.medication_logs where dose_on='2023-0$4-01'")
  ( q -tA -c "$AS create temp table r as select public.$1(null) j; $COUNT" 2>&1 | tail -1 > /tmp/pgmvcc/out2_$1 ) &
  sleep 1
  q -tA -c "$AS select public.pawdays_run_retention('$P1',1,'$3')" >/dev/null
  wait
  python3 - "$MID" "/tmp/pgmvcc/out2_$1" "$2" <<'PY'
import json,sys
raw=open(sys.argv[2]).read().strip()
try: print(sys.argv[3],'-> moved id appears',json.loads(raw).get(sys.argv[1],0),'time(s)')
except Exception: print(sys.argv[3],'-> snapshot refused:',raw[:120])
PY
}
scenario2 snap_volatile_paused "VOLATILE, archive run commits mid-read" 90000000-0000-0000-0000-000000000011 1
scenario2 snap_stable_paused   "STABLE,   archive run commits mid-read" 90000000-0000-0000-0000-000000000012 2
```

## 5. 限制與尚未驗證
1. **照片不在快照裡**：快照的是資料列，照片檔是之後逐張下載。
   - 快照之後才被刪掉的照片，下載會失敗，而現有程式碼遇到照片下載失敗就整份停止，不會產生缺照片的 ZIP。
   - 快照之後才上傳的照片，不會包含在這次備份。
   - Storage 不允許覆寫既有路徑（沒有 UPDATE 政策），所以同一個路徑的內容不會被換掉。
2. **Supabase 實機**：PostgREST 呼叫 RPC 時就是單一陳述式，理論上同樣成立，但還沒在 Supabase 上做並行測試。
3. **回應大小**：最多約 1.9 MB 的 JSON，手機網路慢時會等比較久。只在使用者按「備份全部資料」時呼叫，不影響平常讀取。
4. **`meta.state` 的舊資料問題（情況 E）**：接上這個 RPC 之後，備份就不再使用 `meta.state`，問題隨之消失；但畫面上顯示的資料，仍然是上次讀取的版本。
5. **家庭共享**：v28 或家庭版 v31 若啟用，照顧者的資料可見範圍會改變。目前以 `owner_id = auth.uid()` 為準，照顧者只會拿到自己擁有的毛孩，屆時需要重新設計。

## 6. 給 Codex 的前端接入建議（不要直接照搬，請對齊最新 develop）

在 `exportPhotosAndRecords()` 的雲端分支：
1. **呼叫快照取代舊讀法**：改成 `const r=await c.rpc('pawdays_backup_snapshot',{p_pet_id:null})`，用回傳的 `tables` 取代 `meta.state` 的複本，用 `archive` 取代 `readArchiveForBackup()`。仍然對每一列跑既有的 `validateArchiveRow`（毛孩集合改用快照裡的 `tables.pets`）。
2. **檢查身分沒換**：確認 `r.data.owner_id===meta.user.id`，並且每一步都繼續做 `stillOriginal()` 檢查。
3. **錯誤處理**：依 §3 的錯誤碼顯示繁中訊息；超限時沿用現有的「請先匯出純文字 JSON」引導。
4. **降級規則**（函式不存在，PGRST202／42883 時）：
   - 讀一次 `record_archive`：如果表不存在，或封存列是 0 筆，而且所有毛孩的保留設定都是 `enabled=false`，就可以沿用舊流程。這時不可能發生封存或還原，情況 A、B、D 都不會出現。
   - 只要有任何封存列，或任何毛孩啟用了保留設定，就**停止備份**，提示「請更新 App 後再備份」。不要退回會漏資料的舊流程。
5. **ZIP 格式不變**：manifest 格式（v3／v4／v5）、`records.json` 2 MB 檢查、照片 50 MB 上限都維持原樣；`taken_at` 可以另外寫進 `manifest.notes` 或新欄位。
6. **前端測試建議**：mock RPC 回傳正常資料、錯誤碼、函式不存在三種情況，並延續 `test_archive_backup.py` 現有的拒絕案例。

**正式套用**：本草案沒有版號，也未獲授權。之後若要套用，必須另外取得持有人的明確同意，先在 Supabase 上做 §4.2 的並行實測，再決定正式的 migration 名稱。

## 2026-10-30 收尾：與現況的差異與反向測試（Claude）
沒有產生新草案，只在 `tests/check_archive_snapshot_pglite.mjs` 加了對照檢查：
- 草案裡的表清單必須和 `app.js` 的 `TABLES` 完全一致（有人新增資料表卻忘了放進快照，測試會失敗）。
- `app.js` 的 `ARCHIVE_SOURCES` 和 v29 的 `source_table` 允許清單一致。
- 前端呼叫的函式名稱和格式／版本檢查都存在。
- 同時裝上 v32（群組）和 v33（安全刪除）草案時，10 張表的快照仍然完全正確，帳號 B 也看不到 A 的任何東西。
- **已知缺口（明確標出）**：快照目前不含 `pet_groups`／`pet_group_members`。v32 獲准後，要先把群組加進快照，雲端 ZIP 才會帶群組。
- 修正一個不穩定的測試：重現步驟原本對錯的毛孩執行還原，大約一半機率失敗；現在改成對封存列所屬的毛孩執行，並先確認還原真的發生。
- 2026-10-30 在本機 PostgreSQL 16.15 重跑上面的雙連線腳本，結果與先前相同（STABLE 每筆恰好 1 次；VOLATILE 會漏掉或被拒絕）。Supabase 上仍未實測，依規定不在正式庫測。
