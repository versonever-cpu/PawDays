# QA vaccine edit Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Vaccine health record (note `QA原始備註疫苗編輯Esc二次取消`) edited via `form[data-form=healthEdit]`: change note, Esc-cancel; reopen (note restored, proving not saved), change to a different value, Esc-cancel again. Distinct from PR #162 same-value Esc x2.

Finding: Esc while note field focused shows no discard warning (form stays, nothing saved); blur+Esc shows 「還有未儲存的修改」 warning, second Esc keeps warning, `discardDraft` closes. Changes never saved; record/localStorage byte-identical, unchanged after reload.

Overall PARTIAL: WebKit/cloud/real device NOT_RUN.
