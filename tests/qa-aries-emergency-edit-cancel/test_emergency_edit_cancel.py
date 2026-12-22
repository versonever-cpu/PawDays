"""QA: editing emergency contact (name + phone in pet profile emergency
fields) then cancelling (closing modal and discarding) must keep the
emergency card showing the original contact, localStorage byte-identical,
and original contact after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_NAME, ORIG_PHONE = 'QA原始聯絡人', '0912-345-678'  # app auto-formats phone on save
NEW_NAME, NEW_PHONE = '改名不應保存', '0999888777'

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

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:37:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # fill emergency contact via pet profile edit and save
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]'); form.wait_for()
    assert form.locator('[name=em_contact_name]').count(), 'emergency contact field missing'
    if not form.locator('[name=em_contact_name]').is_visible():
        form.locator('details.profile-group summary').filter(has_text='緊急').first.click()
        page.wait_for_timeout(200)
    form.locator('[name=em_contact_name]').fill(ORIG_NAME)
    form.locator('[name=em_contact_phone]').fill('0912345678')
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("meta.state.pets[0].profile_details?.emergency?.contact_name==='%s'" % ORIG_NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    rec = json.loads(orig)
    assert rec['profile_details']['emergency']['contact_phone'] == ORIG_PHONE, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    card = emergency_card(page)
    assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
    # edit emergency contact from card, then cancel/discard
    page.locator('.modal [data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]'); form.wait_for()
    assert form.locator('[name=em_contact_name]').input_value() == ORIG_NAME
    assert form.locator('[name=em_contact_phone]').input_value() == ORIG_PHONE
    form.locator('[name=em_contact_name]').fill(NEW_NAME)
    form.locator('[name=em_contact_phone]').fill(NEW_PHONE)
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=petEdit]').count() == 0
    after = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert after == orig, f'pet changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    card = emergency_card(page)
    assert ORIG_NAME in card and ORIG_PHONE in card, card[:1000]
    assert NEW_NAME not in card and NEW_PHONE not in card, card[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'emergency-edit-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:37:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
    card = emergency_card(page)
    assert ORIG_NAME in card and ORIG_PHONE in card and NEW_NAME not in card, card[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} emergency contact unchanged on card after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA emergency contact edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:37+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency edit cancel')
