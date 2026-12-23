# QA vaccine edit cancel retry

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Vaccine health record (2026-12-21, note `QA原始備註疫苗編輯關閉取消二次`) edited via `form[data-form=healthEdit]`: change note, cancel with the sheet close (✕, `data-action=close`) button; reopen (note restored, proving not saved), change to a different value, close-cancel again. No Escape, no backdrop. Distinct from PR #66 single close-cancel, vaccine edit Esc-retry and edit-outside-retry.

Finding: ✕ on dirty edit does not silently close/discard; both rounds show 「還有未儲存的修改」 warning (close again keeps a single warning), `discardDraft` closes. Changes never saved; record/localStorage byte-identical, unchanged after reload.

Overall PARTIAL: WebKit/cloud/real device NOT_RUN.
