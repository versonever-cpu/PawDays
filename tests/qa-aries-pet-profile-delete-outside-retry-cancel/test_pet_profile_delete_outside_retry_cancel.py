"""QA item 123: pet profile delete outside/backdrop retry cancel.

Distinct from pet-profile delete outside-cancel (dog, single backdrop
click per reopen), delete confirm-cancel / Esc-cancel, pet-profile
edit outside/Esc-cancel, and items 111-122 delete-outside-retry:
here a cat profile (QA貓咪刪除點外二次取消, species=cat) opens the
guest-only delete confirmation (data-action=deletePetStart in petEdit
modal -> form[data-form=petDelete], type pet name to confirm; cloud
delete not offered, PD-21-04), fills confirm_name, then receives TWO
backdrop/outside clicks in a row; the confirmation is closed (Esc if
still open), reopened and refilled, and the double backdrop click is
repeated (retry round). Each click's effect (confirm form still
open?) is recorded honestly; pet must be retained, localStorage
byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T17:20:00+08:00'
PET = 'QA貓咪刪除點外二次取消'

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

    rounds = []
    for rnd in (1, 2):
        open_confirm(page)
        if rnd == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-delete-outside-retry-cancel-{width}.png'))
        outcomes = []
        for click in (1, 2):
            if page.locator('form[data-form=petDelete]').count() == 0:
                outcomes.append('already-closed'); continue
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            still_open = page.locator('form[data-form=petDelete]').count() > 0
            outcomes.append(still_open)
            assert_retained(page, orig, store_before, f'round{rnd}-backdrop{click}')
        rounds.append(outcomes)
        if page.locator('form[data-form=petDelete]').count():
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=petDelete]').count() == 0, f'Esc after round{rnd} backdrop x2 should close'
        close_modals(page)
        assert_retained(page, orig, store_before, f'round{rnd}-closed')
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
    flat = [o for r in rounds for o in r]
    if all(o is True for o in flat):
        finding = '; FINDING backdrop/outside click x2 per round does NOT dismiss delete confirmation modal in either round (pet kept, Esc required to close, reopened retry same)'
    elif any(o == 'already-closed' or o is False for o in flat):
        finding = '; backdrop click dismisses the delete confirmation in at least one click (pet kept, reopened for retry round)'
    else:
        finding = '; backdrop outcomes mixed (pet kept, reopened for retry round)'
    RESULTS.append(f'PASS width={width} cat pet {PET} delete confirm (confirm_name filled) backdrop/outside x2 per round, reopened retry round, confirm-still-open per round={rounds}, pet kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item123 pet profile delete outside/backdrop retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T17:20+08:00\n'
    'entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] type pet name (cloud: not offered, PD-21-04 note), backdrop click x2 per round, close, reopen confirm, refill and retry x2\n'
    'distinct from pet-profile delete outside-cancel (dog, single backdrop per reopen), confirm-cancel, Esc-cancel, edit outside/Esc-cancel, items111-122 delete-outside-retry: cat profile, double backdrop click + reopen retry\n'
    f'setup: single cat pet name={PET} species=cat (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile delete outside retry cancel')
