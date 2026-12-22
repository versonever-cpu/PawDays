"""Owner feedback 2026-10-28: diet must be recorded in one sheet (several items, one save), and today's meds need a reminder button."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('一次記錄貓');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate('pdHomeShowAll()')  # 11/24 20:10: home shows three sections by default; this test uses the other blocks
    rows=lambda: page.evaluate('meta.state.health_observations')
    page.locator('[data-action=observationGroup][data-id=diet]').click()
    form=page.locator('form[data-form=observationBatch]')
    assert form.locator('[data-batch-row]').count()==6  # water, dry, wet, snack, 🌿 supplement (Claude s28), other
    btn=page.locator('[data-batch-submit]')
    assert btn.inner_text()=='儲存（尚未選擇）'
    # empty save is rejected with message, nothing written, sheet stays
    btn.click();page.wait_for_timeout(200);assert len(rows())==0 and form.count()==1
    chip=lambda row,val: page.locator('[data-batch-row='+row+'] label:has([value='+val+'])')
    chip('water','less').click();chip('dry','finished').click();chip('wet','left').click();chip('snack','refused').click()
    # tap again clears the item
    chip('snack','refused').click();assert '零食' not in btn.inner_text()
    assert btn.inner_text()=='儲存 3 項：喝水、乾糧、罐頭',btn.inner_text()
    page.locator('[data-batch-row=wet] summary').click();page.locator('[name=amt_wet]').fill('40');page.evaluate('document.activeElement?.blur()')
    # custom food requires a name
    chip('other','finished').click()
    page.locator('[name=food_other]').fill('雞胸肉');page.evaluate('document.activeElement?.blur()')
    # The rejected save's message fades out after about 2 s. Save only once it is gone, so the new one always starts from hidden:
    # while it fades in, innerText is '' although the message is already there (this used to depend on how fast the machine was).
    page.wait_for_function("(()=>{const n=document.getElementById('toast');return !n.classList.contains('show')&&getComputedStyle(n).visibility==='hidden'})()")
    btn.click();form.wait_for(state='detached')
    r=rows();assert len(r)==4,r
    foods=sorted(x['food_type'] for x in r if x['kind']=='appetite');assert foods==['乾糧','罐頭','雞胸肉'],foods
    assert len({x['occurred_at'] for x in r})==1, 'one shared event time'
    wet=[x for x in r if x['food_type']=='罐頭'][0];assert wet['amount']==40 and wet['unit']=='g' and wet['status']=='left'
    toast=page.evaluate("(()=>{const n=document.getElementById('toast');return [n.textContent,n.classList.contains('show')]})()")
    assert toast==['已記錄 4 項：喝水、乾糧、罐頭、雞胸肉',True],toast
    # what the owner sees is the save notice with its undo button (the message above steps aside for it): really on screen, not covered
    seen=page.wait_for_function("""(()=>{const n=document.querySelector('.observation-saved'),b=n?.querySelector('[data-action=observationUndo]');if(!b||getComputedStyle(n).opacity!=='1')return false;
      const r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))&&n.innerText})()""",timeout=3000).json_value()
    assert '喝水、乾糧、罐頭、雞胸肉 已記錄' in seen and '復原這次 4 項' in seen,seen
    # undo removes the whole batch
    page.locator('[data-action=observationUndo]').click();page.wait_for_timeout(200);assert len(rows())==0
    page.locator('[data-action=observationGroup][data-id=diet]').click();chip('other','left').click();page.locator('[data-batch-submit]').click();form.wait_for(state='detached')
    assert [x['food_type'] for x in rows()]==['其他食物'],rows()
    page.locator('[data-action=observationUndo]').click();page.wait_for_timeout(200);assert len(rows())==0
    # repeat: record again then reopen and bring previous statuses
    page.locator('[data-action=observationGroup][data-id=diet]').click();chip('dry','left').click();page.locator('[data-batch-submit]').click();form.wait_for(state='detached')
    page.locator('[data-action=observationGroup][data-id=diet]').click();page.locator('[data-action=observationBatchRepeat]').click()
    assert page.locator('[data-batch-row=dry] input[value=left]').is_checked() and not page.locator('[data-batch-row=wet] input:checked').count()
    assert '乾糧（剩一些）' in page.locator('[data-observation-feedback]').inner_text()
    page.evaluate('close()')
    # elimination is also one sheet
    page.locator('[data-action=observationGroup][data-id=elimination]').click()
    chip('stool','soft').click();page.locator('[data-batch-row=stool] summary').click();page.locator('[name=cnt_stool]').fill('2');page.locator('[name=place_stool]').select_option('貓砂盆')
    chip('urine','usual').click();page.evaluate('document.activeElement?.blur()');page.locator('[data-batch-submit]').click();form.wait_for(state='detached')
    st=[x for x in rows() if x['kind']=='stool'][0];assert st['event_count']==2 and st['note']=='排泄地點：貓砂盆',st
    # no horizontal overflow at phone width
    page.locator('[data-action=observationGroup][data-id=diet]').click()
    assert page.evaluate('document.querySelector(".modal").scrollWidth<=document.querySelector(".modal").clientWidth+1')
    page.evaluate('close()')
    # today's medication reminder button
    page.evaluate("""()=>{const p=currentPet();meta.state.medications.push({id:'m1',pet_id:p.id,name:'心臟藥',dose:'',instructions:'',active:true,reminder_time:'20:00',repeat_kind:'daily',repeat_interval:1,dose_times:['20:00'],alarm_offsets:[0],created_at:new Date().toISOString()});saveGuest();render()}""")
    assert page.locator('[data-action=medReminders]').count()>=1
    page.evaluate("""()=>{const p=currentPet();meta.state.medications.push({id:'m2',pet_id:p.id,name:'關節保健',dose:'1 顆',instructions:'',active:true,reminder_time:'08:00',repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],alarm_offsets:[10],created_at:new Date().toISOString()});saveGuest();render()}""")
    page.locator('[data-action=medReminders]').first.click()
    assert page.locator('.modal [data-action=medReminderEdit]').count()==2
    page.locator('.modal [data-action=medReminderEdit]').first.click()
    assert page.locator('form[data-form=medicationEdit] [name=name]').input_value() in ('心臟藥','關節保健') and page.locator('form[data-form=medicationEdit] [name=alarm]').count()==1
    page.evaluate('close()')
    # Optional notes: fund and health records save without typing a note.
    page.evaluate("handleAction('fundExpense')");page.locator('form[data-form=fund] [name=amount]').fill('5846');page.locator('form[data-form=fund] button:not([type=button])').first.click();page.locator('form[data-form=fund]').wait_for(state='detached')
    assert page.evaluate('meta.state.fund_transactions[0].note')=='分類：醫療'
    page.evaluate("handleAction('addHealth')");page.locator('form[data-form=health] [name=kind]').select_option('vaccine');page.locator('form[data-form=health] button:not([type=button])').first.click();page.locator('form[data-form=health]').wait_for(state='detached')
    assert page.evaluate('meta.state.health_records[0].note')=='疫苗'
    page.evaluate("handleAction('addDiary')");page.locator('form[data-form=diary] button[type=submit]').click();page.locator('form[data-form=diary]').wait_for(state='detached')
    assert page.evaluate('meta.state.diary_entries[0].note')=='今天很開心'
    page.evaluate("handleAction('addActivity')");page.locator('[data-action=pickMinutes][data-id="45"]').click();assert page.locator('form[data-form=activityManual] [name=minutes]').input_value()=='45';page.evaluate('close()')
    # Humane medication labels
    page.locator('.tabbar [data-tab=health]').click();t=page.locator('#screen').inner_text()
    assert '⏰ 提醒' in t and '待吃藥' in t and '完成打卡' not in t and '加入行事曆' not in t
    assert not errors,errors
    browser.close()
print('PASS: one-sheet diet/elimination batch, toggle-off, custom food, shared time, batch undo, repeat, med reminder entry')
