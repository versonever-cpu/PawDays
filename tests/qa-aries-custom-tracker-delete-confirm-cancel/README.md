# QA: custom tracker delete-confirm cancel (Esc / backdrop)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake
data, guest local only.

Distinct from PR #101, which cancels both confirmation modals via the
close X. This item covers the other two dismissal paths on both
delete confirmations (`form[data-form=customState]`):

1. Record withdraw confirm (`customWithdrawAsk`, 確認撤回這筆紀錄)
2. Unused-definition drop confirm (`customDropDefinition`,
   確認刪除未使用項目)

- Esc: confirmation closes, record/trackers retained, storage
  byte-identical, present after same-context reload.
- Backdrop click (outside the modal): **finding** — backdrop action
  is a no-op in baseline, so the confirmation stays open and data is
  retained; Esc then closes it. Asserted as observed, not as a cancel.

Run: `python test_custom_tracker_delete_confirm_cancel.py` with the
baseline `app.js` / `index.html` / `style.css` two levels up and a
sandboxed Chromium on PATH. Results in `evidence/results.txt`,
screenshots in `evidence/`.

WebKit / cloud save / real device: NOT_RUN.
