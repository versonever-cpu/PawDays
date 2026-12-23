# QA: pet-profile edit-cancel-retry (✕ cancel, two rounds)

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Browser: Chromium (sandboxed), widths 390/320, Asia/Taipei
- Record: pet `QA原始寵物編輯關閉取消二次`, guest fake data, name edited in
  `form[data-form=petEdit] [name=name]` (whitelist form)
- Route: cancel via sheet close button `.modal-top [data-action=close]` ✕
  (not Esc, not backdrop), two rounds with different unsaved names;
  reopen between rounds proves the change was not saved
- Distinct from PR #60 single-round edit close-cancel, pet-profile
  edit-Esc-retry and edit-outside-retry

## Finding

✕ does not silently close a dirty pet-profile edit: both rounds show the
「還有未儲存的修改／繼續編輯／放棄修改」warning, pressing ✕ again while
the warning is shown keeps a single warning, and `discardDraft` is required
to leave. Changed names are never saved; original pet record and
localStorage stay byte-identical, unchanged after reload.

## Run

```sh
python3 test_pet_profile_edit_cancel_retry.py
```

Requires baseline `index.html`/`app.js`/`style.css` two levels above this
directory. Results in `evidence/results.txt`; screenshots
`evidence/pet-profile-edit-cancel-retry-{390,320}.png`.

WebKit / cloud save / real device: NOT_RUN.
