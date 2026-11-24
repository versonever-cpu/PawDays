"""Logout must be explicitly confirmed to avoid burning Supabase email quota."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("window.PAWDAYS_CONFIG={}")
 script=(ROOT/'app.js').read_text()+"""
 meta.mode='cloud';meta.cloudStatus='ready';meta.user={id:'test-account',email:'demo@example.com'};
 window.__signedOut=0;
 getClient=async()=>({auth:{signOut:async()=>{window.__signedOut+=1;return {error:null}}}});
 render();
 """
 page.evaluate(script)
 page.locator('#account-btn').click()
 page.locator('[data-action=logout]').click()
 assert page.get_by_text('確認登出雲端帳號').count()>0
 assert page.evaluate('window.__signedOut')==0
 page.get_by_role('button',name='取消，保持登入').click()
 assert page.locator('#account-btn').get_attribute('data-pd-mode')=='☁️ 我的帳號'  # 11/24 D: the 設定 tab keeps the mode label as data
 assert page.evaluate('window.__signedOut')==0
 page.locator('#account-btn').click()
 page.locator('[data-action=logout]').click()
 page.locator('[data-action=confirmLogout]').click()
 assert page.evaluate('window.__signedOut')==1
 assert page.locator('#account-btn').get_attribute('data-pd-mode')=='📱 本機試用'
 browser.close()
print('PASS: cancelled logout preserves session; confirmed logout calls signOut once')
