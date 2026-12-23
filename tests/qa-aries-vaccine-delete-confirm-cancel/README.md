# QA: vaccine delete-confirm cancel (5s auto-cancel + tap-elsewhere)

Isolated QA, tests only; no product code changed. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from `qa-aries-vaccine-delete-cancel` (PR #98, Esc path). A vaccine
record is a `health_records` row (`kind=vaccine`); delete is a two-tap arm
inside the `healthEdit` sheet (`data-action=recordDelete`
`data-table=health_records`, wide button 「刪除這筆紀錄」 → armed
「再按一次確認刪除，無法復原」, `data-confirm=1`, `.pd-armed`), not a
confirm dialog.

This test creates a fake vaccine record (QA綜合疫苗, 2026-12-20) via the UI,
arms the delete confirm (force-asserted, screenshotted), then cancels via
(1) the 5-second auto-cancel timer and (2) tapping elsewhere in the sheet
(modal title). Both must disarm, restore the original label, keep the record
and localStorage byte-identical, and the record must survive reload.

Run (Chromium 390/320, sandboxed):

```
python3 test_vaccine_delete_confirm_cancel.py
```

Results: `evidence/results.txt`. WebKit / cloud save-delete / real device:
NOT_RUN (guest localStorage only).
