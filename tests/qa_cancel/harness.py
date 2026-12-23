"""Shared steps for the QA cancel matrix (merged from PRs #98-#205). Fake data, guest mode only.
PAWDAYS_BROWSER=webkit runs WebKit; default Chromium. Screenshots go to a temporary folder, never into the repo."""
from pathlib import Path
import os, shutil, json, tempfile

ROOT = HARNESS_ROOT = Path(__file__).resolve().parents[2]
ENGINE = os.environ.get('PAWDAYS_BROWSER') or 'chromium'
_EVIDENCE = Path(os.environ.get('QA_EVIDENCE') or tempfile.mkdtemp(prefix='pawdays-qa-'))
def launch(pw):
    if ENGINE == 'webkit':
        return pw.webkit.launch()
    return pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
def evidence_dir(name):
    d = _EVIDENCE / name; (d / 'evidence').mkdir(parents=True, exist_ok=True); return d

def add_contact(page, name, phone, star):
    page.locator('.modal [data-action=r17ContactEdit][data-id=""]').click()
    form = page.locator('form[data-form=r17Contact]'); form.wait_for()
    form.locator('[name=name]').fill(name)
    form.locator('[name=phone]').fill(phone)
    if star:
        form.locator('[name=star]').check()
    form.locator('button[type=submit]').click()
    page.wait_for_timeout(400)

def armed(btn):
    return btn.count() == 1 and btn.get_attribute('data-confirm') == '1'

def assert_armed(btn):
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_retained(page, orig, store_before, label):
    after = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert after == orig, f'{label}: record changed/deleted: {after} vs {orig}'
    assert not page.evaluate("meta.state.health_observations[0].deleted_at"), label
    assert page.evaluate("JSON.stringify(__store)") == store_before, f'{label}: storage changed'

def close_modals(page):
    for _ in range(3):
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(200)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(200)
        else:
            break

def close_sheet(page):
    if page.locator('form[data-form=healthEdit]').count():
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
    assert page.locator('form[data-form=healthEdit]').count() == 0

def define(page, name, unit):
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    form.locator('[name=custom_name]').fill(name)
    form.locator('[name=custom_unit]').fill(unit)
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert name in page.locator('.modal').inner_text()

def diary_screen(page):
    page.evaluate("meta.tab='diary';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def emergency_card(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=emergencySheet]').first.click()
    page.wait_for_timeout(300)
    return page.locator('.modal').inner_text()

def fund_screen(page):
    page.evaluate("meta.tab='fund';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text(), page.locator('.figure').first.inner_text()

def health(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)

def health_screen(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def home(page):
    page.evaluate("meta.tab='home';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def manager(page):
    page.evaluate("customManager()"); page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()

def open_contacts(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    btn = page.locator('[data-action=r17Tools]').first
    if btn.count() and btn.is_visible():
        btn.click(); page.wait_for_timeout(300)
        page.locator('.modal [data-action=r17Contacts]').first.click()
    else:
        page.evaluate("r17ContactsSheet()")
    page.wait_for_timeout(300)
    assert '醫院與常用電話' in page.locator('.modal').inner_text()

def open_manager(page):
    page.evaluate("customManager()")
    page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()

def open_pet_edit(page):
    page.evaluate("meta.tab='home';render()")
    page.wait_for_timeout(200)
    page.locator('[data-action=petProfile]').first.click()
    form = page.locator('form[data-form=petEdit]')
    form.wait_for()
    page.wait_for_timeout(200)
    return form

def sheet_state(page):
    form = page.locator('form[data-form=healthEdit]')
    if form.count() == 0:
        return (False, None)
    btn = page.locator('[data-action=recordDelete][data-table=health_records]')
    armed = btn.count() == 1 and btn.get_attribute('data-confirm') == '1'
    return (True, armed)

def show_allergies(form, page):
    if not form.locator('[name=allergies]').is_visible():
        form.locator('details summary').filter(has_text='健康').first.click(); page.wait_for_timeout(200)

def snapshot(page):
    return page.evaluate("""async()=>{await refreshCustomTrackers();
      const store={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);store[k]=localStorage.getItem(k)}return JSON.stringify({store,custom:readCustomTrackers()})}""")

def supplies_list(page):
    page.evaluate("supplyOpen()")
    page.wait_for_timeout(300)
    return page.locator('.modal').inner_text()

def walk_screen(page):
    page.evaluate("meta.tab='walk';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()
