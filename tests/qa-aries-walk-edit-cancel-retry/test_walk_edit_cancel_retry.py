"""QA: walk edit-cancel-retry (sheet X close button, two rounds, different values).

Manual walk 40min note QA原始備註散步編輯關閉取消二次, edit via activityEdit,
change note, cancel with .modal-top [data-action=close] X (non-Esc non-backdrop);
reopen proves unsaved, different value, X again.
FINDING expected/recorded as-is: activityEdit not in sheetHasUnsavedChanges
whitelist, so X closes dirty sheet with no discard warning.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e Chromium 390/320.
WebKit/cloud/real: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
CLOCK='2026-12-24T07:30:00+08:00'
ORIG='QA原始備註散步編輯關閉取消二次'
NEW={1:'QA不應儲存的散步備註修改第一輪',2:'QA不應儲存的散步備註修改第二輪不同值'}
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def walk_screen(page):
    page.evaluate("meta.tab='walk';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA散步編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    walk_screen(page); page.locator('[data-action=addActivity]').first.click()
    form=page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk'); form.locator('[name=start_time]').fill('07:00'); form.locator('[name=minutes]').fill('40'); form.locator('[name=note]').fill(ORIG)
    form.locator('button[type=submit]').click(); page.wait_for_function('(meta.state.walk_sessions||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.walk_sessions[0])"); rec=json.loads(orig)
    assert rec.get('duration_seconds')==2400 and ORIG in rec.get('note',''),orig
    assert ORIG in walk_screen(page); page.wait_for_timeout(500); store_before=page.evaluate("JSON.stringify(__store)")
    outcomes=[]
    for attempt in (1,2):
        page.locator('#screen [data-action=activityEdit]').first.click(); page.wait_for_timeout(300)
        form=page.locator('form[data-form=activityEdit]'); assert form.count()==1
        assert form.locator('[name=note]').input_value()==ORIG
        form.locator('[name=note]').fill(NEW[attempt]); assert page.locator('[data-draft-warning]').count()==0
        if attempt==1:
            (HERE/'evidence').mkdir(exist_ok=True); page.screenshot(path=str(HERE/'evidence'/f'walk-edit-cancel-retry-{width}.png'))
        page.locator('.modal-top [data-action=close]').click(); page.wait_for_timeout(300)
        f=page.locator('form[data-form=activityEdit]').count(); w=page.locator('[data-draft-warning]').count(); outcomes.append((f,w))
        # handle either behavior honestly: if warning, discard
        if w:
            page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
            assert page.locator('form[data-form=activityEdit]').count()==0
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        screen=walk_screen(page); assert ORIG in screen and NEW[attempt] not in screen
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")==orig
    screen=walk_screen(page); assert ORIG in screen and NEW[1] not in screen and NEW[2] not in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors; browser.close()
    RESULTS.append(f'PASS width={width} walk edit-cancel-retry X outcomes={outcomes} note unsaved record kept storage byte-identical reload unchanged')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA walk edit-cancel-retry (X close, two rounds different values)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium widths 390/320 Asia/Taipei fixed clock 2026-12-24T07:30+08:00\nrecord manual walk 40min note QA原始備註散步編輯關閉取消二次; edit activityEdit form[data-form=activityEdit]; cancel .modal-top [data-action=close] X non-Esc non-backdrop; outcomes (form,warning) per round in PASS lines; activityEdit not in sheetHasUnsavedChanges whitelist\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN\nCloud/real device: NOT_RUN\n')
print('PASS walk edit cancel retry')
