# QA 取消情境整併對照表

來源：PR #98–#205 共 108 支草稿 QA PR。每支只新增 `tests/qa-aries-*/`（測試檔、README、evidence），已逐支確認**只改 tests/**，沒有要排除的 PR。

整併方式：
- 每支 PR 的情境步驟與每一條 assert **原文保留**，包成 `pr<編號>()`，依紀錄種類分到 16 個模組 `tests/qa_cancel/qa_<種類>.py`。
- 重複的共用步驟（載入 App、各分頁畫面讀取、armed/disarmed 檢查、保留檢查、關閉 sheet 等 24 個函式）只在**內容逐字相同**時才換成 `harness.py` 的同一份；內容不同的同名函式留在原情境裡，不硬合。
- 換掉的只有：瀏覽器啟動（改成 `launch(pw)`，可切 WebKit）、截圖與 results.txt 的寫入位置（改到暫存資料夾，不再寫進 repo）。
- 執行：`python3 tests/test_qa_cancel_matrix.py`（Chromium）、`PAWDAYS_BROWSER=webkit python3 tests/test_qa_cancel_matrix.py`（WebKit）。每個情境跑 390 和 320 兩種寬度。`QA_ONLY=117,131` 只跑指定 PR。
- 已接進 `tests/run_all_local.sh`（Chromium 與 WEBKIT=1 段）。**沒有接進 CI**：一個引擎約 30 分鐘，會吃 CI 免費額度，是否加進 CI 由 Verso 決定。

