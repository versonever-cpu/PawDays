# QA: pet profile delete-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create pet via UI (fake data, guest) → pet profile edit modal →
delete entry `data-action=deletePetStart` (guest-only; cloud shows PD-21-04
not-yet-available note) → `form[data-form=petDelete]`, fill `confirm_name`
with pet name → click cancel (`data-action=close`) → pet kept, localStorage
byte-identical → reload same storage, unchanged.

Run: `python tests/qa-aries-pet-profile-delete-cancel/test_pet_profile_delete_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real device.
Guest localStorage only.
