"""Daily observation totals, food categories, one-tap repeat, and stool/urine charts."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei')
 p.clock.set_fixed_time('2026-10-29T10:00:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('紀錄貓');p.locator('form[data-form=pet] button').click()
 ev("""()=>{const id=currentPet().id;meta.state.health_observations=[
  {id:'dry',pet_id:id,kind:'appetite',status:'finished',food_type:'乾糧',amount:30,unit:'g',note:'早餐備註',occurred_on:'2026-10-28',occurred_at:'2026-10-28T00:30:00Z',utc_offset_minutes:480,event_count:null,revision:1},
  {id:'wet',pet_id:id,kind:'appetite',status:'finished',food_type:'罐頭／濕食',amount:20,unit:'g',note:'',occurred_on:'2026-10-28',occurred_at:'2026-10-28T10:15:00Z',utc_offset_minutes:480,event_count:null,revision:1},
  {id:'poop',pet_id:id,kind:'stool',status:'formed',food_type:'',amount:null,unit:null,note:'',occurred_on:'2026-10-28',occurred_at:'2026-10-28T01:00:00Z',utc_offset_minutes:480,event_count:2,revision:1},
  {id:'pee',pet_id:id,kind:'urine',status:'usual',food_type:'',amount:null,unit:null,note:'',occurred_on:'2026-10-28',occurred_at:'2026-10-28T02:00:00Z',utc_offset_minutes:480,event_count:1,revision:1},
  {id:'water',pet_id:id,kind:'water',status:'usual',food_type:'',amount:200,unit:'mL',note:'',occurred_on:'2026-10-28',occurred_at:'2026-10-28T03:00:00Z',utc_offset_minutes:480,event_count:null,revision:1},
  {id:'vomit',pet_id:id,kind:'vomit',status:'happened',food_type:'',amount:null,unit:null,note:'',occurred_on:'2026-10-28',occurred_at:'2026-10-28T04:00:00Z',utc_offset_minutes:480,event_count:1,revision:1}];
  meta.state.pets.push({id:'other',name:'另一隻',species:'cat',joined_on:localDate()});
  meta.tab='health';saveGuest();render()}""")
 p.locator('[data-action=observationBrowse][data-id=day]').click()
 day=p.locator('.day-browse summary').first.inner_text()
 assert '2026-10-28' in day and '喝水 200 mL' in day and '食慾 50 g' in day and '便便 2 次' in day and '嘔吐 1 次' in day
 assert '250' not in day and '次數 3' not in day and '次數 4' not in day
 p.locator('[data-action=observationBrowse][data-id=hour]').click()
 p.locator('[data-observation-hour]').fill('2026-10-28');p.locator('[data-observation-hour]').dispatch_event('change')
 assert p.locator('.hour-heading').count()>=2 and '08:30' in p.locator('.observation-history').inner_text()
 p.locator('[data-action=observationBrowse][data-id=list]').click()
 p.locator('[data-observation-filter]').select_option('appetite')
 p.locator('[data-action=quickLogSaveLatest]').click()
 qid=ev("quickLogs()[0].id")
 before=ev("meta.state.health_observations.filter(r=>r.pet_id===currentPet().id).length")
 ev("(id)=>Promise.all([handleAction('quickLogApply', id), handleAction('quickLogApply', id)])", qid)
 assert ev("meta.state.health_observations.filter(r=>r.pet_id===currentPet().id).length")==before+1
 p.locator('[data-action=quickLogApply]').click()
 assert ev("meta.state.health_observations.filter(r=>r.pet_id===currentPet().id).length")==before+1
 p.locator('[data-action=observationUndo]').click()
 assert ev("meta.state.health_observations.filter(r=>r.pet_id===currentPet().id).length")==before
 ev("meta.observationHourOn='2026-10-28';handleAction('choosePet','other')")
 assert ev('meta.observationHourOn') is None and p.locator('[data-action=quickLogApply]').count()==0
 ev("handleAction('choosePet', meta.state.pets[0].id)")
 p.locator('[data-action=observation]').count()
 p.locator('[data-action=observationTrends]').click()
 p.locator('[name=trend_kind]').select_option('appetite');p.locator('[name=trend_metric]').select_option('amount')
 p.locator('form[data-form=observationTrends] button[type=submit]').click()
 food=p.locator('.food-breakdown').inner_text()
 assert '乾糧' in food and '濕食／罐頭' in food and '30 g' in food and '20 g' in food
 ev("OBSERVATIONS.appetite.unit='公克';meta.state.health_observations.forEach(r=>{if(r.kind==='appetite')r.unit='公克'});openObservationTrends('2026-10-23',localDate(),'appetite','amount')")
 assert '公克' in p.locator('.food-breakdown').inner_text() and ' g' not in p.locator('.food-breakdown').inner_text().replace('公克','')
 ev('close()')
 p.locator('[data-action=observationTrendPreset][data-id=stool]').click()
 assert '每一格是那一天已填次數的加總' in p.locator('.modal').inner_text()
 ev('close()')
 p.locator('[data-action=observationTrendPreset][data-id=urine]').click()
 assert p.locator('[name=trend_kind]').input_value()=='urine' and p.locator('[name=trend_metric]').input_value()=='events'
 ev('close()')
 p.locator('.tabbar [data-tab=diary]').click();p.locator('[data-action=recordSearch]').click()
 p.locator('[name=query]').fill('早餐備註');p.locator('form[data-form=recordSearch] button').click()
 assert '早餐備註' in p.locator('#record-search-results').inner_text()
 # Food dropdown fills the free-text name without removing custom text support.
 ev('close()');ev("OBSERVATIONS.appetite.unit='g';meta.state.health_observations.forEach(r=>{if(r.kind==='appetite')r.unit='g'});meta.tab='health';render()")
 ev("handleAction('observation','appetite')")
 p.locator('[name=food_form]').select_option('dry')
 p.locator('[name=food_type]').fill('皇家幼貓')
 assert p.locator('[name=food_type]').input_value()=='皇家幼貓' and p.locator('[name=food_form]').input_value()=='dry'
 p.locator('[name=status][value=finished]').check()
 p.locator('[name=amount]').fill('40')
 p.locator('form[data-form=observation] button[type=submit]').click()
 p.locator('form[data-form=observation]').wait_for(state='detached')
 saved=ev("meta.state.health_observations.find(r=>r.food_type==='皇家幼貓')")
 assert saved['food_form']=='dry' and saved['food_type']=='皇家幼貓'
 legacy=ev("foodFormOf(meta.state.health_observations.find(r=>r.id==='dry'))")
 assert legacy=='dry' and ev("meta.state.health_observations.find(r=>r.id==='dry').food_type")=='乾糧'
 ev("openObservationTrends('2026-10-23',localDate(),'appetite','amount')")
 grouped=p.locator('.food-breakdown').inner_text()
 assert '乾糧' in grouped and '皇家幼貓' in grouped and '70 g' in grouped
 ev('close()')
 for width in (320,390):
  p.set_viewport_size({'width':width,'height':844})
  ev("handleAction('observationTrends')")
  assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),width
  ev('close()')
 assert not errors,errors;b.close()
print('PASS daily totals, hour browse, dry/wet sums, stool/urine charts, quick repeat and note search')
