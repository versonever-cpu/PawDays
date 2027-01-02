# P4-A：選項追蹤資料契約（2026-11-11）

本文件只記錄純資料模組與合成資料斷言，不代表手機介面、ZIP檔案選取器、真實雲端或VoiceOver已驗收。工作板由root領取G03／P4-A；本分工只修改`features/custom-trackers.js`、新增`tests/fixtures/p4_choice_contract_cases.cjs`及本文件，未修改app.js、backup.js或Claude原參考模型。

## 請求與歷史規則

選項定義使用`kind:'choice'`，帶`options:[{id,label,active}]`。選項為2～20個、至少一個啟用；編號符合原ID規則，文字經輸入正規化後為1～20個UTF-16字元，同版編號與不分大小寫的文字不可重複。可攜備份不進行猜測正規化，格式不正確會整份拒絕。

記錄值為`{option_id,label}`，必須與該筆`definition_version`的定義完全相符。改名、排序、增項及停用都建立新定義版本，不重寫舊紀錄的文字。已有紀錄（包含撤回紀錄）使用的編號不能在後續選項定義中移除；未使用過的選項可移除，原歷史定義仍保留。

一般`edit`維持原本綁定版本。只改日期、時間或備註時可保留相同值；改選另一個原版選項時，該選項必須在原版啟用。不能把改名後的新文字塞進舊版本。

明確改綁才使用以下請求：

```js
{
  op_id: 'fixed-operation-id',
  kind: 'rebind',
  id: 'existing-record-id',
  base: 3, // 該筆目前revision
  values: {
    definition_version: 5, // 目前啟用項目的最新選項版本
    event: {
      occurred_on: '2026-11-11',
      occurred_at: '2026-11-11T03:30:00.000Z',
      utc_offset_minutes: 480,
      value: {option_id: 'normal', label: '還可以'},
      note: '主人自行輸入'
    },
    confirm_definition_change: true
  }
}
```

改綁要求最新版本、啟用中的選項、明確確認及原紀錄CAS版本。保留紀錄ID與建立時間，事件日期／時間／偏移依明確提交的內容保存；只更新這一筆的值及定義版本，不改其他舊紀錄。紀錄已撤回、項目已停用、舊版、缺確認或過期版本皆拒絕。介面需先說明原值會被替換；純模組不會自己彈出確認框。

固定操作ID的成功請求與結果仍原子保存於原快照，重送相同內容回傳`replayed:true`，不得以相同操作ID替換值或新增第二筆。原跨分頁鎖與刪除毛孩防護由root的原IndexedDB層維持，純模組沒有新增資料庫或繞過它們。

## 相容與輸出

- 沒有選項歷史的原資料仍為v1；不加`options:null`等新欄位。v1可攜JSON及CSV來回逐位元組相同。
- 任何定義歷史包含選項就使用v2，包含後來改成數值／文字的項目。可攜v2仍不輸出操作回執。外層ZIP仍由原備份層決定，本分工不更動外層ZIP版號。
- v1拒絕夾帶選項欄位或選項請求；v2驗證每一筆的選項ID、文字快照及歷史版本，任一不合法就拒絕整份。
- CSV在有選項歷史時才新增最後一欄「選項編號」。值欄輸出當時的文字，不出現`[object Object]`，沿用公式字串防護。
- `lastValue`以原選項ID尋找目前啟用項目，改名後可帶入目前文字，原紀錄不變。已停用／不存在的選項不帶入。
- `summary`的`values`仍是文字陣列，另提供`choices:[{option_id,label,count,labels}]`，跨改名版本以編號計數；沒有評分或醫療推論。原數量、勾選、時間及短文摘要形狀不變。
- 介面可使用`CT.choiceValue(defVersion,id,{allowInactive:false})`產生嚴格文字快照；`allowInactive:true`只供舊編輯保留原值，實際寫入仍由`CT.apply`重新驗證。

## 純模組驗收

已執行`node --check features/custom-trackers.js`及`node tests/fixtures/p4_choice_contract_cases.cjs`，15組、152項真實模組斷言通過：

1. 第五種填法、穩定編號與原時區。
2. 數量上限、啟用狀態、NFKC輸入、同名與偽造欄位。
3. 改名與原快照不變、同上次帶入。
4. 停用與重新啟用、拒絕新增停用選項。
5. 排序與新增不修改舊版陣列。
6. 有效／撤回歷史使用的選項不能移除。
7. 舊版編輯不偷偷改綁。
8. 明確改綁確認、最新版本、CAS與紀錄ID。
9. 改綁請求的固定ID重試。
10. 選項編號摘要與文字顯示。
11. CSV原文、編號及公式防護。
12. v1 JSON與CSV逐位元組相容。
13. v2來回、11種偽造版本／快照整份拒絕。
14. 兩隻假毛孩與相同選項ID的隔離。
15. 跨填法遷移確認、保留舊選項歷史與不降版。

Claude的既有`claude_p4_choice_contract_cases.cjs`另實際執行19個PASS；其「C03-real待接線」是舊草案尚未更新新改綁請求的文字，不是本輪改綁未測（上述真實斷言已涵蓋）。A11的VoiceOver仍需實體iPhone。

原`test_custom_trackers_contract.cjs`原先枚舉所有TYPES後固定要求四個項目，加入第五種填法後該舊建檔方式缺選項。已通知root把那一組歷史fixture明確保留原四種類型、保留原97項斷言，並另接本輪新fixture；沒有為了讓舊假資料過關而允許空白選項。

root接續產生區塊、介面、ZIP真下載／還原、Chromium／WebKit及20主題驗收。上述純模組結果不能代替它們。
