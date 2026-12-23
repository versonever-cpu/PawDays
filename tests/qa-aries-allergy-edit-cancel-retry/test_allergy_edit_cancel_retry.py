"""QA: allergy edit - cancel-button (✕) retry, two rounds different text.

Allergies free-text (name=allergies) in form[data-form=petEdit]
(whitelist form). Distinct from PR #69 allergy edit-cancel (single
round), edit-Esc-retry (Esc route) and edit-outside-retry (backdrop
route): saved allergy QA原始過敏雞肉編輯關閉取消二次 edited to a
different value each round, cancelled with sheet close button
(.modal-top [data-action=close] ✕ — not Esc, not backdrop) ->
unsaved warning (還有未儲存的修改/繼續編輯/放棄修改), ✕ again keeps
single warning, discardDraft closes; reopen value restored proving
unsaved. Never saved. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T07:32:00+08:00'
PET_NAME = 'QA過敏編輯關閉取消二次'
ORIG = 'QA原始過敏雞肉編輯關閉取消二次'
NEW = {1: 'QA不應儲存的過敏取消按鈕文字一', 2: 'QA不應儲存的過敏取消按鈕文字二不同值'}

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def home(page):
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def open_pet_edit(page):
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]')
    form.wait_for(); page.wait_for_timeout(200)
    if not form.locator('[name=allergies]').is_visible():
        form.locator('details summary').filter(has_text='健康').first.click(); page.wait_for_timeout(200)
    return form

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill(PET_NAME)
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    form = open_pet_edit(page)
    form.locator('[name=allergies]').fill(ORIG)
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("meta.state.pets[0].allergies==='%s'" % ORIG); page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert json.loads(orig)['allergies'] == ORIG
    store_before = page.evaluate("JSON.stringify(__store)")

    outcomes = []
    for attempt in (1, 2):
        form = open_pet_edit(page)
        assert form.locator('[name=allergies]').input_value() == ORIG
        form.locator('[name=allergies]').fill(NEW[attempt])
        # cancel via sheet close button ✕ (not Esc, not backdrop)
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=petEdit]').count() == 1, '✕ must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after ✕ on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'allergy-edit-cancel-retry-{width}.png'))
        # ✕ again while warning shown: single warning kept, still not saved
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=petEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1, 'warning must stay single'
        assert page.evaluate("JSON.stringify(__store)") == store_before
        outcomes.append((1, 1))
        page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=petEdit]').count() == 0
        assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before

    screen = home(page)
    assert PET_NAME in screen and all(n not in screen for n in NEW.values())
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("JSON.stringify(meta.state.pets[0])") == orig
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} allergy edit cancel-button(✕) retry x2 (different unsaved text per round; reopened restored) outcomes={outcomes}, not saved, original kept, storage byte-identical, reload unchanged; FINDING ✕ on dirty edit does not silently close, both rounds show 還有未儲存的修改 warning, ✕ again keeps single warning, discardDraft required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA allergy edit cancel-button retry (two rounds different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:32+08:00\n'
    'record: allergy QA原始過敏雞肉編輯關閉取消二次 in form[data-form=petEdit] [name=allergies] (whitelist); cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop): dirty edit shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), ✕ again keeps single warning, discardDraft closes, change not saved; reopen original proves unsaved, second round different value same result; distinct from PR #69 single-round edit-cancel, edit-Esc-retry and edit-outside-retry routes\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS allergy edit cancel retry')
