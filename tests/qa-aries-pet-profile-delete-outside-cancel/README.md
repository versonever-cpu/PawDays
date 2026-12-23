# QA: dog pet profile delete outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #106 (cancel button), PR #125 (Esc + single backdrop)
and PR #139 (cat profile, Esc x2). Scenario: create dog pet via UI
(fake data, guest, `species=dog`) → pet profile edit modal → delete
entry `data-action=deletePetStart` (guest-only; cloud shows PD-21-04
not-yet-available note) → `form[data-form=petDelete]`, fill
`confirm_name` with pet name → click backdrop outside the sheet.
Repeat a second time (reopen + refill if dismissed). Dismissal
recorded as-is (`dismissed=[...]`); pet kept either way, Esc closes
if backdrop does not. localStorage byte-identical; reload same
storage, unchanged.

Run: `python tests/qa-aries-pet-profile-delete-outside-cancel/test_pet_profile_delete_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real device.
Guest localStorage only.
