"""QA: fund record delete-confirm cancel paths keep the record.
Distinct from qa-aries-fund-delete-cancel (PR #72, Esc path): here the armed
two-tap confirm state (data-action=recordDelete data-table=fund_transactions
inside the fundEdit sheet, '再按一次確認刪除，無法復原', data-confirm=1,
.pd-armed) is cancelled by (1) the 5 s auto-cancel timer and (2) tapping
elsewhere in the sheet. Both must disarm, restore the original label, keep
the NT$500 deposit, balance and localStorage byte-identical, and the record
must survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def fund_screen(page):
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text(), page.locator('.figure').first.inner_text()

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
    page.clock.install(time='2026-12-23T10:12:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA基金確認取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=fundDeposit]').first.click()
    form = page.locator('form[data-form=fund]')
    form.locator('[name=amount]').fill('500')
    form.locator('[name=note]').fill('QA確認取消不刪除')
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'deposit' and rec['amount_minor'] == 50000, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '500' in balance and 'QA確認取消不刪除' in screen, (balance, screen[:1000])
    # open edit sheet, arm delete confirm (force-assert), screenshot armed state
    page.locator('[data-action=editFund]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
    assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    btn.click()
    page.wait_for_timeout(200)
    assert_armed(btn)
    page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-confirm-cancel-{width}.png'))
    # (1) 5 s auto-cancel: advance clock past the arm timer
    page.clock.run_for(5100)
    page.wait_for_timeout(200)
    assert_disarmed(btn)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after auto-cancel'
    # (2) re-arm, then tap elsewhere in the sheet (modal title) to cancel
    btn.click()
    page.wait_for_timeout(200)
    assert_armed(btn)
    page.locator('.modal .modal-top h3').first.click()
    page.wait_for_timeout(200)
    assert_disarmed(btn)
    # record + storage untouched by both cancel paths
    assert page.evaluate("meta.state.fund_transactions.length") == 1
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    screen, balance2 = fund_screen(page)
    assert balance2 == balance and 'QA確認取消不刪除' in screen, (balance2, screen[:1000])
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T10:12:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    screen, balance3 = fund_screen(page)
    assert balance3 == balance and 'QA確認取消不刪除' in screen, (balance3, screen[:1000])
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} fund deposit NT$500 delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund delete-confirm cancel (5s auto-cancel + tap-elsewhere)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, clock 2026-12-23T10:12+08:00\n'
    'confirm entry: two-tap arm inside fundEdit sheet (data-action=recordDelete data-table=fund_transactions); armed state force-asserted and screenshotted; Esc path covered by qa-aries-fund-delete-cancel (PR #72), not repeated here\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund delete confirm cancel')
