"""Launch scope (decision center id186-191, owner choice A) and on-screen internal codes, fake data only.
Hidden at launch: cloud pet-group entry (186), retention-settings entry (187), cloud custom-tracker entry (188),
cloud documents entry and Home banner (189), email-code login option (191). Reworded: pet-limit note (190, no price),
and no v32/v39/v40/PD-21-04/Supabase on screen. Guest features stay reachable and the feature code stays in place.
390x844 and 320x568; PAWDAYS_BROWSER=webkit for WebKit. Exit 1 on any failure."""
from pathlib import Path
import os, re, shutil, sys
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
ENGINE = os.environ.get('PAWDAYS_BROWSER') or 'chromium'
CODES = re.compile(r'\bv3[29]\b|\bv40\b|PD-21-04|Supabase|SMTP|OTP')
passed = 0; failures = []
def ok(cond, label):
    global passed
    if cond: passed += 1
    else: failures.append(label); print('FAIL', label[:300])
def launch(pw):
    if ENGINE == 'webkit': return pw.webkit.launch()
    return pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
def load(page, config):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(cfg)=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG=cfg}""", config)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)
def modal_text(page): return page.locator('.modal').inner_text() if page.locator('.modal').count() else ''
def small_targets(page, sel):
    return page.evaluate("""s=>[...document.querySelectorAll(s)].filter(b=>b.offsetWidth).filter(b=>b.getBoundingClientRect().height<44).map(b=>b.textContent.trim().slice(0,30))""", sel)
def add_pet(page, name):
    page.evaluate("document.querySelector('.modal')&&close();handleAction('addPet')")
    f = page.locator('form[data-form=pet]'); f.wait_for()
    note = f.inner_text()
    f.locator('[name=name]').fill(name); f.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.pets.some(p=>p.name===%r)" % name); page.wait_for_timeout(300)
    return note
def run(browser, w, h):
    tag = f'{ENGINE} {w}'
    page = browser.new_page(viewport={'width': w, 'height': h}, timezone_id='Asia/Taipei')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, {'supabaseUrl': 'https://fake-project.example.invalid', 'supabasePublishableKey': 'sb_publishable_fake', 'emailOtpEnabled': True})
    note = add_pet(page, '假資料阿福')
    ok('訂閱規劃中、不收費' in note and '正式付費權限' not in note, f'{tag}: 190 pet-limit note reads 訂閱規劃中、不收費 ({note[-60:]})')
    ok(not re.search(r'NT\$|1,?290|1,?100|\b1[12]0\b', note), f'{tag}: 190 no price is quoted')
    # 191: login sheet shows only the sign-in link, even with email codes configured on
    page.evaluate("document.querySelector('.modal')&&close()"); page.locator('#account-btn').click(); page.wait_for_timeout(300)
    t = modal_text(page)
    ok('寄送登入連結' in t and page.locator('.modal form[data-form=login]').count() == 1, f'{tag}: 191 sign-in link form shown')
    ok('驗證碼' not in t and page.locator('form[data-form=verifyEmailOtp]').count() == 0 and page.locator('.modal details').count() == 0, f'{tag}: 191 email-code option hidden')
    ok(not CODES.search(t), f'{tag}: login sheet has no internal names {CODES.findall(t)}')
    ok(page.locator('.modal [data-action=retentionSettings]').count() == 0, f'{tag}: 187 retention entry hidden (guest)')
    ok(not small_targets(page, '.modal form[data-form=login] button, .modal [data-action=verifyMagicHelp]'), f'{tag}: login buttons are at least 44px')
    ok(page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{tag}: login sheet has no sideways scroll')
    # guest local features still reachable
    page.evaluate("document.querySelector('.modal')&&close();handleAction('trackerSettings')"); page.wait_for_timeout(200)
    ok(page.locator('.modal [data-action=customTrackers]').count() == 1, f'{tag}: guest custom-tracker entry still shown')
    page.evaluate("close();meta.tab='health';render()"); page.wait_for_timeout(300)
    ok(page.locator('#screen [data-action=petDocuments]').count() >= 1, f'{tag}: guest documents entry still shown')
    page.evaluate("handleAction('pets')"); page.wait_for_timeout(200)
    ok('寵物群組' in modal_text(page) or page.locator('.modal [data-action=petGroupEdit]').count() >= 1, f'{tag}: guest pet-group section still shown')
    page.evaluate("close();handleAction('retentionSettings')"); page.wait_for_timeout(300)
    ok(page.locator('form[data-form=retention]').count() == 1 and not CODES.search(modal_text(page)), f'{tag}: retention code kept and its sheet shows no v40')
    # cloud (fake signed-in state, no network)
    page.evaluate("""close();meta.mode='cloud';meta.user={id:'fake-owner',email:'owner@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;
      for(const p of meta.state.pets)p.owner_id='fake-owner';getClient=async()=>{throw Error('no network in test')};meta.tab='health';render()""")
    page.wait_for_timeout(400)
    ok(page.locator('#screen [data-action=petDocuments]').count() == 0, f'{tag}: 189 cloud documents entry hidden')
    page.evaluate("handleAction('trackerSettings')"); page.wait_for_timeout(200)
    ok(page.locator('.modal [data-action=customTrackers]').count() == 0 and page.locator('.modal form[data-form=trackerSettings]').count() == 1, f'{tag}: 188 cloud custom-tracker entry hidden, tracker settings kept')
    page.evaluate("close();handleAction('pets')"); page.wait_for_timeout(200)
    ok('寵物群組' not in modal_text(page), f'{tag}: 186 cloud pet-group entry hidden')
    page.evaluate("close();handleAction('editPet',currentPet().id)"); page.wait_for_timeout(200)
    ok(not CODES.search(modal_text(page)), f'{tag}: cloud pet edit has no internal codes')
    page.evaluate("close();meta.tab='home';render()"); page.wait_for_timeout(600)
    ok(page.locator('#screen [data-mc-expiring]').count() == 0 and page.locator('#screen [data-action=petDocuments]').count() == 0, f'{tag}: 189 Home shows no cloud document link')
    page.evaluate("handleAction('account')"); page.wait_for_timeout(300)
    t = modal_text(page)
    ok(page.locator('.modal [data-action=retentionSettings]').count() == 0, f'{tag}: 187 retention entry hidden (cloud)')
    ok(not CODES.search(t), f'{tag}: cloud account sheet has no internal names {CODES.findall(t)}')
    ok(not small_targets(page, '.modal button.button'), f'{tag}: cloud account buttons are at least 44px {small_targets(page, ".modal button.button")}')
    # English: the reworded copy is translated
    page.evaluate("close();meta.mode='guest';meta.user=null;localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()"); page.wait_for_timeout(300)
    page.evaluate("handleAction('addPet')"); page.wait_for_timeout(400)
    sp = page.locator('form[data-form=pet] .smallprint').last.inner_text()
    ok('Subscriptions are being planned; nothing is charged.' in sp and not re.search(r'[\u4e00-\u9fff]', sp), f'{tag}: English pet-limit note ({sp})')
    page.evaluate("close()"); page.locator('#account-btn').click(); page.wait_for_timeout(400)
    login = page.evaluate("""[...document.querySelectorAll('.modal .card-note,.modal form[data-form=login] button,.modal [data-action=verifyMagicHelp],.modal .smallprint')].filter(e=>e.offsetWidth).map(e=>e.innerText).join(' | ')""")
    cjk = re.findall(r'[^|]*[\u4e00-\u9fff][^|]*', login)
    ok(not cjk and not CODES.search(login), f'{tag}: English login sheet fully translated, no internal names {cjk[:3]}')
    ok(not errors, f'{tag}: no page errors {errors}')
    page.close()
with sync_playwright() as pw:
    browser = launch(pw)
    for w, h in ((390, 844), (320, 568)):
        try: run(browser, w, h)
        except Exception as e: failures.append(str(e)); print('ERROR', str(e).splitlines()[0][:300])
    browser.close()
print(f'Launch scope checks ({ENGINE}): {passed} passed, {len(failures)} failed')
sys.exit(1 if failures else 0)
