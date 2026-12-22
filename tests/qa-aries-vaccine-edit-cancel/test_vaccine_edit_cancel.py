"""QA: editing a vaccine health record (item note + date) then cancelling
(closing the modal and discarding) must keep item/date/display unchanged,
localStorage byte-identical, and original after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_ITEM, ORIG_DATE = 'QA綜合疫苗', '2026-12-20'
NEW_ITEM, NEW_DATE = '改疫苗不應保存', '2026-12-21'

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
    page.clock.set_fixed_time('2026-12-22T18:14:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA疫苗')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create vaccine record (item + date) via UI
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('vaccine')
    form.locator('[name=occurred_on]').fill(ORIG_DATE)
    form.locator('[name=note]').fill(ORIG_ITEM)
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_ITEM and rec.get('occurred_on') == ORIG_DATE, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
    # open edit, change item and date
    page.locator('[data-action=editHealth]').first.click()
    form = page.locator('form[data-form=healthEdit]')
    assert form.locator('[name=kind]').input_value() == 'vaccine'
    assert form.locator('[name=note]').input_value() == ORIG_ITEM
    assert form.locator('[name=occurred_on]').input_value() == ORIG_DATE
    form.locator('[name=note]').fill(NEW_ITEM)
    form.locator('[name=occurred_on]').fill(NEW_DATE)
    # cancel = close modal, discard (force-assert dialog)
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=healthEdit]').count() == 0, 'modal should be closed'
    after = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    assert after == orig, f'record changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    screen = health_screen(page)
    assert ORIG_ITEM in screen and '12/20' in screen, screen[:1000]
    assert NEW_ITEM not in screen and '12/21' not in screen, screen[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'vaccine-edit-cancel-{width}.png'))
    # reload same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:14:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    assert reloaded == orig, f'record changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert ORIG_ITEM in screen and '12/20' in screen and NEW_ITEM not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} vaccine {ORIG_ITEM} {ORIG_DATE} unchanged after edit-cancel (item/date discarded) and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA vaccine edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:14+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine edit cancel')
