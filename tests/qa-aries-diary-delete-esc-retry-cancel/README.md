# QA: diary delete Esc retry cancel

Isolated QA, tests only; no product code changed.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Distinct from `qa-aries-diary-delete-esc-cancel` (same sheet arm→Esc→re-arm→Esc):
  round 1 arm→Esc, close sheet, reopen edit, round 2 arm→Esc again (retry).
  Playful entry, note `QA原始備註日記刪除Esc二次取消`.
- Entry: diaryEdit two-tap arm (`data-action=diaryDelete`,
  「刪除這篇日記…」→「再按一次確認刪除日記（照片保留）」, `data-confirm=1`, `.pd-armed`),
  force-asserted and screenshotted armed.
- Asserts: both Esc cancels keep entry, localStorage byte-identical, entry
  present after reload, no horizontal overflow, no pageerror.
  Chromium 390/320, fake guest data.
- NOT_RUN: WebKit (binary unavailable), cloud, real device.

Run: `python3 tests/qa-aries-diary-delete-esc-retry-cancel/test_diary_delete_esc_retry_cancel.py`
Results: `evidence/results.txt`; screenshots in `evidence/`.
