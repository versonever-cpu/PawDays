"""PD-05 history: date/hour filtering and per-item/per-unit daily totals.
Synthetic guest records only; no Supabase calls and no real pet data.
"""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-30T10:30:00+08:00')
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content((ROOT/'index.html').read_text())
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {
      window.__store={};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});
      window.PAWDAYS_CONFIG={};
    }""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('測試觀察貓')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""() => {
      const a=currentPet();
      meta.state.pets.push({...a,id:'observer-other-pet',name:'不相關毛孩'});
      const rows=[
        ['w1',a.id,'2026-10-30','08:00','water','usual',150,'mL',null,'', ''],
        ['w2',a.id,'2026-10-30','08:20','water','usual',50,'mL',null,'', ''],
        ['dry',a.id,'2026-10-30','09:00','appetite','finished',30,'g',null,'乾糧',''],
        ['wet',a.id,'2026-10-30','10:00','appetite','finished',70,'g',null,'罐頭',''],
        ['unknown',a.id,'2026-10-30','09:30','appetite','unknown',null,null,null,'乾糧','未知量'],
        ['pee',a.id,'2026-10-30','08:15','urine','usual',null,null,2,'',''],
        ['previous',a.id,'2026-10-29','08:00','water','usual',999,'mL',null,'',''],
        ['private','observer-other-pet','2026-10-30','08:00','water','usual',777,'mL',null,'','私有項']
      ];
      meta.state.health_observations.push(...rows.map(([id,pet_id,day,time,kind,status,amount,unit,event_count,food_type,note])=>({
        id,pet_id,kind,status,amount,unit,event_count,food_type,note,revision:1,
        occurred_on:day,occurred_at:day+'T'+time+':00+08:00',utc_offset_minutes:480
      })));
      meta.tab='health';render();
    }""")
    history=page.locator('.observation-history')
    assert '符合條件 7 筆' in history.inner_text()
    page.locator('[data-action=observationHistoryMode][data-id=day]').click()
    assert history.locator('[data-obs-day="2026-10-30"]').count()==1
    assert history.locator('[data-action=editObservation]').count()==6
    totals=history.locator('[data-observation-total]').all_inner_texts()
    assert any('喝水：200 mL' in s for s in totals),totals
    assert any('食慾 · 乾糧：30 g' in s for s in totals),totals
    assert any('食慾 · 罐頭：70 g' in s for s in totals),totals
    assert any('尿尿：2 次' in s for s in totals),totals
    assert not any('999' in s or '777' in s for s in totals),totals
    assert all('未知' not in s for s in totals),totals
    # Hour grouping is by the event's original time zone, not the device's clock.
    page.locator('[data-action=observationHistoryMode][data-id=hour]').click()
    assert history.locator('[data-obs-hour="08"]').count()==1
    history.locator('[data-observation-hour]').select_option('08')
    assert '符合條件 3 筆' in history.inner_text()
    assert history.locator('[data-obs-hour="09"]').count()==0
    assert history.locator('[data-action=editObservation]').count()==3
    history.locator('[data-observation-hour]').select_option('')
    assert history.locator('[data-obs-hour="09"]').count()==1
    history.locator('[data-observation-date]').fill('2026-10-29')
    assert '符合條件 1 筆' in history.inner_text()
    assert history.locator('[data-action=editObservation]').count()==1
    assert '999 mL' in history.inner_text()
    # Changing pet must reset date/hour/pagination; no other animal's rows leak.
    page.evaluate("""() => {meta.currentPet='observer-other-pet';render()}""")
    assert page.evaluate('meta.observationHistoryMode')=='all'
    assert '符合條件 1 筆' in history.inner_text()
    assert '私有項' in history.inner_text()
    page.evaluate("""() => {meta.currentPet=meta.state.pets[0].id;render()}""")
    assert '符合條件 7 筆' in history.inner_text()
    assert not errors,errors
    browser.close()
print('PASS: day/hour history, original time offset, distinct totals, unknown exclusion and pet scope')
