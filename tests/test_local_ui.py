"""Browser smoke test for guest UI only. Does NOT test deployed Supabase or mobile device.
Running: python tests/test_local_ui.py (requires playwright + Chromium)"""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text()
CSS = (ROOT / 'style.css').read_text()
JS = (ROOT / 'app.js').read_text()
MOCK = """() => {window.__store={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});window.PAWDAYS_CONFIG={supabaseUrl:'',supabasePublishableKey:''};}"""

def mount(page,store=None):
    page.set_content(HTML)
    page.add_style_tag(content=CSS)
    page.evaluate(MOCK)
    if store: page.evaluate('(s)=>window.__store=s',store)
    page.evaluate(JS)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or None,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    mount(page)
    assert page.get_by_text('從建立第一隻毛孩開始吧。',exact=False).count()==1
    page.locator('#account-btn').click()
    assert page.locator('.modal').count()==1, 'Account button should open modal'
    assert page.get_by_text('帳號與資料安全').count()==1
    page.locator('.modal [data-action=close]').click()
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('小橘')
    page.locator('[name=species]').select_option('cat')
    page.locator('form[data-form=pet] button').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('小橘').count()>0
    page.locator('.tabbar [data-tab=diary]').click()
    page.locator('[data-action=addDiary]').click()
    page.locator('[name=note]').fill('今天的第一篇日記。')
    page.locator('form[data-form=diary] button').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('今天的第一篇日記。').count()==1
    page.locator('.tabbar [data-tab=health]').click()
    page.locator('[data-action=addHealth]').click()
    page.locator('[name=note]').fill('健康檢查正常')
    page.locator('form[data-form=health] button').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('就醫 · 健康檢查正常').count()==1
    page.locator('[data-action=addMedication]').click()
    page.locator('[name=name]').fill('獸醫處方 A')
    page.locator('form[data-form=medication] button').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('獸醫處方 A').count()==1
    page.locator('[data-action=dose]').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('✓ 已記錄').count()==1
    page.locator('.tabbar [data-tab=fund]').click()
    page.locator('[data-action=fundDeposit]').click()
    page.locator('[name=amount]').fill('500')
    page.locator('[name=note]').fill('醫療基金')
    page.locator('form[data-form=fund] button').click()
    page.wait_for_timeout(80)
    assert 'NT$500' in page.locator('.figure').inner_text()
    page.locator('.tabbar [data-tab=walk]').click()
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(1100)
    assert page.locator('[data-action=walkReset]').count()==1
    page.locator('[data-action=walkReset]').click()
    assert page.locator('[data-action=walkReset]').count()==0
    store=page.evaluate('window.__store')
    page2=context.new_page()
    page2.on('pageerror',lambda err:errors.append(str(err)))
    mount(page2,store)
    page2.locator('.tabbar [data-tab=diary]').click()
    assert page2.get_by_text('今天的第一篇日記。').count()==1
    page2.locator('.tabbar [data-tab=health]').click()
    assert page2.get_by_text('✓ 已記錄').count()==1
    page2.locator('.tabbar [data-tab=fund]').click()
    assert 'NT$500' in page2.locator('.figure').inner_text()
    page2.locator('.tabbar [data-tab=home]').click()
    page2.wait_for_timeout(3500) # fade completed toast
    # Switching from guest to cloud, or between cloud users, must discard earlier records.
    page3=context.new_page()
    page3.on('pageerror',lambda err:errors.append(str(err)))
    page3.set_content(HTML)
    page3.add_style_tag(content=CSS)
    page3.evaluate(MOCK)
    page3.evaluate('(s)=>window.__store=s',store)
    page3.evaluate(JS + """
window.__debugSnapshot=()=>({mode:meta.mode,pets:meta.state.pets.map(p=>p.name)});
window.__switchAccountForTest=(id)=>enterCloudUser({id,email:id+'@example.com'});
window.__testSignOutCleanup=async()=>{
 const revoked=[];
 const origRevoke=URL.revokeObjectURL;
 URL.revokeObjectURL=(u)=>{revoked.push(u)};
 try{
  meta.activeWalk=Date.now()-5000;
  meta.walkSeconds=12;
  meta.tab='walk';
  meta.photoUrls={p1:'blob:cloud-photo-1'};
  modal('雲端檢視','<p>temp</p>');
  meta.client={auth:{signOut:async()=>({error:null})}};
  await handleAction('logout');
  return {mode:meta.mode,user:meta.user,activeWalk:meta.activeWalk,walkSeconds:meta.walkSeconds,tab:meta.tab,modal:meta.modal,photoUrls:Object.keys(meta.photoUrls),pets:meta.state.pets.map(p=>p.name),revoked};
 }finally{
  URL.revokeObjectURL=origRevoke;
 }
};
void 0;""")
    assert page3.evaluate("window.__debugSnapshot().pets") == ['小橘']
    assert page3.evaluate("window.__switchAccountForTest('test-user-a')") is True
    assert page3.evaluate("window.__debugSnapshot().pets") == [], 'Guest data leaked into cloud session'
    assert page3.evaluate("window.__switchAccountForTest('test-user-b')") is True
    assert page3.evaluate("window.__debugSnapshot().pets") == [], 'Previous-account data leaked across sessions'
    signout_result = page3.evaluate("window.__testSignOutCleanup()")
    assert signout_result == {
        'mode': 'guest',
        'user': None,
        'activeWalk': None,
        'walkSeconds': 0,
        'tab': 'home',
        'modal': '',
        'photoUrls': [],
        'pets': ['小橘'],
        'revoked': ['blob:cloud-photo-1'],
    }, signout_result
    page2.screenshot(path=str(ROOT/'preview_v2_1.png'),full_page=True)
    assert not errors,errors
    print('PASS: pet creation, diary, health, medication, fund, persistent guest records, sign-out cleanup and JS error check')
    print('NOT TESTED: actual Supabase auth/RLS/storage, guest photo persistence, native notifications and StoreKit')
    browser.close()
