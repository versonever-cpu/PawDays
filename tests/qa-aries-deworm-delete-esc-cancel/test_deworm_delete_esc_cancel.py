"""QA: external deworm routine (kind=deworm) delete Esc-cancel twice keeps record.
Distinct from PR #99 (single Esc, QA原始驅蟲藥): this uses external deworm
title QA體外驅蟲滴劑 and Esc-cancel twice (arm->Esc->re-arm->Esc).
Deworm shares routine-care form (form[data-form=routine]); delete is two-tap
arm inside edit sheet (data-action=routineDelete, '刪除這個例行照護'),
first tap arms ('再按一次確認刪除「<title>」', data-confirm=1, .pd-armed);
Esc must disarm both times, keep record + localStorage byte-identical,
present after reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_DRUG, ORIG_DATE = 'QA體外驅蟲滴劑', '2027-04-15'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:32:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA體外驅蟲Esc')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health(page)
    page.locator('[data-action=addRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=deworm]').click()
    page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'deworm'
    form.locator('[name=title]').fill(ORIG_DRUG)
    form.locator('[name=next_due_on]').fill(ORIG_DATE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    page.locator('[data-action=editRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=kind]').input_value() == 'deworm'
    assert form.locator('[name=title]').input_value() == ORIG_DRUG
    assert form.locator('[name=next_due_on]').input_value() == ORIG_DATE
    btn = page.locator('[data-action=routineDelete]')
    assert btn.count() == 1
    for i in (1, 2):
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', f'arm {i} failed'
        assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if i == 2:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'deworm-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, f'Esc {i} must disarm'
        assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
    assert page.evaluate("(meta.state.care_routines||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc x2'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:32:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} external deworm (kind=deworm) {ORIG_DRUG} {ORIG_DATE} delete armed then Esc-cancelled twice; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA deworm delete Esc-cancel (external deworm, Esc x2)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'app.js SHA-256 922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T11:32+08:00\n'
    'distinct from PR #99 single-Esc QA原始驅蟲藥: external deworm QA體外驅蟲滴劑, arm->Esc->re-arm->Esc\n'
    'delete entry: two-tap arm inside routine edit sheet (data-action=routineDelete), no confirm dialog; cancel via Esc twice\n'
    'note: deworm shares routine-care form with vaccine etc.; distinct kind=deworm asserted; external/internal not a separate field, title carries 體外\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm delete esc cancel x2')
