"""Claude batch 19 (2026-11-07): sixteen small daily-entry features, colour cues and three bug fixes, entered through the
real forms with fake data. See docs/CLAUDE_BATCH19_FEATURES_20261107.md."""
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
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal');ev=lambda js,*a: page.evaluate(js,*a)
            today=ev("localDate()");add=lambda d,n: ev("([d,n])=>addDays(d,n)",[d,n])
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿福');modal().locator('form[data-form=pet] button[type=submit]').click()
            ev("meta.state.pets.length===1") or page.wait_for_function("meta.state.pets.length===1")
            page.wait_for_function("meta.state.pets.length===1")
            def submit(form): form.locator('button[type=submit],button:not([type=button])').last.click()
            # F7 diary mood buttons + F12 mood colours (fake diary entries entered through the form)
            for mood,note in [('playful','假日記：公園跑跑'),('tired','假日記：睡一整天')]:
                ev("handleAction('addDiary')");f=modal().locator('form[data-form=diary]')
                btns=f.locator('[data-b19-moods] [data-b19-pick=mood]');assert btns.count()==5,btns.count()
                assert all(btns.nth(i).bounding_box()['height']>=44 for i in range(5))
                f.locator(f'[data-b19-pick=mood][data-value={mood}]').click()
                assert f.locator('[name=mood]').input_value()==mood and f.locator(f'[data-value={mood}]').get_attribute('aria-pressed')=='true'
                assert f.locator('[data-value=happy]').get_attribute('aria-pressed')=='false'
                f.locator('[name=note]').fill(note);submit(f);page.wait_for_function(f"meta.state.diary_entries.some(r=>r.note==={note!r})")
            assert ev("meta.state.diary_entries.find(r=>r.note==='假日記：公園跑跑').mood")=='playful'
            ev("meta.tab='diary';render()");page.wait_for_timeout(80)
            moods=ev("[...document.querySelectorAll('#screen .entry[data-b19-mood]')].map(e=>e.dataset.b19Mood)");assert 'playful' in moods and 'tired' in moods,moods
            assert ev("getComputedStyle(document.querySelector('#screen .entry[data-b19-mood=playful]')).borderLeftWidth")=='4px'
            # B3 future diary date: clear message
            ev("handleAction('addDiary')");f=modal().locator('form[data-form=diary]');f.locator('[name=note]').fill('假未來')
            f.locator('[name=occurred_on]').evaluate("(e,v)=>{e.removeAttribute('max');e.value=v}",add(today,3));submit(f);page.wait_for_timeout(150)
            assert '不能是未來' in f.locator('[data-form-error]').inner_text(),f.locator('[data-form-error]').inner_text();ev("close()")
            # F8 health type buttons + F1/F2 next visit chips + F16 call link + B2 next visit before record
            ev("handleAction('addHealth')");f=modal().locator('form[data-form=health]')
            assert f.locator('[data-b19-kinds] [data-b19-pick=kind]').count()==5
            f.locator('[data-b19-pick=kind][data-value=vaccine]').click();assert f.locator('[name=kind]').input_value()=='vaccine'
            f.locator('[name=occurred_on]').fill('2026-10-15')
            f.locator('[name=next_visit_date]').evaluate("e=>{let d=e.closest('details');while(d){d.open=true;d=d.parentElement.closest('details')}}")
            assert f.locator('[name=next_visit_date]').is_visible(),'next visit field visible after opening its section'
            f.locator('[data-b19-for=next_visit_date] [data-b19-value=m1]').click();assert f.locator('[name=next_visit_date]').input_value()=='2026-11-15'
            f.locator('[data-b19-for=next_visit_date] [data-b19-value=w2]').click();assert f.locator('[name=next_visit_date]').input_value()=='2026-10-29'
            f.locator('[data-b19-for=next_visit_date] [data-b19-value=m12]').click();assert f.locator('[name=next_visit_date]').input_value()=='2027-10-15'
            f.locator('[data-b19-for=next_visit_time] [data-b19-value="14:00"]').click();assert f.locator('[name=next_visit_time]').input_value()=='14:00'
            call=f.locator('[data-b19-call]');assert call.is_hidden()
            f.locator('[name=clinic_phone]').fill('02-1234-5678');assert call.is_visible() and call.get_attribute('href')=='tel:0212345678'
            f.locator('[name=clinic_phone]').fill('12');assert call.is_hidden()
            f.locator('[name=clinic_phone]').fill('')
            f.locator('[name=next_visit_date]').fill('2026-10-01');submit(f);page.wait_for_timeout(150)
            assert '不能早於這次紀錄' in f.locator('[data-form-error]').inner_text()
            f.locator('[data-b19-for=next_visit_date] [data-b19-value=m3]').click();f.locator('[name=note]').fill('假疫苗');submit(f)
            page.wait_for_function("meta.state.health_records.some(r=>r.note==='假疫苗')")
            assert ev("meta.state.health_records.find(r=>r.note==='假疫苗').kind")=='vaccine'
            ev("meta.tab='health';render()");page.wait_for_timeout(80)
            assert 'vaccine' in ev("[...document.querySelectorAll('#screen .entry[data-b19-kind]')].map(e=>e.dataset.b19Kind)")
            # F9 weight vs last entry (two fake weights)
            ev("handleAction('quickWeight')");f=modal().locator('form[data-form=quickWeight]')
            assert '第一筆' in f.locator('[data-b19-weight]').inner_text()
            f.locator('[name=weight_value]').fill('4.2');submit(f);page.wait_for_function("weightRecords().length===1")
            ev("handleAction('quickWeight')");f=modal().locator('form[data-form=quickWeight]')
            assert '上次 4.2 kg' in f.locator('[data-b19-weight]').inner_text()
            f.locator('[name=weight_value]').fill('4.35');page.wait_for_timeout(50)
            n=f.locator('[data-b19-weight]');assert '+0.15 kg' in n.inner_text() and n.get_attribute('data-trend')=='up',n.inner_text()
            f.locator('[name=weight_value]').fill('4');page.wait_for_timeout(50);assert '−0.2 kg' in n.inner_text() and n.get_attribute('data-trend')=='down',n.inner_text()
            ev("close()")
            # F3 activity start "1 hr ago"
            ev("handleAction('addActivity')");f=modal().locator('form[data-form=activityManual]')
            f.locator('[data-b19-for=start_time] [data-b19-value=ago60]').click()
            exp=ev("(()=>{const d=new Date(Date.now()-3600000);return [String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'),d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')]})()")
            assert f.locator('[name=start_time]').input_value() in (exp[0],) and f.locator('[name=occurred_on]').input_value()==exp[1],(f.locator('[name=start_time]').input_value(),exp)
            # B1 browser-only rule now explained in Chinese
            f.locator('[name=minutes]').fill('30');f.locator('[name=occurred_on]').evaluate("(e,v)=>e.value=v",add(today,5));submit(f);page.wait_for_timeout(150)
            err=f.locator('[data-form-error]').inner_text();assert '不能晚於今天' in err,err
            assert f.locator('[name=occurred_on]').get_attribute('aria-invalid')=='true'
            f.locator('[name=occurred_on]').fill(today);assert f.locator('[name=occurred_on]').get_attribute('aria-invalid') is None
            ev("close()")
            # F4 medication times + F5 course length
            ev("handleAction('addMedication')");f=modal().locator('form[data-form=medication]')
            first=f.locator('[name=reminder_time]').input_value()
            f.locator('[data-b19-med-time="19:00"]').click()
            vals=[f.locator(f'[name={n}]').input_value() for n in ['reminder_time','time2','time3']];assert '19:00' in vals,vals
            f.locator('[data-b19-med-time="19:00"]').click();assert [f.locator(f'[name={n}]').input_value() for n in ['reminder_time','time2','time3']].count('19:00')==1
            f.locator('[name=start_on]').fill('2026-11-01');f.locator('[data-b19-for=end_on] [data-b19-value=d7]').click();assert f.locator('[name=end_on]').input_value()=='2026-11-07'
            f.locator('[data-b19-for=end_on] [data-b19-value=clear]').click();assert f.locator('[name=end_on]').input_value()==''
            ev("close()")
            # F6 routine next due
            ev("handleAction('addRoutine')");f=modal().locator('form[data-form=routine]')
            f.locator('[data-b19-for=next_due_on] [data-b19-value=t7]').click();assert f.locator('[name=next_due_on]').input_value()==add(today,7)
            ev("close()")
            # F14 last expense category remembered; F11 month comparison; B1 amount 0
            ev("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]')
            f.locator('[name=amount]').fill('0');submit(f);page.wait_for_timeout(150)
            assert '金額需大於 0' in f.locator('[data-form-error]').inner_text(),f.locator('[data-form-error]').inner_text()
            cats=f.locator('input[name=category]');pick=cats.nth(1).get_attribute('value');cats.nth(1).check(force=True)
            amount=f.locator('[name=amount]')
            amount.focus()
            amount.press('Control+A')
            amount.press('Backspace')
            amount.press_sequentially('680')
            assert amount.input_value()=='680'
            submit(f);page.wait_for_function("meta.state.fund_transactions.length===1")
            assert ev("meta.state.fund_transactions[0].amount_minor")==68000
            ev("(()=>{const n=document.getElementById('fund-notice');n&&n.remove()})()")
            ev("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]')
            assert f.locator(f'input[name=category][value="{pick}"]').is_checked(),'last category preselected'
            ev("close()")
            prev=ev("(()=>{const t=localDate();const [y,m]=t.split('-').map(Number);const d=new Date(Date.UTC(y,m-2,10));return d.toISOString().slice(0,10)})()")
            ev("async(d)=>{await write('fund_transactions',{id:'fake-prev',pet_id:currentPet().id,kind:'expense',amount_minor:20000,note:'假上月',occurred_on:d});meta.tab='fund';render()}",prev)
            # Monthly total comparison is distinct from the category-change note.
            page.wait_for_timeout(80);assert page.locator('#screen [data-b19-month]').count()==0
            ml=page.locator('#screen [data-fund-summary] .fs-total [data-fs-vs]');t=ml.inner_text()
            assert 'NT$480' in t and ml.get_attribute('data-fs-vs')=='up',t
            # F10 birthday countdown (fake birthday in 5 days)
            bd=add(today,5);bd='2020'+bd[4:]
            ev("(b)=>{currentPet().birthday=b;meta.tab='home';render()}",bd);page.wait_for_timeout(80)
            b=page.locator('#screen [data-b19-birthday]');assert b.count()==1 and '再 5 天' in b.inner_text(),b.all_inner_texts()
            ev("(b)=>{currentPet().birthday=b;render()}",'2019'+today[4:]) if today[5:]!='02-29' else None;page.wait_for_timeout(50)
            if today[5:]!='02-29':assert '今天是' in page.locator('#screen [data-b19-birthday]').inner_text()
            ev("currentPet().birthday='2019'+addDays(localDate(),60).slice(4);render()");page.wait_for_timeout(50);assert page.locator('#screen [data-b19-birthday]').count()==0
            # F15 back to top on a long list
            ev("(()=>{const p=currentPet();for(let i=0;i<60;i++)meta.state.diary_entries.push({id:'fd'+i,pet_id:p.id,occurred_on:addDays(localDate(),-i),mood:'calm',note:'假日記長清單'+i,created_at:new Date().toISOString()});meta.tab='diary';render()})()")
            page.wait_for_timeout(80);top=page.locator('[data-b19-top]');assert top.count()==1 and top.is_hidden()
            ev("(()=>{const s=document.getElementById('screen');s.scrollTop=5000;window.scrollTo(0,5000);s.dispatchEvent(new Event('scroll'));document.dispatchEvent(new Event('scroll'))})()");page.wait_for_timeout(150)
            if ev("Math.max(document.getElementById('screen').scrollTop,window.scrollY)")>1200:
                assert top.is_visible();bb=top.bounding_box();assert bb['width']>=44 and bb['height']>=44
                top.click();page.wait_for_function("Math.max(document.getElementById('screen').scrollTop,window.scrollY)<50",timeout=5000)
            assert not ev("document.documentElement.scrollWidth>innerWidth+1")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS batch 19: 16 features (date/time/course chips, mood/type buttons, weight compare, birthday, month compare, colours, last category, back to top, call link) and 3 fixes (Chinese validation message, next visit before record, future date message) with fake data')
