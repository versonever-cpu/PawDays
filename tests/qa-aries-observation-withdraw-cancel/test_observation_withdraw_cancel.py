"""QA: opening the withdraw confirmation for a water observation and cancelling
must keep the record (amount/status unchanged, storage byte-identical, still
present after reload).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT_RUN (binary unavailable in this environment)."""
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

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T16:30:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA水')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("observationForm('water')")
    form = page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=usual]').check()
    form.locator('[name=amount]').fill('180')
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    store_before = page.evaluate("JSON.stringify(__store)")
    rec = json.loads(orig)
    assert rec['amount'] == 180 and rec['status'] == 'usual', orig
    # open edit, then withdraw
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=editObservation]').first.click()
    form = page.locator('form[data-form=observation]')
    assert form.locator('[name=amount]').input_value() == '180'
    page.locator('[data-action=observationDelete]').click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'withdraw confirmation form should appear'
    # cancel the withdraw confirmation
    confirm.locator('[data-action=close]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, 'confirm form should close after cancel'
    # close any remaining modal (edit form may return)
    for _ in range(3):
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(200)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(200)
        else:
            break
    after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert after == orig, f'record changed/deleted after withdraw-cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after withdraw-cancel'
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    screen = page.locator('#screen').inner_text()
    assert '180 mL' in screen, screen[:600]
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'observation-withdraw-cancel-{width}.png'))
    # reload with same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T16:30:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    assert '180 mL' in page.locator('#screen').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} record kept (usual 180 mL) after withdraw-confirm cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation withdraw-confirm cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T16:30+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation withdraw cancel')
