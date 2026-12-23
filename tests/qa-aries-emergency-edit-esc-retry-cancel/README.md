# Emergency edit Esc retry cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Emergency contact `QA原始緊急聯絡人編輯Esc二次取消 / 0912-345-678` (petEdit `em_contact_name`, whitelist form) renamed in two rounds with different new names; each round Esc-cancelled, reopened to prove unsaved, then repeated.

Finding: focused-field Esc shows no discard warning (sheet stays, nothing saved); blur+Esc shows 「還有未儲存的修改」, Esc again keeps warning, `discardDraft` closes. Original contact retained, localStorage byte-identical, unchanged after reload.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.
