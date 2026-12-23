"""QA cancel scenarios: deworm (#99, #118, #132, #146, #163, #179, #192). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr99():
    """PR #99 deworm-delete-cancel (head dc6fe9dd). QA: deworm routine (kind=deworm) delete-cancel keeps the record.
Deworm shares the routine-care form (form[data-form=routine]); delete is a
two-tap arm inside the edit sheet (data-action=routineDelete, wide button
'刪除這個例行照護'), not a confirm dialog: first tap arms it
('再按一次確認刪除「<title>」', data-confirm=1, .pd-armed); cancelling
(Esc here; tap-elsewhere / 5 s auto-cancel also exist) must disarm, keep
the deworm record (drug title + next date) and localStorage
byte-identical, and the record must still exist after reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr99')
    RESULTS = []
    ORIG_DRUG, ORIG_DATE = 'QA原始驅蟲藥', '2027-03-22'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T08:55:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # create deworm routine via UI (drug name in title, next date)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(ORIG_DRUG)
        form.locator('[name=next_due_on]').fill(ORIG_DATE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        entry = page.locator('section.care-routines').inner_text()
        assert ORIG_DRUG in entry, entry[:1000]
        # open edit sheet, tap delete once -> armed confirm state (force-assert)
        page.locator('[data-action=editRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == ORIG_DRUG
        assert form.locator('[name=next_due_on]').input_value() == ORIG_DATE
        btn = page.locator('[data-action=routineDelete]')
        assert btn.count() == 1, 'routineDelete button expected in routine edit sheet'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # cancel the armed delete with Esc -> disarmed, original label restored
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # record + storage untouched by arm/cancel
        assert page.evaluate("(meta.state.care_routines||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        # close edit sheet without changes; record still listed
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0, 'modal should be closed'
        health(page)
        entry = page.locator('section.care-routines').inner_text()
        assert ORIG_DRUG in entry, entry[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.locator('section.care-routines').scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-cancel-{width}.png'))
        # reload same storage
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T08:55:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        health(page)
        entry = page.locator('section.care-routines').inner_text()
        assert ORIG_DRUG in entry, entry[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} deworm (kind=deworm) {ORIG_DRUG} {ORIG_DATE} delete armed then Esc-cancelled; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr118():
    """PR #118 deworm-delete-confirm-cancel (head 5437cffd). QA: deworm routine (kind=deworm) delete-confirm cancel paths keep record.
Distinct from qa-aries-deworm-delete-cancel (PR #99, Esc path): here the
armed two-tap confirm state (data-action=routineDelete inside routine edit
sheet, '再按一次確認刪除「<title>」', data-confirm=1, .pd-armed) is cancelled
by (1) 5 s auto-cancel timer and (2) tapping elsewhere in sheet. Both must
disarm, restore original label, keep deworm record and localStorage
byte-identical, survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr118')
    RESULTS = []
    ORIG_DRUG, ORIG_DATE = 'QA確認取消驅蟲藥', '2027-03-22'



    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:27:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(ORIG_DRUG)
        form.locator('[name=next_due_on]').fill(ORIG_DATE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        page.locator('[data-action=editRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == ORIG_DRUG
        btn = page.locator('[data-action=routineDelete]')
        assert btn.count() == 1
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click(); page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-confirm-cancel-{width}.png'))
        # (1) 5s auto-cancel
        page.clock.run_for(5100); page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        # (2) re-arm, tap elsewhere (modal title)
        btn.click(); page.wait_for_timeout(200)
        assert_armed(btn)
        page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("(meta.state.care_routines||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:27:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} deworm {ORIG_DRUG} {ORIG_DATE} delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr132():
    """PR #132 deworm-delete-esc-cancel (head 51863eba). QA: external deworm routine (kind=deworm) delete Esc-cancel twice keeps record.
Distinct from PR #99 (single Esc, QA原始驅蟲藥): this uses external deworm
title QA體外驅蟲滴劑 and Esc-cancel twice (arm->Esc->re-arm->Esc).
Deworm shares routine-care form (form[data-form=routine]); delete is two-tap
arm inside edit sheet (data-action=routineDelete, '刪除這個例行照護'),
first tap arms ('再按一次確認刪除「<title>」', data-confirm=1, .pd-armed);
Esc must disarm both times, keep record + localStorage byte-identical,
present after reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr132')
    RESULTS = []
    ORIG_DRUG, ORIG_DATE = 'QA體外驅蟲滴劑', '2027-04-15'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:32:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA體外驅蟲Esc')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(ORIG_DRUG)
        form.locator('[name=next_due_on]').fill(ORIG_DATE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        page.locator('[data-action=editRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == ORIG_DRUG
        assert form.locator('[name=next_due_on]').input_value() == ORIG_DATE
        btn = page.locator('[data-action=routineDelete]')
        assert btn.count() == 1
        for i in (1, 2):
            assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
            btn.scroll_into_view_if_needed()
            btn.click()
            page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') == '1', f'arm {i} failed'
            assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' in (btn.get_attribute('class') or '')
            if i == 2:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(200)
            assert btn.get_attribute('data-confirm') is None, f'Esc {i} must disarm'
            assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.care_routines||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc x2'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:32:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} external deworm (kind=deworm) {ORIG_DRUG} {ORIG_DATE} delete armed then Esc-cancelled twice; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr146():
    """PR #146 deworm-delete-outside-cancel (head 64d44906). QA item70: internal deworm routine (kind=deworm) delete tap-outside cancel x2.
Distinct from PR #99 (single Esc), PR #118 (5s auto-cancel + one tap-elsewhere)
and PR #132 (external deworm, Esc x2): here an internal deworm routine's armed
two-tap confirm state (data-action=routineDelete inside routine edit sheet,
'再按一次確認刪除「<title>」', data-confirm=1, .pd-armed) is cancelled by
tapping elsewhere (modal title) twice: arm->outside->re-arm->outside. Both
must disarm, restore original label, keep record and localStorage
byte-identical, survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr146')
    RESULTS = []
    ORIG_DRUG, ORIG_DATE = 'QA體內驅蟲點外取消不刪除', '2027-04-15'



    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:35:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA體內驅蟲點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(ORIG_DRUG)
        form.locator('[name=next_due_on]').fill(ORIG_DATE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        page.locator('[data-action=editRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == ORIG_DRUG
        btn = page.locator('[data-action=routineDelete]')
        assert btn.count() == 1
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        for i in (1, 2):
            btn.click(); page.wait_for_timeout(200)
            assert_armed(btn)
            if i == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
            assert_disarmed(btn)
            assert page.evaluate("JSON.stringify(__store)") == store_before
        assert page.evaluate("(meta.state.care_routines||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before); page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:35:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        health(page)
        assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} internal deworm {ORIG_DRUG} {ORIG_DATE} delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr163():
    """PR #163 deworm-edit-esc-cancel (head 5b86ee07). QA: deworming routine edit - Esc cancel twice, title change not saved (item 87).

Deworm edit uses form[data-form=routine], which is in the
sheetHasUnsavedChanges whitelist: changing the title then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING (recorded
as-is, same as items 79-86): Esc while the title field is focused
shows no warning (focused-Esc warning count recorded, form stays,
nothing saved); blur+Esc is required.
Distinct from PR #68 deworm edit-cancel via close button and
PR #132 deworm delete Esc-cancel x2: here a deworming
routine (kind=deworm) QA驅蟲例行編輯Esc取消 is edited to
QA不應儲存的驅蟲標題修改 and cancelled with Escape twice (edit ->
change title -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). The changed title must never
be saved: localStorage byte-identical, present unchanged after a
same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr163')
    RESULTS = []
    CLOCK = '2026-12-23T14:03:00+08:00'
    TITLE = 'QA驅蟲例行編輯Esc取消'
    NEW_TITLE = 'QA不應儲存的驅蟲標題修改'
    DUE = "2027-01-15"



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(TITLE)
        form.locator('[name=next_due_on]').fill(DUE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == TITLE and rec['next_due_on'] == DUE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        assert TITLE in page.locator('section.care-routines').inner_text()

        for attempt in (1, 2):
            page.locator('[data-action=editRoutine]:visible').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=routine]')
            assert form.count() == 1, 'deworm edit form expected'
            assert form.locator('[name=kind]').input_value() == 'deworm'
            assert form.locator('[name=title]').input_value() == TITLE
            form.locator('[name=title]').fill(NEW_TITLE)
            assert form.locator('[name=title]').input_value() == NEW_TITLE
            # Esc while title field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=routine]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=routine]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'deworm-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=routine]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=routine]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'
            health(page)

        assert TITLE in page.locator('section.care-routines').inner_text()
        assert NEW_TITLE not in page.locator('section.care-routines').inner_text()
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        health(page)
        assert TITLE in page.locator('section.care-routines').inner_text()
        assert NEW_TITLE not in page.locator('section.care-routines').inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} deworming routine {TITLE} title edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), title change not saved, original title kept, storage byte-identical, unchanged after reload; FINDING Esc while title field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr179():
    """PR #179 deworm-edit-outside-cancel (head 0c357e40). QA: deworming routine edit - outside/backdrop click cancel x2 (item 103).

Distinct from PR #163/item 87 (deworm routine edit Esc-cancel),
PR #171-#178 (observation/health/diary/fund/medication/routine/
custom-tracker/vaccine edit backdrop x2), PR #68 (deworm edit-cancel
via close button) and PR #146 (deworm delete outside-cancel): here a
deworming routine (kind=deworm) is edited via form[data-form=routine] (in
sheetHasUnsavedChanges whitelist), its title changed, then the
backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed title must never be saved;
round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr179')
    RESULTS = []
    CLOCK = '2026-12-23T15:25:00+08:00'
    TITLE = 'QA驅蟲例行編輯點外取消'
    NEW_TITLE = 'QA不應儲存的驅蟲點外標題修改'
    DUE = '2027-01-20'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(TITLE)
        form.locator('[name=next_due_on]').fill(DUE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec['title'] == TITLE and rec['next_due_on'] == DUE and rec['kind'] == 'deworm', orig
        store_before = page.evaluate("JSON.stringify(__store)")
        health(page)
        assert TITLE in page.locator('section.care-routines').inner_text()

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editRoutine]:visible').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=routine]')
            assert form.count() == 1, 'deworm edit form expected'
            assert form.locator('[name=kind]').input_value() == 'deworm'
            assert form.locator('[name=title]').input_value() == TITLE
            form.locator('[name=title]').fill(NEW_TITLE)
            assert form.locator('[name=title]').input_value() == NEW_TITLE
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=routine]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig, 'title change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=routine]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'deworm-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=routine]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=routine]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
            health(page)

        assert TITLE in page.locator('section.care-routines').inner_text()
        assert NEW_TITLE not in page.locator('section.care-routines').inner_text()
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        health(page)
        assert TITLE in page.locator('section.care-routines').inner_text()
        assert NEW_TITLE not in page.locator('section.care-routines').inner_text()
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
        RESULTS.append(f'PASS width={width} deworming routine {TITLE} title edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, title change not saved, original title kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr192():
    """PR #192 deworm-delete-outside-retry-cancel (head f70aba84). QA item 116: deworm delete outside/backdrop retry cancel.
Distinct from deworm delete-outside (internal deworm, tap modal title
twice with re-arm between), deworm delete confirm-cancel and Esc-cancel,
and items 111-115 delete-outside-retry (observation/health/diary/fund/
vaccine): here an internal deworm routine (care_routines kind=deworm,
title 'QA體內驅蟲刪除點外二次取消', next_due_on 2027-04-20) armed
two-tap delete confirm (data-action=routineDelete inside routine edit
sheet) receives TWO backdrop/outside clicks in a row per round; the
edit sheet is then closed/reopened and the double outside click is
repeated (retry round). Each outside click's effect (sheet open? still
armed?) is recorded honestly; record must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr192')
    RESULTS = []
    TITLE, DATE = 'QA體內驅蟲刪除點外二次取消', '2027-04-20'


    def health(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(300)
        return page.locator('section.care-routines').inner_text()

    def sheet_state(page):
        form = page.locator('form[data-form=routine]')
        if form.count() == 0:
            return (False, None)
        btn = page.locator('[data-action=routineDelete]')
        armed = btn.count() == 1 and btn.get_attribute('data-confirm') == '1'
        return (True, armed)

    def assert_retained(page, orig, store_before, where):
        assert page.evaluate("(meta.state.care_routines||[]).length") == 1, where
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig, where
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

    def open_edit_and_arm(page, width, screenshot=False):
        page.locator('[data-action=editRoutine]:visible').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == TITLE
        btn = page.locator('[data-action=routineDelete]')
        assert btn.count() == 1, 'routineDelete button expected in routine edit sheet'
        assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text() and TITLE in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-outside-retry-cancel-{width}.png'))
        return btn

    def close_sheet(page):
        if page.locator('form[data-form=routine]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:35:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA體內驅蟲刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health(page)
        page.locator('[data-action=addRoutine]:visible').first.click()
        form = page.locator('form[data-form=routine]'); form.wait_for()
        page.locator('[data-action=routinePreset][data-id=deworm]').click()
        page.wait_for_timeout(200)
        assert form.locator('[name=kind]').input_value() == 'deworm'
        form.locator('[name=title]').fill(TITLE)
        form.locator('[name=next_due_on]').fill(DATE)
        form.locator('button[type=submit]:not([data-with-calendar])').first.click()
        page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
        rec = json.loads(orig)
        assert rec.get('kind') == 'deworm' and rec.get('title') == TITLE and rec.get('next_due_on') == DATE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert TITLE in health(page)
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
            assert TITLE in health(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:35:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert TITLE in health(page)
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
        RESULTS.append(f'PASS width={width} internal deworm {TITLE} {DATE} delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(99, 'deworm-delete-cancel', pr99), (118, 'deworm-delete-confirm-cancel', pr118), (132, 'deworm-delete-esc-cancel', pr132), (146, 'deworm-delete-outside-cancel', pr146), (163, 'deworm-edit-esc-cancel', pr163), (179, 'deworm-edit-outside-cancel', pr179), (192, 'deworm-delete-outside-retry-cancel', pr192)]
