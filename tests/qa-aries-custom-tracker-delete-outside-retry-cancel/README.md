# QA item 118: custom tracker delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → define temperature tracker (`QA體溫追蹤刪除點外二次`, unit `度`) → record `38.6` → open record history → tap withdraw → confirmation `form[data-form=customState]` force-asserted （撤回這筆紀錄 / 確認撤回這筆紀錄） and screenshotted → click backdrop/outside twice in a row, recording whether the confirmation is dismissed after each click → Esc closes → reopen confirmation → backdrop/outside twice again (retry round) → record kept, not withdrawn, storage byte-identical → reload same storage → record still present.

Entry note: custom tracker record deletion is a withdraw confirmation dialog, not a two-tap arm. Distinct from custom-tracker delete-outside (weight tracker, backdrop ×2 in a single round), custom-tracker delete confirm-cancel, custom-tracker delete Esc-cancel, and items 111–117 delete-outside-retry; this item covers a temperature tracker with double backdrop click per round plus a reopen retry round, recording honestly whether each outside click dismisses the confirmation.

Run: `python3 test_custom_tracker_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest local only; custom trackers local IndexedDB).

Verifiers: Nero (main), Uni (second).
