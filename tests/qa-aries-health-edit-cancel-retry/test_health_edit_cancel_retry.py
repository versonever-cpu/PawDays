"""QA: health weight record edit - cancel-button retry cancel, value change not saved (edit-cancel-retry batch).

Health edit uses form[data-form=healthEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the weight then pressing
the sheet close (X, data-action=close) button routes through
requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing; discardDraft then closes.
Distinct from PR #58 health weight edit-cancel via close button once
(4.50 -> 9.90), the health edit Esc-retry item (6.35 -> 8.80/9.90,
Escape path) and edit-outside-retry (backdrop path): here a 7.15 kg
weight record (note QA原始備註體重編輯取消二次取消) is edited to
8.25 kg and cancelled with the close button (warning -> close again,
warning kept single -> discardDraft), then reopened (value restored,
proving not saved), edited to a different 9.35 kg and cancelled the
same way again. No Escape, no backdrop tap. The changed values must
never be saved: record and localStorage byte-identical, present
unchanged after a same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:40:00+08:00'
ORIG_NOTE = 'QA原始備註體重編輯取消二次取消'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health_screen(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA體重編輯取消二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create weight record 7.15 kg via UI
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('weight')
    form.locator('[name=weight_kg]').fill('7.15')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert rec.get('kind') == 'weight' and float(rec.get('weight_kg')) == 7.15, orig
    assert ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert '7.15' in screen, screen[:1000]

    for attempt in (1, 2):
        # open edit, change the weight value only
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.count() == 1, 'health edit form expected'
        assert float(form.locator('[name=weight_kg]').input_value()) == 7.15, \
            'reopened value must be restored original (change not saved)'
        assert ORIG_NOTE in form.locator('[name=note]').input_value()
        new_val = '8.25' if attempt == 1 else '9.35'
        form.locator('[name=weight_kg]').fill(new_val)
        assert float(form.locator('[name=weight_kg]').input_value()) == float(new_val)
        # cancel via the sheet close (X) button only: no Escape, no backdrop
        close_btn = page.locator('.modal .modal-top button.close[data-action=close]')
        assert close_btn.count() == 1, 'sheet close button expected'
        assert close_btn.get_attribute('aria-label') == '關閉', close_btn.get_attribute('aria-label')
        close_btn.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1, \
            'close button must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after close button on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'health-edit-cancel-retry-{width}.png'))
        # close button again while warning shown: warning stays single, not saved/discarded
        page.locator('.modal .modal-top button.close[data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        # discard the draft -> sheet closes, change never saved
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit cancel-retry'

    screen = health_screen(page)
    assert '7.15' in screen and '8.25' not in screen and '9.35' not in screen, screen[:1000]
    # reload with same storage (simulation, not a full restart)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_records||[]).length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert '7.15' in screen and '8.25' not in screen and '9.35' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} weight 7.15kg edit to 8.25 close-button-cancel (warning, close again warning kept single, discardDraft), reopen value restored, edit to different 9.35 close-button-cancel again, value changes not saved, record kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA health edit cancel retry\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:40+08:00\n'
    'edit entry: form[data-form=healthEdit] (in sheetHasUnsavedChanges whitelist); cancel path is the sheet close (X, data-action=close, aria-label 關閉) button only, no Escape, no backdrop: close on dirty edit shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), close again keeps a single warning, discardDraft closes; distinct from PR #58 health edit-cancel via close once, health edit Esc-retry and edit-outside-retry: weight 7.15kg edited to 8.25 cancel, reopen (value restored) edited to different 9.35 cancel again, changes not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS health edit cancel retry')
