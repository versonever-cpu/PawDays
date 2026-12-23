# QA: water observation delete-cancel (isolated)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, fake data
only, no product-code change.

Water records are `health_observations` with `kind='water'`. Their
deletion entry is the observation withdraw flow: the edit sheet button
`data-action=observationDelete` (撤回這筆紀錄） opens a confirmation modal
(`form[data-form=observationDelete]`, 確認撤回這一筆 / 取消）; there is no
`recordDelete` arm for observations.

Test (`test_water_delete_cancel.py`, Chromium 390/320): create a fake
pet and a water record (status=more, 260 mL), open edit, tap
撤回這筆紀錄， force-assert the confirmation modal names 喝水 / 260,
cancel via 取消， and assert the record is retained on screen, storage
is byte-identical, and a same-storage reload is unchanged. Evidence in
`evidence/results.txt` + screenshots of the confirmation modal.

NOT_RUN: WebKit (binary unavailable), cloud save/delete, real device
(guest localStorage only). Overall PARTIAL pending non-author verification.
