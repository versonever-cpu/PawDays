# QA item 123: pet profile delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create cat pet QA貓咪刪除點外二次取消 (species=cat) → pet profile edit → guest-only 「刪除這隻毛孩…」 (`data-action=deletePetStart`) → delete confirmation `form[data-form=petDelete]` with confirm_name filled → backdrop/outside click twice in a row, recording whether the confirmation stays open per click → close (Esc if still open) → reopen confirmation, refill confirm_name, backdrop x2 again (retry round) → pet kept, localStorage byte-identical → reload same storage → pet present.

Distinct from pet-profile delete outside-cancel (dog, single backdrop click per reopen), delete confirm-cancel / Esc-cancel, pet-profile edit outside/Esc-cancel, and items 111–122 delete-outside-retry.

Run: `python3 test_pet_profile_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, 390/320).

Evidence: `evidence/results.txt`; screenshots to Drive `PawDays 團隊檔案/QA證據/`.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
