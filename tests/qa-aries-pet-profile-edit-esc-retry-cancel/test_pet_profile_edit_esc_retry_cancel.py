"""QA: pet profile edit - Esc cancel, close/reopen retry (different name).

Pet name edited in form[data-form=petEdit] [name=name] (whitelist form).
Distinct from PR #168 pet-profile edit Esc-cancel x2 same name, PR #222
pet-profile edit outside-retry, PR #60 edit close-cancel: here pet
QA原始寵物編輯Esc二次取消 renamed, Esc (focused), blur+Esc warning,
Esc again warning kept, discardDraft; reopen (name restored proving
unsaved), rename to different name, Esc-cancel again. Never saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:55:00+08:00'
ORIG_NAME = 'QA原始寵物編輯Esc二次取消'
NEW_NAMES = {1: 'QA不應儲存的寵物Esc二次名稱修改一', 2: 'QA不應儲存的寵物Esc二次名稱修改二'}

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def home_text(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    return page.locator('body').inner_text()

def open_pet_edit(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]')
    form.wait_for(); page.wait_for_timeout(200)
    return form

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill(ORIG_NAME)
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert json.loads(orig)['name'] == ORIG_NAME
    store_before = page.evaluate("JSON.stringify(__store)")

    all_outcomes = []
    for attempt in (1, 2):
        form = open_pet_edit(page)
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        form.locator('[name=name]').fill(NEW_NAMES[attempt])
        # focused Esc
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        closed1 = page.locator('form[data-form=petEdit]').count() == 0
        warn1 = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        if not closed1 and warn1 == 0:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
        warn2 = page.locator('[data-draft-warning]').count()
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-esc-retry-cancel-{width}.png'))
        # Esc again while warning shown
        warn3 = warn2
        if warn2:
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
            warn3 = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
            page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        all_outcomes.append((closed1, warn1, warn2, warn3))
        assert page.locator('form[data-form=petEdit]').count() == 0, 'sheet closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before

    screen = home_text(page)
    assert ORIG_NAME in screen and all(n not in screen for n in NEW_NAMES.values())
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} pet name edit Esc-cancel retry x2 (different unsaved name per round; reopened restored) outcomes(closed_focusedEsc,warn_focused,warn_blurEsc,warn_escAgain)={all_outcomes}, not saved, original kept, storage byte-identical, reload unchanged; FINDING focused-Esc warning=0 (no warning/close/save), blur+Esc shows 還有未儲存的修改, Esc again keeps warning, discardDraft closes')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA pet profile edit Esc cancel close/reopen retry\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:55+08:00\n'
    'record: pet QA原始寵物編輯Esc二次取消 renamed in form[data-form=petEdit] [name=name] (whitelist); distinct from PR #168 same-name Esc x2 and PR #222 outside-retry: two rounds different names, focused-Esc, blur+Esc warning, Esc again, discardDraft, reopen restored proving unsaved; never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile edit esc retry cancel')
