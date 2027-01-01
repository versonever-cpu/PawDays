from observation_ui import open_observation
"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
from datetime import datetime, timezone
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    # This test compares same-day calendar rows across multiple edits.
    page.clock.set_fixed_time(datetime(2026,11,24,4,tzinfo=timezone.utc))
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    def rows():return page.evaluate("activeRecords('health_observations')")
    def saved_rows():return page.evaluate('meta.state.health_observations')
    def begin(kind,status):
        open_observation(page,kind)
        page.locator('input[name=status][value='+status+']').check()
    def save():page.locator('form[data-form=observation] button[type=submit]').click()
    def close():
        page.locator('.modal [data-action=close]').first.click()
        if page.locator('[data-action=discardDraft]').count():page.locator('[data-action=discardDraft]').click()
    assert page.locator('.daily-observations>.observation-grid>button').count()==4  # 11/24 今日快記 2×2: 3 observation groups + 體重; 梳理 moved to 更多／＋記一筆
    assert '今天已有填報 0 / 6' in page.locator('.daily-observations').inner_text()
    open_observation(page,'appetite')
    assert page.locator('[name=status]:checked').count()==0 # No default normal value.
    page.locator('[name=status][value=left]').check();page.locator('[name=food_type]').fill('罐頭')
    page.locator('[name=amount]').fill('35.25');page.locator('[name=note]').fill('剩一點');save()
    first=rows()[0]
    assert first['amount']==35.25 and first['unit']=='g' and first['food_type']=='罐頭'
    assert first['utc_offset_minutes']==480 and first['recorded_by'] is None
    assert page.locator('.observation-saved').count()==1
    begin('appetite','unknown');page.locator('[data-action=observationRepeat]').click()
    assert page.locator('[name=amount]').input_value()=='35.25' and not page.locator('[name=amount]').is_disabled()
    assert page.locator('[name=food_type]').input_value()=='罐頭';close()
    page.locator('[data-action=observationUndo]').click();assert rows()==[]
    begin('water','unknown');assert page.locator('[name=amount]').is_disabled();save()
    assert rows()[0]['amount'] is None and rows()[0]['event_count'] is None
    begin('stool','formed');page.locator('[name=event_count]').fill('2');save()
    begin('stool','soft');page.locator('[name=event_count]').fill('1');save()
    assert len([r for r in rows() if r['kind']=='stool'])==2
    begin('urine','none');assert page.locator('[name=event_count]').is_disabled();save()
    assert rows()[-1]['event_count']==0
    begin('vomit','happened');page.locator('[name=event_count]').fill('3');page.locator('[name=note]').fill('午餐後');save()
    begin('energy','tired');save()
    begin('appetite','finished');page.locator('[name=food_type]').fill('乾糧');save()
    assert rows()[-1]['amount'] is None # Optional quantity is not 0.
    assert '今天已有填報 6 / 6' in page.locator('.daily-observations').inner_text()
    # Repeat content never carries the old event date/time into a new event.
    begin('appetite','finished');page.locator('[name=occurred_on]').fill('2026-01-02')
    page.locator('[name=event_time]').fill('10:15');page.locator('[data-action=observationRepeat]').click()
    assert page.locator('[name=occurred_on]').input_value()=='2026-01-02'
    assert page.locator('[name=event_time]').input_value()=='10:15';save()
    assert rows()[-1]['occurred_on']=='2026-01-02'
    begin('water','usual');page.locator('[name=amount]').fill('20');save()
    # Actual form error feedback preserves input and existing rows on storage failure.
    begin('energy','lively');before=len(rows());page.locator('[name=note]').fill('保留輸入')
    page.evaluate("()=>{localStorage.setItem=()=>{throw Error('quota')}}");save()
    assert len(rows())==before and page.locator('[name=note]').input_value()=='保留輸入'
    assert '未能儲存' in page.locator('[data-observation-feedback]').inner_text()
    page.evaluate('()=>{localStorage.setItem=(k,v)=>__store[k]=v}');save();assert len(rows())==before+1
    # Read-back from the actual saved snapshot, not just the rendered list.
    page.evaluate('meta.state=fresh();loadGuest();render()');assert len(rows())==before+1
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('.observation-history .entry').count()==before+1
    page.locator('[data-observation-filter]').select_option('stool')
    assert page.locator('.observation-history .entry').count()==2
    page.locator('[data-observation-filter]').select_option('')
    page.locator('[data-r28-fold="obs"][aria-expanded=false]').click()
    record=rows()[-1]
    page.locator('[data-action=editObservation][data-id="'+record['id']+'"]').click()
    page.locator('[name=note]').fill('編輯成功');save()
    assert rows()[-1]['note']=='編輯成功' and rows()[-1]['revision']==2
    # A concurrent edit after opening the form must not be overwritten.
    page.locator('[data-action=editObservation][data-id="'+record['id']+'"]').click()
    page.evaluate("meta.state.health_observations.at(-1).revision++;meta.state.health_observations.at(-1).note='別處更新'")
    page.locator('[name=note]').fill('舊表單');save()
    assert rows()[-1]['note']=='別處更新' and '已被修改' in page.locator('[data-observation-feedback]').inner_text()
    close();page.evaluate('render()')
    # Cancellation and explicit withdrawal update all derived views.
    assert len(rows())==10
    page.locator('[data-action=editObservation][data-id="'+record['id']+'"]').click()
    page.locator('[data-action=observationDelete]').click()
    page.locator('form[data-form=observationDelete] [data-action=close]').click();assert len(rows())==before+1
    page.locator('[data-action=editObservation][data-id="'+record['id']+'"]').click()
    page.locator('[data-action=observationDelete]').click();page.locator('form[data-form=observationDelete] button[type=submit]').click()
    assert len(rows())==before
    withdrawn=next(r for r in saved_rows() if r['id']==record['id'])
    assert withdrawn['withdrawn_at'] and len(saved_rows())==10
    assert not page.locator('[data-action=editObservation][data-id="'+record['id']+'"]').count()
    # Summary gives coverage, explicit unknown, missing dates and same-day multiple events.
    page.locator('[data-action=vetSummary]').click();summary=page.locator('#care-handoff-text').input_value()
    assert '不確定' in summary and '沒有記錄不代表正常' in summary
    # Batch 20 (owner request): one line per day as 週幾 M/D（狀態）次數、外觀, with a per-item heading.
    assert '便便（7 天中 1 天有記錄' in summary and '（沒有排尿）' in summary and '共 0 次' in summary
    close();page.evaluate("meta.memoryDate=localDate();meta.tab='calendar';render()")
    assert page.locator('[data-action=editObservation]').count()==before-1 # One backdated row.
    # Editing a note alone preserves timestamp seconds and the original offset.
    unchanged=page.evaluate("""()=>{const original={...meta.state.health_observations[0],occurred_at:'2026-01-01T01:02:45.123Z',occurred_on:'2026-01-01',utc_offset_minutes:480};const form=document.createElement('form');form.innerHTML='<input name=occurred_on value=2026-01-01><input name=event_time value=09:02><input name=status value=unknown>';return parseObservationForm(form,{kind:'water',original}).occurred_at}""")
    assert unchanged=='2026-01-01T01:02:45.123Z'
    # Identity and pet changes invalidate the existing form context.
    page.evaluate("meta.tab='home';render()")
    begin('energy','usual');context=page.evaluate("document.querySelector('form[data-form=observation]')._observationContext.id")
    page.evaluate("meta.state.pets.push({id:'pet-other',name:'另一隻',species:'cat',joined_on:localDate()});meta.currentPet='pet-other';render()")
    save();assert len(rows())==before
    close();assert '今天已有填報 0 / 6' in page.locator('.daily-observations').inner_text()
    assert page.locator('[data-action=observationUndo]').count()==0
    # Original date, offset and clock time remain stable when the device changes zone.
    stamp=page.evaluate('meta.state.health_observations[0]')
    other=browser.new_context(timezone_id='America/New_York');p2=other.new_page()
    p2.set_content((ROOT/'index.html').read_text());p2.evaluate("window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}}})")
    p2.add_script_tag(content=(ROOT/'app.js').read_text())
    assert p2.evaluate('(r)=>observationTime(r)',stamp)==page.evaluate('(r)=>observationTime(r)',stamp)
    nonexistent=p2.evaluate("""()=>{const form=document.createElement('form');form.innerHTML='<input name=occurred_on value=2026-03-08><input name=event_time value=02:30>';try{parseObservationForm(form,{kind:'energy'});return ''}catch(e){return e.message}}""")
    assert '不存在' in nonexistent
    # Reopen this device's saved state and restore the exact row via the history UI.
    page.evaluate("meta.state=fresh();loadGuest();meta.tab='health';render()")
    page.get_by_text('已撤回的觀察（1 筆）',exact=True).click()
    restore=page.locator('[data-action=observationRestore][data-id="'+record['id']+'"]')
    page.evaluate("()=>{localStorage.setItem=()=>{throw Error('quota')}}")
    restore.click()
    assert len(rows())==9 and restore.is_visible()
    page.evaluate('localStorage.setItem=(k,v)=>__store[k]=v')
    restore.click()
    assert len(rows())==10 and not restore.count()
    restored=next(r for r in rows() if r['id']==record['id'])
    assert {k:v for k,v in restored.items() if k not in ('withdrawn_at','revision','updated_at')}=={k:v for k,v in withdrawn.items() if k not in ('withdrawn_at','revision','updated_at')}
    assert restored['withdrawn_at'] is None and restored['revision']==withdrawn['revision']+1
    page.evaluate('meta.state=fresh();loadGuest();render()')
    assert len(rows())==10 and page.locator('[data-action=observationRestore]').count()==0
    for width in (320,390):
        page.set_viewport_size({'width':width,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('H25 PASS: 10 -> 9 -> 10, canceled withdrawal, failed restore, reload, same observation')
    browser.close()
print('PASS: six observation types, empty-vs-zero, backfill/edit/withdraw, quota, summary, pet isolation and DST')
