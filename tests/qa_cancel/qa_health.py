"""QA cancel scenarios: health (#113, #128, #142, #156, #172, #188, #202). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr113():
    """PR #113 health-delete-confirm-cancel (head 0d39e2d4). QA: health record delete-confirm cancel paths keep the record.
Distinct from qa-aries-health-delete-cancel (Esc path): here the armed
two-tap confirm state (data-action=recordDelete data-table=health_records,
'再按一次確認刪除，無法復原', data-confirm=1, .pd-armed) is cancelled by
(1) the 5 s auto-cancel timer and (2) tapping elsewhere in the sheet.
Both must disarm, restore the original label, keep the 5.25 kg record and
localStorage byte-identical, and the record must survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr113')
    RESULTS = []





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:05:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA健康確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('weight')
        form.locator('[name=weight_kg]').fill('5.25')
        form.locator('[name=note]').fill('QA確認取消不刪除')
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'weight' and float(rec.get('weight_kg')) == 5.25, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert '5.25' in health_screen(page)
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'health-delete-confirm-cancel-{width}.png'))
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
        assert page.locator('form[data-form=healthEdit]').count() == 0
        assert '5.25' in health_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:05:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert '5.25' in health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} weight 5.25kg delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr128():
    """PR #128 health-delete-esc-cancel (head 74923df6). QA: health (temperature) record delete armed-confirm cancelled by Esc.
Distinct from qa-aries-health-delete-cancel (weight record Esc) and
qa-aries-health-delete-confirm-cancel (5s/tap-elsewhere): here a test-kind
temperature record (note 體溫 38.5°C; baseline has no temperature kind)
armed two-tap confirm (data-action=recordDelete data-table=health_records)
is cancelled by Esc twice; record + storage byte-identical, survives reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT; HERE = evidence_dir('pr128'); RESULTS=[]
    def load(page,store=None):
        page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
        page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
        page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
    def assert_armed(btn):
        assert btn.get_attribute('data-confirm')=='1'; assert '再按一次確認刪除' in btn.inner_text(); assert 'pd-armed' in (btn.get_attribute('class') or '')
    def assert_disarmed(btn):
        assert btn.get_attribute('data-confirm') is None; assert '刪除這筆紀錄' in btn.inner_text(); assert 'pd-armed' not in (btn.get_attribute('class') or '')
    def run(pw,width):
        browser=launch(pw)
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T11:14:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA健康Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1')
        health_screen(page); page.locator('[data-action=addHealth]').first.click()
        form=page.locator('form[data-form=health]'); form.locator('[name=kind]').select_option('test')
        form.locator('[name=note]').fill('體溫 38.5°C QA Esc取消不刪除')
        form.locator('button:not([type=button])').last.click(); page.wait_for_function('(meta.state.health_records||[]).length===1'); page.wait_for_timeout(300)
        orig=page.evaluate("JSON.stringify(meta.state.health_records[0])"); rec=json.loads(orig)
        assert rec.get('kind')=='test' and '38.5' in rec.get('note',''),orig
        store_before=page.evaluate("JSON.stringify(__store)"); assert '38.5' in health_screen(page)
        page.locator('[data-action=editHealth]').first.click(); page.wait_for_timeout(200)
        btn=page.locator('[data-action=recordDelete][data-table=health_records]'); assert btn.count()==1; assert_disarmed(btn)
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        page.screenshot(path=str(HERE/'evidence'/f'health-delete-esc-cancel-{width}.png'))
        for i in range(2):
            page.keyboard.press('Escape'); page.wait_for_timeout(200)
            # Esc may disarm in place or close sheet; either way record kept.
            if page.locator('form[data-form=healthEdit]').count():
                assert_disarmed(btn)
                if i==0:
                    btn.click(); page.wait_for_timeout(200); assert_armed(btn)
            else:
                break
        assert page.evaluate("(meta.state.health_records||[]).length")==1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert '38.5' in health_screen(page); assert page.evaluate("JSON.stringify(__store)")==store_before
        store=json.loads(store_before); page.close()
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T11:14:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
        load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig; assert '38.5' in health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
        browser.close(); RESULTS.append(f'PASS width={width} temperature test-record 38.5C delete armed, Esc-cancelled; record kept, storage byte-identical, present after reload'); print(RESULTS[-1])
    return run

def pr142():
    """PR #142 health-delete-outside-cancel (head 6fc69244). QA: health record delete tap-outside cancel twice keeps the record.
