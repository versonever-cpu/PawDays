"""QA: custom weight-tracker record withdraw - backdrop (outside) click twice.
Distinct from PR #101 (close-X), PR #120 (Esc/backdrop once on two
confirmations) and PR #134 (sleep tracker Esc x2): this item uses a
weight tracker (QA體重追蹤, 5.2 公斤) and clicks the backdrop outside
the withdraw confirmation twice, recording the actual outcome honestly.
FINDING (expected, baseline): backdrop action is a no-op
(handleAction 'backdrop' returns), so neither outside click dismisses
the confirmation; the record is kept and Esc then closes.
Fake data, guest. Storage byte-identical, reload unchanged.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit NOT verified."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-23T12:45:00+08:00'
def load(page):
    def route(r):
        u=r.request.url
        if u.endswith('/style.css'): r.fulfill(content_type='text/css',body=(ROOT/'style.css').read_text())
        elif u.endswith(('/backup.js','/config.js')): r.fulfill(content_type='text/javascript',body='window.PAWDAYS_CONFIG={}')
        elif u.endswith('/app.js'): r.fulfill(content_type='text/javascript',body=(ROOT/'app.js').read_text())
        else: r.fulfill(content_type='text/html',body=(ROOT/'index.html').read_text().replace('<script type="module" src="app.js">','<script src="app.js">'))
    page.route('https://pawdays.test/**',route); page.goto('https://pawdays.test/'); page.wait_for_timeout(500)
def snapshot(page):
    return page.evaluate("""async()=>{await refreshCustomTrackers();const s={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);s[k]=localStorage.getItem(k)}return JSON.stringify({s,c:readCustomTrackers()})}""")
def manager(page):
    page.evaluate("customManager()"); page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()
def open_confirm(page):
    manager(page)
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    assert page.locator('[data-action=customWithdrawAsk]').count()==1
    page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
    f=page.locator('form[data-form=customState]'); f.wait_for()
    t=page.locator('.modal').inner_text()
    assert '撤回這筆紀錄' in t and 'QA體重追蹤' in t, t[:800]
    assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()
def run(pw,width):
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA體重點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    manager(page)
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    f=page.locator('form[data-form=customDefinition]')
    f.locator('[name=custom_name]').fill('QA體重追蹤'); f.locator('[name=custom_unit]').fill('公斤')
    f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert 'QA體重追蹤' in page.locator('.modal').inner_text()
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    f=page.locator('form[data-form=customRecord]'); f.locator('[name=custom_value]').fill('5.2')
    f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    t=page.locator('.modal').inner_text(); assert 'QA體重追蹤' in t and '5.2' in t, t[:1000]
    before=snapshot(page)
    open_confirm(page)
    page.screenshot(path=str(HERE/'evidence'/f'custom-tracker-delete-outside-cancel-{width}.png'))
    dismissed=[]
    for i in (1,2):
        box=page.locator('.modal').bounding_box()
        page.mouse.click(width//2, max(5,int(box['y'])-40)); page.wait_for_timeout(400)
        dismissed.append(page.locator('form[data-form=customState]').count()==0)
        assert snapshot(page)==before, f'storage changed backdrop{i}'
    assert dismissed==[False,False], f'backdrop outcome changed: dismissed={dismissed}'
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count()==0, 'Esc should close after backdrop no-op'
    assert snapshot(page)==before
    manager(page); page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    t=page.locator('.modal').inner_text()
    assert 'QA體重追蹤' in t and '5.2' in t and '· 已撤回' not in t, t[:1200]
    page.close(); page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page)==before
    manager(page); t=page.locator('.modal').inner_text()
    assert 'QA體重追蹤' in t and '5.2' in t, t[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    b.close()
    RESULTS.append(f'PASS width={width} weight tracker withdraw backdrop-click x2 dismissed=[False, False] (FINDING outside click does NOT dismiss), record kept, Esc then closes, storage byte-identical, present after reload')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text(
 'PawDays QA custom-tracker delete outside (backdrop) cancel (weight tracker)\n'
 'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
 'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T12:45+08:00\n'
 'path: QA體重追蹤 5.2公斤 record withdraw confirm form[data-form=customState], backdrop click twice\n'
 'FINDING: both outside clicks did NOT dismiss the confirmation (dismissed=[False, False]); record kept, Esc then closes\n'
 'distinct from PR #101 close-X, PR #120 Esc/backdrop two confirmations, PR #134 sleep tracker Esc x2\n'
 +'\n'.join(RESULTS)+'\n'
 'WebKit: NOT_RUN (binary unavailable in this environment)\n'
 'Cloud save / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete outside cancel')
