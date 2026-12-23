"""QA cancel scenarios: water (#109, #126, #140, #154, #169, #185, #200). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr109():
    """PR #109 water-delete-cancel (head 165a6831). QA: water (drinking) observation delete-cancel keeps the record.

Water records are health_observations with kind='water'. Their deletion
entry is the observation withdraw flow: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消'); there is
no recordDelete arm for observations. Cancelling that confirmation must
keep the water record (status=more, 260 mL), keep localStorage
byte-identical, and the record must still exist after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr109')
    RESULTS = []
    CLOCK = '2026-12-23T09:39:00+08:00'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA飲水刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create water observation via UI form: status=more, amount=260 mL
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=more]').check()
        form.locator('[name=amount]').fill('260')
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['amount'] == 260 and rec['status'] == 'more' and rec['kind'] == 'water', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        # open edit, tap delete (withdraw) -> confirmation modal (force-assert)
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.locator('[name=amount]').input_value() == '260'
        assert form.locator('input[name=status][value=more]').is_checked()
        del_btn = page.locator('[data-action=observationDelete]')
        assert del_btn.count() == 1, 'observationDelete button expected in edit sheet'
        assert '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
        del_btn.click()
        page.wait_for_timeout(300)
        confirm = page.locator('form[data-form=observationDelete]')
        assert confirm.count() == 1, 'delete/withdraw confirmation form should appear'
        modal_text = page.locator('.modal').inner_text()
        assert '確認撤回觀察' in modal_text, modal_text[:500]
        assert '喝水' in modal_text and '260' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        cancel = confirm.locator('[data-action=close]')
        assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'water-delete-cancel-{width}.png'))
        # cancel the delete confirmation
        cancel.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0, 'confirm form should close after cancel'
        for _ in range(3):
            if page.locator('.modal [data-action=close]').count():
                page.locator('.modal [data-action=close]').first.click()
                page.wait_for_timeout(200)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(200)
            else:
                break
        after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert after == orig, f'record changed/deleted after delete-cancel: {after} vs {orig}'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} water more 260mL delete-confirm cancelled; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr126():
    """PR #126 water-delete-confirm-cancel (head 674cf1e4). QA: water delete confirmation - Esc / backdrop paths (item 50).

Water records are health_observations with kind='water'. Their deletion
entry is the observation withdraw flow: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消'); there is
no recordDelete arm for observations. Distinct from PR #109 cancel-button path: Esc cancels; backdrop click is a baseline no-op FINDING (confirmation stays, record kept, Esc then closes). Cancelling that confirmation must
keep the water record (status=more, 260 mL), keep localStorage
byte-identical, and the record must still exist after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr126')
    RESULTS = []
    CLOCK = '2026-12-23T11:06:00+08:00'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA飲水刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create water observation via UI form: status=more, amount=260 mL
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=more]').check()
        form.locator('[name=amount]').fill('260')
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['amount'] == 260 and rec['status'] == 'more' and rec['kind'] == 'water', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        # open edit, tap delete (withdraw) -> confirmation modal (force-assert)
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.locator('[name=amount]').input_value() == '260'
        assert form.locator('input[name=status][value=more]').is_checked()
        del_btn = page.locator('[data-action=observationDelete]')
        assert del_btn.count() == 1, 'observationDelete button expected in edit sheet'
        assert '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
        del_btn.click()
        page.wait_for_timeout(300)
        confirm = page.locator('form[data-form=observationDelete]')
        assert confirm.count() == 1, 'delete/withdraw confirmation form should appear'
        modal_text = page.locator('.modal').inner_text()
        assert '確認撤回觀察' in modal_text, modal_text[:500]
        assert '喝水' in modal_text and '260' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        cancel = confirm.locator('[data-action=close]')
        assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'water-delete-confirm-cancel-{width}.png'))
        # Path 1: backdrop click (outside modal) - baseline FINDING no-op
        box = page.locator('.modal').bounding_box()
        assert box, 'modal bounding box'
        page.mouse.click(width // 2, max(5, int(box['y']) - 40))
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 1, 'backdrop unexpectedly dismissed (baseline finding changed)'
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
        # Path 2: Esc cancels confirmation
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0, 'confirm form should close after Esc'
        for _ in range(3):
            if page.locator('.modal [data-action=close]').count():
                page.locator('.modal [data-action=close]').first.click()
                page.wait_for_timeout(200)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(200)
            else:
                break
        after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert after == orig, f'record changed/deleted after delete-cancel: {after} vs {orig}'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert '260 mL' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} water more 260mL Esc cancels delete-confirm, backdrop does NOT dismiss (finding); record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr140():
    """PR #140 water-delete-esc-cancel (head 74b8ec54). QA: water delete confirmation - Esc twice (item 64).

