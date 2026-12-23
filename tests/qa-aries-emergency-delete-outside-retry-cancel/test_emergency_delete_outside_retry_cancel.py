"""QA item 121: emergency-contact delete outside/backdrop retry cancel.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from item 75 emergency delete-outside (sheet-title click x2,
reopen only if dismissed, Esc cleanup), emergency delete
confirm-cancel / Esc-cancel, and items 111-120 delete-outside-retry:
here a starred first contact plus a non-starred second contact; the
second contact's inline delete confirmation ([data-r17-confirm] +
r17ContactDelNow) receives TWO backdrop/outside clicks in a row per
round; the sheet is then closed, contacts reopened, confirmation
reopened, and the double backdrop click repeated (retry round).
Each click's effect (confirm open?, sheet open?) recorded honestly;
both contacts must be kept and storage byte-identical, surviving
reload. Chromium 390/320. WebKit/cloud/real device: NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME1, PHONE1 = 'QA第一緊急聯絡人', '0912-111-111'
NAME2, PHONE2 = 'QA非星號點外二次取消', '0912-333-333'
CLOCK = '2026-12-23T17:08:00+08:00'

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

def close_sheet(page):
    # Close whatever sheet is open: Esc first (known to dismiss the
    # inline confirm), then close button if a sheet remains.
    for _ in range(3):
        if page.locator('.modal').count() == 0:
            return
        page.keyboard.press('Escape'); page.wait_for_timeout(400)
        if page.locator('.modal').count() and page.locator('.modal [data-action=close]').count():
            try:
                page.locator('.modal [data-action=close]').first.click(timeout=1000)
                page.wait_for_timeout(300)
            except Exception:
                pass

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA緊急點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    open_contacts(page)
    add_contact(page, NAME1, PHONE1, star=True)
    add_contact(page, NAME2, PHONE2, star=False)
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_contacts(page, 'before')
    rounds = []
    for rnd in (1, 2):
        if page.locator('.modal .r17-contact', has_text=NAME2).count() == 0:
            assert_contacts(page, f'round{rnd} reopen')
        open_confirm(page)
        if rnd == 1:
            page.evaluate("document.querySelector('[data-r17-confirm]').scrollIntoView({block:'center'})")
            page.wait_for_timeout(200)
            page.screenshot(path=str(HERE / 'evidence' / f'emergency-delete-outside-retry-cancel-{width}.png'))
        outcomes = []
        for click in (1, 2):
            if page.locator('.modal').count() == 0:
                outcomes.append('already-closed'); continue
            box = page.locator('.modal').bounding_box()
            y = max(5, int(box['y']) - 40) if box and box['y'] > 45 else 5
            page.mouse.click(width // 2, y)
            page.wait_for_timeout(400)
            sheet_open = page.locator('.modal').count() > 0
            confirm_open = sheet_open and page.locator('.modal [data-r17-confirm]').count() > 0
            outcomes.append((confirm_open, sheet_open))
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
        rounds.append(outcomes)
        close_sheet(page)
        assert page.locator('.modal [data-r17-confirm]').count() == 0, f'confirm still open after close round{rnd}'
        assert page.evaluate("JSON.stringify(__store)") == store_before
        assert_contacts(page, f'after round{rnd}')
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert_contacts(page, 'after reload')
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after reload'
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for r in rounds for o in r]
    if all(o == (True, True) for o in flat):
        finding = '; FINDING backdrop/outside click does NOT cancel the inline delete confirmation in either click of either round (confirm stays open, sheet stays open, contact kept); Esc/close required'
    elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[1]) for o in flat):
        finding = '; backdrop click closes the sheet in at least one click (contact kept, reopened for retry round)'
    elif any(isinstance(o, tuple) and not o[0] for o in flat):
        finding = '; backdrop click dismisses the inline confirmation in at least one click, sheet stays open (contact kept, reopened for retry round)'
    else:
        finding = '; backdrop outcomes mixed (contact kept, reopened for retry round)'
    RESULTS.append(f'PASS width={width} non-starred contact {NAME2} inline delete confirm, backdrop/outside x2 per round, close+reopen retry round, (confirm_open,sheet_open) per round={rounds}, both contacts kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item121 emergency contact delete outside/backdrop retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T17:08+08:00\n'
    'entry: non-starred second contact inline delete confirmation [data-r17-confirm]+r17ContactDelNow force-asserted, backdrop/outside click x2 per round, close sheet, reopen contacts+confirmation, retry x2\n'
    'distinct from item75 sheet-title click x2, emergency confirm-cancel/Esc-cancel, items111-120 delete-outside-retry: true backdrop double click + close/reopen retry\n'
    f'setup: starred {NAME1} {PHONE1} + non-starred {NAME2} {PHONE2} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS emergency delete outside retry cancel')
