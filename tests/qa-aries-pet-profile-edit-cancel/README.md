# QA: pet profile edit-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a pet via UI → open edit profile, rename and fill the
rainbow date `stopped_on` (if that field is unreachable in guest mode, edit
the memo instead and say so in results) → close the modal and discard
changes → name unchanged, pet not in memorial mode, localStorage
byte-identical → reload with same storage, unchanged.

Run: `python tests/qa-aries-pet-profile-edit-cancel/test_pet_profile_edit_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots uploaded to Drive team folder (snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
