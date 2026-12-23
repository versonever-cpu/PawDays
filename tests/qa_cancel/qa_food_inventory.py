"""QA cancel scenarios: food-inventory (#102, #121, #135, #149, #164, #180, #195). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr102():
    """PR #102 food-inventory-delete-cancel (head c6d3941e). QA: food inventory delete-cancel keeps the item. Supplies delete lives in
the edit sheet (data-action=r21SupDel, wide button '刪除這項用品'; the old
list supplyDelete link is removed), two-tap arm: first tap arms it
('再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1, .pd-armed);
cancelling (Esc here; tap-elsewhere / 5 s auto-cancel also exist) must
disarm, keep the food item (kind=food, days 30, spare 3) and localStorage
byte-identical, and the item must still exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320, fake data only.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr102')
    RESULTS = []
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA原始飼料', '30', '3'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 30 天' in text, (label, text[:1000])
        assert '備品 3 包' in text, (label, text[:1000])
        # delete link must not be on the list row (moved into edit sheet)
        assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label
        return text

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:08:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create food inventory item via UI: name + stock (days + spare packs)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(ORIG_DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        # no delete button when creating a new item
        assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 30, orig
        assert rec.get('r21', {}).get('spare') == 3, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before delete')
        # open edit sheet, tap delete once -> armed confirm state (force-assert)
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1, 'r21SupDel button expected in supply edit sheet'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # cancel the armed delete with Esc -> disarmed, original label restored
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # item + storage untouched by arm/cancel
        assert page.evaluate("supList().length") == 1
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        # close edit sheet without changes; item still listed with stock
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        assert_original(page, 'after cancel')
        item = page.locator('.modal .sup-item').first
        item.scroll_into_view_if_needed()
        page.wait_for_timeout(100)
        page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-cancel-{width}.png'))
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:08:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        reloaded = page.evaluate("JSON.stringify(supList()[0])")
        assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} food inventory delete armed then Esc-cancelled; item/stock kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr121():
    """PR #121 food-inventory-delete-confirm-cancel (head 350a99e7). QA: food inventory delete-confirm cancel paths keep the item.
Distinct from qa-aries-food-inventory-delete-cancel (PR #102, Esc path):
here the armed two-tap confirm state (data-action=r21SupDel inside the
supply edit sheet, '再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1,
.pd-armed) is cancelled by (1) the 5 s auto-cancel timer and (2) tapping
elsewhere in the sheet. Both must disarm, restore the original label
('刪除這項用品'), clear the sheet's own r21Live.confirm state so one tap
never deletes, keep the food item (kind=food, days 30, spare 3) and
localStorage byte-identical, and the item must survive reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320,
fake data only. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr121')
    RESULTS = []
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA確認取消飼料', '30', '3'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 30 天' in text, (label, text[:1000])
        assert '備品 3 包' in text, (label, text[:1000])
        assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label
        return text

    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(page, btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # sheet's own confirm state cleared too: next single tap re-arms, never deletes
        assert page.evaluate("r21Live.confirm") == '', page.evaluate("r21Live.confirm")

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:42:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create food inventory item via UI: name + stock (days + spare packs)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(ORIG_DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 30, orig
        assert rec.get('r21', {}).get('spare') == 3, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before delete')
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1, 'r21SupDel button expected in supply edit sheet'
        assert_disarmed(page, btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-confirm-cancel-{width}.png'))
        # (1) 5 s auto-cancel: advance clock past the arm timer
        page.clock.run_for(5100)
        page.wait_for_timeout(200)
        assert_disarmed(page, btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after auto-cancel'
        # (2) re-arm (proves one tap does not delete), then tap elsewhere (modal title)
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        assert page.evaluate("supList().length") == 1, 'single tap after cancel must not delete'
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(page, btn)
        # item + storage untouched by both cancel paths
        assert page.evaluate("supList().length") == 1
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        assert_original(page, 'after cancel')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:42:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        reloaded = page.evaluate("JSON.stringify(supList()[0])")
        assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} food inventory delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; item/stock kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr135():
    """PR #135 food-inventory-delete-esc-cancel (head 8eae8af9). QA: wet-food inventory delete Esc-cancel twice keeps the item.
Distinct from PR102 (single Esc, dry food 30d/3 packs): this uses wet food
(QA濕糧庫存, 14 days, 6 spare packs) and cancels twice (arm->Esc->re-arm->Esc).
Delete entry: supply edit sheet data-action=r21SupDel two-tap arm
('再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1, .pd-armed).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320, fake data only. WebKit NOT_RUN (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr135')
    RESULTS = []
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA濕糧庫存', '14', '6'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 14 天' in text, (label, text[:1000])
        assert '備品 6 包' in text, (label, text[:1000])
        return text

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:46:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA濕糧刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(ORIG_DAYS)
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 14, orig
        assert rec.get('r21', {}).get('spare') == 6, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before delete')
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        for i in (1, 2):
            btn.click()
            page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') == '1', f'arm {i} failed'
            assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' in (btn.get_attribute('class') or '')
            if i == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') is None, f'Esc {i} must disarm'
            assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("supList().length") == 1
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        assert_original(page, 'after cancel')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:46:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} wet-food delete armed then Esc-cancelled twice; item/stock kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr149():
    """PR #149 food-inventory-delete-outside-cancel (head 5bbac679). QA: treat inventory delete outside-cancel keeps the item. Distinct from PR #102 Esc, PR #121 5s+elsewhere once, PR #135 wet-food Esc x2: here treat item (kind=treat, 20 days, 2 spare) armed two-tap confirm (r21SupDel) cancelled by tapping elsewhere twice (arm->outside->re-arm->outside). Disarm, label restored, r21Live.confirm cleared, item/storage byte-identical, survives reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320 fake data. WebKit/cloud/real: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr149')
    RESULTS = []
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA零食點外取消', '20', '2'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 20 天' in text, (label, text[:1000])
        assert '備品 2 包' in text, (label, text[:1000])
        assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label
        return text

    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(page, btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # sheet's own confirm state cleared too: next single tap re-arms, never deletes
        assert page.evaluate("r21Live.confirm") == '', page.evaluate("r21Live.confirm")

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:42:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create food inventory item via UI: name + stock (days + spare packs)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('treat')
        form.locator('[name=days]').fill(ORIG_DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'treat' and rec['days'] == 20, orig
        assert rec.get('r21', {}).get('spare') == 2, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before delete')
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1, 'r21SupDel button expected in supply edit sheet'
        assert_disarmed(page, btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-outside-cancel-{width}.png'))
        # outside cancel x2: tap modal title (elsewhere), re-arm, tap elsewhere again
        for i in (1,2):
            page.locator('.modal .modal-top h3').first.click()
            page.wait_for_timeout(200)
            assert_disarmed(page, btn)
            assert page.evaluate("supList().length") == 1, 'outside cancel must not delete'
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside cancel {i}'
            if i == 1:
                btn.click(); page.wait_for_timeout(200); assert_armed(btn)
                assert page.evaluate("supList().length") == 1, 'single tap after cancel must not delete'
        # item + storage untouched by both cancel paths
        assert page.evaluate("supList().length") == 1
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        assert_original(page, 'after cancel')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:42:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        reloaded = page.evaluate("JSON.stringify(supList()[0])")
        assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} food inventory delete-confirm armed, cancelled by tap-elsewhere twice; item/stock kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr164():
    """PR #164 food-inventory-edit-esc-cancel (head 8f40db3a). QA: food inventory edit - Esc cancel twice, name change not saved (item 88).

