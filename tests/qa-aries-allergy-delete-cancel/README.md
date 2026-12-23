# QA: allergy delete-cancel (isolated)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, fake data only, no product-code change.

Finding: there is no allergy-specific delete entry. `allergies` is a free-text
field (`name=allergies`) in the shared pet profile edit form
(`form[data-form=petEdit]`); the modal has no `recordDelete` and its sole
delete action is `deletePetStart` (whole-pet deletion, guest-only). The
closest removal path is clearing the field and saving, with no delete
confirmation.

Test (`test_allergy_delete_cancel.py`, Chromium 390/320): create a fake pet,
save allergy text, force-assert the absence above, clear the field, close,
discard the unsaved change, and assert the allergy text is retained
(emergency card), storage is byte-identical, and a same-storage reload is
unchanged. Evidence in `evidence/results.txt` + screenshots.

NOT_RUN: WebKit (binary unavailable), cloud save/delete, real device
(guest localStorage only). Overall PARTIAL pending non-author verification.
