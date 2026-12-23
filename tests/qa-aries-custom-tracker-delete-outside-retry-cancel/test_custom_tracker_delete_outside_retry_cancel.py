"""QA item 118: custom tracker delete outside/backdrop retry cancel.
Distinct from custom-tracker delete-outside (weight tracker, backdrop x2
in a single round), custom-tracker delete confirm-cancel / Esc-cancel,
and items 111-117 delete-outside-retry (observation/health/diary/fund/
vaccine/deworm/routine): here a temperature tracker record
(QA體溫追蹤刪除點外二次, 38.6 度) withdraw confirmation
(form[data-form=customState]) receives TWO backdrop/outside clicks in a
row per round; the confirmation is then closed with Esc, reopened, and
the double outside click is repeated (retry round). Each outside
click's effect (confirmation dismissed?) is recorded honestly; record
must be kept (not withdrawn) and storage byte-identical, surviving
reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME, UNIT, VALUE = 'QA體溫追蹤刪除點外二次', '度', '38.6'
CLOCK = '2026-12-23T16:45:00+08:00'

def load(page):
    def route(r):
        u = r.request.url
        if u.endswith('/style.css'):
            r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
        elif u.endswith(('/backup.js', '/config.js')):
            r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
        elif u.endswith('/app.js'):
            r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
        else:
            r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
    page.route('https://pawdays.test/**', route)
    page.goto('https://pawdays.test/')
    page.wait_for_timeout(500)

def snapshot(page):
    return page.evaluate("""async()=>{await refreshCustomTrackers();const s={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);s[k]=localStorage.getItem(k)}return JSON.stringify({s,c:readCustomTrackers()})}""")

def manager(page):
    page.evaluate("customManager()")
    page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()

def open_confirm(page):
    manager(page)
    page.locator('[data-action=customHistory]').click()
    page.wait_for_timeout(700)
    assert page.locator('[data-action=customWithdrawAsk]').count() == 1
    page.locator('[data-action=customWithdrawAsk]').first.click()
    page.wait_for_timeout(600)
    f = page.locator('form[data-form=customState]')
    f.wait_for()
    t = page.locator('.modal').inner_text()
    assert '撤回這筆紀錄' in t and NAME in t, t[:800]
    assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()

def run(pw, width):
    b = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA體溫點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    manager(page)
    page.locator('[data-action=customDefine]').click()
    page.wait_for_timeout(500)
    f = page.locator('form[data-form=customDefinition]')
    f.locator('[name=custom_name]').fill(NAME)
    f.locator('[name=custom_unit]').fill(UNIT)
    f.locator('button[type=submit]').click()
    page.wait_for_timeout(800)
    assert NAME in page.locator('.modal').inner_text()
    page.locator('[data-action=customRecord]').first.click()
    page.wait_for_timeout(500)
    f = page.locator('form[data-form=customRecord]')
    f.locator('[name=custom_value]').fill(VALUE)
    f.locator('button[type=submit]').click()
    page.wait_for_timeout(800)
    t = page.locator('.modal').inner_text()
    assert NAME in t and VALUE in t, t[:1000]
    before = snapshot(page)
    rounds = []
    for rnd in (1, 2):
        open_confirm(page)
        if rnd == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-outside-retry-cancel-{width}.png'))
        dismissed = []
        for click in (1, 2):
            if page.locator('form[data-form=customState]').count() == 0:
                dismissed.append('already-closed')
                continue
            box = page.locator('.modal').bounding_box()
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(400)
            dismissed.append(page.locator('form[data-form=customState]').count() == 0)
            assert snapshot(page) == before, f'storage changed round{rnd}-backdrop{click}'
        rounds.append(dismissed)
        if page.locator('form[data-form=customState]').count():
            page.keyboard.press('Escape')
            page.wait_for_timeout(400)
        assert page.locator('form[data-form=customState]').count() == 0, f'Esc should close confirmation round{rnd}'
        assert snapshot(page) == before
        manager(page)
        page.locator('[data-action=customHistory]').click()
        page.wait_for_timeout(700)
        t = page.locator('.modal').inner_text()
        assert NAME in t and VALUE in t and '· 已撤回' not in t, t[:1200]
    page.close()
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page) == before
    manager(page)
    t = page.locator('.modal').inner_text()
    assert NAME in t and VALUE in t, t[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    b.close()
    flat = [d for r in rounds for d in r]
    if all(d is False for d in flat):
        finding = '; FINDING backdrop/outside clicks do NOT dismiss the withdraw confirmation in either round (record kept, Esc closes, reopened for retry round)'
    elif any(d is True for d in flat):
        finding = '; backdrop/outside click dismisses the withdraw confirmation in at least one click (record kept, reopened for retry round)'
    else:
        finding = '; confirmation already closed before an outside click (record kept)'
    RESULTS.append(f'PASS width={width} temperature tracker {NAME} {VALUE}{UNIT} withdraw confirm, outside/backdrop x2 per round, reopened retry round, dismissed per round={rounds}, record kept not withdrawn, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item118 custom-tracker delete outside/backdrop retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T16:45+08:00\n'
    'entry: custom tracker record withdraw confirmation form[data-form=customState], backdrop click x2 per round, Esc close, reopen confirmation and retry x2\n'
    'distinct from custom-tracker delete-outside single round, confirm-cancel, Esc-cancel, items111-117 delete-outside-retry: temperature tracker, double backdrop click + reopen retry\n'
    f'setup: single temperature tracker name={NAME} value={VALUE} unit={UNIT} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete outside retry cancel')
