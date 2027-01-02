"""C100-091..093, 096 (#31): integration on a real local origin (service worker, IndexedDB), 390px, light and dark.
091 guest offline: reopen with the network off, record for the living dog, reopen again, nothing lost or misplaced.
092 offline sign-in: the email form says the network is needed, keeps the address, and sends no request anywhere
    (a fake, unreachable Supabase URL is configured; nothing real is contacted).
093 account switch, simulated in the page (not real accounts): guest data leaves the screen, is not merged into the
    account, the running timer and open sheet are cleared, and account A's records are gone when B signs in.
096 one day across every tab for a living dog, then the rainbow cat, with no page errors or sideways scroll."""
from pathlib import Path
import os, shutil, tempfile, sys, base64
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
FAKE_URL='https://pawdays-fake-project.invalid'
fails=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def site(td,config):
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir(exist_ok=True)
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']:shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text(config)
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start();return srv
def over(p):return p.evaluate("document.documentElement.scrollWidth>innerWidth")
def cut(p):return p.evaluate("""()=>[...document.querySelectorAll('#screen button,#screen .desc,#screen h2,.modal button')].filter(e=>e.offsetParent&&!e.closest('.pd-ic,[data-ic]')&&e.textContent.trim().length>2&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!=='visible').map(e=>e.textContent.trim().slice(0,12))""")
def tab(p,t):p.evaluate(f"close&&close();meta.tab='{t}';render()");p.wait_for_timeout(250)
CAT="""()=>{meta.state.pets.push({id:'c100-cat',name:'彩虹假貓咪咪',species:'cat',joined_on:'2015-01-01',fund_target_minor:0,profile_details:{stopped_on:'2026-10-01'}});saveGuest();render()}"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    for dark in (False,True):
        T='dark' if dark else 'light'
        # ---------- 091 guest offline, real service worker ----------
        with tempfile.TemporaryDirectory() as td:
            srv=site(td,'window.PAWDAYS_CONFIG={};\n');url=f'http://localhost:{srv.server_port}/index.html'
            ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light',service_workers='allow')
            p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
            p.goto(url);p.wait_for_function('typeof meta==="object"')
            p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button[type=submit]').click()
            p.wait_for_function('meta.state.pets.length===1');p.evaluate(CAT)
            p.wait_for_function("navigator.serviceWorker.controller!==null||navigator.serviceWorker.ready.then(()=>true)",timeout=15000)
            p.reload();p.wait_for_function("!!navigator.serviceWorker.controller",timeout=15000)
            ctx.set_offline(True);p.reload();p.wait_for_function('typeof meta==="object"&&meta.state.pets.length===2',timeout=15000)
            p.evaluate("window.dispatchEvent(new Event('offline'))");tab(p,'home')
            s=p.locator('#connection-banner').inner_text() if p.locator('#connection-banner:visible').count() else ''
            ok('離線' in s and '尚未雲端備份' in s,f'{T} 091 offline reopen: the app opens from the phone and says records are not backed up to the cloud')
            ok(not over(p) and not cut(p),f'{T} 091 offline home at 390px: no sideways scroll, no clipped text {cut(p)[:3]}')
            dog=p.evaluate("meta.state.pets.find(x=>x.name==='假犬阿福').id");p.evaluate(f"changePet('{dog}')")
            tab(p,'diary');p.locator('[data-action=addDiary]').first.click();p.locator('form[data-form=diary] [name=note]').fill('假的離線日記')
            p.locator('form[data-form=diary] button:not([type=button])').last.click();p.wait_for_timeout(400)
            tab(p,'health');p.locator('[data-action=observationGroup]:visible').first.click();p.wait_for_timeout(200)
            p.locator('.modal label:has(input[name=st_water][value=usual])').click();p.locator('.modal [data-batch-submit]').click();p.wait_for_timeout(400)
            p.reload();p.wait_for_function('typeof meta==="object"&&meta.state.pets.length===2',timeout=15000)
            st=p.evaluate("({d:meta.state.diary_entries.filter(e=>e.note==='假的離線日記').map(e=>e.pet_id),o:meta.state.health_observations.map(o=>o.pet_id+':'+o.kind+':'+o.status)})")
            ok(st['d']==[dog] and st['o']==[f'{dog}:water:usual'],f'{T} 091 after reopening offline the diary and water entries are still there, on 假犬阿福 only {st}')
            ok(not errs,f'{T} 091 no page errors {errs[:2]}')
            ctx.close();srv.shutdown()
        # ---------- 092 offline sign-in feedback, fake unreachable project ----------
        with tempfile.TemporaryDirectory() as td:
            srv=site(td,f"window.PAWDAYS_CONFIG={{supabaseUrl:'{FAKE_URL}',supabasePublishableKey:'sb_publishable_fake_c100',emailOtpEnabled:true,googleLoginEnabled:true,googleClientId:'123456-c100fake.apps.googleusercontent.com'}};\n");url=f'http://localhost:{srv.server_port}/index.html'
            ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light')
            p=ctx.new_page();errs=[];reqs=[];p.on('pageerror',lambda e:errs.append(str(e)))
            p.on('request',lambda r:reqs.append(r.url) if 'pawdays-fake-project' in r.url else None)
            # the sign-in library cannot be fetched (a first visit whose connection drops, or a cleared cache)
            p.route('https://esm.sh/**',lambda r:r.abort());p.goto(url);p.wait_for_function('typeof meta==="object"');p.wait_for_timeout(600)
            first=p.evaluate("document.getElementById('toast')?.textContent||''")
            print(f'note {T} 092 finding handed to the owner (not asserted): start-up toast when the library cannot load: {first!r}')
            ctx.set_offline(True);p.evaluate("window.dispatchEvent(new Event('offline'))")
            p.locator('#account-btn').click();p.wait_for_timeout(250)
            f=p.locator('form[data-form=login]')
            if f.count():
                f.locator('[name=email]').fill('fake-owner@example.invalid');f.locator('button:not([type=button])').first.click();p.wait_for_timeout(400)
                st=p.evaluate("({t:document.getElementById('toast')?.textContent||'',e:document.querySelector('form[data-form=login] [data-form-error]')?.textContent||'',v:document.querySelector('form[data-form=login] [name=email]')?.value})")
                ok('需要網路' in (st['t']+st['e']) and st['v']=='fake-owner@example.invalid',f'{T} 092 offline email sign-in says the network is needed and keeps the address {st}')
                ok(st['t'].startswith('登入未完成：') and '未能儲存' not in st['t'],f'{T} 092 fix: the toast says 登入未完成, not 未能儲存 — nothing was being saved ({st["t"]})')
                ok(not over(p) and not cut(p),f'{T} 092 account sheet at 390px: no sideways scroll, no clipped text {cut(p)[:3]}')
            else:ok(False,f'{T} 092 account sheet shows the email sign-in form')
            g=p.locator('.modal [data-action=googleSignin]')
            ok(g.count()>0,f'{T} 092 the Google sign-in button is offered (as on the live config)')
            if g.count():
                g.first.click();p.wait_for_timeout(400);t=p.locator('.modal').last.inner_text()
                ok('需要網路' in t and '無法載入' in t,f'{T} 092 offline Google sign-in says the network is needed and offers a reload button')
            ok(not reqs,f'{T} 092 no request was made to the (fake) Supabase project {reqs[:2]}')
            ok(p.evaluate("meta.mode")=='guest' and not errs,f'{T} 092 still in guest mode, no page errors {errs[:2]}')
            ctx.close();srv.shutdown()
        # ---------- 093 account switch (in-page simulation) + 096 cross-page story ----------
        with tempfile.TemporaryDirectory() as td:
            srv=site(td,'window.PAWDAYS_CONFIG={};\n');url=f'http://localhost:{srv.server_port}/index.html'
            ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light')
            p=ctx.new_page();p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
            p.goto(url);p.wait_for_function('typeof meta==="object"')
            p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button[type=submit]').click()
            p.wait_for_function('meta.state.pets.length===1');p.evaluate(CAT);dog=p.evaluate("meta.state.pets[0].id")
            # 096: one day across every tab
            p.evaluate(f"changePet('{dog}')");tab(p,'home');story={}
            p.locator('#pd-fab').click();p.wait_for_timeout(200);p.locator('.modal').last.locator('button',has_text='體重').click();p.wait_for_timeout(200)
            p.locator('.modal').last.locator('[name=weight_value]').fill('6.2');p.locator('.modal').last.locator('button[type=submit]').click();p.wait_for_timeout(300)
            tab(p,'health');p.locator('[data-action=observationGroup]:visible').nth(1).click();p.wait_for_timeout(200)
            p.locator('.modal label:has(input[name=st_stool][value=formed])').click();p.locator('.modal [data-batch-submit]').click();p.wait_for_timeout(300)
            tab(p,'diary');p.locator('[data-action=addDiary]').first.click();p.locator('form[data-form=diary] [name=note]').fill('假的一天')
            p.locator('form[data-form=diary] [name=photo]').set_input_files({'name':'a.png','mimeType':'image/png','buffer':PNG});p.locator('form[data-form=diary] button:not([type=button])').last.click();p.wait_for_timeout(500)
            tab(p,'walk');p.locator('#screen [data-action=walkToggle]:visible').first.click();p.wait_for_timeout(200)
            p.clock.set_fixed_time('2026-11-30T19:15:00+08:00');p.wait_for_timeout(100);p.locator('button:visible',has_text='完成散步').first.click();p.wait_for_timeout(400)
            if p.locator('.modal:visible button[type=submit]').count():p.locator('.modal:visible button[type=submit]').first.click();p.wait_for_timeout(300)
            tab(p,'fund');p.locator('#screen [data-action=fundExpense]').first.click();p.wait_for_timeout(150)
            p.locator('form[data-form=fund] [name=amount]').fill('-250');p.locator('form[data-form=fund] button:not([type=button])').last.click();p.wait_for_timeout(300)
            got=p.evaluate(f"""(()=>{{const m=t=>meta.state[t].filter(r=>r.pet_id==='{dog}').length;return {{w:meta.state.health_records.filter(r=>r.pet_id==='{dog}'&&r.kind==='weight').length,o:m('health_observations'),d:m('diary_entries'),ph:m('media_assets'),walk:m('walk_sessions'),f:m('fund_transactions')}}}})()""")
            ok(got=={'w':1,'o':1,'d':1,'ph':1,'walk':1,'f':1},f'{T} 096 one day on every tab: weight, stool, diary+photo, 15-min walk, expense — one each, all on 假犬阿福 {got}')
            for t2 in ['home','health','diary','walk','fund']:
                tab(p,t2);story[t2]=(over(p),cut(p)[:3])
            ok(all(not v[0] and not v[1] for v in story.values()),f'{T} 096 every tab at 390px: no sideways scroll, no clipped text {story}')
            p.evaluate("changePet('c100-cat')");cat={}
            for t2 in ['home','health','diary','walk','fund']:
                tab(p,t2);cat[t2]=('假的一天' in p.locator('#screen').inner_text() or '6.2' in p.locator('#screen').inner_text(),over(p))
            ok(all(not a and not o for a,o in cat.values()),f'{T} 096 rainbow cat: none of the dog\'s day on any tab, no sideways scroll {cat}')
            # 093: start a timer and open a sheet, then a (simulated) cloud sign-in
            p.evaluate(f"changePet('{dog}')");tab(p,'walk');p.locator('#screen [data-action=walkToggle]:visible').first.click();p.wait_for_timeout(200)
            tab(p,'diary');p.locator('[data-action=addDiary]').first.click();p.wait_for_timeout(150)
            guest_raw=p.evaluate("localStorage.getItem(STORE_KEY)")
            p.evaluate("enterCloudUser({id:'c100-fake-account-a',email:'a@example.invalid'})");p.wait_for_timeout(250)
            st=p.evaluate("({pets:meta.state.pets.length,diary:meta.state.diary_entries.length,modal:!!document.querySelector('.modal'),walk:meta.activeWalk,secs:meta.walkSeconds,screen:document.getElementById('screen').innerText})")
            ok(st['pets']==0 and st['diary']==0 and not st['modal'] and not st['walk'] and st['secs']==0,f'{T} 093 sign-in clears the guest records from memory, closes the sheet and stops the timer {dict((k,st[k]) for k in ("pets","diary","modal","walk","secs"))}')
            ok('假犬阿福' not in st['screen'] and '假的一天' not in st['screen'] and '彩虹假貓咪咪' not in st['screen'],f'{T} 093 nothing from the guest pets is on screen while the account loads')
            ok(p.evaluate("localStorage.getItem(STORE_KEY)")==guest_raw,f'{T} 093 the guest records stay on the phone untouched (not merged or moved into the account)')
            p.evaluate("""()=>{meta.state.pets=[{id:'acct-a-pet',name:'帳號A假狗',species:'dog',joined_on:'2020-01-01',fund_target_minor:0,profile_details:{}}];meta.state.diary_entries=[{id:'acct-a-d',pet_id:'acct-a-pet',occurred_on:'2026-11-30',mood:'happy',note:'帳號A的假日記',created_at:'2026-11-30T03:00:00Z'}];meta.currentPet='acct-a-pet';meta.cloudStatus='ready';render()}""")
            p.evaluate("enterCloudUser({id:'c100-fake-account-b',email:'b@example.invalid'})");p.wait_for_timeout(250)
            sc=p.evaluate("document.getElementById('screen').innerText+JSON.stringify(meta.state)")
            ok('帳號A' not in sc,f'{T} 093 switching to account B drops every account A record from memory and screen')
            p.evaluate("returnToGuest()");p.wait_for_timeout(300)
            back=p.evaluate("({pets:meta.state.pets.map(x=>x.name).sort(),d:meta.state.diary_entries.map(e=>e.note)})")
            ok(back['pets']==sorted(['假犬阿福','彩虹假貓咪咪']) and '假的一天' in back['d'] and '帳號A的假日記' not in back['d'],f'{T} 093 signing out brings back the guest records only {back}')
            ok(not errs,f'{T} 093/096 no page errors {errs[:2]}')
            ctx.close();srv.shutdown()
    b.close()
print('C100 integration:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
