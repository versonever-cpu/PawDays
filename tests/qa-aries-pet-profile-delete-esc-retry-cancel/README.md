# QA: pet profile delete Esc retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from pet-profile delete-esc-cancel (same-session Esc x2) and
delete-outside-retry (backdrop). Scenario: create cat pet via UI (fake
data, guest) → pet profile edit modal → delete entry
`data-action=deletePetStart` (guest-only) →
`form[data-form=petDelete]`, fill `confirm_name` → Esc → confirmation
closes, pet kept. Reload same storage, reopen, fill again, Esc again
→ same. localStorage byte-identical.

Run: `python tests/qa-aries-pet-profile-delete-esc-retry-cancel/test_pet_profile_delete_esc_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real
device. Guest localStorage only.
