"""QA: fund income (deposit NT$800) delete Esc-cancel twice keeps the record (PR72 was single Esc). Fund delete is a two-tap
arm (data-action=recordDelete data-table=fund_transactions inside the
fundEdit sheet, wide button '刪除這筆紀錄'), not a confirm dialog: first tap
arms it ('再按一次確認刪除，無法復原', data-confirm=1, .pd-armed);
cancelling (Esc here; tap-elsewhere / 5 s auto-cancel also exist) must
disarm, keep the deposit, balance and localStorage byte-identical, and the
record must still exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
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

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:23:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA基金收入Esc')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create fund deposit NT$800 via UI
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=fundDeposit]').first.click()
    form = page.locator('form[data-form=fund]')
    form.locator('[name=amount]').fill('800')
    form.locator('[name=note]').fill('QA收入Esc取消不刪除')
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'deposit' and rec['amount_minor'] == 80000, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '800' in balance and 'QA收入Esc取消不刪除' in screen, (balance, screen[:1000])
    # open edit sheet, tap delete once -> armed confirm state (force-assert)
    page.locator('[data-action=editFund]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
    assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    btn.click()
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
    assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-esc-cancel-{width}.png'))
    # cancel the armed delete with Esc -> disarmed, original label restored
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # second cycle: re-arm then Esc again
    btn.click(); page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1' and '再按一次確認刪除' in btn.inner_text()
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None and '刪除這筆紀錄' in btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or '')
    # record + storage untouched by arm/cancel
    assert page.evaluate("meta.state.fund_transactions.length") == 1
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    # close edit sheet without changes; record + balance still listed
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    screen, balance2 = fund_screen(page)
    assert balance2 == balance and 'QA收入Esc取消不刪除' in screen, (balance2, screen[:1000])
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:23:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    screen, balance3 = fund_screen(page)
    assert balance3 == balance and 'QA收入Esc取消不刪除' in screen, (balance3, screen[:1000])
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} fund deposit NT$800 income/deposit delete armed then Esc-cancelled twice; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund income delete Esc-cancel x2 (distinct from PR72 single Esc NT$500; baseline fund kinds are deposit/expense only, deposit is the income side)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T11:23+08:00\n'
    'delete entry: two-tap arm inside fundEdit sheet (data-action=recordDelete data-table=fund_transactions, wide button), no confirm dialog; cancel via Esc twice with re-arm (tap-elsewhere / 5s auto-cancel covered by PR115, not repeated)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund income delete esc cancel x2')
