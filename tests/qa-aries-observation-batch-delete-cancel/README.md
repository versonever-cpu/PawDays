# QA: observation batch delete-cancel (isolated)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, fake data
only, no product-code change.

Finding: there is NO batch-delete entry for observations. The batch
form (`form[data-form=observationBatch]`) only creates records
(`observationBatchSave` / `observationBatchRepeat`); no batchDelete
action exists in `app.js`. Deletion is per-record only: the edit sheet
button `data-action=observationDelete` （撤回這筆紀錄） opens a
confirmation modal (`form[data-form=observationDelete]`,
確認撤回這一筆 / 取消）.

Test (`test_observation_batch_delete_cancel.py`, Chromium 390/320):
create a fake pet, create two records via the diet batch form (water
usual 180 mL + dry finished 50 g), force-assert no batch-delete UI on
the batch form (create and reopen) or the health screen, then open one
record's withdraw confirmation, cancel via 取消， and assert both batch
records are retained, storage is byte-identical, and a same-storage
reload is unchanged. Evidence in `evidence/results.txt` + screenshots
of the confirmation modal.

NOT_RUN: WebKit (binary unavailable), cloud save/delete, real device
(guest localStorage only). Overall PARTIAL pending non-author
verification.
