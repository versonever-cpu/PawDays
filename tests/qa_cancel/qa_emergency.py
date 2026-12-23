"""QA cancel scenarios: emergency (#104, #123, #137, #151, #166, #182, #197). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr104():
    """PR #104 emergency-delete-cancel (head 9e48fb0d). QA item 28: emergency-contact delete-cancel keeps the contact.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Entry found: care toolbox -> 醫院與常用電話 (r17Contacts) -> edit a
starred (⭐ 緊急時優先) contact -> 「刪除這個聯絡人」
(data-action=r17ContactDelAsk) -> inline confirmation
([data-r17-confirm] + data-action=r17ContactDelNow). There is no
explicit 取消 button; cancel = 「回聯絡人清單」 (data-action=r17Contacts).
Note: the pet-profile emergency fields (em_contact_name/phone) have no
delete button of their own; removal there is clear-fields + save.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr104')
    RESULTS = []
    NAME, PHONE = 'QA緊急聯絡人', '0912-345-678'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:17:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        # profile emergency fields: record that no dedicated delete button exists
        page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
        page.locator('[data-action=petProfile]').first.click()
        form = page.locator('form[data-form=petEdit]'); form.wait_for()
        assert form.locator('[name=em_contact_name]').count(), 'emergency field missing'
        assert form.locator('[data-action*=Del],[data-action*=del]').count() == 0, \
            'unexpected delete button inside petEdit form'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        # create starred emergency contact via contacts UI
        open_contacts(page)
        page.locator('.modal [data-action=r17ContactEdit][data-id=""]').click()
        form = page.locator('form[data-form=r17Contact]'); form.wait_for()
        form.locator('[name=name]').fill(NAME)
        form.locator('[name=phone]').fill(PHONE)
        form.locator('[name=star]').check()
        form.locator('button[type=submit]').click()
        page.wait_for_timeout(400)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and '⭐' in modal, modal[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        # open edit, ask delete, force-assert confirmation, then cancel (back)
        page.locator('.modal [data-action=r17ContactEdit]').first.click()
        page.wait_for_timeout(300)
        ask = page.locator('.modal [data-action=r17ContactDelAsk]')
        assert ask.count() == 1, 'delete entry missing in contact edit'
        ask.click(); page.wait_for_timeout(300)
        assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
        confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
        assert NAME in confirm_text and '確定刪除' in confirm_text, confirm_text
        assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1
        page.locator('.modal [data-action=r17Contacts]').first.click()  # cancel path
        page.wait_for_timeout(300)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and PHONE in modal, modal[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-cancel-{width}.png'))
        store = json.loads(store_before)
        page.close()
        # reload with same storage (simulation)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:17:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and PHONE in modal, modal[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} starred emergency contact kept after delete-confirm cancel (back to list); storage byte-identical; present after reload')
        print(RESULTS[-1])
    return run

def pr123():
    """PR #123 emergency-delete-confirm-cancel (head 287322e3). QA item 47: emergency-contact delete-confirm cancel via Esc / elsewhere.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #104 (cancel via back-to-list r17Contacts): here the
inline delete confirmation ([data-r17-confirm] + r17ContactDelNow) is
dismissed by (1) clicking elsewhere in the sheet and (2) Esc.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr123')
    RESULTS = []
    NAME, PHONE = 'QA確認取消緊急聯絡人', '0912-345-678'



    def open_confirm(page):
        page.locator('.modal [data-action=r17ContactEdit]').first.click()
        page.wait_for_timeout(300)
        ask = page.locator('.modal [data-action=r17ContactDelAsk]')
        assert ask.count() == 1, 'delete entry missing in contact edit'
        ask.click(); page.wait_for_timeout(300)
        assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
        confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
        assert NAME in confirm_text and '確定刪除' in confirm_text, confirm_text
        assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T10:51:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        open_contacts(page)
        page.locator('.modal [data-action=r17ContactEdit][data-id=""]').click()
        form = page.locator('form[data-form=r17Contact]'); form.wait_for()
        form.locator('[name=name]').fill(NAME)
        form.locator('[name=phone]').fill(PHONE)
        form.locator('[name=star]').check()
        form.locator('button[type=submit]').click()
        page.wait_for_timeout(400)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and '⭐' in modal, modal[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        # delete confirmation, force-assert + screenshot
        open_confirm(page)
        page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
        page.wait_for_timeout(200)
        page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-confirm-cancel-{width}.png'))
        # path 1: click elsewhere (sheet title area, not a button)
        title = page.locator('.modal h2, .modal h3, .modal .sheet-title').first
        if title.count():
            title.click()
        else:
            page.locator('.modal [data-r17-confirm]').click(position={'x': 5, 'y': 5})
        page.wait_for_timeout(300)
        elsewhere_cancels = page.locator('.modal [data-r17-confirm]').count() == 0
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after elsewhere click'
        if elsewhere_cancels:
            # reopen list/confirm for Esc path
            if page.locator('.modal [data-action=r17ContactEdit]').count() == 0:
                open_contacts(page)
            open_confirm(page)
        # path 2: Esc
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        esc_cancels = page.locator('.modal [data-r17-confirm]').count() == 0
        assert esc_cancels, 'Esc did not dismiss delete confirmation'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc cancel'
        # contact still present
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and PHONE in modal, modal[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T10:51:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME in modal and PHONE in modal, modal[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} emergency contact kept; elsewhere_cancels={elsewhere_cancels} esc_cancels={esc_cancels}; storage byte-identical; present after reload')
        print(RESULTS[-1])
    return run

def pr137():
    """PR #137 emergency-delete-esc-cancel (head 3083715c). QA item 61: emergency-contact delete Esc cancel, second contact, twice.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #104 (back-to-list cancel) and PR #123 (elsewhere+Esc on
the starred contact): here a starred first contact plus a non-starred
second contact exist, and the SECOND contact's inline delete confirmation
([data-r17-confirm] + r17ContactDelNow) is dismissed by Esc twice
(open confirm -> Esc -> reopen -> Esc).
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr137')
    RESULTS = []
    NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
    NAME2, PHONE2 = 'QA第二聯絡人Esc取消', '0912-222-222'




    def open_confirm_second(page):
        card = page.locator('.modal .r17-contact', has_text=NAME2)
        assert card.count() == 1, 'second contact card missing'
        assert '⭐' not in card.inner_text(), 'second contact must be non-starred'
        card.locator('[data-action=r17ContactEdit]').click()
        page.wait_for_timeout(300)
        ask = page.locator('.modal [data-action=r17ContactDelAsk]')
        assert ask.count() == 1, 'delete entry missing in contact edit'
        ask.click(); page.wait_for_timeout(300)
        assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
        confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
        assert NAME2 in confirm_text and '確定刪除' in confirm_text, confirm_text
        assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:55:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        open_contacts(page)
        add_contact(page, NAME1, PHONE1, star=True)
        add_contact(page, NAME2, PHONE2, star=False)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and '⭐' in modal, modal[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        # Esc cancel twice on the second contact's delete confirmation
        for i in (1, 2):
            open_confirm_second(page)
            if i == 1:
                page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
                page.wait_for_timeout(200)
                page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(400)
            assert page.locator('.modal [data-r17-confirm]').count() == 0, f'Esc #{i} did not dismiss delete confirmation'
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after Esc #{i}'
            open_contacts(page)
            modal = page.locator('.modal').inner_text()
            assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:55:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} second contact kept after Esc x2; storage byte-identical; both contacts present after reload')
        print(RESULTS[-1])
    return run

def pr151():
    """PR #151 emergency-delete-outside-cancel (head 5c06f753). QA item 75: emergency-contact delete outside-click cancel, twice.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #104 (back-to-list), PR #123 (starred contact,
elsewhere once + Esc) and PR #137 (non-starred second contact, Esc x2):
here a starred first contact plus a non-starred second contact; the
second contact's inline delete confirmation ([data-r17-confirm] +
r17ContactDelNow) is clicked outside (sheet title) twice, recording
whether each outside click dismisses it, then Esc cleanup.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr151')
    RESULTS = []
    NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
    NAME2, PHONE2 = 'QA非星號點外取消', '0912-333-333'




    def open_confirm(page):
        card = page.locator('.modal .r17-contact', has_text=NAME2)
        assert card.count() == 1, 'non-starred contact card missing'
        assert '⭐' not in card.inner_text(), 'target contact must be non-starred'
        card.locator('[data-action=r17ContactEdit]').click()
        page.wait_for_timeout(300)
        ask = page.locator('.modal [data-action=r17ContactDelAsk]')
        assert ask.count() == 1, 'delete entry missing in contact edit'
        ask.click(); page.wait_for_timeout(300)
        assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
        confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
        assert NAME2 in confirm_text and '確定刪除' in confirm_text, confirm_text
        assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

    def click_outside(page):
        title = page.locator('.modal h2, .modal h3, .modal .sheet-title').first
        if title.count():
            title.click()
        else:
            page.mouse.click(5, 5)
        page.wait_for_timeout(300)
        return page.locator('.modal [data-r17-confirm]').count() == 0

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:59:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        open_contacts(page)
        add_contact(page, NAME1, PHONE1, star=True)
        add_contact(page, NAME2, PHONE2, star=False)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and '⭐' in modal, modal[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        open_confirm(page)
        page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
        page.wait_for_timeout(200)
        page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-outside-cancel-{width}.png'))
        dismissed = []
        for _ in range(2):
            dismissed.append(click_outside(page))
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after outside click'
            if dismissed[-1]:
                # confirmation dismissed: reopen for the second outside click
                if page.locator('.modal .r17-contact', has_text=NAME2).count() == 0:
                    open_contacts(page)
                open_confirm(page)
        # Esc cleanup if confirmation still open
        if page.locator('.modal [data-r17-confirm]').count():
            page.keyboard.press('Escape')
            page.wait_for_timeout(400)
        assert page.locator('.modal [data-r17-confirm]').count() == 0, 'confirmation still open after Esc cleanup'
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc cleanup'
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T12:59:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} non-starred contact kept; outside_dismissed={dismissed}; storage byte-identical; present after reload')
        print(RESULTS[-1])
    return run

def pr166():
    """PR #166 emergency-edit-esc-cancel (head 41eb7cc2). QA: emergency contact edit - Esc cancel twice, name change not saved (item 90).

Emergency contact name/phone live in pet profile emergency fields
(em_contact_name/em_contact_phone in form[data-form=petEdit], in the
sheetHasUnsavedChanges whitelist). Changing the contact name then
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改'). FINDING recorded as-is if present: Esc while the name
field is focused may show no warning (form stays, nothing saved);
blur+Esc is then required, same as items 79-87/89. Distinct from
PR #62 emergency edit-cancel via close button, PR #104/#123/#137/#151
emergency delete variants: here the saved contact
QA原始緊急聯絡人編輯Esc取消 / 0912-345-678 is renamed to
QA不應儲存的緊急聯絡人修改 and cancelled with Escape twice (edit ->
change name -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). Changed name never saved:
pet record and localStorage byte-identical, emergency card keeps the
original contact, unchanged after same-storage reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr166')
    RESULTS = []
    CLOCK = '2026-12-23T14:18:00+08:00'
    ORIG_NAME, ORIG_PHONE = 'QA原始緊急聯絡人編輯Esc取消', '0912-345-678'
    NEW_NAME = 'QA不應儲存的緊急聯絡人修改'



    def open_pet_edit(page):
        page.evaluate("meta.tab='home';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=petProfile]').first.click()
        form = page.locator('form[data-form=petEdit]')
        form.wait_for()
        page.wait_for_timeout(200)
        if not form.locator('[name=em_contact_name]').is_visible():
            form.locator('details.profile-group summary').filter(has_text='緊急').first.click()
            page.wait_for_timeout(200)
        return form

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        form = open_pet_edit(page)
        form.locator('[name=em_contact_name]').fill(ORIG_NAME)
        form.locator('[name=em_contact_phone]').fill('0912345678')
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("meta.state.pets[0].profile_details?.emergency?.contact_name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(500)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        rec = json.loads(orig)
        assert rec['profile_details']['emergency']['contact_phone'] == ORIG_PHONE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)

        focused_esc_warning = None
        for attempt in (1, 2):
            form = open_pet_edit(page)
            assert form.locator('[name=em_contact_name]').input_value() == ORIG_NAME
            assert form.locator('[name=em_contact_phone]').input_value() == ORIG_PHONE
            form.locator('[name=em_contact_name]').fill(NEW_NAME)
            assert form.locator('[name=em_contact_name]').input_value() == NEW_NAME
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=petEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            if focused_esc_warning == 0:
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
                page.screenshot(path=str(HERE / 'evidence' / f'emergency-edit-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=petEdit]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=petEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
        assert NEW_NAME not in card, card[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card and NEW_NAME not in card, card[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        finding = ('FINDING Esc while name field focused shows no discard warning (form stays, nothing saved), blur+Esc required'
                   if focused_esc_warning == 0 else 'focused Esc shows discard warning directly')
        RESULTS.append(f'PASS width={width} emergency contact name edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, warning + Esc again kept, discardDraft), name change not saved, contact kept on card, storage byte-identical, unchanged after reload; {finding}')
        print(RESULTS[-1])
    return run

def pr182():
    """PR #182 emergency-edit-outside-cancel (head 765a62ad). QA: emergency contact edit - outside/backdrop click cancel x2 (item 106).

Emergency contact name/phone live in pet profile emergency fields
(em_contact_name/em_contact_phone in form[data-form=petEdit], in the
sheetHasUnsavedChanges whitelist). Distinct from PR #166/item 90
(emergency edit Esc-cancel), PR #171-#181 (observation/health/diary/
fund/medication/routine/custom tracker/vaccine/deworm/food/grooming
edit backdrop x2), PR #62 (emergency edit-cancel via close) and
PR #151 (emergency delete outside-cancel): here the saved contact
QA原始緊急聯絡人編輯點外取消 / 0912-345-678 is renamed to
QA不應儲存的緊急點外姓名修改, then the backdrop outside the sheet
is clicked twice in a row, recording honestly whether each outside
click closes the sheet or shows the unsaved-changes discard warning.
Changed name must never be saved; round repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr182')
    RESULTS = []
    CLOCK = '2026-12-23T15:40:00+08:00'
    ORIG_NAME, ORIG_PHONE = 'QA原始緊急聯絡人編輯點外取消', '0912-345-678'
    NEW_NAME = 'QA不應儲存的緊急點外姓名修改'



    def open_pet_edit(page):
        page.evaluate("meta.tab='home';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=petProfile]').first.click()
        form = page.locator('form[data-form=petEdit]')
        form.wait_for()
        page.wait_for_timeout(200)
        if not form.locator('[name=em_contact_name]').is_visible():
            form.locator('details.profile-group summary').filter(has_text='緊急').first.click()
            page.wait_for_timeout(200)
        return form

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        form = open_pet_edit(page)
        form.locator('[name=em_contact_name]').fill(ORIG_NAME)
        form.locator('[name=em_contact_phone]').fill('0912345678')
        form.locator('button[type=submit]').first.click()
        page.wait_for_function("meta.state.pets[0].profile_details?.emergency?.contact_name==='%s'" % ORIG_NAME)
        page.wait_for_timeout(500)
        orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
        rec = json.loads(orig)
        assert rec['profile_details']['emergency']['contact_phone'] == ORIG_PHONE, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)

        all_outcomes = []
        for attempt in (1, 2):
            form = open_pet_edit(page)
            assert form.locator('[name=em_contact_name]').input_value() == ORIG_NAME
            assert form.locator('[name=em_contact_phone]').input_value() == ORIG_PHONE
            form.locator('[name=em_contact_name]').fill(NEW_NAME)
            assert form.locator('[name=em_contact_name]').input_value() == NEW_NAME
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
                page.screenshot(path=str(HERE / 'evidence' / f'emergency-edit-outside-cancel-{width}.png'))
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

        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
        assert NEW_NAME not in card, card[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
        assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
        card = emergency_card(page)
        assert ORIG_NAME in card and ORIG_PHONE in card and NEW_NAME not in card, card[:1000]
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
        RESULTS.append(f'PASS width={width} emergency contact name edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, name change not saved, contact kept on card, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr197():
    """PR #197 emergency-delete-outside-retry-cancel (head bb6c172e). QA item 121: emergency-contact delete outside/backdrop retry cancel.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from item 75 emergency delete-outside (sheet-title click x2,
reopen only if dismissed, Esc cleanup), emergency delete
confirm-cancel / Esc-cancel, and items 111-120 delete-outside-retry:
here a starred first contact plus a non-starred second contact; the
second contact's inline delete confirmation ([data-r17-confirm] +
r17ContactDelNow) receives TWO backdrop/outside clicks in a row per
round; the sheet is then closed, contacts reopened, confirmation
reopened, and the double backdrop click repeated (retry round).
Each click's effect (confirm open?, sheet open?) recorded honestly;
both contacts must be kept and storage byte-identical, surviving
reload. Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr197')
    RESULTS = []
    NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
    NAME2, PHONE2 = 'QA非星號點外二次取消', '0912-333-333'
    CLOCK = '2026-12-23T17:08:00+08:00'




    def assert_contacts(page, label):
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and PHONE2 in modal and '⭐' in modal, (label, modal[:1000])

    def open_confirm(page):
        card = page.locator('.modal .r17-contact', has_text=NAME2)
        assert card.count() == 1, 'non-starred contact card missing'
        assert '⭐' not in card.inner_text(), 'target contact must be non-starred'
        card.locator('[data-action=r17ContactEdit]').click()
        page.wait_for_timeout(300)
        ask = page.locator('.modal [data-action=r17ContactDelAsk]')
        assert ask.count() == 1, 'delete entry missing in contact edit'
        ask.click(); page.wait_for_timeout(300)
        assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
        confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
        assert NAME2 in confirm_text and '確定刪除' in confirm_text, confirm_text
        assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

    def close_sheet(page):
        # Close whatever sheet is open: Esc first (known to dismiss the
        # inline confirm), then close button if a sheet remains.
        for _ in range(3):
            if page.locator('.modal').count() == 0:
                return
            page.keyboard.press('Escape'); page.wait_for_timeout(400)
            if page.locator('.modal').count() and page.locator('.modal [data-action=close]').count():
                try:
                    page.locator('.modal [data-action=close]').first.click(timeout=1000)
                    page.wait_for_timeout(300)
                except Exception:
                    pass

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA緊急點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        open_contacts(page)
        add_contact(page, NAME1, PHONE1, star=True)
        add_contact(page, NAME2, PHONE2, star=False)
        store_before = page.evaluate("JSON.stringify(__store)")
        assert_contacts(page, 'before')
        rounds = []
        for rnd in (1, 2):
            if page.locator('.modal .r17-contact', has_text=NAME2).count() == 0:
                assert_contacts(page, f'round{rnd} reopen')
            open_confirm(page)
            if rnd == 1:
                page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
                page.wait_for_timeout(200)
                page.screenshot(path=str(HERE / 'evidence' / f'emergency-delete-outside-retry-cancel-{width}.png'))
            outcomes = []
            for click in (1, 2):
                if page.locator('.modal').count() == 0:
                    outcomes.append('already-closed'); continue
                box = page.locator('.modal').bounding_box()
                y = max(5, int(box['y']) - 40) if box and box['y'] > 45 else 5
                page.mouse.click(width // 2, y)
                page.wait_for_timeout(400)
                sheet_open = page.locator('.modal').count() > 0
                confirm_open = sheet_open and page.locator('.modal [data-r17-confirm]').count() > 0
                outcomes.append((confirm_open, sheet_open))
                assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
            rounds.append(outcomes)
            close_sheet(page)
            assert page.locator('.modal [data-r17-confirm]').count() == 0, f'confirm still open after close round{rnd}'
            assert page.evaluate("JSON.stringify(__store)") == store_before
            assert_contacts(page, f'after round{rnd}')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time=CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1')
        assert_contacts(page, 'after reload')
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, True) for o in flat):
            finding = '; FINDING backdrop/outside click does NOT cancel the inline delete confirmation in either click of either round (confirm stays open, sheet stays open, contact kept); Esc/close required'
        elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[1]) for o in flat):
            finding = '; backdrop click closes the sheet in at least one click (contact kept, reopened for retry round)'
        elif any(isinstance(o, tuple) and not o[0] for o in flat):
            finding = '; backdrop click dismisses the inline confirmation in at least one click, sheet stays open (contact kept, reopened for retry round)'
        else:
            finding = '; backdrop outcomes mixed (contact kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} non-starred contact {NAME2} inline delete confirm, backdrop/outside x2 per round, close+reopen retry round, (confirm_open,sheet_open) per round={rounds}, both contacts kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(104, 'emergency-delete-cancel', pr104), (123, 'emergency-delete-confirm-cancel', pr123), (137, 'emergency-delete-esc-cancel', pr137), (151, 'emergency-delete-outside-cancel', pr151), (166, 'emergency-edit-esc-cancel', pr166), (182, 'emergency-edit-outside-cancel', pr182), (197, 'emergency-delete-outside-retry-cancel', pr197)]