Distinct from qa-aries-health-delete-confirm-cancel (weight 5.25kg, 5s
auto-cancel + one tap-elsewhere) and qa-aries-health-delete-esc-cancel
(temperature note, Esc x2): here a heartbeat health record (kind=test,
note 'QA心跳120次/分點外取消不刪除'; baseline has no heartbeat kind) armed
two-tap confirm (data-action=recordDelete data-table=health_records) is
cancelled by tapping elsewhere twice (arm -> tap modal title -> re-arm ->
tap elsewhere again). Both must disarm, restore label, keep record and
localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr142')
    RESULTS = []
    NOTE = 'QA心跳120次/分點外取消不刪除'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:17:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA健康點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('test')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'test' and NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert NOTE in health_screen(page)
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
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
                page.screenshot(path=str(HERE / 'evidence' / f'health-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click()
            page.wait_for_timeout(200)
            assert_disarmed(btn)
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
        assert page.evaluate("(meta.state.health_records||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0
        assert NOTE in health_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:17:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert NOTE in health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} heartbeat health record delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr156():
    """PR #156 health-edit-esc-cancel (head eae7bd4b). QA: health weight record edit - Esc cancel twice, value change not saved (item 80).

Health edit uses form[data-form=healthEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the weight then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING: Esc while
the weight input is focused shows no warning (form stays, nothing
saved); blur+Esc is required, same as item 79 observation edit. Distinct from
PR #58 health weight edit-cancel via the X/close button (4.50 -> 9.90)
and the health delete Esc items (PR #128 temperature Esc x2): here a
6.25 kg weight record (note QA原始備註體重編輯Esc取消) is edited to
8.80 kg and cancelled with Escape twice (edit -> change value -> Esc
-> warning -> Esc again, warning kept -> discardDraft; then reopen
and repeat). The changed value must never be saved: record and
localStorage byte-identical, present unchanged after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr156')
    RESULTS = []
    CLOCK = '2026-12-23T13:25:00+08:00'
    ORIG_NOTE = 'QA原始備註體重編輯Esc取消'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA體重編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create weight record 6.25 kg via UI
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('weight')
        form.locator('[name=weight_kg]').fill('6.25')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'weight' and float(rec.get('weight_kg')) == 6.25, orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '6.25' in screen, screen[:1000]

        for attempt in (1, 2):
            # open edit, change the weight value only
            page.locator('[data-action=editHealth]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=healthEdit]')
            assert form.count() == 1, 'health edit form expected'
            assert float(form.locator('[name=weight_kg]').input_value()) == 6.25
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=weight_kg]').fill('8.80')
            assert float(form.locator('[name=weight_kg]').input_value()) == 8.8
            # Esc while weight input focused: recorded as-is (no save, no silent close)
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
                page.screenshot(path=str(HERE / 'evidence' / f'health-edit-esc-cancel-{width}.png'))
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
        assert '6.25' in screen and '8.8' not in screen, screen[:1000]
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
        assert '6.25' in screen and '8.8' not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} weight 6.25kg edit to 8.80 Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), value change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while weight input focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr172():
    """PR #172 health-edit-outside-cancel (head f0222756). QA: health weight record edit - outside/backdrop click cancel x2 (item 96).

Distinct from PR #156/item 80 (health weight edit Esc-cancel),
PR #171/item 95 (stool observation edit backdrop x2) and PR #58
(health edit-cancel via close button): here a weight record
(7.35 kg, original note) is edited via form[data-form=healthEdit]
(in sheetHasUnsavedChanges whitelist), its note changed, then the
backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr172')
    RESULTS = []
    CLOCK = '2026-12-23T14:50:00+08:00'
    ORIG_NOTE = 'QA原始備註健康編輯點外取消'
    NEW_NOTE = 'QA不應儲存的健康備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA健康編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('weight')
        form.locator('[name=weight_kg]').fill('7.35')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'weight' and float(rec.get('weight_kg')) == 7.35, orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '7.35' in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editHealth]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=healthEdit]')
            assert form.count() == 1, 'health edit form expected'
            assert float(form.locator('[name=weight_kg]').input_value()) == 7.35
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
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
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=healthEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'health-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=healthEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=healthEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen = health_screen(page)
        assert '7.35' in screen and NEW_NOTE not in screen, screen[:1000]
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
        assert '7.35' in screen and NEW_NOTE not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} weight 7.35kg edit note change outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr188():
    """PR #188 health-delete-outside-retry-cancel (head 4f663179). QA: health record delete outside/backdrop retry cancel.
Distinct from item 66/PR #142 (heartbeat, tap modal title twice),
PR #114 health delete confirm-cancel, PR #128 health delete Esc x2:
here a visit health record (kind=visit, note
'QA原始備註就醫刪除點外二次取消') armed two-tap delete confirm
(data-action=recordDelete data-table=health_records) receives TWO
backdrop/outside clicks in a row per round; the edit sheet is then
closed/reopened and the double outside click is repeated (retry
round). Each outside click's effect (sheet open? still armed?) is
recorded honestly; the record must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr188')
    RESULTS = []
    NOTE = 'QA原始備註就醫刪除點外二次取消'




    def assert_retained(page, orig, store_before, where):
        assert page.evaluate("(meta.state.health_records||[]).length") == 1, where
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig, where
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

    def open_edit_and_arm(page, width, screenshot=False):
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=health_records]')
        assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
        assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'health-delete-outside-retry-cancel-{width}.png'))
        return btn


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:14:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA健康刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('visit')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'visit' and NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert NOTE in health_screen(page)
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
                # Click well above the bottom sheet, on the backdrop itself.
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(250)
                outcomes.append(sheet_state(page))
                assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
            rounds.append(outcomes)
            close_sheet(page)
            assert NOTE in health_screen(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:14:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert NOTE in health_screen(page)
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
        RESULTS.append(f'PASS width={width} visit health delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

def pr202():
    """PR #202 health-edit-outside-retry-cancel (head 1cc034a1). QA: health checkup record edit - outside/backdrop click cancel x2, close, reopen, retry x2 (item 126).

