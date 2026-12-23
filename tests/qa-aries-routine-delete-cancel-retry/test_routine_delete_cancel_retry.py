"""QA: nail routine delete-cancel-retry via sheet close button.
Two rounds: arm delete, press .modal-top [data-action=close] (not Esc/backdrop),
reopen (disarmed), arm again, close again. Record kept, storage identical.
Baseline 14da2fd6. Chromium 390/320. WebKit/cloud/real NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
ORIG,DATE='QA剪指甲例行刪除關閉取消二次','2027-01-24'
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(s)=>{window.__store=s||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health(p): p.evaluate("meta.tab='health';render()"); p.wait_for_timeout(300)
def run(pw,width):
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=b.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:37:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page); page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA剪指甲關閉二次')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health(page); page.locator('[data-action=addRoutine]:visible').first.click()
    form=page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=nail]').click(); page.wait_for_timeout(200)
    form.locator('[name=title]').fill(ORIG); form.locator('[name=next_due_on]').fill(DATE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1"); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.care_routines[0])"); store_before=page.evaluate("JSON.stringify(__store)")
    outcomes=[]
    for i in (1,2):
        health(page); page.locator('[data-action=editRoutine]:visible').first.click()
        form=page.locator('form[data-form=routine]'); form.wait_for()
        assert form.locator('[name=title]').input_value()==ORIG
        btn=page.locator('[data-action=routineDelete]'); assert '刪除這個例行照護' in btn.inner_text()
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm')=='1' and '再按一次確認刪除' in btn.inner_text()
        if i==1: page.screenshot(path=str(HERE/'evidence'/f'routine-delete-cancel-retry-{width}.png'))
        page.locator('.modal-top [data-action=close]').first.click(); page.wait_for_timeout(300)
        sheet=page.locator('form[data-form=routine]').count()>0
        warn=page.locator('text=還有未儲存的修改').count()
        outcomes.append((sheet,warn))
        assert not sheet and warn==0, outcomes
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
    assert page.evaluate("JSON.stringify(__store)")==store_before
    store=json.loads(store_before); page.close()
    page=b.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time('2026-12-23T11:37:00+08:00')
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function('meta.state.care_routines?.length===1'); health(page)
    assert ORIG in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
    b.close(); RESULTS.append(f'PASS width={width} routine delete armed then ✕-cancelled twice outcomes={outcomes}; record kept storage identical reload ok'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA routine delete-cancel-retry\nbaseline 14da2fd6f727c0d43f18afae537049c3e4371e3e\napp.js SHA-256 922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1\nChromium 390/320 guest fake data\n'+'\n'.join(RESULTS)+'\nWebKit/cloud/real: NOT_RUN\n')
print('PASS')
