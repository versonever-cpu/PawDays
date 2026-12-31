"""F1 (board #7648, acceptance #7590): two user-data defects found by the QA cancel matrix (#218).
1. Diet batch: with the amount field still focused, ONE real tap on 「儲存 2 項」 saves exactly two records
   (WebKit lost that tap: the save button's text was rewritten on blur, which cancels the click).
2. Food inventory (supply) and walk edit (activityEdit): the FIRST Esc from a focused, changed field asks; 「繼續編輯」
   keeps the typed value and returns to that field, 「放棄修改」 restores the original; Esc with no change closes
   without asking. The first-Esc case is also checked on the diary form (same class, board #7691).
Guest mode, fake data, 390x844 and 320x568. PAWDAYS_BROWSER=webkit for WebKit. Exit 1 on any failure."""
from pathlib import Path
import os, json, shutil, sys
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
ENGINE = os.environ.get('PAWDAYS_BROWSER') or 'chromium'
SIZES = ((390, 844), (320, 568))
passed = 0
def ok(cond, label):
    global passed
    assert cond, 'FAIL ' + label
    passed += 1
def launch(pw):
    if ENGINE == 'webkit': return pw.webkit.launch()
    return pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)
def add_pet(page, name):
    page.evaluate("close&&document.querySelector('.modal')&&close()")
    page.evaluate("handleAction('addPet')")
    f = page.locator('form[data-form=pet]'); f.wait_for()
    f.locator('[name=name]').fill(name)
    f.locator('button:not([type=button])').last.click()
    page.wait_for_function("meta.state.pets.some(p=>p.name===%s)" % json.dumps(name))
    page.wait_for_timeout(300)
def tap(page, loc):
    """Real pointer tap at the control's centre (no synthetic click)."""
    loc.evaluate("e=>e.scrollIntoView({block:'center'})"); loc.page.wait_for_timeout(150); box = loc.bounding_box()
    page.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
def new_page(browser, w, h, store=None):
    page = browser.new_page(viewport={'width': w, 'height': h}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T22:30:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store); return page, errors

