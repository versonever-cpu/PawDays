"""QA: grooming record delete armed-confirm cancelled by Esc, retry round.
Distinct from qa-aries-grooming-delete-esc-cancel (same sheet, arm->Esc->re-arm->Esc):
here round1 arm->Esc, close sheet, reopen edit, round2 arm->Esc again.
Grooming shares diary form (groomingMenu->groomingDiary 洗澡, note prefix
'美容／護理｜洗澡'), stored as diary_entries, note QA原始備註美容刪除Esc二次取消.
Delete is two-tap arm (data-action=diaryDelete in diaryEdit sheet).
Entry+storage byte-identical, reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def diary_screen(page):
    page.evaluate("meta.tab='diary';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def assert_armed(btn):
    assert btn.get_attribute('data-confirm')=='1'; assert '再按一次確認刪除日記' in btn.inner_text(); assert 'pd-armed' in (btn.get_attribute('class') or '')
def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None; assert '刪除這篇日記' in btn.inner_text(); assert 'pd-armed' not in (btn.get_attribute('class') or '')
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-24T01:23:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA美容刪除Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')"); page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click(); page.wait_for_timeout(200)
    form=page.locator('form[data-form=diary]')
    assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value()
    form.locator('[name=occurred_on]').fill('2026-12-22')
    form.locator('[name=note]').fill('美容／護理｜洗澡\nQA原始備註美容刪除Esc二次取消')
    form.locator('button[type=submit]').click(); page.wait_for_function('(meta.state.diary_entries||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.diary_entries[0])"); rec=json.loads(orig)
    assert rec.get('occurred_on')=='2026-12-22' and 'QA原始備註美容刪除Esc二次取消' in rec.get('note',''),orig
    assert 'QA原始備註美容刪除Esc二次取消' in diary_screen(page)
    store_before=page.evaluate("JSON.stringify(__store)")
    outcomes=[]
    for rnd in range(2):
        page.locator('[data-action=editDiary]').first.click(); page.wait_for_timeout(200)
        btn=page.locator('[data-action=diaryDelete]'); assert btn.count()==1; assert_disarmed(btn)
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        if rnd==0: page.screenshot(path=str(HERE/'evidence'/f'grooming-delete-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        sheet_open=page.locator('form[data-form=diaryEdit]').count()>0
        if sheet_open: assert_disarmed(btn)
        outcomes.append(sheet_open)
        assert page.evaluate("(meta.state.diary_entries||[]).length")==1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert 'QA原始備註美容刪除Esc二次取消' in diary_screen(page)
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-24T01:23:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])")==orig; assert 'QA原始備註美容刪除Esc二次取消' in diary_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
    browser.close(); RESULTS.append(f'PASS width={width} grooming 洗澡 2026-12-22 delete armed Esc-cancelled x2 rounds (close/reopen between), sheet_open_after_esc={outcomes}; entry kept, storage byte-identical, present after reload'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA grooming delete Esc retry cancel (洗澡 entry)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\napp.js SHA-256 922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei\nshared form: grooming uses diary form (note prefix 美容／護理｜洗澡), stored in diary_entries; delete entry: two-tap arm in diaryEdit (diaryDelete); round1 arm+Esc, close/reopen, round2 arm+Esc; armed force-asserted+screenshotted\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud/real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming delete esc retry cancel')
