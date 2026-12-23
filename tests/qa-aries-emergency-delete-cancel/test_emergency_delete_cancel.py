"""QA item 28: emergency-contact delete-cancel keeps the contact.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Entry found: care toolbox -> 醫院與常用電話 (r17Contacts) -> edit a
starred (⭐ 緊急時優先) contact -> 「刪除這個聯絡人」
(data-action=r17ContactDelAsk) -> inline confirmation
([data-r17-confirm] + data-action=r17ContactDelNow). There is no
explicit 取消 button; cancel = 「回聯絡人清單」 (data-action=r17Contacts).
Note: the pet-profile emergency fields (em_contact_name/phone) have no
delete button of their own; removal there is clear-fields + save.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME, PHONE = 'QA緊急聯絡人', '0912-345-678'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def open_contacts(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=r17Tools]').first
    if btn.count() and btn.is_visible():
        btn.click(); page.wait_for_timeout(300)
        page.locator('.modal [data-action=r17Contacts]').first.click()
    else:
        page.evaluate("r17ContactsSheet()")
    page.wait_for_timeout(300)
    assert '醫院與常用電話' in page.locator('.modal').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:17:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # profile emergency fields: record that no dedicated delete button exists
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]'); form.wait_for()
    assert form.locator('[name=em_contact_name]').count(), 'emergency field missing'
    assert form.locator('[data-action*=Del],[data-action*=del]').count() == 0, \
        'unexpected delete button inside petEdit form'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    # create starred emergency contact via contacts UI
    open_contacts(page)
    page.locator('.modal [data-action=r17ContactEdit][data-id=""]').click()
    form = page.locator('form[data-form=r17Contact]'); form.wait_for()
    form.locator('[name=name]').fill(NAME)
    form.locator('[name=phone]').fill(PHONE)
    form.locator('[name=star]').check()
    form.locator('button[type=submit]').click()
    page.wait_for_timeout(400)
    modal = page.locator('.modal').inner_text()
    assert NAME in modal and '⭐' in modal, modal[:1000]
    store_before = page.evaluate("JSON.stringify(__store)")
    # open edit, ask delete, force-assert confirmation, then cancel (back)
    page.locator('.modal [data-action=r17ContactEdit]').first.click()
    page.wait_for_timeout(300)
    ask = page.locator('.modal [data-action=r17ContactDelAsk]')
    assert ask.count() == 1, 'delete entry missing in contact edit'
    ask.click(); page.wait_for_timeout(300)
    assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
    confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
    assert NAME in confirm_text and '確定刪除' in confirm_text, confirm_text
    assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1
    page.locator('.modal [data-action=r17Contacts]').first.click()  # cancel path
    page.wait_for_timeout(300)
    modal = page.locator('.modal').inner_text()
    assert NAME in modal and PHONE in modal, modal[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    # reload with same storage (simulation)
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:17:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    open_contacts(page)
    modal = page.locator('.modal').inner_text()
    assert NAME in modal and PHONE in modal, modal[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} starred emergency contact kept after delete-confirm cancel (back to list); storage byte-identical; present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item28 emergency contact delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:17+08:00\n'
    'delete entry: toolbox r17Contacts -> edit starred contact -> r17ContactDelAsk -> [data-r17-confirm]+r17ContactDelNow; no explicit cancel button, cancel via r17Contacts back-to-list\n'
    'finding: pet-profile emergency fields (em_contact_name/phone) have no delete button; removal is clear-fields + save (asserted no Del action in petEdit form)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency delete cancel')
