"""QA: fund expense edit - cancel-button retry cancel, amount not saved.

Fund edit uses form[data-form=fundEdit], in the sheetHasUnsavedChanges
whitelist: changing the amount then pressing the sheet close (X,
data-action=close) button shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing; discardDraft closes.
Distinct from PR #56 fund edit-cancel via close once and fund
edit-Esc-retry (expense 1,200 -> 1,500/1,800, Escape path): here an
expense NT$1,350 (note QA原始備註基金編輯關閉取消二次) is edited to
1,600 and cancelled with the close button (warning -> close again,
warning kept single -> discardDraft), reopened (amount restored),
edited to a different 1,900 and cancelled the same way again.
No Escape, no backdrop. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:50:00+08:00'
NOTE = 'QA原始備註基金編輯關閉取消二次'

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
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA基金編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=fundExpense]').first.click()
    form = page.locator('form[data-form=fund]')
    form.locator('[name=amount]').fill('1350')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_timeout(400)
    if page.evaluate('meta.state.fund_transactions.length') == 0:
        form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'expense' and rec['amount_minor'] == 135000, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '1,350' in screen, screen[:1000]

    for attempt, new_amount in ((1, '-1600'), (2, '-1900')):
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=fundEdit]')
        assert form.count() == 1
        assert form.locator('[name=amount]').input_value() == '-1350', 'reopened amount must be restored original'
        assert form.locator('[name=kind]').input_value() == 'expense'
        form.locator('[name=amount]').fill(new_amount)
        assert form.locator('[name=amount]').input_value() == new_amount
        close_btn = page.locator('.modal .modal-top button.close[data-action=close]')
        assert close_btn.count() == 1 and close_btn.get_attribute('aria-label') == '關閉'
        close_btn.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 1, 'close must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1 and '還有未儲存的修改' in warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-cancel-retry-{width}.png'))
        page.locator('.modal .modal-top button.close[data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 0
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before

    screen, balance2 = fund_screen(page)
    assert balance2 == balance and '1,350' in screen and '1,600' not in screen and '1,900' not in screen
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
    screen, balance3 = fund_screen(page)
    assert balance3 == balance and '1,350' in screen and '1,600' not in screen and '1,900' not in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} expense NT$1,350 edit to 1,600 close-button-cancel (warning, close again warning kept single, discardDraft), reopen amount restored, edit to different 1,900 close-button-cancel again, changes not saved, record/balance kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund edit cancel retry\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:50+08:00\n'
    'edit entry: form[data-form=fundEdit] (whitelist); cancel path is sheet close (X, data-action=close) only, no Escape, no backdrop: close on dirty edit shows 還有未儲存的修改 warning, close again keeps single warning, discardDraft closes; expense NT$1,350 edited to 1,600 cancel, reopen (restored) edited to different 1,900 cancel again, changes not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund edit cancel retry')
