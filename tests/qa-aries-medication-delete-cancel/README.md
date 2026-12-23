# QA: medication course delete-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Finding: there is **no delete entry** for a medication course on baseline.
The health list row only offers `editMedication`; the `medicationEdit`
modal (`medForm`) has no delete button/action/text
(`RECORD_DELETE_TABLES` covers only health_records, fund_transactions,
walk_sessions). The closest removal path is `active=no`
「療程已結束（保留紀錄）」 (end course, keep record).

Scenario: create pet + active course QA療程藥 via UI (fake data, guest) →
assert no delete UI on list or in edit modal → mark ended (`active=no`) →
close modal → discard unsaved change (`discardDraft`, force-asserted) →
course stays active, localStorage byte-identical → reload same storage,
unchanged. Screenshot: edit modal scrolled to bottom (no delete button).

Run: `python tests/qa-aries-medication-delete-cancel/test_medication_delete_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save/delete, real device.
Guest localStorage only.
