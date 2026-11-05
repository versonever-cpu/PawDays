"""PD-10 owner path: diary backfill, date filter, calendar 記/計 split, photo open and recrop, search.
Guest data only. Not wired into CI because ci.yml is outside this lane."""
from pathlib import Path
import base64, os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    (t/'a.png').write_bytes(PNG)
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
            errors=[];remote=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:remote.append(r.url) if 'supabase' in r.url else None)
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function('meta.state.pets.length===1')
            page.locator('.tabbar [data-tab=diary]').click()
            page.locator('[data-action=addDiary]').click()
            page.locator('form[data-form=diary] [name=note]').fill('今天去公園')
            page.locator('form[data-form=diary] [name=photo]').set_input_files(str(t/'a.png'))
            page.locator('form[data-form=diary] button[type=submit]').click()
            page.wait_for_function('meta.state.diary_entries.length===1&&meta.state.media_assets.length===1')
            page.locator('[data-action=diaryBackfill]').click()
            assert '補登' in page.locator('form[data-form=diary]').inner_text()
            page.locator('form[data-form=diary] [name=occurred_on]').fill('2026-10-02')
            page.locator('form[data-form=diary] [name=note]').fill('補登海邊')
            page.locator('form[data-form=diary] button[type=submit]').click()
            page.wait_for_function("meta.state.diary_entries.some(d=>d.occurred_on==='2026-10-02'&&d.note==='補登海邊')")
            assert '1 張照片' in page.locator('#screen').inner_text()
            ids=page.evaluate("meta.state.diary_entries.map(d=>d.id).concat(meta.state.media_assets.map(m=>m.id)).join(',')")
            page.locator('[data-diary-date]').fill('2026-10-02')
            page.locator('[data-diary-date]').dispatch_event('change')
            assert page.locator('#screen .entry',has_text='補登海邊').count()==1
            assert page.locator('#screen .entry',has_text='今天去公園').count()==0
            page.locator('[data-action=memoryDayClear][data-id=diary]').click()
            assert page.locator('#screen .entry',has_text='今天去公園').count()==1
            today=page.evaluate('localDate()')
            page.evaluate("""today=>{const p=currentPet(),now=new Date().toISOString();
              meta.state.pets.push({...p,id:'pet-b',name:'另一隻',avatar_media_id:null});
              meta.state.health_records.push({id:'h-plan',pet_id:p.id,occurred_on:'2026-10-01',kind:'visit',note:'昨天就醫',clinic_name:'搜尋動物醫院',next_visit_at:today+'T15:30:00+08:00'});
              meta.state.health_observations.push({id:'o-food',pet_id:p.id,kind:'appetite',status:'finished',occurred_on:today,occurred_at:new Date(today+'T12:00:00+08:00').toISOString(),utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'雞肉餐',note:'吃得不錯',revision:1,created_at:now,updated_at:now});
              saveGuest();meta.tab='calendar';render();}""",today)
            assert page.locator('.memory-legend').inner_text().count('記')>=1
            legend=page.locator('.memory-legend').inner_text()
            assert '已記錄' in legend and '計畫' in legend and '未打卡不代表已完成' in legend
            page.locator(f'[data-action=memoryDay][data-id="{today}"]').click()
            split=page.locator('[data-memory-split]').inner_text()
            assert '已記錄' in split and '計畫' in split and '今天去公園' in split and '搜尋動物醫院' in split
            assert '【記】' in split and '【計】' in split
            assert page.evaluate("meta.state.diary_entries.map(d=>d.id).concat(meta.state.media_assets.map(m=>m.id)).join(',')")==ids
            page.locator('[data-memory-split] [data-action=viewPhoto]').click()
            page.wait_for_selector('.modal img')
            assert page.evaluate('meta.state.media_assets.length')==1
            page.locator('[data-action=avatarPick]').click()
            page.wait_for_selector('#avatar-crop-canvas')
            assert page.evaluate('meta.state.media_assets.length')==1
            page.locator('[data-action=avatarMenu]').click()
            assert page.locator('#avatar-crop-canvas').count()==0
            assert page.evaluate('meta.state.media_assets.length')==1 and page.evaluate('meta.state.pets[0].avatar_media_id==null')
            page.locator('.modal [data-action=close]').click()
            page.locator('[data-action=recordSearch]').first.click()
            page.locator('[name=query]').fill('雞肉餐')
            page.locator('form[data-form=recordSearch] button[type=submit]').click()
            assert page.locator('#record-search-results .entry').count()==1
            page.locator('[name=query]').fill('搜尋動物醫院')
            page.locator('[name=search_type]').select_option('health')
            page.locator('form[data-form=recordSearch] button[type=submit]').click()
            page.locator('[data-action=searchOpen]').click()
            assert page.locator('form[data-form=healthEdit]').count()==1
            page.locator('[data-action=close]').first.click()
            page.locator('.tabbar [data-tab=diary]').click()
            page.locator('.memory-nav [data-tab=gallery]').click()
            page.locator('[data-gallery-date]').fill('2026-10-02')
            page.locator('[data-gallery-date]').dispatch_event('change')
            assert '這一天還沒有照片' in page.locator('#screen').inner_text()
            page.locator('[data-action=memoryDayClear][data-id=gallery]').click()
            page.locator('.memory-nav [data-tab=calendar]').click()
            page.locator('[data-memory-pet]').select_option('pet-b')
            page.wait_for_function("currentPet().id==='pet-b'&&['diary','gallery','calendar'].includes(meta.tab)")
            assert '今天去公園' not in page.locator('#screen').inner_text()
            assert '補登海邊' not in page.locator('#screen').inner_text()
            page.set_viewport_size({'width':320,'height':844})
            page.evaluate("meta.currentPet=meta.state.pets[0].id;meta.tab='calendar';meta.memoryDate=localDate();render()")
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            assert not remote,remote
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS: diary backfill, date filters, calendar 記/計, local photo open and recrop, search, pet isolation')
