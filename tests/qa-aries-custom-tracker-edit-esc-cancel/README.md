# QA: sleep custom-tracker edit Esc-cancel does not save (item 85)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create sleep custom tracker (QA睡眠追蹤, unit 小時) → record 7.5 → edit definition name to QA不應儲存的追蹤名稱修改 → Esc cancel (focused-Esc recorded as-is; blur+Esc force-asserts 還有未儲存的修改 warning, second Esc keeps warning, discardDraft closes), whole round repeated twice → name/record/display unchanged, localStorage + custom-tracker snapshot byte-identical → reload (new page, same browser context) → original still present.

Distinct from PR #65 custom-tracker edit-cancel via close button, PR #134 sleep tracker delete Esc ×2, PR #148 weight tracker delete tap-outside ×2.

Finding (recorded as-is, same as items 79–84): Esc while the name field is focused shows no discard warning (form stays, nothing saved); blur+Esc is required. `form[data-form=customDefinition]` is in the `sheetHasUnsavedChanges` whitelist.

Harness note: route interception serves baseline files from a real https origin so secure-context APIs (navigator.locks, IndexedDB) work as in production; index.html module script tag is served as classic script to expose globals (same as prior QA pattern). No product code changed.

Run: `python3 test_custom_tracker_edit_esc_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`, `evidence/custom-tracker-edit-esc-cancel-390.png`, `evidence/custom-tracker-edit-esc-cancel-320.png`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN (binary unavailable), cloud NOT_RUN (custom trackers guest-local only), real device NOT_RUN.

Verifiers: Nero (main), Uni (second).