Water records are health_observations with kind='water'. Their deletion
entry is the observation withdraw flow: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消'); there is
no recordDelete arm for observations. Distinct from PR #109 cancel-button path: Esc cancels; backdrop click is a baseline no-op FINDING (confirmation stays, record kept, Esc then closes). Cancelling that confirmation must
keep the water record (status=more, 500 mL), keep localStorage
byte-identical, and the record must still exist after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr140')
    RESULTS = []
    CLOCK = '2026-12-23T12:09:00+08:00'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA飲水Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create water observation via UI form: status=more, amount=500 mL
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=more]').check()
        form.locator('[name=amount]').fill('500')
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['amount'] == 500 and rec['status'] == 'more' and rec['kind'] == 'water', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '500 mL' in screen, screen[:1000]
        # open edit, tap delete (withdraw) -> confirmation modal (force-assert)
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.locator('[name=amount]').input_value() == '500'
        assert form.locator('input[name=status][value=more]').is_checked()
        del_btn = page.locator('[data-action=observationDelete]')
        assert del_btn.count() == 1, 'observationDelete button expected in edit sheet'
        assert '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
        del_btn.click()
        page.wait_for_timeout(300)
        confirm = page.locator('form[data-form=observationDelete]')
        assert confirm.count() == 1, 'delete/withdraw confirmation form should appear'
        modal_text = page.locator('.modal').inner_text()
        assert '確認撤回觀察' in modal_text, modal_text[:500]
        assert '喝水' in modal_text and '500' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        cancel = confirm.locator('[data-action=close]')
        assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'water-delete-esc-cancel-{width}.png'))
        # Esc cancels twice: first Esc, reopen withdraw confirm, Esc again
        for attempt in (1,2):
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observationDelete]').count() == 0, f'confirm should close after Esc #{attempt}'
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            if attempt==1:
                # edit sheet may still be open; reopen withdraw confirm
                if page.locator('[data-action=observationDelete]').count()==0:
                    page.locator('[data-action=editObservation]').first.click(); page.wait_for_timeout(200)
                page.locator('[data-action=observationDelete]').click(); page.wait_for_timeout(300)
                assert page.locator('form[data-form=observationDelete]').count()==1
                assert '500' in page.locator('.modal').inner_text()
        for _ in range(3):
            if page.locator('.modal [data-action=close]').count():
                page.locator('.modal [data-action=close]').first.click()
                page.wait_for_timeout(200)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(200)
            else:
                break
        after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert after == orig, f'record changed/deleted after delete-cancel: {after} vs {orig}'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        screen = health_screen(page)
        assert '500 mL' in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert '500 mL' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} water more 500mL Esc cancels delete-confirm twice; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr154():
    """PR #154 water-delete-outside-cancel (head 79e13b11). QA: water delete confirmation - backdrop/outside click twice (item 78).

Water records are health_observations with kind='water'. Their deletion
entry is the observation withdraw flow: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消'); there is
no recordDelete arm for observations. Distinct from PR #109 cancel-button, PR #126 260mL Esc+single backdrop and PR #140 500mL Esc x2: backdrop/outside click twice, dismissal recorded as-is. Cancelling must keep the water record (status=more, 180 mL), keep localStorage
byte-identical, and the record must still exist after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr154')
    RESULTS = []
    CLOCK = '2026-12-23T13:13:00+08:00'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA飲水點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create water observation via UI form: status=more, amount=180 mL
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=more]').check()
        form.locator('[name=amount]').fill('180')
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['amount'] == 180 and rec['status'] == 'more' and rec['kind'] == 'water', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert '180 mL' in screen, screen[:1000]
        # open edit, tap delete (withdraw) -> confirmation modal (force-assert)
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.locator('[name=amount]').input_value() == '180'
        assert form.locator('input[name=status][value=more]').is_checked()
        del_btn = page.locator('[data-action=observationDelete]')
        assert del_btn.count() == 1, 'observationDelete button expected in edit sheet'
        assert '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
        del_btn.click()
        page.wait_for_timeout(300)
        confirm = page.locator('form[data-form=observationDelete]')
        assert confirm.count() == 1, 'delete/withdraw confirmation form should appear'
        modal_text = page.locator('.modal').inner_text()
        assert '確認撤回觀察' in modal_text, modal_text[:500]
        assert '喝水' in modal_text and '180' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        cancel = confirm.locator('[data-action=close]')
        assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'water-delete-outside-cancel-{width}.png'))
        # Backdrop/outside click twice, recorded as-is; reopen if dismissed
        dismissed=[]
        for attempt in (1,2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            gone = page.locator('form[data-form=observationDelete]').count() == 0
            dismissed.append(gone)
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            if gone and attempt==1:
                if page.locator('[data-action=observationDelete]').count()==0:
                    page.locator('[data-action=editObservation]').first.click(); page.wait_for_timeout(200)
                page.locator('[data-action=observationDelete]').click(); page.wait_for_timeout(300)
                assert page.locator('form[data-form=observationDelete]').count()==1
        if page.locator('form[data-form=observationDelete]').count():
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
            assert page.locator('form[data-form=observationDelete]').count() == 0
        for _ in range(3):
            if page.locator('.modal [data-action=close]').count():
                page.locator('.modal [data-action=close]').first.click()
                page.wait_for_timeout(200)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(200)
            else:
                break
        after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert after == orig, f'record changed/deleted after delete-cancel: {after} vs {orig}'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        screen = health_screen(page)
        assert '180 mL' in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert '180 mL' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} water more 180mL backdrop/outside click x2 on delete-confirm dismissed={dismissed}, record kept, storage byte-identical, present after reload' + ('; FINDING backdrop/outside click does NOT dismiss confirmation (record kept, Esc then closes)' if not any(dismissed) else ''))
        print(RESULTS[-1])
    return run

def pr169():
    """PR #169 water-edit-esc-cancel (head 2a50e897). QA: water (drinking) observation edit - Esc cancel twice, note change not saved (item 93).