Food inventory edit uses form[data-form=supply], which is NOT in the
sheetHasUnsavedChanges whitelist (known since PR #67): changing the name
then pressing Escape is expected to close the sheet with NO discard
warning (no '還有未儲存的修改' / keepDraft / discardDraft), unlike
whitelisted forms in items 79-87 where blur+Esc shows the warning.
This test records the actual focused-Esc and blur+Esc behaviour as-is
and force-asserts the name change is never saved either way.
Distinct from PR #67 food edit-cancel via close button and PR #135
food delete Esc-cancel x2: here a food item (kind=food)
QA乾糧編輯Esc取消 (45 days, 2 spare packs) is edited to
QA不應儲存的食物名稱修改 and cancelled with Escape, whole round
repeated twice. Original name/stock must be retained:
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr164')
    RESULTS = []
    CLOCK = '2026-12-23T14:09:00+08:00'
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA乾糧編輯Esc取消', '45', '2'
    NEW_NAME = 'QA不應儲存的食物名稱修改'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 45 天' in text, (label, text[:1000])
        assert '備品 2 包' in text, (label, text[:1000])
        assert NEW_NAME not in text, (label, text[:1000])
        return text

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(ORIG_DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 45, orig
        assert rec.get('r21', {}).get('spare') == 2, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before edit')

        focused_esc = blur_esc = None
        for attempt in (1, 2):
            page.locator('.modal [data-action=supplyEdit]').first.click()
            form = page.locator('form[data-form=supply]'); form.wait_for()
            assert form.locator('[name=name]').input_value() == ORIG_NAME
            assert form.locator('[name=kind]').input_value() == 'food'
            form.locator('[name=name]').fill(NEW_NAME)
            assert form.locator('[name=name]').input_value() == NEW_NAME
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-edit-esc-cancel-{width}.png'))
            # Esc while name field focused: record as-is
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            focused_esc = (page.locator('form[data-form=supply]').count(),
                           page.locator('[data-draft-warning]').count())
            assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name saved on focused Esc'
            if focused_esc[0] == 1:
                # still open: blur, then Esc again
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                blur_esc = (page.locator('form[data-form=supply]').count(),
                            page.locator('[data-draft-warning]').count())
                assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name saved on blur Esc'
                if blur_esc[0] == 1 and blur_esc[1] == 1:
                    # warning shown (unexpected for supply): Esc again keeps it, discard closes
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(300)
                    assert page.locator('[data-draft-warning]').count() == 1
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            # FINDING force-asserted: supply not whitelisted -> no discard warning at all
            assert focused_esc[1] == 0, f'focused-Esc warning unexpectedly shown: {focused_esc}'
            if blur_esc is not None:
                assert blur_esc[1] == 0, f'blur+Esc warning unexpectedly shown: {blur_esc}'
            assert page.locator('form[data-form=supply]').count() == 0, 'edit sheet should be closed after Esc cancel'
            assert page.locator('[data-action=discardDraft]').count() == 0
            assert page.evaluate("JSON.stringify(supList()[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'
            assert_original(page, f'after Esc-cancel round {attempt}')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} food inventory {ORIG_NAME} name edit Esc-cancel x2 (focused-Esc form/warning={focused_esc}, blur+Esc form/warning={blur_esc}), name change not saved, original name/stock kept, storage byte-identical, unchanged after reload; FINDING form[data-form=supply] not in sheetHasUnsavedChanges whitelist, Esc closes with NO discard warning (unlike whitelisted forms items 79-87)')
        print(RESULTS[-1])
    return run

def pr180():
    """PR #180 food-inventory-edit-outside-cancel (head ce7c974a). QA: food inventory edit - outside/backdrop click cancel x2 (item 104).

Food inventory edit uses form[data-form=supply], which is NOT in the
sheetHasUnsavedChanges whitelist (known since PR #67; item 88/PR #164
found Esc closes the dirty sheet with NO discard warning). This test
records honestly what backdrop/outside clicks do instead: whether
each of two outside clicks closes the dirty edit sheet, shows the
unsaved-changes discard warning, or neither. Distinct from PR #164
food edit Esc-cancel (kind=food QA乾糧 45d), PR #67 food edit-cancel
via close button, PR #149 treat delete tap-outside x2 and
PR #171-#179 edit backdrop x2 series (whitelisted forms): here a wet
food item (kind=food) QA濕糧編輯點外取消 (30 days, 3 spare packs)
is edited to QA不應儲存的食物點外名稱修改, backdrop clicked twice,
whole round repeated twice. Changed name must never be saved;
original name/stock retained, localStorage byte-identical, unchanged
after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr180')
    RESULTS = []
    CLOCK = '2026-12-23T15:30:00+08:00'
    ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA濕糧編輯點外取消', '30', '3'
    NEW_NAME = 'QA不應儲存的食物點外名稱修改'



    def assert_original(page, label):
        text = supplies_list(page)
        assert ORIG_NAME in text, (label, text[:1000])
        assert '預估 30 天' in text, (label, text[:1000])
        assert '備品 3 包' in text, (label, text[:1000])
        assert NEW_NAME not in text, (label, text[:1000])
        return text

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        supplies_list(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(ORIG_NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(ORIG_DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
        form.locator('[name=r21_spare]').fill(ORIG_SPARE)
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 30, orig
        assert rec.get('r21', {}).get('spare') == 3, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before edit')

        all_outcomes = []
        for attempt in (1, 2):
            supplies_list(page)
            page.locator('.modal [data-action=supplyEdit]').first.click()
            form = page.locator('form[data-form=supply]'); form.wait_for()
            assert form.locator('[name=name]').input_value() == ORIG_NAME
            assert form.locator('[name=kind]').input_value() == 'food'
            form.locator('[name=name]').fill(NEW_NAME)
            assert form.locator('[name=name]').input_value() == NEW_NAME
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-edit-outside-cancel-{width}.png'))
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=supply]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
                if closed:
                    break
            all_outcomes.append(outcomes)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
            elif page.locator('form[data-form=supply]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(400)
            assert page.locator('form[data-form=supply]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(supList()[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
            assert_original(page, f'after outside-cancel round {attempt}')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for round_ in all_outcomes for o in round_]
        if all(not closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc needed to leave, also without warning since supply not whitelisted)'
        elif all(closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click closes dirty edit sheet directly with NO discard warning (supply not in sheetHasUnsavedChanges whitelist, consistent with item 88 Esc behaviour), nothing saved'
        elif all(not closed and warning == 1 for closed, warning in flat):
            finding = '; backdrop click shows discard warning without closing/saving'
        else:
            finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
        RESULTS.append(f'PASS width={width} food inventory {ORIG_NAME} name edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, name change not saved, original name/stock kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr195():
    """PR #195 food-delete-outside-retry-cancel (head e3a92cc6). QA item 119: food inventory delete outside/backdrop retry cancel.
Distinct from food-inventory delete-outside (treat, tap modal title x2
with re-arm between), food delete confirm-cancel / Esc-cancel, and
items 111-118 delete-outside-retry: here a dry-food item
(QA乾糧刪除點外二次取消, kind=food, 45 days, 3 spare) two-tap armed
delete confirm (r21SupDel, supply edit sheet) receives TWO backdrop/
outside clicks in a row per round; sheet is then closed, edit reopened,
delete re-armed, and the double backdrop click repeated (retry round).
Each click's effect (sheet open?, armed?) recorded honestly; item must
be kept and storage byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr195')
    RESULTS = []
    NAME, DAYS, SPARE = 'QA乾糧刪除點外二次取消', '45', '3'
    CLOCK = '2026-12-23T16:50:00+08:00'


    def supplies(page):
        page.evaluate("supplyOpen()"); page.wait_for_timeout(300)
        return page.locator('.modal').inner_text()

    def assert_original(page, label):
        t = supplies(page)
        assert NAME in t and '預估 45 天' in t and '備品 3 包' in t, (label, t[:1000])
        assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label


    def open_armed(page):
        supplies(page)
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1 and not armed(btn), 'delete must start disarmed'
        assert '刪除這項用品' in btn.inner_text()
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
        assert armed(btn), 'delete must arm on first tap'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        return btn

    def run(pw, width):
        b = launch(pw)
        page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食物點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
        supplies(page)
        page.locator('.modal [data-action=supplyAdd]').click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        form.locator('[name=name]').fill(NAME)
        form.locator('[name=kind]').select_option('food')
        form.locator('[name=days]').fill(DAYS)
        assert form.locator('[name=r21_spare]').count(), 'spare field missing'
        form.locator('[name=r21_spare]').fill(SPARE)
        assert page.locator('[data-action=r21SupDel]').count() == 0
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % NAME)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(supList()[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'food' and rec['days'] == 45 and rec.get('r21', {}).get('spare') == 3, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_original(page, 'before')
        rounds = []
        for rnd in (1, 2):
            btn = open_armed(page)
            if rnd == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'food-delete-outside-retry-cancel-{width}.png'))
            outcomes = []
            for click in (1, 2):
                if page.locator('form[data-form=supply]').count() == 0:
                    outcomes.append('already-closed'); continue
                box = page.locator('.modal').bounding_box()
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(400)
                sheet_open = page.locator('form[data-form=supply]').count() > 0
                outcomes.append((sheet_open, armed(btn) if sheet_open else False))
                assert page.evaluate("supList().length") == 1, f'deleted round{rnd}-backdrop{click}'
                assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
            rounds.append(outcomes)
            if page.locator('form[data-form=supply]').count():
                assert not armed(btn), f'still armed after backdrop x2 round{rnd}'
                assert page.evaluate("r21Live.confirm") == ''
                page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
            assert page.evaluate("JSON.stringify(__store)") == store_before
            assert_original(page, f'after round{rnd}')
        store = json.loads(store_before)
        page.close()
        page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert_original(page, 'after reload')
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert not errors, errors
        b.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, False) for o in flat):
            finding = '; FINDING backdrop click 1 disarms armed delete confirm, sheet stays open; click 2 stays disarmed, sheet still open (both rounds, reopened retry)'
        elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[0]) for o in flat):
            finding = '; backdrop click closes the edit sheet in at least one click (item kept, reopened for retry round)'
        else:
            finding = '; backdrop outcomes mixed (item kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} dry-food {NAME} 45d spare3 delete armed, backdrop/outside x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, item kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(102, 'food-inventory-delete-cancel', pr102), (121, 'food-inventory-delete-confirm-cancel', pr121), (135, 'food-inventory-delete-esc-cancel', pr135), (149, 'food-inventory-delete-outside-cancel', pr149), (164, 'food-inventory-edit-esc-cancel', pr164), (180, 'food-inventory-edit-outside-cancel', pr180), (195, 'food-delete-outside-retry-cancel', pr195)]
