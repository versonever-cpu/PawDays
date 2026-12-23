"""QA cancel scenarios: medication (#107, #159, #175, #205). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr107():
    """PR #107 medication-delete-cancel (head 3d32c953). QA: medication course delete-cancel.

Finding on baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e:
there is NO delete entry for a medication course. The health list row only
offers editMedication; the medicationEdit modal (medForm) has no delete
button/action (RECORD_DELETE_TABLES covers only health_records,
fund_transactions, walk_sessions). The closest removal path is
active=no "療程已結束（保留紀錄）" (end course, keep record).

This test force-asserts that absence, then exercises the closest
cancel path: mark the course ended in the edit modal, close, discard the
unsaved change, and assert the course stays active and unchanged on
screen, in storage (byte-identical), and after a same-storage reload.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr107')
    RESULTS = []
    CLOCK = '2026-12-23T09:31:00+08:00'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA用藥')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addMedication]').first.click()
        form = page.locator('form[data-form=medication]')
        form.locator('[name=name]').fill('QA療程藥')
        form.locator('button[value=save]').click()
        page.wait_for_function('(meta.state.medications||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
        rec = json.loads(orig)
        assert rec.get('active') in (True, 'yes', 1), orig
        assert 'QA療程藥' in orig, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert 'QA療程藥' in screen, screen[:800]
        # No delete entry on the list row.
        assert page.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete on health screen'
        # Open edit: force-assert no delete UI anywhere in the modal.
        page.locator('[data-action=editMedication]').first.click()
        form = page.locator('form[data-form=medicationEdit]')
        assert form.count() == 1
        assert form.locator('[name=name]').input_value() == 'QA療程藥'
        assert form.locator('[name=active]').input_value() == 'yes'
        modal = page.locator('.modal')
        assert modal.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete in medicationEdit modal'
        assert modal.locator('[data-action*="elete"]').count() == 0, 'unexpected delete action in medicationEdit modal'
        modal_text = modal.inner_text()
        assert '刪除' not in modal_text, modal_text[-800:]
        assert '療程已結束（保留紀錄）' in modal_text, modal_text[-800:]
        # Closest removal path: mark ended, then cancel via close + discard.
        form.locator('[name=active]').select_option('no')
        page.evaluate("document.querySelector('.modal').scrollTop=document.querySelector('.modal').scrollHeight")
        page.wait_for_timeout(200)
        page.screenshot(path=str(HERE / 'evidence' / f'medication-delete-cancel-{width}.png'))
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(200)
        assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
        assert '未儲存' in page.locator('.modal').inner_text()
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 0, 'modal should be closed'
        after = page.evaluate("JSON.stringify(meta.state.medications[0])")
        assert after == orig, f'course changed after cancel: {after} vs {orig}'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
        screen = health_screen(page)
        assert 'QA療程藥' in screen and '療程已結束' not in screen, screen[:800]
        # Reload same storage (simulation, not a full restart).
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
        assert reloaded == orig, f'course changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert 'QA療程藥' in screen and '療程已結束' not in screen, screen[:800]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} no medication delete entry (list+medicationEdit modal, no 刪除/recordDelete); mark-ended then discard-cancel: course QA療程藥 stays active, storage byte-identical, reload unchanged')
        print(RESULTS[-1])
    return run

def pr159():
    """PR #159 medication-edit-esc-cancel (head aa4f1dbd). QA: medication course edit - Esc cancel twice, instructions change not saved (item 83).

Medication edit uses form[data-form=medicationEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the instructions (獸醫指示,
the note field) then pressing Escape routes through requestModalClose
and shows the unsaved-changes warning ('還有未儲存的修改' / keepDraft
'繼續編輯' / discardDraft '放棄修改') instead of saving or silently
closing. FINDING (recorded as-is, same as items 79-82): Esc while the
instructions field is focused shows no warning (focused-Esc warning
count recorded, form stays, nothing saved); blur+Esc is required.
Distinct from PR #57 medication edit-cancel via close button (rename +
mark ended) and PR #107 medication delete-cancel (no delete entry):
here an active course QA療程藥Esc取消 with original instructions
QA原始備註用藥編輯Esc取消 is edited to QA不應儲存的用藥備註修改 and
cancelled with Escape twice (edit -> change instructions -> Esc ->
warning -> Esc again, warning kept -> discardDraft; then reopen and
repeat). The changed instructions must never be saved: course stays
active, localStorage byte-identical, present unchanged after a
same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr159')
    RESULTS = []
    CLOCK = '2026-12-23T13:41:00+08:00'
    NOTE = 'QA原始備註用藥編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的用藥備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA用藥編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addMedication]').first.click()
        form = page.locator('form[data-form=medication]')
        form.locator('[name=name]').fill('QA療程藥Esc取消')
        form.locator('[name=instructions]').fill(NOTE)
        form.locator('button[value=save]').click()
        page.wait_for_function('(meta.state.medications||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
        rec = json.loads(orig)
        assert rec.get('active') in (True, 'yes', 1), orig
        assert 'QA療程藥Esc取消' in orig and NOTE in orig, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert 'QA療程藥Esc取消' in screen, screen[:1000]

        for attempt in (1, 2):
            page.locator('[data-action=editMedication]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=medicationEdit]')
            assert form.count() == 1, 'medication edit form expected'
            assert form.locator('[name=name]').input_value() == 'QA療程藥Esc取消'
            assert form.locator('[name=instructions]').input_value() == NOTE, form.locator('[name=instructions]').input_value()
            assert form.locator('[name=active]').input_value() == 'yes'
            form.locator('[name=instructions]').fill(NEW_NOTE)
            assert form.locator('[name=instructions]').input_value() == NEW_NOTE
            # Esc while instructions field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen = health_screen(page)
        assert 'QA療程藥Esc取消' in screen and NEW_NOTE not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
        assert reloaded == orig, f'course missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert 'QA療程藥Esc取消' in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} active course QA療程藥Esc取消 instructions edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), instructions change not saved, course active/original note kept, storage byte-identical, unchanged after reload; FINDING Esc while instructions field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr175():
    """PR #175 medication-edit-outside-cancel (head eb4b8e58). QA: medication course edit - outside/backdrop click cancel x2 (item 99).

