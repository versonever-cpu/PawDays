"""iPhone Add to Home Screen guidance must warn about separated browser data."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate('window.PAWDAYS_CONFIG={}')
 page.evaluate((ROOT/'app.js').read_text())
 page.locator('#account-btn').click()
 page.locator('[data-action=installHelp]').click()
 body=page.locator('.modal').inner_text()
 for term in ['Safari','加入主畫面','資料可能彼此隔離','先在原本有毛孩資料的頁面做完整備份']:
  assert term in body,term
 assert page.locator('.modal .close').is_visible()
 browser.close()
print('PASS: iPhone standalone help clearly warns about browser storage isolation')
