"""Claude batch 22: supplies and restock (competitor/community gap #20). Fake data only, through the real forms."""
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
            page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url);ev=page.evaluate;modal=lambda: page.locator('.modal')
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料小麥');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            if modal().count():ev("close()")
            sup=lambda: ev("(meta.state.pets.find(p=>p.id===meta.currentPet)?.profile_details?.supplies)||[]")
            day=lambda n: ev(f"localDate(new Date(Date.now()+({n})*86400000))")
            health=lambda: ev("close();meta.tab='health';render()")
            health();tile=page.locator('#screen [data-cl-tools=top] [data-action=supplyOpen].cl-tile')
            assert tile.count()==1 and '用品補貨' in tile.inner_text() and '飼料、砂、藥品' in tile.inner_text(),tile.inner_text()
            # 1 empty list -> add through the real form with a preset chip
            tile.click();page.wait_for_selector('[data-sup-sheet]');assert '還沒有用品' in modal().inner_text()
            modal().locator('[data-action=supplyAdd]').click();f=page.locator('form[data-form=supply]')
            f.locator('[data-sup-preset="0"]').click();assert f.locator('[name=name]').input_value()=='乾飼料' and f.locator('[name=days]').input_value()=='30'
            f.locator('[name=opened_on]').fill(day(-27));f.locator('button[type=submit]').click()
            page.wait_for_function("document.querySelector('[data-sup-sheet] .sup-item')")
            s=sup();assert len(s)==1 and s[0]['name']=='乾飼料' and s[0]['days']==30 and s[0]['kind']=='food',s
            item=modal().locator('.sup-item').first;assert item.get_attribute('data-state')=='soon' and '剩 3 天' in item.inner_text() and '快用完' in item.inner_text(),item.inner_text()
            # 2 validation: zero days, future date, empty name -> nothing saved
            for field,val,msg in [('days','0','1 到 365'),('opened_on',day(3),'未來'),('name','   ','1 到 40')]:
                ev("close()");ev("handleAction('supplyAdd')");f=page.locator('form[data-form=supply]');f.locator('[name=name]').fill('假資料罐頭')
                if field=='name':ev("document.querySelector('form[data-form=supply] [name=name]').removeAttribute('required')")
                if field=='opened_on':ev("document.querySelector('form[data-form=supply] [name=opened_on]').removeAttribute('max')")
                f.locator(f'[name={field}]').fill(val);f.locator('button[type=submit]').click()
                page.wait_for_function("document.getElementById('toast').textContent.includes(%r)"%msg);assert len(sup())==1,(field,sup())
            # 3 quick-day chip + duplicate name dismissed -> not added
            ev("close()");ev("handleAction('supplyAdd')");f=page.locator('form[data-form=supply]');f.locator('[name=name]').fill('乾飼料');f.locator('[data-sup-days="14"]').click()
            assert f.locator('[name=days]').input_value()=='14'
            page.once('dialog',lambda d:d.dismiss());f.locator('button[type=submit]').click();page.wait_for_timeout(300);assert len(sup())==1
            # 4 second item (litter, enough) and list ordering: lowest days-left first
            ev("close()");ev("handleAction('supplyAdd')");f=page.locator('form[data-form=supply]');f.locator('[name=name]').fill('假資料貓砂');f.locator('[name=kind]').select_option('litter');f.locator('[name=days]').fill('21')
            f.locator('button[type=submit]').click();page.wait_for_function("((meta.state.pets[0].profile_details||{}).supplies||[]).length===2")
            assert [x.inner_text().split('\n')[0] for x in modal().locator('.sup-name').all()]==['🍚 乾飼料','🧻 假資料貓砂']
            health();assert '1 項快用完' in tile.inner_text(),tile.inner_text()
            # 5 copy shopping list (clipboard), only running-low items
            ev("window.__copied='';navigator.clipboard.writeText=async t=>{window.__copied=t};0")
            ev("handleAction('supplyOpen')");modal().locator('[data-action=supplyCopy]').click();page.wait_for_function("window.__copied")
            c=ev("window.__copied");assert '乾飼料' in c and '假資料貓砂' not in c and '☐' in c,c
            # 6 clipboard unavailable -> selectable text fallback
            ev("Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true});0")
            ev("handleAction('supplyCopy')");page.wait_for_selector('[data-sup-copy]');assert '乾飼料' in page.locator('[data-sup-copy]').input_value()
            # 7 calendar file for the run-out date
            ev("close()");ev("handleAction('supplyOpen')")
            with page.expect_download() as dl:modal().locator('.sup-item').first.locator('[data-action=supplyIcs]').click()
            ics=Path(dl.value.path()).read_text();assert 'BEGIN:VEVENT' in ics and '乾飼料' in ics and 'DTSTART;VALUE=DATE:'+day(3).replace('-','') in ics and 'TRIGGER:-P2D' in ics,ics
            # 8 restock: today becomes the opened date, old date kept as history; a second tap the same day is refused
            fid=sup()[0]['id'];old=sup()[0]['opened_on']
            ev("handleAction('supplyOpen')");modal().locator(f'[data-sup="{fid}"] [data-action=supplyRefill]').click()
            page.wait_for_function(f"(meta.state.pets[0].profile_details.supplies.find(s=>s.id==='{fid}')||{{}}).opened_on===localDate()")
            s=[x for x in sup() if x['id']==fid][0];assert s['history']==[old],s
            modal().locator(f'[data-sup="{fid}"] [data-action=supplyRefill]').click();page.wait_for_function("document.getElementById('toast').textContent.includes('今天已經記過')")
            assert [x for x in sup() if x['id']==fid][0]['history']==[old]
            # 9 learned interval: two earlier cycles of ~20 days suggest 20 instead of 30, applied with one tap
            ev(f"meta.state.pets[0].profile_details.supplies.find(s=>s.id==='{fid}').history=[localDate(new Date(Date.now()-40*864e5)),localDate(new Date(Date.now()-20*864e5))];0")
            ev("handleAction('supplyOpen')");learn=modal().locator(f'[data-sup="{fid}"] [data-action=supplyUseLearned]')
            assert learn.inner_text()=='改用 20 天',learn.inner_text();learn.click()
            page.wait_for_function(f"meta.state.pets[0].profile_details.supplies.find(s=>s.id==='{fid}').days===20")
            # 10 edit through the form keeps history
            modal().locator(f'[data-sup="{fid}"] [data-action=supplyEdit]').click();f=page.locator('form[data-form=supply]');assert f.locator('[data-sup-preset]').count()==0
            f.locator('[name=name]').fill('假資料雞肉飼料');f.locator('button[type=submit]').click()
            page.wait_for_function(f"meta.state.pets[0].profile_details.supplies.find(s=>s.id==='{fid}').name==='假資料雞肉飼料'")
            assert len([x for x in sup() if x['id']==fid][0]['history'])==2
            # 11 survives reload (guest storage) and other profile fields are untouched
            page.reload();page.wait_for_function("meta.state.pets.length===1");assert len(sup())==2,sup()
            # 12 pet switched while the form is open -> refused, nothing saved
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料二號');modal().locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===2")
            first=ev("meta.state.pets.find(p=>p.name==='假資料小麥').id");second=ev("meta.state.pets.find(p=>p.name==='假資料二號').id")
            ev(f"close();meta.currentPet='{first}';render()");ev("handleAction('supplyAdd')");f=page.locator('form[data-form=supply]');f.locator('[name=name]').fill('假資料不該存')
            ev(f"meta.currentPet='{second}';0");f.locator('button[type=submit]').click();page.wait_for_function("document.getElementById('toast').textContent.includes('已切換')")
            assert all(not (p.get('profile_details') or {}).get('supplies') or all(s['name']!='假資料不該存' for s in p['profile_details']['supplies']) for p in ev("meta.state.pets"))
            # 13 delete asks first; cancel keeps, accept removes
            ev(f"close();meta.currentPet='{first}';render()");ev("handleAction('supplyOpen')");lid=[x for x in sup() if x['id']!=fid][0]['id']
            # Round 21 (owner rule): no delete on the list; it lives in the edit sheet and needs a second tap.
            assert modal().locator('[data-action=supplyDelete]').count()==0
            modal().locator(f'[data-sup="{lid}"] [data-action=supplyEdit]').click();modal().locator(f'[data-action=r21SupDel][data-id="{lid}"]').click();page.wait_for_timeout(300);assert len(sup())==2
            modal().locator(f'[data-action=r21SupDel][data-id="{lid}"]').click();page.wait_for_function("meta.state.pets.find(p=>p.id===meta.currentPet).profile_details.supplies.length===1")
            # 14 phone width: no sideways scroll, controls at least 44px tall
            ev("handleAction('supplyOpen')");assert ev("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.modal')].every(m=>m.scrollWidth<=m.clientWidth+1)")
            small=ev("[...document.querySelectorAll('.modal .sup-actions button,.modal .sup-foot button')].filter(b=>b.getBoundingClientRect().height<44).map(b=>b.textContent)");assert not small,small
            # 15 English UI
            ev("close();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='health';render()")
            assert 'Supplies' in tile.inner_text(),tile.inner_text();tile.click();page.wait_for_selector('[data-sup-sheet]');t=modal().inner_text()
            assert 'supplies' in t and 'Restocked today' in t and 'Add supply' in t,t
            ev("close();localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
            # 16 memorial pet: no tile
            ev(f"meta.state.pets.find(p=>p.id==='{second}').profile_details={{stopped_on:localDate()}};meta.currentPet='{second}';meta.tab='health';render()")
            assert page.locator('#screen [data-action=supplyOpen]').count()==0
            # 17 cloud check violation on profile_details -> plain explanation; other errors untouched
            m=ev("[supCloudError({message:'new row for relation \"pets\" violates check constraint \"pets_check\"',code:'23514'},'pets',{profile_details:{}}).message,supCloudError(Error('網路錯誤'),'pets',{profile_details:{}}).message,supCloudError({message:'violates check constraint',code:'23514'},'medications',{}).message]")
            assert '雲端帳號暫時還不能存這個欄位' in m[0] and 'v42' not in m[0] and m[1]=='網路錯誤' and '雲端帳號暫時還不能存' not in (m[2] or ''),m  # 口語化：不對使用者露出內部版本號
            assert not errors,errors
            print('PASS supplies: presets, validation, duplicate check, ordering, shopping list (clipboard + fallback), .ics, restock history, learned interval, edit, reload, pet-switch guard, delete confirm, 390px, English, memorial')
            browser.close()
    finally:
        srv.shutdown()
