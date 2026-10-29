"""PD-08-05 actual dose time/status and non-diagnostic record cues. Fake local data only."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', is_mobile=True, has_touch=True)
    page.clock.set_fixed_time('2026-10-29T10:05:00+08:00')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""() => { window.__store={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>{window.__store[k]=v},removeItem:k=>delete window.__store[k]}}); window.PAWDAYS_CONFIG={}; }""")
    page.add_script_tag(content=(ROOT / 'features' / 'dose-actual.js').read_text())
    page.add_script_tag(content=(ROOT / 'features' / 'health-cues.js').read_text())
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('實況貓')
    page.locator('form[data-form=pet] button').click()
    page.evaluate("""() => { const id=currentPet().id; meta.state.medications=[{id:'m1',pet_id:id,name:'早晨藥',active:true,reminder_time:'08:00',dose_times:['08:00'],repeat_kind:'daily'}]; saveGuest(); render(); }""")
    assert page.locator('.today-overview [data-action=dose]').inner_text() == '待吃藥'
    page.locator('.today-overview [data-action=dose]').click()
    page.wait_for_function("meta.state.medication_logs[0]?.actual_time==='10:05'")
    log = page.evaluate("meta.state.medication_logs[0]")
    assert log['status'] == 'taken' and log['dose_time'] == '08:00' and log['actual_time'] == '10:05' and log['recorder_label'] == '本機記錄', log
    page.locator('[data-completed] summary').click()
    detail = page.locator('.today-overview .task-entry small').inner_text()
    assert '預定 08:00' in detail and '實際 10:05' in detail and '本機記錄' in detail and '已服' in detail, detail
    page.locator('.today-overview [data-completed] [data-action=doseDetail]').click()
    form = page.locator('form[data-form=doseActual]')
    assert '預定 08:00' in page.locator('.modal').inner_text()
    form.locator('[name=actual_time]').fill('09:40')
    form.locator('[name=actual_note]').fill('吃完才記')
    form.locator('button[type=submit]').click()
    form.wait_for(state='detached')
    assert page.evaluate("meta.state.medication_logs[0].actual_time") == '09:40'
    page.locator('[data-completed]').evaluate('el => { el.open = true }')
    page.locator('.today-overview [data-completed] [data-action=doseDetail]').click()
    page.locator('[name=dose_status]').select_option('skipped')
    assert page.locator('[name=actual_time]').is_disabled()
    page.locator('form[data-form=doseActual] button[type=submit]').click()
    assert page.evaluate("meta.state.medication_logs[0].status") == 'skipped' and page.evaluate("meta.state.medication_logs[0].actual_time") is None
    assert '0 / 1' in page.locator('.today-overview').inner_text()
    assert page.locator('.today-overview [data-action=dose]').inner_text() == '已略過'
    page.locator('.today-overview [data-action=dose]').click()
    page.locator('[name=dose_status]').select_option('delayed')
    page.locator('[name=actual_time]').fill('11:30')
    page.locator('form[data-form=doseActual] button[type=submit]').click()
    assert page.evaluate("meta.state.medication_logs[0].status") == 'delayed'
    assert '已延後' in page.locator('.today-overview').inner_text() and '0 / 1' in page.locator('.today-overview').inner_text()
    page.locator('.today-overview [data-action=doseDetail]').click()
    page.locator('[name=actual_time]').fill('11:00')
    page.locator('[name=dose_status]').select_option('taken')
    page.locator('form[data-form=doseActual] button[type=submit]').click()
    assert '不可晚於現在' in page.locator('[data-form-error]').inner_text()
    page.locator('[data-action=doseClear]').click()
    assert page.evaluate('meta.state.medication_logs.length') == 0
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('[data-action=dose][data-id=m1]').inner_text().strip() == '08:00 待吃藥'
    page.locator('[data-action=doseDetail][data-id=m1]').click()
    page.locator('[name=dose_status]').select_option('taken')
    page.locator('[name=actual_time]').fill('09:10')
    page.locator('form[data-form=doseActual] button[type=submit]').click()
    assert '08:00 已服' in page.locator('#screen').inner_text() and '實際 09:10' in page.locator('#screen').inner_text()

    page.evaluate("""() => {
      const id=currentPet().id;
      meta.state.health_records.push(
        {id:'w1',pet_id:id,kind:'weight',occurred_on:'2026-10-01',note:'體重',weight_kg:5,created_at:'2026-10-01T00:00:00Z'},
        {id:'w2',pet_id:id,kind:'weight',occurred_on:'2026-10-20',note:'體重',weight_kg:5,created_at:'2026-10-20T00:00:00Z'},
        {id:'w3',pet_id:id,kind:'weight',occurred_on:'2026-10-29',note:'體重',weight_kg:4.4,created_at:'2026-10-29T00:00:00Z'});
      meta.state.health_observations.push(
        {id:'a1',pet_id:id,kind:'appetite',status:'refused',occurred_on:'2026-10-28',occurred_at:'2026-10-28T01:00:00Z',utc_offset_minutes:480},
        {id:'a2',pet_id:id,kind:'appetite',status:'refused',occurred_on:'2026-10-29',occurred_at:'2026-10-29T01:00:00Z',utc_offset_minutes:480});
      for (const day of ['20','21','22','23','24','25','26']) meta.state.health_observations.push({id:'s'+day,pet_id:id,kind:'stool',status:'formed',event_count:4,occurred_on:'2026-10-'+day,occurred_at:'2026-10-'+day+'T01:00:00Z',utc_offset_minutes:480});
      for (const day of ['27','28','29']) meta.state.health_observations.push({id:'r'+day,pet_id:id,kind:'stool',status:'formed',event_count:1,occurred_on:'2026-10-'+day,occurred_at:'2026-10-'+day+'T01:00:00Z',utc_offset_minutes:480});
      saveGuest(); meta.tab='home'; render();
    }""")
    home = page.locator('.health-cues').inner_text()
    assert '不是診斷' in home and '不會建議劑量' in home and '連續 2 天記錄為沒吃' in home and '如廁次數比前一段少' in home and '體重和先前紀錄差距較大' in home
    assert '生病' not in home and '診斷為' not in home and '應立即' not in home
    page.locator('[data-health-cue=weight] [data-action=dismissHealthCue]').click()
    assert page.locator('[data-health-cue=weight]').count() == 0 and page.locator('[data-health-cue=appetite]').count() == 1
    page.locator('[data-action=healthCueSettings]').click()
    page.locator('[name=weight_percent]').fill('20')
    page.locator('form[data-form=healthCues] button[type=submit]').click()
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('[data-health-cue=weight]').count() == 0
    assert '紀錄變化提醒' in page.locator('#screen').inner_text() and '不是診斷' in page.locator('.health-cues').inner_text()
    # Cloud without the new columns keeps taken/skipped and does not pretend the clock was stored.
    stripped = page.evaluate("""() => { meta.mode='cloud'; meta.doseActualSchema=false; meta.schemaV25=true; const kept=cloudSafe('medication_logs',{status:'taken',actual_time:'10:05',actual_note:'x',recorder_label:'本機記錄',dose_time:'08:00'}); let blocked=''; try{cloudSafe('medication_logs',{status:'delayed'})}catch(e){blocked=e.message} meta.mode='guest'; meta.doseActualSchema=null; return {kept,blocked}; }""")
    assert stripped['kept'] == {'status':'taken','dose_time':'08:00'} and '延後' in stripped['blocked'], stripped
    manifest = page.evaluate("""() => {
      const manifest={schema:'pawdays-v2-full-backup',version:3,mode:'guest',photos:[],tables:{pets:[{id:'p1',name:'毛',species:'cat',joined_on:'2026-01-01'}],diary_entries:[],health_records:[],medications:[{id:'m1',pet_id:'p1',name:'藥',instructions:'',active:true}],medication_logs:[{id:'l1',pet_id:'p1',medication_id:'m1',dose_on:'2026-10-28',status:'delayed',dose_time:'08:00',actual_time:'09:40',actual_note:'晚點',recorder_label:'本機記錄'}],fund_transactions:[],walk_sessions:[],media_assets:[],health_observations:[],care_routines:[]}};
      const files=new Map([['records.json', new TextEncoder().encode(JSON.stringify(manifest))]]);
      const ok=inspectGuestArchive(files).data.medication_logs[0];
      manifest.tables.medication_logs[0].recorded_by='cloud-user';
      let rejected=false; try{inspectGuestArchive(new Map([['records.json', new TextEncoder().encode(JSON.stringify(manifest))]]))}catch(e){rejected=e.message.includes('記錄者')}
      return {status:ok.status, actual:ok.actual_time, rejected};
    }""")
    assert manifest == {'status':'delayed','actual':'09:40','rejected':True}, manifest
    page.set_viewport_size({'width': 320, 'height': 844})
    page.evaluate("meta.tab='home';render()")
    bad = page.locator('.health-cues button:visible,.today-overview button:visible').evaluate_all('ns=>ns.filter(n=>n.getBoundingClientRect().height<44||n.getBoundingClientRect().width<44).map(n=>n.textContent)')
    assert not bad, bad
    assert not errors, errors
    browser.close()
print('PASS: actual dose time/status and non-diagnostic record cues')