Water records are health_observations with kind='water'; their edit sheet
is form[data-form=observation], which is in the sheetHasUnsavedChanges
whitelist: editing the note then pressing Escape routes through
requestModalClose and shows the unsaved-changes warning instead of saving
or silently closing. Distinct from water delete/withdraw variants
(PR #109/#126/#140/#154: 260/500/180 mL withdraw confirmation) and
PR #52 water-record cancel / PR #155 appetite edit-Esc: here a water
record (kind=water, status=less, 340 mL, original note) is edited, its
note changed, and cancelled with Escape twice (edit -> change note ->
Esc -> warning -> Esc again, warning kept -> discardDraft; then reopen
and repeat). The changed note must never be saved: record and
localStorage byte-identical, present unchanged after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr169')
    RESULTS = []
    CLOCK = '2026-12-23T14:33:00+08:00'
    ORIG_NOTE = 'QA原始備註飲水編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的飲水備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA飲水編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create water observation via UI: status=less, 340 mL, original note
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=less]').check()
        form.locator('[name=amount]').fill('340')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['kind'] == 'water' and rec['status'] == 'less' and rec['amount'] == 340, orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        for attempt in (1, 2):
            # open edit, change the note only
            page.locator('[data-action=editObservation]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=observation]')
            assert form.count() == 1, 'observation edit form expected'
            assert form.locator('input[name=status][value=less]').is_checked()
            assert form.locator('[name=amount]').input_value() == '340'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            # Esc while note textarea focused: recorded as-is (no warning, no save)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert focused_esc_warning == 0, f'focused-Esc warning count changed: {focused_esc_warning}'
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'water-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            # discard the draft -> sheet closes, change never saved
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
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
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} water less 340mL edit note change Esc-cancel x2 (blur+Esc warning + Esc again kept, discardDraft), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while note textarea focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr185():
    """PR #185 water-edit-outside-cancel (head d00dde0c). QA: water (drinking) observation edit - outside/backdrop click cancel x2 (item 109).

Water records are health_observations with kind='water'; edit sheet is
form[data-form=observation] (in sheetHasUnsavedChanges whitelist).
Distinct from PR #169/item 93 (water edit Esc-cancel, note change),
PR #171-#184 (observation/health/diary/fund/medication/routine/custom
tracker/vaccine/deworm/food/grooming/emergency/walk/pet-profile edit
backdrop x2), PR #52 (water-record cancel) and PR #154 (water delete
outside-cancel): here a water record (kind=water, status=less, 340 mL,
original note) is edited, its amount changed to 777, then the backdrop
outside the sheet is clicked twice in a row, recording honestly whether
each outside click closes the sheet or shows the unsaved-changes
discard warning. Changed amount must never be saved; round repeated a
second time. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr185')
    RESULTS = []
    CLOCK = '2026-12-23T15:56:00+08:00'
    ORIG_NOTE = 'QA原始備註飲水編輯點外取消'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA飲水編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=less]').check()
        form.locator('[name=amount]').fill('340')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['kind'] == 'water' and rec['status'] == 'less' and rec['amount'] == 340, orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editObservation]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=observation]')
            assert form.count() == 1
            assert form.locator('[name=amount]').input_value() == '340'
            form.locator('[name=amount]').fill('777')
            assert form.locator('[name=amount]').input_value() == '777'
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=observation]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig, 'amount change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=observation]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'water-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=observation]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert reloaded == orig, f'record changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} water less 340mL edit amount->777 outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, amount change not saved, original record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr200():
    """PR #200 water-delete-outside-retry-cancel (head cac0e318). QA item 124: water record withdraw (delete) confirmation -
