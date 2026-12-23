"""QA: cancelling a single observation's withdraw (delete) confirmation
keeps the record.

Single stool observation (kind=stool, status=formed) created via the
elimination group menu. Edit sheet button data-action=observationDelete
('撤回這筆紀錄') opens confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消').
Cancelling must retain the record (deleted_at stays null),
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T09:54:00+08:00'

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

def close_modals(page):
    for _ in range(3):
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(200)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(200)
        else:
            break

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA觀察撤回')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health_screen(page)
    page.locator('[data-action=observationGroup][data-id=elimination]').first.click()
    page.wait_for_timeout(200)
    page.locator('[data-action=observation][data-id=stool]').first.click()
    form = page.locator('form[data-form=observation]'); form.wait_for()
    form.locator('label:has(input[name=status][value=formed])').click()
    if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
        form.locator('[name=amount]').fill('1')
    form.locator('button[type=submit]').click()
    page.wait_for_function("(meta.state.health_observations||[]).length===1")
    page.wait_for_timeout(400)
    close_modals(page)
    rec = page.evaluate("meta.state.health_observations[0]")
    assert rec['kind'] == 'stool' and rec['status'] == 'formed', rec
    assert not rec.get('deleted_at'), rec
    orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
    store_before = page.evaluate("JSON.stringify(__store)")
    health_screen(page)
    page.locator('[data-action=editObservation]').first.click()
    page.wait_for_timeout(200)
    del_btn = page.locator('[data-action=observationDelete]')
    assert del_btn.count() == 1 and '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
    del_btn.click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'withdraw confirmation form should appear'
    modal_text = page.locator('.modal').inner_text()
    assert '確認撤回觀察' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    cancel = confirm.locator('[data-action=close]')
    assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'observation-withdraw-delete-cancel-{width}.png'))
    cancel.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0
    close_modals(page)
    after = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert after == orig, f'record changed/deleted after withdraw-cancel: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations[0].deleted_at")
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after withdraw-cancel'
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
    assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
    health_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} stool observation withdraw-confirm cancelled; record kept (deleted_at null), storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation withdraw delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:54+08:00\n'
    'entry: edit sheet data-action=observationDelete (撤回這筆紀錄) -> form[data-form=observationDelete] 確認撤回這一筆/取消; cancel via 取消 button\n'
    'setup: single stool observation status=formed via elimination group menu (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation withdraw delete cancel')
