"""Claude supplements: five common picks in 飼糧補給 and in Supplies, and the human-age line wrapping. Fake data only."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
SEED=r"""()=>{const s=meta.state;
 s.pets=[{id:'11111111-1111-4111-8111-111111111111',name:'假資料小白',species:'cat',birthday:'2016-09-11',joined_on:'2017-10-27',created_at:'2024-01-01T00:00:00Z',profile_details:{}},
  {id:'22222222-2222-4222-8222-222222222222',name:'假資料阿黃',species:'dog',birthday:'2019-01-01',created_at:'2024-01-02T00:00:00Z',profile_details:{}}];
 saveGuest();meta.currentPet=s.pets[0].id;meta.tab='home';render();return s.pets.map(p=>p.id)}"""
GRID=r"""(sel)=>{const g=document.querySelector(sel),k=[...g.children],r=g.getBoundingClientRect(),rows={};k.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(x)});
 return {rows:Object.values(rows).map(v=>v.length),gaps:Object.values(rows).map(v=>Math.round(r.right-Math.max(...v.map(x=>x.getBoundingClientRect().right)))),small:k.filter(x=>x.getBoundingClientRect().height<43.5).length,hscroll:document.documentElement.scrollWidth>innerWidth}}"""
# every line but the last must reach close to the right edge (no big empty strip), measured on the rendered line boxes
LINES=r"""()=>{const e=document.querySelector('#screen [data-human-age]'),r=e.getBoundingClientRect(),fs=parseFloat(getComputedStyle(e).fontSize),range=document.createRange();range.selectNodeContents(e);
 const lines={};for(const b of range.getClientRects()){const t=Math.round(b.top/4);lines[t]=Math.max(lines[t]||0,b.right)}const rights=Object.keys(lines).sort((a,b)=>a-b).map(k=>lines[k]);
 return {n:rights.length,gaps:rights.slice(0,-1).map(x=>Math.round(r.right-x)),fs,wrap:getComputedStyle(e).textWrap||getComputedStyle(e).textWrapMode||'',wb:getComputedStyle(e).wordBreak,text:e.textContent}}"""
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
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
            page.goto(url);ev=page.evaluate;page.wait_for_function("typeof meta!=='undefined'")
            A,B=ev(SEED);modal=lambda:page.locator('.modal')
            def go(pid,tab):ev("([pid,tab])=>{try{close()}catch{};meta.currentPet=pid;meta.tab=tab;render()}",[pid,tab]);page.wait_for_timeout(80)
            # 1. human-age line: normal wrapping that breaks at punctuation; at large text sizes no line leaves a big empty strip
            go(A,'home');L=ev(LINES);assert L['wb']=='keep-all' and L['wrap'] in ('wrap',''),L
            for w in (390,320):
                for size in (12,17,20):
                    page.set_viewport_size({'width':w,'height':844});ev(f"document.querySelector('#screen [data-human-age]').style.fontSize='{size}px'");L=ev(LINES)
                    assert all(g<size*6.5 for g in L['gaps']),(w,size,L)
                    # never split inside a word: 常見 / 算法 / 參考 stay together
                    cut=ev(r"""()=>{const e=document.querySelector('#screen [data-human-age]'),t=e.firstChild,txt=t.textContent,r=document.createRange(),top=i=>{r.setStart(t,i);r.setEnd(t,i+1);return Math.round(r.getBoundingClientRect().top)};
                      return ['常見','算法','參考','人類','趣味','換算'].filter(w=>{const i=txt.indexOf(w);return i>=0&&top(i)!==top(i+1)})}""")
                    assert not cut,(w,size,cut)
                    assert ev("document.documentElement.scrollWidth<=innerWidth")
            page.set_viewport_size({'width':390,'height':844})
            # 2. 飼糧補給: a 🌿 保健品 row with five picks, placed before 其他食物
            go(A,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp]')
            keys=ev("[...document.querySelectorAll('.modal [data-batch-row]')].map(x=>x.dataset.batchRow)");assert keys.index('supp')==keys.index('other')-1,keys
            row=modal().locator('[data-batch-row=supp]');assert '保健品' in row.locator('legend').inner_text()
            assert [x.strip() for x in row.locator('[data-action=suppPick]').all_inner_texts()]==['益生菌','魚油','關節保健','綜合維他命','離胺酸']
            assert '益生菌' in row.locator('input[name=food_supp]').get_attribute('placeholder')
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844});g=ev(GRID,'.modal .batch-supp');assert g['rows']==[3,2] and max(g['gaps'])<4 and not g['small'] and not g['hscroll'],(w,g)
            page.set_viewport_size({'width':390,'height':844})
            # picks fill and toggle
            row.locator('[data-action=suppPick][data-id="1"]').click();assert row.locator('input[name=food_supp]').input_value()=='魚油' and row.locator('[data-id="1"]').get_attribute('aria-pressed')=='true'
            row.locator('[data-action=suppPick][data-id="1"]').click();assert row.locator('input[name=food_supp]').input_value()=='' and row.locator('[aria-pressed=true]').count()==0
            row.locator('[data-action=suppPick][data-id="0"]').click();row.locator('label:has(input[name=st_supp][value=finished])').click()
            assert '保健品' in modal().locator('[data-batch-submit]').inner_text()
            n0=ev("JSON.stringify(meta.state).split('\"food_type\":\"益生菌\"').length")
            modal().locator('[data-batch-submit]').click();page.wait_for_function(f"JSON.stringify(meta.state).split('\"food_type\":\"益生菌\"').length>{n0}")
            rec=ev("Object.values(meta.state).flat().find(x=>x&&x.food_type==='益生菌')");assert rec['kind']=='appetite' and rec['status']=='finished' and rec['pet_id']==A,rec
            # a status without a name is saved as 保健品
            ev("close()");ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp]');row=modal().locator('[data-batch-row=supp]')
            row.locator('label:has(input[name=st_supp][value=finished])').click();modal().locator('[data-batch-submit]').click()
            page.wait_for_function("Object.values(meta.state).flat().some(x=>x&&x.food_type==='保健品')")
            # the other pet's sheet starts empty and has no record of A
            go(B,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp]');assert modal().locator('input[name=food_supp]').input_value()==''
            assert not ev(f"Object.values(meta.state).flat().some(x=>x&&x.food_type==='益生菌'&&x.pet_id==='{B}')")
            # repainting does not add a second set of picks
            ev("b13Paint(document)");assert modal().locator('.batch-supp').count()==1;ev("close()")
            # 3. Supplies: the five picks as presets, filed under 保健品
            go(A,'health');ev("handleAction('supplyAdd')");page.wait_for_selector('.modal form[data-form=supply]');f=modal().locator('form[data-form=supply]')
            names=[x.strip() for x in f.locator('[data-sup-preset]').all_inner_texts()]
            for nm in ['益生菌','魚油','關節保健','綜合維他命','離胺酸']:assert nm in names,names
            assert len(names)%2==0
            f.locator('[data-sup-preset]',has_text='離胺酸').click();assert f.locator('[name=name]').input_value()=='離胺酸' and f.locator('[name=kind]').input_value()=='supp';ev("close()")
            # 4. English
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");go(A,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp]')
            assert 'Fish oil' in modal().locator('.batch-supp').inner_text() and 'probiotics' in modal().locator('input[name=food_supp]').get_attribute('placeholder');ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS supplements: human-age line wraps without a big gap (390/320px, 12/17/20px text), 🌿 保健品 row in 飼糧補給 with five picks (3+2 full rows, 44px), pick toggle, saved as appetite record with the supplement name, default name, other pet isolated, no duplicate picks, five supply presets under 保健品, English')
            print('NOT TESTED: real iPhone Safari text wrapping (WebKit runs in CI), cloud accounts')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
