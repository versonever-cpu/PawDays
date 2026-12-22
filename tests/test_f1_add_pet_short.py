"""F1 / UX S6 + M10-S13 (2026-12-22): shorter add-pet form. First layer keeps name, species, adoption date and one
"birthday or estimated age" choice; breed sits under an optional disclosure. Errors sit on the field and take focus;
the submit button no longer sticks over fields. Fake local data only. Chromium by default, WebKit with
PAWDAYS_BROWSER=webkit; widths 390 and 320."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
VIS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden]')})"""
def serve(t):
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    return srv,f'http://127.0.0.1:{srv.server_port}/index.html'
def launch(pw,engine):
    return pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")
def set_english(page,url):
    page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.goto(url)

engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
FIELDS="form[data-form=pet] input:not([type=hidden]),form[data-form=pet] select,form[data-form=pet] textarea"
with tempfile.TemporaryDirectory() as td:
    srv,url=serve(Path(td))
    try:
        with sync_playwright() as pw:
            browser=launch(pw,engine)
            for width in (390,320):
                page=browser.new_page(viewport={'width':width,'height':844})
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url);W=f'{engine} {width}'
                page.evaluate("handleAction('addPet')");form=page.locator('form[data-form=pet]')
                shown=page.evaluate(f"({VIS})('{FIELDS}').map(e=>e.name||e.id)")
                ok(len(shown)<=5 and {'name','species','joined_on','pet-age-choice'}<=set(shown),f'{W}: short first layer {shown}')
                ok('birthday' not in shown and 'estimated_years' not in shown,f'{W}: birthday and age fields wait for the choice')
                ok(no_overflow(page),f'{W}: no horizontal scroll')
                sub=form.locator('button[type=submit]')
                ok(page.evaluate("getComputedStyle(document.querySelector('form[data-form=pet] button[type=submit]')).position")!='sticky',f'{W}: submit button does not stick over fields')
                ok(sub.bounding_box()['height']>=44,f'{W}: submit at least 44px')
                # empty name: error on the field and focus
                form.locator('[name=name]').fill('');sub.click()
                ok(page.evaluate("document.activeElement?.name==='name'"),f'{W}: empty name takes focus')
                ok(form.locator('[name=name]').get_attribute('aria-invalid')=='true' and form.locator('#add-error-name').count()==1,f'{W}: name error linked')
                form.locator('[name=name]').fill('假資料乙')
                ok(form.locator('#add-error-name').count()==0,f'{W}: name error clears when fixed')
                # birthday after adoption
                form.locator('#pet-age-choice').select_option('birthday')
                ok(form.locator('[name=birthday]').is_visible(),f'{W}: birthday shows after choosing it')
                form.locator('[name=joined_on]').fill('2024-05-01');form.locator('[name=birthday]').fill('2024-06-01');sub.click()
                ok(page.evaluate("document.activeElement?.name==='birthday'"),f'{W}: late birthday takes focus')
                ok(form.locator('#add-error-birthday').count()==1,f'{W}: birthday error shown')
                form.locator('[name=birthday]').fill('2023-03-02')
                ok(form.locator('#add-error-birthday').count()==0,f'{W}: birthday error clears')
                form.locator('#pet-age-choice').select_option('estimate')
                ok(form.locator('[name=birthday]').is_hidden(),f'{W}: switching hides birthday')
                form.locator('#pet-age-choice').select_option('birthday')
                ok(form.locator('[name=birthday]').input_value()=='2023-03-02',f'{W}: birthday draft kept after switching back')
                ok(no_overflow(page),f'{W}: no horizontal scroll with errors')
                sub.click();page.wait_for_function("meta.state.pets.length===1")
                p=page.evaluate("meta.state.pets[0]")
                ok(p['name']=='假資料乙' and p.get('birthday')=='2023-03-02' and p.get('joined_on')=='2024-05-01',f'{W}: saved values {p}')
                page.reload();page.wait_for_function("meta.state.pets.length===1")
                ok(page.evaluate("meta.state.pets[0].birthday")=='2023-03-02',f'{W}: kept after reload')
                # estimate path saves without birthday
                page.evaluate("handleAction('addPet')");form=page.locator('form[data-form=pet]')
                form.locator('[name=name]').fill('假資料丙');form.locator('#pet-age-choice').select_option('estimate')
                form.locator('[name=estimated_years]').fill('3');form.locator('button[type=submit]').click()
                page.wait_for_function("meta.state.pets.length===2")
                q=page.evaluate("meta.state.pets.find(p=>p.name==='假資料丙')")
                ok(not q.get('birthday'),f'{W}: estimate path stores no birthday {q}')
                ok(not errors,f'{W}: no page errors {errors}')
                page.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'F1 S6 add-pet form cases passed ({engine}): {passed}')
