# QA: water observation edit-cancel

Isolated QA dispatched by Sonder (confirmed no file-lock collision), Verso approved direct dispatch.
Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. No product code changed.

Definition: edit a water record, change the value, then cancel (close the edit
modal without saving, confirm discard). The displayed value returns to the
original, storage is unchanged, and after reload it is still the original.

Run (Chromium, widths 390 and 320):

```bash
python tests/qa-aries-water-cancel/test_water_cancel.py
```

Flow per width: create pet -> create water observation (status=usual,
amount=180 mL) -> record original + storage -> open edit, set amount=999 and
status=more -> close modal -> discard-draft confirm -> assert record, storage
and screen unchanged (180 mL, no 999) -> reload with same storage -> assert
again -> screenshot.

Evidence: `evidence/results.txt` (text). Screenshots stay local
(`evidence/water-cancel-390.png`, `evidence/water-cancel-320.png`) because the
snapshot push only carries UTF-8 text.

Not verified: WebKit (binary unavailable in this environment), cloud save,
real device. Guest localStorage only.
