# QA: diary edit-cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create diary entry (mood happy, original note) → open edit, change note and mood (tired) → close modal → discard unsaved changes → record, display and localStorage unchanged (byte-identical) → reload same storage → original content still present.

Run: `python3 test_diary_edit_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
