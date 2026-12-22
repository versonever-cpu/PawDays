"""Claude 2026-11-24: privacy — diary/observation photos were stored with the camera's EXIF location. JPEGs now lose the GPS
block (in place, orientation kept) and XMP/IPTC segments before they are saved. Fake images only, guest mode (the same
savePhoto path feeds the cloud upload). Cloud storage, WebKit and real iPhone photos are NOT covered here."""
from pathlib import Path
import io, os, shutil, struct, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
def jpeg_le():
    ex=Image.Exif();ex[0x0112]=6;ex[0x010F]='FakeMaker';ex[0x8825]={1:'N',2:(22.0,37.0,12.5),3:'E',4:(120.0,18.0,1.25)}
    xmp=b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description xmlns:exif="http://ns.adobe.com/exif/1.0/" exif:GPSLatitude="22,37.2N"/></rdf:RDF></x:xmpmeta>'
    b=io.BytesIO();Image.new('RGB',(40,20),(200,80,40)).save(b,'JPEG',exif=ex,xmp=xmp);return b.getvalue()
def jpeg_be():  # big-endian EXIF as iPhones write it
    i0=8;g=i0+2+2*12+4;d=g+2+2*12+4
    t=b'MM'+struct.pack('>HI',42,i0)+struct.pack('>H',2)+struct.pack('>HHIHH',0x0112,3,1,6,0)+struct.pack('>HHII',0x8825,4,1,g)+struct.pack('>I',0)
    t+=struct.pack('>H',2)+struct.pack('>HHI2s2s',1,2,2,b'N\0',b'\0\0')+struct.pack('>HHII',2,5,3,d)+struct.pack('>I',0)+struct.pack('>6I',22,1,37,1,125,10)
    app1=b'Exif\0\0'+t;b=io.BytesIO();Image.new('RGB',(16,16),(10,200,10)).save(b,'JPEG');j=b.getvalue()
    return j[:2]+b'\xff\xe1'+struct.pack('>H',len(app1)+2)+app1+j[2:]
def png():
    b=io.BytesIO();Image.new('RGB',(8,8),(1,2,3)).save(b,'PNG');return b.getvalue()
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            def upload(name,mime,data,n):
                page.evaluate("handleAction('addDiary')");page.locator('form[data-form=diary] [name=note]').fill('假資料照片 '+name)
                page.locator('form[data-form=diary] [name=photo]').set_input_files({'name':name,'mimeType':mime,'buffer':data})
                page.locator('form[data-form=diary] button[type=submit]').click();page.wait_for_function(f"meta.state.media_assets.length==={n}")
                m=page.evaluate(f"meta.state.media_assets[{n-1}]")
                stored=bytes(page.evaluate("async id=>{const b=await idbGet(id);return Array.from(new Uint8Array(await b.arrayBuffer()))}",m['id']))
                return m,stored
            for label,data,n in [('le',jpeg_le(),1),('be',jpeg_be(),2)]:
                src=Image.open(io.BytesIO(data));ok(dict(src.getexif().get_ifd(0x8825)),f'[{label}] fake source photo really has a location')
                m,stored=upload(f'{label}.jpg','image/jpeg',data,n)
                im=Image.open(io.BytesIO(stored));im.load();ex=im.getexif()
                ok(not dict(ex.get_ifd(0x8825)),f'[{label}] stored photo has no GPS location')
                ok(ex.get(0x0112)==6,f'[{label}] orientation is kept so the photo is not shown sideways')
                ok(im.size==src.size and 'xmp' not in im.info,f'[{label}] picture decodes at the same size and XMP is gone')
                ok(m['size_bytes']==len(stored) and m['mime_type']=='image/jpeg',f'[{label}] record size and type match the stored file')
            m,stored=upload('plain.png','image/png',png(),3);ok(stored==png(),'PNG photos are stored unchanged')
            ok(not errors,'no page errors: '+'; '.join(errors))
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude photo-location cases ({passed} checks)')
