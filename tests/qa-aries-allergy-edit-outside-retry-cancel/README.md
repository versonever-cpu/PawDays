# QA: allergy edit outside/backdrop retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data, no product-code change.

Allergy free-text (`form[data-form=petEdit] [name=allergies]`, form in `sheetHasUnsavedChanges` whitelist): saved text `QA原始過敏雞肉編輯點外二次取消` is edited, backdrop outside the sheet clicked twice, sheet closed (blur+Esc warning → `discardDraft`), reopened (value back to original, proving unsaved), edited to a different value, backdrop clicked twice again (retry round). Outcomes (closed/warning per click) recorded honestly; changed text must never be saved; original record and localStorage byte-identical, unchanged after reload.

Distinct from item 110/PR #186 (allergy edit backdrop ×2, same value both rounds) and item 94/PR #170 (allergy edit Esc-cancel).

Run: `python3 test_allergy_edit_outside_retry_cancel.py` (needs Playwright + sandboxed Chromium on PATH; app files at repo root).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
