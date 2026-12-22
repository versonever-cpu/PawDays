"""QA: grooming/bath record edit-cancel must not save.
Note: grooming shares the diary form (groomingMenu -> groomingDiary opens
addDiary with note prefix '美容／護理｜洗澡'); stored as diary_entries.
Edit date + item note, close, discard (force-asserted): record/display
unchanged, localStorage byte-identical, original after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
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

def diary_screen(page):
    page.evaluate("meta.tab='diary';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:34:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA美容')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # grooming entry: menu -> 洗澡 (shared diary form, prefixed note)
    page.evaluate("handleAction('groomingMenu')")
    page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value(), form.locator('[name=note]').input_value()
    form.locator('[name=occurred_on]').fill('2026-12-20')
    form.locator('[name=note]').fill('美容／護理｜洗澡\nQA原始洗澡紀錄')
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert rec.get('occurred_on') == '2026-12-20' and 'QA原始洗澡紀錄' in rec.get('note',''), orig
    screen = diary_screen(page)
    assert 'QA原始洗澡紀錄' in screen, screen[:1000]
    store_before = page.evaluate("JSON.stringify(__store)")
    page.locator('[data-action=editDiary]').first.click()
    form = page.locator('form[data-form=diaryEdit]')
    assert form.locator('[name=occurred_on]').input_value() == '2026-12-20'
    assert 'QA原始洗澡紀錄' in form.locator('[name=note]').input_value()
    form.locator('[name=occurred_on]').fill('2026-12-21')
    form.locator('[name=note]').fill('美容／護理｜剪指甲\n改項目不應保存')
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=diaryEdit]').count() == 0
    after = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    assert after == orig, f'record changed after cancel: {after} vs {orig}'
    _sb, _sa = json.loads(store_before), json.loads(page.evaluate("JSON.stringify(__store)"))
    assert _sa == _sb, 'storage changed after cancel: ' + str({k: (_sb.get(k), _sa.get(k)) for k in set(_sb) | set(_sa) if _sb.get(k) != _sa.get(k)})[:800]
    screen = diary_screen(page)
    assert 'QA原始洗澡紀錄' in screen and '改項目不應保存' not in screen, screen[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:34:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    assert reloaded == orig, f'record changed after reload: {reloaded} vs {orig}'
    screen = diary_screen(page)
    assert 'QA原始洗澡紀錄' in screen and '改項目不應保存' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} grooming/bath date/item unchanged after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'shared form: grooming uses diary form (note prefix 美容／護理｜洗澡), stored in diary_entries\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:34+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming edit cancel')
