# QA: pet profile delete-confirm cancel (Esc / backdrop)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #106 (cancel button). Scenario: create pet via UI
(fake data, guest) → pet profile edit modal → delete entry
`data-action=deletePetStart` (guest-only; cloud shows PD-21-04
not-yet-available note) → `form[data-form=petDelete]`, fill
`confirm_name` with pet name →

1. Esc → confirmation closes, pet kept, localStorage byte-identical.
2. Click outside modal (backdrop) → FINDING: backdrop does not
   dismiss in baseline; confirmation stays open, pet kept; Esc
   then closes it.

Reload same storage, unchanged.

Run: `python tests/qa-aries-pet-profile-delete-confirm-cancel/test_pet_profile_delete_confirm_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real device.
Guest localStorage only.
