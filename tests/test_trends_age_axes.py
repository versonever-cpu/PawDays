"""Batch 2: custom weight axes, honest approximate age, and missing-aware trends."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei');p.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('約齡貓')
 # F1 S6 (PR #77): birthday and estimated age sit behind one choice
 if p.locator('#pet-age-choice').count():p.locator('#pet-age-choice').select_option('estimate')
 else:p.get_by_text('不知道生日？填約略年齡（可略過）',exact=True).click()
 p.locator('[name=estimated_years]').fill('2')
 p.locator('form[data-form=pet] button:not([type=button])').click()
 assert ev('currentPet().birthday') is None and ev('petAgeText(currentPet())')=='約 2 歲'
 assert '生日 null' not in ev('profileLines(currentPet()).join(" / ")')
 ev('loadGuest();render()');assert ev('currentPet().profile_details.age_estimate.precision')=='year'
 pid=ev('currentPet().id');ev('(id)=>handleAction("editPet",id)',pid);f=p.locator('form[data-form=petEdit]')
 f.locator('[name=age_precision]').select_option('month');f.locator('[name=estimated_months]').fill('3');f.locator('button[type=submit]').click();f.wait_for(state='detached')
 assert ev('petAgeText(currentPet())')=='約 2 歲 3 個月'
 p.clock.set_fixed_time('2027-01-29T10:00:00+08:00');assert ev('petAgeText(currentPet())')=='約 2 歲 6 個月'
 ev("currentPet().profile_details.stopped_on='2026-11-29'");assert ev('petAgeText(currentPet())')=='約 2 歲 4 個月'
 ev("currentPet().birthday='2024-01-29'");assert ev('petAgeText(currentPet())')=='2 歲 10 個月'
 ev("currentPet().birthday=null;currentPet().profile_details.stopped_on=null;saveGuest();")
 p.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
 ev("""()=>{const id=currentPet().id;meta.state.health_records=[{id:'w1',pet_id:id,kind:'weight',occurred_on:'2026-10-20',weight_kg:4,note:'體重'},{id:'w2',pet_id:id,kind:'weight',occurred_on:'2026-10-29',weight_kg:5,note:'體重'}];meta.tab='health';saveGuest();render()}""")
 before=ev('JSON.stringify(meta.state.health_records)');p.locator('[data-action=weightAxis]').click();f=p.locator('form[data-form=weightAxis]')
 f.locator('[name=axis_mode]').select_option('custom');f.locator('[name=axis_low]').fill('6');f.locator('[name=axis_high]').fill('4');f.locator('button').click()
 expect(f.locator('[data-form-error]')).to_contain_text('上限需大於下限')
 f.locator('[name=axis_low]').fill('4.2');f.locator('[name=axis_high]').fill('4.8');f.locator('button').click();f.wait_for(state='detached')
 assert ev('weightAxisBounds(weightRecords()).expanded') and ev('weightAxisBounds(weightRecords()).low')==4 and ev('weightAxisBounds(weightRecords()).high')==5
 assert '已擴展圖表' in p.locator('.weight-trend').inner_text() and ev('JSON.stringify(meta.state.health_records)')==before
 assert p.locator('.weight-dot').evaluate_all('ns=>ns.every(n=>Number(n.getAttribute("cy"))>=24&&Number(n.getAttribute("cy"))<=148)')
 ev('loadGuest();render()');assert ev('weightAxisPrefs().low')==4.2
 # Device/pet-scoped settings and stale form writes cannot cross pets.
 p.locator('[data-action=weightAxis]').click();ev("meta.state.pets.push({id:'other',name:'別的貓',species:'cat',joined_on:localDate()});meta.currentPet='other'")
 f.locator('button').click();expect(f.locator('[data-form-error]')).to_contain_text('毛孩已切換');assert ev('weightAxisPrefs().mode')=='auto'
 ev('close();meta.currentPet=meta.state.pets[0].id;render()')
 # Missing / unknown values stay null; explicit none produces zero events.
 ev("""()=>{const id=currentPet().id,base={pet_id:id,note:'',food_type:'',amount:null,unit:null,utc_offset_minutes:480,revision:1};meta.state.health_observations=[
 {...base,id:'o1',kind:'vomit',status:'none',event_count:0,occurred_on:'2026-10-27',occurred_at:'2026-10-27T01:00:00Z'},
 {...base,id:'o2',kind:'vomit',status:'unknown',event_count:null,occurred_on:'2026-10-28',occurred_at:'2026-10-28T01:00:00Z'},
 {...base,id:'o3',kind:'vomit',status:'happened',event_count:2,occurred_on:'2026-10-29',occurred_at:'2026-10-29T01:00:00Z'},
 {...base,id:'foreign',pet_id:'other',kind:'vomit',status:'happened',event_count:99,occurred_on:'2026-10-29',occurred_at:'2026-10-29T01:00:00Z'}];saveGuest();render()}""")
 data=ev("observationTrendData('vomit','2026-10-26','2026-10-29','events')")
 assert [d['value'] for d in data['days']]==[None,0,None,2] and data['total']==2 and data['covered']==2
 ev("openObservationTrends('2026-10-26','2026-10-29','vomit','events')")
 assert '已填合計 2 次' in p.locator('.modal [role=status]').inner_text()
 assert p.locator('.observation-trend-chart .trend-missing').count()==2
 p.locator('.trend-details summary').click();assert '未填／未確定' in p.locator('.trend-details').inner_text()
 ev("openObservationTrends('2026-10-26','2026-10-29','water','amount')")
 assert '沒有明確紀錄可加總（未知，不當作 0）' in p.locator('.modal [role=status]').inner_text()
 f=p.locator('form[data-form=observationTrends]');f.locator('[name=trend_kind]').select_option('water');assert f.locator('[name=trend_metric] option[value=amount]').count()==1
 f.locator('[name=trend_kind]').select_option('energy');assert f.locator('[name=trend_metric] option[value=amount]').count()==0
 # Precise old records and backup roundtrip remain unchanged.
 ev('close()')
 assert ev("(()=>{const m={schema:'pawdays-v2-full-backup',version:4,mode:'guest',tables:meta.state,photos:[]};return inspectGuestArchive(new Map([['records.json',new TextEncoder().encode(JSON.stringify(m))]])).data.pets[0].profile_details.age_estimate.months})()") ==27
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844})
  for action in ['weightAxis','observationTrends']:
   ev('(a)=>handleAction(a)',action);assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1');ev('close()')
 assert not errors,errors;b.close()
print('PASS batch 2: scoped custom axes, truthful approximate age/precision, explicit zero versus unknown trends, date boundaries and backup')
