"""QA: emergency-contact delete Esc retry cancel.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from emergency delete-esc-cancel (Esc twice in one session,
reopen contacts between) and delete-outside-retry (backdrop x2):
here a starred first contact plus a non-starred second contact; the
second contact's inline delete confirmation ([data-r17-confirm] +
r17ContactDelNow) is dismissed by Esc in round 1, the page is then
RELOADED with the same storage, contacts and confirmation reopened,
and Esc pressed again (retry round). Both contacts kept, storage
byte-identical, surviving a further reload.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
NAME2, PHONE2 = 'QA第二聯絡人Esc二次取消', '0912-444-444'
CLOCK = '2026-12-24T01:23:00+08:00'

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

def assert_contacts(page, label):
    open_contacts(page)
    modal = page.locator('.modal').inner_text()
    assert NAME1 in modal and NAME2 in modal and PHONE2 in modal and '⭐' in modal, (label, modal[:1000])

def open_confirm(page):
    card = page.locator('.modal .r17-contact', has_text=NAME2)
    assert card.count() == 1, 'non-starred contact card missing'
    assert '⭐' not in card.inner_text(), 'target contact must be non-starred'
    card.locator('[data-action=r17ContactEdit]').click()
    page.wait_for_timeout(300)
    ask = page.locator('.modal [data-action=r17ContactDelAsk]')
    assert ask.count() == 1, 'delete entry missing in contact edit'
    ask.click(); page.wait_for_timeout(300)
    assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
    confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
    assert NAME2 in confirm_text and '確定刪除' in confirm_text, confirm_text
    assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

def new_page(browser, width, errors):
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    return page

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    errors = []
    page = new_page(browser, width, errors)
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    open_contacts(page)
    add_contact(page, NAME1, PHONE1, star=True)
    add_contact(page, NAME2, PHONE2, star=False)
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_contacts(page, 'before')
    sheet_open_after_esc = []
    for rnd in (1, 2):
        if rnd == 2:
            # Reload with same storage before the retry round.
            page.close()
            page = new_page(browser, width, errors)
            load(page, json.loads(store_before))
            page.wait_for_function('meta.state.pets.length===1')
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed on reload before retry'
            assert_contacts(page, 'retry reopen')
        open_confirm(page)
        if rnd == 1:
            page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
            page.wait_for_timeout(200)
            page.screenshot(path=str(HERE / 'evidence' / f'emergency-delete-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        assert page.locator('.modal [data-r17-confirm]').count() == 0, f'Esc round{rnd} did not dismiss delete confirmation'
        sheet_open_after_esc.append(page.locator('.modal').count() > 0)
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after Esc round{rnd}'
        assert_contacts(page, f'after round{rnd}')
    # Final reload check.
    page.close()
    page = new_page(browser, width, errors)
    load(page, json.loads(store_before))
    page.wait_for_function('meta.state.pets.length===1')
    assert_contacts(page, 'after final reload')
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after final reload'
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} non-starred contact {NAME2} inline delete confirm Esc round1, reload same storage, reopen confirm Esc round2 (retry), sheet_open_after_esc={sheet_open_after_esc}, both contacts kept, storage byte-identical, present after final reload; FINDING both Esc dismiss the inline delete confirmation, contact retained not deleted')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA emergency contact delete Esc retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:23+08:00\n'
    'entry: non-starred second contact inline delete confirmation [data-r17-confirm]+r17ContactDelNow force-asserted, Esc round1, reload same storage, reopen contacts+confirmation, Esc round2 retry\n'
    'distinct from emergency delete-esc-cancel (Esc x2 same session) and delete-outside-retry (backdrop x2): reload between Esc rounds\n'
    f'setup: starred {NAME1} {PHONE1} + non-starred {NAME2} {PHONE2} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency delete esc retry cancel')
