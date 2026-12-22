# QA: allergy edit-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Create pet, set allergies `雞肉（嚴重）`, edit to `牛肉（輕微）不應保存`,
close modal, force-assert discard confirmation, discard. Assert
`pet.allergies` unchanged, pet JSON and localStorage byte-identical,
emergency card shows original, reload (same storage) still original.

Note: allergies shares the pet profile edit form
(`form[data-form=petEdit]`, field `name=allergies`, free text, maxlength 500);
there is no separate severity field, so item+severity are asserted as text
on the distinct allergies field.

Run: Chromium (sandboxed) 390/320 via Playwright Python, guest localStorage.
WebKit / cloud / real device: NOT_RUN.
