"""QA: editing pet profile (rename + rainbow stopped_on date, or memo if the
rainbow field is unreachable in guest mode) then cancelling (closing modal and
discarding) must keep name unchanged, pet NOT in memorial mode, localStorage
byte-identical, and unchanged after reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
RAINBOW = []

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def home(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:22:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA毛孩')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.pets[0])")
    store_before = page.evaluate("JSON.stringify(__store)")
    assert 'QA毛孩' in home(page)
    # open edit profile
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]')
    form.wait_for()
    assert form.locator('[name=name]').input_value() == 'QA毛孩'
    form.locator('[name=name]').fill('改名不應保存')
    rainbow = form.locator('[name=stopped_on]')
    if rainbow.count():
        rainbow.fill('2026-12-20')
        RAINBOW.append(True)
        changed = 'name+stopped_on'
    else:
        # rainbow field unreachable in guest mode: fall back to memo
        form.locator('[name=profile_memo]').fill('備註不應保存')
        RAINBOW.append(False)
        changed = 'name+memo (stopped_on unreachable in guest)'
    # cancel = close modal, discard
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=petEdit]').count() == 0, 'modal should be closed'
    after = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert after == orig, f'pet changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    assert not page.evaluate("!!meta.state.pets[0].profile_details?.stopped_on"), 'pet entered memorial'
    screen = home(page)
    assert 'QA毛孩' in screen and '改名不應保存' not in screen, screen[:1000]
    assert '彩虹橋' not in screen and '紀念模式' not in screen, screen[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'pet-profile-edit-cancel-{width}.png'))
    # reload same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:22:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.pets[0])")
    assert reloaded == orig, f'pet changed after reload: {reloaded} vs {orig}'
    screen = home(page)
    assert 'QA毛孩' in screen and '改名不應保存' not in screen and '彩虹橋' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} pet name unchanged, not memorial after edit-cancel ({changed} discarded) and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA pet profile edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:22+08:00\n'
    f"rainbow stopped_on field reachable in guest: {all(RAINBOW)}\n"
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS pet profile edit cancel')
