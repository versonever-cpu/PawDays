"""QA: observation withdraw (delete) confirmation - close-button (✕) cancel-retry.

Distinct from observation delete Esc-retry (Esc route) and delete-outside-retry
(backdrop route): this item uses appetite status=left, 濕食, 45g, original note
QA原始備註食慾刪除關閉取消二次 (fake data, guest). Round 1: open edit sheet ->
撤回這筆紀錄 -> withdraw confirmation -> sheet close button ✕
(.modal-top [data-action=close], not Esc, not backdrop). Then close and reload
with same storage. Round 2 (retry): reopen edit -> delete confirmation again
-> ✕ again. Record retained (deleted_at null) after both rounds,
localStorage byte-identical, present after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T07:35:00+08:00'
NOTE = 'QA原始備註食慾刪除關閉取消二次'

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
    assert '食慾' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    return confirm

def assert_retained(page, orig, store_before, label):
    after = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations[0].deleted_at"), label
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def cancel_round(page, orig, store_before, label, width=None, screenshot=False):
    open_confirm(page)
    if screenshot:
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-cancel-retry-{width}.png'))
    x_btn = page.locator('.modal-top [data-action=close]')
    assert x_btn.count() >= 1, '✕ close button should exist on confirmation sheet'
    x_btn.last.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, f'{label}: ✕ should close confirmation'
    close_modals(page)
    assert_retained(page, orig, store_before, label)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食慾刪除關閉二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("observationForm('appetite','','濕食')")
    form = page.locator('form[data-form=observation]'); form.wait_for()
    form.locator('label:has(input[name=status][value=left])').click()
    if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
        form.locator('[name=amount]').fill('45')
    if form.locator('[name=note]').count():
        form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function("(meta.state.health_observations||[]).length===1")
    page.wait_for_timeout(400)
    close_modals(page)
    rec = page.evaluate("meta.state.health_observations[0]")
    assert rec['kind'] == 'appetite' and rec['status'] == 'left', rec
    assert not rec.get('deleted_at'), rec
    orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
    store_before = page.evaluate("JSON.stringify(__store)")

    # Round 1: delete confirmation -> ✕
    cancel_round(page, orig, store_before, 'round1', width=width, screenshot=True)

    # Reload with same storage between rounds (retry after reopen)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
    assert_retained(page, orig, store_before, 'after-reload')

    # Round 2 (retry): reopen edit -> delete confirmation -> ✕ again
    cancel_round(page, orig, store_before, 'round2-retry')

    health_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} ✕ cancels appetite withdraw-confirm round1, reload, retry round2 ✕ again, record kept (deleted_at null), storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation delete-confirm close-button (✕) cancel-retry (appetite)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:35+08:00\n'
    'entry: edit sheet data-action=observationDelete (撤回這筆紀錄) -> form[data-form=observationDelete] 確認撤回這一筆/取消, ✕ (.modal-top [data-action=close], not Esc/backdrop), reload same storage, reopen delete ✕ again (retry)\n'
    'distinct from delete Esc-retry (Esc) / delete-outside-retry (backdrop): ✕ route, left/濕食/45g with reload between rounds\n'
    f'setup: single appetite observation status=left food_type=濕食 amount=45g note={NOTE} (fake data, guest)\n'
    'finding: ✕ closes withdraw confirmation both rounds, record retained, no deletion\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation delete cancel retry')
