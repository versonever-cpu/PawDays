"""QA: cat pet profile delete confirmation - Esc cancel twice.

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
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T12:04:00+08:00'
PET = 'QA貓咪Esc取消'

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
    assert page.evaluate("meta.state.pets[0].species") == 'cat', label
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, f'{label}: pet changed/deleted'
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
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

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA cat pet profile delete Esc cancel x2\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T12:04+08:00\n'
    'entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] type pet name (cloud: not offered, PD-21-04 note)\n'
    'distinct from PR #106 cancel-button and PR #125 Esc/backdrop: cat species=cat profile, Esc twice with confirm_name filled\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS cat pet profile delete esc cancel')
