# QA: grooming delete-confirm cancel (5s auto-cancel + tap-elsewhere)

Isolated QA, tests only. No product code changed.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Case: grooming/bath record （美容／護理｜洗澡， diary-backed) delete-confirm
  armed state cancelled by (1) 5 s auto-cancel timer and (2) tapping
  elsewhere in the sheet. Distinct from `qa-aries-grooming-delete-cancel`
  (PR #103, Esc path).
- Entry: diaryEdit sheet two-tap arm (`data-action=diaryDelete`,
  「刪除這篇日記…」→「再按一次確認刪除日記（照片保留）」,
  `data-confirm=1`, `.pd-armed`), force-asserted and screenshotted.
- Assert: both paths disarm and restore the original label; record kept;
  localStorage byte-identical; present after same-storage reload; no
  horizontal overflow; no page errors.
- Widths: Chromium 390 / 320, Asia/Taipei, fake guest data only.
- NOT_RUN: WebKit (binary unavailable), cloud save/delete, real device.

Run: `python3 test_grooming_delete_confirm_cancel.py` from a checkout at the
baseline with Playwright + Chromium available. Results in
`evidence/results.txt`; screenshots in `evidence/`.
