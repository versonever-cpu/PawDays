"""Google account sign-in / linking: no redirect, no email, no user data changes.

Google Identity Services and Supabase are simulated; never send genuine JWT.
"""
import os,re,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BOOT=r"""() => {
 window.PAWDAYS_CONFIG={supabaseUrl:'https://mock-project.supabase.co',
 supabasePublishableKey:'sb_publishable_test',googleLoginEnabled:true,
 googleClientId:'1234567890-pawdaysmock.apps.googleusercontent.com',googleLinkEnabled:true,
 emailOtpEnabled:false};
 window.__guestStore={};
 Object.defineProperty(window,'localStorage',{value:{
 getItem:key=>window.__guestStore[key]??null,setItem:(key,value)=>window.__guestStore[key]=value,
 removeItem:key=>delete window.__guestStore[key]}});
 window.__gis={callback:null, renders:0};
 window.google={accounts:{id:{
  initialize:opts=>{window.__gis.callback=opts.callback;window.__gis.opts=opts},
  renderButton:(slot,options)=>{
   const node=document.createElement('button');
   node.textContent='Google 官方登入按鈕';node.type='button';slot.appendChild(node);
   window.__gis.renders++;window.__gis.renderOptions=options;
  }
 }}};
}"""
MOCK=r"""
window.__authCalls=[];window.__rejectGoogle=false;window.__linkedIdentities=false;window.__failRefresh=false;
window.__holdGoogle=false;window.__releaseGoogle=null;
window.__nonceMatches=async nonce=>{
 if(typeof nonce!=='string'||nonce.length!==64)return false;
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(nonce));
 const hex=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
 return hex===window.__gis.opts.nonce;
};
getClient=async()=>({auth:{
 signInWithIdToken:async arg=>{
  window.__authCalls.push({method:'login',provider:arg.provider,tokenIsMock:arg.token==='aa.bb.cc',nonceMatchesGoogle:await window.__nonceMatches(arg.nonce)});
  if(window.__holdGoogle)await new Promise(resolve=>window.__releaseGoogle=resolve);
  if(window.__rejectGoogle)return {error:{message:'mock disabled'}};
  return {error:null,data:{session:{user:{id:'user-a'}},user:{id:'user-a',email:'a@example.invalid'}}};
 },
 getUser:async()=>({data:{user:{id:meta.user?.id}},error:null}),
 linkIdentity:async arg=>{
  window.__authCalls.push({method:'link',provider:arg.provider,tokenIsMock:arg.token==='aa.bb.cc',nonceMatchesGoogle:await window.__nonceMatches(arg.nonce)});
  window.__linkedIdentities=true;return {error:null};
 },
 getUserIdentities:async()=>({data:{identities:window.__linkedIdentities?[{provider:'google'}]:[]},error:null})
}});
loadCloud=async()=>{if(window.__failRefresh)throw Error('mock temporary cloud outage');meta.cloudStatus='ready';render()};
window.__guest=()=>window.__guestStore['pawdays-v2-guest'];
window.__view=()=>({mode:meta.mode,owner:meta.user?.id,flow:meta.modal,calls:window.__authCalls,
  connected:window.__linkedIdentities,toast:document.getElementById('toast').textContent});
window.__googleResponse=async value=>{
 const cb=window.__gis.callback;
 return cb({credential:value});
};
window.__backToGuest=()=>returnToGuest();
window.__expireGoogleWait=()=>{googleFlow.processingSince=Date.now()-16000};
void 0;
"""
with sync_playwright() as pw:
 browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else
          pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',(ROOT/'index.html').read_text())
 page.route('http://localhost:8767/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html) if route.request.resource_type=='document' else route.abort())
 page.goto('http://localhost:8767/',wait_until='domcontentloaded')
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate(BOOT)
 page.evaluate((ROOT/'app.js').read_text()+MOCK)
 page.evaluate("""() => {window.__guestStore['pawdays-v2-guest']=JSON.stringify({
  state:{pets:[{id:'local-pet',name:'keep-offline',species:'cat',joined_on:'2026-01-01'}]},
  currentPet:'local-pet'});}""")
 guest=page.evaluate('window.__guest()')
 page.locator('#account-btn').click()
 assert page.locator('[data-action=googleSignin]').count()==1
 assert page.locator('[data-action=googleLinkConfirm]').count()==0
 page.locator('[data-action=googleSignin]').click()
 page.get_by_text('Google 官方登入按鈕').wait_for()
 assert page.evaluate("window.__gis.opts.client_id")=="1234567890-pawdaysmock.apps.googleusercontent.com"
 assert page.evaluate("window.__gis.opts.ux_mode")=="popup"
 assert page.evaluate("window.__gis.renders")==1
 first_nonce=page.evaluate("window.__gis.opts.nonce")
 assert re.fullmatch(r'[0-9a-f]{64}',first_nonce)
 # Invalid JWT must fail before sending anything to Supabase.
 page.evaluate("window.__googleResponse('invalid-secret')")
 assert page.evaluate("window.__view().calls")==[]
 # Closing account view invalidates any previously opened Google popup.
 page.locator('[data-action=close]').first.click()
 page.evaluate("window.__googleResponse('aa.bb.cc')")
 assert page.evaluate("window.__view().calls")==[]
 page.locator('#account-btn').click()
 page.locator('[data-action=googleSignin]').click()
 page.get_by_text('Google 官方登入按鈕').wait_for()
 second_nonce=page.evaluate("window.__gis.opts.nonce")
 assert second_nonce!=first_nonce
 # A rejected exchange consumes its nonce and must render an explicit retry.
 page.evaluate("window.__rejectGoogle=true")
 page.evaluate("window.__googleResponse('aa.bb.cc')")
 assert page.evaluate("window.__view().calls")==[{'method':'login','provider':'google','tokenIsMock':True,'nonceMatchesGoogle':True}]
 page.evaluate("window.__googleResponse('aa.bb.cc')")
 assert len(page.evaluate("window.__view().calls"))==1
 page.locator('[data-action=googleRetry]').click()
 page.get_by_text('Google 官方登入按鈕').wait_for()
 assert page.evaluate("window.__gis.opts.nonce") not in (first_nonce,second_nonce)
 page.evaluate("window.__rejectGoogle=false;window.__authCalls=[];window.__holdGoogle=true")
 # Do not let closing or a duplicate callback interrupt an in-flight exchange.
 page.evaluate("() => {window.__googleResponse('aa.bb.cc')}")
 page.wait_for_function("window.__releaseGoogle!==null")
 page.locator('[data-action=close]').first.click()
 assert page.locator('[aria-label="使用 Google 帳號登入"]').count()==1
 page.evaluate("() => {window.__googleResponse('aa.bb.cc')}")
 assert len(page.evaluate("window.__view().calls"))==1
 # A long network stall can be dismissed, but cannot start a second exchange.
 page.evaluate("window.__expireGoogleWait()")
 page.locator('[data-action=close]').first.click()
 assert page.locator('[aria-label="使用 Google 帳號登入"]').count()==0
 page.locator('#account-btn').click()
 page.locator('[data-action=googleSignin]').click()
 assert len(page.evaluate("window.__view().calls"))==1
 page.evaluate("window.__holdGoogle=false;window.__releaseGoogle()")
 page.wait_for_function("window.__view().mode==='cloud'")
 result=page.evaluate("window.__view()")
 assert result['owner']=='user-a',result
 assert result['calls']==[{'method':'login','provider':'google','tokenIsMock':True,'nonceMatchesGoogle':True}],result
 assert page.evaluate('window.__guest()')==guest
 assert page.url=='http://localhost:8767/'
 # Linking is a distinct explicitly confirmed operation; never sign in as a
 # second Supabase user to link a Google identity.
 page.locator('#account-btn').click()
 page.locator('[data-action=googleLinkConfirm]').click()
 assert page.get_by_text('確認 Google 帳號綁定',exact=True).count()==1
 page.locator('[data-action=googleLinkNow]').click()
 page.get_by_text('Google 官方登入按鈕').wait_for()
 page.evaluate("window.__googleResponse('aa.bb.cc')")
 page.wait_for_function("window.__view().connected===true")
 result=page.evaluate("window.__view()")
 assert result['owner']=='user-a',result
 assert result['calls']==[
  {'method':'login','provider':'google','tokenIsMock':True,'nonceMatchesGoogle':True},
  {'method':'link','provider':'google','tokenIsMock':True,'nonceMatchesGoogle':True}
 ],result
 assert page.evaluate('window.__guest()')==guest
 # A validated Google login remains a login even if reading the cloud fails.
 page.evaluate("window.__backToGuest();window.__failRefresh=true")
 page.locator('#account-btn').click()
 page.locator('[data-action=googleSignin]').click()
 page.get_by_text('Google 官方登入按鈕').wait_for()
 page.evaluate("window.__googleResponse('aa.bb.cc')")
 page.wait_for_function("window.__view().mode==='cloud'")
 page.wait_for_function("document.getElementById('toast').textContent.includes('Google 已成功登入')")
 assert page.evaluate('window.__guest()')==guest
 # A fresh unconfigured install does not show a fake login action.
 disabled=browser.new_page(viewport={'width':390,'height':844})
 disabled.route('http://localhost:8767/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html) if route.request.resource_type=='document' else route.abort())
 disabled.goto('http://localhost:8767/',wait_until='domcontentloaded')
 disabled.evaluate(BOOT.replace('googleLoginEnabled:true','googleLoginEnabled:false'))
 disabled.evaluate((ROOT/'app.js').read_text())
 disabled.locator('#account-btn').click()
 assert disabled.locator('[data-action=googleSignin]').count()==0
 assert disabled.get_by_text('Google 登入準備中',exact=False).count()>0
 # Exercise the real dynamic script element with a cross-origin response that
 # has no CORS headers, as the official Google loader expects.
 loader=browser.new_page(viewport={'width':390,'height':844})
 loader.route('http://localhost:8767/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html) if route.request.resource_type=='document' else route.abort())
 loader.route('https://accounts.google.com/gsi/client',lambda route:route.fulfill(status=200,content_type='application/javascript',body="window.google={accounts:{id:{initialize:()=>{},renderButton:(slot)=>{slot.textContent='Google loader ready'}}}};"))
 loader.goto('http://localhost:8767/',wait_until='domcontentloaded')
 loader.evaluate(BOOT)
 loader.evaluate('delete window.google')
 loader.evaluate((ROOT/'app.js').read_text())
 loader.locator('#account-btn').click()
 loader.locator('[data-action=googleSignin]').click()
 loader.get_by_text('Google loader ready').wait_for(timeout=5000)
 assert loader.locator('script[src="https://accounts.google.com/gsi/client"]').get_attribute('crossorigin') is None
 assert not errors,errors
 browser.close()
print('PASS: Google GIS popup ID token sign-in, explicit link only, stale callbacks rejected, local pet retained, disabled provider gated')
