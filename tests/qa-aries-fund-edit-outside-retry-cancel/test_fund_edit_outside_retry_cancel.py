"""QA: fund deposit edit - outside/backdrop retry cancel (item 128).

Distinct from item 98/PR #174 fund edit outside x2 (same amount both
rounds) and fund edit Esc-cancel: here a fund deposit NT$3,000 is
edited via form[data-form=fundEdit], amount changed to NT$3,500,
backdrop outside the sheet clicked twice; the sheet is then closed
(discard path), edit reopened (amount must be back to 3,000),
changed again to NT$3,800, and backdrop clicked twice again
(retry round), recording honestly whether each outside click
closes the sheet or shows the unsaved-changes discard warning.
Changed amounts must never be saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T17:50:00+08:00'
NOTE = 'QA原始備註基金編輯點外二次取消'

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
    page.locator('[name=name]').fill('QA基金編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=fundDeposit]').first.click()
    form = page.locator('form[data-form=fund]')
    form.locator('[name=amount]').fill('3000')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit], button:not([type=button])').last.click()
    page.wait_for_function('meta.state.fund_transactions.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'deposit' and rec['amount_minor'] == 300000, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen, balance = fund_screen(page)
    assert '3,000' in screen, screen[:1000]

    all_outcomes = []
    for attempt, changed in ((1, '3500'), (2, '3800')):
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=fundEdit]')
        assert form.count() == 1, 'fund edit form expected'
        assert form.locator('[name=amount]').input_value() == '3000', 'reopened edit must show original amount, previous change unsaved: '+form.locator('[name=amount]').input_value()
        assert form.locator('[name=kind]').input_value() == 'deposit'
        form.locator('[name=amount]').fill(changed)
        assert form.locator('[name=amount]').input_value() == changed
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=fundEdit]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig, 'amount change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=fundEdit]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-outside-retry-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
        elif page.locator('form[data-form=fundEdit]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

    screen, balance2 = fund_screen(page)
    assert balance2 == balance and '3,000' in screen and '3,500' not in screen and '3,800' not in screen, screen[:1000]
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
    assert balance3 == balance and '3,000' in screen and '3,500' not in screen and '3,800' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    elif all(closed for closed, warning in flat):
        finding = '; backdrop click closes dirty edit sheet without saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} fund deposit NT$3,000 edit to 3,500 backdrop x2, close+reopen edit (amount reset 3,000) edit to 3,800 backdrop x2 retry outcomes(closed,warning)={all_outcomes}, amount change not saved, record/balance kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA fund edit outside/backdrop retry cancel (item 128)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T17:50+08:00\n'
    'edit entry: form[data-form=fundEdit] (in sheetHasUnsavedChanges whitelist); distinct from item 98/PR #174 fund edit outside x2 and fund edit Esc-cancel: fund deposit NT$3,000, amount changed to 3,500 then backdrop clicked twice, sheet closed, edit reopened (amount reset to 3,000), changed to 3,800, backdrop clicked twice again (retry), outcomes recorded honestly in PASS lines; changed amounts never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS fund edit outside retry cancel')
