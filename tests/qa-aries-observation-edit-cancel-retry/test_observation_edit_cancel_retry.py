"""QA: appetite observation edit - cancel-button retry two rounds, note change not saved.

Observation edit uses form[data-form=observation] (sheetHasUnsavedChanges
whitelist). Distinct from edit-Esc-retry (PR #223 batch) and
edit-outside-retry: here the dirty edit is cancelled with the sheet
close button (.modal-top [data-action=close] ✕, not Esc, not backdrop),
which routes through requestModalClose and shows the unsaved warning;
discardDraft closes. Reopen, change note to a different value, cancel
again the same way. Changed note never saved: record and localStorage
byte-identical, unchanged after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:40:00+08:00'
ORIG_NOTE = 'QA原始備註食慾編輯取消按鈕二次取消'
NEW_NOTES = {1:'QA不應儲存取消按鈕第一輪',2:'QA不應儲存取消按鈕第二輪不同值'}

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
    page.locator('[name=name]').fill('QA食慾編輯取消按鈕')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("observationForm('appetite','','罐頭')")
    form = page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=left]').check()
    form.locator('[name=amount]').fill('60')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='appetite').length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))")
    rec = json.loads(orig)
    assert rec['status'] == 'left' and rec['amount'] == 60 and ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert ORIG_NOTE in health_screen(page)

    outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.count() == 1
        assert ORIG_NOTE in form.locator('[name=note]').input_value(), 'reopen must show original (unsaved proof)'
        form.locator('[name=note]').fill(NEW_NOTES[attempt])
        # cancel via close (✕) button, not Esc/backdrop
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        warning = page.locator('[data-draft-warning]')
        outcomes.append((page.locator('form[data-form=observation]').count(), warning.count()))
        assert page.locator('form[data-form=observation]').count() == 1, 'close must not silently discard dirty edit'
        assert warning.count() == 1 and '還有未儲存的修改' in warning.inner_text(), warning.inner_text() if warning.count() else 'no warning'
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        if attempt == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'observation-edit-cancel-retry-{width}.png'))
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 0
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before

    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='appetite').length===1")
    assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} appetite left 罐頭 60g edit note change cancel-button(✕) x2 outcomes={outcomes} warning+discardDraft, note not saved, record kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation edit cancel-button retry (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:40+08:00\n'
    'cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop): dirty edit shows 還有未儲存的修改 warning, discardDraft closes, change not saved; reopen original proves unsaved, second round different value same result\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation edit cancel retry')
