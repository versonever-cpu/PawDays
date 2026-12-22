"""id165 version B on the real screens, zh/en at 390 and 320 px: "not measured" is never 0, a measured 0 stays 0,
a blank amount is stopped, old blank records still open, and the food amount keeps its unit.
Fake local data only; Chromium, or WebKit with PAWDAYS_BROWSER=webkit. Cloud saving is not covered here."""
from pathlib import Path
import os, shutil, tempfile
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];ENGINE=os.environ.get('PAWDAYS_BROWSER') or 'chromium';SHOTS=os.environ.get('PAWDAYS_SHOTS')
MARK='喝水量：沒量測'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
n=0
def ok(c,msg):
    global n
    assert c,f'FAIL {ENGINE} {msg}'
    n+=1
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.webkit.launch() if ENGINE=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for lang in ('zh-TW','en'):
                for width in (390,320):
                    W=f'{lang} {width}';p=b.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
                    errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
                    p.locator('[data-action=addPet]').first.click();p.locator('[name=name]').fill('Fake')
                    p.locator('form[data-form=pet] button[type=submit]').click();p.wait_for_function('meta.state.pets.length===1')
                    p.evaluate("l=>localStorage.setItem('pawdays-locale:'+appearanceScope(),l)",lang);p.reload();p.wait_for_function('meta.state.pets.length===1')
                    rows=lambda:p.evaluate("meta.state.health_observations.filter(r=>r.kind==='water')")
                    form=p.locator('form[data-form=observation]');amount=form.locator('[name=amount]');nm=form.locator('[name=water_not_measured]')
                    status=lambda v:form.locator(f'[name=status][value={v}]').evaluate("e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
                    save=lambda:form.locator('button[type=submit]').first.click()
                    def opened(kind='water'):
                        p.evaluate("k=>handleAction('observation',k)",kind);form.wait_for()
                    def fits(what):
                        ok(p.evaluate("()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth}"),f'{W}: {what} fits the width')
                    # blank amount is stopped and nothing is written
                    opened();status('usual');label=nm.locator('xpath=..');label.scroll_into_view_if_needed()
                    ok(label.is_visible(),f'{W}: not-measured tick is visible');ok(label.bounding_box()['height']>=43.5,f'{W}: tick is 44px to tap');fits('water form')
                    text=form.inner_text();ok('必填，可填 0' in text if lang=='zh-TW' else 'required; 0 is OK' in text and 'Not measured (this is not 0)' in text,f'{W}: labels: {text}')
                    ok('可略過' not in amount.evaluate("e=>e.labels[0].textContent") and 'optional' not in amount.evaluate("e=>e.labels[0].textContent"),f'{W}: a required amount is not called optional')
                    if SHOTS: p.screenshot(path=str(Path(SHOTS)/f'id165-{ENGINE}-{lang}-{width}.png'))
                    save();p.wait_for_timeout(300);ok(not rows() and form.count()==1,f'{W}: blank amount is stopped')
                    ok(lang!='en' or 'Enter the measured amount' in p.locator('body').inner_text(),f'{W}: the reason is in English')
                    # not measured
                    nm.check();ok(amount.is_disabled(),f'{W}: amount is off when not measured');save();form.wait_for(state='detached')
                    r=rows()[0];ok(r['amount'] is None and r['unit'] is None and r['note']==MARK,f'{W}: saved as not measured {r}')
                    ok('沒量測' in p.evaluate("observationDetail(meta.state.health_observations.find(r=>r.kind==='water'))"),f'{W}: shown as not measured')
                    # edit it into a measured 0
                    p.evaluate("id=>handleAction('editObservation',id)",r['id']);form.wait_for();ok(nm.is_checked(),f'{W}: edit keeps the tick')
                    nm.uncheck();amount.fill('0');save();form.wait_for(state='detached')
                    r=rows()[0];ok(r['amount']==0 and r['unit']=='mL' and MARK not in r['note'],f'{W}: measured 0 stays 0 {r}')
                    # did not drink is a measured 0
                    opened();status('none');ok(nm.is_disabled(),f'{W}: tick is off for "none"');save();form.wait_for(state='detached')
                    ok(sorted((x['status'],x['amount']) for x in rows())==[('none',0),('usual',0)],f'{W}: none is 0 mL')
                    # one sheet for all food and water: the required part opens by itself
                    p.evaluate("handleAction('observationGroup','diet')");bf=p.locator('form[data-form=observationBatch]');bf.wait_for()
                    bf.locator('[data-batch-row=water] label:has([value=less])').click();tick=bf.locator('[name=notmeasured_water]')
                    ok(tick.is_visible(),f'{W}: batch sheet shows the not-measured tick');ok(tick.evaluate("e=>e.closest('label').getBoundingClientRect().height")>=43.5,f'{W}: batch tick is 44px to tap');fits('batch sheet')
                    p.locator('[data-batch-submit]').click();p.wait_for_timeout(300);ok(len(rows())==2,f'{W}: batch blank amount is stopped')
                    ok(lang!='en' or 'Enter the measured amount' in p.locator('body').inner_text(),f'{W}: batch reason is in English')
                    tick.check();ok(bf.locator('[name=amt_water]').is_disabled(),f'{W}: batch amount is off when not measured')
                    if SHOTS: p.screenshot(path=str(Path(SHOTS)/f'id165-batch-{ENGINE}-{lang}-{width}.png'))
                    p.locator('[data-batch-submit]').click();bf.wait_for(state='detached')
                    ok(len(rows())==3 and any(x['status']=='less' and x['amount'] is None and x['note']==MARK for x in rows()),f'{W}: batch saves not measured')
                    # an old blank record opens and is not rewritten; reload keeps everything
                    p.evaluate("()=>{const r={...meta.state.health_observations.find(r=>r.kind==='water'&&r.status==='usual'),id:'old-1',amount:null,unit:null,note:''};meta.state.health_observations.push(r);saveGuest()}")
                    before=p.evaluate('JSON.stringify(meta.state.health_observations)');p.reload();p.wait_for_function('meta.state.health_observations.length===4')
                    ok(p.evaluate('JSON.stringify(meta.state.health_observations)')==before,f'{W}: reload keeps old and new records')
                    # food amount keeps its unit
                    opened('appetite');lab=p.locator('label[for="'+amount.get_attribute('id')+'"]').inner_text() if amount.get_attribute('id') else form.inner_text()
                    ok(' g' in lab or '(g)' in lab,f'{W}: food amount shows grams: {lab}');ok(not errors,f'{W}: page errors {errors}');p.close()
            b.close()
    finally: srv.shutdown()
print(f'PASS id165 water ui ({ENGINE}): {n} checks, zh/en at 390 and 320 px')
