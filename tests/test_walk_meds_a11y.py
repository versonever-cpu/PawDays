"""Guest-mode regression with fake data: walk timer safety on sign-out and busy saves,
medication stop/resume, negative fund balance display and Escape-to-close dialogs.
Cloud sign-out uses an in-page stub client; this does NOT test real Supabase."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text()
CSS = (ROOT / 'style.css').read_text()
JS = (ROOT / 'app.js').read_text()
MOCK = """() => {window.__store={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});window.PAWDAYS_CONFIG={};}"""
# Expose module-scoped state for assertions and a stub cloud session (no network).
HOOK = """
window.__t={
 meta,
 elapsed:()=>walkElapsed(),
 fakeCloud(){
  meta.client={auth:{signOut:async()=>({error:null})}};
  enterCloudUser({id:'fake-user-a',email:'fake-a@example.com'});
  meta.state.pets=[{id:'fake-cloud-pet',name:'雲端假狗',species:'dog',joined_on:'2026-01-01',fund_target_minor:0}];
  meta.cloudStatus='ready';render();
 }
};void 0;"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or None, args=['--no-sandbox'])
    page = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei').new_page()
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('dialog', lambda d: d.accept())
    page.set_content(HTML)
    page.add_style_tag(content=CSS)
    page.evaluate(MOCK)
    page.evaluate(JS + HOOK)

    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('假資料貓')
    page.locator('form[data-form=pet] button').click()

    # Escape closes a dialog.
    page.locator('#account-btn').click()
    assert page.locator('.modal').count() == 1
    page.keyboard.press('Escape')
    assert page.locator('.modal').count() == 0, 'Escape should close the dialog'

    # Negative balance is shown with a leading minus, not "NT$-…".
    page.locator('.tabbar [data-tab=fund]').click()
    page.locator('[data-action=fundExpense]').click()
    page.locator('[name=amount]').fill('500')
    page.locator('[name=note]').fill('假的回診費用')
    page.locator('form[data-form=fund] button').click()
    page.wait_for_timeout(80)
    assert page.locator('.figure').inner_text() == '−NT$500', page.locator('.figure').inner_text()

    # Medication stop keeps history and can be resumed.
    page.locator('.tabbar [data-tab=health]').click()
    page.locator('[data-action=addMedication]').click()
    page.locator('[name=name]').fill('假藥名 B')
    page.locator('form[data-form=medication] button').click()
    page.wait_for_timeout(80)
    page.locator('[data-action=dose]').click()
    page.wait_for_timeout(80)
    page.locator('[data-action=medStop]').click()
    page.wait_for_timeout(80)
    assert page.locator('[data-action=dose]').count() == 0, 'Stopped medication should leave today list'
    assert page.locator('.stopped-meds').count() == 1
    assert page.evaluate('window.__t.meta.state.medication_logs.length') == 1, 'Dose history must be kept'
    page.locator('.stopped-meds summary').click()
    page.locator('[data-action=medResume]').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('✓ 已記錄').count() == 1, 'Resumed medication keeps today\'s log'
    assert page.locator('.stopped-meds').count() == 0

    # A walk save attempted while another write is in flight must keep the timer.
    page.locator('.tabbar [data-tab=walk]').click()
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(1100)
    page.evaluate('window.__t.meta.busy=true')
    page.locator('[data-action=walkSave]').click()
    page.wait_for_timeout(80)
    assert page.evaluate('window.__t.elapsed()') >= 1, 'Unsaved walk time was discarded'
    assert page.evaluate('window.__t.meta.state.walk_sessions.length') == 0
    page.evaluate('window.__t.meta.busy=false')
    page.locator('[data-action=walkSave]').click()
    page.wait_for_timeout(80)
    assert page.evaluate('window.__t.meta.state.walk_sessions.length') == 1
    assert page.evaluate('window.__t.elapsed()') == 0

    # A cloud walk in progress must not carry over to guest pets after sign-out.
    page.evaluate('window.__t.fakeCloud()')
    page.locator('.tabbar [data-tab=walk]').click()
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(1100)
    page.locator('#account-btn').click()
    page.locator('[data-action=logout]').click()
    page.wait_for_timeout(80)
    assert page.evaluate('window.__t.meta.mode') == 'guest'
    assert page.evaluate('window.__t.elapsed()') == 0, 'Cloud walk timer leaked into guest mode'
    assert page.evaluate('window.__t.meta.state.pets.map(p=>p.name)') == ['假資料貓']

    assert not errors, errors
    print('PASS: Escape closes dialogs, negative balance format, medication stop/resume keeps history, walk timer safe on busy save and sign-out')
    print('NOT TESTED: real Supabase sign-out, iOS VoiceOver focus behaviour')
    browser.close()
