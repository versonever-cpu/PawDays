"""Guest-mode regression: pet profile edit and complete image ZIP (mocked IndexedDB)."""
from pathlib import Path
import zipfile, json, tempfile, base64, shutil
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()

ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
JS=(ROOT/'app.js').read_text()
BACKUP=(ROOT/'backup.js').read_text()
IMAGE=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')

with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 ctx=browser.new_context(viewport={'width':390,'height':844},accept_downloads=True,timezone_id='Asia/Taipei')
 page=ctx.new_page()
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(HTML)
 page.add_style_tag(content=CSS)
 page.evaluate("() => {window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});window.PAWDAYS_CONFIG={};}")
 page.evaluate(BACKUP)
 page.evaluate(JS+"\nwindow.__images=new Map();idbPut=async(id,blob)=>window.__images.set(id,blob);idbGet=async(id)=>window.__images.get(id);")
 page.locator('[data-action=addPet]').click()
 page.locator('[name=name]').fill('原名')
 page.locator('form[data-form=pet] button:not([type=button])').click()
 page.locator('[data-action=pets]').click()
 page.locator('[data-action=editPet]').click()
 page.locator('form[data-form=petEdit] [name=name]').fill('麻糬')
 page.locator('form[data-form=petEdit] [name=species]').select_option('cat')
 page.locator('form[data-form=petEdit] [name=joined_on]').fill('2025-01-01')
 page.locator('form[data-form=petEdit] button[type=submit]').click()
 page.wait_for_timeout(150)
 assert page.locator('.hero h2').inner_text()=='麻糬'
 pd_nav(page,'diary')
 page.locator('[data-action=addDiary]').click()
 page.locator('[name=note]').fill('今日可愛照片')
 page.locator('[name=photo]').set_input_files({'name':'pet.png','mimeType':'image/png','buffer':IMAGE})
 page.locator('form[data-form=diary] button:not([type=button])').click()
 page.wait_for_timeout(150)
 page.locator('#account-btn').click()
 page.locator('[data-action=exportFull]').click()
 page.locator('.backup-save-link').wait_for()
 with page.expect_download(timeout=15000) as d:
  page.locator('.backup-save-link').click()
 with tempfile.TemporaryDirectory() as td:
  path=Path(td)/'pawdays.zip'
  d.value.save_as(str(path))
  with zipfile.ZipFile(path) as archive:
   assert archive.testzip() is None
   backup=json.loads(archive.read('records.json'))
   assert backup['tables']['pets'][0]['name']=='麻糬'
   assert len(backup['photos'])==1
   assert archive.read(backup['photos'][0]['file'])==IMAGE
 assert not errors,errors
 browser.close()
print('PASS: pet edit and ZIP archive with original photo bytes (mocked IndexedDB)')
