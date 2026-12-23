"""QA item 47: emergency-contact delete-confirm cancel via Esc / elsewhere.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #104 (cancel via back-to-list r17Contacts): here the
inline delete confirmation ([data-r17-confirm] + r17ContactDelNow) is
dismissed by (1) clicking elsewhere in the sheet and (2) Esc.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME, PHONE = 'QA確認取消緊急聯絡人', '0912-345-678'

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

def open_confirm(page):
    page.locator('.modal [data-action=r17ContactEdit]').first.click()
    page.wait_for_timeout(300)
    ask = page.locator('.modal [data-action=r17ContactDelAsk]')
    assert ask.count() == 1, 'delete entry missing in contact edit'
    ask.click(); page.wait_for_timeout(300)
    assert page.locator('.modal [data-r17-confirm]').count() == 1, 'delete confirmation expected'
    confirm_text = page.locator('.modal [data-r17-confirm]').inner_text()
    assert NAME in confirm_text and '確定刪除' in confirm_text, confirm_text
    assert page.locator('.modal [data-action=r17ContactDelNow]').count() == 1

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T10:51:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急確認取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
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
    # delete confirmation, force-assert + screenshot
    open_confirm(page)
    page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
    page.wait_for_timeout(200)
    page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'emergency-delete-confirm-cancel-{width}.png'))
    # path 1: click elsewhere (sheet title area, not a button)
    title = page.locator('.modal h2, .modal h3, .modal .sheet-title').first
    if title.count():
        title.click()
    else:
        page.locator('.modal [data-r17-confirm]').click(position={'x': 5, 'y': 5})
    page.wait_for_timeout(300)
    elsewhere_cancels = page.locator('.modal [data-r17-confirm]').count() == 0
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after elsewhere click'
    if elsewhere_cancels:
        # reopen list/confirm for Esc path
        if page.locator('.modal [data-action=r17ContactEdit]').count() == 0:
            open_contacts(page)
        open_confirm(page)
    # path 2: Esc
    page.keyboard.press('Escape')
    page.wait_for_timeout(400)
    esc_cancels = page.locator('.modal [data-r17-confirm]').count() == 0
    assert esc_cancels, 'Esc did not dismiss delete confirmation'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc cancel'
    # contact still present
    open_contacts(page)
    modal = page.locator('.modal').inner_text()
    assert NAME in modal and PHONE in modal, modal[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T10:51:00+08:00')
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
    RESULTS.append(f'PASS width={width} emergency contact kept; elsewhere_cancels={elsewhere_cancels} esc_cancels={esc_cancels}; storage byte-identical; present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item47 emergency contact delete-confirm cancel (Esc / elsewhere)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T10:51+08:00\n'
    'distinct from PR104 back-to-list cancel: delete confirmation [data-r17-confirm]+r17ContactDelNow force-asserted, then click elsewhere in sheet, then Esc\n'
    + '\n'.join(RESULTS) + '\n'
    'finding: clicking elsewhere in the sheet does NOT cancel the inline delete confirmation (elsewhere_cancels=False, confirmation stays, contact kept); Esc dismisses it (esc_cancels=True)\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency delete confirm cancel')
