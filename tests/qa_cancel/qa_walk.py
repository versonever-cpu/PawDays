"""QA cancel scenarios: walk (#105, #112, #124, #138, #152, #167, #183, #198). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr105():
    """PR #105 walk-delete-cancel (head b897d3e9). QA item 29: walk/activity delete-cancel keeps the record.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Entry: walk tab list row -> 編輯 (data-action=activityEdit) -> edit sheet
wide 刪除這筆紀錄 (data-action=recordDelete, walk_sessions). Two-tap arm,
no confirm dialog: first tap arms ('再按一次確認刪除，無法復原',
data-confirm=1, .pd-armed); Esc cancels/disarm. Record + localStorage
byte-identical, present after reload. Chromium 390/320, fake data only.
WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr105')
    RESULTS = []
    NOTE = 'QA散步不刪除'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:22:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA散步刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('08:00')
        form.locator('[name=minutes]').fill('25')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 1500 and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        # list row has 編輯 (activityEdit), not direct delete; open edit sheet
        assert page.locator('#screen [data-action=recordDelete]').count() == 0, 'list row should not expose direct delete'
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1, 'recordDelete expected in activity edit sheet'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must arm after first tap'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'walk-delete-cancel-{width}.png'))
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:22:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} walk delete armed in activityEdit sheet then Esc-cancelled; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr112():
    """PR #112 walk-timer-delete-cancel (head 23582893). QA item 36: walk timer delete-cancel keeps the timer.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Entry: Activity tab, start walk timer, pause at 65s -> 取消本次計時
(data-action=walkReset) -> confirm modal 要取消這次計時嗎？
(confirmWalkReset danger button). Cancel path = 保留計時
([data-keep-walk], data-action=close). Timer seconds, draft key and
localStorage byte-identical; after reload the unfinished-timer banner
still shows 00:01:05 paused, no walk_session created.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr112')
    RESULTS = []



    def draft_keys(page):
        return page.evaluate("Object.keys(__store).filter(k=>k.startsWith('pawdays-activity-draft:'))")

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:58:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA計時不刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        screen = walk_screen(page)
        assert page.locator('[data-action=walkToggle]').count() == 1, screen[:1000]
        assert page.locator('[data-action=walkReset]').count() == 0, 'no cancel-timer before start'
        # start timer, advance 65s, pause to freeze elapsed
        page.locator('[data-action=walkToggle]').click()
        page.wait_for_timeout(200)
        assert page.evaluate("Boolean(meta.activeWalk)"), 'timer should be running'
        page.clock.set_fixed_time('2026-12-23T09:59:05+08:00')  # +65s
        page.locator('[data-action=walkToggle]').click()  # pause
        page.wait_for_timeout(200)
        assert page.evaluate("meta.activeWalk") is None, 'timer should be paused'
        assert page.evaluate("meta.walkSeconds") == 65, page.evaluate("meta.walkSeconds")
        assert page.locator('#timer').inner_text() == '00:01:05', page.locator('#timer').inner_text()
        assert len(draft_keys(page)) == 1, draft_keys(page)
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
        store_before = page.evaluate("JSON.stringify(__store)")
        # open delete/cancel confirmation
        btn = page.locator('[data-action=walkReset]')
        assert btn.count() == 1 and '取消本次計時' in btn.inner_text(), btn.inner_text()
        btn.click(); page.wait_for_timeout(200)
        modal = page.locator('.modal')
        assert modal.count() == 1, 'cancel confirmation modal expected'
        mtext = modal.inner_text()
        assert '要取消這次計時嗎' in mtext, mtext
        assert '不會存成活動紀錄' in mtext, mtext
        danger = page.locator('.modal [data-action=confirmWalkReset]')
        assert danger.count() == 1 and '取消這次計時' in danger.inner_text(), mtext
        keep = page.locator('.modal [data-keep-walk]')
        assert keep.count() == 1 and '保留計時' in keep.inner_text(), mtext
        modal.screenshot(path=str(HERE / 'evidence' / f'walk-timer-delete-cancel-{width}.png'))
        # cancel the deletion: keep timer
        keep.click(); page.wait_for_timeout(300)
        assert page.locator('.modal').count() == 0, 'modal should close after keep'
        assert page.evaluate("meta.walkSeconds") == 65, 'timer seconds changed after delete-cancel'
        assert page.evaluate("Boolean(meta.walkScope)"), 'timer scope lost after delete-cancel'
        assert len(draft_keys(page)) == 1, draft_keys(page)
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        screen = walk_screen(page)
        assert '00:01:05' in screen and '繼續計時' in screen and '取消本次計時' in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        # reload same storage: unfinished paused timer banner preserved
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:59:05+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
        assert len(draft_keys(page)) == 1, draft_keys(page)
        screen = walk_screen(page)
        assert '未結束' in screen and '00:01:05' in screen and '上次已暫停' in screen, screen[:1000]
        assert page.locator('[data-action=resumeWalkDraft]').count() == 1
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} walk timer paused 65s -> walkReset confirm modal -> keep timer: seconds/draft kept, storage byte-identical, reload unfinished banner 00:01:05 paused, no walk_session')
        print(RESULTS[-1])
    return run

def pr124():
    """PR #124 walk-delete-confirm-cancel (head 8acb939c). QA item 48: walk delete-confirm cancel paths keep the record.
