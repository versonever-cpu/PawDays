# QA: diary delete-confirm cancel paths keep the entry

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create diary entry (mood happy, original note) → open edit sheet → tap 「刪除這篇日記…」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除日記（照片保留）」, `.pd-armed`) and screenshotted → cancel by 5 s auto-cancel (clock advanced 5.1 s) → disarmed, original label restored → re-arm → cancel by tapping elsewhere in the sheet (modal title) → disarmed → entry kept, localStorage byte-identical → close sheet, entry still listed → reload same storage → entry still present.

Entry note: diary delete is a two-tap arm inside the `diaryEdit` sheet (`data-action=diaryDelete`), not a confirm dialog. Distinct from `qa-aries-diary-delete-cancel` (PR #71), which exercised the Esc cancel path; this item exercises the 5 s auto-cancel and tap-elsewhere paths only.

Run: `python3 test_diary_delete_confirm_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
