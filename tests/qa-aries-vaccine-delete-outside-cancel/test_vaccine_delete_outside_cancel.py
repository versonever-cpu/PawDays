"""QA item 69: cat triple vaccine delete tap-outside cancel x2 keeps record.
Distinct from PR98 (combined vaccine single Esc), PR117 (vaccine 5s
auto-cancel + one tap-elsewhere) and PR131 (rabies Esc x2): here a cat
triple vaccine record (health_records kind=vaccine, note
'QA貓三合一疫苗點外取消不刪除') armed two-tap confirm
(data-action=recordDelete data-table=health_records in healthEdit sheet)
is cancelled by tapping elsewhere twice (arm -> tap modal title -> re-arm
-> tap elsewhere again). Both must disarm, restore label, keep record and
localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE, DATE = 'QA貓三合一疫苗點外取消不刪除', '2026-12-20'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health_screen(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def assert_armed(btn):
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T12:30:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA貓三合一疫苗刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('vaccine')
    form.locator('[name=occurred_on]').fill(DATE)
    form.locator('[name=note]').fill(NOTE)
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert rec.get('kind') == 'vaccine' and rec.get('note') == NOTE and rec.get('occurred_on') == DATE, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert NOTE in screen and '12/20' in screen, screen[:1000]
    page.locator('[data-action=editHealth]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=healthEdit]')
    assert form.locator('[name=kind]').input_value() == 'vaccine'
    assert form.locator('[name=note]').input_value() == NOTE
    btn = page.locator('[data-action=recordDelete][data-table=health_records]')
    assert btn.count() == 1, 'recordDelete button expected in healthEdit sheet'
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    # tap-outside cancel x2: arm -> tap modal title -> re-arm -> tap title again
    for i in (1, 2):
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        if i == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'vaccine-delete-outside-cancel-{width}.png'))
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
    assert page.evaluate("(meta.state.health_records||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=healthEdit]').count() == 0
    screen = health_screen(page)
    assert NOTE in screen and '12/20' in screen
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T12:30:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
    screen = health_screen(page)
    assert NOTE in screen and '12/20' in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} cat triple vaccine {DATE} delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item69 vaccine delete tap-outside cancel x2 (cat triple vaccine)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed 2026-12-23T12:30+08:00\n'
    'record: health_records kind=vaccine occurred_on=2026-12-20 note QA貓三合一疫苗點外取消不刪除\n'
    'confirm entry: two-tap arm inside healthEdit sheet (data-action=recordDelete data-table=health_records); armed state force-asserted and screenshotted; tap-outside = modal title, twice (arm->outside->re-arm->outside)\n'
    'distinct: PR98 combined single Esc; PR117 5s auto-cancel + one tap-elsewhere; PR131 rabies Esc x2\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine delete outside cancel')
