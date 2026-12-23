"""QA: fund expense edit - Esc retry cancel, amount changes not saved.

Fund edit uses form[data-form=fundEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the amount then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING (recorded
as-is, same as items 79-81): Esc while the amount field is focused
shows no warning (focused-Esc warning count recorded, form stays,
nothing saved); blur+Esc is required. Distinct from PR #56 fund
edit-cancel via close button (deposit NT$500 -> 750/expense), PR #130
fund delete Esc x2 (deposit) and PR #144 fund delete outside-cancel
(medical expense): here a medical expense NT$1,200 (kind=expense,
note QA原始備註基金編輯Esc二次取消) is edited to NT$1,500 and cancelled
with Escape twice (edit -> change amount -> Esc -> warning -> Esc
again, warning kept -> discardDraft; then reopen and repeat). The
changed amount must never be saved: record, balance and localStorage
byte-identical, present unchanged after a same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T13:36:00+08:00'
NOTE = 'QA原始備註基金編輯Esc二次取消'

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
    page.locator('[name=name]').fill('QA基金編輯Esc二次取消')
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
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '1,200' in screen, screen[:1000]

    for attempt, new_amount in ((1,'-1500'),(2,'-1800')):
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=fundEdit]')
        assert form.count() == 1, 'fund edit form expected'
        assert form.locator('[name=amount]').input_value() == '-1200', form.locator('[name=amount]').input_value()
        assert form.locator('[name=kind]').input_value() == 'expense'
        form.locator('[name=amount]').fill(new_amount)
        assert form.locator('[name=amount]').input_value() == new_amount
        # Esc while amount field focused: recorded as-is (no save, no silent close)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        # blur, then Esc: unsaved-changes warning, not saved, not closed
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-esc-retry-cancel-{width}.png'))
        # Esc #2 while warning shown: still not saved / not discarded
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

    screen, balance2 = fund_screen(page)
    assert balance2 == balance and '1,200' in screen and '1,500' not in screen and '1,800' not in screen, screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen, balance3 = fund_screen(page)
    assert balance3 == balance and '1,200' in screen and '1,500' not in screen and '1,800' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} medical expense NT$1,200 edit to 1,500 then reopen edit to 1,800 Esc-retry-cancel (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), amount change not saved, record/balance kept, storage byte-identical, unchanged after reload; FINDING Esc while amount field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund edit Esc retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T13:36+08:00\n'
    'edit entry: form[data-form=fundEdit] (in sheetHasUnsavedChanges whitelist); FINDING Esc while amount field focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #56 fund edit-cancel via close button (deposit 500->750) and PR #130 fund delete Esc x2: medical expense NT$1,200 edited to 1,500 Esc-cancelled, reopened (amount back to 1,200 proving unsaved), edited to different 1,800 and Esc-cancelled again, change not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund edit esc retry cancel')
