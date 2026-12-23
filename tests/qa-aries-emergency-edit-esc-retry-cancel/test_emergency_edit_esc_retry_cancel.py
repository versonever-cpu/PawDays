"""QA: emergency contact edit - Esc retry cancel, name change not saved .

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
QA原始緊急聯絡人編輯Esc二次取消 / 0912-345-678 is renamed to
different new names per round and cancelled with Escape twice (edit ->
change name -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). Changed name never saved:
pet record and localStorage byte-identical, emergency card keeps the
original contact, unchanged after same-storage reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:43:00+08:00'
ORIG_NAME, ORIG_PHONE = 'QA原始緊急聯絡人編輯Esc二次取消', '0912-345-678'
NEW_NAMES = ['QA不應儲存的緊急聯絡人修改第一輪','QA不應儲存的緊急聯絡人修改第二輪不同值']

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def emergency_card(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=emergencySheet]').first.click()
    page.wait_for_timeout(300)
    return page.locator('.modal').inner_text()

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
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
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
        form.locator('[name=em_contact_name]').fill(NEW_NAMES[attempt-1])
        assert form.locator('[name=em_contact_name]').input_value() == NEW_NAMES[attempt-1]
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
            page.screenshot(path=str(HERE / 'evidence' / f'emergency-edit-esc-retry-cancel-{width}.png'))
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
    assert all(n not in card for n in NEW_NAMES), card[:1000]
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
    assert ORIG_NAME in card and ORIG_PHONE in card and all(n not in card for n in NEW_NAMES), card[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    finding = ('FINDING Esc while name field focused shows no discard warning (form stays, nothing saved), blur+Esc required'
               if focused_esc_warning == 0 else 'focused Esc shows discard warning directly')
    RESULTS.append(f'PASS width={width} emergency contact name edit Esc-retry-cancel (two rounds, different new names) (focused-Esc warning={focused_esc_warning}, warning + Esc again kept, discardDraft), name change not saved, contact kept on card, storage byte-identical, unchanged after reload; {finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA emergency contact edit Esc retry cancel (two rounds, different new names) \n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:43+08:00\n'
    'record: emergency contact QA原始緊急聯絡人編輯Esc二次取消 / 0912-345-678 in petEdit em_contact_name/em_contact_phone (form[data-form=petEdit] in sheetHasUnsavedChanges whitelist); name renamed then Esc-cancelled in two rounds with different new names, change not saved; discard warning behaviour recorded per width below (focused-Esc warning count, blur+Esc if needed, second Esc keeps warning, discardDraft closes); distinct from PR #62 emergency edit-cancel via close\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency edit esc retry cancel')
