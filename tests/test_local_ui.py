"""Browser smoke test for guest UI only. Does NOT test deployed Supabase or mobile device.
Running: python tests/test_local_ui.py (requires playwright + Chromium)"""
from pathlib import Path
import shutil, os, tempfile
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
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
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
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
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('小橘').count()>0
    pd_nav(page,'diary')
    page.locator('[data-action=addDiary]').click()
    page.locator('[name=note]').fill('今天的第一篇日記。')
    page.locator('form[data-form=diary] button:not([type=button])').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('今天的第一篇日記。').count()==1
    page.locator('.tabbar [data-tab=health]').click()
    page.locator('[data-action=addHealth]').click()
    page.locator('[name=note]').fill('健康檢查正常')
    page.locator('form[data-form=health] button:not([type=button])').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('就醫 · 健康檢查正常').count()==1
    page.locator('[data-action=addMedication]').click()
    page.locator('[name=name]').fill('獸醫處方 A')
    page.locator('form[data-form=medication] button[value=save]').click()
    page.wait_for_timeout(80)
    assert page.get_by_text('獸醫處方 A').count()==1
    page.locator('[data-action=dose]').click()
    page.wait_for_timeout(80)
    assert page.locator('[data-action=dose].done').count()==1
    assert not page.locator('[data-action=dose].done').is_visible()
    page.locator('[data-collapse-key^="med:"] summary').click()
    assert '已吃藥' in page.locator('[data-action=dose].done').inner_text()
    page.locator('.tabbar [data-tab=fund]').click()
    page.locator('[data-action=fundDeposit]').click()
    page.locator('[name=amount]').fill('500')
    page.locator('[name=note]').fill('醫療基金')
    page.locator('form[data-form=fund] button.button.wide').click()
    page.wait_for_timeout(80)
    assert 'NT$500' in page.locator('.figure').inner_text()
    pd_nav(page,'walk')
    toggle=page.locator('[data-action=walkToggle]')
    reset=page.locator('[data-action=walkReset]')
    confirm=page.locator('[data-action=confirmWalkReset]')
    draft_key=page.evaluate("()=>Object.keys(__store).find(k=>k.startsWith('pawdays-activity-draft:'))")
    assert draft_key is None
    toggle.click()
    page.wait_for_timeout(1100)
    reset.click()
    keep=page.locator('[data-keep-walk]')
    assert keep.inner_text()=='繼續計時' and keep.evaluate('(e)=>document.activeElement===e')
    keep.click()
    assert reset.evaluate('(e)=>document.activeElement===e') and '暫停' in toggle.inner_text()
    toggle.click()
    elapsed=page.locator('#timer').inner_text()
    reset.click()
    assert keep.inner_text()=='保留計時'
    page.locator('.modal .close').click()
    assert page.locator('#timer').inner_text()==elapsed and '繼續' in toggle.inner_text()
    draft_key=page.evaluate("()=>Object.keys(__store).find(k=>k.startsWith('pawdays-activity-draft:'))")
    paused_store=page.evaluate('window.__store')
    toggle.click()
    reset.click()
    page.evaluate('window.dispatchEvent(new Event("pagehide"))')  # checkpoint may occur during confirmation
    confirm.click()
    assert reset.count()==0 and page.locator('#timer').inner_text()=='00:00:00'
    assert page.evaluate('(k)=>__store[k]||null',draft_key) is None
    assert '還沒有活動紀錄' in page.locator('#screen').inner_text()
    store=page.evaluate('window.__store')
    page2=context.new_page()
    page2.on('pageerror',lambda err:errors.append(str(err)))
    mount(page2,paused_store)
    # 12/22: a reopened app asks about the unfinished activity first; deciding later keeps the draft
    page2.locator('.modal [data-walk-unfinished]').wait_for();page2.locator('.modal [data-action=close].wide').click()
    pd_nav(page2,'walk')
    discard=page2.locator('[data-action=discardWalkDraft]')
    discard.click()
    page2.locator('[data-keep-walk]').click()
    assert page2.locator('[data-action=resumeWalkDraft]').count()==1
    assert page2.evaluate('(k)=>__store[k]',draft_key)==paused_store[draft_key]
    discard.click()
    page2.locator('[data-action=confirmDiscardWalkDraft]').click()
    assert discard.count()==0 and page2.evaluate('(k)=>__store[k]||null',draft_key) is None
    print('PASS: running and paused timer confirmation, focus return, checkpoint and recovered draft')
    pd_nav(page2,'diary')
    assert page2.get_by_text('今天的第一篇日記。').count()==1
    page2.locator('.tabbar [data-tab=health]').click()
    assert page2.locator('[data-action=dose].done').count()==1
    page2.locator('[data-collapse-key^="med:"] summary').click()
    assert page2.locator('[data-action=dose].done').is_visible()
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
// Ported from PR #45: leave the cloud with a running walk, another tab, an open modal and a blob photo.
window.__testSignOutCleanup=async()=>{
 const revoked=[],origRevoke=URL.revokeObjectURL;
 URL.revokeObjectURL=(u)=>{revoked.push(u)};
 try{
  meta.activeWalk=Date.now()-5000;meta.walkSeconds=12;meta.tab='walk';
  meta.photoUrls={p1:'blob:cloud-photo-1'};
  modal('雲端檢視','<p>temp</p>');
  meta.client={auth:{signOut:async()=>({error:null})}};
  await handleAction('confirmLogout');
  return {mode:meta.mode,user:meta.user,activeWalk:meta.activeWalk,walkSeconds:meta.walkSeconds,tab:meta.tab,modal:meta.modal,photoUrls:Object.keys(meta.photoUrls),pets:meta.state.pets.map(p=>p.name),revoked};
 }finally{URL.revokeObjectURL=origRevoke}
};
void 0;""")
    assert page3.evaluate("window.__debugSnapshot().pets") == ['小橘']
    assert page3.evaluate("window.__switchAccountForTest('test-user-a')") is True
    assert page3.evaluate("window.__debugSnapshot().pets") == [], 'Guest data leaked into cloud session'
    assert page3.evaluate("window.__switchAccountForTest('test-user-b')") is True
    assert page3.evaluate("window.__debugSnapshot().pets") == [], 'Previous-account data leaked across sessions'
    signout=page3.evaluate("window.__testSignOutCleanup()")
    assert signout == {'mode':'guest','user':None,'activeWalk':None,'walkSeconds':0,'tab':'home','modal':'',
        'photoUrls':[],'pets':['小橘'],'revoked':['blob:cloud-photo-1']}, signout
    # The same cleanup must run when Supabase itself reports the sign-out (session expired, or signed out in another tab).
    # The app boots with a fake config and imports a fake client, so its own onAuthStateChange listener is what gets tested.
    page4=context.new_page()
    page4.on('pageerror',lambda err:errors.append(str(err)))
    page4.route('https://esm.sh/**',lambda route:route.fulfill(content_type='text/javascript',headers={'access-control-allow-origin':'*'},body="""
