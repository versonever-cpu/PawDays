# QA: custom tracker delete-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. Tests-only, no product code change. Fake data only.

Covers both custom-tracker delete paths (both are `form[data-form=customState]` confirm modals; cancel = close X without submitting):

1. Record withdraw: history → 撤回 (`customWithdrawAsk`) → 確認撤回這筆紀錄 → cancel. Record stays active (not 已撤回).
2. Unused definition drop: edit sheet → 刪除這個未使用項目… (`customDropDefinition`, only offered when no history) → 確認刪除未使用項目 → cancel. Definition kept. A tracker with history offers no drop button (停用 only) — asserted.

Asserts storage (localStorage + custom tracker snapshot) byte-identical after each cancel and after reload, at Chromium 390/320.

Run: `python3 tests/qa-aries-custom-tracker-delete-cancel/test.py` (Playwright + sandboxed Chromium; route interception gives a real https origin for IndexedDB/locks, as in PR #65).

WebKit: NOT_RUN (binary unavailable). Cloud save / real device: NOT_RUN (guest local only).