def batch_case(browser, w, h):
    page, errors = new_page(browser, w, h)
    add_pet(page, '假資料小黑'); add_pet(page, '假資料小白')   # current pet = 小白; 小黑 must stay untouched
    other = page.evaluate("meta.state.pets.find(p=>p.name==='假資料小黑').id"); cur = page.evaluate("currentPet().id")
    ok(other != cur, f'{w}: two pets, second is current')
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=observationGroup][data-id=diet]').first.click()
    form = page.locator('form[data-form=observationBatch]'); form.wait_for()
    form.locator('label:has(input[name=st_water][value=usual])').click()
    form.locator('label:has(input[name=st_dry][value=finished])').click()
    for row, amt in (('water', '180'), ('dry', '50')):
        if not form.locator(f'[name=amt_{row}]').is_visible():
            form.locator(f'[data-batch-row={row}] details.batch-more summary').click(); page.wait_for_timeout(150)
        tap(page, form.locator(f'[name=amt_{row}]')); page.keyboard.type(amt, delay=30)
    ok(page.evaluate("document.activeElement?.name") == 'amt_dry', f'{w}: amount field still focused before saving')
    btn = form.locator('[data-batch-submit]')
    ok('儲存 2 項' in btn.inner_text(), f'{w}: save button reads 儲存 2 項')
    tap(page, btn); page.wait_for_timeout(1500)
    rows = page.evaluate("(meta.state.health_observations||[]).map(o=>({pet:o.pet_id,kind:o.kind,status:o.status,amount:o.amount}))")
    ok(len(rows) == 2, f'{w}: ONE tap saves exactly two records, got {rows}')
    ok(all(r['pet'] == cur for r in rows), f'{w}: both records belong to the current pet {rows}')
    ok(sorted((r['kind'], r['amount']) for r in rows) == [('appetite', 50), ('water', 180)], f'{w}: saved values {rows}')
    ok(page.locator('form[data-form=observationBatch]').count() == 0, f'{w}: batch sheet closes after saving')
    page.wait_for_timeout(600)
    ok(page.evaluate("(meta.state.health_observations||[]).length") == 2, f'{w}: no duplicate after waiting')
    ok(page.evaluate("(meta.state.health_observations||[]).filter(o=>o.pet_id===%s).length" % json.dumps(other)) == 0, f'{w}: other pet has no records')
    store = json.loads(page.evaluate("JSON.stringify(__store)")); page.close()
    page, errors2 = new_page(browser, w, h, store)
    page.wait_for_function("meta.state.pets.length===2")
    ok(page.evaluate("(meta.state.health_observations||[]).length") == 2, f'{w}: two records after reload')
    ok(page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{w}: no horizontal overflow')
    ok(not errors and not errors2, f'{w}: no page errors {errors+errors2}')
    page.close()

def esc_flow(page, w, label, open_edit, field, new_value, read_saved, form_sel):
    """Real typing in a focused field, then ONE Esc must ask (no blur first). 繼續編輯 keeps the value and puts the caret
    back in the same field; Esc from that field asks again; 放棄修改 restores the original; no change -> Esc closes silently."""
    orig_saved = read_saved(); store0 = page.evaluate("JSON.stringify(__store)")
    open_edit(); form = page.locator(form_sel); form.wait_for()
    orig_value = form.locator(field).input_value()
    tap(page, form.locator(field)); page.keyboard.press('Control+A'); page.keyboard.press('Meta+A'); page.keyboard.type(new_value, delay=20)
    ok(form.locator(field).input_value() == new_value, f'{w} {label}: typed value shown')
    ok(page.evaluate("document.activeElement?.name") == field[6:-1], f'{w} {label}: field focused before Esc')
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    ok(page.locator(form_sel).count() == 1, f'{w} {label}: first Esc with a change does not close the sheet')
    ok(page.locator('[data-draft-warning]').count() == 1 and page.locator('[data-action=keepDraft]').is_visible(), f'{w} {label}: FIRST Esc from the focused field asks')
    tap(page, page.locator('[data-action=keepDraft]')); page.wait_for_timeout(300)
    ok(page.locator('[data-draft-warning]').count() == 0 and page.locator(form_sel).count() == 1, f'{w} {label}: 繼續編輯 keeps the sheet open')
    ok(page.locator(form_sel + ' ' + field).input_value() == new_value, f'{w} {label}: 繼續編輯 keeps the typed value')
    ok(page.evaluate("document.activeElement?.name") == field[6:-1], f'{w} {label}: 繼續編輯 returns the caret to the same field')
    ok(read_saved() == orig_saved and page.evaluate("JSON.stringify(__store)") == store0, f'{w} {label}: nothing saved while editing')
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    ok(page.locator('[data-draft-warning]').count() == 1, f'{w} {label}: Esc from the field again asks again')
    tap(page, page.locator('[data-action=discardDraft]')); page.wait_for_timeout(400)
    ok(page.locator(form_sel).count() == 0, f'{w} {label}: 放棄修改 closes the sheet')
    ok(read_saved() == orig_saved and page.evaluate("JSON.stringify(__store)") == store0, f'{w} {label}: 放棄修改 keeps the original record')
    open_edit(); form = page.locator(form_sel); form.wait_for()
    ok(form.locator(field).input_value() == orig_value, f'{w} {label}: reopening shows the original value')
    tap(page, form.locator(field)); page.keyboard.press('Escape'); page.wait_for_timeout(400)
    ok(page.locator('[data-draft-warning]').count() == 0, f'{w} {label}: Esc without a change does not ask')
    ok(page.locator(form_sel).count() == 0, f'{w} {label}: Esc without a change closes the sheet')

def diary_case(browser, w, h):
    """Same class on an already-listed form: the first Esc from a focused diary note asks too."""
    page, errors = new_page(browser, w, h)
    add_pet(page, '假資料日記')
    page.evaluate("document.querySelector('.modal')&&close();handleAction('addDiary')")
    f = page.locator('form[data-form=diary]'); f.wait_for()
    tap(page, f.locator('[name=note]')); page.keyboard.type('假資料草稿', delay=20)
    page.keyboard.press('Escape'); page.wait_for_timeout(400)
    ok(page.locator('[data-draft-warning]').count() == 1, f'{w} diary: first Esc from the focused note asks')
    tap(page, page.locator('[data-action=keepDraft]')); page.wait_for_timeout(300)
    ok(page.evaluate("document.activeElement?.name") == 'note' and f.locator('[name=note]').input_value() == '假資料草稿', f'{w} diary: 繼續編輯 returns to the note with the text kept')
    ok(page.evaluate("(meta.state.diary_entries||[]).length") == 0, f'{w} diary: nothing saved')
    ok(not errors, f'{w} diary: no page errors {errors}')
    page.close()

def supply_case(browser, w, h):
    page, errors = new_page(browser, w, h)
    add_pet(page, '假資料阿福')
    page.evaluate("close&&document.querySelector('.modal')&&close()")
    page.evaluate("supplyOpen()"); page.wait_for_timeout(300)
    page.locator('.modal [data-action=supplyAdd]').click()
    f = page.locator('form[data-form=supply]'); f.wait_for()
    f.locator('[name=name]').fill('假資料乾糧'); f.locator('[name=kind]').select_option('food'); f.locator('[name=days]').fill('45')
    f.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1"); page.wait_for_timeout(300)
    esc_flow(page, w, 'supply', lambda: (page.evaluate("document.querySelector('form[data-form=supply]')||supplyOpen()"), page.wait_for_timeout(300), page.locator('.modal [data-action=supplyEdit]').first.click()), '[name=name]', '假資料改名',
             lambda: page.evaluate("JSON.stringify(supList())"), 'form[data-form=supply]')
    ok(not errors, f'{w} supply: no page errors {errors}')
    page.close()

def walk_case(browser, w, h):
    page, errors = new_page(browser, w, h)
    add_pet(page, '假資料散步')
    page.evaluate("meta.tab='walk';render()"); page.wait_for_timeout(300)
    page.locator('[data-action=addActivity]').first.click()
    f = page.locator('form[data-form=activityManual]'); f.wait_for()
    f.locator('[name=activity_type]').select_option('walk'); f.locator('[name=start_time]').fill('07:00')
    f.locator('[name=minutes]').fill('35'); f.locator('[name=note]').fill('假資料原始備註')
    f.locator('button[type=submit]').click()
    page.wait_for_function("(meta.state.walk_sessions||[]).length===1"); page.wait_for_timeout(500)
    esc_flow(page, w, 'walk', lambda: page.locator('#screen [data-action=activityEdit]').first.click(), '[name=note]', '假資料改過的備註',
             lambda: page.evaluate("JSON.stringify(meta.state.walk_sessions)"), 'form[data-form=activityEdit]')
    ok(not errors, f'{w} walk: no page errors {errors}')
    page.close()

with sync_playwright() as pw:
    browser = launch(pw); failures = []
    for w, h in SIZES:
        for case in (batch_case, supply_case, walk_case, diary_case):
            try: case(browser, w, h)
            except Exception as e: failures.append(str(e)); print(f'{case.__name__} {w}:', str(e).splitlines()[0][:300])
    browser.close()
print(f'F1 save/Esc checks ({ENGINE}): {passed} passed, {len(failures)} failed')
sys.exit(1 if failures else 0)
