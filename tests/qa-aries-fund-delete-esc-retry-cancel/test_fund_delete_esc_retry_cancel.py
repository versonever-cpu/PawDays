"""QA: fund expense delete Esc-retry-cancel. Round 1: open fundEdit, arm
two-tap delete (recordDelete/fund_transactions), Esc disarms. Close sheet,
reopen edit (retry round), arm again, Esc again. Distinct from PR130
(deposit NT$800, Esc twice in same sheet without reopening). Record/balance
kept, localStorage byte-identical, present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def fund_screen(page):
    page.evaluate("meta.tab='fund';render()"); page.wait_for_timeout(200)
    return page.locator('#screen').inner_text(), page.locator('.figure').first.inner_text()
def arm_esc(page,width,shot=False):
    page.locator('[data-action=editFund]').first.click(); page.wait_for_timeout(200)
    btn=page.locator('[data-action=recordDelete][data-table=fund_transactions]')
    assert btn.count()==1 and '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    btn.click(); page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm')=='1' and '再按一次確認刪除' in btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
    if shot: page.screenshot(path=str(HERE/'evidence'/f'fund-delete-esc-retry-cancel-{width}.png'))
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    sheet_open=page.locator('form[data-form=fundEdit]').count()>0
    assert btn.get_attribute('data-confirm') is None and '刪除這筆紀錄' in btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or '')
    return sheet_open
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-24T01:08:00+08:00')
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA基金刪除Esc二次')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("meta.tab='fund';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=fundExpense]').first.click()
    form=page.locator('form[data-form=fund]'); form.locator('[name=amount]').fill('1200')
    form.locator('[name=note]').fill('QA原始備註基金刪除Esc二次取消')
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.fund_transactions[0])"); rec=json.loads(orig)
    assert rec['kind']=='expense' and abs(rec['amount_minor'])==120000, orig
    store_before=page.evaluate("JSON.stringify(__store)")
    screen,balance=fund_screen(page); assert 'QA原始備註基金刪除Esc二次取消' in screen, screen[:1000]
    open1=arm_esc(page,width,shot=True)
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    open2=arm_esc(page,width)  # retry round after reopen
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    assert page.evaluate("meta.state.fund_transactions.length")==1
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")==orig
    assert page.evaluate("JSON.stringify(__store)")==store_before
    screen,b2=fund_screen(page); assert b2==balance and 'QA原始備註基金刪除Esc二次取消' in screen
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-24T01:08:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")==orig
    screen,b3=fund_screen(page); assert b3==balance and 'QA原始備註基金刪除Esc二次取消' in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors; browser.close()
    RESULTS.append(f'PASS width={width} fund expense NT$1,200 delete armed Esc-cancelled, sheet closed/reopened, armed Esc-cancelled again (retry); sheet_open_after_esc=[{open1},{open2}]; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text(
 'PawDays QA fund expense delete Esc-retry-cancel (round1 arm+Esc, close sheet, reopen, arm+Esc again; distinct from PR130 deposit Esc x2 same sheet)\n'
 'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
 'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:08+08:00\n'
 'delete entry: two-tap arm inside fundEdit sheet (recordDelete/fund_transactions), no confirm dialog; Esc disarms in place\n'
 +'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund delete esc retry cancel')