Distinct from PR #159/item 83 (medication edit Esc-cancel), PR #171-174
items 95-98 (observation/health/diary/fund edit backdrop x2) and
PR #57 (medication edit-cancel via close button): here an active
medication course is edited via form[data-form=medicationEdit] (in
sheetHasUnsavedChanges whitelist), instructions (note) changed, then
the backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr175')
    RESULTS = []
    CLOCK = '2026-12-23T15:05:00+08:00'
    NOTE = 'QA原始備註用藥編輯點外取消'
    NEW_NOTE = 'QA不應儲存的用藥點外備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA用藥編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addMedication]').first.click()
        form = page.locator('form[data-form=medication]')
        form.locator('[name=name]').fill('QA療程藥點外取消')
        form.locator('[name=instructions]').fill(NOTE)
        form.locator('button[value=save]').click()
        page.wait_for_function('(meta.state.medications||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
        rec = json.loads(orig)
        assert rec.get('active') in (True, 'yes', 1), orig
        assert 'QA療程藥點外取消' in orig and NOTE in orig, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert 'QA療程藥點外取消' in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editMedication]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=medicationEdit]')
            assert form.count() == 1, 'medication edit form expected'
            assert form.locator('[name=name]').input_value() == 'QA療程藥點外取消'
            assert form.locator('[name=instructions]').input_value() == NOTE
            assert form.locator('[name=active]').input_value() == 'yes'
            form.locator('[name=instructions]').fill(NEW_NOTE)
            assert form.locator('[name=instructions]').input_value() == NEW_NOTE
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=medicationEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=medicationEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=medicationEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen = health_screen(page)
        assert 'QA療程藥點外取消' in screen and NEW_NOTE not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
        assert reloaded == orig, f'course missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert 'QA療程藥點外取消' in screen and NEW_NOTE not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} active course QA療程藥點外取消 instructions edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, course active/original note kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr205():
    """PR #205 medication-edit-outside-retry-cancel (head 7ec4acd4). QA: medication course edit - outside/backdrop retry cancel (item 129).

Distinct from item 99/PR #175 (medication edit outside x2) and
items 111-119 delete-outside-retry series: here edit instructions,
backdrop x2, explicitly close sheet (blur+Esc+discard if needed),
REOPEN edit, change again, backdrop x2 again (retry round),
recording honestly closed/warning each tap. Changed note never saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr205')
    RESULTS = []
    CLOCK = '2026-12-23T17:55:00+08:00'
    NOTE = 'QA原始備註用藥編輯點外二次取消'
    NEW_NOTES = {1:'QA不應儲存用藥點外二次第一輪',2:'QA不應儲存用藥點外二次重試輪'}



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA用藥編輯點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        health_screen(page)
        page.locator('[data-action=addMedication]').first.click()
        form = page.locator('form[data-form=medication]')
        form.locator('[name=name]').fill('QA療程藥點外二次取消')
        form.locator('[name=instructions]').fill(NOTE)
        form.locator('button[value=save]').click()
        page.wait_for_function('(meta.state.medications||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
        rec = json.loads(orig)
        assert rec.get('active') in (True, 'yes', 1), orig
        assert 'QA療程藥點外二次取消' in orig and NOTE in orig, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert 'QA療程藥點外二次取消' in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editMedication]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=medicationEdit]')
            assert form.count() == 1, 'medication edit form expected'
            assert form.locator('[name=name]').input_value() == 'QA療程藥點外二次取消'
            assert form.locator('[name=instructions]').input_value() == NOTE
            assert form.locator('[name=active]').input_value() == 'yes'
            form.locator('[name=instructions]').fill(NEW_NOTES[attempt])
            assert form.locator('[name=instructions]').input_value() == NEW_NOTES[attempt]
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=medicationEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=medicationEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-outside-retry-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=medicationEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=medicationEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'
            if attempt == 1:
                assert 'QA療程藥點外二次取消' in health_screen(page), 'course visible after close, before reopen retry'

        screen = health_screen(page)
        assert 'QA療程藥點外二次取消' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
        assert reloaded == orig, f'course missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert 'QA療程藥點外二次取消' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} active course QA療程藥點外二次取消 instructions edit backdrop x2, close+reopen, edit again backdrop x2 (retry) outcomes(closed,warning)={all_outcomes}, note change not saved, course active/original note kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(107, 'medication-delete-cancel', pr107), (159, 'medication-edit-esc-cancel', pr159), (175, 'medication-edit-outside-cancel', pr175), (205, 'medication-edit-outside-retry-cancel', pr205)]
