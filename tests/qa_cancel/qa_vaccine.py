"""QA cancel scenarios: vaccine (#98, #117, #131, #145, #162, #178, #191). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr98():
    """PR #98 vaccine-delete-cancel (head a7b87a58). QA: vaccine health record delete-cancel keeps the record. Vaccine is a
health_records row (kind=vaccine); delete is a two-tap arm
(data-action=recordDelete data-table=health_records inside the healthEdit
sheet, wide button '刪除這筆紀錄'), not a confirm dialog: first tap arms
it ('再按一次確認刪除，無法復原', data-confirm=1, .pd-armed); cancelling
(Esc here; tap-elsewhere / 5 s auto-cancel also exist) must disarm, keep
the vaccine record (item + date) and localStorage byte-identical, and the
record must still exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr98')
    RESULTS = []
    ORIG_ITEM, ORIG_DATE = 'QA綜合疫苗', '2026-12-20'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T08:55:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA疫苗刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create vaccine record (item + date) via UI
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(ORIG_DATE)
        form.locator('[name=note]').fill(ORIG_ITEM)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_ITEM and rec.get('occurred_on') == ORIG_DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        # open edit sheet, tap delete once -> armed confirm state (force-assert)
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == ORIG_ITEM
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # cancel the armed delete with Esc -> disarmed, original label restored
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # record + storage untouched by arm/cancel
        assert page.evaluate("(meta.state.health_records||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        # close edit sheet without changes; record still listed
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'modal should be closed'
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'vaccine-delete-cancel-{width}.png'))
        # reload same storage
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T08:55:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} vaccine {ORIG_ITEM} {ORIG_DATE} delete armed then Esc-cancelled; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr117():
    """PR #117 vaccine-delete-confirm-cancel (head aa7bfe87). QA: vaccine health record delete-confirm cancel paths keep the record.
Distinct from qa-aries-vaccine-delete-cancel (PR #98, Esc path): here the
armed two-tap confirm state (data-action=recordDelete
data-table=health_records inside the healthEdit sheet, '再按一次確認刪除，
無法復原', data-confirm=1, .pd-armed) is cancelled by (1) the 5 s
auto-cancel timer and (2) tapping elsewhere in the sheet. Both must disarm,
restore the original label, keep the vaccine record (item + date) and
localStorage byte-identical, and the record must survive reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr117')
    RESULTS = []
    ORIG_ITEM, ORIG_DATE = 'QA綜合疫苗', '2026-12-20'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:22:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA疫苗確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create vaccine record (item + date) via UI
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(ORIG_DATE)
        form.locator('[name=note]').fill(ORIG_ITEM)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_ITEM and rec.get('occurred_on') == ORIG_DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == ORIG_ITEM
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'vaccine-delete-confirm-cancel-{width}.png'))
        # (1) 5 s auto-cancel: advance clock past the arm timer
        page.clock.run_for(5100)
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after auto-cancel'
        # (2) re-arm, then tap elsewhere in the sheet (modal title) to cancel
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        # record + storage untouched by both cancel paths
        assert page.evaluate("(meta.state.health_records||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'modal should be closed'
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        # reload same storage
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:22:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} vaccine {ORIG_ITEM} {ORIG_DATE} delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr131():
    """PR #131 vaccine-delete-esc-cancel (head 1ac6e360). QA item 55: rabies vaccine delete Esc-cancel x2 keeps record. Distinct
