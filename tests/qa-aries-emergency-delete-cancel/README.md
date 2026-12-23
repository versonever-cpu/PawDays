# QA item 28: emergency-contact delete-cancel keeps the contact

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → assert pet-profile emergency fields have no delete
button → care toolbox → 醫院與常用電話 → add starred (⭐ 緊急時優先）
contact (fake name/phone) → edit → 「刪除這個聯絡人」
(`data-action=r17ContactDelAsk`) → inline confirmation force-asserted
(`[data-r17-confirm]`, 確定刪除「…」？刪除後無法復原。,
`data-action=r17ContactDelNow`) → cancel via 「回聯絡人清單」
(`data-action=r17Contacts`; there is no explicit 取消 button) → contact
still listed, localStorage byte-identical → reload same storage → contact
still present.

Entry note: the delete entry exists in the contacts edit sheet. The
pet-profile emergency contact fields (`em_contact_name` /
`em_contact_phone`) have no dedicated delete button; removing them is
clear-fields + save, with no delete confirmation.

Run: `python3 test_emergency_delete_cancel.py` (Playwright + sandboxed
Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/emergency-delete-cancel-{390,320}.png` (upload to Drive
`PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only).

Verifiers: Nero (main), Uni (second).
