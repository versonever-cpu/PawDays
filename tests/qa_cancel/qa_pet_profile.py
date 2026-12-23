"""QA cancel scenarios: pet-profile (#106, #125, #139, #153, #168, #184, #199). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr106():
    """PR #106 pet-profile-delete-cancel (head c30e5ac0). QA: pet profile delete-cancel. Guest delete entry exists in petEdit modal
(data-action=deletePetStart -> form[data-form=petDelete], type pet name to
confirm, cancel button data-action=close). Filling confirm_name then cancelling
must keep pet, localStorage byte-identical, unchanged after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable). Cloud delete: not offered (guest only)."""
    ROOT = HARNESS_ROOT; HERE = evidence_dir('pr106'); RESULTS=[]
    def load(page,store=None):
        page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
        page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
        page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
    def run(pw,width):
        browser=launch(pw)
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:26:00+08:00')
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA毛孩')
        page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
        orig=page.evaluate("JSON.stringify(meta.state.pets[0])"); store_before=page.evaluate("JSON.stringify(__store)")
        assert 'QA毛孩' in home(page)
        page.locator('[data-action=petProfile]').first.click(); page.locator('form[data-form=petEdit]').wait_for()
        btn=page.locator('[data-action=deletePetStart]')
        assert btn.count()==1,'guest delete entry expected in petEdit modal'
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(400)
        form=page.locator('form[data-form=petDelete]'); form.wait_for()
        assert '無法復原' in page.locator('.modal').inner_text()
        form.locator('[name=confirm_name]').fill('QA毛孩')
        page.screenshot(path=str(HERE/'evidence'/f'pet-profile-delete-cancel-{width}.png'))
        form.locator('[data-action=close]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=petDelete]').count()==0,'delete modal should close on cancel'
        assert page.evaluate("meta.state.pets.length")==1
        assert page.evaluate("JSON.stringify(meta.state.pets[0])")==orig,'pet changed after delete-cancel'
        assert page.evaluate("JSON.stringify(__store)")==store_before,'storage changed after delete-cancel'
        screen=home(page); assert 'QA毛孩' in screen,screen[:1000]
        store=json.loads(store_before); page.close()
        page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time('2026-12-23T09:26:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
        load(page,store); page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("JSON.stringify(meta.state.pets[0])")==orig
        assert 'QA毛孩' in home(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),'horizontal overflow'
        assert not errors,errors
        browser.close(); RESULTS.append(f'PASS width={width} delete entry present (guest), confirm_name filled then cancel: pet kept, storage byte-identical, reload unchanged'); print(RESULTS[-1])
    return run

def pr125():
    """PR #125 pet-profile-delete-confirm-cancel (head 027a88a0). QA: pet profile delete confirmation - Esc / backdrop paths.

