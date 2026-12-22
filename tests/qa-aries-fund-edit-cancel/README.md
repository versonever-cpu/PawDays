# QA: fund record edit-cancel

Isolated QA dispatched by Sonder (confirmed no file-lock collision).
Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. No product code changed.
Verifiers: Nero (main), Uni (second).

Definition: create a fund deposit of NT$500, open edit, change amount to 750
and kind to expense, then close the modal and discard. Amount, kind and the
balance display must stay unchanged, storage byte-identical, and the deposit
still NT$500 after reload.

Run (Chromium, widths 390 and 320):

```bash
python tests/qa-aries-fund-edit-cancel/test_fund_edit_cancel.py
```

Evidence: `evidence/results.txt` (text). Screenshots stay local
(`evidence/fund-edit-cancel-390.png`, `evidence/fund-edit-cancel-320.png`)
because the snapshot push only carries UTF-8 text.

Not verified: WebKit NOT_RUN (binary unavailable in this environment), cloud
save NOT_RUN, real device NOT_RUN. Guest localStorage only.
