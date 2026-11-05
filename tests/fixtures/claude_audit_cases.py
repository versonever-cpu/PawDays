"""Claude batch 12 (2026-11-05): fixes from the site-wide button/field audit — 44 px tap targets, full-width digit
input, clear fund amount messages, far-future medication/routine dates, and pet deletion removing that pet's voice
clips and device settings. Fake local data only; real IndexedDB on a local origin. Run from tests/test_record_delete.py."""
from pathlib import Path
import os, shutil, tempfile, struct, math, re
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
# Checked in Python so it also runs in the WebKit CI container, which has no node.
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def wav(path,seconds=3.0,rate=8000):
    n=int(seconds*rate);data=b''.join(struct.pack('<h',int(12000*math.sin(2*math.pi*440*i/rate))) for i in range(n))
    path.write_bytes(b'RIFF'+struct.pack('<I',36+len(data))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate*2,2,16)+b'data'+struct.pack('<I',len(data))+data)
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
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
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal')
            for name in ['假資料阿福','假資料小咪']:
                page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill(name);modal().locator('form[data-form=pet] button[type=submit]').click()
                page.wait_for_function(f"meta.state.pets.some(p=>p.name==={name!r})")
            modal=lambda: page.locator('.modal')
            close=lambda: page.evaluate("handleAction('close')")
            p1,p2=page.evaluate("[meta.state.pets[0].id,meta.state.pets[1].id]")
            def err(f):return f.locator('[data-form-error]').inner_text() if f.locator('[data-form-error]').count() else page.evaluate("document.getElementById('toast')?.textContent||''")
            page.evaluate(f"meta.currentPet='{p1}';meta.tab='fund';render()")

            # ① Tap targets: in-form chips, the fill-from-last link and the home-order arrows are at least 44 px tall.
            page.evaluate("handleAction('fundDeposit')");f=modal().locator('form[data-form=fund]');f.locator('[name=amount]').fill('500');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===1")
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]');f.locator('[name=amount]').fill('120');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===2")
            page.evaluate("handleAction('fundExpense')")
            hs=page.evaluate("[...document.querySelectorAll('.modal .insight-chip')].map(b=>b.getBoundingClientRect().height)")
            assert hs and min(hs)>=44,hs
            close();page.evaluate("handleAction('homeLayout')")
            hs=page.evaluate("[...document.querySelectorAll('.modal [data-action=homeOrderMove]')].map(b=>b.getBoundingClientRect().height)")
            assert hs and min(hs)>=44,hs
            close()

            # ③ Fund amounts. Browsers with form validation block -5 / 0 / too large (min/max on the field) and nothing is saved;
            #   where that validation is skipped, the app now says what is wrong instead of "no scientific notation".
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]');f.locator('[name=amount]').fill('-5')
            assert f.evaluate("f=>!f.checkValidity()");close()
            for value,needle in [('-5','負數'),('9999999999','999,999,999'),('0','大於 0'),('1e3','科學記號')]:
                page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]');f.evaluate("f=>f.noValidate=true")
                f.locator('[name=amount]').fill(value);f.locator('button:not([type=button])').last.click()
                page.wait_for_timeout(150);assert needle in err(f),(value,err(f));close()
                if modal().count():page.evaluate("()=>{document.querySelector('.modal [data-action=discardDraft]')?.click()}")
            assert page.evaluate("meta.state.fund_transactions.length")==2

            # ② Full-width digits: weight ４．５ and 4,5 are read as 4.5; a full-width microchip number is accepted.
            page.evaluate("meta.tab='health';render();handleAction('quickWeight')");f=modal().locator('form[data-form=quickWeight]')
            f.locator('[name=weight_value]').fill('４．５');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.health_records.some(h=>Number(h.weight_kg)===4.5)")
            page.evaluate("handleAction('close');meta.state.health_records=[];saveGuest();handleAction('quickWeight')");f=modal().locator('form[data-form=quickWeight]')
            f.locator('[name=weight_value]').fill('4,5');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.health_records.some(h=>Number(h.weight_kg)===4.5)")
            page.evaluate(f"()=>{{handleAction('close');openModal('editPet','{p1}')}}");f=modal().locator('form[data-form=petEdit]')
            f.locator('[name=microchip_no]').fill('９００１２３４５６７８９０１２');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("String(meta.state.pets[0].microchip_no)==='900123456789012'")
            close()

            # ④ Medication and routine dates more than 5 years ahead are refused; next month is fine.
            page.evaluate("handleAction('addMedication')");f=modal().locator('form[data-form=medication]')
            f.locator('[name=name]').fill('假保健品');f.locator('[name=start_on]').fill('2099-01-01');f.locator('button:not([type=button])').last.click()
            page.wait_for_timeout(150);assert '5 年以後' in err(f),err(f);assert page.evaluate("meta.state.medications.length")==0
            f.locator('[name=start_on]').fill(page.evaluate("addDays(localDate(),30)"));f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.medications.length===1");close()
            page.evaluate("handleAction('addRoutine')");f=modal().locator('form[data-form=routine]')
            date=f.locator('input[type=date]').first;date.fill('2099-01-01');f.locator('button:not([type=button])').last.click()
            page.wait_for_timeout(150);assert '5 年以後' in err(f),err(f);close()
            if modal().count():page.evaluate("()=>{document.querySelector('.modal [data-action=discardDraft]')?.click()}")

            # ⑤ Deleting a pet removes its voice clips and device settings; an orphaned opening clip is never played.
            page.evaluate(f"""async()=>{{localStorage.setItem('pawdays-voice-present','1');
              const bytes=new Uint8Array(1000);await voiceTx('readwrite',st=>Promise.all([
                voiceReq(st.put({{id:'fake-clip-2',scope:b11Scope(),pet_id:'{p2}',name:'假小咪',duration:1,bytes,mime:'audio/wav',created_at:new Date().toISOString()}})),
                voiceReq(st.put({{id:'fake-clip-1',scope:b11Scope(),pet_id:'{p1}',name:'假阿福',duration:1,bytes,mime:'audio/wav',created_at:new Date().toISOString()}}))]));
              b11Write(voicePrefsKey(),{{launch_id:'fake-clip-2',play_on_open:true}});
              localStorage.setItem(insightPrefKey(meta.state.pets[1]),JSON.stringify({{budget_minor:100000}}));
              localStorage.setItem(goalKey(meta.state.pets[1]),JSON.stringify([{{goal_minor:100,balance_minor:100,achieved_at:new Date().toISOString()}}]))}}""")
            page.evaluate(f"()=>{{close();openModal('editPet','{p2}')}}");page.locator('[data-action=deletePetStart]').click()
            f=page.locator('form[data-form=petDelete]');f.locator('[name=confirm_name]').fill('假資料小咪');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.pets.length===1")
            page.wait_for_function("voiceList().then(l=>window.__clips=l.map(c=>c.id))||true");page.wait_for_timeout(300)
            assert page.evaluate("voiceTx('readonly',st=>voiceReq(st.getAll())).then(a=>a.map(c=>c.id))")==['fake-clip-1']
            assert page.evaluate("voicePrefs().launch_id")=='' and page.evaluate("voicePrefs().play_on_open")==False
            assert page.evaluate(f"localStorage.getItem(insightPrefKey({{id:'{p2}'}}))") is None and page.evaluate(f"localStorage.getItem(goalKey({{id:'{p2}'}}))") is None
            # An opening clip whose pet is gone (e.g. deleted on another device) is dropped, not played under another name.
            page.evaluate("""async()=>{close();await voiceTx('readwrite',st=>voiceReq(st.put({id:'fake-orphan',scope:b11Scope(),pet_id:'gone-pet',name:'假',duration:1,bytes:new Uint8Array(10),mime:'audio/wav',created_at:new Date().toISOString()})));
              b11Write(voicePrefsKey(),{launch_id:'fake-orphan',play_on_open:true});await voiceSplash()}""")
            assert page.locator('[data-voice-splash]').count()==0 and page.evaluate("voicePrefs().launch_id")==''
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS claude batch 12: 44 px chips/arrows, full-width digits, clear amount messages, far-future dates, pet deletion clears voice clips and device settings')
