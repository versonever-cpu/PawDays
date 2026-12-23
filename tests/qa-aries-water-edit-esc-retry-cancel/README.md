# QA: water edit Esc retry-cancel

Isolated QA only; no product code changed. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest.

Water record kind=water status=less 340 mL. Round 1 edit amount to
777, Esc-cancel (focused Esc recorded, blur+Esc warning, Esc again,
discardDraft). Reopen shows 340 proving unsaved. Round 2 edit to
different value 888, Esc-cancel again. Changed amounts never saved;
record/localStorage byte-identical, unchanged after reload.

Distinct from water edit outside-cancel items.

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-water-edit-esc-retry-cancel/test_water_edit_esc_retry_cancel.py`

WebKit / cloud / real device: NOT_RUN.
