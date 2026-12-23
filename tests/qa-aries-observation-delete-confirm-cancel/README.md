# QA: observation delete-confirm cancel — Esc / backdrop (isolated)

Single stool observation (status=formed, fake data, guest) → edit sheet
「撤回這筆紀錄」(`data-action=observationDelete`) → confirmation modal
(`form[data-form=observationDelete]`, 確認撤回這一筆／取消).

Distinct from PR #74 / PR #111 (cancel via the 「取消」button); this item
verifies the other dismissal paths:

- **Esc**: closes the confirmation; record retained (`deleted_at` null),
  localStorage byte-identical, unchanged after same-storage reload.
- **Backdrop click (finding)**: clicking outside the modal does **not**
  dismiss the confirmation in baseline (backdrop action is a no-op);
  record retained, Esc then closes. Recorded honestly.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS (see `evidence/results.txt`)
- WebKit / cloud / real device: NOT_RUN
- Tests-only; no product code changed.
