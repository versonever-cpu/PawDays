"""QA: appetite observation edit - Esc retry cancel two rounds different values, note change not saved (item 79).

Observation edit uses form[data-form=observation], which is in the
sheetHasUnsavedChanges whitelist: editing the note then pressing Escape
routes through requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing. Distinct from the observation
delete/withdraw Esc items (PR #127 appetite Esc x2 on the withdraw
confirmation) and edit-cancel items that close via the X button: here an
appetite record (kind=appetite, status=left, food_type=罐頭, 60 g,
original note) is edited, its note changed, and cancelled with Escape
twice (edit -> change note -> Esc -> warning -> Esc again, warning kept
-> discardDraft; then reopen and repeat). The changed note must never
be saved: record and localStorage byte-identical, present unchanged
after a same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:20:00+08:00'
ORIG_NOTE = 'QA原始備註食慾編輯Esc二次取消'
NEW_NOTES = {1:'QA不應儲存的備註修改第一輪',2:'QA不應儲存的備註修改第二輪不同值'}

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
    page.locator('[name=name]').fill('QA食慾編輯Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create appetite observation via UI: status=left, 罐頭, 60 g, original note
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
    assert rec['kind'] == 'appetite' and rec['status'] == 'left' and rec['amount'] == 60, orig
    assert ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]

    for attempt in (1, 2):
        # open edit, change the note only
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.count() == 1, 'observation edit form expected'
        assert form.locator('input[name=status][value=left]').is_checked()
        assert form.locator('[name=amount]').input_value() == '60'
        assert ORIG_NOTE in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(NEW_NOTES[attempt])
        assert form.locator('[name=note]').input_value() == NEW_NOTES[attempt]
        # Esc while note textarea focused: recorded as-is (no warning, no save)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        # blur, then Esc: unsaved-changes warning, not saved, not closed
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'observation-edit-esc-retry-cancel-{width}.png'))
        # Esc #2 while warning shown: still not saved / not discarded
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        # discard the draft -> sheet closes, change never saved
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
    # reload with same storage (simulation, not a full restart)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='appetite').length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} appetite left 罐頭 60g edit note change Esc-cancel x2 (blur+Esc warning + Esc again kept, discardDraft), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while note textarea focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation edit Esc retry cancel (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:20+08:00\n'
    'edit entry: form[data-form=observation] (in sheetHasUnsavedChanges whitelist); FINDING Esc while note textarea focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #127 appetite delete/withdraw Esc x2 and X-button edit-cancel items: appetite status=left food_type=罐頭 amount=60g, note changed then Esc-cancelled twice, change not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation edit esc retry cancel')
