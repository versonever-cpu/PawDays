"""PD-08-05: planned vs actual dose time, 已給／已略過／未確認, recorder, stale and invalid input rejection, backup validation."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-03T21:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text()+(ROOT/'backup.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('藥狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""()=>{const p=currentPet();meta.state.medications.push({id:'daily',pet_id:p.id,name:'每天藥',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,start_on:'2026-10-01',dose_times:['08:00','20:00'],alarm_offsets:[0],created_at:new Date().toISOString()});saveGuest();meta.tab='health';render()}""")
    def submit_detail(slot,status,time=None,day='same',note=None):
        page.locator(f'[data-action=doseDetail][data-slot="{slot}"]').click()
        page.locator(f'form[data-form=doseDetail] input[value={status}]').check()
        if time is not None: page.locator('form[data-form=doseDetail] [name=given_time]').fill(time)
        if day!='same': page.locator('form[data-form=doseDetail] [name=given_day]').select_option(day)
        if note is not None: page.locator('form[data-form=doseDetail] [name=dose_note]').fill(note)
        page.locator('form[data-form=doseDetail] button[type=submit]').click();page.wait_for_timeout(150)
    def logs(): return page.evaluate('meta.state.medication_logs')
    # history entry is visible, touch-sized, and lists unconfirmed planned slots
    link=page.locator('[data-action=medDoseHistory][data-id=daily]')
    assert link.bounding_box()['height']>=44
    link.click()
    sheet=page.locator('.modal').inner_text()
    assert '預定 20:00 · 未確認' in sheet and '不等於沒有給藥' in sheet and '劑量建議' in sheet, sheet
    # 已給 with an explicit actual time
    submit_detail('2026-11-03|08:00','taken','08:15',note='拌在罐頭裡')
    l=[x for x in logs() if x['dose_time']=='08:00'][0]
    assert l['status']=='taken' and l['given_at']=='2026-11-03T00:15:00.000Z' and l['note']=='拌在罐頭裡',l
    link.click();sheet=page.locator('.modal').inner_text()
    assert '預定 08:00 · 已給' in sheet and '實際給藥 08:15' in sheet and '記錄者：本機記錄' in sheet,sheet
    # future actual time is rejected, input kept, nothing written
    before=json.dumps(logs())
    page.locator('[data-action=doseDetail][data-slot="2026-11-03|20:00"]').click()
    page.locator('form[data-form=doseDetail] input[value=taken]').check();page.locator('[name=given_time]').fill('22:30')
    page.locator('form[data-form=doseDetail] button[type=submit]').click();page.wait_for_timeout(150)
    assert '不能晚於現在' in page.locator('[data-form-error]').inner_text() and page.locator('[name=given_time]').input_value()=='22:30'
    assert json.dumps(logs())==before
    # 略過 with a reason; health button shows the skipped state instead of a plain pending label
    page.locator('form[data-form=doseDetail] input[value=skipped]').check();page.locator('[name=dose_note]').fill('外出未帶藥')
    page.locator('form[data-form=doseDetail] button[type=submit]').click();page.wait_for_timeout(150)
    s=[x for x in logs() if x['dose_time']=='20:00'][0]
    assert s['status']=='skipped' and s['given_at'] is None and s['note']=='外出未帶藥',s
    btn=page.locator('[data-action=dose][data-id=daily][data-slot="20:00"]')
    assert btn.inner_text().strip()=='20:00 已略過 · 改已吃藥' and 'skipped' in btn.get_attribute('class'),btn.inner_text()
    tasks=page.evaluate("todayTasks().filter(t=>t.id.includes('daily')).map(t=>t.state)")
    assert 'skipped' in tasks,tasks
    # quick tap turns the skip into taken and records the tap time as actual time
    btn.click();page.wait_for_timeout(150)
    s=[x for x in logs() if x['dose_time']=='20:00'][0]
    assert s['status']=='taken' and s['given_at']=='2026-11-03T13:00:00.000Z',s
    # stale form: another write happens while the sheet is open
    link.click();page.locator('[data-action=doseDetail][data-slot="2026-11-03|08:00"]').click()
    page.evaluate("meta.state.medication_logs.find(x=>x.dose_time==='08:00').note='別的分頁改了'")
    page.locator('form[data-form=doseDetail] input[value=skipped]').check()
    page.locator('form[data-form=doseDetail] button[type=submit]').click();page.wait_for_timeout(150)
    assert '已在別處變更' in page.locator('[data-form-error]').inner_text()
    assert [x for x in logs() if x['dose_time']=='08:00'][0]['status']=='taken'
    page.evaluate('close()')
    # 未確認 removes the log
    link.click();submit_detail('2026-11-03|08:00','unconfirmed')
    assert not [x for x in logs() if x['dose_time']=='08:00'],logs()
    # yesterday 20:00 given after midnight
    link.click();submit_detail('2026-11-02|20:00','taken','00:30',day='next')
    y=[x for x in logs() if x['dose_on']=='2026-11-02'][0]
    assert y['given_at']=='2026-11-02T16:30:00.000Z',y
    link.click();assert '實際給藥 11/3（二） 00:30' in page.locator('.modal').inner_text()
    # beyond 14 days / unscheduled slot cannot be edited
    err=page.evaluate("handleAction('doseDetail','daily','2026-10-10|08:00').then(()=>'',e=>e.message)")
    assert '最近 14 天' in err,err
    err=page.evaluate("handleAction('doseDetail','daily','2026-11-03|09:00').then(()=>'',e=>e.message)")
    assert '最近 14 天' in err,err
    page.evaluate('close()')
    # persisted to guest storage and survives reload of state
    stored=page.evaluate('JSON.parse(__store[STORE_KEY])')
    flat=json.dumps(stored,ensure_ascii=False)
    assert '外出未帶藥' in flat and '2026-11-02T16:30:00.000Z' in flat
    # backup validation: accepts the new fields, rejects forged ones
    base=page.evaluate("""()=>{const t={};for(const k of TABLES)t[k]=meta.state[k].map(r=>{const c={...r};delete c.owner_id;return c});return {schema:'pawdays-v2-full-backup',version:4,mode:'guest',tables:t,photos:[]}}""")
    def inspect(m): return page.evaluate("""m=>{try{inspectGuestArchive(new Map([['records.json',new TextEncoder().encode(JSON.stringify(m))]]));return ''}catch(e){return e.message}}""",m)
    ok=inspect(base);assert ok=='',ok
    for bad,msg in [({'given_at':'not-a-date'},'實際給藥'),({'given_at':'2025-01-01T00:00:00Z'},'實際給藥'),({'status':'skipped'},'實際給藥'),({'note':'x'*201},'備註')]:
        m=json.loads(json.dumps(base));row=[r for r in m['tables']['medication_logs'] if r.get('given_at')][0];row.update(bad)
        out=inspect(m);assert msg in out,(bad,out)
    assert not errors,errors
    browser.close()
print('PASS: dose detail keeps planned vs actual time, taken/skipped/unconfirmed, recorder, stale/future/out-of-range rejection, backup checks')
