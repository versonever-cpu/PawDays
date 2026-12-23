# QA: deworm delete-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a deworm routine (`kind=deworm`, drug `QA原始驅蟲藥`,
next date 2027-03-22) via UI → open the routine edit sheet → tap
`刪除這個例行照護` (two-tap arm: `data-action=routineDelete`, armed
state force-asserted: `data-confirm=1`, `再按一次確認刪除「QA原始驅蟲藥」`,
`.pd-armed`) → cancel with Esc (disarmed, original label restored) →
record kept, display unchanged, localStorage byte-identical → reload
with same storage, still present. Tap-elsewhere / 5 s auto-cancel also
exist but are not exercised here.

Entry note: deworming shares the routine-care form (`routineForm`,
`form[data-form=routine]`) with vaccine/heartworm/flea/etc. — there is
no separate deworm-only form or drug field; the drug name lives in the
routine title. It is still a distinct kind value (`deworm`), which the
test asserts on create and edit.

Run: `python tests/qa-aries-deworm-delete-cancel/test.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots
`evidence/deworm-delete-cancel-390.png` / `-320.png` kept locally
(snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.

Verifiers: Nero (main), Uni (second).
