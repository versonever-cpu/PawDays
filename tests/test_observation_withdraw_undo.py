"""id140 (2026-12-17): H59/R21 redo. After withdrawing one daily observation, an instant-undo card shows for
5 seconds (same as the delete undo, id139), with its own dismiss button. Each withdrawal has its own card.
History restore still works afterwards. Fake local data only; Chromium or WebKit (PAWDAYS_BROWSER=webkit)."""
from pathlib import Path
import os, shutil, tempfile, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import TimeoutError as PlaywrightTimeout, sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for width in (390,320):
                page=browser.new_page(viewport={'width':width,'height':844})
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url)
                W=f'{engine} {width}'
                def add_pet(name):
                    if page.locator('[data-action=addPet]:visible').count()==0: page.evaluate("handleAction('addPet')")
                    else: page.locator('[data-action=addPet]:visible').first.click()
                    page.locator('form[data-form=pet] [name=name]').fill(name);page.locator('form[data-form=pet] button[type=submit]').click()
                    page.wait_for_function(f"meta.state.pets.some(p=>p.name==={name!r})")
                add_pet('假資料甲')
                pa=page.evaluate("meta.state.pets[0].id")
                def add_obs(kind,status):
                    n=page.evaluate("meta.state.health_observations.length")
                    page.evaluate(f"handleAction('observation','{kind}')")
                    page.locator(f'form[data-form=observation] input[name=status][value={status}]').check()
                    page.locator('form[data-form=observation] button[type=submit]').click()
                    page.wait_for_function(f"meta.state.health_observations.length==={n+1}")
                    return page.evaluate("meta.state.health_observations.at(-1).id")
                o1=add_obs('stool','soft');o2=add_obs('stool','formed')
                page.evaluate("meta.observationUndo=null;meta.tab='health';render()")
                def withdraw(oid):
                    page.evaluate(f"handleAction('editObservation','{oid}')")
                    page.locator('[data-action=observationDelete]').click()
                    page.locator('form[data-form=observationDelete] button[type=submit]').click()
                    page.wait_for_function(f"!observationRows().some(r=>r.id==='{oid}')")
                card=lambda oid: page.locator(f'#observation-withdrawals [data-observation-withdrawal="{oid}"]')

                # 1. withdraw shows one card naming 5 seconds; toast also names it; undo restores the same row
                withdraw(o1);t0=time.monotonic()
                ok(card(o1).count()==1,f'{W}: undo card shows after withdrawing')
                txt=card(o1).inner_text()
                ok('5 秒內' in txt and '立即復原' in txt and '關閉提示' in txt,f'{W}: card copy {txt}')
                # The toast fades in from visibility:hidden, so its first frame reads as empty: wait until it is really visible with the right copy.
                try: page.wait_for_function("()=>{const n=document.getElementById('toast');return n.classList.contains('show')&&getComputedStyle(n).visibility==='visible'&&n.innerText.includes('5 秒內可按「立即復原」')}",timeout=1500);seen=True
                except PlaywrightTimeout: seen=False
                ok(seen,f"{W}: toast copy visible {page.evaluate('''()=>{const n=document.getElementById('toast'),c=getComputedStyle(n);return [n.className,c.visibility,c.opacity,n.textContent]}''')}")
                box=page.evaluate(f"""[...document.querySelectorAll('[data-observation-withdrawal="{o1}"] button')].map(b=>{{const r=b.getBoundingClientRect();return [r.height>=44,r.left>=0&&r.right<=innerWidth]}})""")
                ok(all(all(x) for x in box),f'{W}: both buttons ≥44px and on screen {box}')
                ok(page.evaluate("document.documentElement.scrollWidth<=innerWidth"),f'{W}: no horizontal scroll')
                card(o1).locator('[data-observation-undo-now]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o1}')")
                ok(card(o1).count()==0 and page.evaluate(f"!meta.state.health_observations.find(r=>r.id==='{o1}').withdrawn_at"),f'{W}: undo restores the row and removes the card')
                ok(page.evaluate(f"JSON.parse(localStorage.getItem(STORE_KEY)).state.health_observations.find(r=>r.id==='{o1}').withdrawn_at")is None,f'{W}: restore saved on the phone')
                ok(time.monotonic()-t0<5,'undo done inside 5 seconds')

                # 2. left alone the card leaves at about 5 seconds; the row stays withdrawn; history restore still works
                withdraw(o1);t0=time.monotonic()
                page.wait_for_timeout(3500)
                ok(card(o1).count()==1,f'{W}: card still there at 3.5 s')
                page.wait_for_function(f"!document.querySelector('[data-observation-withdrawal=\"{o1}\"]')",timeout=4000)
                gone=time.monotonic()-t0
                ok(4.0<=gone<=7.5,f'{W}: card leaves at about 5 s ({gone:.2f}s)')
                ok(not page.evaluate(f"observationRows().some(r=>r.id==='{o1}')"),f'{W}: row stays withdrawn after timeout')
                page.evaluate("meta.tab='health';render()")
                page.get_by_text('已撤回的觀察（1 筆）', exact=True).click()
                page.locator(f'[data-action=observationRestore][data-id="{o1}"]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o1}')")
                ok(True,f'{W}: history restore still works')

                # 3. two withdrawals: dismiss one card only removes that card; undo the other restores only that row
                withdraw(o1);withdraw(o2)
                ok(card(o1).count()==1 and card(o2).count()==1,f'{W}: one card per withdrawal')
                card(o1).get_by_text('關閉提示').click()
                ok(card(o1).count()==0 and card(o2).count()==1,f'{W}: dismiss affects only its own card')
                ok(not page.evaluate(f"observationRows().some(r=>r.id==='{o1}')"),f'{W}: dismiss does not restore')
                card(o2).locator('[data-observation-undo-now]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o2}')")
                ok(not page.evaluate(f"observationRows().some(r=>r.id==='{o1}')"),f'{W}: undo restores only its own row')
                page.evaluate(f"meta.tab='health';render()")
                page.get_by_text('已撤回的觀察（1 筆）', exact=True).click()
                page.locator(f'[data-action=observationRestore][data-id="{o1}"]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o1}')")

                # 4. switching pet removes the card; switching back does not bring it back
                add_pet('假資料乙')
                pb=page.evaluate("meta.state.pets.find(p=>p.name==='假資料乙').id")
                page.evaluate(f"handleAction('choosePet','{pa}')");page.wait_for_function(f"currentPet().id==='{pa}'")
                withdraw(o1)
                ok(card(o1).count()==1,f'{W}: card shows on pet A')
                page.evaluate(f"handleAction('choosePet','{pb}')");page.wait_for_function(f"currentPet().id==='{pb}'")
                page.wait_for_timeout(200)
                ok(page.locator('#observation-withdrawals').count()==0,f'{W}: card removed after switching to pet B')
                page.evaluate(f"handleAction('choosePet','{pa}')");page.wait_for_function(f"currentPet().id==='{pa}'")
                page.wait_for_timeout(200)
                ok(page.locator('#observation-withdrawals').count()==0 and not page.evaluate(f"observationRows().some(r=>r.id==='{o1}')"),f'{W}: card does not come back; row stays withdrawn')
                page.evaluate("meta.tab='health';render()")
                page.get_by_text('已撤回的觀察（1 筆）', exact=True).click()
                page.locator(f'[data-action=observationRestore][data-id="{o1}"]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o1}')")

                # 5. English copy
                page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
                withdraw(o2)
                et=card(o2).inner_text()
                ok('within 5 seconds' in et and 'Undo' in et and 'Dismiss' in et,f'{W}: English card {et}')
                card(o2).locator('[data-observation-undo-now]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o2}')")
                page.evaluate("localStorage.removeItem('pawdays-locale:'+appearanceScope())")

                # 6. survives a full redraw while valid
                withdraw(o2);page.evaluate("render()");page.wait_for_timeout(100)
                ok(card(o2).count()==1,f'{W}: card survives a redraw')
                card(o2).locator('[data-observation-undo-now]').click()
                page.wait_for_function(f"observationRows().some(r=>r.id==='{o2}')")

                ok(not errors,errors)
                page.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'id140 observation withdraw undo cases passed ({engine}):',passed)
