"""QA: allergy edit - Esc cancel twice, allergy text not saved (item 94).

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
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T14:39:00+08:00'
PET_NAME = 'QA過敏編輯Esc取消'
ORIG = 'QA原始過敏雞肉編輯Esc取消'
NEW = 'QA不應儲存的過敏文字修改'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def home(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def open_pet_edit(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]')
    form.wait_for()
    page.wait_for_timeout(200)
    return form

def show_allergies(form, page):
    if not form.locator('[name=allergies]').is_visible():
        form.locator('details summary').filter(has_text='健康').first.click(); page.wait_for_timeout(200)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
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

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA allergy edit Esc cancel x2 (item 94)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T14:39+08:00\n'
    'record: allergy text QA原始過敏雞肉編輯Esc取消 edited to QA不應儲存的過敏文字修改 in form[data-form=petEdit] [name=allergies] free-text (form in sheetHasUnsavedChanges whitelist), Esc-cancelled twice, allergy edit not saved; discard warning behaviour recorded per width below (focused-Esc form/warning counts, blur+Esc if needed, second Esc keeps warning, discardDraft closes); distinct from PR #69 allergy edit-cancel via close\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS allergy edit esc cancel')
