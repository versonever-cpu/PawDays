# QA: custom tracker edit-cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create custom tracker (QA原始追蹤, unit ml) → record value 180 → (1) edit definition name/unit, close modal, discard unsaved changes (force-asserted) → (2) edit record value to 999 via history, close, discard → name/unit/value/display unchanged, localStorage + custom-tracker snapshot byte-identical → reload (new page, same browser context) → original still present.

Harness note: route interception serves baseline files from a real https origin so secure-context APIs (navigator.locks, IndexedDB) work as in production; index.html module script tag is served as classic script to expose globals (same as prior QA pattern). No product code changed.

Run: `python3 test_custom_tracker_edit_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`, `evidence/custom-tracker-edit-cancel-390.png`, `evidence/custom-tracker-edit-cancel-320.png`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN (binary unavailable), cloud NOT_RUN (custom trackers guest-local only), real device NOT_RUN.

Verifiers: Nero (main), Uni (second).
