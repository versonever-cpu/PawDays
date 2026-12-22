"""PD-10-02/10-03: diary add/edit/backfill/delete; photos added later, moved out of a diary, deleted from the album,
reload retry; deleting a diary or an avatar never deletes album originals. Real IndexedDB on a local origin."""
from pathlib import Path
import base64, os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    (t/'a.png').write_bytes(PNG);(t/'b.png').write_bytes(PNG);(t/'fake.png').write_bytes(b'<html>not an image</html>')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            # backfilled diary with a photo
            page.evaluate("handleAction('addDiary')")
            page.locator('form[data-form=diary] [name=occurred_on]').fill('2026-10-01')
            page.locator('form[data-form=diary] [name=note]').fill('第一次去海邊')
            page.locator('form[data-form=diary] [name=photo]').set_input_files(str(t/'a.png'))
            page.locator('form[data-form=diary] button[type=submit]').click()
            page.wait_for_function("meta.state.diary_entries.length===1&&meta.state.media_assets.length===1")
            d=page.evaluate('meta.state.diary_entries[0]');assert d['occurred_on']=='2026-10-01',d
            did=d['id'];first=page.evaluate('meta.state.media_assets[0].id')
            # edit: add a second photo later; a fake image is rejected and text is still kept for retry
            page.evaluate(f"handleAction('editDiary','{did}')")
            assert page.locator('.diary-photo-item').count()==1
            page.locator('form[data-form=diaryEdit] [name=note]').fill('第一次去海邊，玩沙')
            page.locator('form[data-form=diaryEdit] [name=photo]').set_input_files(str(t/'fake.png'))
            page.locator('form[data-form=diaryEdit] button[type=submit]').click()
            page.wait_for_function("meta.state.diary_entries[0].note==='第一次去海邊，玩沙'")
            page.wait_for_timeout(200)
            assert page.evaluate('meta.state.media_assets.length')==1
            assert '照片未成功保存' in page.locator('#toast').inner_text(),page.locator('#toast').inner_text()
            page.evaluate(f"handleAction('editDiary','{did}')")
            page.locator('form[data-form=diaryEdit] [name=photo]').set_input_files(str(t/'b.png'))
            page.locator('form[data-form=diaryEdit] button[type=submit]').click()
            page.wait_for_function("meta.state.media_assets.length===2")
            second=page.evaluate(f"meta.state.media_assets.find(m=>m.id!=='{first}').id")
            assert page.evaluate(f"meta.state.media_assets.every(m=>m.diary_id==='{did}')")
            # move one photo out of the diary; it stays in the album with its bytes
            page.evaluate(f"handleAction('editDiary','{did}')")
            assert page.locator('.diary-photo-item').count()==2
            page.locator(f'[data-action=diaryPhotoDetach][data-id="{second}"]').click()
            page.wait_for_function(f"meta.state.media_assets.find(m=>m.id==='{second}').diary_id===null")
            assert page.locator('.diary-photo-item').count()==1
            assert page.evaluate(f"idbGet('{second}').then(b=>!!b)")
            # make the first photo the avatar
            page.evaluate(f"write('pets',{{avatar_media_id:'{first}'}},'update',currentPet().id).then(()=>render())")
            # delete the diary: two-step confirm; photos stay in the album
            page.evaluate(f"handleAction('editDiary','{did}')")
            del_btn=page.locator(f'[data-action=diaryDelete][data-id="{did}"]');del_btn.click()
            assert '再按一次' in del_btn.inner_text();assert page.evaluate('meta.state.diary_entries.length')==1
            del_btn.click();page.wait_for_function('meta.state.diary_entries.length===0')
            assert page.evaluate('meta.state.media_assets.length')==2 and page.evaluate('meta.state.media_assets.every(m=>m.diary_id===null)')
            # avatar photo cannot be deleted from the album; removing the avatar keeps the original
            page.locator('[data-tab=gallery]').first.click() if page.locator('[data-tab=gallery]').count() else page.evaluate("meta.tab='gallery';render()")
            page.evaluate("meta.tab='gallery';render();renderLocalPhotos()")
            page.wait_for_function(f"!!meta.photoUrls['{first}']&&!!meta.photoUrls['{second}']")
            page.evaluate(f"handleAction('viewPhoto','{first}')")
            assert page.locator('[data-action=photoDelete]').count()==0 and '大頭照' in page.locator('.modal').inner_text()
            err=page.evaluate(f"deleteGuestPhoto('{first}').then(()=>'',e=>e.message)");assert '大頭照' in err,err
            page.evaluate("close();handleAction('avatarRemove')")
            page.wait_for_function('meta.state.pets[0].avatar_media_id===null')
            assert page.evaluate('meta.state.media_assets.length')==2
            # delete a non-avatar album photo: two-step confirm; bytes removed
            page.evaluate(f"handleAction('viewPhoto','{second}')")
            b=page.locator(f'[data-action=photoDelete][data-id="{second}"]');b.click();assert '再按一次' in b.inner_text();b.click()
            page.wait_for_function('meta.state.media_assets.length===1')
            assert not page.evaluate(f"idbGet('{second}').then(b=>!!b)")
            # storage failure while deleting keeps the photo row
            err=page.evaluate(f"()=>{{const real=Storage.prototype.setItem;Storage.prototype.setItem=function(){{throw new DOMException('full','QuotaExceededError')}};return deleteGuestPhoto('{first}').then(()=>'',e=>e.message).finally(()=>{{Storage.prototype.setItem=real}})}}")
            assert err and page.evaluate('meta.state.media_assets.length')==1 and page.evaluate(f"idbGet('{first}').then(b=>!!b)"),err
            # retry button appears when a thumbnail is missing and reloads it
            page.evaluate(f"close();URL.revokeObjectURL(meta.photoUrls['{first}']);delete meta.photoUrls['{first}'];meta.tab='gallery';render()")
            assert page.locator('[data-action=photoReload]').is_visible()
            page.locator('[data-action=photoReload]').click();page.wait_for_function(f"!!meta.photoUrls['{first}']")
            assert page.locator('[data-action=photoReload]').count()==0
            # survives reload
            page.reload();page.wait_for_function('meta.state.pets.length===1')
            assert page.evaluate('meta.state.diary_entries.length')==0 and page.evaluate('meta.state.media_assets.length')==1
            assert not errors,errors
            browser.close()
    finally: srv.shutdown()
print('PASS: diary backfill/edit/add-photo-later/detach/delete keeps album originals; album delete guards avatar, confirms, removes bytes, rolls back on quota; reload retry')
