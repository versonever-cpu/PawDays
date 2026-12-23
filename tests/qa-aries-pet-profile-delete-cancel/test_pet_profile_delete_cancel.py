"""QA: pet profile delete-cancel. Guest delete entry exists in petEdit modal
(data-action=deletePetStart -> form[data-form=petDelete], type pet name to
confirm, cancel button data-action=close). Filling confirm_name then cancelling
must keep pet, localStorage byte-identical, unchanged after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable). Cloud delete: not offered (guest only)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def home(page):
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:26:00+08:00')
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA毛孩')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.pets[0])"); store_before=page.evaluate("JSON.stringify(__store)")
    assert 'QA毛孩' in home(page)
    page.locator('[data-action=petProfile]').first.click(); page.locator('form[data-form=petEdit]').wait_for()
    btn=page.locator('[data-action=deletePetStart]')
    assert btn.count()==1,'guest delete entry expected in petEdit modal'
    btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(400)
    form=page.locator('form[data-form=petDelete]'); form.wait_for()
    assert '無法復原' in page.locator('.modal').inner_text()
    form.locator('[name=confirm_name]').fill('QA毛孩')
    page.screenshot(path=str(HERE/'evidence'/f'pet-profile-delete-cancel-{width}.png'))
    form.locator('[data-action=close]').click(); page.wait_for_timeout(300)
    assert page.locator('form[data-form=petDelete]').count()==0,'delete modal should close on cancel'
    assert page.evaluate("meta.state.pets.length")==1
    assert page.evaluate("JSON.stringify(meta.state.pets[0])")==orig,'pet changed after delete-cancel'
    assert page.evaluate("JSON.stringify(__store)")==store_before,'storage changed after delete-cancel'
    screen=home(page); assert 'QA毛孩' in screen,screen[:1000]
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time('2026-12-23T09:26:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("JSON.stringify(meta.state.pets[0])")==orig
    assert 'QA毛孩' in home(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),'horizontal overflow'
    assert not errors,errors
    browser.close(); RESULTS.append(f'PASS width={width} delete entry present (guest), confirm_name filled then cancel: pet kept, storage byte-identical, reload unchanged'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA pet profile delete-cancel\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:26+08:00\ndelete entry: guest-only data-action=deletePetStart in petEdit modal -> form[data-form=petDelete] (cloud: not offered, PD-21-04 note)\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile delete cancel')
