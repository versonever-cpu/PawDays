"""PD-22-04: performance budget with 5,000+ fake records (see docs/PERFORMANCE_BUDGET.md).
Cold start from a large local store, tab switches, opening a sheet and saving a record must stay inside the budget,
the DOM stays bounded by paging, and the album reads at most 48 photos on first open. Budgets are CI ceilings
(shared runners are slow); the doc lists the phone targets."""
from pathlib import Path
import os, shutil, json, time, statistics
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BUDGET={'cold_start_ms':3000,'tab_switch_ms':800,'open_sheet_ms':400,'save_ms':1500,'dom_nodes':15000,'album_reads':48}
SHIM="""()=>{window.__store=window.__seed||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}"""
FILL="""()=>{const p=currentPet(),now=new Date().toISOString(),d=i=>addDays('2026-11-03',-(i%1500));
  for(let i=0;i<2000;i++)meta.state.diary_entries.push({id:'pd'+i,pet_id:p.id,occurred_on:d(i),note:'效能日記 '+i+' 今天散步很開心',mood:null,created_at:now,updated_at:now});
  for(let i=0;i<1000;i++)meta.state.health_records.push({id:'ph'+i,pet_id:p.id,kind:i%3?'checkup':'weight',occurred_on:d(i),note:'效能健康 '+i,weight_kg:i%3?null:5+(i%10)/10,created_at:now,updated_at:now});
  for(let i=0;i<800;i++)meta.state.walk_sessions.push({id:'pw'+i,pet_id:p.id,started_at:new Date(Date.UTC(2026,0,1)+i*36e5*20).toISOString(),ended_at:new Date(Date.UTC(2026,0,1)+i*36e5*20+18e5).toISOString(),duration_seconds:1800});
  for(let i=0;i<800;i++)meta.state.fund_transactions.push({id:'pf'+i,pet_id:p.id,kind:i%4?'expense':'deposit',amount_minor:100+i,note:'效能基金 '+i,occurred_on:d(i),created_at:now,updated_at:now});
  meta.state.medications.push({id:'pm',pet_id:p.id,name:'測試保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],alarm_offsets:[0],created_at:now});
  for(let i=0;i<300;i++)meta.state.medication_logs.push({id:'pl'+i,pet_id:p.id,medication_id:'pm',dose_on:d(i),status:'taken',created_at:now});
  for(let i=0;i<300;i++)meta.state.media_assets.push({id:'pa'+i,pet_id:p.id,diary_id:null,object_path:'local:pa'+i,mime_type:'image/png',size_bytes:68,created_at:new Date(Date.UTC(2026,9,1,0,i)).toISOString()});
  saveGuest()}"""
def launch(pw):
    return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
with sync_playwright() as pw:
    browser=launch(pw)
    html=(ROOT/'index.html').read_text();css=(ROOT/'style.css').read_text();js=(ROOT/'app.js').read_text()
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.add_style_tag(content=css);page.evaluate(SHIM);page.add_script_tag(content=js)
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('效能');page.locator('form[data-form=pet] button[type=submit]').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate(FILL)
    total=page.evaluate("TABLES.reduce((n,t)=>n+(meta.state[t]||[]).length,0)");assert total>=5000,total
    seed=page.evaluate('__store');page.close()
    # ---- cold start: a fresh page loads the big store and draws the home tab
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei');page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html);page.add_style_tag(content=css);page.evaluate('s=>{window.__seed=s}',seed);page.evaluate(SHIM)
    t0=time.perf_counter();page.add_script_tag(content=js);page.wait_for_function("meta.state.diary_entries.length>=2000&&document.querySelector('#screen').children.length>0")
    cold=(time.perf_counter()-t0)*1000
    # ---- tab switches (median of 3 rounds) measured inside the page
    tabs={}
    for tab in ['home','diary','gallery','calendar','health','walk','fund']:
        runs=[page.evaluate(f"(()=>{{const t=performance.now();meta.tab='{tab}';render();return performance.now()-t}})()") for _ in range(3)]
        tabs[tab]=statistics.median(runs)
        nodes=page.evaluate("document.querySelectorAll('#screen *').length");assert nodes<BUDGET['dom_nodes'],(tab,nodes)
    # ---- album: first open reads at most one page of photos
    page.evaluate("window.__reads=0;idbGet=async id=>{window.__reads++;return null};0")
    page.evaluate("meta.tab='gallery';render();renderLocalPhotos()");page.wait_for_timeout(300)
    reads=page.evaluate('window.__reads');assert reads<=BUDGET['album_reads'],reads
    # ---- opening a sheet and saving a diary entry with the big store
    page.evaluate("meta.tab='diary';render()")
    sheet=page.evaluate("(()=>{const t=performance.now();handleAction('addDiary');return performance.now()-t})()")
    page.locator('form[data-form=diary] [name=note]').fill('效能測試新增')
    t0=time.perf_counter();page.locator('form[data-form=diary] button[type=submit]').click()
    page.wait_for_function("meta.state.diary_entries.some(r=>r.note==='效能測試新增')&&!document.querySelector('.modal')");save=(time.perf_counter()-t0)*1000
    result={'records':total,'cold_start_ms':round(cold),'tab_switch_ms':{k:round(v,1) for k,v in tabs.items()},'open_sheet_ms':round(sheet,1),'save_ms':round(save),'album_reads':reads}
    print(json.dumps(result,ensure_ascii=False))
    assert cold<BUDGET['cold_start_ms'],result
    assert max(tabs.values())<BUDGET['tab_switch_ms'],result
    assert sheet<BUDGET['open_sheet_ms'],result
    assert save<BUDGET['save_ms'],result
    assert not errors,errors
    browser.close()
print('PASS: 5,000+ records stay inside the performance budget (cold start, tab switch, sheet, save, DOM size, album reads)')