export const createClient=()=>({auth:{onAuthStateChange:cb=>{window.__authListeners.push(cb);return {data:{subscription:{unsubscribe(){}}}}},
 getSession:async()=>({data:{session:null},error:null}),signOut:async()=>{window.__signOutCalls++;return {error:null}}}});"""))
    page4.set_content(HTML)
    page4.add_style_tag(content=CSS)
    page4.evaluate(MOCK)
    page4.evaluate('(s)=>{window.__store=s;window.__authListeners=[];window.__signOutCalls=0;window.PAWDAYS_CONFIG={supabaseUrl:"https://fake.example.invalid",supabasePublishableKey:"sb_publishable_fake"}}',store)
    page4.evaluate(JS + """
window.__revoked=[];URL.revokeObjectURL=(u)=>{window.__revoked.push(u)};
window.__useCloud=()=>{enterCloudUser({id:'test-user-a',email:'test-user-a@example.com'});
 meta.activeWalk=Date.now()-5000;meta.walkSeconds=12;meta.tab='walk';meta.photoUrls={p1:'blob:cloud-photo-1'};modal('雲端檢視','<p>temp</p>')};
window.__auth=(event,session)=>window.__authListeners.forEach(cb=>cb(event,session));
window.__cloudView=()=>({mode:meta.mode,user:meta.user?.id??null,walking:!!meta.activeWalk,walkSeconds:meta.walkSeconds,tab:meta.tab,modal:document.querySelectorAll('.modal').length,photoUrls:Object.keys(meta.photoUrls),pets:meta.state.pets.map(p=>p.name),revoked:window.__revoked,signOutCalls:window.__signOutCalls});
void 0;""")
    page4.wait_for_function('window.__authListeners.length>0')
    assert page4.evaluate('window.__authListeners.length') == 1, 'the app must listen for auth changes exactly once'
    page4.evaluate('window.__useCloud()')
    page4.evaluate("window.__auth('TOKEN_REFRESHED',{user:{id:'test-user-a'}})")
    kept=page4.evaluate('window.__cloudView()')
    assert kept == {'mode':'cloud','user':'test-user-a','walking':True,'walkSeconds':12,'tab':'walk','modal':1,
        'photoUrls':['p1'],'pets':[],'revoked':[],'signOutCalls':0}, f'a token refresh must change nothing: {kept}'
    page4.evaluate("window.__auth('SIGNED_OUT',null)")
    gone=page4.evaluate('window.__cloudView()')
    assert gone == {'mode':'guest','user':None,'walking':False,'walkSeconds':0,'tab':'home','modal':0,
        'photoUrls':[],'pets':['小橘'],'revoked':['blob:cloud-photo-1'],'signOutCalls':0}, f'SIGNED_OUT event did not clean up: {gone}'
    # Already a guest: a late SIGNED_OUT must not close what the person is doing.
    page4.evaluate("modal('本機檢視','<p>temp</p>');window.__auth('SIGNED_OUT',null)")
    assert page4.evaluate("document.querySelectorAll('.modal').length") == 1, 'SIGNED_OUT closed a guest sheet'
    # Write the preview outside the repo so a test run never dirties the tracked preview_v2_1.png.
    page2.screenshot(path=os.environ.get('PAWDAYS_PREVIEW_PATH') or str(Path(tempfile.gettempdir())/'pawdays_preview_v2_1.png'),full_page=True)
    assert not errors,errors
    print('PASS: pet creation, diary, health, medication, fund, persistent guest records, sign-out cleanup, SIGNED_OUT event and JS error check')
    print('NOT TESTED: actual Supabase auth/RLS/storage, guest photo persistence, native notifications and StoreKit')
    browser.close()

