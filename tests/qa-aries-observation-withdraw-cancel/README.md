# QA: observation withdraw-confirm cancel

Isolated QA dispatched by Sonder (confirmed no file-lock collision).
Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. No product code changed.
Verifiers: Nero (main), Uni (second).

Definition: create a water observation (status=usual, amount=180 mL), open edit,
tap 「撤回這筆紀錄」, then cancel on the withdraw confirmation form. The record
must still exist with amount/status unchanged, storage byte-identical, and still
present after reload.

Run (Chromium, widths 390 and 320):

```bash
python tests/qa-aries-observation-withdraw-cancel/test_observation_withdraw_cancel.py
```

Evidence: `evidence/results.txt` (text). Screenshots stay local
(`evidence/observation-withdraw-cancel-390.png`,
`evidence/observation-withdraw-cancel-320.png`) because the snapshot push only
carries UTF-8 text.

Not verified: WebKit NOT_RUN (binary unavailable in this environment), cloud
save NOT_RUN, real device NOT_RUN. Guest localStorage only.