| 原 PR | head | 情境 | 新位置 | 換成共用的步驟 | 有沒有漏 |
|---|---|---|---|---|---|
| #98 | `a7b87a58` | vaccine-delete-cancel | `qa_vaccine.py::pr98` | health_screen, load | 無 |
| #99 | `dc6fe9dd` | deworm-delete-cancel | `qa_deworm.py::pr99` | health, load | 無 |
| #100 | `8140b9af` | routine-delete-cancel | `qa_routine.py::pr100` | health, load | 無 |
| #101 | `fd4a8fff` | custom-tracker-delete-cancel | `qa_custom_tracker.py::pr101` | define, open_manager, snapshot | 無 |
| #102 | `c6d3941e` | food-inventory-delete-cancel | `qa_food_inventory.py::pr102` | load, supplies_list | 無 |
| #103 | `dfe995c0` | grooming-delete-cancel | `qa_grooming.py::pr103` | diary_screen, load | 無 |
| #104 | `9e48fb0d` | emergency-delete-cancel | `qa_emergency.py::pr104` | load, open_contacts | 無 |
| #105 | `b897d3e9` | walk-delete-cancel | `qa_walk.py::pr105` | load, walk_screen | 無 |
| #106 | `c30e5ac0` | pet-profile-delete-cancel | `qa_pet_profile.py::pr106` | home | 無 |
| #107 | `3d32c953` | medication-delete-cancel | `qa_medication.py::pr107` | health_screen, load | 無 |
| #108 | `c18c9f82` | allergy-delete-cancel | `qa_allergy.py::pr108` | emergency_card, load, show_allergies | 無 |
| #109 | `165a6831` | water-delete-cancel | `qa_water.py::pr109` | health_screen, load | 無 |
| #110 | `055e5870` | observation-batch-delete-cancel | `qa_observation.py::pr110` | health_screen, load | 無 |
| #111 | `50bc0f8e` | observation-withdraw-delete-cancel | `qa_observation.py::pr111` | close_modals, load | 無 |
| #112 | `23582893` | walk-timer-delete-cancel | `qa_walk.py::pr112` | load, walk_screen | 無 |
| #113 | `0d39e2d4` | health-delete-confirm-cancel | `qa_health.py::pr113` | assert_armed, assert_disarmed, health_screen, load | 無 |
| #114 | `affe8d8d` | diary-delete-confirm-cancel | `qa_diary.py::pr114` | diary_screen, load | 無 |
| #115 | `a6fb4a6f` | fund-delete-confirm-cancel | `qa_fund.py::pr115` | assert_armed, assert_disarmed, fund_screen, load | 無 |
| #116 | `f5841612` | observation-delete-confirm-cancel | `qa_observation.py::pr116` | assert_retained, close_modals, load | 無 |
| #117 | `aa7bfe87` | vaccine-delete-confirm-cancel | `qa_vaccine.py::pr117` | assert_armed, assert_disarmed, health_screen, load | 無 |
| #118 | `5437cffd` | deworm-delete-confirm-cancel | `qa_deworm.py::pr118` | health, load | 無 |
| #119 | `44237d64` | routine-delete-confirm-cancel | `qa_routine.py::pr119` | health, load | 無 |
| #120 | `965feaa1` | custom-tracker-delete-confirm-cancel | `qa_custom_tracker.py::pr120` | define, open_manager, snapshot | 無 |
| #121 | `350a99e7` | food-inventory-delete-confirm-cancel | `qa_food_inventory.py::pr121` | load, supplies_list | 無 |
| #122 | `b32b368e` | grooming-delete-confirm-cancel | `qa_grooming.py::pr122` | diary_screen, load | 無 |
| #123 | `287322e3` | emergency-delete-confirm-cancel | `qa_emergency.py::pr123` | load, open_contacts | 無 |
| #124 | `8acb939c` | walk-delete-confirm-cancel | `qa_walk.py::pr124` | assert_armed, assert_disarmed, load, walk_screen | 無 |
| #125 | `027a88a0` | pet-profile-delete-confirm-cancel | `qa_pet_profile.py::pr125` | home, load | 無 |
| #126 | `674cf1e4` | water-delete-confirm-cancel | `qa_water.py::pr126` | health_screen, load | 無 |
| #127 | `d141014f` | observation-delete-esc-cancel | `qa_observation.py::pr127` | assert_retained, close_modals, load | 無 |
| #128 | `74923df6` | health-delete-esc-cancel | `qa_health.py::pr128` | health_screen | 無 |
| #129 | `7501725c` | diary-delete-esc-cancel | `qa_diary.py::pr129` | diary_screen, load | 無 |
| #130 | `21502ab0` | fund-delete-esc-cancel | `qa_fund.py::pr130` | fund_screen, load | 無 |
| #131 | `1ac6e360` | vaccine-delete-esc-cancel | `qa_vaccine.py::pr131` | health_screen | 無 |
| #132 | `51863eba` | deworm-delete-esc-cancel | `qa_deworm.py::pr132` | health, load | 無 |
| #133 | `b5692681` | routine-delete-esc-cancel | `qa_routine.py::pr133` | health, load | 無 |
| #134 | `e6db1990` | custom-tracker-delete-esc-cancel | `qa_custom_tracker.py::pr134` | manager | 無 |
| #135 | `8eae8af9` | food-inventory-delete-esc-cancel | `qa_food_inventory.py::pr135` | load, supplies_list | 無 |
| #136 | `80e729ff` | grooming-delete-esc-cancel | `qa_grooming.py::pr136` | diary_screen, load | 無 |
| #137 | `3083715c` | emergency-delete-esc-cancel | `qa_emergency.py::pr137` | add_contact, load, open_contacts | 無 |
| #138 | `54139764` | walk-delete-esc-cancel | `qa_walk.py::pr138` | load, walk_screen | 無 |
| #139 | `2330b2ca` | pet-profile-delete-esc-cancel | `qa_pet_profile.py::pr139` | home, load | 無 |
| #140 | `74b8ec54` | water-delete-esc-cancel | `qa_water.py::pr140` | health_screen, load | 無 |
| #141 | `c7b7a828` | observation-delete-outside-cancel | `qa_observation.py::pr141` | assert_retained, close_modals, load | 無 |
| #142 | `6fc69244` | health-delete-outside-cancel | `qa_health.py::pr142` | assert_armed, assert_disarmed, health_screen, load | 無 |
| #143 | `e6c9b40c` | diary-delete-outside-cancel | `qa_diary.py::pr143` | diary_screen, load | 無 |
| #144 | `cd4824cc` | fund-delete-outside-cancel | `qa_fund.py::pr144` | assert_armed, assert_disarmed, fund_screen, load | 無 |
| #145 | `fdf650f3` | vaccine-delete-outside-cancel | `qa_vaccine.py::pr145` | assert_armed, assert_disarmed, health_screen, load | 無 |
| #146 | `64d44906` | deworm-delete-outside-cancel | `qa_deworm.py::pr146` | health, load | 無 |
| #147 | `8b8b8f2d` | routine-delete-outside-cancel | `qa_routine.py::pr147` | health, load | 無 |
| #148 | `2403d13a` | custom-tracker-delete-outside-cancel | `qa_custom_tracker.py::pr148` | manager | 無 |
| #149 | `5bbac679` | food-inventory-delete-outside-cancel | `qa_food_inventory.py::pr149` | load, supplies_list | 無 |
| #150 | `974f8ddf` | grooming-delete-outside-cancel | `qa_grooming.py::pr150` | diary_screen, load | 無 |
| #151 | `5c06f753` | emergency-delete-outside-cancel | `qa_emergency.py::pr151` | add_contact, load, open_contacts | 無 |
| #152 | `b34c5564` | walk-delete-outside-cancel | `qa_walk.py::pr152` | load, walk_screen | 無 |
| #153 | `365f652a` | pet-profile-delete-outside-cancel | `qa_pet_profile.py::pr153` | home, load | 無 |
| #154 | `79e13b11` | water-delete-outside-cancel | `qa_water.py::pr154` | health_screen, load | 無 |
| #155 | `d6a60a41` | observation-edit-esc-cancel | `qa_observation.py::pr155` | health_screen, load | 無 |
| #156 | `eae7bd4b` | health-edit-esc-cancel | `qa_health.py::pr156` | health_screen, load | 無 |
| #157 | `f5b96508` | diary-edit-esc-cancel | `qa_diary.py::pr157` | diary_screen, load | 無 |
| #158 | `1bd3ad1f` | fund-edit-esc-cancel | `qa_fund.py::pr158` | fund_screen, load | 無 |
| #159 | `aa4f1dbd` | medication-edit-esc-cancel | `qa_medication.py::pr159` | health_screen, load | 無 |
| #160 | `cc2a6d90` | routine-edit-esc-cancel | `qa_routine.py::pr160` | health, load | 無 |
| #161 | `23cb07f2` | custom-tracker-edit-esc-cancel | `qa_custom_tracker.py::pr161` | open_manager, snapshot | 無 |
| #162 | `72896de0` | vaccine-edit-esc-cancel | `qa_vaccine.py::pr162` | health_screen, load | 無 |
| #163 | `5b86ee07` | deworm-edit-esc-cancel | `qa_deworm.py::pr163` | health, load | 無 |
| #164 | `8f40db3a` | food-inventory-edit-esc-cancel | `qa_food_inventory.py::pr164` | load, supplies_list | 無 |
| #165 | `e9c94191` | grooming-edit-esc-cancel | `qa_grooming.py::pr165` | diary_screen, load | 無 |
| #166 | `41eb7cc2` | emergency-edit-esc-cancel | `qa_emergency.py::pr166` | emergency_card, load | 無 |
| #167 | `985d556b` | walk-edit-esc-cancel | `qa_walk.py::pr167` | load, walk_screen | 無 |
| #168 | `5cc8816b` | pet-profile-edit-esc-cancel | `qa_pet_profile.py::pr168` | home, load, open_pet_edit | 無 |
| #169 | `2a50e897` | water-edit-esc-cancel | `qa_water.py::pr169` | health_screen, load | 無 |
| #170 | `aebaaa74` | allergy-edit-esc-cancel | `qa_allergy.py::pr170` | home, load, open_pet_edit, show_allergies | 無 |
| #171 | `569cdb82` | observation-edit-outside-cancel | `qa_observation.py::pr171` | health_screen, load | 無 |
| #172 | `f0222756` | health-edit-outside-cancel | `qa_health.py::pr172` | health_screen, load | 無 |
| #173 | `8d6534d4` | diary-edit-outside-cancel | `qa_diary.py::pr173` | diary_screen, load | 無 |
| #174 | `9d04f670` | fund-edit-outside-cancel | `qa_fund.py::pr174` | fund_screen, load | 無 |
| #175 | `eb4b8e58` | medication-edit-outside-cancel | `qa_medication.py::pr175` | health_screen, load | 無 |
| #176 | `b0630252` | routine-edit-outside-cancel | `qa_routine.py::pr176` | health, load | 無 |
| #177 | `68c3186c` | custom-tracker-edit-outside-cancel | `qa_custom_tracker.py::pr177` | open_manager, snapshot | 無 |
| #178 | `8f215970` | vaccine-edit-outside-cancel | `qa_vaccine.py::pr178` | health_screen, load | 無 |
| #179 | `0c357e40` | deworm-edit-outside-cancel | `qa_deworm.py::pr179` | health, load | 無 |
| #180 | `ce7c974a` | food-inventory-edit-outside-cancel | `qa_food_inventory.py::pr180` | load, supplies_list | 無 |
| #181 | `942d548f` | grooming-edit-outside-cancel | `qa_grooming.py::pr181` | diary_screen, load | 無 |
| #182 | `765a62ad` | emergency-edit-outside-cancel | `qa_emergency.py::pr182` | emergency_card, load | 無 |
| #183 | `d4fb74ce` | walk-edit-outside-cancel | `qa_walk.py::pr183` | load, walk_screen | 無 |
| #184 | `7307232e` | pet-profile-edit-outside-cancel | `qa_pet_profile.py::pr184` | load, open_pet_edit | 無 |
| #185 | `d00dde0c` | water-edit-outside-cancel | `qa_water.py::pr185` | health_screen, load | 無 |
| #186 | `850f13ea` | allergy-edit-outside-cancel | `qa_allergy.py::pr186` | home, load, open_pet_edit, show_allergies | 無 |
| #187 | `d2a0a889` | observation-delete-outside-retry-cancel | `qa_observation.py::pr187` | assert_retained, close_modals, load | 無 |
| #188 | `4f663179` | health-delete-outside-retry-cancel | `qa_health.py::pr188` | close_sheet, health_screen, load, sheet_state | 無 |
| #189 | `f538a7d8` | diary-delete-outside-retry-cancel | `qa_diary.py::pr189` | diary_screen, load | 無 |
| #190 | `bb345d1d` | fund-delete-outside-retry-cancel | `qa_fund.py::pr190` | fund_screen, load | 無 |
| #191 | `dae984c2` | vaccine-delete-outside-retry-cancel | `qa_vaccine.py::pr191` | close_sheet, health_screen, load, sheet_state | 無 |
| #192 | `f70aba84` | deworm-delete-outside-retry-cancel | `qa_deworm.py::pr192` | load | 無 |
| #193 | `53b0896a` | routine-delete-outside-retry-cancel | `qa_routine.py::pr193` | load | 無 |
| #194 | `672b1d93` | custom-tracker-delete-outside-retry-cancel | `qa_custom_tracker.py::pr194` | manager | 無 |
| #195 | `e3a92cc6` | food-delete-outside-retry-cancel | `qa_food_inventory.py::pr195` | armed, load | 無 |
| #196 | `e2427031` | grooming-delete-outside-retry-cancel | `qa_grooming.py::pr196` | diary_screen, load | 無 |
| #197 | `bb6c172e` | emergency-delete-outside-retry-cancel | `qa_emergency.py::pr197` | add_contact, load, open_contacts | 無 |
| #198 | `fa051482` | walk-delete-outside-retry-cancel | `qa_walk.py::pr198` | armed, load, walk_screen | 無 |
| #199 | `6da9c8c3` | pet-profile-delete-outside-retry-cancel | `qa_pet_profile.py::pr199` | home, load | 無 |
| #200 | `cac0e318` | water-delete-outside-retry-cancel | `qa_water.py::pr200` | close_modals, health_screen, load | 無 |
| #201 | `f543f374` | observation-edit-outside-retry-cancel | `qa_observation.py::pr201` | health_screen, load | 無 |
| #202 | `1cc034a1` | health-edit-outside-retry-cancel | `qa_health.py::pr202` | health_screen, load | 無 |
| #203 | `b4956eee` | diary-edit-outside-retry-cancel | `qa_diary.py::pr203` | diary_screen, load | 無 |
| #204 | `7b3ffed1` | fund-edit-outside-retry-cancel | `qa_fund.py::pr204` | fund_screen, load | 無 |
| #205 | `7ec4acd4` | medication-edit-outside-retry-cancel | `qa_medication.py::pr205` | health_screen, load | 無 |
