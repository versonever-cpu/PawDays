"""Guest recovery regression. Runs only on mocked local state; never contacts Supabase."""
import base64
import io
import json
from pathlib import Path
import shutil
import tempfile
import zipfile
from playwright.sync_api import sync_playwright, expect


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
MOCK="""() => {
 window.__store={};window.__images=new Map();
 Object.defineProperty(window,'localStorage',{value:{
  getItem:k=>window.__store[k]??null,
  setItem:(k,v)=>{if(window.__failPersist)throw Error('quota');window.__store[k]=v},
  removeItem:k=>delete window.__store[k]
 }});
 window.PAWDAYS_CONFIG={};
}"""
STUB="""
 idbPut=async(id,blob)=>window.__images.set(id,blob);
 idbGet=async(id)=>window.__images.get(id);
 photosTransaction=async(photos,method)=>{
  if(method==='add'){
   if(photos.some(x=>window.__images.has(x.id)))throw Error('照片 ID 已存在');
   for(const x of photos)window.__images.set(x.id,x.blob);
  }else for(const x of photos)window.__images.delete(x.id);
 };
 window.__guestCount=()=>({pets:meta.state.pets.length,media:meta.state.media_assets.length,diary:meta.state.diary_entries.length,imgs:window.__images.size});
"""

def mount(page):
 page.set_content(HTML)
 page.add_style_tag(content=CSS)
 page.evaluate(MOCK)
 page.evaluate(BACKUP)
 page.evaluate(JS+STUB)

def import_archive(page, data, expect_success):
 page.locator('#account-btn').click()
 page.locator('[data-action=restoreGuest]').click()
 form=page.locator('form[data-form=restoreGuest]')
 assert form.count()==1
 form.locator('[name=archive]').set_input_files({'name':'backup.zip','mimeType':'application/zip','buffer':data})
 form.locator('[name=accept]').check()
 form.locator('button[type=submit]').click()
 if expect_success:
  expect(page.locator('.hero h2')).to_have_text('麻糬')
 else:
  expect(form.locator('[data-form-error]')).to_be_visible()
  assert page.evaluate('window.__guestCount()')=={'pets':0,'media':0,'diary':0,'imgs':0}
  page.locator('[data-action=close]').click()
  page.locator('[data-action=discardDraft]').click()  # the chosen file and tick are unsaved input

def verify_archive(page, data, expect_success):
 page.locator('#account-btn').click()
 page.locator('[data-action=verifyBackup]').click()
 form=page.locator('form[data-form=verifyBackup]')
 assert form.count()==1
 form.locator('[name=archive]').set_input_files({'name':'pawdays-full-2026-10-27.zip','mimeType':'application/zip','buffer':data})
 form.locator('button[type=submit]').click()
 if expect_success:
  expect(page.get_by_text('備份檔案檢查通過',exact=True)).to_be_visible()
  expect(page.get_by_text('照片：1 張',exact=True)).to_be_visible()
 else:
  expect(form.locator('[data-form-error]')).to_be_visible()
  expect(page.locator('#toast')).to_contain_text('檢查失敗')
  assert form.count()==1
 page.locator('[data-action=close]').click()


with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 ctx=browser.new_context(viewport={'width':390,'height':844},accept_downloads=True,timezone_id='Asia/Taipei')
 errors=[]
 first=ctx.new_page();first.on('pageerror',lambda e:errors.append(str(e)))
 mount(first)
 first.locator('[data-action=addPet]').click()
 first.locator('[name=name]').fill('麻糬')
 first.locator('form[data-form=pet] button:not([type=button])').click()
 pd_nav(first,'diary')
 first.locator('[data-action=addDiary]').click()
 first.locator('[name=note]').fill('測試相片')
 first.locator('[name=photo]').set_input_files({'name':'pet.png','mimeType':'image/png','buffer':IMAGE})
 first.locator('form[data-form=diary] button:not([type=button])').click()
 first.locator('#account-btn').click()
 first.locator('[data-action=exportFull]').click()
 first.locator('.backup-save-link').wait_for()
 with first.expect_download(timeout=15000) as download:
  first.locator('.backup-save-link').click()
 with tempfile.TemporaryDirectory() as d:
  path=Path(d)/'test.zip';download.value.save_as(str(path));archive=path.read_bytes()
 assert first.evaluate('window.__guestCount().pets')==1
 assert first.evaluate('window.__guestCount().media')==1
 first.locator('[data-action=close]').click()
 verify_archive(first,archive,True)
 assert first.evaluate('window.__guestCount()')=={'pets':1,'media':1,'diary':1,'imgs':1}, 'Preflight must not overwrite existing pet records'
 second=ctx.new_page();second.on('pageerror',lambda e:errors.append(str(e)))
 mount(second)
 # Reject bad checksum, then reject traversal content without touching records.
 damaged=bytearray(archive)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  filename=z.namelist()[1]
  info=z.getinfo(filename)
  data_index=info.header_offset+30+len(filename.encode())
 damaged[data_index]^=1
 verify_archive(first,bytes(damaged),False)
 assert first.evaluate('window.__guestCount()')=={'pets':1,'media':1,'diary':1,'imgs':1}, 'Failed preflight must never mutate records'
 import_archive(second,bytes(damaged),False)
 malicious=io.BytesIO()
 with zipfile.ZipFile(malicious,'w') as z:
  z.writestr('records.json','{}')
  z.writestr('../evil.txt','attack')
 import_archive(second,malicious.getvalue(),False)
 second.evaluate('window.__failPersist=true')
 import_archive(second,archive,False)
 second.evaluate('window.__failPersist=false')
 import_archive(second,archive,True)
 assert second.evaluate('window.__guestCount()')=={'pets':1,'media':1,'diary':1,'imgs':1}
 raw=second.evaluate('async()=>Array.from(new Uint8Array(await Array.from(window.__images.values())[0].arrayBuffer()))')
 assert bytes(raw)==IMAGE
 second.locator('#account-btn').click()
 second.locator('[data-action=restoreGuest]').click()
 assert second.get_by_text('目前已有本機資料').count()>0
 assert not errors, errors
 browser.close()
print('PASS: phone ZIP read-only preflight and corruption checks, safe empty guest restore, existing data preserved')
