# CC3：一次記錄多個欄位的資料契約

2026-11-11。這份交付只包括純本機資料契約與偽資料測試，不把尚未操作的畫面、真 iPhone 或雲端驗收算成完成。root 已用工作板提交 `bd255a7caca986be768f80293051006e223aec8c` 領取 CC3；此代理只改 `features/custom-trackers.js`、新增 `tests/fixtures/composite_tracker_contract_cases.cjs` 與本文。畫面由 `finish_cycles_3_4` 代理另做，root 最後重建瀏覽器內嵌來源與執行整合測試。

## 已實作的十五項資料能力

| 清單 | 資料行為與驗收內容 |
|---|---|
| CC3-01 | `kind: 'form'` 使用 2～6 個穩定 ID 欄位；拒絕 1／7 欄、重複 ID／名稱、未知欄位與全停用定義。 |
| CC3-02 | 同筆可混合數值、明確是／否、時間、文字、穩定 ID 選項，保存為一筆紀錄，不拆成六筆。 |
| CC3-03 | 每欄有必填旗標；optional 未填就沒有該 key，和 `0`、`false` 分開。缺必填指出原欄名。 |
| CC3-04 | 數值欄各保存原單位及上下限；逐欄驗證，不換算、不混加。 |
| CC3-05 | 欄位重排只建立新定義版本，舊值依 ID 對應，歷史順序不被覆寫。 |
| CC3-06 | 欄位／選項改名建立新版本；舊紀錄保留原欄名、原選項文字。 |
| CC3-07 | 新增欄位只影響之後的表單；不替舊紀錄補零、否或新預設。未使用的欄位可移除。 |
| CC3-08 | 已用欄位與選項 ID 不可硬刪，連已撤回紀錄也算；可停用／重新啟用。新寫入拒絕停用欄與停用選項。 |
| CC3-09 | 複製組合結構時，欄位與選項都生成新 ID；不複製紀錄、回條或原事件時間。 |
| CC3-10 | 多欄共享原事件日期、UTC 時間、當時時區、一個操作 ID 與 CAS；一欄失敗就整筆拒絕，同內容重試不重記。 |
| CC3-11 | 上次內容只帶到草稿；依穩定 ID 保留目前相容且啟用的欄值，選項用最新標籤，改過單位的欄不換算、不帶入。 |
| CC3-12 | 編輯舊紀錄仍依原定義版本驗證；保留紀錄 ID、建立時間與原單位，可更正事件日期／時間／值。 |
| CC3-13 | 改綁最新組合版本提供逐欄預覽，列出保留／新欄／略過／無法對應，經明確確認及 CAS 才保存；不猜同名欄位。 |
| CC3-14 | 歷史仍回傳完整原版本與原值；新增逐欄摘要，依 tracker＋field ID＋填法＋原單位分組，沒有綜合評分。 |
| CC3-15 | 有組合定義歷史才使用可攜 v3；CSV 每欄獨立一列，保存欄位 ID、歷史欄名、定義版本、原單位、選項 ID 與未填狀態；舊 v1／v2 JSON、CSV 往返逐位元組不變。 |

## UI 介接格式

```js
const definition = {
  name: 'Daily observations', kind: 'form', unit: '', min: null, max: null,
  fields: [
    { id: 'water', name: 'Water', kind: 'number', unit: 'mL',
      min: 0, max: 1000, active: true, required: true },
    { id: 'done', name: 'Completed', kind: 'check', unit: '',
      min: null, max: null, active: true, required: false }
  ]
};
// 紀錄的 event.value：這是有填 0 並明確選否，並非未填。
const value = { water: 0, done: false };
```

