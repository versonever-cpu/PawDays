"""After a confirmed cloud write, refresh failure must not claim the write failed."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page()
 page.set_content((R/'index.html').read_text())
 page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate("window.PAWDAYS_CONFIG={}")
 page.evaluate((R/'app.js').read_text()+"""
 meta.mode='cloud';meta.user={id:'test'};
 window.__lastToast='';
 toast=message=>{window.__lastToast=message};
 loadCloud=async()=>{throw Error('offline')};
 window.__after=async()=>{await afterWrite('已保存');return window.__lastToast};
 """)
 result=page.evaluate("window.__after()")
 assert '已寫入雲端' in result and '請勿重複新增' in result,result
 browser.close()
print('PASS: cloud write success followed by failed refresh does not invite duplicate write')
