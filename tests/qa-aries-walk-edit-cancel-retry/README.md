# Walk edit-cancel-retry QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, guest fake data.

Manual walk (40 min) note edited in two rounds with different values; each round cancelled via sheet ✕ `.modal-top [data-action=close]` (non-Esc, non-backdrop). Reopen proves note unsaved; record/localStorage byte-identical; reload unchanged.

Finding recorded in `evidence/results.txt` outcomes: `activityEdit` is not in `sheetHasUnsavedChanges` whitelist.

WebKit/cloud/real device: NOT_RUN. Overall PARTIAL.