Distinct from PR #106 which cancels via the cancel button
(data-action=close in form[data-form=petDelete]). This item verifies
the other two dismissal paths on the same confirmation modal
(guest-only data-action=deletePetStart in petEdit modal ->
form[data-form=petDelete], type pet name to confirm; cloud delete
not offered, PD-21-04):
  1. Esc key (confirm_name filled) -> confirmation closes, pet kept.
  2. Click outside the modal (backdrop) -> FINDING: backdrop action
     is a no-op in baseline (handleAction 'backdrop' returns), so the
     confirmation stays open and the pet is retained; Esc then
     closes it. Recorded honestly, not asserted as a cancel.
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr125')
    RESULTS = []
    CLOCK = '2026-12-23T11:02:00+08:00'
    PET = 'QA確認取消毛孩'



    def open_confirm(page):
        assert PET in home(page)
        page.locator('[data-action=petProfile]').first.click()
        page.locator('form[data-form=petEdit]').wait_for()
        btn = page.locator('[data-action=deletePetStart]')
        assert btn.count() == 1, 'guest delete entry expected in petEdit modal'
        btn.scroll_into_view_if_needed(); btn.click()
        page.wait_for_timeout(400)
        form = page.locator('form[data-form=petDelete]'); form.wait_for()
        assert '無法復原' in page.locator('.modal').inner_text()
        form.locator('[name=confirm_name]').fill(PET)
        return form

    def assert_retained(page, orig, store_before, label):
        assert page.evaluate("meta.state.pets.length") == 1, label
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET)
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        store_before = page.evaluate("JSON.stringify(__store)")

        # Path 1: Esc cancels the confirmation (confirm_name already filled).
        open_confirm(page)
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-confirm-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=petDelete]').count() == 0, 'Esc should close confirmation'
        assert_retained(page, orig, store_before, 'esc')

        # Path 2: click outside modal (backdrop). Baseline finding:
        # backdrop does not dismiss; confirmation stays, pet retained.
        open_confirm(page)
        box = page.locator('.modal').bounding_box()
        assert box, 'modal bounding box'
        page.mouse.click(width // 2, max(5, int(box['y']) - 40))
        page.wait_for_timeout(300)
        backdrop_dismissed = page.locator('form[data-form=petDelete]').count() == 0
        assert not backdrop_dismissed, 'backdrop unexpectedly dismissed (baseline finding changed)'
        assert_retained(page, orig, store_before, 'backdrop')
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=petDelete]').count() == 0
        assert_retained(page, orig, store_before, 'backdrop+esc')
        assert PET in home(page)

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert PET in home(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} Esc cancels pet-delete confirmation (confirm_name filled), pet kept, storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss confirmation (pet kept, Esc then closes)')
        print(RESULTS[-1])
    return run

def pr139():
    """PR #139 pet-profile-delete-esc-cancel (head 2330b2ca). QA: cat pet profile delete confirmation - Esc cancel twice.

Distinct from PR #106 (cancel button, dog/default pet) and PR #125
(Esc + backdrop finding, confirm_name filled). This item uses a cat
profile (species=cat via UI select) and presses Esc twice: open the
delete confirmation (guest-only data-action=deletePetStart in petEdit
modal -> form[data-form=petDelete], type pet name to confirm; cloud
delete not offered, PD-21-04), fill confirm_name, Esc; reopen, fill
again, Esc again. Pet retained both times, localStorage
byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr139')
    RESULTS = []
    CLOCK = '2026-12-23T12:04:00+08:00'
    PET = 'QA貓咪Esc取消'



    def open_confirm(page):
        assert PET in home(page)
        page.locator('[data-action=petProfile]').first.click()
        page.locator('form[data-form=petEdit]').wait_for()
        btn = page.locator('[data-action=deletePetStart]')
        assert btn.count() == 1, 'guest delete entry expected in petEdit modal'
        btn.scroll_into_view_if_needed(); btn.click()
        page.wait_for_timeout(400)
        form = page.locator('form[data-form=petDelete]'); form.wait_for()
        modal_text = page.locator('.modal').inner_text()
        assert '無法復原' in modal_text, modal_text
        assert PET in modal_text, modal_text
        form.locator('[name=confirm_name]').fill(PET)
        return form

    def assert_retained(page, orig, store_before, label):
        assert page.evaluate("meta.state.pets.length") == 1, label
        assert page.evaluate("meta.state.pets[0].species") == 'cat', label
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET)
        page.locator('form[data-form=pet] [name=species]').select_option('cat')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        assert page.evaluate("meta.state.pets[0].species") == 'cat'
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        store_before = page.evaluate("JSON.stringify(__store)")

        for i in (1, 2):
            open_confirm(page)
            if i == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=petDelete]').count() == 0, f'Esc #{i} should close confirmation'
            assert_retained(page, orig, store_before, f'esc{i}')
        assert PET in home(page)

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert PET in home(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} cat profile delete confirmation Esc-cancelled twice (confirm_name filled each time), pet kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr153():
    """PR #153 pet-profile-delete-outside-cancel (head 365f652a). QA: dog pet profile delete confirmation - outside/backdrop click x2.