Distinct from qa-aries-walk-delete-cancel (PR #105, Esc path): here the
armed two-tap confirm state (data-action=recordDelete walk_sessions inside
activityEdit sheet, '再按一次確認刪除，無法復原', data-confirm=1,
.pd-armed) is cancelled by (1) 5 s auto-cancel and (2) tapping elsewhere
in the sheet. Both disarm, restore '刪除這筆紀錄', record (25 min,
QA確認取消不刪除散步) + localStorage byte-identical, survives reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr124')
    RESULTS = []
    NOTE = 'QA確認取消不刪除散步'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:57:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA散步確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('08:00')
        form.locator('[name=minutes]').fill('25')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 1500 and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.locator('#screen [data-action=recordDelete]').count() == 0
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click(); page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'walk-delete-confirm-cancel-{width}.png'))
        # (1) 5 s auto-cancel
        page.clock.run_for(5100)
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        # (2) re-arm (one tap must not delete), tap elsewhere (modal title)
        btn.click(); page.wait_for_timeout(200)
        assert_armed(btn)
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:57:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} walk delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr138():
    """PR #138 walk-delete-esc-cancel (head 54139764). QA item 62: long-distance walk delete Esc-cancel twice keeps record.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #105 (25-min walk, single Esc) and PR #124 (5s auto-cancel
+ tap-elsewhere): long walk 180 min, note carries 8 km (manual activity form
has no distance field), Esc cancel twice (arm -> Esc -> re-arm -> Esc).
Entry: walk list 編輯 (activityEdit) -> edit sheet 刪除這筆紀錄
(recordDelete, walk_sessions), two-tap arm, no confirm dialog.
Record + localStorage byte-identical, present after reload.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr138')
    RESULTS = []
    NOTE = 'QA長距離散步8公里Esc取消不刪除'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:00:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA長距離散步')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('06:00')
        form.locator('[name=minutes]').fill('180')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 10800 and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.locator('#screen [data-action=recordDelete]').count() == 0, 'list row should not expose direct delete'
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1, 'recordDelete expected in activity edit sheet'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        for cycle in (1, 2):
            btn.click(); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') == '1', f'cycle {cycle}: delete must arm after first tap'
            assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
            if cycle == 2:
                page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'walk-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape'); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') is None, f'cycle {cycle}: Esc must disarm'
            assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
            assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc-cancel'
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:00:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} long walk (180min) delete armed in activityEdit sheet then Esc-cancelled twice; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr152():
    """PR #152 walk-delete-outside-cancel (head b34c5564). QA item 76: short walk delete outside-cancel twice keeps record.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #105 (25-min walk, single Esc), PR #124 (5s auto-cancel
