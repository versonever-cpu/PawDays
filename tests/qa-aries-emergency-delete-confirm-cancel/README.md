# QA item 47: emergency-contact delete-confirm cancel (Esc / elsewhere)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Distinct from PR #104 (cancel via 「回聯絡人清單」 `r17Contacts`): this
item dismisses the inline delete confirmation by clicking elsewhere in
the sheet and by Esc.

Scenario: create pet → care toolbox → 醫院與常用電話 → add starred
（⭐ 緊急時優先） contact (fake name/phone) → edit → 「刪除這個聯絡人」
(`data-action=r17ContactDelAsk`) → inline confirmation force-asserted
(`[data-r17-confirm]`, 確定刪除「…」？, `data-action=r17ContactDelNow`,
screenshot) → click elsewhere in sheet → Esc → contact still listed,
localStorage byte-identical → reload same storage → contact still present.

Finding: clicking elsewhere in the sheet does NOT cancel the inline
delete confirmation (confirmation stays open, contact kept); Esc
dismisses it. Recorded as-is, not presented as an elsewhere-cancel.

Run: `python3 test_emergency_delete_confirm_cancel.py` (Playwright +
sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/emergency-delete-confirm-cancel-{390,320}.png` (upload to Drive
`PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only).

Verifiers: Nero (main), Uni (second).
