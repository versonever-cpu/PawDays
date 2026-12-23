"""QA: diary delete outside/backdrop retry cancel.
Distinct from diary delete-outside (happy, tap modal title
twice with re-arm between), diary delete confirm-cancel,
diary delete Esc x2: here a calm diary (mood=calm, note
'QA原始備註日記刪除點外二次取消') armed two-tap delete confirm
(data-action=diaryDelete inside diaryEdit sheet) receives TWO
backdrop/outside clicks in a row per round; the edit sheet is then
closed/reopened and the double outside click is repeated (retry
round). Each outside click's effect (sheet open? still armed?) is
recorded honestly; the entry must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE = 'QA原始備註日記刪除點外二次取消'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def diary_screen(page):
    page.evaluate("meta.tab='diary';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def sheet_state(page):
    form = page.locator('form[data-form=diaryEdit]')
    if form.count() == 0:
        return (False, None)
    btn = page.locator('[data-action=diaryDelete]')
    armed = btn.count() == 1 and btn.get_attribute('data-confirm') == '1'
    return (True, armed)

def assert_retained(page, orig, store_before, where):
    assert page.evaluate("(meta.state.diary_entries||[]).length") == 1, where
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig, where
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

def open_edit_and_arm(page, width, screenshot=False):
    page.locator('[data-action=editDiary]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=diaryDelete]')
    assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
    assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
    btn.scroll_into_view_if_needed()
    btn.click()
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
    if screenshot:
        page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-outside-retry-cancel-{width}.png'))
    return btn

def close_sheet(page):
    if page.locator('form[data-form=diaryEdit]').count():
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
    assert page.locator('form[data-form=diaryEdit]').count() == 0

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T16:19:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA日記刪除點外二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    diary_screen(page)
    page.locator('[data-action=addDiary]').first.click()
    form = page.locator('form[data-form=diary]')
    form.locator('[name=mood]').select_option('calm')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert rec.get('mood') == 'calm' and NOTE in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert NOTE in diary_screen(page)
    rounds = []
    for rnd in (1, 2):
        open_edit_and_arm(page, width, screenshot=(rnd == 1))
        outcomes = []
        for click in (1, 2):
            open_now, _ = sheet_state(page)
            if not open_now:
                outcomes.append('already-closed')
                continue
            box = page.locator('.modal').first.bounding_box()
            # Click well above the bottom sheet, on the backdrop itself.
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(250)
            outcomes.append(sheet_state(page))
            assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
        rounds.append(outcomes)
        close_sheet(page)
        assert NOTE in diary_screen(page)
        assert_retained(page, orig, store_before, f'round{rnd}-closed')
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T16:19:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    assert NOTE in diary_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for r in rounds for o in r]
    if all(o == (True, False) or o == 'already-closed' for o in flat):
        finding = '; backdrop/outside click disarms the armed delete (sheet state per click recorded above)'
    elif any(o == (True, True) for o in flat):
        finding = '; FINDING backdrop/outside click does NOT disarm armed delete in at least one click (entry kept, sheet closed/reopened for retry round)'
    else:
        finding = '; backdrop/outside click closes the edit sheet (entry kept, reopened for retry round)'
    RESULTS.append(f'PASS width={width} calm diary delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, entry kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA diary delete outside/backdrop retry cancel (calm diary)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T16:19+08:00\n'
    'entry: diaryEdit sheet two-tap arm (data-action=diaryDelete), backdrop click x2 per round, close/reopen sheet and retry x2\n'
    'distinct from happy tap-title x2, confirm-cancel, Esc x2: calm diary double backdrop click + reopen retry\n'
    'setup: single calm diary note=QA原始備註日記刪除點外二次取消 (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS diary delete outside retry cancel')
