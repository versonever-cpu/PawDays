"""Mobile email Magic Link: paste-and-verify inside original PWA, never follow redirects.

This test sends no emails and uses mock auth responses, never a real token.
"""
import os
import re
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
TOKEN='z'*64
GOOD='https://hxcupkvuadxtdhmfrhbh.supabase.co/auth/v1/verify?token='+TOKEN+'&type=magiclink&redirect_to=https%3A%2F%2Fcosmic-fairy-b02808.netlify.app%2F'

BOOT="""() => {
 window.PAWDAYS_CONFIG={
  supabaseUrl:'https://hxcupkvuadxtdhmfrhbh.supabase.co',
  supabasePublishableKey:'sb_publishable_test_only'
 };
 window.__store={};
 Object.defineProperty(window,'localStorage',{value:{
   getItem:k=>window.__store[k]??null,
   setItem:(k,v)=>window.__store[k]=v,
   removeItem:k=>delete window.__store[k]
 }});
}"""
MOCK=r"""
window.__requests=[],window.__failVerify=false,window.__failCloud=false;
getClient=async()=>({
 auth:{
  verifyOtp:async arg=>{
   window.__requests.push({kind:'verify',type:arg.type,isHash:arg.token_hash==='z'.repeat(64)});
   if(window.__failVerify)return {error:{message:'invalid token'},data:null};
   return {error:null,data:{session:{access_token:'fake-memory-only'},user:{id:'user-alice',email:'alice@example.invalid'}}};
  },
  signInWithOtp:async()=>{window.__requests.push({kind:'send'});return {error:null}}
 }
});
loadCloud=async()=>{
 if(window.__failCloud){meta.cloudStatus='error';throw Error('cloud temporarily unreachable')}
 meta.cloudStatus='ready';render();
};
window.__returnGuest=()=>returnToGuest();
window.__probe=()=>({mode:meta.mode,cloudStatus:meta.cloudStatus,owner:meta.user?.id,stored:window.__store['pawdays-v2-guest'],requests:window.__requests,modal:meta.modal,toast:document.querySelector('#toast')?.textContent});
"""
with sync_playwright() as pw:
 browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox']))
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 # The actual app rejects authentication on about:blank. Serve the real DOM
 # on a fully intercepted localhost origin, without any external network.
 html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',(ROOT/'index.html').read_text())
 def intercept(route):
  path=route.request.url
  if route.request.resource_type=='document':
   route.fulfill(status=200,content_type='text/html',body=html)
  elif path.endswith('.css'):
   route.fulfill(status=200,content_type='text/css',body=(ROOT/'style.css').read_text())
  else:
   route.abort()
 page.route('http://localhost:8765/**',intercept)
 page.goto('http://localhost:8765/',wait_until='domcontentloaded')
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate(BOOT)
 page.evaluate((ROOT/'app.js').read_text()+MOCK)
 page.evaluate("""() => window.__store['pawdays-v2-guest']=JSON.stringify({
   state:{pets:[{id:'p1',name:'do-not-delete',species:'cat',joined_on:'2025-01-01'}]},
   currentPet:'p1'
 })""")
 raw=page.evaluate("window.__store['pawdays-v2-guest']")
 page.locator('#account-btn').click()
 page.locator('#overlay details summary').click()
 page.locator('[data-action=verifyMagicHelp]').click()
 form=page.locator('form[data-form=verifyMagicLink]')
 assert form.count()==1
 form.locator('[name=magic_link]').fill(GOOD)
 form.locator('button[type=submit]').click()
 page.wait_for_timeout(600)
 ok=page.evaluate("window.__probe()")
 assert ok['mode']=='cloud' and ok['cloudStatus']=='ready', {'probe':ok,'pageerrors':errors}
 assert ok['owner']=='user-alice' and ok['requests']==[{'kind':'verify','type':'magiclink','isHash':True}],ok
 assert ok['stored']==raw and not ok['modal'],ok
 assert page.url=='http://localhost:8765/',page.url
 assert page.get_by_text(TOKEN).count()==0,"Token leaked in UI after successful validation"

 # Simulate sign-out without touching the persisted guest data.
 page.evaluate("window.__returnGuest()")
 page.locator('#account-btn').click()
 page.locator('#overlay details summary').click()
 page.locator('[data-action=verifyMagicHelp]').click()
 form=page.locator('form[data-form=verifyMagicLink]')
 for malicious in [
  'https://not-our-project.supabase.co/auth/v1/verify?token='+TOKEN+'&type=magiclink',
  GOOD.replace('type=magiclink','type=recovery'),
  GOOD+'&token='+TOKEN,
  GOOD.replace('https://hxcupkvuadxtdhmfrhbh.supabase.co','http://hxcupkvuadxtdhmfrhbh.supabase.co')
 ]:
  form.locator('[name=magic_link]').fill(malicious)
  form.locator('button[type=submit]').click()
  page.wait_for_timeout(100)
  assert page.evaluate('window.__probe().mode')=='guest'
  assert len(page.evaluate('window.__requests'))==1,'Untrusted or duplicate URL reached Supabase'
 assert page.evaluate("window.__store['pawdays-v2-guest']")==raw

 # Expired/consumed token: fail closed, do not claim a login.
 page.evaluate("window.__failVerify=true")
 form.locator('[name=magic_link]').fill(GOOD)
 form.locator('button[type=submit]').click()
 page.wait_for_function("document.querySelector('#toast').textContent.includes('登入未完成')")
 assert page.evaluate("window.__probe().mode")== 'guest'
 assert page.evaluate("window.__requests.at(-1).kind")=='verify'
 assert page.evaluate("window.__requests.filter(x=>x.kind==='send').length")==0

 # A successful one-time verification followed by network failure is still
 # a successful authentication, and must not invite duplicate token emails.
 page.evaluate("window.__failVerify=false;window.__failCloud=true")
 form.locator('[name=magic_link]').fill(GOOD)
 form.locator('button[type=submit]').click()
 page.wait_for_function("window.__probe().mode==='cloud'")
 probe=page.evaluate("window.__probe()")
 assert '已成功登入，但雲端紀錄暫時無法讀取' in probe['toast'],probe
 assert probe['stored']==raw and probe['mode']=='cloud'
 assert not errors,errors
 browser.close()
print('PASS: iPhone in-app Magic Link verifies only exact Supabase host/type, never redirects or saves secret, handles expiry and cloud failures')
