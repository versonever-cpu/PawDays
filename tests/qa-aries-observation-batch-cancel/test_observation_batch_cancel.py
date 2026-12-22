"""QA: opening diet batch form (observationBatch), selecting statuses +
amounts, then cancelling (close modal, discard) must create no observation
records, localStorage byte-identical, still none after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit NOT verified (binary unavailable)."""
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

def obs_count(page):
    return page.evaluate("(meta.state.health_observations||[]).length")

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:55:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA批次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    assert obs_count(page) == 0
    store_before = page.evaluate("JSON.stringify(__store)")
    # open diet batch form
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=observationGroup][data-id=diet]').first.click()
    form = page.locator('form[data-form=observationBatch]'); form.wait_for()
    assert form.locator('[name=st_water]').count(), 'st_water missing'
    assert form.locator('[name=amt_water]').count(), 'amt_water missing'
    # select water usual + dry finished, amounts 180 mL / 50 g
    form.locator('label:has(input[name=st_water][value=usual])').click()
    form.locator('label:has(input[name=st_dry][value=finished])').click()
    for row, amt in (('water', '180'), ('dry', '50')):
        det = form.locator(f'[data-batch-row={row}] details.batch-more')
        if not form.locator(f'[name=amt_{row}]').is_visible():
            det.locator('summary').click(); page.wait_for_timeout(150)
        form.locator(f'[name=amt_{row}]').fill(amt)
    assert page.evaluate("document.querySelector('form[data-form=observationBatch]').elements.st_water.value") == 'usual'
    assert page.evaluate("document.querySelector('form[data-form=observationBatch]').elements.amt_water.value") == '180'
    assert '儲存 2 項' in form.locator('[data-batch-submit]').inner_text()
    # cancel: close + discard
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationBatch]').count() == 0
    assert obs_count(page) == 0, 'observation records created after cancel'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200)
    diet = page.locator('[data-action=observationGroup][data-id=diet]').first.inner_text()
    assert '今日尚未記錄' in diet, diet
    page.locator('[data-action=observationGroup][data-id=diet]').first.scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path=str(HERE / 'evidence' / f'observation-batch-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:55:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert obs_count(page) == 0, 'observation records present after reload'
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200)
    diet = page.locator('[data-action=observationGroup][data-id=diet]').first.inner_text()
    assert '今日尚未記錄' in diet, diet
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} batch selections discarded; no observation records; storage byte-identical; none after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation batch cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:55+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation batch cancel')
