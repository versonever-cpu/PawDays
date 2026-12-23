"""QA: custom sleep-tracker record withdraw - close-button (✕) cancel-retry.
Round 1: open withdraw confirmation, press sheet close button ✕
(.modal-top [data-action=close], not Esc, not backdrop). Then reload
(new page, same context/storage), round 2 (retry): reopen withdraw
confirmation, ✕ again. Record must be kept (not withdrawn) both rounds.
Distinct from custom-tracker delete Esc-retry (Esc route) and
delete-outside-retry (backdrop route): here tracker
QA原始睡眠追蹤刪除關閉取消二次, record 6.5 小時, ✕ route with a reload
between rounds proving persistence.
Fake data, guest. Storage byte-identical, reload unchanged.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit NOT verified (binary unavailable)."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T07:44:00+08:00'
NAME='QA原始睡眠追蹤刪除關閉取消二次'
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
    assert '撤回這筆紀錄' in t and NAME in t, t[:800]
    assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()
def cancel_round(page,before,label,width=None,screenshot=False):
    open_confirm(page)
    if screenshot:
        (HERE/'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE/'evidence'/f'custom-tracker-delete-cancel-retry-{width}.png'))
    x_btn=page.locator('.modal-top [data-action=close]')
    assert x_btn.count()>=1, '✕ close button should exist on confirmation sheet'
    x_btn.last.click(); page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count()==0, f'{label}: ✕ should close confirm'
    assert snapshot(page)==before, f'storage changed {label}'
def run(pw,width):
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    errors=[]
    def new_page():
        p=ctx.new_page(); p.clock.set_fixed_time(CLOCK)
        p.on('pageerror',lambda e:errors.append(str(e))); load(p); return p
    page=new_page()
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA追蹤刪除關閉二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    manager(page)
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    f=page.locator('form[data-form=customDefinition]')
    f.locator('[name=custom_name]').fill(NAME); f.locator('[name=custom_unit]').fill('小時')
    f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert NAME in page.locator('.modal').inner_text()
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    f=page.locator('form[data-form=customRecord]'); f.locator('[name=custom_value]').fill('6.5')
    f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    t=page.locator('.modal').inner_text(); assert NAME in t and '6.5' in t, t[:1000]
    before=snapshot(page)
    # round 1: withdraw confirmation -> ✕
    cancel_round(page,before,'round1',width=width,screenshot=True)
    # reload between rounds
    page.close(); page=new_page()
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page)==before, 'storage changed after reload'
    # round 2 (retry): reopen withdraw confirmation -> ✕ again
    cancel_round(page,before,'round2-retry')
    manager(page); page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    t=page.locator('.modal').inner_text()
    assert NAME in t and '6.5' in t and '· 已撤回' not in t, t[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    b.close()
    RESULTS.append(f'PASS width={width} sleep tracker {NAME} 6.5h withdraw cancel-button(✕)-retry (round1 ✕, reload, round2 ✕), record kept not withdrawn, storage byte-identical')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text(
 'PawDays QA custom-tracker delete cancel-button (✕) retry (sleep tracker)\n'
 'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
 'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:44+08:00\n'
 f'path: {NAME} 6.5小時 record withdraw confirm form[data-form=customState]; round1 ✕ (.modal-top [data-action=close], not Esc/backdrop) closes confirm, reload (new page same context), round2 reopen+✕; record kept, not withdrawn\n'
 'finding: ✕ closes withdraw confirmation both rounds without deleting/withdrawing; record retained\n'
 'distinct from delete Esc-retry (Esc) / delete-outside-retry (backdrop): ✕ route with reload between rounds\n'
 +'\n'.join(RESULTS)+'\n'
 'WebKit: NOT_RUN (binary unavailable in this environment)\n'
 'Cloud save / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete cancel retry')
