# Routine delete Esc-retry-cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.
Nail routine `QA剪指甲例行刪除Esc二次取消` (kind=nail, due 2027-01-24): arm delete in edit sheet, Esc disarms (sheet stays open), close/reopen, arm again, Esc again. Record kept, localStorage byte-identical, present after same-storage reload.
Distinct from PR #133 same-sheet Esc x2.
WebKit/cloud/real device: NOT_RUN. Overall PARTIAL.
Run: `~/workspace/tools/py-venv/bin/python tests/qa-aries-routine-delete-esc-retry-cancel/test_routine_delete_esc_retry_cancel.py` with baseline index.html/app.js/style.css at repo root, proxy env unset, PATH including ~/workspace/tools/bin.
