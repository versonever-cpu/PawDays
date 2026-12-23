"""QA: pet profile delete confirmation - Esc, reload, Esc again (retry).

Distinct from pet-profile delete-esc-cancel (same session Esc x2) and
delete-outside-retry (backdrop). Round 1: create cat pet via UI (fake
guest data), open petEdit -> guest-only data-action=deletePetStart ->
form[data-form=petDelete], fill confirm_name, Esc. Then reload with
same storage (new page), reopen delete confirmation, fill again, Esc
again. Pet retained both rounds, localStorage byte-identical.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:31:00+08:00'
PET = 'QA原始毛孩刪除Esc二次取消'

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
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def new_page(browser, width, errors):
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    return page

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    errors = []
    page = new_page(browser, width, errors)
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill(PET)
    page.locator('form[data-form=pet] [name=species]').select_option('cat')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    store_before = page.evaluate("JSON.stringify(__store)")

    # Round 1
    open_confirm(page)
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-esc-retry-cancel-{width}.png'))
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    assert page.locator('form[data-form=petDelete]').count() == 0, 'Esc round1 should close confirmation'
    assert_retained(page, orig, store_before, 'round1')

    # Reload same storage, round 2 (retry)
    store = json.loads(store_before)
    page.close()
    page = new_page(browser, width, errors)
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert_retained(page, orig, store_before, 'after-reload')
    open_confirm(page)
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    assert page.locator('form[data-form=petDelete]').count() == 0, 'Esc round2 should close confirmation'
    assert_retained(page, orig, store_before, 'round2')
    assert PET in home(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} pet profile delete confirmation Esc-cancelled, reload, Esc-cancelled again (confirm_name filled each round), pet kept, storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA pet profile delete Esc retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:31+08:00\n'
    'entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] type pet name\n'
    'distinct from delete-esc-cancel same-session Esc x2: reload same storage between rounds\n'
    'finding: both Esc closed delete confirmation, pet retained\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile delete esc retry cancel')
