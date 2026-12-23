"""QA: dog pet profile delete confirmation - outside/backdrop click x2.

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
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T13:08:00+08:00'
PET = 'QA狗狗點外取消'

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
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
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

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA dog pet profile delete outside/backdrop cancel x2\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T13:08+08:00\n'
    'entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] type pet name (cloud: not offered, PD-21-04 note), backdrop click x2\n'
    'distinct from PR #106 cancel-button, PR #125 Esc/single-backdrop, PR #139 cat Esc x2: dog species=dog profile, confirm_name filled, outside click x2 recorded as-is\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS dog pet profile delete outside cancel')
