"""QA cancel scenarios: allergy (#108, #170, #186). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr108():
    """PR #108 allergy-delete-cancel (head c18c9f82). QA: allergy delete-cancel.

Finding on baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e:
allergies is a free-text field (name=allergies, pet.allergies) inside the
shared pet profile edit form (form[data-form=petEdit]); there is NO
allergy-specific delete entry/button/confirmation. The only delete action
in that modal is deletePetStart (whole-pet deletion, guest-only), which
does not delete the allergy text alone. The closest removal path is
clearing the allergies field and saving.

This test force-asserts that absence, then exercises the closest
cancel path: clear the allergies field in petEdit, close, discard the
unsaved change, and assert the allergy text is retained on screen
(emergency card), in storage (byte-identical), and after a same-storage
reload. Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr108')
    RESULTS = []
    ORIG = '雞肉（嚴重）'
    CLOCK = '2026-12-23T09:36:00+08:00'



    def open_profile(page):
        page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
        page.locator('[data-action=petProfile]').first.click()
        form = page.locator('form[data-form=petEdit]'); form.wait_for()
        return form


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA過敏刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        form = open_profile(page)
        assert form.locator('[name=allergies]').count() == 1, 'allergies field missing'
        show_allergies(form, page)
        form.locator('[name=allergies]').fill(ORIG)
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("meta.state.pets[0].allergies==='%s'" % ORIG)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert json.loads(orig)['allergies'] == ORIG
        store_before = page.evaluate("JSON.stringify(__store)")
        card = emergency_card(page)
        assert ORIG in card, card[:1000]
        # Open edit: force-assert no allergy-specific delete UI.
        page.locator('.modal [data-action=petProfile]').first.click()
        form = page.locator('form[data-form=petEdit]'); form.wait_for()
        show_allergies(form, page)
        assert form.locator('[name=allergies]').input_value() == ORIG
        modal = page.locator('.modal')
        assert modal.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete in petEdit modal'
        delete_actions = page.evaluate(
            "[...document.querySelectorAll('.modal [data-action]')]"
            ".map(e=>e.dataset.action).filter(a=>/elete/i.test(a))")
        assert set(delete_actions) <= {'deletePetStart'}, f'unexpected delete actions: {delete_actions}'
        # Closest removal path: clear the field, then cancel via close + discard.
        form.locator('[name=allergies]').fill('')
        assert form.locator('[name=allergies]').input_value() == ''
        form.locator('[name=allergies]').scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.screenshot(path=str(HERE / 'evidence' / f'allergy-delete-cancel-{width}.png'))
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(200)
        assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
        assert '未儲存' in page.locator('.modal').inner_text()
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=petEdit]').count() == 0, 'modal should be closed'
        assert page.evaluate("meta.state.pets[0].allergies") == ORIG, 'allergies deleted after cancel'
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'pet changed after cancel'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
        card = emergency_card(page)
        assert ORIG in card, card[:1000]
        # Reload same storage (simulation, not a full restart).
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("meta.state.pets[0].allergies") == ORIG
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'pet changed after reload'
        card = emergency_card(page)
        assert ORIG in card, card[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} no allergy-specific delete entry (petEdit free-text only; sole delete action deletePetStart=whole pet); clear-field then discard-cancel: allergies retained, storage byte-identical, reload unchanged')
        print(RESULTS[-1])
    return run

