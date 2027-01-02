"""PD-20-09: optional password encryption for the full ZIP backup.
- the normal backup sheet says plainly that the file is NOT encrypted;
- the encrypted copy needs matching 8+ character passwords, uses AES-256-GCM with PBKDF2, and the file contains no
  password, no plaintext diary text and no records.json;
- without a password / with a wrong password / after tampering nothing is read and a clear message is shown;
- a fresh, empty device restores the encrypted backup with the right password: records and photo bytes come back.
Real WebCrypto and IndexedDB on a local origin; fake data only."""
from pathlib import Path
import base64, os, shutil, tempfile, json
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=list(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='))
SECRET='只有主人知道的秘密日記'
PW='correct horse 毛孩'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def launch(pw):
    return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=launch(pw)
            ctx=browser.new_context(viewport={'width':390,'height':844});page=ctx.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill('加密麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            page.evaluate("""async ([png,secret])=>{const p=currentPet(),now=new Date().toISOString(),bytes=new Uint8Array(png);
              meta.state.diary_entries.push({id:'d-secret',pet_id:p.id,occurred_on:'2026-11-01',note:secret,mood:null,created_at:now,updated_at:now});
              meta.state.media_assets.push({id:'ph-enc',pet_id:p.id,diary_id:'d-secret',object_path:'local:ph-enc',mime_type:'image/png',size_bytes:bytes.length,created_at:now});
              await photosTransaction([{id:'ph-enc',blob:new Blob([bytes],{type:'image/png'})}],'add');saveGuest()}""",[PNG,SECRET])
            page.evaluate("handleAction('exportFull')");page.wait_for_function("meta.preparedBackup&&document.querySelector('[data-backup-unencrypted]')")
            assert '沒有加密' in page.locator('[data-backup-unencrypted]').inner_text()
            plain=page.evaluate("fetch(meta.preparedBackup.url).then(r=>r.arrayBuffer()).then(b=>[...new Uint8Array(b)])")
            assert SECRET.encode() in bytes(plain),'sanity: the plain backup really is readable'
            # mismatch and too-short passwords are refused, nothing replaced
            page.locator('details.backup-encrypt summary').click()
            f=page.locator('form[data-form=encryptBackup]');page.evaluate("document.querySelector('form[data-form=encryptBackup]').noValidate=true")
            f.locator('[name=password]').fill(PW);f.locator('[name=confirm]').fill(PW+'x');f.locator('button[type=submit]').click();page.wait_for_timeout(200)
            assert '不一樣' in page.locator('#toast').inner_text()+page.locator('.modal').inner_text()
            f.locator('[name=password]').fill('short');f.locator('[name=confirm]').fill('short');f.locator('button[type=submit]').click();page.wait_for_timeout(200)
            assert '8 到 128' in page.locator('#toast').inner_text()+page.locator('.modal').inner_text()
            assert not page.evaluate('meta.preparedBackup.encrypted')
            f.locator('[name=password]').fill(PW);f.locator('[name=confirm]').fill(PW);f.locator('button[type=submit]').click()
            page.wait_for_function("meta.preparedBackup?.encrypted===true&&document.querySelector('[data-backup-encrypted]')",timeout=30000)
            assert page.evaluate('meta.preparedBackup.filename').endswith('-encrypted.zip')
            enc=bytes(page.evaluate("fetch(meta.preparedBackup.url).then(r=>r.arrayBuffer()).then(b=>[...new Uint8Array(b)])"))
            # the file: a ZIP with a header, a README and ciphertext; no password, no plaintext, no records.json
            names=page.evaluate("b=>[...window.PawDaysBackup.readZip(new Uint8Array(b)).keys()].sort()",list(enc))
            assert sorted(names)==['README.txt','pawdays-encrypted.json','payload.bin'],names
            hdr=json.loads(page.evaluate("b=>new TextDecoder().decode(window.PawDaysBackup.readZip(new Uint8Array(b)).get('pawdays-encrypted.json'))",list(enc)))
            assert hdr['cipher']=='AES-256-GCM' and hdr['kdf']=='PBKDF2-SHA256' and hdr['iterations']>=600000,hdr
            for needle in [SECRET.encode(),PW.encode(),b'records.json',b'\x89PNG']: assert needle not in enc,needle
            # reading it: no password / wrong password / tampered payload / weakened header all refused
            page.evaluate("b=>{window.__enc=new File([new Uint8Array(b)],'pawdays-full-x-encrypted.zip',{type:'application/zip'})}",list(enc))
            msg=lambda js: page.evaluate(f"(async()=>{{try{{{js};return ''}}catch(e){{return e.message}}}})()")
            assert '已加密' in msg("await readGuestBackupFile(window.__enc)")
            assert '密碼不正確' in msg("backupPasswords.set(window.__enc,'wrong password');await readGuestBackupFile(window.__enc)")
            tampered=msg("""const m=window.PawDaysBackup.readZip(new Uint8Array(await window.__enc.arrayBuffer())),p=new Uint8Array(m.get('payload.bin'));p[p.length-5]^=1;
              const z=window.PawDaysBackup.zip([{name:'pawdays-encrypted.json',data:m.get('pawdays-encrypted.json')},{name:'README.txt',data:m.get('README.txt')},{name:'payload.bin',data:p}]);
              const f=new File([z],'t.zip');backupPasswords.set(f,%s);await readGuestBackupFile(f)"""%json.dumps(PW))
            assert '密碼不正確，或檔案已損毀' in tampered,tampered
            weak=msg("""const m=window.PawDaysBackup.readZip(new Uint8Array(await window.__enc.arrayBuffer())),h=JSON.parse(new TextDecoder().decode(m.get('pawdays-encrypted.json')));h.iterations=1;
              const z=window.PawDaysBackup.zip([{name:'pawdays-encrypted.json',data:new TextEncoder().encode(JSON.stringify(h))},{name:'README.txt',data:m.get('README.txt')},{name:'payload.bin',data:m.get('payload.bin')}]);
              const f=new File([z],'t.zip');backupPasswords.set(f,%s);await readGuestBackupFile(f)"""%json.dumps(PW))
            assert '不支援' in weak,weak
            ok=page.evaluate("(async pw=>{backupPasswords.set(window.__enc,pw);const r=await readGuestBackupFile(window.__enc);return [r.data.pets.length,r.data.diary_entries[0].note,r.restorePhotos.length]})(%s)"%json.dumps(PW))
            assert ok==[1,SECRET,1],ok
            # the password is not kept anywhere in storage
            stored=page.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)])))")
            assert PW not in stored
            ctx.close()
            # ---- a fresh, empty device: verify with a wrong password (inline refusal), then restore with the right one
            ctx2=browser.new_context(viewport={'width':390,'height':844});p2=ctx2.new_page();p2.on('pageerror',lambda e:errors.append(str(e)))
            p2.goto(url);p2.wait_for_function("typeof handleAction==='function'")
            tmp=t/'pawdays-full-x-encrypted.zip';tmp.write_bytes(enc)
            p2.evaluate("handleAction('verifyBackup')")
            p2.locator('#verify-archive').set_input_files(str(tmp));p2.locator('#verify-password').fill('nope nope')
            p2.locator('form[data-form=verifyBackup] button[type=submit]').click();p2.wait_for_timeout(1500)
            assert '密碼不正確' in p2.locator('#toast').inner_text()+p2.locator('.modal').inner_text()
            assert p2.evaluate('meta.state.pets.length')==0
            p2.evaluate("close();handleAction('restoreGuest')")
            p2.locator('#restore-archive').set_input_files(str(tmp));p2.locator('#restore-password').fill(PW)
            p2.locator('form[data-form=restoreGuest] [name=accept]').check();p2.locator('form[data-form=restoreGuest] button[type=submit]').click()
            p2.wait_for_function("meta.state.pets.length===1",timeout=30000)
            assert p2.evaluate("meta.state.diary_entries[0].note")==SECRET
            assert p2.evaluate("idbKeys('pawdays-v2-photos','images')")==['ph-enc']
            stored=p2.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)])))")
            assert PW not in stored
            assert not errors,errors
            browser.close()
    finally: srv.shutdown()
print('PASS: plain backups are labelled unencrypted; encrypted copy hides contents, refuses wrong/missing passwords and tampering, and restores on an empty device')
