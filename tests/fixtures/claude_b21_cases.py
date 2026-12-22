"""Claude batch 21 (2026-11-09): faster observation entry and vet pack comparison, from the competitor / community
follow-up. Fake data only, typed through the real observation, batch, vet pack and lost-poster forms.
See docs/CLAUDE_BATCH21_COMPETITOR_FOLLOWUP_20261109.md."""
from pathlib import Path
import os, shutil, tempfile, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
sys.path.insert(0,str(ROOT/'tests'));from observation_ui import open_observation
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
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿布');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            def tall(loc):
                for i in range(loc.count()):
                    b=loc.nth(i).bounding_box();assert b and b['height']>=44 and b['width']>=44,(loc.nth(i).inner_text(),b)
            def done():
                if page.locator('.modal').count():ev("close()")
                if page.locator('[data-action=discardDraft]').count():page.locator('[data-action=discardDraft]').click()
            def save(f):
                n=ev("meta.state.health_observations.length");f.locator('button[type=submit]').click();page.wait_for_function(f"meta.state.health_observations.length>{n}");done()
            ev("meta.tab='health';render()")
            # ---- previous week (fake): stool once 9 days ago, water 120 mL 8 days ago
            for kind,status,day,extra in [('stool','formed',add(today,-9),('event_count','1')),('water','usual',add(today,-8),('amount','120'))]:
                open_observation(page,kind);f=page.locator('form[data-form=observation]')
                f.locator('input[name=status][value='+status+']').check();f.locator('[name=occurred_on]').fill(day);f.locator('[name='+extra[0]+']').fill(extra[1]);save(f)
            # ---- F1 F2 F3 F4 F8 vomit through the single form
            open_observation(page,'vomit');f=page.locator('form[data-form=observation]')
            assert f.locator('[name=severity] option').all_inner_texts()==['未分類','輕微','中等','嚴重','不確定']
            assert f.locator('[name=vomit_meal] option').count()==5
            f.locator('input[name=status][value=happened]').check()
            f.locator('[name=vomit_appearance]').select_option('吐黃水');f.locator('[name=severity]').select_option('中等');f.locator('[name=vomit_meal]').select_option('空腹時')
            # B3: the batch-15 count row appears once even with the new chip rows around it
            assert f.locator('[data-quick-for=event_count]').count()==1 and f.locator('[data-quick-for=amount]').count()==0
            f.locator('[data-quick-for=event_count] [data-quick-set="2"]').click();assert f.locator('[name=event_count]').input_value()=='2'
            causes=f.locator('[data-b21-cause]');assert causes.count()==7;tall(causes)
            f.locator('[data-b21-cause="換飼料"]').click();f.locator('[data-b21-cause="新零食"]').click();f.locator('[data-b21-cause="吃到草"]').click();f.locator('[data-b21-cause="吃到草"]').click()
            assert f.locator('[data-b21-cause="換飼料"]').get_attribute('aria-pressed')=='true' and f.locator('[data-b21-cause="吃到草"]').get_attribute('aria-pressed')=='false'
            f.locator('#observation-note').press('End');f.locator('#observation-note').type('\n假備註：早上吐在客廳')
            timer=f.locator('[data-b21-timer]');tall(timer);timer.click();page.wait_for_timeout(1300);assert '結束計時' in timer.inner_text()
            timer.click();note=f.locator('#observation-note').input_value()
            assert note.startswith('可能相關：換飼料、新零食\n假備註：早上吐在客廳\n持續約 '),note
            # F5 time pick: 30 minutes ago (date follows across midnight)
            f.locator('[data-b21-ago="30"]').click();exp=ev("(()=>{const d=new Date(Date.now()-30*60000);return [localDate(d),String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')]})()")
            assert [f.locator('[name=occurred_on]').input_value(),f.locator('[name=event_time]').input_value()]==exp
            tall(f.locator('[data-b21-ago]'))
            # In the first half hour of the day "30 minutes ago" is yesterday, which is what the pick must do (asserted above).
            # The cases below are about a vomit logged today, so in that window put this entry back on today at 00:00.
            # (CI ran at 00:02 UTC on 11/10 and the "today" line was rightly missing; the test, not the app, was wrong.)
            if exp[0]!=today:f.locator('[name=occurred_on]').fill(today);f.locator('[name=event_time]').fill('00:00')
            save(f)
            r=ev("meta.state.health_observations.find(r=>r.kind==='vomit')")
            assert r['event_count']==2 and r['note'].startswith('嘔吐外觀：吐黃水\n和進食的關係：空腹時\n主人感覺的程度：中等\n可能相關：換飼料、新零食'),r['note']
            # edit form reads the stored headers back into the selects (no data model change)
            ev("id=>observationForm('vomit',id)",r['id']);f=page.locator('form[data-form=observation]')
            assert f.locator('[name=severity]').input_value()=='中等' and f.locator('[name=vomit_meal]').input_value()=='空腹時'
            assert f.locator('#observation-note').input_value().startswith('可能相關：換飼料、新零食') and modal().locator('[data-b21-today]').count()==0
            done()
            # ---- F6 today line on the next vomit sheet
            open_observation(page,'vomit');f=page.locator('form[data-form=observation]')
            line=modal().locator('[data-b21-today]');assert line.count()==1 and '嘔吐 1 筆：' in line.inner_text(),line.all_inner_texts()
            done()
            # ---- F7 F12 common amounts + live average (water)
            open_observation(page,'water');f=page.locator('form[data-form=observation]')
            f.locator('input[name=status][value=usual]').check();f.locator('[name=amount]').fill('180');save(f)
            open_observation(page,'water');f=page.locator('form[data-form=observation]')
            chips=f.locator('[data-b21-amount]');assert chips.all_inner_texts()==['180 mL','120 mL'],chips.all_inner_texts();tall(chips)
            assert '近 7 天有填份量的 1 天，平均每天 180 mL' in f.locator('[data-b21-hint]').inner_text()
            chips.first.click();assert f.locator('[name=amount]').input_value()=='180'
            assert '這次 180 mL' in f.locator('[data-b21-hint]').inner_text()
            f.locator('input[name=status][value=less]').check();f.locator('[name=amount]').fill('60');save(f)
            # ---- F9 batch: 都和平常一樣 + severity in batch + B2 summary wording
            ev("handleAction('observationGroup','elimination')");f=page.locator('form[data-form=observationBatch]')
            u=f.locator('[data-b21-usual]');assert u.count()==1;tall(u);u.click()
            assert f.locator('input[name=st_stool][value=formed]').is_checked() and f.locator('input[name=st_urine][value=usual]').is_checked()
            f.locator('[data-batch-row=stool] details.batch-more summary').click();f.locator('[name=severity_stool]').select_option('輕微')
            assert f.locator('[data-quick-for=cnt_stool]').count()==1 and f.locator('[data-quick-for=cnt_urine]').count()==1
            n=ev("meta.state.health_observations.length");f.locator('[data-batch-save], .batch-savebar button').first.click()
            page.wait_for_function(f"meta.state.health_observations.length>={n+2}");done()
            assert ev("meta.state.health_observations.some(r=>r.kind==='stool'&&r.status==='formed'&&r.occurred_on===localDate()&&r.note.startsWith('主人感覺的程度：輕微'))")
            ev("handleAction('observationGroup','vomit')");f=page.locator('form[data-form=observationBatch]')
            assert '外觀' not in f.locator('[data-batch-row=energy] details.batch-more summary').inner_text()
            assert '嘔吐 1 筆' in f.locator('[data-b21-today]').inner_text()
            done()
            # ---- F10 F11 vet pack comparison and averages, F1 severity in day lines
            ev("handleAction('vetSummary')");page.wait_for_selector('#care-handoff-text')
            text=page.locator('#care-handoff-text').input_value()
            pf,pt=add(today,-13),add(today,-7);md=lambda d: ev("d=>shortMd(d)",d);wd=lambda d: ev("d=>'週'+WEEKDAY_LABELS[isoWeekday(d)-1]+' '+shortMd(d)",d)
            assert '• 便便（7 天中 1 天有記錄）\n　比前 7 天（'+md(pf)+'–'+md(pt)+'）：有記錄 1 → 1 天\n' in text,text
            assert '　有填份量的 1 天，平均每天 240 mL（前 7 天 120 mL）' in text,text
            assert '（有嘔吐）2 次、吐黃水、空腹時、程度中等' in text,text
            # F8 start date from records: earliest unusual record in 14 days (today's vomit, 30 minutes ago)
            sc=modal().locator('[data-b21-since]');assert sc.count()==1 and sc.inner_text()=='依紀錄：'+wd(today)+'（嘔吐 有嘔吐）',sc.all_inner_texts();tall(sc)
            sc.click();assert '• 從什麼時候開始：'+wd(today)+'（今天第一次：嘔吐 有嘔吐）' in page.locator('#care-handoff-text').input_value()
            # F14 questions, F13 large text
            q=modal().locator('[data-b21-question]');assert q.count()==5;tall(q)
            q.nth(3).click();q.nth(3).click();t2=page.locator('#care-handoff-text').input_value()
            assert t2.count('• 下次回診要帶什麼（例如便便或尿液樣本）？')==1
            lines=t2.split('\n');i=lines.index('【想問獸醫的問題】');assert lines[i+5]=='• 下次回診要帶什麼（例如便便或尿液樣本）？',lines[i:i+7]
            big=modal().locator('[data-b21-big]');tall(big);big.click();v=page.locator('[data-b21-big-view]');assert v.count()==1
            fs=v.locator('.b21-big-text').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)");assert fs>=22
            assert '下次回診要帶什麼' in v.inner_text();tall(v.locator('[data-b21-big-close]'))
            page.keyboard.press('Escape');assert page.locator('[data-b21-big-view]').count()==0 and page.locator('#care-handoff-text').count()==1,'Esc closes only the large view'
            big.click();page.locator('[data-b21-big-close]').click();assert page.locator('[data-b21-big-view]').count()==0
            ev("close()");done()
            # ---- F15 poster reward picks
            ev("handleAction('lostPoster')");f=modal().locator('form[data-form=lostPoster]')
            rw=f.locator('[data-b21-reward]');assert rw.count()==3;tall(rw);rw.nth(1).click();assert f.locator('[name=lost_reward]').input_value()=='感激不盡'
            done()
            # ---- F16 + B1 English mode: new fields and batch-20 picks are English and still work
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
            open_observation(page,'vomit');f=page.locator('form[data-form=observation]')
            assert 'Mild' in f.locator('[name=severity]').inner_text() and 'Empty stomach' in f.locator('[name=vomit_meal]').inner_text()
            assert f.locator('[data-b21-cause="New food"]').count()==1 and 'Already today' in modal().locator('[data-b21-today]').inner_text()
            done()
            ev("handleAction('vetSummary')");page.wait_for_selector('#care-handoff-text')
            w=modal().locator('[data-b20-vet=word]');assert 'Vomiting' in w.all_inner_texts(),w.all_inner_texts()
            before=page.locator('#care-handoff-text').input_value();modal().locator('[data-b20-vet=word][data-value=Vomiting]').click()
            after=page.locator('#care-handoff-text').input_value();assert after!=before and 'Vomiting' in after,(before[:400],after[:400])
            ev("close()");done()
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
            # nothing scrolls sideways at phone width; no page errors
            for v in ["handleAction('vetSummary')","handleAction('observationGroup','vomit')"]:
                ev(v);page.wait_for_timeout(150);assert ev("document.documentElement.scrollWidth<=innerWidth+1"),v;done()
            assert not errors,errors
            print('claude batch 21 cases ok')
            browser.close()
    finally:
        srv.shutdown()
