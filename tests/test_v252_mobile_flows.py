"""Real SW/IndexedDB mobile flows: camera entry, framing, original retention, save + calendar."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import base64, os, shutil, struct, tempfile, zlib
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, max-age=0, must-revalidate')
        super().end_headers()

def portrait():
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    rows = b''.join(b'\x00' + bytes((240, 25, 20) if y < 200 else (20, 50, 230)) * 400 for y in range(800))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 400, 800, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')

with tempfile.TemporaryDirectory() as tmp:
    site = Path(tmp)
    for name in ('index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'manifest.webmanifest'):
        shutil.copy(ROOT / name, site / name)
    shutil.copytree(ROOT / 'icons', site / 'icons')
    (site / 'config.js').write_text('window.PAWDAYS_CONFIG={};')
    photo = site / 'portrait.png'; photo.write_bytes(portrait())
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=tmp))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
                executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None, args=['--no-sandbox'])
            ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', service_workers='allow')
            page = ctx.new_page(); errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.wait_for_function('navigator.serviceWorker.controller')
            page.locator('[data-action=addPet]').click()
            page.locator('form[data-form=pet] [name=name]').fill('裁切測試狗')
            page.locator('form[data-form=pet] button:not([type=button])').click()
            page.locator('.hero h2').wait_for()
            state = lambda: page.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state')
            assert page.locator('#screen .section-row h3').all_text_contents() == ['日常觀察', '今天的摘要', '快速記錄']  # 11/24 home layers: 今日快記 first, 今天的摘要／快速記錄 inside 更多
            assert page.locator('.daily-shortcuts button').evaluate_all('(ns)=>ns.map(n=>n.dataset.action)') == ['quickWeight', 'addDiary', 'addActivity', 'fundExpense', 'recordRecommendations']  # owner 11/24: 常用推薦 joins 快速記錄

            page.locator('[data-action=avatarMenu]').click()
            camera = page.locator('form[data-avatar-source=camera] input[type=file]')
            library = page.locator('form[data-avatar-source=library] input[type=file]')
            assert camera.get_attribute('capture') == 'environment' and library.get_attribute('capture') is None
            library.set_input_files(str(photo))
            page.locator('#avatar-crop-canvas').wait_for()
            assert not state()['media_assets'] and not state()['pets'][0].get('avatar_media_id')
            pixel = lambda: page.evaluate("Array.from(document.getElementById('avatar-crop-canvas').getContext('2d').getImageData(320,80,1,1).data)")
            assert pixel()[0] > 200  # The head at the very top is visible in the initial full-image view.
            page.locator('.modal [data-action=avatarMenu]').click()
            assert not state()['media_assets']  # Cancel never writes photos or changes the avatar.

            camera = page.locator('form[data-avatar-source=camera] input[type=file]')
            camera.set_input_files(str(photo))  # Simulates a camera result; real OS camera still needs iPhone acceptance.
            canvas = page.locator('#avatar-crop-canvas'); canvas.wait_for()
            for width in (320, 390):
                page.set_viewport_size({'width': width, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert page.locator('[data-action=avatarCropSave]').bounding_box()['height'] >= 44
            page.locator('#avatar-crop-zoom').evaluate("e=>{e.value='2';e.dispatchEvent(new Event('input',{bubbles:true}))}")
            assert pixel()[2] > 180  # Center crop alone cuts off the head, reproducing the reported problem.
            box = canvas.bounding_box()
            page.mouse.move(box['x']+box['width']/2, box['y']+box['height']*.25)
            page.mouse.down()
            page.mouse.move(box['x']+box['width']/2, box['y']+box['height']*.75, steps=8)
            page.mouse.up()
            assert pixel()[0] > 200  # Moving the image restores the head before saving.
            page.locator('[data-action=avatarCropSave]').click()
            page.wait_for_function("document.querySelector('.hero img.pet-photo')?.complete && document.querySelector('.hero img.pet-photo').naturalWidth>0")
            saved = state(); assert len(saved['media_assets']) == 2
            avatar = saved['pets'][0]['avatar_media_id']
            page.evaluate("""() => {window.__testPhoto=async id=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('pawdays-v2-photos',1);r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const value=await new Promise((ok,bad)=>{const r=db.transaction('images','readonly').objectStore('images').get(id);r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});db.close();return value instanceof Blob?value:new Blob([value.bytes],{type:value.mime_type})}}""")
            dimensions = page.evaluate("""async ids => {const out=[];for(const id of ids){const b=await window.__testPhoto(id);const image=await createImageBitmap(b);out.push({id,w:image.width,h:image.height});image.close()}return out}""", [m['id'] for m in saved['media_assets']])
            original = next(d['id'] for d in dimensions if d['w'] == 400 and d['h'] == 800)
            assert any(d['id']==avatar and d['w']==640 and d['h']==640 for d in dimensions)
            assert page.evaluate("""async id=>{const image=await createImageBitmap(await window.__testPhoto(id));const c=document.createElement('canvas');c.width=c.height=640;c.getContext('2d').drawImage(image,0,0);const p=Array.from(c.getContext('2d').getImageData(320,80,1,1).data);image.close();return p[0]>180&&p[2]<80}""", avatar)
            page.reload(); page.locator('.hero img.pet-photo').wait_for()
            page.locator('[data-action=avatarMenu]').click()
            page.locator(f'[data-action=avatarPick][data-id="{original}"]').click()
            canvas = page.locator('#avatar-crop-canvas'); canvas.wait_for()
            assert pixel()[0] > 200  # Original is available for a fresh crop after reload.
            box = canvas.bounding_box()
            def pointer(kind, pid, x, y):
                canvas.dispatch_event(kind, {'pointerId':pid, 'pointerType':'touch', 'clientX':x, 'clientY':y, 'bubbles':True, 'cancelable':True})
            x, y = box['x']+box['width']/2, box['y']+box['height']/2
            pointer('pointerdown', 11, x-35, y); pointer('pointerdown', 12, x+35, y)
            pointer('pointermove', 12, x+105, y)
            assert float(page.locator('#avatar-crop-zoom').input_value()) > 1.5
            pointer('pointercancel', 11, x-35, y); pointer('pointerup', 12, x+105, y)
            page.locator('[data-action=avatarCropFit]').click()
            assert page.locator('#avatar-crop-zoom').input_value() == '1'
            page.locator('[data-action=avatarCropSave]').click()
            page.wait_for_function("!document.querySelector('#avatar-crop-canvas')")
            assert len(state()['media_assets']) == 3  # Re-cropping an album photo does not duplicate the original.

            # Respect camera EXIF orientation before manual framing.
            raw = base64.b64decode(page.evaluate("""()=>{const c=document.createElement('canvas');c.width=400;c.height=200;c.getContext('2d').fillRect(0,0,400,200);return c.toDataURL('image/jpeg').split(',')[1]}"""))
            exif = b'Exif\0\0II' + struct.pack('<HIH',42,8,1) + struct.pack('<HHIHHI',0x112,3,1,6,0,0)
            rotated = site / 'camera-rotated.jpg'; rotated.write_bytes(raw[:2]+b'\xff\xe1'+struct.pack('>H',len(exif)+2)+exif+raw[2:])
            page.locator('[data-action=avatarMenu]').click()
            page.locator('form[data-avatar-source=library] input[type=file]').set_input_files(str(rotated))
            page.locator('#avatar-crop-canvas').wait_for()
            assert page.evaluate("(()=>{const c=document.getElementById('avatar-crop-canvas').getContext('2d');return c.getImageData(10,320,1,1).data[0]>240&&c.getImageData(320,320,1,1).data[0]<10})()")
            page.locator('[data-action=close]').click()
            assert len(state()['media_assets']) == 3

            # New and edited medication forms both go straight from save to calendar confirmation.
            page.locator('.tabbar [data-tab=health]').click(); page.locator('[data-action=addMedication]').click()
            form = page.locator('form[data-form=medication]')
            form.locator('[name=name]').fill('提醒流程測試')
            form.locator('[name=reminder_time]').fill('08:00'); form.locator('[name=time2]').fill('20:00')
            with page.expect_download() as opening:
                form.locator('button[value=calendar]').click()
            assert 'BEGIN:VCALENDAR' in Path(opening.value.path()).read_text()
            page.locator('a.calendar-go').wait_for()
            assert '用藥已保存' in page.locator('.modal').inner_text()
            assert len(state()['medications']) == 1
            page.locator('[data-action=close]').click()
            page.locator('[data-action=editMedication]').click()
            form = page.locator('form[data-form=medicationEdit]')
            form.locator('[name=reminder_time]').fill('07:45'); form.locator('[name=time2]').fill('21:10')
            with page.expect_download() as opening:
                form.locator('button[value=calendar]').click()
            assert 'T074500' in Path(opening.value.path()).read_text()
            link = page.locator('a.calendar-go'); link.wait_for()
            ics = page.evaluate('async href=>(await fetch(href)).text()', link.get_attribute('href'))
            assert 'T074500' in ics and 'T211000' in ics and 'T080000' not in ics and len(state()['medications']) == 1
            page.locator('[data-action=close]').click(); page.locator('[data-action=editMedication]').click()
            form = page.locator('form[data-form=medicationEdit]')
            form.locator('[name=reminder_time]').fill('07:55'); form.locator('button[value=save]').click()
            page.wait_for_function('!document.querySelector(".modal")')
            assert state()['medications'][0]['dose_times'] == ['07:55','21:10'] and page.locator('a.calendar-go').count() == 0
            page.locator('[data-action=editMedication]').click()
            form = page.locator('form[data-form=medicationEdit]'); form.locator('[name=active]').select_option('no')
            assert form.locator('button[value=calendar]').is_disabled()
            form.locator('button[value=save]').click(); page.wait_for_function('!document.querySelector(".modal")')
            assert state()['medications'][0]['active'] is False
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
print('PASS: mobile camera entry, cancel, pan/pinch/zoom, original retention, EXIF, home order and save-to-calendar flow')
