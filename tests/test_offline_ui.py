"""Device offline hints must never pretend Supabase writes were saved."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':375,'height':812})
 errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate('window.PAWDAYS_CONFIG={}')
 page.evaluate((ROOT/'app.js').read_text()+"""
 window.__offline=false;
 Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>!window.__offline});
 window.__setOffline=value=>{
  window.__offline=value;
  window.dispatchEvent(new Event(value?'offline':'online'));
 };
 window.__probeOfflineWrite=async()=>{
  meta.mode='cloud';meta.user={id:'user1',email:'test@example.invalid'};meta.cloudStatus='ready';render();
  let invoked=false;
  getClient=async()=>{invoked=true;return {from:()=>{throw Error('must not call')}}};
  try{await write('pets',{name:'not written'});return {result:'unexpected success',invoked}}
  catch(error){return {result:error.message,invoked}}
 };
 """)
 assert page.locator('#connection-banner').is_hidden()
 page.evaluate('window.__setOffline(true)')
 assert page.locator('#connection-banner').is_visible()
 banner=page.locator('#connection-banner').text_content()
 assert '離線' in banner, {'banner':banner,'mode':page.evaluate('meta.mode'),'online':page.evaluate('navigator.onLine')}
 out=page.evaluate('window.__probeOfflineWrite()')
 assert '離線' in out['result'] and not out['invoked'],out
 assert '雲端新增與修改暫停' in page.locator('#connection-banner').inner_text()
 page.evaluate('window.__setOffline(false)')
 assert page.locator('#connection-banner').is_hidden()
 assert not errors,errors
 browser.close()
print('PASS: mobile offline warning and fail-closed Supabase writes')
