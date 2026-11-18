"""LocalStorage failures must never be reported as successful saves."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
JS=(ROOT/'app.js').read_text()
BOOT="""() => {
 window.__store={};window.__failWrites=false;
 Object.defineProperty(window,'localStorage',{value:{
  getItem:k=>window.__store[k]??null,
  setItem:(k,v)=>{if(window.__failWrites)throw Error('QuotaExceededError');window.__store[k]=v},
  removeItem:k=>delete window.__store[k]
 }});
 window.PAWDAYS_CONFIG={};
}"""
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
 page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate(BOOT);page.evaluate(JS+"\nwindow.__currentName=()=>meta.state.pets[0]?.name;")
 page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('保護測試')
 page.locator('form[data-form=pet] button:not([type=button])').click()
 original=page.evaluate('JSON.parse(window.__store["pawdays-v2-guest"]).state.pets[0].name')
 assert original=='保護測試'
 page.evaluate("window.__failWrites=true")
 page.locator('[data-action=pets]').click();page.locator('[data-action=editPet]').click()
 page.locator('form[data-form=petEdit] [name=name]').fill('不應被保存')
 page.locator('form[data-form=petEdit] button[type=submit]').click()
 assert page.get_by_text('未能儲存',exact=False).count()>0
 assert page.evaluate('JSON.parse(window.__store["pawdays-v2-guest"]).state.pets[0].name')=='保護測試'
 assert page.evaluate('window.__currentName()')=='保護測試'
 assert page.locator('form[data-form=petEdit]').count()==1
 page.evaluate("window.__failWrites=false")
 page.locator('form[data-form=petEdit] button[type=submit]').click()
 assert page.evaluate('window.__currentName()')=='不應被保存'
 assert page.evaluate('JSON.parse(window.__store["pawdays-v2-guest"]).state.pets[0].name')=='不應被保存'
 browser.close()
print('PASS: quota error preserves guest records and retry succeeds')
