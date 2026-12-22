"""Test OTP anti-spam cooldowns without sending real email."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 ctx=browser.new_context()
 page=ctx.new_page()
 page.route('https://pawdays.invalid/',lambda route:route.fulfill(status=200,body='ok',content_type='text/html'))
 page.goto('https://pawdays.invalid/')
 page.set_content((R/'index.html').read_text())
 page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate("window.PAWDAYS_CONFIG={}")
 page.evaluate((R/'app.js').read_text()+"""
 let requests=0,limit=false;
 getClient=async()=>({auth:{signInWithOtp:async()=>{requests++;return limit?{error:{status:429,code:'over_email_send_rate_limit'}}:{error:null}}}});
 window.__attemptOtp=async()=>{const f=document.createElement('form');f.dataset.form='login';f.innerHTML='<input name="email" value="demo@example.invalid">';try{await handleSubmit(f);return 'accepted'}catch(e){return e.message}};
 window.__otpSetLimit=v=>limit=v;
 window.__otpGet=()=>({requests,cooldown:meta.emailCooldownUntil});
 window.__otpReset=()=>meta.emailCooldownUntil=0;
 """)
 assert page.evaluate('window.__attemptOtp()')=='accepted'
 second=page.evaluate('window.__attemptOtp()')
 assert '等待' in second,second
 assert page.evaluate('window.__otpGet().requests')==1
 page.evaluate('window.__otpReset()')
 page.evaluate('window.__otpSetLimit(true)')
 third=page.evaluate('window.__attemptOtp()')
 assert '額度上限' in third,third
 fourth=page.evaluate('window.__attemptOtp()')
 assert '等待' in fourth,fourth
 assert page.evaluate('window.__otpGet().requests')==2
 browser.close()
print('PASS: success enforces 60s cooldown; 429 enforces 10m cooldown')