outside/backdrop click retry (close, reopen, outside again).

Distinct from item 78/PR #154 (water 180 mL, backdrop x2 in a single
open), PR #109 (cancel button), PR #126 (260 mL, Esc + single
backdrop) and PR #140 (500 mL, Esc x2): this item uses a water
observation (kind=water, status=less, 240 mL, fake data, guest).
Per round it clicks outside the withdraw confirmation modal
(form[data-form=observationDelete]) on the backdrop TWICE in a row,
recording honestly whether each outside click dismisses the
confirmation, then Esc-closes if still open, REOPENS the
confirmation and repeats the double outside click (retry round).
Record must be retained either way. localStorage byte-identical,
unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr200')
    RESULTS = []
    CLOCK = '2026-12-23T17:26:00+08:00'




    def open_confirm(page):
        screen = health_screen(page)
        assert '240 mL' in screen, screen[:1000]
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.locator('[name=amount]').input_value() == '240'
        assert form.locator('input[name=status][value=less]').is_checked()
        del_btn = page.locator('[data-action=observationDelete]')
        assert del_btn.count() == 1 and '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
        del_btn.click()
        page.wait_for_timeout(300)
        confirm = page.locator('form[data-form=observationDelete]')
        assert confirm.count() == 1, 'withdraw confirmation form should appear'
        modal_text = page.locator('.modal').inner_text()
        assert '確認撤回觀察' in modal_text, modal_text[:500]
        assert '喝水' in modal_text and '240' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        cancel = confirm.locator('[data-action=close]')
        assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
        return confirm

    def assert_retained(page, orig, store_before, label):
        after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
        assert not page.evaluate("meta.state.health_observations.find(r=>r.kind==='water').deleted_at"), label
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA飲水刪除點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("observationForm('water')")
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('input[name=status][value=less]').check()
        form.locator('[name=amount]').fill('240')
        if form.locator('[name=note]').count() and form.locator('[name=note]').is_visible():
            form.locator('[name=note]').fill('QA原始備註飲水刪除點外二次取消')
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
        rec = json.loads(orig)
        assert rec['amount'] == 240 and rec['status'] == 'less' and rec['kind'] == 'water', orig
        assert not rec.get('deleted_at'), rec
        store_before = page.evaluate("JSON.stringify(__store)")

        rounds = []
        for rnd in (1, 2):
            open_confirm(page)
            if rnd == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'water-delete-outside-retry-cancel-{width}.png'))
            dismissed = []
            for click in (1, 2):
                if page.locator('form[data-form=observationDelete]').count() == 0:
                    dismissed.append('already-closed')
                    continue
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                # Click well above the bottom sheet, on the backdrop itself.
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                gone = page.locator('form[data-form=observationDelete]').count() == 0
                dismissed.append(gone)
                assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
            rounds.append(dismissed)
            if page.locator('form[data-form=observationDelete]').count():
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=observationDelete]').count() == 0, f'Esc after round{rnd} outside x2 should close'
            close_modals(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
        screen = health_screen(page)
        assert '240 mL' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [d for r in rounds for d in r]
        finding = '' if all(d is True or d == 'already-closed' for d in flat) else '; FINDING backdrop/outside click does NOT dismiss confirmation (record kept, Esc then closes, reopened for retry round)'
        RESULTS.append(f'PASS width={width} water less 240mL withdraw-confirm outside/backdrop x2 per round, reopened retry round, dismissed per round={rounds}, record kept (deleted_at null), storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(109, 'water-delete-cancel', pr109), (126, 'water-delete-confirm-cancel', pr126), (140, 'water-delete-esc-cancel', pr140), (154, 'water-delete-outside-cancel', pr154), (169, 'water-edit-esc-cancel', pr169), (185, 'water-edit-outside-cancel', pr185), (200, 'water-delete-outside-retry-cancel', pr200)]
