"""QA: pet profile edit - cancel button (✕) retry, two rounds.

Pet name edited in form[data-form=petEdit] [name=name] (whitelist form).
Cancel via sheet close button .modal-top [data-action=close] ✕ (not Esc,
not backdrop): dirty edit shows unsaved warning, ✕ again keeps single
warning, discardDraft closes; reopen (name restored proving unsaved),
rename to a different name, ✕-cancel again. Never saved.
Distinct from PR #60 single-round edit close-cancel, pet-profile
edit-Esc-retry and edit-outside-retry routes.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T07:26:00+08:00'
ORIG_NAME = 'QA原始寵物編輯關閉取消二次'
NEW_NAMES = {1: 'QA不應儲存的寵物關閉取消名稱修改一', 2: 'QA不應儲存的寵物關閉取消名稱修改二'}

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

    outcomes = []
    for attempt in (1, 2):
        form = open_pet_edit(page)
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        form.locator('[name=name]').fill(NEW_NAMES[attempt])
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        warn1 = page.locator('[data-draft-warning]').count()
        assert page.locator('form[data-form=petEdit]').count() == 1, 'dirty edit must not silently close'
        assert warn1 == 1, f'expected unsaved warning, got {warn1}'
        assert '還有未儲存的修改' in page.locator('[data-draft-warning]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-cancel-retry-{width}.png'))
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        warn2 = page.locator('[data-draft-warning]').count()
        assert warn2 == 1, f'warning must stay single, got {warn2}'
        outcomes.append((warn1, warn2))
        page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=petEdit]').count() == 0, 'discardDraft closes sheet'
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
    RESULTS.append(f'PASS width={width} pet name edit cancel-button(✕) retry x2 (different unsaved name per round; reopened restored) outcomes(warn_after_close,warn_after_close_again)={outcomes}, not saved, original kept, storage byte-identical, reload unchanged; FINDING ✕ does not silently close dirty edit, shows 還有未儲存的修改 warning both rounds, ✕ again keeps single warning, discardDraft required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA pet profile edit cancel-button (✕) retry\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:26+08:00\n'
    'record: pet QA原始寵物編輯關閉取消二次 renamed in form[data-form=petEdit] [name=name] (whitelist), guest fake data; cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop): dirty edit shows 還有未儲存的修改 warning, ✕ again keeps single warning, discardDraft closes, change not saved; reopen original proves unsaved, second round different name same result; distinct from PR #60 single-round edit-cancel, edit-Esc-retry and edit-outside-retry routes\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile edit cancel retry')
