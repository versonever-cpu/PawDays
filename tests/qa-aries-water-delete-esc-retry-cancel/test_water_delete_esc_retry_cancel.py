"""QA: water delete Esc retry cancel.

Water observation (kind=water, status=more, 350 mL, note
QA原始備註飲水刪除Esc二次取消, fake guest data): round 1 edit sheet ->
撤回這筆紀錄 (data-action=observationDelete) -> withdraw confirmation
(form[data-form=observationDelete]) -> Esc; close, reload same storage;
round 2 (retry) reopen edit -> confirmation again -> Esc again.
Distinct from water delete-Esc-cancel (500 mL, Esc x2 same session) and
water delete-outside-retry (240 mL backdrop x2 per round).
Record retained, localStorage byte-identical, present after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:32:00+08:00'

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
    screen = health_screen(page)
    assert '350 mL' in screen, screen[:1000]
    page.locator('[data-action=editObservation]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=observation]')
    assert form.locator('[name=amount]').input_value() == '350'
    assert form.locator('input[name=status][value=more]').is_checked()
    del_btn = page.locator('[data-action=observationDelete]')
    assert del_btn.count() == 1 and '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
    del_btn.click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'withdraw confirmation form should appear'
    modal_text = page.locator('.modal').inner_text()
    assert '確認撤回觀察' in modal_text, modal_text[:500]
    assert '喝水' in modal_text and '350' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    cancel = confirm.locator('[data-action=close]')
    assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()

def assert_retained(page, orig, store_before, label):
    after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations.find(r=>r.kind==='water').deleted_at"), label
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    errors = []
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA飲水刪除Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("observationForm('water')")
    form = page.locator('form[data-form=observation]'); form.wait_for()
    form.locator('input[name=status][value=more]').check()
    form.locator('[name=amount]').fill('350')
    if form.locator('[name=note]').count() and form.locator('[name=note]').is_visible():
        form.locator('[name=note]').fill('QA原始備註飲水刪除Esc二次取消')
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    page.wait_for_timeout(400)
    close_modals(page)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    rec = json.loads(orig)
    assert rec['amount'] == 350 and rec['status'] == 'more' and rec['kind'] == 'water', orig
    assert not rec.get('deleted_at'), rec
    store_before = page.evaluate("JSON.stringify(__store)")

    # Round 1: Esc cancels withdraw confirmation
    open_confirm(page)
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'water-delete-esc-retry-cancel-{width}.png'))
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, 'round1 Esc should close confirmation'
    assert_retained(page, orig, store_before, 'round1-esc')
    close_modals(page)
    assert_retained(page, orig, store_before, 'round1-closed')

    # Reload same storage, round 2 (retry): Esc again
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    assert_retained(page, orig, store_before, 'after-reload')
    open_confirm(page)
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, 'round2 Esc should close confirmation'
    assert_retained(page, orig, store_before, 'round2-esc')
    close_modals(page)
    assert_retained(page, orig, store_before, 'round2-closed')
    screen = health_screen(page)
    assert '350 mL' in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} water more 350mL withdraw-confirm Esc round1, reload, Esc round2 retry; confirmation closed both rounds, record kept (deleted_at null), storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA water delete Esc retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:32+08:00\n'
    'entry: edit sheet data-action=observationDelete (撤回這筆紀錄) -> form[data-form=observationDelete] 確認撤回這一筆/取消; round1 Esc, close+reload same storage, round2 reopen confirmation Esc again\n'
    'distinct from water delete-Esc-cancel 500mL Esc x2 same session and water delete-outside-retry 240mL backdrop x2 per round: water more 350mL Esc + reload + Esc retry\n'
    'setup: single water observation status=more amount=350mL note=QA原始備註飲水刪除Esc二次取消 (fake data, guest)\n'
    'finding: Esc closes withdraw confirmation in both rounds; record retained\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS water delete esc retry cancel')
