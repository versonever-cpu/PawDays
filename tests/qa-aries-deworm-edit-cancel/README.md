# QA: deworming edit-cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → Health tab → add routine care, select deworming preset (`kind=deworm`) → drug name in title + next date, save → edit, change drug name/next date → close modal → discard unsaved changes (discard dialog force-asserted) → deworm record unchanged, localStorage byte-identical → reload same storage → original drug/date still present.

Entry note: deworming shares the routine-care form (`routineForm`, `form[data-form=routine]`) with vaccine/heartworm/flea/etc. — there is no separate deworm-only form or drug field; the drug name lives in the routine title. It is still a distinct kind value (`deworm` vs `vaccine`), which the test asserts on create and edit, so this is not the same record type as the vaccine QA.

Run: `python3 test_deworm_edit_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`, `evidence/deworm-edit-cancel-390.png`, `evidence/deworm-edit-cancel-320.png`; screenshots to Drive `PawDays 團隊檔案/QA證據/` per team rule (Chrome, per Verso 2026-12-22 instruction).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
