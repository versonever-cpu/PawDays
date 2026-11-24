"""Mobile-first PawDays: 320–430px layouts, keyboard input sizes and touch targets."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
JS=(ROOT/'app.js').read_text()
executable=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=executable,args=['--no-sandbox'])
 for width,height in ((320,568),(375,667),(390,844),(430,932)):
  page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=3,is_mobile=True,has_touch=True)
  errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
  page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate('window.PAWDAYS_CONFIG={}')
  page.evaluate(JS)
  assert page.locator('.tabbar button:visible').count()==5  # 11/24 D: 首頁／健康／回憶·活動／基金／設定
  sizes=page.locator('.tabbar button:visible').evaluate_all('(nodes)=>nodes.map(n=>({width:n.getBoundingClientRect().width,height:n.getBoundingClientRect().height}))')
  assert all(item['width']>=40 and item['height']>=44 for item in sizes), (width,sizes)
  assert page.evaluate('document.documentElement.scrollWidth<=document.documentElement.clientWidth'),width
  page.locator('[data-action=addPet]').click()
  form=page.locator('form[data-form=pet]')
  size=form.locator('[name=name]').evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')
  assert size>=16,(width,size)
  close=page.locator('.modal .close')
  assert close.bounding_box()['width']>=44
  close.click()
  page.locator('#account-btn').click()
  assert page.locator('.modal').is_visible()
  assert not errors,(width,errors)
  page.close()
 browser.close()
print('PASS: narrow iPhone widths, five tappable tabs, no zooming text inputs, accessible modal')

