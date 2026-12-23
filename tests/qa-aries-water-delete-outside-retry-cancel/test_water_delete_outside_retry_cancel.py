"""QA item 124: water record withdraw (delete) confirmation -
outside/backdrop click retry (close, reopen, outside again).

Distinct from item 78/PR #154 (water 180 mL, backdrop x2 in a single
open), PR #109 (cancel button), PR #126 (260 mL, Esc + single
backdrop) and PR #140 (500 mL, Esc x2): this item uses a water
observation (kind=water, status=less, 240 mL, fake data, guest).
Per round it clicks outside the withdraw confirmation modal
(form[data-form=observationDelete]) on the backdrop TWICE in a row,
recording honestly whether each outside click dismisses the
confirmation, then Esc-closes if still open, REOPENS the
confirmation and repeats the double outside click (retry round).
Record must be retained either way. localStorage byte-identical,
unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T17:26:00+08:00'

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
    assert '240 mL' in screen, screen[:1000]
    page.locator('[data-action=editObservation]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=observation]')
    assert form.locator('[name=amount]').input_value() == '240'
    assert form.locator('input[name=status][value=less]').is_checked()
    del_btn = page.locator('[data-action=observationDelete]')
    assert del_btn.count() == 1 and '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
    del_btn.click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'withdraw confirmation form should appear'
    modal_text = page.locator('.modal').inner_text()
    assert '確認撤回觀察' in modal_text, modal_text[:500]
    assert '喝水' in modal_text and '240' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    cancel = confirm.locator('[data-action=close]')
    assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
    return confirm

def assert_retained(page, orig, store_before, label):
    after = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations.find(r=>r.kind==='water').deleted_at"), label
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA飲水刪除點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("observationForm('water')")
    form = page.locator('form[data-form=observation]'); form.wait_for()
    form.locator('input[name=status][value=less]').check()
    form.locator('[name=amount]').fill('240')
    if form.locator('[name=note]').count() and form.locator('[name=note]').is_visible():
        form.locator('[name=note]').fill('QA原始備註飲水刪除點外二次取消')
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    page.wait_for_timeout(400)
    close_modals(page)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    rec = json.loads(orig)
    assert rec['amount'] == 240 and rec['status'] == 'less' and rec['kind'] == 'water', orig
    assert not rec.get('deleted_at'), rec
    store_before = page.evaluate("JSON.stringify(__store)")

    rounds = []
    for rnd in (1, 2):
        open_confirm(page)
        if rnd == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'water-delete-outside-retry-cancel-{width}.png'))
        dismissed = []
        for click in (1, 2):
            if page.locator('form[data-form=observationDelete]').count() == 0:
                dismissed.append('already-closed')
                continue
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            # Click well above the bottom sheet, on the backdrop itself.
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            gone = page.locator('form[data-form=observationDelete]').count() == 0
            dismissed.append(gone)
            assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
        rounds.append(dismissed)
        if page.locator('form[data-form=observationDelete]').count():
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observationDelete]').count() == 0, f'Esc after round{rnd} outside x2 should close'
        close_modals(page)
        assert_retained(page, orig, store_before, f'round{rnd}-closed')

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
    screen = health_screen(page)
    assert '240 mL' in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [d for r in rounds for d in r]
    finding = '' if all(d is True or d == 'already-closed' for d in flat) else '; FINDING backdrop/outside click does NOT dismiss confirmation (record kept, Esc then closes, reopened for retry round)'
    RESULTS.append(f'PASS width={width} water less 240mL withdraw-confirm outside/backdrop x2 per round, reopened retry round, dismissed per round={rounds}, record kept (deleted_at null), storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA water delete outside/backdrop retry cancel (item 124)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T17:26+08:00\n'
    'entry: edit sheet data-action=observationDelete (撤回這筆紀錄) -> form[data-form=observationDelete] 確認撤回這一筆/取消, backdrop click x2 per round, Esc close, reopen and retry x2\n'
    'distinct from item 78/PR #154 water 180mL backdrop x2 single-open, PR #109 cancel-button, PR #126 260mL Esc+single backdrop, PR #140 500mL Esc x2: water less 240mL double outside-click + reopen retry\n'
    'setup: single water observation status=less amount=240mL note=QA原始備註飲水刪除點外二次取消 (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS water delete outside retry cancel')
