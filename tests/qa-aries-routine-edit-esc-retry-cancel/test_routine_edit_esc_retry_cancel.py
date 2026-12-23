"""QA: routine edit - Esc retry cancel, title change not saved.
Nail routine edited via form[data-form=routine] (whitelist). Round1 title
changed, Esc (focused: record warning count), blur+Esc warning, Esc again
keeps warning, discardDraft closes. Reopen (title restored), change to a
different title, repeat. Baseline 14da2fd6. Chromium 390/320.
WebKit NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T00:27:00+08:00'
TITLE='QA剪指甲例行編輯Esc二次取消'; DUE='2026-12-28'
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health(page): page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(300)
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA例行編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health(page); page.locator('[data-action=addRoutine]:visible').first.click()
    form=page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=nail]').click(); page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value()=='nail'
    form.locator('[name=title]').fill(TITLE); form.locator('[name=next_due_on]').fill(DUE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='nail'"); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.care_routines[0])"); rec=json.loads(orig)
    assert rec['title']==TITLE and rec['next_due_on']==DUE,orig
    store_before=page.evaluate("JSON.stringify(__store)"); health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()
    focused_warn=[]
    for attempt in (1,2):
        page.locator('[data-action=editRoutine]:visible').first.click(); page.wait_for_timeout(200)
        form=page.locator('form[data-form=routine]'); assert form.count()==1
        assert form.locator('[name=title]').input_value()==TITLE
        new='QA不應儲存例行Esc第一輪' if attempt==1 else 'QA不應儲存例行Esc第二輪不同值'
        form.locator('[name=title]').fill(new)
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count()==1,'focused Esc silently closed'
        focused_warn.append(page.locator('[data-draft-warning]').count())
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count()==1
        w=page.locator('[data-draft-warning]'); assert w.count()==1,'warning expected'
        assert '還有未儲存的修改' in w.inner_text()
        if attempt==1: page.screenshot(path=str(HERE/'evidence'/f'routine-edit-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count()==1 and page.locator('[data-draft-warning]').count()==1
        page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count()==0
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
    health(page); assert TITLE in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors,errors; browser.close()
    RESULTS.append(f'PASS width={width} nail routine title edit Esc-retry-cancel x2 different values focused-Esc warning={focused_warn} blur+Esc warning kept on 2nd Esc discardDraft, not saved, storage byte-identical, reload unchanged; FINDING focused-Esc no warning form stays' if focused_warn==[0,0] else f'PASS width={width} focused-Esc warning={focused_warn}')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA routine edit Esc retry cancel\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nChromium 390/320 Asia/Taipei fixed clock 2026-12-24T00:27+08:00\nnail routine title changed Esc-cancel, reopen restored, different title Esc-cancel again; focused-Esc/blur+Esc/discardDraft recorded in PASS lines\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN\nCloud/real device: NOT_RUN\n')
print('PASS routine edit esc retry cancel')