from PR98 (single Esc, combined vaccine): rabies note, arm->Esc->re-arm->Esc.
health_records kind=vaccine, two-tap arm recordDelete/health_records in
healthEdit sheet. Baseline develop 14da2fd. Chromium 390/320. WebKit NOT_RUN."""
    ROOT = HARNESS_ROOT; HERE = evidence_dir('pr131')
    RESULTS=[]; ORIG_ITEM, ORIG_DATE='QA狂犬病疫苗Esc取消不刪除','2026-12-21'
    def load(page, store=None):
        page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
        page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""", store)
        page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
    def run(pw,width):
        browser=launch(pw)
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:28:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        load(page); page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA狂犬病疫苗刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
        health_screen(page); page.locator('[data-action=addHealth]').first.click(); form=page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine'); form.locator('[name=occurred_on]').fill(ORIG_DATE); form.locator('[name=note]').fill(ORIG_ITEM)
        form.locator('button:not([type=button])').last.click(); page.wait_for_function('(meta.state.health_records||[]).length===1'); page.wait_for_timeout(300)
        orig=page.evaluate("JSON.stringify(meta.state.health_records[0])"); rec=json.loads(orig)
        assert rec.get('kind')=='vaccine' and rec.get('note')==ORIG_ITEM and rec.get('occurred_on')==ORIG_DATE, orig
        store_before=page.evaluate("JSON.stringify(__store)"); screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen, screen[:1000]
        page.locator('[data-action=editHealth]').first.click(); page.wait_for_timeout(200); form=page.locator('form[data-form=healthEdit]')
        assert form.locator('[name=kind]').input_value()=='vaccine' and form.locator('[name=note]').input_value()==ORIG_ITEM
        btn=page.locator('[data-action=recordDelete][data-table=health_records]'); assert btn.count()==1 and '刪除這筆紀錄' in btn.inner_text()
        for i in (1,2):
            btn.click(); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm')=='1' and '再按一次確認刪除' in btn.inner_text() and 'pd-armed' in (btn.get_attribute('class') or '')
            if i==1: page.screenshot(path=str(HERE/'evidence'/f'vaccine-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape'); page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') is None and '刪除這筆紀錄' in btn.inner_text() and 'pd-armed' not in (btn.get_attribute('class') or ''), f'Esc {i} must disarm'
        assert page.evaluate("(meta.state.health_records||[]).length")==1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count()==0
        screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen
        assert page.evaluate("JSON.stringify(__store)")==store_before
        store=json.loads(store_before); page.close()
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time('2026-12-23T11:28:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
        load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
        screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors, errors
        browser.close(); RESULTS.append(f'PASS width={width} rabies vaccine {ORIG_DATE} arm->Esc x2 disarmed; record kept, storage byte-identical, present after reload'); print(RESULTS[-1])
    return run

def pr145():
    """PR #145 vaccine-delete-outside-cancel (head fdf650f3). QA item 69: cat triple vaccine delete tap-outside cancel x2 keeps record.
Distinct from PR98 (combined vaccine single Esc), PR117 (vaccine 5s
auto-cancel + one tap-elsewhere) and PR131 (rabies Esc x2): here a cat
triple vaccine record (health_records kind=vaccine, note
'QA貓三合一疫苗點外取消不刪除') armed two-tap confirm
(data-action=recordDelete data-table=health_records in healthEdit sheet)
is cancelled by tapping elsewhere twice (arm -> tap modal title -> re-arm
-> tap elsewhere again). Both must disarm, restore label, keep record and
localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr145')
    RESULTS = []
    NOTE, DATE = 'QA貓三合一疫苗點外取消不刪除', '2026-12-20'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:30:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA貓三合一疫苗刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(DATE)
        form.locator('[name=note]').fill(NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == NOTE and rec.get('occurred_on') == DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert NOTE in screen and '12/20' in screen, screen[:1000]
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == NOTE
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        # tap-outside cancel x2: arm -> tap modal title -> re-arm -> tap title again
        for i in (1, 2):
            btn.click()
            page.wait_for_timeout(200)
            assert_armed(btn)
            if i == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'vaccine-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click()
            page.wait_for_timeout(200)
            assert_disarmed(btn)
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
        assert page.evaluate("(meta.state.health_records||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0
        screen = health_screen(page)
        assert NOTE in screen and '12/20' in screen
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:30:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        screen = health_screen(page)
        assert NOTE in screen and '12/20' in screen
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} cat triple vaccine {DATE} delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr162():
    """PR #162 vaccine-edit-esc-cancel (head 72896de0). QA: vaccine health record edit - Esc cancel twice, note change not saved (item 86).

Vaccine records are health_records kind=vaccine, edited via
form[data-form=healthEdit], which is in the sheetHasUnsavedChanges
whitelist: changing the note then pressing Escape routes through
requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing. FINDING: Esc while the note
field is focused shows no warning (form stays, nothing saved);
blur+Esc is required, same as items 79-85 edit-Esc. Distinct from
PR #66 vaccine edit-cancel via the close button and the vaccine
delete Esc items (PR #131 rabies Esc x2): here a vaccine record
(note QA原始備註疫苗編輯Esc取消, 2026-12-20) is edited to note
QA不應儲存的疫苗備註修改 and cancelled with Escape twice (edit ->
change note -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). The changed note must never
be saved: record and localStorage byte-identical, present unchanged
after a same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr162')
    RESULTS = []
    CLOCK = '2026-12-23T13:58:00+08:00'
    ORIG_NOTE = 'QA原始備註疫苗編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的疫苗備註修改'
    ORIG_DATE = '2026-12-20'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA疫苗編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create vaccine record via UI
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(ORIG_DATE)
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_NOTE, orig
        assert rec.get('occurred_on') == ORIG_DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        for attempt in (1, 2):
            # open edit, change the note only
            page.locator('[data-action=editHealth]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=healthEdit]')
            assert form.count() == 1, 'health edit form expected'
            assert form.locator('[name=kind]').input_value() == 'vaccine'
            assert form.locator('[name=note]').input_value() == ORIG_NOTE
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            # Esc while note field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=healthEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=healthEdit]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'vaccine-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=healthEdit]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            # discard the draft -> sheet closes, change never saved
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=healthEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_records||[]).length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} vaccine note edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while note field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr178():
    """PR #178 vaccine-edit-outside-cancel (head 8f215970). QA: vaccine health record edit - outside/backdrop click cancel x2
(item 102).

Distinct from PR #162/item 86 (vaccine edit Esc-cancel, 2026-12-20),
PR #171-#177 (observation/health/diary/fund/medication/routine/
custom-tracker edit backdrop x2), PR #66 (vaccine edit-cancel via
close button) and PR #145 (vaccine delete tap-outside x2): here a
vaccine record (health_records kind=vaccine, 2026-12-18, original
note QA原始備註疫苗編輯點外取消) is edited via
form[data-form=healthEdit] (in sheetHasUnsavedChanges whitelist),
its note changed to QA不應儲存的疫苗點外備註修改, then the backdrop
outside the sheet is clicked twice in a row, recording honestly
whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time; record and localStorage
byte-identical, original present unchanged after same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr178')
    RESULTS = []
    CLOCK = '2026-12-23T15:20:00+08:00'
    ORIG_NOTE = 'QA原始備註疫苗編輯點外取消'
    NEW_NOTE = 'QA不應儲存的疫苗點外備註修改'
    ORIG_DATE = '2026-12-18'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA疫苗編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(ORIG_DATE)
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_NOTE, orig
        assert rec.get('occurred_on') == ORIG_DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editHealth]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=healthEdit]')
            assert form.count() == 1, 'health edit form expected'
            assert form.locator('[name=kind]').input_value() == 'vaccine'
            assert form.locator('[name=note]').input_value() == ORIG_NOTE
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=healthEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=healthEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'vaccine-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
            elif page.locator('form[data-form=healthEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(400)
            assert page.locator('form[data-form=healthEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
            screen = health_screen(page)
            assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_records||[]).length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for round_ in all_outcomes for o in round_]
        if all(not closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
        elif all(not closed and warning == 1 for closed, warning in flat):
            finding = '; backdrop click shows discard warning without closing/saving'
        elif all(closed for closed, warning in flat):
            finding = '; backdrop click closes dirty edit sheet without saving'
        else:
            finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
        RESULTS.append(f'PASS width={width} vaccine {ORIG_DATE} note edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, original record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr191():
    """PR #191 vaccine-delete-outside-retry-cancel (head dae984c2). QA item 115: vaccine delete outside/backdrop retry cancel.
Distinct from vaccine delete-outside (cat triple, tap modal title twice
with re-arm between), vaccine delete confirm-cancel and Esc-cancel, and
items 111-114 delete-outside-retry (observation/health/diary/fund):
here a vaccine record (health_records kind=vaccine, occurred_on
2026-12-19, note 'QA原始備註疫苗刪除點外二次取消') armed two-tap
delete confirm (data-action=recordDelete data-table=health_records
inside healthEdit sheet) receives TWO backdrop/outside clicks in a row
per round; the edit sheet is then closed/reopened and the double
outside click is repeated (retry round). Each outside click's effect
(sheet open? still armed?) is recorded honestly; record must be kept
and localStorage byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr191')
    RESULTS = []
    NOTE, DATE = 'QA原始備註疫苗刪除點外二次取消', '2026-12-19'




    def assert_retained(page, orig, store_before, where):
        assert page.evaluate("(meta.state.health_records||[]).length") == 1, where
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig, where
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

    def open_edit_and_arm(page, width, screenshot=False):
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == NOTE
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'vaccine-delete-outside-retry-cancel-{width}.png'))
        return btn


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:30:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA疫苗刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('vaccine')
        form.locator('[name=occurred_on]').fill(DATE)
        form.locator('[name=note]').fill(NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'vaccine' and rec.get('note') == NOTE and rec.get('occurred_on') == DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert NOTE in screen and '12/19' in screen, screen[:1000]
        rounds = []
        for rnd in (1, 2):
            open_edit_and_arm(page, width, screenshot=(rnd == 1))
            outcomes = []
            for click in (1, 2):
                open_now, _ = sheet_state(page)
                if not open_now:
                    outcomes.append('already-closed')
                    continue
                box = page.locator('.modal').first.bounding_box()
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(250)
                outcomes.append(sheet_state(page))
                assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
            rounds.append(outcomes)
            close_sheet(page)
            screen = health_screen(page)
            assert NOTE in screen and '12/19' in screen, screen[:1000]
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:30:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        screen = health_screen(page)
        assert NOTE in screen and '12/19' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, False) or o == 'already-closed' for o in flat):
            finding = '; backdrop/outside click disarms the armed delete (sheet state per click recorded above)'
        elif any(o == (True, True) for o in flat):
            finding = '; FINDING backdrop/outside click does NOT disarm armed delete in at least one click (record kept, sheet closed/reopened for retry round)'
        else:
            finding = '; backdrop/outside click closes the edit sheet (record kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} vaccine {DATE} delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(98, 'vaccine-delete-cancel', pr98), (117, 'vaccine-delete-confirm-cancel', pr117), (131, 'vaccine-delete-esc-cancel', pr131), (145, 'vaccine-delete-outside-cancel', pr145), (162, 'vaccine-edit-esc-cancel', pr162), (178, 'vaccine-edit-outside-cancel', pr178), (191, 'vaccine-delete-outside-retry-cancel', pr191)]
