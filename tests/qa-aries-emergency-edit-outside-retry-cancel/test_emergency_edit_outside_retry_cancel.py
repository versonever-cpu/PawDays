"""QA: emergency contact edit - outside/backdrop click cancel x2, close/reopen retry (item 136).

Emergency contact name/phone live in pet profile emergency fields
(em_contact_name/em_contact_phone in form[data-form=petEdit], in the
sheetHasUnsavedChanges whitelist). Distinct from item 106/PR #182 (emergency edit outside x2, same name both rounds), PR #166/item 90
(emergency edit Esc-cancel), PR #171-#181 (observation/health/diary/
fund/medication/routine/custom tracker/vaccine/deworm/food/grooming
edit backdrop x2), PR #62 (emergency edit-cancel via close) and
PR #151 (emergency delete outside-cancel): here the saved contact
QA原始緊急聯絡人編輯點外二次取消 / 0912-345-678 is renamed to
QA不應儲存的緊急點外姓名修改, then the backdrop outside the sheet
is clicked twice in a row, recording honestly whether each outside
click closes the sheet or shows the unsaved-changes discard warning.
Changed name must never be saved; round repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:48:00+08:00'
ORIG_NAME, ORIG_PHONE = 'QA原始緊急聯絡人編輯點外二次取消', '0912-345-678'
NEW_NAMES = {1: 'QA不應儲存的緊急點外二次姓名修改一', 2: 'QA不應儲存的緊急點外二次姓名修改二'}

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
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急編輯點外二次取消')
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
        new_name = NEW_NAMES[attempt]
        form.locator('[name=em_contact_name]').fill(new_name)
        assert form.locator('[name=em_contact_name]').input_value() == new_name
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
            page.screenshot(path=str(HERE / 'evidence' / f'emergency-edit-outside-retry-cancel-{width}.png'))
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
    assert all(n not in card for n in NEW_NAMES.values()), card[:1000]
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
    assert ORIG_NAME in card and ORIG_PHONE in card and all(n not in card for n in NEW_NAMES.values()), card[:1000]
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
    RESULTS.append(f'PASS width={width} emergency contact name edit outside/backdrop click x2, close/reopen retry x2 (different unsaved name per round; reopened field restored to original proving unsaved) outcomes(closed,warning)={all_outcomes}, name change not saved, contact kept on card, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA emergency contact edit outside/backdrop cancel x2 close/reopen retry (item 136)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:48+08:00\n'
    'record: emergency contact QA原始緊急聯絡人編輯點外二次取消 / 0912-345-678 in petEdit em_contact_name/em_contact_phone (form[data-form=petEdit] in sheetHasUnsavedChanges whitelist); distinct from PR #166 emergency edit Esc-cancel, PR #171-#181 edit backdrop x2 series, PR #62 emergency edit close-cancel and PR #151 emergency delete outside-cancel: name changed then backdrop clicked twice, sheet explicitly closed (blur+Esc warning then discardDraft), reopened edit (field restored to original, proving unsaved), changed to a different name, backdrop clicked twice again (retry round); outcomes recorded honestly in PASS lines; changed names never saved; distinct from item 106/PR #182 emergency edit outside x2 (same name both rounds)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency edit outside retry cancel')
