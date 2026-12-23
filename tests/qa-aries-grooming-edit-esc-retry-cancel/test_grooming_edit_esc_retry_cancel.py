"""QA: grooming diary edit - Esc retry cancel.
Grooming diary-backed (groomingMenu->groomingDiary 梳毛, diary_entries,
edit form[data-form=diaryEdit] whitelist). Two rounds different unsaved
notes; each: focused Esc, blur+Esc warning, Esc again, discardDraft.
Reopen proves unsaved. Baseline 14da2fd6. Chromium 390/320.
WebKit/cloud/real: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T00:43:00+08:00'
ORIG_TAG='QA原始備註美容編輯Esc二次取消'; ORIG_NOTE=f'美容／護理｜梳毛\n{ORIG_TAG}'
NEW_TAGS=['QA不應儲存的美容Esc二次第一輪','QA不應儲存的美容Esc二次第二輪不同值']
NEW_NOTES=[f'美容／護理｜梳毛\n{t}' for t in NEW_TAGS]
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def diary_screen(page):
    page.evaluate("meta.tab='diary';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def assert_original(page,label):
    s=diary_screen(page); assert ORIG_TAG in s,(label,s[:1000])
    for t in NEW_TAGS: assert t not in s,(label,s[:1000])
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA美容編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')"); page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="梳毛"]').first.click(); page.wait_for_timeout(200)
    form=page.locator('form[data-form=diary]'); form.locator('[name=note]').fill(ORIG_NOTE); form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.diary_entries[0])"); assert_original(page,'before'); page.wait_for_timeout(500)
    store_before=page.evaluate("JSON.stringify(__store)"); all_outcomes=[]
    for attempt,(new_note,new_tag) in enumerate(zip(NEW_NOTES,NEW_TAGS),1):
        diary_screen(page); page.locator('[data-action=editDiary]').first.click(); page.wait_for_timeout(200)
        form=page.locator('form[data-form=diaryEdit]'); assert form.count()==1
        assert ORIG_TAG in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(new_note); form.locator('[name=note]').focus()
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        focused_closed=form.count()==0; focused_warning=page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])")==orig
        if not focused_closed:
            page.evaluate("document.activeElement && document.activeElement.blur()"); page.keyboard.press('Escape'); page.wait_for_timeout(300)
        blur_warning=page.locator('[data-draft-warning]').count()
        if attempt==1:
            (HERE/'evidence').mkdir(exist_ok=True); page.screenshot(path=str(HERE/'evidence'/f'grooming-edit-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        esc2_warning=page.locator('[data-draft-warning]').count(); esc2_closed=form.count()==0
        all_outcomes.append((focused_closed,focused_warning,blur_warning,esc2_warning,esc2_closed))
        assert page.evaluate("JSON.stringify(__store)")==store_before
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(400)
        assert form.count()==0
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        assert_original(page,f'round {attempt}')
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])")==orig; assert_original(page,'reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors; browser.close()
    finding='; FINDING focused-Esc no warning/no close/no save both rounds, blur+Esc warning, Esc again warning retained, discardDraft closes' if all(o==(False,0,1,1,False) for o in all_outcomes) else f'; FINDING outcomes={all_outcomes}'
    RESULTS.append(f'PASS width={width} grooming edit Esc retry x2 outcomes(focused_closed,focused_warning,blur_warning,esc2_warning,esc2_closed)={all_outcomes}, changes not saved, original kept, storage byte-identical, reload unchanged{finding}'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA grooming edit Esc retry cancel\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nChromium 390/320 Asia/Taipei fixed 2026-12-24T00:43+08:00 fake guest\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN\nCloud/real device: NOT_RUN\n')
print('PASS grooming edit esc retry cancel')
