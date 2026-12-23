"""QA: water delete confirmation - Esc twice (item 64).

Water records are health_observations with kind='water'. Their deletion
entry is the observation withdraw flow: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消'); there is
no recordDelete arm for observations. Distinct from PR #109 cancel-button path: Esc cancels; backdrop click is a baseline no-op FINDING (confirmation stays, record kept, Esc then closes). Cancelling that confirmation must
keep the water record (status=more, 500 mL), keep localStorage
byte-identical, and the record must still exist after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T12:09:00+08:00'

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
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA飲水Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create water observation via UI form: status=more, amount=500 mL
    page.evaluate("observationForm('water')")
    form = page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=more]').check()
    form.locator('[name=amount]').fill('500')
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    rec = json.loads(orig)
    assert rec['amount'] == 500 and rec['status'] == 'more' and rec['kind'] == 'water', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert '500 mL' in screen, screen[:1000]
    # open edit, tap delete (withdraw) -> confirmation modal (force-assert)
    page.locator('[data-action=editObservation]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=observation]')
    assert form.locator('[name=amount]').input_value() == '500'
    assert form.locator('input[name=status][value=more]').is_checked()
    del_btn = page.locator('[data-action=observationDelete]')
    assert del_btn.count() == 1, 'observationDelete button expected in edit sheet'
    assert '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
    del_btn.click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'delete/withdraw confirmation form should appear'
    modal_text = page.locator('.modal').inner_text()
    assert '確認撤回觀察' in modal_text, modal_text[:500]
    assert '喝水' in modal_text and '500' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    cancel = confirm.locator('[data-action=close]')
    assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'water-delete-esc-cancel-{width}.png'))
    # Esc cancels twice: first Esc, reopen withdraw confirm, Esc again
    for attempt in (1,2):
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0, f'confirm should close after Esc #{attempt}'
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
        if attempt==1:
            # edit sheet may still be open; reopen withdraw confirm
            if page.locator('[data-action=observationDelete]').count()==0:
                page.locator('[data-action=editObservation]').first.click(); page.wait_for_timeout(200)
            page.locator('[data-action=observationDelete]').click(); page.wait_for_timeout(300)
            assert page.locator('form[data-form=observationDelete]').count()==1
            assert '500' in page.locator('.modal').inner_text()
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
    assert after == orig, f'record changed/deleted after delete-cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    screen = health_screen(page)
    assert '500 mL' in screen, screen[:1000]
    # reload with same storage (simulation, not a full restart)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert '500 mL' in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} water more 500mL Esc cancels delete-confirm twice; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA water delete-confirm cancel (Esc twice, item 64)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T12:09+08:00\n'
    'delete entry: withdraw confirmation modal (edit sheet data-action=observationDelete -> form[data-form=observationDelete] 確認撤回這一筆/取消), no recordDelete arm for observations; distinct from PR #109 cancel-button path: Esc cancels twice (reopen confirm, Esc again)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS water delete esc cancel')
