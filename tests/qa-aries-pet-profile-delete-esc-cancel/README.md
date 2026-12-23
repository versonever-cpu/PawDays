# QA: cat pet profile delete Esc cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #106 (cancel button) and PR #125 (Esc + backdrop
finding). Scenario: create cat pet via UI (fake data, guest,
`species=cat`) → pet profile edit modal → delete entry
`data-action=deletePetStart` (guest-only; cloud shows PD-21-04
not-yet-available note) → `form[data-form=petDelete]`, fill
`confirm_name` with pet name → Esc → confirmation closes, pet kept.
Reopen, fill again, Esc again → same. localStorage byte-identical;
reload same storage, unchanged.

Run: `python tests/qa-aries-pet-profile-delete-esc-cancel/test_pet_profile_delete_esc_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real device.
Guest localStorage only.
