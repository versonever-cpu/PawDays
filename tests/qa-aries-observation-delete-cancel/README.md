# QA: daily observation delete-cancel keeps the record

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create water observation (usual, 180 mL) → open edit sheet → tap 「撤回這筆紀錄」 → delete/withdraw confirmation modal force-asserted （確認撤回觀察、180、確認撤回這一筆／取消） → cancel → record kept, localStorage byte-identical → record still listed (180 mL) → reload same storage → record still present.

Entry note: observation deletion is the withdraw flow — edit sheet `data-action=observationDelete` opens `form[data-form=observationDelete]` confirmation modal; there is no `recordDelete` two-tap arm for observations. Cancel exercised via the 「取消」 button.

Run: `python3 test_observation_delete_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
