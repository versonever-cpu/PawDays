"""C100-031..040 (#31): which pet does each record belong to? Two living fake dogs and one rainbow fake cat on a real
local origin (real IndexedDB). Home, today's log, medication, care, activity timer, photos, fund, CSV, care handoff and
the 記錄者 label are each checked for the right pet. 390px. The cloud 記錄者 case is an in-page simulation, not a real account."""
from pathlib import Path
import os, shutil, tempfile, json, sys, base64
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
fails=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
SEED="""()=>{const d=currentPet(),t='2026-11-30T03:00:00.000Z';
 meta.state.pets.push({id:'dog2',name:'假犬二號',species:'dog',joined_on:'2024-01-01',fund_target_minor:0,profile_details:{}},
   {id:'cat-r',name:'彩虹假貓咪咪',species:'cat',joined_on:'2015-01-01',fund_target_minor:0,profile_details:{stopped_on:'2026-10-01'}});
 const ob=(id,p,k,s)=>({id,pet_id:p,kind:k,status:s,occurred_at:t,occurred_on:'2026-11-30',utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t});
 meta.state.health_observations.push(ob('o1',d.id,'water','usual'),ob('o2','dog2','water','less'),ob('o3','cat-r','water','more'));
 meta.state.medications.push({id:'m1',pet_id:d.id,name:'假藥一號',instructions:'',reminder_time:'08:00',active:true,created_at:t},{id:'m2',pet_id:'dog2',name:'假藥二號',instructions:'',reminder_time:'09:00',active:true,created_at:t});
 meta.state.fund_transactions.push({id:'f1',pet_id:d.id,kind:'expense',amount_minor:-30000,currency:'TWD',occurred_on:'2026-11-30',category:'醫療',note:'假支出一',created_at:t},{id:'f2',pet_id:'dog2',kind:'expense',amount_minor:-77700,currency:'TWD',occurred_on:'2026-11-30',category:'醫療',note:'假支出二',created_at:t});
 meta.state.diary_entries.push({id:'d1',pet_id:d.id,occurred_on:'2026-11-30',mood:'happy',note:'假日記一',created_at:t},{id:'d2',pet_id:'dog2',occurred_on:'2026-11-30',mood:'happy',note:'假日記二',created_at:t});
 saveGuest();meta.tab='home';render()}"""