+ tap-elsewhere once) and PR #138 (180-min long walk, Esc twice):
short walk 15 min, tap elsewhere (modal title) twice
(arm -> tap elsewhere -> re-arm -> tap elsewhere).
Entry: walk list 編輯 (activityEdit) -> edit sheet 刪除這筆紀錄
(recordDelete, walk_sessions), two-tap arm, no confirm dialog.
Record + localStorage byte-identical, present after reload.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr152')
    RESULTS = []
    NOTE = 'QA短散步15分點外取消不刪除'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T13:00:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA短散步')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('07:00')
        form.locator('[name=minutes]').fill('15')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 900 and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.locator('#screen [data-action=recordDelete]').count() == 0, 'list row should not expose direct delete'
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1, 'recordDelete expected in activity edit sheet'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        for cycle in (1, 2):
            btn.click(); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') == '1', f'cycle {cycle}: delete must arm after first tap'
            assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
            assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
            if cycle == 2:
                page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'walk-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') is None, f'cycle {cycle}: tap elsewhere must disarm'
            assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
            assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after outside-cancel'
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T13:00:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} short walk (15min) delete armed in activityEdit sheet then tap-elsewhere cancelled twice; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr167():
    """PR #167 walk-edit-esc-cancel (head 985d556b). QA: walk edit - Esc cancel twice, note change not saved (item 91).

A manual walk record (35 min, note QA原始備註散步編輯Esc取消) is
opened via walk list 編輯 (activityEdit) -> form[data-form=activityEdit],
its note changed to QA不應儲存的散步備註修改, then cancelled with
Escape; the whole edit -> change note -> Esc cycle is repeated twice.
FINDING recorded as-is: activityEdit is NOT in the
sheetHasUnsavedChanges whitelist (activityManual is, activityEdit is
not), so Esc while the note field is focused closes the edit sheet
directly with no discard warning at all (no 還有未儲存的修改 /
繼續編輯 / 放棄修改), same class as item 88 supply form; the changed
note is not saved either way. Distinct from PR #105 walk delete-cancel,
PR #124 walk delete-confirm-cancel, PR #138 walk delete Esc-cancel x2
(long walk) and PR #152 walk delete outside-cancel x2 (short walk):
here the note is edited and Esc-cancelled twice. Record and
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr167')
    RESULTS = []
    CLOCK = '2026-12-23T14:23:00+08:00'
    ORIG_NOTE = 'QA原始備註散步編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的散步備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA散步編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('07:00')
        form.locator('[name=minutes]').fill('35')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 2100 and ORIG_NOTE in rec.get('note', ''), orig
        assert ORIG_NOTE in walk_screen(page)
        page.wait_for_timeout(500)
        store_before = page.evaluate("JSON.stringify(__store)")

        for attempt in (1, 2):
            page.locator('#screen [data-action=activityEdit]').first.click()
            page.wait_for_timeout(300)
            form = page.locator('form[data-form=activityEdit]')
            assert form.count() == 1, 'activity edit form expected'
            assert form.locator('[name=note]').input_value() == ORIG_NOTE
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            assert page.locator('[data-draft-warning]').count() == 0
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'walk-edit-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            focused_esc_form = page.locator('form[data-form=activityEdit]').count()
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert focused_esc_form == 0, 'Esc closes activityEdit directly (not in unsaved whitelist)'
            assert focused_esc_warning == 0, 'no discard warning expected for activityEdit'
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'
            screen = walk_screen(page)
            assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = walk_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} walk (35min) note edit Esc-cancel x2 (focused-Esc form/warning=({focused_esc_form},{focused_esc_warning})), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING activityEdit not in sheetHasUnsavedChanges whitelist, Esc closes edit sheet directly with no discard warning, change not saved')
        print(RESULTS[-1])
    return run

def pr183():
    """PR #183 walk-edit-outside-cancel (head d4fb74ce). QA: walk edit - outside/backdrop click cancel x2 (item 107).

