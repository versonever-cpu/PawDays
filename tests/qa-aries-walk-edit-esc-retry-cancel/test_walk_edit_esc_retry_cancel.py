"""QA: walk edit - Esc retry cancel (two rounds, different values), note change not saved (edit-esc-retry batch).

A manual walk record (40 min, note QA原始備註散步編輯Esc二次取消) is
opened via walk list 編輯 (activityEdit) -> form[data-form=activityEdit],
its note changed, then cancelled with Escape; reopened (note back to
original, proving unsaved), changed to a different new note, Esc again (retry round).
FINDING recorded as-is: activityEdit is NOT in the
sheetHasUnsavedChanges whitelist (activityManual is, activityEdit is
not), so Esc while the note field is focused closes the edit sheet
directly with no discard warning at all (no 還有未儲存的修改 /
繼續編輯 / 放棄修改), same class as item 88 supply form; the changed
note is not saved either way. Distinct from PR #167 walk edit Esc-cancel x2 (same value both rounds):
here round 2 uses a different new note after reopening. Record and
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T14:23:00+08:00'
ORIG_NOTE = 'QA原始備註散步編輯Esc二次取消'
NEW_NOTES = {1: 'QA不應儲存的散步備註修改第一輪', 2: 'QA不應儲存的散步備註修改第二輪不同值'}

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def walk_screen(page):
    page.evaluate("meta.tab='walk';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA散步編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    walk_screen(page)
    page.locator('[data-action=addActivity]').first.click()
    form = page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk')
    form.locator('[name=start_time]').fill('07:00')
    form.locator('[name=minutes]').fill('40')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    rec = json.loads(orig)
    assert rec.get('duration_seconds') == 2400 and ORIG_NOTE in rec.get('note', ''), orig
    assert ORIG_NOTE in walk_screen(page)
    page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")

    for attempt in (1, 2):
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        form = page.locator('form[data-form=activityEdit]')
        assert form.count() == 1, 'activity edit form expected'
        assert form.locator('[name=note]').input_value() == ORIG_NOTE
        form.locator('[name=note]').fill(NEW_NOTES[attempt])
        assert form.locator('[name=note]').input_value() == NEW_NOTES[attempt]
        assert page.locator('[data-draft-warning]').count() == 0
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'walk-edit-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        focused_esc_form = page.locator('form[data-form=activityEdit]').count()
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert focused_esc_form == 0, 'Esc closes activityEdit directly (not in unsaved whitelist)'
        assert focused_esc_warning == 0, 'no discard warning expected for activityEdit'
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'
        screen = walk_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTES[attempt] not in screen, screen[:1000]

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = walk_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} walk (40min) note edit Esc-retry-cancel (two rounds different values) (focused-Esc form/warning=({focused_esc_form},{focused_esc_warning})), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING activityEdit not in sheetHasUnsavedChanges whitelist, Esc closes edit sheet directly with no discard warning, change not saved')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA walk edit Esc retry cancel (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T14:23+08:00\n'
    'record: manual walk 40 min, note QA原始備註散步編輯Esc二次取消 (walk_sessions); edit entry walk list 編輯 (activityEdit) -> form[data-form=activityEdit]; FINDING activityEdit not in sheetHasUnsavedChanges whitelist (activityManual is), Esc while note field focused closes edit sheet directly, completely no discard warning (no 還有未儲存的修改 / 繼續編輯 / 放棄修改), round1 change note -> Esc, reopen note restored (unsaved), round2 different new note -> Esc; distinct from PR #167 same-value Esc x2\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk edit esc retry cancel')