OTHER=['假藥二號','假支出二','假日記二','777','比平常少','彩虹假貓咪咪的','比平常多']
def leaks(text):return [w for w in OTHER if w in text]
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']:shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n');(t/'a.png').write_bytes(PNG)
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
      with sync_playwright() as pw:
        b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',accept_downloads=True)
        p=ctx.new_page();p.clock.set_fixed_time('2026-11-30T19:00:00+08:00')
        errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
        p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button[type=submit]').click()
        p.wait_for_function('meta.state.pets.length===1');p.evaluate(SEED);p.wait_for_timeout(300)
        dog=p.evaluate('currentPet().id')
        # 031 home: only this pet's to-dos; the other living pet is a one-line summary; the rainbow cat is not listed as having to-dos
        s=p.locator('#screen').inner_text()
        ok('假藥一號' in s and '假藥二號' not in s,'031 home lists only 假犬阿福\'s medication')
        ok('假犬二號' in s and '彩虹假貓咪咪 ·' not in s,'031 home names the other living pet in one line; the rainbow cat is not shown with to-dos')
        # 032 today's log: this pet only, and the real state instead of a vague 已觀察
        p.evaluate("handleAction('mcTodayLog')");p.wait_for_timeout(250);m=p.locator('.modal').last.inner_text()
        ok('和平常差不多' in m and '已觀察' not in m and not leaks(m),f'032 今日紀錄 shows 喝水 · 和平常差不多 for this pet only {leaks(m)}')
        p.evaluate('close()')
        # 033 medication: tick 假藥一號 from home; the log belongs to 假犬阿福 and shows 本機記錄
        p.evaluate("meta.tab='home';render()");p.wait_for_timeout(200)
        btn=p.locator('#screen [data-task-id^="med:m1"]:visible [data-action=dose]').first
        btn.click();p.wait_for_timeout(400)
        if p.locator('.modal:visible').count():
            mm=p.locator('.modal').last;sb=mm.locator('button[type=submit],button',has_text='已吃藥').first
            (sb if sb.count() else mm.locator('button[type=submit]').first).click();p.wait_for_timeout(400)
        logs=p.evaluate("meta.state.medication_logs.map(l=>[l.medication_id,l.pet_id,l.status])")
        ok(logs==[['m1',dog,'taken']],f'033 one dose log, for 假藥一號 and 假犬阿福 {logs}')
        ok(p.evaluate("doseRecorderText(meta.state.medication_logs[0])")=='記錄者：本機記錄','033 dose shows 記錄者：本機記錄 in guest mode')
        # 034 care: complete a routine on dog 1; dog 2's identical routine is untouched
        p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(300);f=p.locator('.modal').last
        f.locator('[data-action=routinePreset][data-id=dental]').click();f.locator('[name=title]').fill('假刷牙');f.locator('[name=repeat_every]').fill('1');f.locator('[name=repeat_unit]').select_option('day');f.locator('[name=next_due_on]').fill('2026-11-30')
        mc=f.locator('input[name=pd_rmulti][value=dog2]')
        if mc.count():mc.check()
        f.locator('button[type=submit]').first.click();p.wait_for_timeout(500)
        if p.locator('.modal:visible').count():
            cm=p.locator('.modal').last;cb=cm.locator('button',has_text='建立')
            if cb.count():cb.first.click();p.wait_for_timeout(500)
        p.evaluate("close&&close();meta.tab='home';render()");p.wait_for_timeout(300)
        r1=p.evaluate("meta.state.care_routines.find(r=>r.title==='假刷牙'&&r.pet_id===currentPet().id)?.id")
        ok(p.evaluate("meta.state.care_routines.filter(r=>r.title==='假刷牙').map(r=>r.pet_id).sort().join()")==','.join(sorted([dog,'dog2'])),'034 「也幫其他毛孩建立」 makes one routine per pet')
        p.locator(f'#screen [data-task-id^="routine:{r1}"]:visible [data-action=routineDone]').first.click();p.wait_for_timeout(500)
        st=p.evaluate("(()=>{const out={};for(const id of [currentPet().id,'dog2']){const r=meta.state.care_routines.find(x=>x.title==='假刷牙'&&x.pet_id===id);out[id===currentPet().id?'dog':'dog2']=routineSlots(r).some(x=>x.receipt||x.legacy)}return out})()")
        ok(st=={'dog':True,'dog2':False},f'034 completing 假刷牙 on 假犬阿福 leaves 假犬二號\'s copy pending {st}')
        # 035 activity timer: starts on dog 1, switching pet is refused, the 20 minutes are saved to dog 1
        p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(200);p.locator('#screen [data-action=walkToggle]:visible').first.click()
        p.clock.set_fixed_time('2026-11-30T19:20:00+08:00')
        p.evaluate("openModal('pets')");p.wait_for_timeout(200);p.locator('.modal').last.locator('button',has_text='切換').last.click();p.wait_for_timeout(250)
        tt=' '.join(p.evaluate("[...document.querySelectorAll('.toast,[role=alert]')].map(e=>e.textContent)"))
        ok(p.evaluate('currentPet().id')==dog and '計時' in tt,'035 switching pet during a timer is refused with a message')
        p.evaluate("close&&close();meta.tab='walk';render()");p.wait_for_timeout(200);p.locator('#screen button:visible',has_text='完成').first.click();p.wait_for_timeout(500)
        ws=p.evaluate("meta.state.walk_sessions.map(w=>[w.pet_id,w.duration_seconds])")
        ok(ws==[[dog,1200]],f'035 the 20-minute activity is saved to 假犬阿福 {ws}')
        # 036 photos: an observation photo lands in dog 1's album only
        p.evaluate("handleAction('observation','stool')");p.wait_for_timeout(250);f=p.locator('form[data-form=observation]')
        f.locator('input[name=status][value=formed]').check();f.locator('input[name=obs_photos]').set_input_files(str(t/'a.png'));f.locator('button[type=submit]').click()
        p.wait_for_function("meta.state.media_assets.length===1",timeout=5000)
        ok(p.evaluate("meta.state.media_assets[0].pet_id")==dog and p.evaluate("idbGet(meta.state.media_assets[0].id).then(Boolean)"),'036 the photo is stored (bytes in IndexedDB) for 假犬阿福')
        own=p.evaluate("galleryAssets().length")
        p.evaluate("changePet('dog2');meta.tab='diary';render()");p.wait_for_timeout(300)
        ok(own==1 and p.evaluate("galleryAssets().length")==0,f'036 album: 假犬阿福 has the photo ({own}), 假犬二號 has none')
        # 037 fund: each pet's ledger has only its own expense
        p.evaluate("meta.tab='fund';render()");p.wait_for_timeout(300);s2=p.locator('#screen').inner_text()
        ok('假支出二' in s2 and '假支出一' not in s2,'037 假犬二號\'s fund page lists only its own expense')
        p.evaluate(f"changePet('{dog}');meta.tab='fund';render()");p.wait_for_timeout(300);s1=p.locator('#screen').inner_text()
        ok('假支出一' in s1 and '假支出二' not in s1,'037 假犬阿福\'s fund page lists only its own expense')
        # 038 CSV: every table holds this pet only, starts with a BOM for Excel; note: rows carry pet_id, not the pet name
        bad=[]
        for tb in ['日記','健康與就醫','基金流水帳','日常觀察','用藥','用藥執行','活動']:
            p.evaluate("handleAction('csvExport')");p.wait_for_timeout(200);m=p.locator('.modal').last
            m.locator('select[data-csv-table]').select_option(label=tb);m.locator('[data-action=csvReview]').click();p.wait_for_timeout(250)
            m=p.locator('.modal').last;btn=m.locator('[data-action=csvDownload]')
            if not btn.count():bad.append(tb+':no download');p.evaluate('close()');continue
            with p.expect_download() as dl:btn.click()
            raw=open(dl.value.path(),'rb').read();txt=raw.decode('utf-8-sig')
            if not raw.startswith(b'\xef\xbb\xbf'):bad.append(tb+':no BOM')
            if 'dog2' in txt or 'cat-r' in txt or leaks(txt):bad.append(tb+':other pet')
            p.evaluate('close()');p.wait_for_timeout(100)
        ok(not bad,f'038 seven CSV tables: BOM present, only 假犬阿福\'s rows {bad}')
        # 039 care handoff: only this pet's medication
        p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(300);h=p.locator('.modal').last.inner_text()
        txt=p.evaluate("(document.querySelector('.modal textarea')||{}).value||''")
        ok('使用中用藥' in h and '1 項' in h and not leaks(h+txt),f'039 care handoff counts 1 medication, nothing from other pets {leaks(h+txt)}')
        p.evaluate('close()')
        # 040 記錄者 (simulated cloud, shared pet): me / primary caregiver / named member / unknown member
        r=p.evaluate("""()=>{const save={mode:meta.mode,user:meta.user,sharing:meta.sharing};const pet=meta.state.pets.find(x=>x.id==='dog2');const oldOwner=pet.owner_id;
          meta.mode='cloud';meta.user={id:'u-me'};pet.owner_id='u-owner';meta.sharing={available:true,rows:[{pet_id:'dog2',member_id:'u-me',display_name:'我自己'},{pet_id:'dog2',member_id:'u-mom',display_name:'假媽媽'}]};
          const row=w=>({pet_id:'dog2',recorded_by:w});const out=[row('u-me'),row('u-owner'),row('u-mom'),row('u-gone'),row(null)].map(recorderName);
          meta.mode=save.mode;meta.user=save.user;meta.sharing=save.sharing;pet.owner_id=oldOwner;return out}""")
        ok(r==['我','主照顧者','假媽媽','家人',''],f'040 記錄者: 我／主照顧者／named member／unknown → 家人／none (simulated) {r}')
        ok(not p.evaluate("document.documentElement.scrollWidth>innerWidth"),'390px: no sideways scroll')
        ok(not errs,f'no page errors {errs[:2]}')
        b.close()
    finally:srv.shutdown()
print('C100 attribution:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
