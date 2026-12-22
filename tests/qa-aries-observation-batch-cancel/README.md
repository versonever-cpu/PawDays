# QA: observation batch cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → open diet batch form (`form[data-form=observationBatch]`) → select water usual 180 mL + dry food finished 50 g (save button shows 儲存 2 項） → close modal → discard unsaved changes (discard dialog force-asserted) → no observation records created, diet card still 今日尚未記錄， localStorage byte-identical → reload same storage → still no records.

Run: `python3 test_observation_batch_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule (Chrome, per Verso 2026-12-22 instruction).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
