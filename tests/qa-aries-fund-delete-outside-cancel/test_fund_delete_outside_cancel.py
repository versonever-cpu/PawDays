"""QA: medical fund expense delete tap-outside cancel twice keeps record.
Distinct from qa-aries-fund-delete-confirm-cancel (PR #115, NT$500 deposit,
5s auto-cancel + one tap-elsewhere) and qa-aries-fund-delete-esc-cancel
(deposit, Esc x2): here a medical expense NT$1,200 (kind=expense, default
category 醫療, note 'QA醫療支出點外取消不刪除') armed two-tap confirm
(data-action=recordDelete data-table=fund_transactions inside fundEdit
sheet) is cancelled by tapping elsewhere twice (arm -> tap modal title ->
re-arm -> tap elsewhere again). Both must disarm, restore label, keep
record/balance and localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE = 'QA醫療支出點外取消不刪除'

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
    page.clock.install(time='2026-12-23T12:26:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA基金點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=fundExpense]').first.click()
    form = page.locator('form[data-form=fund]')
    form.locator('[name=amount]').fill('1200')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_timeout(400)
    if page.evaluate('meta.state.fund_transactions.length') == 0:
        # expense-over-balance warning: press save again to keep it
        form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'expense' and rec['amount_minor'] == 120000, orig
    assert NOTE in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '1,200' in balance and NOTE in screen, (balance, screen[:1000])
    page.locator('[data-action=editFund]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
    assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    for i in (1, 2):
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        if i == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-outside-cancel-{width}.png'))
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
    assert page.evaluate("meta.state.fund_transactions.length") == 1
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    screen, balance2 = fund_screen(page)
    assert balance2 == balance and NOTE in screen, (balance2, screen[:1000])
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T12:26:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    screen, balance3 = fund_screen(page)
    assert balance3 == balance and NOTE in screen, (balance3, screen[:1000])
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} medical fund expense NT$1,200 delete armed, cancelled by tap-outside x2; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund delete tap-outside cancel x2 (medical expense NT$1,200)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, clock 2026-12-23T12:26+08:00\n'
    'record: kind=expense amount_minor=120000 category 醫療 (default chip) note QA醫療支出點外取消不刪除\n'
    'confirm entry: two-tap arm inside fundEdit sheet (data-action=recordDelete data-table=fund_transactions); armed state force-asserted and screenshotted; tap-outside = modal title, twice (arm->outside->re-arm->outside)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund delete outside cancel')
