# QA: grooming edit-cancel-retry（✕取消）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Browser: Chromium (sandboxed), widths 390 / 320, Asia/Taipei, fake guest data
- Scope: grooming diary entry (`groomingMenu` → `groomingDiary` 刷牙, stored in
  `diary_entries`, edit `form[data-form=diaryEdit]`, whitelist form) edited to a
  first unsaved note, cancelled with the modal close button
  (`.modal-top [data-action=close]`, aria-label「關閉」; no Escape, no backdrop),
  reopened (original note restored), edited to a different second value and
  close-cancelled again.
- Expected/finding: ✕ does not silently close the dirty edit in either round;
  「還有未儲存的修改／繼續編輯／放棄修改」warning appears, `discardDraft`
  closes, neither change is saved, original record and localStorage stay
  byte-identical and unchanged after same-storage reload.
- Distinct from grooming edit-Esc-retry-cancel (Escape route) and grooming
  edit-outside-retry-cancel (backdrop route).
- Overall: body PASS 390/320; WebKit / cloud / real device NOT_RUN.

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-grooming-edit-cancel-retry/test_grooming_edit_cancel_retry.py`
(proxy env unset; sandboxed Chromium via `~/workspace/tools/bin/chromium`).
Evidence: `evidence/results.txt`, `evidence/grooming-edit-cancel-retry-390.png`,
`evidence/grooming-edit-cancel-retry-320.png`.
