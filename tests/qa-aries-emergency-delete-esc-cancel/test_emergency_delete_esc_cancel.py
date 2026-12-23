"""QA item 61: emergency-contact delete Esc cancel, second contact, twice.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #104 (back-to-list cancel) and PR #123 (elsewhere+Esc on
the starred contact): here a starred first contact plus a non-starred
second contact exist, and the SECOND contact's inline delete confirmation
([data-r17-confirm] + r17ContactDelNow) is dismissed by Esc twice
(open confirm -> Esc -> reopen -> Esc).
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
NAME2, PHONE2 = 'QA第二聯絡人Esc取消', '0912-222-222'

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

def add_contact(page, name, phone, star):
    page.locator('.modal [data-action=r17ContactEdit][data-id=""]').click()
    form = page.locator('form[data-form=r17Contact]'); form.wait_for()
    form.locator('[name=name]').fill(name)
    form.locator('[name=phone]').fill(phone)
    if star:
        form.locator('[name=star]').check()
    form.locator('button[type=submit]').click()
    page.wait_for_timeout(400)

def open_confirm_second(page):
    card = page.locator('.modal .r17-contact', has_text=NAME2)
    assert card.count() == 1, 'second contact card missing'
    assert '⭐' not in card.inner_text(), 'second contact must be non-starred'
    card.locator('[data-action=r17ContactEdit]').click()
    page.wait_for_timeout(300)
    ask = page.locator('.modal [data-action=r17ContactDelAsk]')
    assert ask.count() == 1, 'delete entry missing in contact edit'
    ask.click(); page.wait_for_timeout(300)
    assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
    confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
    assert NAME2 in confirm_text and '確定刪除' in confirm_text, confirm_text
    assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:55:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    open_contacts(page)
    add_contact(page, NAME1, PHONE1, star=True)
    add_contact(page, NAME2, PHONE2, star=False)
    modal = page.locator('.modal').inner_text()
    assert NAME1 in modal and NAME2 in modal and '⭐' in modal, modal[:1000]
    store_before = page.evaluate("JSON.stringify(__store)")
    # Esc cancel twice on the second contact's delete confirmation
    for i in (1, 2):
        open_confirm_second(page)
        if i == 1:
            page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
            page.wait_for_timeout(200)
            page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        assert page.locator('.modal [data-r17-confirm]').count() == 0, f'Esc #{i} did not dismiss delete confirmation'
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after Esc #{i}'
        open_contacts(page)
        modal = page.locator('.modal').inner_text()
        assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:55:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    open_contacts(page)
    modal = page.locator('.modal').inner_text()
    assert NAME1 in modal and NAME2 in modal and PHONE2 in modal, modal[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} second contact kept after Esc x2; storage byte-identical; both contacts present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item61 emergency contact delete Esc cancel (second contact, twice)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T11:55+08:00\n'
    'distinct from PR104 back-to-list and PR123 elsewhere+Esc starred contact: starred first + non-starred second contact, second contact delete confirmation [data-r17-confirm]+r17ContactDelNow force-asserted, Esc, reopen, Esc again\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency delete esc cancel')
