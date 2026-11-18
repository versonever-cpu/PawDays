"""Corrupt guest localStorage must never be replaced with empty PawDays data."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
RAW='{"state":{"pets":[{"id":"recover-me","name":"private pet"}]'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("""(raw) => {
 window.PAWDAYS_CONFIG={};
 window.__store={'pawdays-v2-guest':raw};window.__writes=0;
 Object.defineProperty(window,'localStorage',{value:{
  getItem:k=>window.__store[k]??null,
  setItem:(k,v)=>{window.__writes++;window.__store[k]=v},
  removeItem:k=>delete window.__store[k]
 }});
 }""",RAW)
 page.evaluate((ROOT/'app.js').read_text())
 assert '本機資料無法正常讀取' in page.locator('#mode-banner').inner_text()
 page.locator('[data-action=addPet]').click()
 page.locator('form[data-form=pet] [name=name]').fill('Must never overwrite')
 page.locator('form[data-form=pet] button:not([type=button])').click()
 assert page.evaluate('window.__writes')==0
 assert page.evaluate("window.__store['pawdays-v2-guest']")==RAW
 page.locator('.modal .close').click()
 page.locator('[data-action=discardDraft]').click()
 page.locator('#account-btn').click()
 page.locator('[data-action=rescueGuest]').click()
 link=page.locator('.backup-save-link')
 assert link.get_attribute('download').endswith('.txt')
 with page.expect_download(timeout=10000) as result:
  link.click()
 assert Path(result.value.path()).read_text()==RAW
 assert page.evaluate('window.__writes')==0
 assert not errors,errors
 browser.close()
print('PASS: corrupt guest store stays untouched and raw rescue file preserves original bytes')
