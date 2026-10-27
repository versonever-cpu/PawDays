"""Mobile-first prepared ZIP flow: native share, tap-to-download, and URL cleanup."""
from pathlib import Path
import base64,shutil,zipfile,io
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
 errors=[];downloads=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda msg:errors.append('console: '+msg.text) if msg.type=='error' else None)
 page.on('download',lambda d:downloads.append(d.suggested_filename))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("""() => {window.PAWDAYS_CONFIG={};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}})}""")
 page.evaluate((ROOT/'backup.js').read_text())
 page.evaluate((ROOT/'app.js').read_text()+"""
 window.__shared=[];
 window.__revoked=[];
 const oldRevoke=URL.revokeObjectURL.bind(URL);
 URL.revokeObjectURL=(url)=>{window.__revoked.push(url);oldRevoke(url)};
 Object.defineProperty(navigator,'canShare',{configurable:true,value:payload=>Boolean(payload.files?.length===1)});
 Object.defineProperty(navigator,'share',{configurable:true,value:async payload=>{
  window.__shared.push({count:payload.files?.length,filename:payload.files?.[0]?.name,size:payload.files?.[0]?.size});
 }});
 window.__backupImage=new Blob([Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='),c=>c.charCodeAt(0))],{type:'image/png'});
 idbGet=async()=>window.__backupImage;
 meta.state.pets.push({id:'pet-1',name:'備份貓',species:'cat',joined_on:'2026-01-01'});
 meta.state.diary_entries.push({id:'diary-1',pet_id:'pet-1',occurred_on:'2026-10-27',mood:'happy',note:'今天很可愛'});
 meta.state.media_assets.push({id:'pic-1',pet_id:'pet-1',diary_id:'diary-1',object_path:'local:pic-1',mime_type:'image/png',size_bytes:window.__backupImage.size,created_at:'2026-10-27T01:00:00Z'});
 render();
 """)
 page.locator('#account-btn').click()
 page.locator('[data-action=exportFull]').click()
 link=page.locator('.backup-save-link')
 try:
  link.wait_for(timeout=7000)
 except Exception as exc:
  debug=page.evaluate("""() => ({toast:document.getElementById('toast')?.textContent,dialog:document.querySelector('.modal')?.getAttribute('aria-label'),linkCount:document.querySelectorAll('.backup-save-link').length,hasZip:!!window.PawDaysBackup})""")
  raise AssertionError(f'Mobile backup dialog did not appear: {debug}; errors: {errors}') from exc
 assert page.get_by_text('完整備份已準備好').count()>0
 assert downloads==[], 'Backup must not auto-download after async processing'
 assert link.get_attribute('download').endswith('.zip')
 assert link.get_attribute('href').startswith('blob:')
 assert link.is_visible()
 assert page.locator('[data-action=sharePreparedBackup]').is_visible()
 page.locator('[data-action=sharePreparedBackup]').click()
 data=page.evaluate('window.__shared')
 assert len(data)==1 and data[0]['count']==1 and data[0]['filename'].endswith('.zip') and data[0]['size']>0,data
 with page.expect_download(timeout=15000) as downloaded:
  link.click()
 raw=Path(downloaded.value.path()).read_bytes()
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  assert z.read('photos/pic-1.png')==PNG
 blob_link=link.get_attribute('href')
 page.get_by_role('button',name='關閉').click()
 assert page.evaluate('(url)=>window.__revoked.includes(url)',blob_link)
 assert page.locator('.backup-save-link').count()==0
 assert not errors,errors
 browser.close()
print('PASS: mobile prepared ZIP, direct user click, native share and cleanup')
