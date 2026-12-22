"""Claude supplements: species quick picks (cat / dog / other) and a by-purpose list in 飼糧補給 and in Supplies, and the human-age line wrapping. Fake data only."""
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
  {id:'22222222-2222-4222-8222-222222222222',name:'假資料阿黃',species:'dog',birthday:'2019-01-01',created_at:'2024-01-02T00:00:00Z',profile_details:{}},
  {id:'33333333-3333-4333-8333-333333333333',name:'假資料兔兔',species:'rabbit',birthday:'2022-01-01',created_at:'2024-01-03T00:00:00Z',profile_details:{}}];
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
            A,B,C=ev(SEED);modal=lambda:page.locator('.modal')
            def go(pid,tab):ev("([pid,tab])=>{try{close()}catch{};meta.currentPet=pid;meta.tab=tab;render()}",[pid,tab]);page.wait_for_timeout(80)
            # 1. human-age line: two intentional lines (value, then the note); every phrase stays on one line, nothing is split
            HA=r"""()=>{const e=document.querySelector('#screen [data-human-age]'),m=e.querySelector('.ha-main'),n=e.querySelector('.ha-note'),one=x=>{const lh=parseFloat(getComputedStyle(x).lineHeight)||parseFloat(getComputedStyle(x).fontSize)*1.6;return x.getBoundingClientRect().height<lh*1.5};
             return {parts:[...m.querySelectorAll(':scope>span')].map(x=>x.textContent),note:n.textContent,whole:[...m.querySelectorAll(':scope>span'),n].every(one),below:n.getBoundingClientRect().top>=m.getBoundingClientRect().bottom-1,inside:[...m.querySelectorAll(':scope>span'),n].every(x=>x.getBoundingClientRect().right<=e.getBoundingClientRect().right+1),text:e.textContent}}"""
            go(A,'home');H=ev(HA);assert H['parts']==['🎈 趣味換算：','約等於人類 57 歲'] and H['note']=='常見算法，僅供參考',H
            for w in (390,320):
                for size in (12,17,20):
                    page.set_viewport_size({'width':w,'height':844});ev(f"document.querySelector('#screen [data-human-age]').style.fontSize='{size}px'");H=ev(HA)
                    assert H['whole'] and H['below'] and H['inside'],(w,size,H)
                    assert ev("document.documentElement.scrollWidth<=innerWidth")
            page.set_viewport_size({'width':390,'height':844})
            CAT=['化毛膏','貓草／貓薄荷','離胺酸','益生菌','蔓越莓','魚油'];DOG=['潔牙骨','關節保健','魚油','益生菌','葉黃素','綜合維他命'];OTHER=['益生菌','魚油','關節保健','綜合維他命','葉黃素','消化酵素']
            CATS=['口腔','腸胃','關節','皮膚／毛髮','眼睛','免疫','心血管']
            quick=lambda:[x.strip() for x in modal().locator('.supp-quick [data-action=suppPick]').all_inner_texts()]
            heads=lambda:[x.strip() for x in modal().locator('.supp-cat h4').all_text_contents()]
            # 2. 飼糧補給: a 🌿 保健品 row placed before 其他食物; quick picks follow the pet's species
            go(A,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]')
            keys=ev("[...document.querySelectorAll('.modal [data-batch-row]')].map(x=>x.dataset.batchRow)");assert keys.index('supp')==keys.index('other')-1,keys
            row=modal().locator('[data-batch-row=supp]');assert '保健品' in row.locator('legend').inner_text()
            assert quick()==CAT,quick();assert '貓咪' in row.locator('.supp-box-title').inner_text()
            assert '益生菌' in row.locator('input[name=food_supp]').get_attribute('placeholder')
            # the purpose list starts folded; open it: cat section first, then the seven purposes, with the disclaimer
            g=row.locator('details.supp-guide');assert not g.get_attribute('open') and g.locator('summary').bounding_box()['height']>=43.5
            g.locator('summary').click();assert g.get_attribute('open') is not None
            h=heads();assert h[0].endswith('貓咪常見') and [x.split(' ',1)[1] for x in h[1:]]==CATS,h
            assert '不是醫療建議' in g.locator('.supp-note').inner_text() and '獸醫' in g.locator('.supp-note').inner_text()
            body=g.inner_text()
            for w in ['柿子萃取','K12 口腔益生菌','蜂膠','褐藻','益生元','消化酵素','葡萄糖胺','軟骨素','UC-II 非變性二型膠原蛋白','薑黃素','Omega-3（EPA＋DHA）','神經醯胺','生物素','鋅','玉米黃素','花青素','蝦紅素','DHA','β-葡聚糖','後生元','維生素 E','牛磺酸','輔酶 Q10','化毛膏','排毛粉','貓草','貓薄荷','嘴巴臭','皮膚屏障','心肌營養']:assert w in body,w
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844})
                q=ev(GRID,'.modal .supp-quick');assert q['rows']==([3,3] if w>360 else [2,2,2]) and max(q['gaps'])<4 and not q['small'] and not q['hscroll'],(w,q)
                bad=ev(r"""()=>{const o=[];document.querySelectorAll('.modal .supp-need-picks').forEach(g=>{const r=g.getBoundingClientRect(),k=[...g.children],rows={};k.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(x)});
                  Object.values(rows).forEach(v=>{if(r.right-Math.max(...v.map(x=>x.getBoundingClientRect().right))>4)o.push('gap '+g.textContent)});k.forEach(x=>{if(x.getBoundingClientRect().height<43.5||x.scrollWidth>x.clientWidth+1)o.push('size '+x.textContent)})});
                  document.querySelectorAll('.modal .supp-need-label,.modal .supp-cat h4').forEach(x=>{if(x.scrollWidth>x.clientWidth+1)o.push('clip '+x.textContent)});return o}""");assert not bad,(w,bad)
                assert ev("document.documentElement.scrollWidth<=innerWidth")
            page.set_viewport_size({'width':390,'height':844})
            # a pick from the purpose list fills the name, presses every matching button and folds the list back up
            g.locator('[data-action=suppPick]',has_text='柿子萃取').click();assert row.locator('input[name=food_supp]').input_value()=='柿子萃取' and not g.get_attribute('open')
            assert row.locator('[aria-pressed=true]').count()==1
            g.locator('summary').click();g.locator('.supp-need-picks [data-id="益生菌"]').first.click()
            v=(row.locator('input[name=food_supp]').input_value(),row.locator('[aria-pressed=true]').count(),row.locator('[data-action=suppPick][data-id="益生菌"]').count());assert v[0]=='柿子萃取、益生菌' and v[1]==v[2]+1 and v[2]>=3,v
            # owner 11/17 21:0x: multi-select in the diet sheet; tapping again unticks just that one
            row.locator('input[name=food_supp]').fill('');assert row.locator('[aria-pressed=true]').count()==0
            # quick picks fill and toggle; typing keeps the pressed state honest
            row.locator('.supp-quick [data-id="化毛膏"]').click();assert row.locator('input[name=food_supp]').input_value()=='化毛膏' and row.locator('.supp-quick [data-id="化毛膏"]').get_attribute('aria-pressed')=='true'
            row.locator('.supp-quick [data-id="益生菌"]').click();assert row.locator('input[name=food_supp]').input_value()=='化毛膏、益生菌' and row.locator('.supp-quick [aria-pressed=true]').count()==2
            row.locator('.supp-quick [data-id="化毛膏"]').click();assert row.locator('input[name=food_supp]').input_value()=='益生菌' and row.locator('.supp-quick [data-id="化毛膏"]').get_attribute('aria-pressed')=='false'
            row.locator('.supp-quick [data-id="益生菌"]').click();assert row.locator('input[name=food_supp]').input_value()=='' and row.locator('[aria-pressed=true]').count()==0
            assert '可以複選' in row.locator('.supp-box-title').last.inner_text()
            row.locator('input[name=food_supp]').fill('貓草／貓薄荷');assert row.locator('.supp-quick [data-id="貓草／貓薄荷"]').get_attribute('aria-pressed')=='true' and not row.locator('[data-supp-hint]').is_visible()
            row.locator('input[name=food_supp]').fill('');assert row.locator('[aria-pressed=true]').count()==0
            row.locator('.supp-quick [data-id="益生菌"]').click();row.locator('label:has(input[name=st_supp][value=finished])').click()
            assert '保健品' in modal().locator('[data-batch-submit]').inner_text()
            n0=ev("JSON.stringify(meta.state).split('\"food_type\":\"益生菌\"').length")
            modal().locator('[data-batch-submit]').click();page.wait_for_function(f"JSON.stringify(meta.state).split('\"food_type\":\"益生菌\"').length>{n0}")
            rec=ev("Object.values(meta.state).flat().find(x=>x&&x.food_type==='益生菌')");assert rec['kind']=='appetite' and rec['status']=='finished' and rec['pet_id']==A,rec
            # a status without a name is saved as 保健品
            ev("close()");ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]');row=modal().locator('[data-batch-row=supp]')
            row.locator('label:has(input[name=st_supp][value=finished])').click();modal().locator('[data-batch-submit]').click()
            page.wait_for_function("Object.values(meta.state).flat().some(x=>x&&x.food_type==='保健品')")
            # ⭐ 我的常用: a typed name shows a hint, and after saving it becomes a button for this pet (picks from the long list too)
            ev("close()");ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]');row=modal().locator('[data-batch-row=supp]')
            assert row.locator('.supp-mine-wrap').get_attribute('hidden') is not None  # 益生菌 and the default 保健品 are not added
            row.locator('input[name=food_supp]').fill('假資料雞肉凍乾粉');assert '假資料雞肉凍乾粉' in row.locator('[data-supp-hint]').inner_text()
            row.locator('label:has(input[name=st_supp][value=finished])').click();modal().locator('[data-batch-submit]').click();page.wait_for_selector('.modal form[data-form=observationBatch]',state='detached')
            ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]');row=modal().locator('[data-batch-row=supp]')
            row.locator('details.supp-guide summary').click();row.locator('[data-id="柿子萃取"]').first.click();row.locator('label:has(input[name=st_supp][value=left])').click();modal().locator('[data-batch-submit]').click()
            page.wait_for_selector('.modal form[data-form=observationBatch]',state='detached')
            ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] .supp-mine');row=modal().locator('[data-batch-row=supp]')
            mine=lambda:[x.strip() for x in row.locator('.supp-mine [data-action=suppPick]').all_inner_texts()]
            assert mine()==['柿子萃取','假資料雞肉凍乾粉'],mine()
            row.locator('.supp-mine [data-id="假資料雞肉凍乾粉"]').first.click();assert row.locator('input[name=food_supp]').input_value()=='假資料雞肉凍乾粉' and not row.locator('[data-supp-hint]').is_visible()
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844});q=ev(GRID,'.modal .supp-mine');assert q['rows']==[2] and max(q['gaps'])<4 and not q['small'] and not q['hscroll'],(w,q)
            page.set_viewport_size({'width':390,'height':844})
            row.locator('.supp-mine [data-action=suppForget][data-id="柿子萃取"]').click();assert mine()==['假資料雞肉凍乾粉'] and row.locator('input[name=food_supp]').input_value()=='假資料雞肉凍乾粉'
            assert row.locator('.supp-mine [data-id="假資料雞肉凍乾粉"]').first.get_attribute('aria-pressed')=='true'
            # the dog gets dog picks and a dog section; its sheet starts empty and has none of the cat's records
            go(B,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]');assert modal().locator('input[name=food_supp]').input_value()==''
            assert modal().locator('.supp-mine [data-action=suppPick]').count()==0
            assert quick()==DOG,quick();assert heads()[0].endswith('狗狗常見') and '潔牙骨' in modal().locator('.supp-guide').text_content() and '化毛膏' not in modal().locator('.supp-guide').text_content()
            assert not ev(f"Object.values(meta.state).flat().some(x=>x&&x.food_type==='益生菌'&&x.pet_id==='{B}')")
            modal().locator('.supp-quick [data-id="潔牙骨"]').click();assert modal().locator('input[name=food_supp]').input_value()=='潔牙骨'
            # repainting does not add a second set of picks
            ev("b13Paint(document)");assert modal().locator('[data-supp-box]').count()==1;ev("close()")
            # other species: a general set and only the seven purposes
            go(C,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp] [data-supp-box]')
            assert quick()==OTHER,quick();assert [x.split(' ',1)[1] for x in heads()]==CATS,heads();ev("close()")
            # 3. Supplies: general presets stay, supplements come from the same species picker and file under 保健品
            go(A,'health');ev("handleAction('supplyAdd')");page.wait_for_selector('.modal form[data-form=supply] [data-supp-box]');f=modal().locator('form[data-form=supply]')
            names=[x.strip() for x in f.locator('[data-sup-preset]').all_inner_texts()];assert '乾飼料' in names and '益生菌' not in names,names
            assert [x.strip() for x in f.locator('.supp-quick [data-action=suppPick]').all_inner_texts()]==CAT
            f.locator('.supp-quick [data-id="離胺酸"]').click();assert f.locator('[name=name]').input_value()=='離胺酸' and f.locator('[name=kind]').input_value()=='supp' and f.locator('[name=days]').input_value()=='30'
            f.locator('details.supp-guide summary').click();f.locator('[data-action=suppPick]',has_text='葡萄糖胺').click();assert f.locator('[name=name]').input_value()=='葡萄糖胺'
            f.locator('[data-sup-preset="0"]').click();assert f.locator('[name=name]').input_value()=='乾飼料' and f.locator('[aria-pressed=true]').count()==0
            f.locator('[name=name]').fill('假資料凍乾');assert f.locator('[aria-pressed=true]').count()==0 and '假資料凍乾' in f.locator('[data-supp-hint]').inner_text()
            f.locator('[name=name]').fill('貓草／貓薄荷');assert f.locator('.supp-quick [data-id="貓草／貓薄荷"]').get_attribute('aria-pressed')=='true'
            # a typed supply name becomes one of this pet's buttons after saving
            f.locator('[name=name]').fill('假資料羊奶粉');f.locator('[name=kind]').select_option('supp');f.locator('button[type=submit]').click()
            page.wait_for_function("(meta.state.pets||[]).some(p=>(p.profile_details?.supplies||[]).some(x=>x.name==='假資料羊奶粉'&&x.kind==='supp'))");ev("close()")
            ev("handleAction('supplyAdd')");page.wait_for_selector('.modal form[data-form=supply] [data-supp-box]');f=modal().locator('form[data-form=supply]')
            assert f.locator('.supp-mine [data-action=suppPick]').all_inner_texts()[0].strip()=='假資料羊奶粉';f.locator('.supp-mine [data-id="假資料羊奶粉"]').first.click()
            assert f.locator('[name=name]').input_value()=='假資料羊奶粉' and f.locator('[name=kind]').input_value()=='supp';ev("close()")
            go(B,'health');ev("handleAction('supplyAdd')");page.wait_for_selector('.modal form[data-form=supply] [data-supp-box]')
            assert [x.strip() for x in modal().locator('.supp-quick [data-action=suppPick]').all_inner_texts()]==DOG;ev("close()")
            # 4. English
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");go(A,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row=supp]')
            assert 'Hairball paste' in modal().locator('.batch-supp').inner_text() and 'probiotics' in modal().locator('input[name=food_supp]').get_attribute('placeholder') and 'Browse by purpose' in modal().locator('.supp-guide summary').inner_text() and 'not medical advice' in modal().locator('.supp-note').text_content();ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS supplements: human-age value and note on two intentional lines, no phrase split (390/320px, 12/17/20px); 🌿 保健品 row with species quick picks (cat/dog/other, 3+3 or 2+2+2 full rows, 44px), by-purpose list (species section + 7 purposes, disclaimer, no gaps or clipping at 390/320px), pick from list folds it, toggle, typing syncs, saved as appetite record, default name, pets isolated, no duplicates, supply form uses the same picker (kind supp, 30 days, saves), ⭐ my usual buttons from typed or listed names (hint, newest first, per pet, remove, 2-column full rows, supply form too), English')
            print('NOT TESTED: real iPhone Safari text wrapping (WebKit runs in CI), cloud accounts')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
