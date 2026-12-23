# QA item 61: emergency-contact delete Esc cancel (second contact, twice)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Distinct from PR #104 (cancel via 「回聯絡人清單」 `r17Contacts`) and
PR #123 (elsewhere+Esc on the starred contact): this item creates a
starred first contact plus a non-starred second contact, then dismisses
the second contact's inline delete confirmation by Esc twice.

Scenario: create pet → care toolbox → 醫院與常用電話 → add starred
（⭐ 緊急時優先） first contact and non-starred second contact (fake
names/phones) → edit second contact → 「刪除這個聯絡人」
(`data-action=r17ContactDelAsk`) → inline confirmation force-asserted
(`[data-r17-confirm]`, 確定刪除「…」？, `data-action=r17ContactDelNow`,
screenshot) → Esc → reopen confirmation → Esc again → both contacts
still listed, localStorage byte-identical → reload same storage → both
contacts still present.

Run: `python3 test_emergency_delete_esc_cancel.py` (Playwright +
sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/emergency-delete-esc-cancel-{390,320}.png` (upload to Drive
`PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only).

Verifiers: Nero (main), Uni (second).
