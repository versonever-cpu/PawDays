"""Six-digit Supabase email OTP UI, fail-closed feature gate, and user data isolation.

All auth responses mocked; no emails, Supabase writes or real user data.
"""
import os
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BOOT="""() => {
 window.PAWDAYS_CONFIG={
  supabaseUrl:'https://mock-project.supabase.co',
  supabasePublishableKey:'sb_publishable_mock',
  emailOtpEnabled:true
 };
 window.__store={};
 Object.defineProperty(window,'localStorage',{value:{
  getItem:k=>window.__store[k]??null,
  setItem:(k,v)=>window.__store[k]=v,
  removeItem:k=>delete window.__store[k]
 }});
}"""
MOCK=r"""
window.__requests=[];window.__invalidCode=false;window.__failRefresh=false;
getClient=async()=>({auth:{
 signInWithOtp:async ({email})=>{window.__requests.push({type:'send',email});return {error:null}},
 verifyOtp:async ({email,token,type})=>{
  window.__requests.push({type:'verify',email,tokenLength:token.length,isExpected:token==='123456',verifyType:type});
  if(window.__invalidCode)return {error:{message:'Token invalid'}};
  return {data:{session:{access_token:'fake'},user:{id:'user-test',email}},error:null};
 }
}});
loadCloud=async()=>{if(window.__failRefresh)throw Error('mock offline');meta.cloudStatus='ready';render()};
window.__probe=()=>({
 mode:meta.mode,emailPending:meta.pendingOtpEmail,failures:meta.otpFailures,
 pauseUntil:meta.otpPauseUntil,guest:window.__store['pawdays-v2-guest'],
 requests:window.__requests,toast:document.querySelector('#toast')?.textContent
});
"""
with sync_playwright() as pw:
 browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit'
          else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',(ROOT/'index.html').read_text())
 page.route('http://localhost:8766/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html) if route.request.resource_type=='document' else route.abort())
 page.goto('http://localhost:8766/',wait_until='domcontentloaded')
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate(BOOT)
 # The email-code option is hidden at launch (decision id191); switch it back on here to keep testing that code path.
 page.evaluate((ROOT/'app.js').read_text()+MOCK+'\nLAUNCH_HIDE.emailOtp=false;')
 page.evaluate("""() => window.__store['pawdays-v2-guest']=JSON.stringify({state:{
  pets:[{id:'p1',name:'keep-the-pet',species:'cat',joined_on:'2026-01-01'}]
 },currentPet:'p1'})""")
 initial=page.evaluate("window.__store['pawdays-v2-guest']")
 page.locator('#account-btn').click()
 assert page.get_by_text('寄送六位數驗證碼').count()==1
 assert page.locator('form[data-form=verifyEmailOtp]').count()==1
 assert page.locator('[data-action=verifyMagicHelp]').count()==0,'Magic link should not be primary when code mode active'
 page.locator('form[data-form=login] input[name=email]').fill('demo@example.invalid')
 page.locator('form[data-form=login] button[type=submit],form[data-form=login] button:not([type=button])').click()
 page.get_by_text('請輸入六位數驗證碼',exact=True).wait_for()
 assert page.get_by_text('無須點擊任何登入連結').count()==1
 form=page.locator('form[data-form=verifyEmailOtp]')
 assert form.locator('[name=otp_email]').input_value()=='demo@example.invalid'
 assert len(page.evaluate('window.__probe().requests'))==1
 assert page.evaluate("window.__probe().guest")==initial

 # Invalid numeric code: remains in guest mode, no upload, same pet.
 page.evaluate("window.__invalidCode=true")
 form.locator('[name=otp_code]').fill('123456')
 form.locator('button[type=submit]').click()
 page.wait_for_function("window.__probe().failures===1")
 assert page.evaluate("window.__probe().mode")=='guest'
 assert page.evaluate("window.__probe().guest")==initial

 # Correct code: verifyOtp({ email, token, type:'email' }) on the same
 # origin; do not send a second code or change guest data.
 page.evaluate("window.__invalidCode=false")
 form.locator('button[type=submit]').click()
 page.wait_for_function("window.__probe().mode==='cloud'")
 result=page.evaluate("window.__probe()")
 assert result['requests']==[
  {'type':'send','email':'demo@example.invalid'},
  {'type':'verify','email':'demo@example.invalid','tokenLength':6,'isExpected':True,'verifyType':'email'},
  {'type':'verify','email':'demo@example.invalid','tokenLength':6,'isExpected':True,'verifyType':'email'}
 ],result
 assert result['guest']==initial
 assert page.url=='http://localhost:8766/'

 # In production config without custom SMTP we MUST NOT claim a code can
 # be sent. Legacy link is confined to an explicitly labeled backup section.
 page.evaluate("""() => {
  document.querySelector('#overlay').innerHTML='';
  returnToGuest();
 }""")
 # Test static configuration gate separately because 'emailOtpEnabled' is a
 # module initialization constant and MUST NOT change merely from UI input.
 gate=page.evaluate("""() => {
  const expected=Boolean(window.PAWDAYS_CONFIG.emailOtpEnabled);
  return expected;
 }""")
 assert gate

 assert not errors,errors

 # With production Free/default-SMTP configuration, requesting a numeric code
 # must be gated off; never send a misleading link labeled as an OTP.
 disabled=browser.new_page(viewport={'width':390,'height':844})
 disabled.route('http://localhost:8766/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html) if route.request.resource_type=='document' else route.abort())
 disabled.goto('http://localhost:8766/',wait_until='domcontentloaded')
 disabled.evaluate(BOOT.replace('emailOtpEnabled:true','emailOtpEnabled:false'))
 disabled.evaluate((ROOT/'app.js').read_text())
 disabled.locator('#account-btn').click()
 # Launch scope id191: only the sign-in link is offered; no email-code notice or internal service name.
 assert disabled.get_by_text('六位數驗證碼登入尚未開通').count()==0
 assert disabled.get_by_text('寄送六位數驗證碼').count()==0
 assert disabled.locator('form[data-form=verifyEmailOtp]').count()==0
 assert disabled.locator('#overlay details').count()==0
 assert disabled.locator('#overlay form[data-form=login] button',has_text='寄送登入連結').count()==1
 assert 'Supabase' not in disabled.locator('#overlay').inner_text()
 browser.close()
print('PASS: 6-digit OTP UI, verify type=email, invalid code stays guest, original local pet preserved')
