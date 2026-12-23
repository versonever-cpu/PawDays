"""QA: diary delete Esc-cancel twice keeps the entry.
Distinct from qa-aries-diary-delete-cancel (PR #71): this uses a low-mood
diary entry (mood=other, note 'QA心情低落Esc取消不刪除日記'; baseline mood
options are happy/calm/playful/tired/other, no dedicated low/sad value) and
cancels the armed two-tap delete confirm (data-action=diaryDelete inside
the diaryEdit sheet, '再按一次確認刪除日記（照片保留）', data-confirm=1,
.pd-armed) with Escape twice (arm -> Esc -> re-arm -> Esc).
Both must disarm, restore the original label, keep the entry and
localStorage byte-identical, and the entry must survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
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

def assert_armed(btn):
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T11:20:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA日記Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    diary_screen(page)
    page.locator('[data-action=addDiary]').first.click()
    form = page.locator('form[data-form=diary]')
    form.locator('[name=mood]').select_option('other')
    form.locator('[name=note]').fill('QA心情低落Esc取消不刪除日記')
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert rec.get('mood') == 'other' and 'QA心情低落Esc取消不刪除日記' in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
    page.locator('[data-action=editDiary]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=diaryDelete]')
    assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    # Esc cancel #1
    btn.click(); page.wait_for_timeout(200); assert_armed(btn)
    page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-esc-cancel-{width}.png'))
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    assert_disarmed(btn)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc #1'
    # Esc cancel #2 (re-arm)
    btn.click(); page.wait_for_timeout(200); assert_armed(btn)
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    assert_disarmed(btn)
    assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc #2'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T11:20:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} low-mood diary delete armed, cancelled by Escape twice; entry kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA diary delete Esc cancel x2 (low-mood entry)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, clock 2026-12-23T11:20+08:00\n'
    'entry: mood=other (baseline moods happy/calm/playful/tired/other, no low/sad value), note QA心情低落Esc取消不刪除日記; distinct from PR #71 diary delete-cancel\n'
    'confirm entry: two-tap arm inside diaryEdit sheet (data-action=diaryDelete); armed state force-asserted and screenshotted; Escape cancels twice (arm->Esc->re-arm->Esc)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS diary delete esc cancel')
