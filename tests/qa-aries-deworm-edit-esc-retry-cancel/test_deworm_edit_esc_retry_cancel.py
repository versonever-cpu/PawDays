"""QA: deworming routine edit - Esc retry cancel x2.
Distinct from PR #163 deworm edit Esc-cancel and item133 deworm edit
outside-retry: deworming routine (kind=deworm, due 2027-01-22, title
QA驅蟲例行編輯Esc二次取消) edited via form[data-form=routine]
(whitelist), title changed, focused Esc, blur+Esc warning, Esc again,
discardDraft; reopen (title back to original), different new title,
Esc sequence again. Changed titles never saved; storage byte-identical,
unchanged after reload. Baseline 14da2fd6. Chromium 390/320.
WebKit NOT verified."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T00:36:00+08:00'
TITLE='QA驅蟲例行編輯Esc二次取消'
NEW=['QA不應儲存的驅蟲Esc二次標題修改一','QA不應儲存的驅蟲Esc二次標題修改二']
DUE='2027-01-22'
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health(page): page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(300)
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health(page); page.locator('[data-action=addRoutine]:visible').first.click()
    form=page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=deworm]').click(); page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value()=='deworm'
    form.locator('[name=title]').fill(TITLE); form.locator('[name=next_due_on]').fill(DUE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'"); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.care_routines[0])"); rec=json.loads(orig)
    assert rec['title']==TITLE and rec['next_due_on']==DUE,orig
    store_before=page.evaluate("JSON.stringify(__store)"); health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()
    all_out=[]
    for attempt in (1,2):
        page.locator('[data-action=editRoutine]:visible').first.click(); page.wait_for_timeout(200)
        form=page.locator('form[data-form=routine]'); assert form.count()==1
        assert form.locator('[name=title]').input_value()==TITLE
        form.locator('[name=title]').fill(NEW[attempt-1]); form.locator('[name=title]').focus()
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        focused_closed=page.locator('form[data-form=routine]').count()==0
        focused_warn=page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
        if not focused_closed and focused_warn==0:
            page.evaluate("document.activeElement&&document.activeElement.blur()")
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
        blur_warn=page.locator('[data-draft-warning]').count()
        if attempt==1:
            (HERE/'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE/'evidence'/f'deworm-edit-esc-retry-cancel-{width}.png'))
        if blur_warn:
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
        warn_retained=page.locator('[data-draft-warning]').count()
        all_out.append((focused_closed,focused_warn,blur_warn,warn_retained))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(400)
        assert page.locator('form[data-form=routine]').count()==0,'sheet closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        health(page); section=page.locator('section.care-routines').inner_text()
        assert TITLE in section and all(t not in section for t in NEW)
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
    health(page); section=page.locator('section.care-routines').inner_text()
    assert TITLE in section and all(t not in section for t in NEW)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors,errors; browser.close()
    finding='; FINDING focused-Esc warning=0 (no warning/close/save), blur+Esc shows unsaved warning, Esc retains warning, discardDraft closes' if all(o==(False,0,1,1) for o in all_out) else f'; FINDING outcomes(focused_closed,focused_warn,blur_warn,warn_retained)={all_out}'
    RESULTS.append(f'PASS width={width} deworming routine {TITLE} due {DUE} title edit Esc-cancel, reopen, retry Esc-cancel outcomes={all_out}, not saved, original kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA deworm edit Esc retry cancel x2 (kind=deworm)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:36+08:00\nedit entry form[data-form=routine] kind=deworm whitelist; title changed, focused Esc, blur+Esc, Esc again, discardDraft, reopen original, different title, Esc sequence again; never saved\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm edit esc retry cancel')