Distinct from item 96 / PR #172 (weight record edit outside-cancel)
and item 112 (health visit delete outside-retry): here a checkup
record (kind=test, original note) is edited via
form[data-form=healthEdit], its note changed, then the backdrop
outside the sheet is clicked twice in a row, recording honestly
whether each outside click closes the sheet or shows the
unsaved-changes discard warning. The sheet is then closed without
saving, the edit reopened, the note changed again, and the backdrop
clicked twice again (retry round). Changed notes must never be saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr202')
    RESULTS = []
    CLOCK = '2026-12-23T17:37:00+08:00'
    ORIG_NOTE = 'QA原始備註健康編輯點外二次取消'
    NEW_NOTE = 'QA不應儲存的健康編輯點外二次修改'
    RETRY_NOTE = 'QA不應儲存的健康編輯點外二次重試修改'



    def close_without_saving(page):
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
        elif page.locator('form[data-form=healthEdit]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'edit sheet should be closed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA健康編輯點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addHealth]').first.click()
        form = page.locator('form[data-form=health]')
        form.locator('[name=kind]').select_option('test')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button:not([type=button])').last.click()
        page.wait_for_function('(meta.state.health_records||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'test', orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        all_outcomes = []
        for attempt, new_note in ((1, NEW_NOTE), (2, RETRY_NOTE)):
            # round 2 is the retry: edit reopened after round 1 sheet was closed
            page.locator('[data-action=editHealth]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=healthEdit]')
            assert form.count() == 1, 'health edit form expected'
            assert form.locator('[name=kind]').input_value() == 'test'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(new_note)
            assert form.locator('[name=note]').input_value() == new_note
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                # click well above the bottom sheet, on the backdrop itself
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=healthEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 2 and page.locator('form[data-form=healthEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'health-edit-outside-retry-cancel-{width}.png'))
            # close the sheet without saving (explicit close before retry round)
            close_without_saving(page)
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'

        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen and RETRY_NOTE not in screen, screen[:1000]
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
        assert ORIG_NOTE in screen and NEW_NOTE not in screen and RETRY_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for round_ in all_outcomes for o in round_]
        if all(not closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning in either round incl. retry after close/reopen (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
        elif all(not closed and warning == 1 for closed, warning in flat):
            finding = '; backdrop click shows discard warning without closing/saving'
        elif all(closed for closed, warning in flat):
            finding = '; backdrop click closes dirty edit sheet without saving'
        else:
            finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
        RESULTS.append(f'PASS width={width} checkup kind=test edit note change outside/backdrop click x2, close sheet, reopen edit, note change again, outside/backdrop click x2 (retry) outcomes(closed,warning)={all_outcomes}, note changes not saved, record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(113, 'health-delete-confirm-cancel', pr113), (128, 'health-delete-esc-cancel', pr128), (142, 'health-delete-outside-cancel', pr142), (156, 'health-edit-esc-cancel', pr156), (172, 'health-edit-outside-cancel', pr172), (188, 'health-delete-outside-retry-cancel', pr188), (202, 'health-edit-outside-retry-cancel', pr202)]