def pr170():
    """PR #170 allergy-edit-esc-cancel (head aebaaa74). QA: allergy edit - Esc cancel twice, allergy text not saved (item 94).

Allergies is a free-text field (name=allergies, pet.allergies) inside
form[data-form=petEdit] (form in the sheetHasUnsavedChanges whitelist);
no separate severity field. Editing the allergy text then Escape should
route through requestModalClose and show the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改').
FINDING recorded as-is: Esc while the allergies field is focused may
show no warning (form stays, nothing saved), requiring blur+Esc, same as
items 79-87/89/90/92/93; if Esc instead closes directly with no warning
(like supply/activityEdit, items 88/91) that is recorded too.
Distinct from PR #69 allergy edit-cancel via close and PR #108 allergy
delete-cancel: here saved allergy text QA原始過敏雞肉編輯Esc取消 is
edited to QA不應儲存的過敏文字修改 and cancelled with Escape twice
(edit -> change -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). Edit never saved: pet record and
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr170')
    RESULTS = []
    CLOCK = '2026-12-23T14:39:00+08:00'
    PET_NAME = 'QA過敏編輯Esc取消'
    ORIG = 'QA原始過敏雞肉編輯Esc取消'
    NEW = 'QA不應儲存的過敏文字修改'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET_NAME)
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        form = open_pet_edit(page)
        show_allergies(form, page)
        form.locator('[name=allergies]').fill(ORIG)
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("meta.state.pets[0].allergies==='%s'" % ORIG)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert json.loads(orig)['allergies'] == ORIG, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]

        focused = None  # (form_count, warning_count) after focused-field Esc
        for attempt in (1, 2):
            form = open_pet_edit(page)
            show_allergies(form, page)
            assert form.locator('[name=allergies]').input_value() == ORIG
            form.locator('[name=allergies]').fill(NEW)
            assert form.locator('[name=allergies]').input_value() == NEW
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            focused = (page.locator('form[data-form=petEdit]').count(),
                       page.locator('[data-draft-warning]').count())
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'allergy edit saved on Esc'
            if focused[0] == 0:
                # Esc closed the sheet directly, no discard warning at all.
                assert focused[1] == 0
                if attempt == 1:
                    # Reopen + rename for an evidence screenshot of unsaved edit.
                    form = open_pet_edit(page)
                    show_allergies(form, page)
                    form.locator('[name=allergies]').fill(NEW)
                    page.wait_for_timeout(200)
                    page.evaluate("document.querySelector('.modal')?.scrollTo(0,0)"); page.wait_for_timeout(200)
                    (HERE / 'evidence').mkdir(exist_ok=True)
                    page.screenshot(path=str(HERE / 'evidence' / f'allergy-edit-esc-cancel-{width}.png'))
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(300)
                    assert page.locator('form[data-form=petEdit]').count() == 0
            else:
                if focused[1] == 0:
                    page.evaluate("document.activeElement && document.activeElement.blur()")
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(300)
                assert page.locator('form[data-form=petEdit]').count() == 1
                warning = page.locator('[data-draft-warning]')
                assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
                assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
                assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
                assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
                assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
                if attempt == 1:
                    page.evaluate("document.querySelector('.modal')?.scrollTo(0,0)"); page.wait_for_timeout(200)
                    (HERE / 'evidence').mkdir(exist_ok=True)
                    page.screenshot(path=str(HERE / 'evidence' / f'allergy-edit-esc-cancel-{width}.png'))
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=petEdit]').count() == 1
                assert page.locator('[data-draft-warning]').count() == 1, 'second Esc must keep warning'
                assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=petEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        if focused == (0, 0):
            finding = 'FINDING focused-field Esc closes edit sheet directly, no discard warning at all, allergy edit not saved'
        elif focused == (1, 0):
            finding = 'FINDING Esc while allergies field focused shows no discard warning (form stays, nothing saved), blur+Esc required'
        else:
            finding = 'focused Esc shows discard warning directly'
        RESULTS.append(f'PASS width={width} allergy text edit Esc-cancel x2 (focused-Esc form/warning={focused}, warning + Esc again kept + discardDraft where warning shown), allergy edit not saved, original allergy text kept, storage byte-identical, unchanged after reload; {finding}')
        print(RESULTS[-1])
    return run

def pr186():
    """PR #186 allergy-edit-outside-cancel (head 850f13ea). QA: allergy edit - outside/backdrop click cancel x2 (item 110).

Allergies is a free-text field (name=allergies, pet.allergies) inside
form[data-form=petEdit] (form in the sheetHasUnsavedChanges whitelist).
Distinct from PR #170/item 94 (allergy edit Esc-cancel), PR #171-#185
(observation/health/diary/fund/medication/routine/custom-tracker/
vaccine/deworm/food/grooming/emergency/walk/pet-profile/water edit
backdrop x2), PR #69 (allergy edit-cancel via close) and PR #108
(allergy delete-cancel): here saved allergy text
QA原始過敏雞肉編輯點外取消 is edited to QA不應儲存的過敏點外文字修改,
then the backdrop outside the sheet is clicked twice in a row,
recording honestly whether each outside click closes the sheet or
shows the unsaved-changes discard warning. Changed text must never be
saved; round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr186')
    RESULTS = []
    CLOCK = '2026-12-23T16:02:00+08:00'
    PET_NAME = 'QA過敏編輯點外取消'
    ORIG = 'QA原始過敏雞肉編輯點外取消'
    NEW = 'QA不應儲存的過敏點外文字修改'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET_NAME)
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        form = open_pet_edit(page)
        show_allergies(form, page)
        form.locator('[name=allergies]').fill(ORIG)
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("meta.state.pets[0].allergies==='%s'" % ORIG)
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert json.loads(orig)['allergies'] == ORIG, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            form = open_pet_edit(page)
            show_allergies(form, page)
            assert form.locator('[name=allergies]').input_value() == ORIG
            form.locator('[name=allergies]').fill(NEW)
            assert form.locator('[name=allergies]').input_value() == NEW
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=petEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'allergy edit saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=petEdit]').count() == 1:
                page.evaluate("document.querySelector('[name=allergies]')?.scrollIntoView({block:'center'})"); page.wait_for_timeout(200)
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'allergy-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=petEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=petEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
        screen = home(page)
        assert PET_NAME in screen and NEW not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} allergy text edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, allergy edit not saved, original allergy text kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(108, 'allergy-delete-cancel', pr108), (170, 'allergy-edit-esc-cancel', pr170), (186, 'allergy-edit-outside-cancel', pr186)]
