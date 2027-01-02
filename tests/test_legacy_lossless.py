"""PD-23-02: a guest store written by an older PawDays (no health_observations / care_routines tables, rows without
newer columns, dose logs with only taken_at, extra unknown fields) loads, every tab renders, and after an unrelated
edit is saved every original row is still byte-for-byte the same (no column dropped, renamed or defaulted) and the
fund totals are unchanged. Fake data only."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
NOW='2025-03-01T02:00:00.000Z'
OLD={'currentPet':'old-pet','state':{
  'pets':[{'id':'old-pet','user_id':None,'name':'舊版麻糬','species':'cat','breed':'米克斯','sex':'female','birthday':'2019-04-01','joined_on':'2019-06-01','avatar_path':None,'created_at':NOW,'updated_at':NOW,'legacy_flag':'v1'}],
  'diary_entries':[{'id':'old-d1','pet_id':'old-pet','occurred_on':'2025-02-28','note':'舊版日記 🐾','mood':'happy','created_at':NOW,'updated_at':NOW},
                   {'id':'old-d2','pet_id':'old-pet','occurred_on':'2024-02-29','note':'閏日','mood':None,'created_at':NOW,'updated_at':NOW,'weather':'晴'}],
  'health_records':[{'id':'old-h1','pet_id':'old-pet','kind':'weight','occurred_on':'2025-02-01','note':'','weight_kg':4.35,'created_at':NOW,'updated_at':NOW},
                    {'id':'old-h2','pet_id':'old-pet','kind':'checkup','occurred_on':'2025-01-15','note':'年度健檢','created_at':NOW,'updated_at':NOW}],
  'medications':[{'id':'old-m1','pet_id':'old-pet','name':'舊版保健品','dose':'','instructions':'','active':True,'created_at':NOW}],
  'medication_logs':[{'id':'old-l1','pet_id':'old-pet','medication_id':'old-m1','taken_at':'2025-02-27T01:00:00.000Z','status':'taken','created_at':NOW},
                     {'id':'old-l2','pet_id':'old-pet','medication_id':'old-m1','taken_at':'2025-02-28T01:00:00.000Z','created_at':NOW}],
  'fund_transactions':[{'id':'old-f1','pet_id':'old-pet','kind':'deposit','amount_minor':50000,'note':'存入','occurred_on':'2025-01-01','created_at':NOW,'updated_at':NOW},
                       {'id':'old-f2','pet_id':'old-pet','kind':'expense','amount_minor':12345,'note':'看診','occurred_on':'2025-02-01','created_at':NOW,'updated_at':NOW}],
  'walk_sessions':[{'id':'old-w1','pet_id':'old-pet','started_at':'2025-02-20T09:00:00.000Z','ended_at':'2025-02-20T09:40:00.000Z','duration_seconds':2400}],
  'media_assets':[{'id':'old-a1','pet_id':'old-pet','diary_id':'old-d1','object_path':'local:old-a1','mime_type':'image/jpeg','size_bytes':1234,'created_at':NOW}]}}
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-04T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""raw=>{window.__store={'pawdays-v2-guest':raw};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",json.dumps(OLD,ensure_ascii=False))
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.wait_for_function("meta.state.pets.length===1")
    assert page.evaluate('meta.guestError')=='',page.evaluate('meta.guestError')
    # every tab and memory view renders with the old rows
    for tab in ['home','diary','gallery','calendar','health','walk','fund']:
        page.evaluate(f"meta.tab='{tab}';render()")
        assert page.locator('#screen').inner_text().strip(),tab
    page.evaluate("meta.tab='diary';render()");assert '舊版日記' in page.locator('#screen').inner_text()
    page.evaluate("meta.tab='fund';render()");fund_text=page.locator('#screen').inner_text()
    assert '376.55' in fund_text.replace(',',''),fund_text[:400]  # 500.00 - 123.45
    # unrelated edit: add a diary entry and a care routine (a table the old store never had), both saved
    page.evaluate("handleAction('addDiary')");page.locator('form[data-form=diary] [name=note]').fill('升級後新增')
    page.locator('form[data-form=diary] button[type=submit]').click();page.wait_for_function("meta.state.diary_entries.length===3")
    page.evaluate("handleAction('addRoutine')");page.locator('.modal [data-action=routinePreset][data-id=deworm]').click()
    page.locator('form[data-form=routine] button[type=submit]:not([data-with-calendar])').click();page.wait_for_function("(meta.state.care_routines||[]).length===1")
    saved=json.loads(page.evaluate("__store['pawdays-v2-guest']"))['state']
    # every original row survives unchanged, in every table, with its unknown legacy fields
    for table,rows in OLD['state'].items():
        got={r['id']:r for r in saved[table]}
        for r in rows: assert got.get(r['id'])==r,(table,r['id'],got.get(r['id']))
    assert len(saved['diary_entries'])==3 and len(saved['care_routines'])==1
    # fund totals unchanged after reload of the saved store
    page.evaluate("loadGuest();meta.tab='fund';render()")
    assert '376.55' in page.locator('#screen').inner_text().replace(',','')
    assert not errors,errors
    browser.close()
print('PASS: an older guest store loads, all tabs render, and after unrelated edits every original row and the fund total are unchanged')
