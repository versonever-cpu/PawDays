"""Claude batch 11 (2026-11-05): savings-goal celebration, tidy vet-prep/handoff, home order + open-app prompt,
pet voice clips. Fake local data only; real IndexedDB on a local origin. Run from tests/test_record_delete.py."""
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
    sample=t/'fake-bark.wav';wav(sample)
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料布丁');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            modal=lambda: page.locator('.modal')
            close=lambda: page.evaluate("handleAction('close')")
            reload=lambda: (page.reload(),page.wait_for_function("meta.state.pets.length===1"))

            # ① Savings goal: NT$1,000; 600 does not reach it, +500 does -> celebration with date/time, diary, new-goal offer.
            def set_goal(n):
                page.evaluate("handleAction('fundGoal')")
                if modal().locator('form[data-form=fcGoal]').count():  # CC4 (11/17): guest goals are kept per currency
                    modal().locator('form[data-form=fcGoal] [name=amount]').fill(str(n));modal().locator('form[data-form=fcGoal] button[type=submit]').click()
                    page.wait_for_function(f"(meta.state.pets[0].profile_details.fund_currency_v1?.goals||[]).some(g=>g.currency==='TWD'&&g.target_minor==={n*100})");close()
                else:
                    modal().locator('[name=goal]').fill(str(n));modal().locator('form button').last.click()
                    page.wait_for_function(f"meta.state.pets[0].fund_target_minor==={n*100}")
            set_goal(1000)
            def deposit(n):
                page.evaluate("handleAction('fundDeposit')");modal().locator('form[data-form=fund] [name=amount]').fill(str(n))
                modal().locator('form[data-form=fund] button:not([type=button])').last.click()
            deposit(600);page.wait_for_function("meta.state.fund_transactions.length===1");page.wait_for_timeout(200)
            assert page.locator('[data-goal-celebrate]').count()==0
            deposit(500);page.wait_for_selector('[data-goal-celebrate]')
            c=page.locator('[data-goal-celebrate]').inner_text()
            assert 'NT$1,100' in c and 'NT$1,000' in c and '達成時間：' in c and '設定新的儲蓄目標' in c,c
            assert re.search(r'\d{4}/\d{1,2}/\d{1,2} \d{2}:\d{2}',page.locator('[data-goal-time]').inner_text())
            hist=page.evaluate("goalHistory()");assert len(hist)==1 and hist[0]['goal_minor']==100000
            page.locator('[data-goal-celebrate] [data-action=goalDiary]').click()
            page.wait_for_function("meta.state.diary_entries.length===1")
            assert '達成儲蓄目標' in page.evaluate("meta.state.diary_entries[0].note")
            deposit(100);page.wait_for_function("meta.state.fund_transactions.length===3");page.wait_for_timeout(200)
            assert page.locator('[data-goal-celebrate]').count()==0,'same goal must not celebrate twice'
            page.evaluate("meta.tab='fund';render()")
            assert '儲蓄目標達成紀錄（1 次）' in page.locator('[data-goal-history]').inner_text()
            # Raising the goal and reaching it again records a second achievement; the new-goal button opens the goal sheet.
            set_goal(1500)
            deposit(400);page.wait_for_selector('[data-goal-celebrate]')
            page.locator('[data-goal-celebrate] [data-action=fundGoal]').click()
            assert modal().locator('form[data-form=goal],form[data-form=fcGoal]').count()==1
            close();assert len(page.evaluate("goalHistory()"))==2

            # ② Tidy vet-prep and handoff: original headers kept, one clinic line, no weight-only rows, empty activity folded, glance cells, share parts kept.
            page.evaluate("""()=>{const p=meta.state.pets[0];p.breed='假柴犬';p.allergies='雞肉';p.care_notes='早晚各一餐';p.profile_details={...(p.profile_details||{}),emergency:{clinic:'假動物醫院',clinic_phone:'02-1234-5678',contact_name:'假阿姨',contact_phone:'0912-000-000',chip:'900123456789012'}};
             for(const [k,n,w,note,c] of [['visit',3,null,'假：皮膚癢','假動物醫院'],['weight',3,10.2,'',null],['vaccine',40,null,'假：八合一','假動物醫院'],['test',60,null,'假：血檢','假動物醫院'],['weight',30,10.0,'',null],['visit',90,null,'假：耳朵','另一家假醫院']])meta.state.health_records.push({id:crypto.randomUUID(),pet_id:p.id,kind:k,occurred_on:addDays(localDate(),-n),weight_kg:w,note,clinic_name:c,created_at:new Date().toISOString()});
             saveGuest();render()}""")
            page.evaluate("handleAction('vetSummary')")
            txt=page.locator('#care-handoff-text').input_value()
            assert txt.startswith('【看診準備包】\n毛孩：假資料布丁'),txt[:80]
            assert txt.count('假動物醫院')==1 and '醫院：假動物醫院' in txt and '（另一家假醫院）' in txt,txt
            assert '｜體重｜' not in txt and '未記錄（沒有紀錄不代表沒有活動）' in txt and '最新 10.2 kg' in txt and '過敏／不能吃：雞肉' in txt,txt
            assert '晶片號碼：900123456789012' in txt and page.evaluate("localDate()") not in txt and '【想問獸醫的問題】' in txt and '【最近健康紀錄】' in txt,txt
            assert page.locator('[data-glance=vet] .glance-cell').count()==4
            parts=page.locator('.share-options [data-share-part]').count()
            assert parts==txt.count('【')+1,(parts,txt.count('【'))  # + chip toggle
            close();assert modal().count()==0,'unchanged tidy text must close without a draft warning'
            page.evaluate("handleAction('careHandoff')")
            h=page.locator('#care-handoff-text').input_value()
            assert h.startswith('【毛孩照護交接卡】') and '假動物醫院 02-1234-5678' in h and '• 備用聯絡人：假阿姨 0912-000-000' in h and '早晚各一餐' in h and '晶片號碼：900123456789012' in h,h
            assert '假阿姨' in page.locator('[data-glance=handoff]').inner_text()
            page.locator('.share-options summary').click();page.locator('.share-options [data-share-part=chip]').uncheck()
            page.wait_for_function("!document.getElementById('care-handoff-text').value.includes('900123456789012')")
            close()
            if modal().count(): modal().locator('[data-action=discardDraft]').click()

            # ③ Home order: move 快速記錄 to the top, then reset. Open-app prompt: routines due today + start walk.
            page.evaluate("meta.tab='home';render()")
            page.evaluate('pdHomeShowAll()');page.wait_for_timeout(100)  # 11/24 20:10: both blocks are off by default; switch them on
            page.evaluate("handleAction('account')");modal().locator('[data-action=homeLayout]').click()  # owner 11/24: 首頁排序 lives in settings
            modal().locator('[data-pd-act=homeMove][data-pd-id="shortcuts|up"]').click()  # 11/24 20:10: 首頁顯示與排序 replaces the old order list
            scr=page.locator('#screen').inner_text();assert scr.index('快速記錄')<scr.index('今天的摘要'),scr[:300]
            reload();scr=page.locator('#screen').inner_text();assert scr.index('快速記錄')<scr.index('今天的摘要'),'order must persist'
            page.evaluate("handleAction('account')");modal().locator('[data-action=homeLayout]').click();modal().locator('[data-pd-act=homeReset]').click();page.evaluate('pdHomeShowAll()')
            scr=page.locator('#screen').inner_text();assert scr.index('今天的摘要')<scr.index('快速記錄')
            modal().locator('form[data-form=homeLaunch] [name=routines]').check();modal().locator('form[data-form=homeLaunch] [name=walk]').check()
            modal().locator('form[data-form=homeLaunch] button[type=submit]').click()
            page.evaluate(f"""()=>{{meta.state.care_routines.push({{id:'fake-bath',pet_id:meta.state.pets[0].id,title:'假洗澡',kind:'bath',repeat_unit:'month',repeat_every:1,repeat_times:1,next_due_on:localDate(),paused:false,created_at:new Date().toISOString()}});saveGuest()}}""")
            reload();page.wait_for_selector('[data-launch-prompt]',timeout=10000)
            lp=page.locator('[data-launch-prompt]').inner_text()
            assert '假洗澡' in lp and '開始散步' in lp and '開始玩耍' not in lp,lp
            page.locator('[data-launch-prompt] [data-action=launchStart][data-id=walk]').click()
            page.wait_for_function("!!meta.activeWalk")
            assert page.evaluate("meta.tab")=='walk'
            page.evaluate("handleAction('walkToggle')");page.wait_for_timeout(200)
            page.evaluate("handleAction('homeLayout')");modal().locator('form[data-form=homeLaunch] [name=routines]').uncheck();modal().locator('form[data-form=homeLaunch] [name=walk]').uncheck()
            modal().locator('form[data-form=homeLaunch] button[type=submit]').click()

            # ④ Voice clips.
            if page.evaluate("!!(window.AudioContext||window.webkitAudioContext)"):
                page.evaluate("meta.tab='home';render();handleAction('editPet',currentPet().id)");page.locator('.modal [data-action=voiceManage]').click()  # owner 11/24: 毛孩的聲音 is in the pet profile
                page.wait_for_selector('[data-voice-manage]');page.wait_for_selector('.modal [data-voice-plan]')  # voice studio reads the list asynchronously
                t=modal().inner_text();assert '免費方案可保存 1 段' in t and '不會收費' in t,t
                modal().locator('[data-action=voiceRecord]').click()
                if not WEBKIT:
                    modal().locator('[data-action=voiceRecStart]').click();page.wait_for_timeout(1500)
                    modal().locator('[data-action=voiceRecStop]').click()
                    page.wait_for_selector('form[data-form=voiceSave]:not([hidden])',timeout=10000)
                    assert float(modal().locator('[name=end]').input_value())>=1.0
                    close();modal().count() and close();page.evaluate("handleAction('voiceRecord')")
                # Pick a 3-second file, trim 0.5–2.5 s, save.
                modal().locator('[data-voice-file]').set_input_files(str(sample))
                page.wait_for_selector('form[data-form=voiceSave]:not([hidden])',timeout=10000)
                vl=modal().locator('[data-voice-length]').inner_text();assert '原始長度 3.0 秒' in vl,vl
                page.evaluate("""()=>{const f=document.querySelector('form[data-form=voiceSave]');f.elements.start.value='0.5';f.elements.start.dispatchEvent(new Event('input',{bubbles:true}));f.elements.end.value='2.5';f.elements.end.dispatchEvent(new Event('input',{bubbles:true}))}""")
                assert '剪輯後 2.0 秒' in modal().locator('[data-voice-cut]').inner_text()
                # Range guard: an end before start is pushed to keep at least 0.5 s.
                page.evaluate("""()=>{const f=document.querySelector('form[data-form=voiceSave]');f.elements.end.value='0.6';f.elements.end.dispatchEvent(new Event('input',{bubbles:true}))}""")
                assert float(modal().locator('[name=end]').input_value())-float(modal().locator('[name=start]').input_value())>=0.49
                page.evaluate("""()=>{const f=document.querySelector('form[data-form=voiceSave]');f.elements.start.value='0.5';f.elements.start.dispatchEvent(new Event('input',{bubbles:true}));f.elements.end.value='2.5';f.elements.end.dispatchEvent(new Event('input',{bubbles:true}))}""")
                modal().locator('[name=voice_name]').fill('假的汪汪')
                modal().locator('form[data-form=voiceSave] button[type=submit]').click()
                page.wait_for_selector('[data-voice-manage] .voice-row')
                assert '假的汪汪' in modal().inner_text() and '2.0 秒' in modal().inner_text() and '開場聲音' in modal().inner_text()
                assert modal().locator('[data-voice-full]').count()==1 and modal().locator('[data-action=voiceRecord]').count()==0,'free limit is one clip'
                cid=page.evaluate("document.querySelector('.voice-row').dataset.voiceId")
                # Saved bytes (stored as bytes, not a Blob: WebKit) are a real WAV of ~2 s at 22.05 kHz.
                size=page.evaluate(f"voiceGet('{cid}').then(c=>!c.blob&&c.bytes instanceof Uint8Array?voiceClipBlob(c).size:-1)");assert 80000<size<100000,size
                # Edit: trim again to 1.0 s and rename.
                modal().locator(f'[data-action=voiceEdit][data-id="{cid}"]').click()
                page.wait_for_selector('form[data-form=voiceSave]:not([hidden])',timeout=10000)
                page.evaluate("""()=>{const f=document.querySelector('form[data-form=voiceSave]');f.elements.end.value='1.0';f.elements.end.dispatchEvent(new Event('input',{bubbles:true}))}""")
                modal().locator('[name=voice_name]').fill('假的短汪');modal().locator('form[data-form=voiceSave] button[type=submit]').click()
                page.wait_for_selector('[data-voice-manage] .voice-row')
                t=modal().inner_text();assert '假的短汪' in t and '1.0 秒' in t and page.evaluate("voiceList().then(l=>l.length)")==1,t
                # Opening sound on app open.
                modal().locator('[data-voice-open]').check();page.wait_for_timeout(100)
                reload();page.wait_for_selector('[data-voice-splash]',timeout=10000)
                if WEBKIT: page.locator('[data-voice-splash] [data-action=close]').click()
                page.wait_for_function("!document.querySelector('[data-voice-splash]')",timeout=10000)
                # Two-tap delete.
                page.evaluate("handleAction('voiceManage')");page.wait_for_selector('[data-voice-manage] .voice-row')
                d=modal().locator('[data-action=voiceDelete]');d.click();assert '再按一次' in d.inner_text()
                assert page.evaluate("voiceList().then(l=>l.length)")==1
                d.click();page.wait_for_selector('[data-voice-manage] [data-action=voiceRecord]')
                assert page.evaluate("voiceList().then(l=>l.length)")==0 and not page.evaluate("voicePrefs().play_on_open")
                # Device wipe (all pawdays* localStorage keys removed) also clears clips on the next open.
                close();page.evaluate("handleAction('voiceRecord')");modal().locator('[data-voice-file]').set_input_files(str(sample))
                page.wait_for_selector('form[data-form=voiceSave]:not([hidden])',timeout=10000);modal().locator('form[data-form=voiceSave] button[type=submit]').click()
                page.wait_for_selector('[data-voice-manage] .voice-row')
                page.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('pawdays')).forEach(k=>localStorage.removeItem(k))")
                page.reload();page.wait_for_timeout(1500)
                assert page.evaluate("indexedDB.open('pawdays-voice',1)&&new Promise(r=>{const q=indexedDB.open('pawdays-voice',1);q.onsuccess=()=>{const tx=q.result.transaction('clips');const g=tx.objectStore('clips').count();g.onsuccess=()=>r(g.result)}})")==0
            else:
                print('SKIP voice: no AudioContext in this engine')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS claude batch 11: goal celebration+history+diary, tidy vet/handoff with glance and share parts, home order persisted, open-app prompt, voice record/file/trim/edit/limit/opening/delete/wipe')
print('NOT TESTED: real microphone and iPhone autoplay rules, cloud accounts (voice and layout are device-only), paid voice plan (not available)')
