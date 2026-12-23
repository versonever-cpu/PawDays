"""QA: allergy edit - outside/backdrop click cancel x2 (item 110).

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
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T16:02:00+08:00'
PET_NAME = 'QA過敏編輯點外取消'
ORIG = 'QA原始過敏雞肉編輯點外取消'
NEW = 'QA不應儲存的過敏點外文字修改'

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

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA allergy edit outside/backdrop cancel x2 (item 110)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T16:02+08:00\n'
    'record: allergy text QA原始過敏雞肉編輯點外取消 edited to QA不應儲存的過敏點外文字修改 in form[data-form=petEdit] [name=allergies] free-text (form in sheetHasUnsavedChanges whitelist); distinct from PR #170 allergy edit Esc-cancel, PR #171-#185 edit backdrop x2 series, PR #69 allergy edit-cancel via close and PR #108 allergy delete-cancel: text changed then backdrop clicked twice per round, two rounds, outcomes recorded honestly in PASS lines; changed text never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS allergy edit outside cancel')
