"""QA: grooming haircut record delete Esc-cancel x2 keeps the record.
Grooming shares diary form (groomingMenu->groomingDiary, note prefix
'美容／護理｜梳毛'), stored as diary_entries. Delete is two-tap arm
(data-action=diaryDelete inside diaryEdit sheet), no confirm dialog:
first tap arms ('再按一次確認刪除日記（照片保留）', data-confirm=1,
.pd-armed); Esc cancels/disarm, record+localStorage byte-identical,
present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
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
    page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA剪毛美容刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')")
    page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="梳毛"]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '美容／護理｜梳毛' in form.locator('[name=note]').input_value()
    form.locator('[name=occurred_on]').fill('2026-12-21')
    form.locator('[name=note]').fill('美容／護理｜梳毛\nQA剪毛美容Esc取消不刪除')
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert rec.get('occurred_on') == '2026-12-21' and 'QA剪毛美容Esc取消不刪除' in rec.get('note',''), orig
    screen = diary_screen(page)
    assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
    store_before = page.evaluate("JSON.stringify(__store)")
    page.locator('[data-action=editDiary]').first.click()
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=diaryDelete]')
    assert btn.count() == 1, 'diaryDelete button expected in edit sheet'
    assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
    btn.click()
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
    assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
    assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or '')
    assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    # second time: re-arm, screenshot armed state, Esc again
    btn.click(); page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1' and '再按一次確認刪除日記' in btn.inner_text() and 'pd-armed' in (btn.get_attribute('class') or '')
    page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-esc-cancel-{width}.png'))
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None and '刪除這篇日記' in btn.inner_text() and 'pd-armed' not in (btn.get_attribute('class') or '')
    assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    _sb,_sa=json.loads(store_before),json.loads(page.evaluate("JSON.stringify(__store)")); assert _sa==_sb, 'storage changed: '+str({k:(_sb.get(k),_sa.get(k)) for k in set(_sb)|set(_sa) if _sb.get(k)!=_sa.get(k)})[:1500]
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    screen = diary_screen(page)
    assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before
    # scroll record into view for screenshot evidence
    page.evaluate("(()=>{const els=[...document.querySelectorAll('#screen *')];const el=els.find(e=>e.children.length===0&&e.textContent.includes('QA剪毛美容Esc取消不刪除'));if(el)el.scrollIntoView({block:'center'})})()")
    page.wait_for_timeout(200)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    screen = diary_screen(page)
    assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} grooming haircut 2026-12-21 delete armed then Esc-cancelled twice; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming delete Esc-cancel x2 (item 60)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:12+08:00\n'
    'shared form: grooming uses diary form (note prefix 美容／護理｜梳毛, haircut 剪毛美容 in note (baseline grooming options 洗澡/剪指甲/刷牙/梳毛, no 剪毛)), stored in diary_entries; delete entry: two-tap arm inside diaryEdit sheet (data-action=diaryDelete), no confirm dialog; cancel via Esc twice (arm->Esc->re-arm->Esc; tap-elsewhere / 5s auto-cancel not exercised)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming delete esc cancel')
