# Emergency edit cancel retry QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Emergency contact `QA原始緊急聯絡人編輯關閉取消二次 / 0912-345-678` (petEdit `em_contact_name`, whitelist form) renamed in two rounds with different new names; each round cancelled via sheet close button ✕ (`.modal-top [data-action=close]`, not Esc, not backdrop), reopened to prove unsaved, then repeated.

Finding: ✕ on dirty edit does not silently discard — both rounds show 「還有未儲存的修改」 warning, ✕ again during warning keeps a single warning, `discardDraft` closes. Original contact retained, localStorage byte-identical, unchanged after reload.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.
