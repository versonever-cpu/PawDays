"""QA: allergy delete-cancel.

Finding on baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e:
allergies is a free-text field (name=allergies, pet.allergies) inside the
shared pet profile edit form (form[data-form=petEdit]); there is NO
allergy-specific delete entry/button/confirmation. The only delete action
in that modal is deletePetStart (whole-pet deletion, guest-only), which
does not delete the allergy text alone. The closest removal path is
clearing the allergies field and saving.

This test force-asserts that absence, then exercises the closest
cancel path: clear the allergies field in petEdit, close, discard the
unsaved change, and assert the allergy text is retained on screen
(emergency card), in storage (byte-identical), and after a same-storage
reload. Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG = '雞肉（嚴重）'
CLOCK = '2026-12-23T09:36:00+08:00'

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

def open_profile(page):
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]'); form.wait_for()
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
    page.locator('form[data-form=pet] [name=name]').fill('QA過敏刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    form = open_profile(page)
    assert form.locator('[name=allergies]').count() == 1, 'allergies field missing'
    show_allergies(form, page)
    form.locator('[name=allergies]').fill(ORIG)
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("meta.state.pets[0].allergies==='%s'" % ORIG)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert json.loads(orig)['allergies'] == ORIG
    store_before = page.evaluate("JSON.stringify(__store)")
    card = emergency_card(page)
    assert ORIG in card, card[:1000]
    # Open edit: force-assert no allergy-specific delete UI.
    page.locator('.modal [data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]'); form.wait_for()
    show_allergies(form, page)
    assert form.locator('[name=allergies]').input_value() == ORIG
    modal = page.locator('.modal')
    assert modal.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete in petEdit modal'
    delete_actions = page.evaluate(
        "[...document.querySelectorAll('.modal [data-action]')]"
        ".map(e=>e.dataset.action).filter(a=>/elete/i.test(a))")
    assert set(delete_actions) <= {'deletePetStart'}, f'unexpected delete actions: {delete_actions}'
    # Closest removal path: clear the field, then cancel via close + discard.
    form.locator('[name=allergies]').fill('')
    assert form.locator('[name=allergies]').input_value() == ''
    form.locator('[name=allergies]').scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path=str(HERE / 'evidence' / f'allergy-delete-cancel-{width}.png'))
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=petEdit]').count() == 0, 'modal should be closed'
    assert page.evaluate("meta.state.pets[0].allergies") == ORIG, 'allergies deleted after cancel'
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'pet changed after cancel'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    card = emergency_card(page)
    assert ORIG in card, card[:1000]
    # Reload same storage (simulation, not a full restart).
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("meta.state.pets[0].allergies") == ORIG
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig, 'pet changed after reload'
    card = emergency_card(page)
    assert ORIG in card, card[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} no allergy-specific delete entry (petEdit free-text only; sole delete action deletePetStart=whole pet); clear-field then discard-cancel: allergies retained, storage byte-identical, reload unchanged')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA allergy delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:36+08:00\n'
    'finding: NO allergy-specific delete entry on baseline; allergies is free-text name=allergies in shared petEdit form, '
    'no recordDelete, sole delete action in modal is deletePetStart (whole-pet, guest-only); '
    'closest removal path is clearing the field and saving (no delete confirmation)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS allergy delete cancel (no delete entry; clear-cancel preserves allergies)')