Walk edit uses form[data-form=activityEdit], which is NOT in the
sheetHasUnsavedChanges whitelist (activityManual is; item 91/PR #167
found Esc closes the dirty sheet with NO discard warning, same class
as item 88 supply). This test records honestly what backdrop/outside
clicks do instead: whether each of two outside clicks closes the
dirty edit sheet, shows the unsaved-changes discard warning, or
neither. Distinct from PR #167 walk edit Esc-cancel (35 min),
PR #105 walk delete-cancel, PR #124 walk delete-confirm-cancel,
PR #138 walk delete Esc-cancel x2 (long walk), PR #152 walk delete
outside-cancel x2 (short walk) and PR #171-#182 edit backdrop x2
series (mostly whitelisted forms; #180 supply non-whitelisted):
here a manual walk record (25 min, note QA原始備註散步編輯點外取消)
is edited to QA不應儲存的散步點外備註修改, backdrop clicked twice,
whole round repeated twice. Changed note must never be saved;
original record retained, localStorage byte-identical, unchanged
after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr183')
    RESULTS = []
    CLOCK = '2026-12-23T15:45:00+08:00'
    ORIG_NOTE = 'QA原始備註散步編輯點外取消'
    NEW_NOTE = 'QA不應儲存的散步點外備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA散步編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('08:00')
        form.locator('[name=minutes]').fill('25')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 1500 and ORIG_NOTE in rec.get('note', ''), orig
        assert ORIG_NOTE in walk_screen(page)
        page.wait_for_timeout(500)
        store_before = page.evaluate("JSON.stringify(__store)")

        all_outcomes = []
        for attempt in (1, 2):
            walk_screen(page)
            page.locator('#screen [data-action=activityEdit]').first.click()
            page.wait_for_timeout(300)
            form = page.locator('form[data-form=activityEdit]')
            assert form.count() == 1, 'activity edit form expected'
            assert form.locator('[name=note]').input_value() == ORIG_NOTE
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            assert page.locator('[data-draft-warning]').count() == 0
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'walk-edit-outside-cancel-{width}.png'))
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=activityEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
                if closed:
                    break
            all_outcomes.append(outcomes)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
            elif page.locator('form[data-form=activityEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(400)
            assert page.locator('form[data-form=activityEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
            screen = walk_screen(page)
            assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for round_ in all_outcomes for o in round_]
        if all(not closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc needed to leave, also without warning since activityEdit not whitelisted)'
        elif all(closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click closes dirty edit sheet directly with NO discard warning (activityEdit not in sheetHasUnsavedChanges whitelist, consistent with item 91 Esc behaviour), nothing saved'
        elif all(not closed and warning == 1 for closed, warning in flat):
            finding = '; backdrop click shows discard warning without closing/saving'
        else:
            finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
        RESULTS.append(f'PASS width={width} walk (25min) note edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr198():
    """PR #198 walk-delete-outside-retry-cancel (head fa051482). QA item 122: walk record delete outside/backdrop retry cancel.
Distinct from walk delete-outside (15-min, tap modal title x2 with
re-arm between), walk delete confirm-cancel / Esc-cancel, and items
111-121 delete-outside-retry: here a 32-min walk
(QA散步刪除點外二次取消) two-tap armed delete confirm (recordDelete,
activityEdit sheet) receives TWO backdrop/outside clicks in a row per
round; sheet is then closed, edit reopened, delete re-armed, and the
double backdrop click repeated (retry round). Each click's effect
(sheet open?, armed?) recorded honestly; record must be kept and
storage byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr198')
    RESULTS = []
    NOTE = 'QA散步刪除點外二次取消'
    CLOCK = '2026-12-23T17:15:00+08:00'




    def open_armed(page):
        walk_screen(page)
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1 and not armed(btn), 'delete must start disarmed'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
        assert armed(btn), 'delete must arm on first tap'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        return btn

    def run(pw, width):
        b = launch(pw)
        page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA散步點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
        walk_screen(page)
        page.locator('[data-action=addActivity]').first.click()
        form = page.locator('form[data-form=activityManual]'); form.wait_for()
        form.locator('[name=activity_type]').select_option('walk')
        form.locator('[name=start_time]').fill('07:30')
        form.locator('[name=minutes]').fill('32')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
        rec = json.loads(orig)
        assert rec.get('duration_seconds') == 1920 and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.locator('#screen [data-action=recordDelete]').count() == 0
        rounds = []
        for rnd in (1, 2):
            btn = open_armed(page)
            if rnd == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'walk-delete-outside-retry-cancel-{width}.png'))
            outcomes = []
            for click in (1, 2):
                if page.locator('form[data-form=activityEdit]').count() == 0:
                    outcomes.append('already-closed'); continue
                box = page.locator('.modal').bounding_box()
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(400)
                sheet_open = page.locator('form[data-form=activityEdit]').count() > 0
                outcomes.append((sheet_open, armed(btn) if sheet_open else False))
                assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1, f'deleted round{rnd}-backdrop{click}'
                assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
                assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
            rounds.append(outcomes)
            if page.locator('form[data-form=activityEdit]').count():
                assert not armed(btn), f'still armed after backdrop x2 round{rnd}'
                page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
            assert page.evaluate("JSON.stringify(__store)") == store_before
            screen = walk_screen(page)
            assert NOTE in screen, (f'after round{rnd}', screen[:1000])
        store = json.loads(store_before)
        page.close()
        page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        screen = walk_screen(page)
        assert NOTE in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert not errors, errors
        b.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, False) for o in flat):
            finding = '; FINDING backdrop click 1 disarms armed delete confirm, sheet stays open; click 2 stays disarmed, sheet still open (both rounds, reopened retry)'
        elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[0]) for o in flat):
            finding = '; backdrop click closes the edit sheet in at least one click (record kept, reopened for retry round)'
        else:
            finding = '; backdrop outcomes mixed (record kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} walk 32min {NOTE} delete armed, backdrop/outside x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(105, 'walk-delete-cancel', pr105), (112, 'walk-timer-delete-cancel', pr112), (124, 'walk-delete-confirm-cancel', pr124), (138, 'walk-delete-esc-cancel', pr138), (152, 'walk-delete-outside-cancel', pr152), (167, 'walk-edit-esc-cancel', pr167), (183, 'walk-edit-outside-cancel', pr183), (198, 'walk-delete-outside-retry-cancel', pr198)]