Distinct from PR #106 (cancel button), PR #125 (Esc + single backdrop,
confirm_name filled) and PR #139 (cat profile, Esc x2). This item uses
a dog profile (species=dog via UI select), opens the delete
confirmation (guest-only data-action=deletePetStart in petEdit modal
-> form[data-form=petDelete], type pet name to confirm; cloud delete
not offered, PD-21-04), fills confirm_name, then clicks the backdrop
outside the sheet twice in a row (reopening and refilling between
clicks if the first click dismissed it). Dismissal is recorded as-is:
pet must be retained either way; if backdrop does not dismiss, Esc
closes. localStorage byte-identical, unchanged after same-storage
reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr153')
    RESULTS = []
    CLOCK = '2026-12-23T13:08:00+08:00'
    PET = 'QA狗狗點外取消'



    def close_modals(page):
        for _ in range(4):
            if page.locator('.modal').count() == 0:
                break
            page.keyboard.press('Escape')
            page.wait_for_timeout(250)

    def open_confirm(page):
        close_modals(page)
        assert PET in home(page)
        page.locator('[data-action=petProfile]').first.click()
        page.locator('form[data-form=petEdit]').wait_for()
        btn = page.locator('[data-action=deletePetStart]')
        assert btn.count() == 1, 'guest delete entry expected in petEdit modal'
        btn.scroll_into_view_if_needed(); btn.click()
        page.wait_for_timeout(400)
        form = page.locator('form[data-form=petDelete]'); form.wait_for()
        modal_text = page.locator('.modal').inner_text()
        assert '無法復原' in modal_text, modal_text
        assert PET in modal_text, modal_text
        form.locator('[name=confirm_name]').fill(PET)
        assert form.locator('[name=confirm_name]').input_value() == PET
        return form

    def assert_retained(page, orig, store_before, label):
        assert page.evaluate("meta.state.pets.length") == 1, label
        assert page.evaluate("meta.state.pets[0].species") == 'dog', label
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET)
        page.locator('form[data-form=pet] [name=species]').select_option('dog')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        assert page.evaluate("meta.state.pets[0].species") == 'dog'
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        store_before = page.evaluate("JSON.stringify(__store)")

        dismissed = []
        for i in (1, 2):
            open_confirm(page)
            if i == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-outside-cancel-{width}.png'))
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            # Click well above the bottom sheet, on the backdrop itself.
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            gone = page.locator('form[data-form=petDelete]').count() == 0
            dismissed.append(gone)
            assert_retained(page, orig, store_before, f'outside{i}')
            if not gone:
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=petDelete]').count() == 0, f'Esc after outside #{i} should close'
            close_modals(page)
            assert_retained(page, orig, store_before, f'outside{i}-closed')
        assert PET in home(page)

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert PET in home(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        finding = '' if all(dismissed) else '; FINDING backdrop/outside click does NOT dismiss confirmation (pet kept, Esc then closes)'
        RESULTS.append(f'PASS width={width} outside/backdrop click x2 on dog pet-delete confirm (confirm_name filled) dismissed={dismissed}, pet kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

def pr168():
    """PR #168 pet-profile-edit-esc-cancel (head 5cc8816b). QA: pet profile edit - Esc cancel twice, rename not saved (item 92).

Pet name is edited in form[data-form=petEdit] [name=name] (form in the
sheetHasUnsavedChanges whitelist). Renaming then Escape should route
through requestModalClose and show the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改').
FINDING recorded as-is: Esc while the name field is focused may show
no warning (form stays, nothing saved), requiring blur+Esc, same as
items 79-87/89/90; if Esc instead closes directly with no warning
(like supply/activityEdit, items 88/91) that is recorded too.
Distinct from PR #60 pet-profile edit-cancel via close button and
PR #106/#125/#139/#153 pet-profile delete variants: here the saved
pet QA原始寵物編輯Esc取消 is renamed to QA不應儲存的寵物名稱修改
and cancelled with Escape twice (edit -> rename -> Esc -> warning ->
Esc again, warning kept -> discardDraft; then reopen and repeat).
Rename never saved: pet record and localStorage byte-identical, home
keeps original name, unchanged after same-storage reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr168')
    RESULTS = []
    CLOCK = '2026-12-23T14:28:00+08:00'
    ORIG_NAME = 'QA原始寵物編輯Esc取消'
    NEW_NAME = 'QA不應儲存的寵物名稱修改'




    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(ORIG_NAME)
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert json.loads(orig)['name'] == ORIG_NAME, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = home(page)
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]

        focused = None  # (form_count, warning_count) after focused-field Esc
        for attempt in (1, 2):
            form = open_pet_edit(page)
            assert form.locator('[name=name]').input_value() == ORIG_NAME
            form.locator('[name=name]').fill(NEW_NAME)
            assert form.locator('[name=name]').input_value() == NEW_NAME
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            focused = (page.locator('form[data-form=petEdit]').count(),
                       page.locator('[data-draft-warning]').count())
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'rename saved on Esc'
            if focused[0] == 0:
                # Esc closed the sheet directly, no discard warning at all.
                assert focused[1] == 0
                if attempt == 1:
                    # Reopen + rename for an evidence screenshot of unsaved edit.
                    form = open_pet_edit(page)
                    form.locator('[name=name]').fill(NEW_NAME)
                    page.wait_for_timeout(200)
                    (HERE / 'evidence').mkdir(exist_ok=True)
                    page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-esc-cancel-{width}.png'))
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
                    (HERE / 'evidence').mkdir(exist_ok=True)
                    page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-esc-cancel-{width}.png'))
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
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]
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
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        if focused == (0, 0):
            finding = 'FINDING focused-field Esc closes edit sheet directly, no discard warning at all, rename not saved'
        elif focused == (1, 0):
            finding = 'FINDING Esc while name field focused shows no discard warning (form stays, nothing saved), blur+Esc required'
        else:
            finding = 'focused Esc shows discard warning directly'
        RESULTS.append(f'PASS width={width} pet rename edit Esc-cancel x2 (focused-Esc form/warning={focused}, warning + Esc again kept + discardDraft where warning shown), rename not saved, original name kept, storage byte-identical, unchanged after reload; {finding}')
        print(RESULTS[-1])
    return run

def pr184():
    """PR #184 pet-profile-edit-outside-cancel (head 7307232e). QA: pet profile edit - outside/backdrop click cancel x2 (item 108).

Pet name is edited in form[data-form=petEdit] [name=name] (form in the
sheetHasUnsavedChanges whitelist). Distinct from PR #168/item 92
(pet-profile edit Esc-cancel), PR #171-#183 (observation/health/diary/
fund/medication/routine/custom tracker/vaccine/deworm/food/grooming/
emergency/walk edit backdrop x2), PR #60 (pet-profile edit-cancel via
close) and PR #153 (pet-profile delete outside-cancel): here the saved
pet QA原始寵物編輯點外取消 is renamed to QA不應儲存的寵物點外名稱修改,
then the backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed name must never be saved;
round repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr184')
    RESULTS = []
    CLOCK = '2026-12-23T15:50:00+08:00'
    ORIG_NAME = 'QA原始寵物編輯點外取消'
    NEW_NAME = 'QA不應儲存的寵物點外名稱修改'


    def home_text(page):
        page.evaluate("meta.tab='home';render()")
        page.wait_for_timeout(200)
        return page.locator('body').inner_text()


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(ORIG_NAME)
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert json.loads(orig)['name'] == ORIG_NAME, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = home_text(page)
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            form = open_pet_edit(page)
            assert form.locator('[name=name]').input_value() == ORIG_NAME
            form.locator('[name=name]').fill(NEW_NAME)
            assert form.locator('[name=name]').input_value() == NEW_NAME
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=petEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'name change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=petEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-outside-cancel-{width}.png'))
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

        screen = home_text(page)
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
        screen = home_text(page)
        assert ORIG_NAME in screen and NEW_NAME not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} pet name edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, name change not saved, original name kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr199():
    """PR #199 pet-profile-delete-outside-retry-cancel (head 6da9c8c3). QA item 123: pet profile delete outside/backdrop retry cancel.

Distinct from pet-profile delete outside-cancel (dog, single backdrop
click per reopen), delete confirm-cancel / Esc-cancel, pet-profile
edit outside/Esc-cancel, and items 111-122 delete-outside-retry:
here a cat profile (QA貓咪刪除點外二次取消, species=cat) opens the
guest-only delete confirmation (data-action=deletePetStart in petEdit
modal -> form[data-form=petDelete], type pet name to confirm; cloud
delete not offered, PD-21-04), fills confirm_name, then receives TWO
backdrop/outside clicks in a row; the confirmation is closed (Esc if
still open), reopened and refilled, and the double backdrop click is
repeated (retry round). Each click's effect (confirm form still
open?) is recorded honestly; pet must be retained, localStorage
byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr199')
    RESULTS = []
    CLOCK = '2026-12-23T17:20:00+08:00'
    PET = 'QA貓咪刪除點外二次取消'



    def close_modals(page):
        for _ in range(4):
            if page.locator('.modal').count() == 0:
                break
            page.keyboard.press('Escape')
            page.wait_for_timeout(250)

    def open_confirm(page):
        close_modals(page)
        assert PET in home(page)
        page.locator('[data-action=petProfile]').first.click()
        page.locator('form[data-form=petEdit]').wait_for()
        btn = page.locator('[data-action=deletePetStart]')
        assert btn.count() == 1, 'guest delete entry expected in petEdit modal'
        btn.scroll_into_view_if_needed(); btn.click()
        page.wait_for_timeout(400)
        form = page.locator('form[data-form=petDelete]'); form.wait_for()
        modal_text = page.locator('.modal').inner_text()
        assert '無法復原' in modal_text, modal_text
        assert PET in modal_text, modal_text
        form.locator('[name=confirm_name]').fill(PET)
        assert form.locator('[name=confirm_name]').input_value() == PET
        return form

    def assert_retained(page, orig, store_before, label):
        assert page.evaluate("meta.state.pets.length") == 1, label
        assert page.evaluate("meta.state.pets[0].species") == 'cat', label
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill(PET)
        page.locator('form[data-form=pet] [name=species]').select_option('cat')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        assert page.evaluate("meta.state.pets[0].species") == 'cat'
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        store_before = page.evaluate("JSON.stringify(__store)")

        rounds = []
        for rnd in (1, 2):
            open_confirm(page)
            if rnd == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-outside-retry-cancel-{width}.png'))
            outcomes = []
            for click in (1, 2):
                if page.locator('form[data-form=petDelete]').count() == 0:
                    outcomes.append('already-closed'); continue
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                still_open = page.locator('form[data-form=petDelete]').count() > 0
                outcomes.append(still_open)
                assert_retained(page, orig, store_before, f'round{rnd}-backdrop{click}')
            rounds.append(outcomes)
            if page.locator('form[data-form=petDelete]').count():
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=petDelete]').count() == 0, f'Esc after round{rnd} backdrop x2 should close'
            close_modals(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        assert PET in home(page)

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert PET in home(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for r in rounds for o in r]
        if all(o is True for o in flat):
            finding = '; FINDING backdrop/outside click x2 per round does NOT dismiss delete confirmation modal in either round (pet kept, Esc required to close, reopened retry same)'
        elif any(o == 'already-closed' or o is False for o in flat):
            finding = '; backdrop click dismisses the delete confirmation in at least one click (pet kept, reopened for retry round)'
        else:
            finding = '; backdrop outcomes mixed (pet kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} cat pet {PET} delete confirm (confirm_name filled) backdrop/outside x2 per round, reopened retry round, confirm-still-open per round={rounds}, pet kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(106, 'pet-profile-delete-cancel', pr106), (125, 'pet-profile-delete-confirm-cancel', pr125), (139, 'pet-profile-delete-esc-cancel', pr139), (153, 'pet-profile-delete-outside-cancel', pr153), (168, 'pet-profile-edit-esc-cancel', pr168), (184, 'pet-profile-edit-outside-cancel', pr184), (199, 'pet-profile-delete-outside-retry-cancel', pr199)]
