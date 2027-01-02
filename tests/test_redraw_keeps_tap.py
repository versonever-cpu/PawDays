"""The automatic redraws (new day, once-a-minute refresh) must not swallow a tap that is already under way.
Fake data, guest mode. Set PAWDAYS_BROWSER=webkit to run in WebKit."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0;bad=[]
def ok(c,msg):
    global passed
    if c: passed+=1
    else: bad.append(msg);print('FAIL',msg)
engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=td));Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        b=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        for w in (390,320):
            ctx=b.new_context(viewport={'width':w,'height':844},timezone_id='Asia/Taipei');page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            page.clock.install(time='2026-12-23T09:00:10+08:00');page.goto(f'http://127.0.0.1:{srv.server_port}/index.html');page.wait_for_selector('#screen')
            page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill('假狗');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===1")
            page.clock.pause_at('2026-12-23T09:10:00+08:00');page.clock.run_for(31000)
            page.evaluate("window.__n=0;window.__c=0;{const r=render;render=function(...a){__n++;return r.apply(this,a)}};document.addEventListener('click',e=>{if(e.target.closest('#screen [data-probe]'))__c++},true)")
            n=lambda:page.evaluate('__n');day=24
            def press():
                # any real button of the page: it is replaced when the page is redrawn
                box=page.evaluate("()=>{__c=0;const q=[...document.querySelectorAll('#screen button')].find(x=>{const r=x.getBoundingClientRect();return r.width>40&&r.top>60&&r.bottom<700&&document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest('button')===x});q.dataset.probe='1';q.addEventListener('click',e=>{e.stopPropagation();e.preventDefault()});const r=q.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}")
                page.mouse.move(*box);page.mouse.down()
            def new_day():
                global day
                page.clock.set_system_time(f'2026-12-{day}T09:00:00+08:00');day+=1;page.clock.run_for(700)
            def to_refresh():
                # stop just before the next 30-second check, with something for it to redraw
                page.evaluate("dailyReminderView=''");a=n();left=320
                while left and n()==a: page.clock.run_for(100);left-=1
                page.clock.run_for(29500);page.evaluate("dailyReminderView=''")
            for name,before,due in (('new day',lambda:None,new_day),('minute refresh',to_refresh,lambda:page.clock.run_for(1000))):
                L=f'{engine} {w} {name}'
                # control: with no finger down the redraw happens at once
                before();a=n();due();ok(n()>a,f'{L}: redraws by itself');page.clock.run_for(61000)
                # a short tap across the redraw still arrives
                before();press();a=n();due();page.mouse.up();ok(page.evaluate('__c')==1,f'{L}: the tap arrives')
                # and the redraw follows once the tap is over
                page.clock.run_for(61000);ok(n()>a,f'{L}: redraws after the tap')
                ok(page.evaluate('renderedLocalDay===localDate()'),f'{L}: shows the right day')
            # a finger that never lifts (lost event) must not stop the page for good
            press();a=n();page.clock.set_system_time(f'2026-12-{day}T09:00:00+08:00');day+=1;page.clock.run_for(12000);ok(n()>a,f'{engine} {w}: a lost pointerup cannot block the new day');page.mouse.up()
            ok(not errs,f'{engine} {w}: page errors {errs[:2]}');ctx.close()
            # the real Documents button on the health page: one press at fixed coordinates, no retry, no forced click.
            # Chromium presses with a real touch sequence; WebKit has no split touch in Playwright, so it uses the mouse.
            touch=engine!='webkit';ctx=b.new_context(viewport={'width':w,'height':844},timezone_id='Asia/Taipei',has_touch=touch,is_mobile=touch);page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            page.clock.install(time='2026-12-23T09:00:10+08:00');page.goto(f'http://127.0.0.1:{srv.server_port}/index.html');page.wait_for_selector('#screen')
            page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill('假狗');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===1")
            page.clock.pause_at('2026-12-23T09:10:00+08:00');page.evaluate("meta.tab='health';render()");page.clock.run_for(1000)
            page.evaluate("""()=>{window.__n=0;window.__open=0;window.__clicks=[];const r=render;render=function(...a){__n++;return r.apply(this,a)};
             new MutationObserver(m=>{for(const x of m)for(const e of x.addedNodes)if(e.nodeType===1&&(e.matches('.modal')||e.querySelector('.modal')))__open++}).observe(document.body,{childList:true,subtree:true});
             document.addEventListener('click',e=>__clicks.push([e.isTrusted,e.target.closest('[data-action]')?.dataset.action||'']),true)}""")
            cdp=ctx.new_cdp_session(page) if touch else None
            def finger(kind,at):
                if cdp: cdp.send('Input.dispatchTouchEvent',{'type':{'down':'touchStart','up':'touchEnd','cancel':'touchCancel'}[kind],'touchPoints':[{'x':at[0],'y':at[1]}] if kind=='down' else []})
                elif kind=='down': page.mouse.move(*at);page.mouse.down()
                else: page.mouse.up()
            def target():
                page.evaluate("()=>{__open=0;__clicks=[];document.querySelector('#screen [data-action=petDocuments]').scrollIntoView({block:'center'})}");page.clock.run_for(600)
                return page.evaluate("()=>{const q=document.querySelector('#screen [data-action=petDocuments]').getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]}")
            def tomorrow(ms):
                global day
                page.clock.set_system_time(f'2026-12-{day}T09:00:00+08:00');day+=1;page.clock.run_for(ms)
            def done(L):
                page.wait_for_function("document.querySelector('.modal')");page.clock.run_for(300)
                ok(page.evaluate('__open')==1,f'{L}: Documents opens once');ok(page.evaluate('__clicks')==[[True,'petDocuments']],f"{L}: one trusted click {page.evaluate('__clicks')}")
                page.evaluate('close()');page.clock.run_for(1000);ok(page.evaluate('renderedLocalDay===localDate()'),f'{L}: the new day is shown afterwards')
            day=24;L=f'{engine} {w} Documents'
            at=target();finger('down',at);finger('up',at);done(f'{L}, no redraw')
            at=target();finger('down',at);a=n();tomorrow(700);ok(n()==a,f'{L}: no redraw under the finger');finger('up',at)
            if page.evaluate('__clicks.length'): done(f'{L}, new day while pressed')
            else: ok(False,f'{L}, new day while pressed: the tap is lost');page.clock.run_for(1000)
            # held longer than the guard: the page may redraw, nothing else may open, and the next tap works
            at=target();finger('down',at);a=n();tomorrow(6500);ok(n()>a,f'{L}, held 6.5 s: the page redraws');finger('up',at);page.clock.run_for(1000)
            ok(all(x in ('','petDocuments') for _,x in page.evaluate('__clicks')) and page.evaluate('__open')<=1,f'{L}, held 6.5 s: no wrong action');page.evaluate("document.querySelector('.modal')&&close()");page.clock.run_for(1000)
            at=target();finger('down',at);finger('up',at);done(f'{L}, next tap after a long hold')
            if touch:
                at=target();finger('down',at);a=n();tomorrow(700);finger('cancel',at);page.clock.run_for(1000)
                ok(page.evaluate('__open')==0 and page.evaluate('__clicks')==[],f'{L}, cancelled touch: nothing opens');ok(n()>a,f'{L}, cancelled touch: the page redraws')
                at=target();finger('down',at);finger('up',at);done(f'{L}, next tap after a cancelled touch')
            ok(not errs,f'{L}: page errors {errs[:2]}');ctx.close()
        b.close()
    srv.shutdown()
print(f'{engine}: {passed} passed, {len(bad)} failed')
raise SystemExit(1 if bad else 0)
