# QA: observation withdraw delete cancel (isolated)

Single stool observation (status=formed, fake data, guest) → edit sheet
「撤回這筆紀錄」(`data-action=observationDelete`) → confirmation modal
(`form[data-form=observationDelete]`, 確認撤回這一筆／取消) → cancel.
Record must be retained (`deleted_at` null), localStorage
byte-identical, unchanged after same-storage reload.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS (see `evidence/results.txt`)
- WebKit / cloud / real device: NOT_RUN
- Tests-only; no product code changed.
