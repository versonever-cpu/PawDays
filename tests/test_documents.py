"""PD-17 local documents: types, preview, privacy, edit, and ZIP v3/v5. No Supabase."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import base64, json, os, shutil, tempfile, zipfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
PDF = b"""%PDF-1.4
1 0 obj<</Type /Catalog /Pages 2 0 R>>endobj
2 0 obj<</Type /Pages /Count 2 /Kids [3 0 R 4 0 R]>>endobj
3 0 obj<</Type /Page /Parent 2 0 R /MediaBox [0 0 300 300]>>endobj
4 0 obj<</Type /Page /Parent 2 0 R /MediaBox [0 0 300 300]>>endobj
trailer<</Root 1 0 R>>
%%EOF
"""
TXT = '晶片號碼只給飼主自己看'.encode()

def open_documents(page):
    page.locator('.tabbar [data-tab=health]').click()
    page.locator('#screen [data-tab=documents]').click()
    page.locator('[data-documents-root]').wait_for()

def upload(page, path, category, title, note):
    page.locator('[data-action=addDocument]').click()
    form = page.locator('form[data-form=documentUpload]')
    form.locator('[name=file]').set_input_files(str(path))
    form.locator('[name=category]').select_option(category)
    form.locator('[name=title]').fill(title)
    form.locator('[name=note]').fill(note)
    form.locator('button[type=submit]').click()
    page.locator(f'[data-doc-id] strong:text("{title}")').wait_for()

def export_zip(page, dest):
    page.locator('#account-btn').click()
    page.locator('[data-action=exportFull]').click()
    page.locator('.backup-save-link').wait_for()
    with page.expect_download() as download:
        page.locator('.backup-save-link').click()
    download.value.save_as(str(dest))
    page.locator('.modal [data-action=close]').click()

def restore(page, path):
    page.locator('#account-btn').click()
    page.locator('[data-action=restoreGuest]').click()
    form = page.locator('form[data-form=restoreGuest]')
    form.locator('[name=archive]').set_input_files(str(path))
    form.locator('[name=accept]').check()
    form.locator('button[type=submit]').click()

with tempfile.TemporaryDirectory() as td:
    temp = Path(td)
    for name in ['index.html', 'app.js', 'style.css', 'backup.js', 'sw.js', 'manifest.webmanifest']:
        shutil.copy(ROOT / name, temp / name)
    (temp / 'app.js').write_text((ROOT / 'app.js').read_text() + '''
window.__testInspect=inspectGuestArchive;
window.__testRestore=restoreGuestArchive;
window.__testClearGuestRecords=()=>{meta.state=fresh();meta.currentPet=null;localStorage.removeItem(STORE_KEY);};
''')
    (temp / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    (temp / 'features').mkdir()
    shutil.copy(ROOT / 'features' / 'documents.js', temp / 'features' / 'documents.js')
    (temp / 'vaccine.png').write_bytes(PNG)
    (temp / 'report.pdf').write_bytes(PDF)
    (temp / 'chip.txt').write_bytes(TXT)
    (temp / 'fake.pdf').write_bytes(b'<html><script>alert(1)</script></html>')
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(temp)))
    server.handle_error = lambda *args: None
    Thread(target=server.serve_forever, daemon=True).start()
    artifacts = Path('/opt/cursor/artifacts')
    artifacts.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
                executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),
                args=['--no-sandbox'])
            url = f'http://127.0.0.1:{server.server_port}/index.html'
            context = browser.new_context(accept_downloads=True, viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.goto(url)
            page.locator('[data-action=addPet]').click()
            page.locator('[name=name]').fill('麻糬')
            page.locator('form[data-form=pet] button').click()
            page.locator('.hero h2').wait_for()
            legacy = temp / 'legacy-v3.zip'
            export_zip(page, legacy)
            with zipfile.ZipFile(legacy) as archive:
                legacy_manifest = json.loads(archive.read('records.json'))
            assert legacy_manifest['version'] == 3 and 'documents' not in legacy_manifest, legacy_manifest['version']
            open_documents(page)
            assert '沒有公開連結' in page.locator('[data-documents-root]').inner_text()
            assert 'PD-13' in page.locator('[data-documents-root]').inner_text()
            upload(page, temp / 'vaccine.png', 'vaccine', '狂犬病證明', '診所備註')
            stored = page.evaluate('JSON.parse(localStorage.getItem("pawdays-documents-v1"))')
            row = stored['owners']['guest'][0]
            assert row['category'] == 'vaccine' and row['visibility'] == 'owner' and row['storage'] == 'local'
            assert row['object_path'] == 'local:' + row['id'] and 'http' not in json.dumps(stored)
            page.locator('[data-action=documentPreview]').click()
            page.locator('img[data-doc-preview]').wait_for()
            page.screenshot(path=str(artifacts / 'documents-image-preview.png'))
            page.locator('.modal [data-action=close]').click()
            page.locator('[data-action=documentEdit]').click()
            edit = page.locator('form[data-form=documentEdit]')
            edit.locator('[name=title]').fill('狂犬病證明已更新')
            edit.locator('[name=note]').fill('改過的備註')
            edit.locator('[name=category]').select_option('checkup')
            edit.locator('button[type=submit]').click()
            page.locator('strong:text("狂犬病證明已更新")').wait_for()
            page.locator('[data-action=pets]').click()
            page.locator('[data-action=addPet]').click()
            page.locator('form[data-form=pet] [name=name]').fill('豆豆')
            page.locator('form[data-form=pet] button').click()
            page.locator('[data-documents-root] .heading', has_text='豆豆').wait_for()
            page.locator('[data-action=pets]').click()
            page.locator('.pet-card', has_text='麻糬').locator('[data-action=choosePet]').click()
            open_documents(page)
            page.locator('[data-action=documentEdit]').click()
            page.locator('form[data-form=documentEdit] [name=pet_id]').select_option(label='豆豆')
            page.locator('form[data-form=documentEdit] button[type=submit]').click()
            page.locator('#toast', has_text='已改掛到另一隻毛孩').wait_for()
            assert page.locator('strong:text("狂犬病證明已更新")').count() == 0
            page.locator('[data-action=pets]').click()
            page.locator('.pet-card', has_text='豆豆').locator('[data-action=choosePet]').click()
            open_documents(page)
            page.locator('strong:text("狂犬病證明已更新")').wait_for()
            upload(page, temp / 'report.pdf', 'checkup', '年度健檢', '兩頁報告')
            upload(page, temp / 'chip.txt', 'chip', '晶片登記', '只留在這台')
            page.locator('[data-doc-id]', has_text='年度健檢').locator('[data-action=documentPreview]').click()
            page.locator('[data-doc-page-label]').wait_for()
            assert page.locator('[data-doc-page-label]').inner_text() == '第 1 / 2 頁'
            page.locator('[data-action=documentPage]', has_text='下一頁').click()
            page.locator('[data-doc-page-label]', has_text='第 2 / 2 頁').wait_for()
            assert '#page=2' in page.locator('[data-doc-preview]').get_attribute('data')
            page.screenshot(path=str(artifacts / 'documents-pdf-page.png'))
            page.locator('.modal [data-action=close]').click()
            page.locator('[data-doc-id]', has_text='晶片登記').locator('[data-action=documentPreview]').click()
            assert '晶片號碼只給飼主自己看' in page.locator('pre[data-doc-preview]').inner_text()
            page.locator('.modal [data-action=close]').click()
            page.screenshot(path=str(artifacts / 'documents-list.png'))
            page.locator('[data-action=addDocument]').click()
            bad = page.locator('form[data-form=documentUpload]')
            bad.locator('[name=file]').set_input_files(str(temp / 'fake.pdf'))
            bad.locator('[name=title]').fill('不該存')
            bad.locator('button[type=submit]').click()
            page.locator('.form-error', has_text='檔案內容與格式不符').wait_for()
            page.locator('.modal [data-action=close]').click()
            page.locator('[data-action=discardDraft]').click()
            assert page.locator('strong:text("不該存")').count() == 0
            page.locator('[data-doc-filter]').select_option('insurance')
            assert '這個分類還沒有文件' in page.locator('[data-documents-root]').inner_text()
            page.locator('[data-doc-filter]').select_option('all')
            page.locator('[data-doc-id]', has_text='晶片登記').locator('[data-action=documentDownload]').click()
            page.locator('.doc-save-link').wait_for()
            with page.expect_download() as downloaded:
                page.locator('.doc-save-link').click()
            assert downloaded.value.suggested_filename.endswith('.txt')
            page.locator('.modal [data-action=close]').click()
            rules = page.evaluate('''() => {
              const docs = window.PawDaysDocuments;
              const owner = '11111111-1111-4111-8111-111111111111';
              const path = docs.draftObjectPath(owner, 'pet-1', 'doc-1', 'pdf');
              let badOwner = false;
              try { docs.draftObjectPath('not-a-uuid', 'pet-1', 'doc-1', 'pdf'); } catch(e) { badOwner = true; }
              const base = {id:'doc-1', pet_id:'pet-1', ext:'pdf', visibility:'owner', storage:'local', object_path:'local:doc-1', owner_key:'guest'};
              return {
                path, badOwner, http: path.includes('http'),
                names: [docs.backupNameOk('documents/abc.pdf'), docs.backupNameOk('documents/../a.pdf'), docs.backupNameOk('photos/a.jpg')],
                cap: docs.backupFileCap('documents/abc.txt') === 512 * 1024 && docs.backupFileCap('documents/abc.pdf') === 8 * 1024 * 1024,
                own: docs.accessDecision(base, {ownerKey:'guest'}).allow,
                other: docs.accessDecision(base, {ownerKey:'other'}).allow,
                house: docs.accessDecision({...base, visibility:'household'}, {ownerKey:'guest'}).allow,
                link: docs.accessDecision({...base, object_path:'https://example.com/a.pdf'}, {ownerKey:'guest'}).allow
              };
            }''')
            assert rules['badOwner'] and not rules['http'] and rules['path'].endswith('/documents/pet-1/doc-1.pdf')
            assert rules['names'] == [True, False, False] and rules['cap'] and rules['own']
            assert not rules['other'] and not rules['house'] and not rules['link']
            full = temp / 'documents-v5.zip'
            export_zip(page, full)
            with zipfile.ZipFile(full) as archive:
                manifest = json.loads(archive.read('records.json'))
                names = archive.namelist()
            assert manifest['version'] == 5 and len(manifest['documents']) == 3
            assert all(item['visibility'] == 'owner' and item['storage'] == 'local' and item['object_path'].startswith('local:') for item in manifest['documents'])
            assert 'http' not in json.dumps(manifest)
            assert sum(name.startswith('documents/') for name in names) == 3
            page.locator('#account-btn').click()
            with page.expect_download() as text_export:
                page.locator('.modal [data-action=export]').click()
            json_path = temp / 'records-only.json'
            text_export.value.save_as(str(json_path))
            raw_json = json_path.read_text()
            assert '狂犬病' not in raw_json and '不含照片' in raw_json
            page.locator('.modal [data-action=close]').click()
            stored_now = page.evaluate('localStorage.getItem("pawdays-v2-guest")')
            assert '狂犬病' not in stored_now and 'documents' not in json.loads(stored_now)['state']
            other = page.evaluate('''() => {
              const store = JSON.parse(localStorage.getItem('pawdays-documents-v1'));
              const sample = store.owners.guest[0];
              store.owners['other-user'] = [{...sample, id:'other-doc', owner_key:'other-user', title:'別人的保單', object_path:'local:other-doc'}];
              localStorage.setItem('pawdays-documents-v1', JSON.stringify(store));
              return true;
            }''')
            assert other
            open_documents(page)
            assert '別人的保單' not in page.locator('#screen').inner_text()
            fresh = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
            legacy_page = fresh.new_page()
            legacy_page.goto(url)
            restore(legacy_page, legacy)
            legacy_page.locator('.hero h2', has_text='麻糬').wait_for()
            assert legacy_page.evaluate('window.PawDaysDocuments.hasLocalRows()') is False
            fresh.close()
            restored = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
            page2 = restored.new_page()
            page2.goto(url)
            restore(page2, full)
            page2.locator('.hero h2').wait_for()
            page2.locator('[data-action=pets]').click()
            page2.locator('.pet-card', has_text='豆豆').locator('[data-action=choosePet]').click()
            open_documents(page2)
            assert page2.locator('[data-doc-id]').count() == 3
            page2.reload()
            page2.locator('[data-action=pets]').click()
            page2.locator('.pet-card', has_text='豆豆').locator('[data-action=choosePet]').click()
            open_documents(page2)
            page2.locator('strong:text("年度健檢")').wait_for()
            hostile = page2.evaluate('''(manifest) => {
              const inspect = (files) => { try { window.__testInspect(files); return ''; } catch (e) { return e.message; } };
              const encode = (value) => new TextEncoder().encode(JSON.stringify(value));
              const baseFiles = new Map([['records.json', encode(manifest)]]);
              for (const doc of manifest.documents) baseFiles.set('documents/' + doc.id + '.' + doc.ext, new Uint8Array());
              const rejected = [];
              const mutations = [
                (m) => { m.documents[0].category = 'diagnosis'; },
                (m) => { m.documents[0].visibility = 'household'; },
                (m) => { m.documents[0].object_path = 'https://files.example/a.pdf'; },
                (m) => { m.documents[0].pet_id = 'missing-pet'; },
                (m) => { m.documents[0].url = 'https://files.example/a.pdf'; },
                (m) => { m.version = 3; }
              ];
              for (const mutate of mutations) {
                const copy = structuredClone(manifest); mutate(copy);
                rejected.push(Boolean(inspect(new Map([['records.json', encode(copy)]]))));
              }
              const traversal = (() => {
                try {
                  const archive = window.PawDaysBackup.zip([
                    {name:'records.json', data:encode({ok:true})},
                    {name:'documents/../secret.pdf', data:new Uint8Array([37,80,68,70,45])}
                  ]);
                  return archive.arrayBuffer().then(buf => {
                    try { window.PawDaysBackup.readZip(new Uint8Array(buf)); return ''; }
                    catch (e) { return e.message; }
                  });
                } catch (e) { return Promise.resolve(e.message); }
              })();
              const oversized = (() => {
                const data = new Uint8Array(512 * 1024 + 1); data.fill(65);
                const archive = window.PawDaysBackup.zip([
                  {name:'records.json', data:encode({ok:true})},
                  {name:'documents/big.txt', data}
                ]);
                return archive.arrayBuffer().then(buf => {
                  try { window.PawDaysBackup.readZip(new Uint8Array(buf)); return ''; }
                  catch (e) { return e.message; }
                });
              })();
              return Promise.all([traversal, oversized]).then(([path, size]) => ({rejected, path, size}));
            }''', manifest)
            assert all(hostile['rejected']), hostile
            assert '不允許' in hostile['path'] and '安全上限' in hostile['size']
            before = page.evaluate('localStorage.getItem("pawdays-documents-v1")')
            page.locator('#account-btn').click()
            page.locator('[data-action=restoreGuest]').click()
            page.locator('text=目前已有本機資料').wait_for()
            assert page.locator('form[data-form=restoreGuest]').count() == 0
            assert page.evaluate('localStorage.getItem("pawdays-documents-v1")') == before
            page.locator('.modal [data-action=close]').click()
            blocked = page.evaluate('''async () => {
              window.__testClearGuestRecords();
              const blob = await fetch('documents-v5.zip').then(response => response.blob());
              const file = new File([blob], 'documents-v5.zip', {type:'application/zip'});
              try { await window.__testRestore(file); return 'allowed'; }
              catch (error) { return error.message; }
            }''')
            assert '保護現有紀錄' in blocked, blocked
            assert page.evaluate('localStorage.getItem("pawdays-documents-v1")') == before
            chip = page2.locator('[data-doc-id]', has_text='晶片登記')
            chip.locator('[data-action=documentDelete]').click()
            chip.locator('[data-action=documentDelete]', has_text='再按一次刪除').click()
            page2.locator('#toast', has_text='已刪除文件').wait_for()
            titles = page2.evaluate('JSON.parse(localStorage.getItem("pawdays-documents-v1")).owners.guest.map(row => row.title)')
            assert '晶片登記' not in titles, titles
            page2.reload()
            page2.locator('[data-action=pets]').click()
            page2.locator('.pet-card', has_text='豆豆').locator('[data-action=choosePet]').click()
            open_documents(page2)
            assert page2.locator('strong:text("晶片登記")').count() == 0
            assert page2.locator('[data-doc-id]').count() == 2
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
print('PASS: local documents, privacy draft, and ZIP v5 round trip')
