# QA: water edit cancel-button retry

Isolated QA only; no product code changed. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest.

Water record kind=water status=less 340 mL, note
`QA原始備註飲水編輯關閉取消二次`. Round 1 edit amount to 777, cancel
with sheet close button ✕ (`.modal-top [data-action=close]`, not Esc,
not backdrop): unsaved-changes warning, ✕ again keeps single warning,
discardDraft closes. Reopen shows 340 proving unsaved. Round 2 edit to
different value 888, ✕-cancel again. Changed amounts never saved;
record/localStorage byte-identical, unchanged after reload.

Distinct from water edit-Esc-retry (Esc route) and
edit-outside-retry (backdrop route).

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-water-edit-cancel-retry/test_water_edit_cancel_retry.py`

WebKit / cloud / real device: NOT_RUN.
