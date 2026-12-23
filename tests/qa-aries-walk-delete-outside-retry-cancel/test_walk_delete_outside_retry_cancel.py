"""QA item 122: walk record delete outside/backdrop retry cancel.
Distinct from walk delete-outside (15-min, tap modal title x2 with
re-arm between), walk delete confirm-cancel / Esc-cancel, and items
111-121 delete-outside-retry: here a 32-min walk
(QA散步刪除點外二次取消) two-tap armed delete confirm (recordDelete,
activityEdit sheet) receives TWO backdrop/outside clicks in a row per
round; sheet is then closed, edit reopened, delete re-armed, and the
double backdrop click repeated (retry round). Each click's effect
(sheet open?, armed?) recorded honestly; record must be kept and
storage byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE = 'QA散步刪除點外二次取消'
CLOCK = '2026-12-23T17:15:00+08:00'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def walk_screen(page):
    page.evaluate("meta.tab='walk';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def armed(btn):
    return btn.count() == 1 and btn.get_attribute('data-confirm') == '1'

def open_armed(page):
    walk_screen(page)
    page.locator('#screen [data-action=activityEdit]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=activityEdit]').count() == 1
    btn = page.locator('.modal [data-action=recordDelete]')
    assert btn.count() == 1 and not armed(btn), 'delete must start disarmed'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
    assert armed(btn), 'delete must arm on first tap'
    assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
    return btn

def run(pw, width):
    b = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA散步點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    walk_screen(page)
    page.locator('[data-action=addActivity]').first.click()
    form = page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk')
    form.locator('[name=start_time]').fill('07:30')
    form.locator('[name=minutes]').fill('32')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    rec = json.loads(orig)
    assert rec.get('duration_seconds') == 1920 and NOTE in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = walk_screen(page)
    assert NOTE in screen, screen[:1000]
    assert page.locator('#screen [data-action=recordDelete]').count() == 0
    rounds = []
    for rnd in (1, 2):
        btn = open_armed(page)
        if rnd == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'walk-delete-outside-retry-cancel-{width}.png'))
        outcomes = []
        for click in (1, 2):
            if page.locator('form[data-form=activityEdit]').count() == 0:
                outcomes.append('already-closed'); continue
            box = page.locator('.modal').bounding_box()
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(400)
            sheet_open = page.locator('form[data-form=activityEdit]').count() > 0
            outcomes.append((sheet_open, armed(btn) if sheet_open else False))
            assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1, f'deleted round{rnd}-backdrop{click}'
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
        rounds.append(outcomes)
        if page.locator('form[data-form=activityEdit]').count():
            assert not armed(btn), f'still armed after backdrop x2 round{rnd}'
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        screen = walk_screen(page)
        assert NOTE in screen, (f'after round{rnd}', screen[:1000])
    store = json.loads(store_before)
    page.close()
    page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
    screen = walk_screen(page)
    assert NOTE in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    b.close()
    flat = [o for r in rounds for o in r]
    if all(o == (True, False) for o in flat):
        finding = '; FINDING backdrop click 1 disarms armed delete confirm, sheet stays open; click 2 stays disarmed, sheet still open (both rounds, reopened retry)'
    elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[0]) for o in flat):
        finding = '; backdrop click closes the edit sheet in at least one click (record kept, reopened for retry round)'
    else:
        finding = '; backdrop outcomes mixed (record kept, reopened for retry round)'
    RESULTS.append(f'PASS width={width} walk 32min {NOTE} delete armed, backdrop/outside x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item122 walk record delete outside/backdrop retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T17:15+08:00\n'
    'entry: walk list activityEdit sheet two-tap arm data-action=recordDelete (walk_sessions), backdrop click x2 per round, close sheet, reopen edit, re-arm and retry x2\n'
    'distinct from walk delete-outside tap-title x2, confirm-cancel, Esc-cancel, items111-121 delete-outside-retry: 32-min walk, double backdrop click + reopen retry\n'
    f'setup: single walk record minutes=32 note={NOTE} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk delete outside retry cancel')
