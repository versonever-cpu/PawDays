# QA: allergy edit-cancel-retry

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data, no product-code change.

Allergy text edited in `form[data-form=petEdit] [name=allergies]` (whitelist form), two rounds with different unsaved text: sheet close button ✕ (`.modal-top [data-action=close]`, not Esc/backdrop) → unsaved warning → ✕ again (warning kept single) → `discardDraft`; reopen proves value restored/unsaved. Distinct from PR #69 (single-round edit-cancel), edit-Esc-retry and edit-outside-retry.

Finding: ✕ does not silently close a dirty edit; both rounds show 「還有未儲存的修改／繼續編輯／放棄修改」, discard required, change never saved. Overall PARTIAL: WebKit/cloud/real device NOT_RUN.

Run: `python3 test_allergy_edit_cancel_retry.py` from repo root layout (index.html/app.js/style.css two levels up).
