"""QA: editing a health weight record (4.50 -> 9.90 kg + note change) then
cancelling (closing the modal and discarding) must keep weight/note/display
unchanged, localStorage byte-identical, and still 4.50 kg after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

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
    page.clock.set_fixed_time('2026-12-22T17:13:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA健康')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create weight record 4.50 kg via UI
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('weight')
    form.locator('[name=weight_kg]').fill('4.50')
    form.locator('[name=note]').fill('QA原始備註')
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert float(rec.get('weight_kg')) == 4.5, orig
    assert rec.get('kind') == 'weight', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert '4.5' in screen, screen[:1000]
    # open edit, change weight and note
    page.locator('[data-action=editHealth]').first.click()
    form = page.locator('form[data-form=healthEdit]')
    assert float(form.locator('[name=weight_kg]').input_value()) == 4.5
    form.locator('[name=weight_kg]').fill('9.90')
    form.locator('[name=note]').fill('改備註不應保存')
    # cancel = close modal, discard changes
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
    assert '4.5' in screen and '9.9' not in screen and '改備註不應保存' not in screen, screen[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'health-edit-cancel-{width}.png'))
    # reload same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:13:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    assert reloaded == orig, f'record changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert '4.5' in screen and '9.9' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} weight 4.50kg unchanged after edit-cancel (9.90/note discarded) and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA health weight edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:13+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS health edit cancel')
