"""QA: observation withdraw (delete) confirmation - Esc / backdrop paths.

Distinct from PR #74 / PR #111 which cancel via the '取消' button.
This item verifies the other two dismissal paths on the same
confirmation modal (form[data-form=observationDelete],
'確認撤回這一筆' / '取消'):
  1. Esc key -> confirmation closes, record retained.
  2. Click outside the modal (backdrop) -> FINDING: backdrop action
     is a no-op in baseline (handleAction 'backdrop' returns), so the
     confirmation stays open and the record is retained; Esc then
     closes it. Recorded honestly, not asserted as a cancel.
Single stool observation (kind=stool, status=formed, fake data, guest).
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T10:16:00+08:00'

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

def open_confirm(page):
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
    return confirm

def assert_retained(page, orig, store_before, label):
    after = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations[0].deleted_at"), label
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA觀察確認取消')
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

    # Path 1: Esc cancels the confirmation.
    open_confirm(page)
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-confirm-cancel-{width}.png'))
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, 'Esc should close confirmation'
    close_modals(page)
    assert_retained(page, orig, store_before, 'esc')

    # Path 2: click outside modal (backdrop). Baseline finding:
    # backdrop does not dismiss; confirmation stays, record retained.
    open_confirm(page)
    box = page.locator('.modal').bounding_box()
    assert box, 'modal bounding box'
    # Click well above the bottom sheet, on the backdrop itself.
    page.mouse.click(width // 2, max(5, int(box['y']) - 40))
    page.wait_for_timeout(300)
    backdrop_dismissed = page.locator('form[data-form=observationDelete]').count() == 0
    assert not backdrop_dismissed, 'backdrop unexpectedly dismissed (baseline finding changed)'
    assert_retained(page, orig, store_before, 'backdrop')
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0
    close_modals(page)
    assert_retained(page, orig, store_before, 'backdrop+esc')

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
    RESULTS.append(f'PASS width={width} Esc cancels withdraw-confirm, record kept (deleted_at null), storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss confirmation (record kept, Esc then closes)')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation delete-confirm cancel (Esc / backdrop paths)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T10:16+08:00\n'
    'entry: edit sheet data-action=observationDelete (撤回這筆紀錄) -> form[data-form=observationDelete] 確認撤回這一筆/取消\n'
    'distinct from PR #74/PR #111 cancel-button path: this item uses Esc and backdrop click\n'
    'setup: single stool observation status=formed via elimination group menu (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation delete confirm cancel')
