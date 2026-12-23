"""QA: custom sleep-tracker record withdraw - Esc retry cancel.
Round 1: open withdraw confirmation, Esc. Then reload (new page, same
context/storage), round 2 (retry): reopen withdraw confirmation, Esc
again. Record must be kept (not withdrawn) both rounds.
Distinct from PR #134 custom-tracker delete Esc x2 in same session
(QA睡眠追蹤 7.5h): here tracker QA原始睡眠追蹤刪除Esc二次取消, record
6.5 小時, with a reload between rounds proving persistence.
Fake data, guest. Storage byte-identical, reload unchanged.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit NOT verified (binary unavailable)."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T01:16:00+08:00'
NAME='QA原始睡眠追蹤刪除Esc二次取消'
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
def run(pw,width):
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    errors=[]
    def new_page():
        p=ctx.new_page(); p.clock.set_fixed_time(CLOCK)
        p.on('pageerror',lambda e:errors.append(str(e))); load(p); return p
    page=new_page()
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA追蹤刪除Esc二次取消')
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
    # round 1
    open_confirm(page)
    page.screenshot(path=str(HERE/'evidence'/f'custom-tracker-delete-esc-retry-cancel-{width}.png'))
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count()==0, 'Esc round1 should close confirm'
    assert snapshot(page)==before, 'storage changed round1'
    # reload between rounds
    page.close(); page=new_page()
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page)==before, 'storage changed after reload'
    # round 2 (retry)
    open_confirm(page)
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count()==0, 'Esc round2 should close confirm'
    assert snapshot(page)==before, 'storage changed round2'
    manager(page); page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    t=page.locator('.modal').inner_text()
    assert NAME in t and '6.5' in t and '· 已撤回' not in t, t[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    b.close()
    RESULTS.append(f'PASS width={width} sleep tracker {NAME} 6.5h withdraw Esc-retry-cancel (round1 Esc, reload, round2 Esc), record kept not withdrawn, storage byte-identical')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text(
 'PawDays QA custom-tracker delete Esc retry cancel (sleep tracker)\n'
 'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
 'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:16+08:00\n'
 f'path: {NAME} 6.5小時 record withdraw confirm form[data-form=customState]; round1 Esc closes confirm, reload (new page same context), round2 reopen+Esc; record kept, not withdrawn\n'
 'distinct from PR #134 delete Esc x2 same session (QA睡眠追蹤 7.5h): reload between rounds, different name/value\n'
 +'\n'.join(RESULTS)+'\n'
 'WebKit: NOT_RUN (binary unavailable in this environment)\n'
 'Cloud save / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete esc retry cancel')
