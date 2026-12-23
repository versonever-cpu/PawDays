# QA: water edit outside/backdrop retry-cancel

Isolated QA only; no product code changed. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake
guest data.

Scenario: water record (kind=water, status=less, 340 mL, original
note). Round 1: edit amount to 777, click backdrop outside the sheet
twice, close via blur+Esc discard warning. Reopen edit (amount back
to 340, proving unsaved). Round 2 (retry): edit amount to a different
value 888, click backdrop twice again. Outcomes (sheet closed /
discard warning shown) recorded honestly in `evidence/results.txt`;
changed amounts must never be saved, original record and localStorage
byte-identical, unchanged after reload.

Distinct from item 109/PR #185 water edit outside-cancel (same amount
both rounds).

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-water-edit-outside-retry-cancel/test_water_edit_outside_retry_cancel.py`
(from repo root with baseline index.html/style.css/app.js present).

WebKit / cloud save / real device: NOT_RUN.
