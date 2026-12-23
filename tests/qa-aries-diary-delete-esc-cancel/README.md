# QA: diary delete Esc cancel (low-mood entry)

Isolated QA, tests only; no product code changed.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Distinct from PR #71 (`qa-aries-diary-delete-cancel`): low-mood diary entry
  (`mood=other`, note `QA心情低落Esc取消不刪除日記`; baseline mood options are
  happy/calm/playful/tired/other — no dedicated low/sad value), and the armed
  delete confirm is cancelled with Escape **twice** (arm → Esc → re-arm → Esc).
- Entry: diaryEdit sheet two-tap arm (`data-action=diaryDelete`,
  「刪除這篇日記…」→「再按一次確認刪除日記（照片保留）」, `data-confirm=1`, `.pd-armed`),
  force-asserted and screenshotted in armed state.
- Asserts: both Esc cancels disarm and restore the original label, entry kept,
  localStorage byte-identical, entry present after reload with same storage,
  no horizontal overflow, no pageerror. Chromium 390/320, fake guest data.
- NOT_RUN: WebKit (binary unavailable), cloud save/delete, real device
  (guest localStorage only).

Run: `python3 tests/qa-aries-diary-delete-esc-cancel/test_diary_delete_esc_cancel.py`
(from a checkout at the baseline, with Playwright + Chromium available).
Results: `evidence/results.txt`; screenshots in `evidence/`.