- 欄位使用 `name`，不是 `label`。選項仍使用 `{id,label,active}`，值仍是 `{option_id,label}`。欄位不能再包含 `form`；定義、欄位、選項、值的額外 key 都拒絕。非 form 定義不接受 `fields`，也不補預設空陣列，維持舊格式。
- 原有 `define`／`revise`／`record`／`edit`／`withdraw`／`restore` 操作不改入口。改變已使用欄位的填法或單位要 `confirm_schema_change: true`，舊值不換算。
- `CT.cloneDefinition(latestVersion, {name, idFactory})` 回傳可供 `define` 的結構；呼叫端另產生 tracker ID。產生器必須給全新且不重複的欄位／選項 ID。沒有紀錄複製的副作用。
- `CT.lastValue(snapshot, petId, trackerId)` 保持 `{value,note}` 形狀；form 可以回傳部分相容值，缺少的新必填欄仍須使用者填寫，保存時完整驗證。
- `CT.formRebindPreview(snapshot, petId, recordId)` 回傳 `{definition_version, fields, value}`。逐欄含 `id,name,kind,unit,active,required,status`；有原欄則附 `original_name,original_kind,original_unit`，原有值附 `original_value`；保留值附 `value`。`status` 是 `retained | new | omitted | unmapped`。
- 改綁仍用 `kind:'rebind'`，`values:{definition_version,event,confirm_definition_change:true}`；維持原紀錄 ID，不更動其他紀錄或附件關聯。
- `CT.fieldSummary(snapshot, petId, on, trackerId='')` 回傳逐欄陣列，各列含 `tracker_id,field_id,name,tracker_name,kind,unit,count,total,yes,no,values,versions,names`。選項另外有 `choices`，計數只依 option ID，不映射成分數。缺資料的數值合計是 `null`；實填零的合計是 `0`。
- 原 `CT.summary` 的 form 列維持一筆群組及事件 `count`，`values:[]`，新增 `fields` 放逐欄摘要，避免把整個物件當文字。歷史主要欄位選擇由 UI 偏好處理，不寫入追蹤紀錄。
- v3 只在本機／可攜內容真正有 form 定義歷史時合法。已使用 form 後改成普通填法，歷史仍是 v3。從未使用的 form 刪除後，本機留下 form 操作回條仍為 v3；可攜檔去掉回條後依剩餘資料選 v1／v2。沒有 form 歷史的偽造 v3 被拒絕。
- ZIP 外層仍是既有 v9，由原入口呼叫 `CT.toPortable/fromPortable`；本代理沒有改 ZIP、雲端 schema 或 SQL。

## 實測過

全部使用純本機假毛孩／假紀錄，沒有網路、資料庫、真帳號或真寵物資料。

1. `node --check features/custom-trackers.js`、`node --check tests/fixtures/composite_tracker_contract_cases.cjs` 通過。
2. `node tests/fixtures/composite_tracker_contract_cases.cjs`：**193 assertions 通過**，覆蓋上述十五項，含有效與錯誤資料、拒絕後來源不變、單位隔離、optional 與 0／false、回條重試、CAS、跨寵、版本與輸出。
3. `node tests/test_custom_trackers_contract.cjs`：既有 **97 assertions**、P4 choice **152 assertions**、照片關聯契約與兩個 UI 產生檔一致性檢查通過。本代理未重建瀏覽器的 CT 內嵌來源；root 必須在整合時再跑 CT 產生檔檢查。
4. 獨立 QA 代理再次執行新增 fixture：**193 assertions 通過**，純契約審查沒有阻擋問題。

測試中找到並修正兩類問題：optional 的 `undefined` 不能在 JSON 複製時默默消失，現在拒絕整個操作；已明確確認的單位變更，後續僅改欄名不應再次要求確認，現在和原版填法一致，只針對當次變更確認。

## 還沒驗與 root 交接

- 本代理沒有啟動瀏覽器。新增／編輯／重排／複製／改綁的實際欄位及按鈕、英文、Chromium／WebKit、390px 深淺色與主題，由 UI 代理與 root 執行；不把純契約測試當成畫面驗收。
- root 需把新增 fixture 接到正式測試入口，重建 `app.js` 的 CT 內嵌區塊並核對產生檔，再測 IndexedDB 交易、跨分頁、ZIP v9 還原與照片穩定紀錄 ID 關聯。
- 真 iPhone、雲端記錄與跨帳號資料驗收仍未執行。本契約不宣稱新增雲端同步、離線佇列、醫療判斷或自動評分。
- 未 commit／push。工作板與 shared 檔由 root 整合，避免和 Claude／其他代理同時改寫。
