"""Typing into a number field that already holds a value replaces it and keeps the first digit (WebKit used to drop it: 4000 became 000).
Real key presses, 390 and 320 px, fake local data. PAWDAYS_BROWSER=chromium|webkit."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1]);ENGINE=os.environ.get('PAWDAYS_BROWSER') or 'chromium';bad=0
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def check(ok,msg):
    global bad
    bad+=not ok;print(('PASS ' if ok else 'FAIL ')+f'{ENGINE} {msg}',flush=True)
def run(b,url,width):
    errors=[];p=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei').new_page();p.set_default_timeout(12000)
    p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url)
    p.evaluate("()=>openModal('addPet')");p.locator('form[data-form=pet] [name=name]').fill('Fake');p.locator('form[data-form=pet] button[type=submit]').click();p.wait_for_function('meta.state.pets.length===1')
    # combined savings goal: starts at 0, typed with real keys, then saved
    p.locator('.tabbar [data-tab=fund]').first.click();p.locator('[data-action=fundSavingsMode][data-id=combined]').click()
    goal=p.locator('form[data-form=fundPoolGoal] [name=goal]')
    def open_goal(): p.locator('#screen [data-action=fundGoal]').click();goal.wait_for()
    # each case sets its own starting value, so it does not depend on what the form shows for a goal nobody set
    def type_goal(start,name):
        if start=='2500':p.evaluate("()=>{const f=fundSavingsPrefs();f.goals.TWD=250000;saveFundSavings(f)}")
        open_goal()
        if start!='2500':goal.evaluate('(e,v)=>{e.value=v}',start)
        check(goal.input_value()==start,f'{width} {name}: starts as {goal.input_value()!r}')
        goal.click()
        if start=='2500':goal.evaluate('e=>e.select()')
        seen=[]
        for k in '4000':p.keyboard.type(k);seen.append(goal.input_value())
        check(seen==['4','40','400','4000'],f'{width} {name}, type 4000 key by key: {seen}')
        p.locator('form[data-form=fundPoolGoal] button[type=submit]').click();goal.wait_for(state='detached')
        p.reload();p.wait_for_function('meta.state.pets.length===1');saved=p.evaluate('fundSavingsPrefs().goals.TWD')
        check(saved==400000,f'{width} {name}: saved after a reload: {saved}');p.locator('.tabbar [data-tab=fund]').first.click()
    type_goal('','blank start');type_goal('0','0 start');type_goal('2500','saved 2500, selected')
    open_goal();goal.click();p.keyboard.type('75',delay=30);check(goal.input_value()=='75',f'{width} goal 4000, type 75: {goal.input_value()}')
    goal.click();p.keyboard.press('End');p.keyboard.type('0');check(goal.input_value() in ('750','0'),f'{width} typing goes on after the first key: {goal.input_value()}')
    p.evaluate('close()');open_goal();goal.click();p.keyboard.press('Backspace');check(goal.input_value()=='',f'{width} Backspace clears: {goal.input_value()!r}');p.evaluate('close()')
    # weight edit with a decimal
    p.evaluate("()=>{meta.state.health_records.push({id:'w1',pet_id:currentPet().id,kind:'weight',weight_kg:5.2,occurred_on:localDate(),note:'',clinic_name:'',created_at:new Date().toISOString()});saveGuest();handleAction('editHealth','w1')}")
    w=p.locator('.modal form [name=weight_kg]');w.wait_for();old=w.input_value();w.click();p.keyboard.type('4.85',delay=30);check(old=='5.2' and w.input_value()=='4.85',f'{width} weight {old}, type 4.85: {w.input_value()}')
    check(not errors,f'{width} no page errors {errors}')
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ('style.css','app.js','backup.js','sw.js','offline-queue.js','manifest.webmanifest'): shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.webkit.launch() if ENGINE=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for width in (390,320): run(b,f'http://127.0.0.1:{srv.server_port}/index.html',width)
            b.close()
    finally: srv.shutdown()
print('number first digit:','FAIL' if bad else 'PASS');sys.exit(bool(bad))
