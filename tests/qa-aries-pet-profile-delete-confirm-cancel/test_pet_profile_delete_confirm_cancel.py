"""QA: pet profile delete confirmation - Esc / backdrop paths.

Distinct from PR #106 which cancels via the cancel button
(data-action=close in form[data-form=petDelete]). This item verifies
the other two dismissal paths on the same confirmation modal
(guest-only data-action=deletePetStart in petEdit modal ->
form[data-form=petDelete], type pet name to confirm; cloud delete
not offered, PD-21-04):
  1. Esc key (confirm_name filled) -> confirmation closes, pet kept.
  2. Click outside the modal (backdrop) -> FINDING: backdrop action
     is a no-op in baseline (handleAction 'backdrop' returns), so the
     confirmation stays open and the pet is retained; Esc then
     closes it. Recorded honestly, not asserted as a cancel.
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T11:02:00+08:00'
PET = 'QA確認取消毛孩'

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
    assert '無法復原' in page.locator('.modal').inner_text()
    form.locator('[name=confirm_name]').fill(PET)
    return form

def assert_retained(page, orig, store_before, label):
    assert page.evaluate("meta.state.pets.length") == 1, label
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
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    store_before = page.evaluate("JSON.stringify(__store)")

    # Path 1: Esc cancels the confirmation (confirm_name already filled).
    open_confirm(page)
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-confirm-cancel-{width}.png'))
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=petDelete]').count() == 0, 'Esc should close confirmation'
    assert_retained(page, orig, store_before, 'esc')

    # Path 2: click outside modal (backdrop). Baseline finding:
    # backdrop does not dismiss; confirmation stays, pet retained.
    open_confirm(page)
    box = page.locator('.modal').bounding_box()
    assert box, 'modal bounding box'
    page.mouse.click(width // 2, max(5, int(box['y']) - 40))
    page.wait_for_timeout(300)
    backdrop_dismissed = page.locator('form[data-form=petDelete]').count() == 0
    assert not backdrop_dismissed, 'backdrop unexpectedly dismissed (baseline finding changed)'
    assert_retained(page, orig, store_before, 'backdrop')
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=petDelete]').count() == 0
    assert_retained(page, orig, store_before, 'backdrop+esc')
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
    RESULTS.append(f'PASS width={width} Esc cancels pet-delete confirmation (confirm_name filled), pet kept, storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss confirmation (pet kept, Esc then closes)')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA pet profile delete-confirm cancel (Esc / backdrop paths)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T11:02+08:00\n'
    'entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] type pet name (cloud: not offered, PD-21-04 note)\n'
    'distinct from PR #106 cancel-button path: this item uses Esc and backdrop click, confirm_name filled\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile delete confirm cancel')
