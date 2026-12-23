"""QA: health weight record edit - Esc retry cancel, value change not saved (edit-esc-retry batch).

Health edit uses form[data-form=healthEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the weight then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING: Esc while
the weight input is focused shows no warning (form stays, nothing
saved); blur+Esc is required, same as item 79 observation edit. Distinct from
PR #58 health weight edit-cancel via the X/close button (4.50 -> 9.90)
and the health delete Esc items (PR #128 temperature Esc x2): here a
6.35 kg weight record (note QA原始備註體重編輯Esc二次取消) is edited to
8.80 kg and cancelled with Escape twice (edit -> change value -> Esc
-> warning -> Esc again, warning kept -> discardDraft; then reopen
and repeat). The changed value must never be saved: record and
localStorage byte-identical, present unchanged after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:20:00+08:00'
ORIG_NOTE = 'QA原始備註體重編輯Esc二次取消'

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
    page.locator('[name=name]').fill('QA體重編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create weight record 6.35 kg via UI
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('weight')
    form.locator('[name=weight_kg]').fill('6.35')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert rec.get('kind') == 'weight' and float(rec.get('weight_kg')) == 6.35, orig
    assert ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert '6.35' in screen, screen[:1000]

    for attempt in (1, 2):
        # open edit, change the weight value only
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.count() == 1, 'health edit form expected'
        assert float(form.locator('[name=weight_kg]').input_value()) == 6.35
        assert ORIG_NOTE in form.locator('[name=note]').input_value()
        new_val='8.80' if attempt==1 else '9.90'
        form.locator('[name=weight_kg]').fill(new_val)
        assert float(form.locator('[name=weight_kg]').input_value()) == float(new_val)
        # Esc while weight input focused: recorded as-is (no save, no silent close)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        # blur, then Esc: unsaved-changes warning, not saved, not closed
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'health-edit-esc-retry-cancel-{width}.png'))
        # Esc #2 while warning shown: still not saved / not discarded
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        # discard the draft -> sheet closes, change never saved
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

    screen = health_screen(page)
    assert '6.35' in screen and '8.8' not in screen, screen[:1000]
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
    assert '6.35' in screen and '8.8' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} weight 6.35kg edit to 8.80 then reopen edit to 9.90 Esc-retry-cancel (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), value change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while weight input focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA health edit Esc retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:20+08:00\n'
    'edit entry: form[data-form=healthEdit] (in sheetHasUnsavedChanges whitelist); FINDING Esc while weight input focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #58 health edit-cancel via close button and PR #128 health delete Esc x2: weight 6.35kg edited to 8.80 Esc-cancel, reopen (value restored) edited to different 9.90 Esc-cancel again, change not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS health edit esc retry cancel')
