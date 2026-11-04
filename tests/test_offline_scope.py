"""PD-20-01: what works offline, per mode (see docs/OFFLINE_SCOPE.md).
Guest (on-device trial): reading and new records keep working offline and are saved on the device.
Cloud account: reading what was already loaded works; every add/change/delete is refused before any network call
with a clear message, the banner says so, and dose buttons say "未同步・無法確認" instead of guessing.
Cloud writes are also refused while the first read has not finished. Fake client, fake data only."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k],get length(){return Object.keys(__store).length},key:i=>Object.keys(__store)[i]??null}});window.PAWDAYS_CONFIG={};
      Object.defineProperty(navigator,'onLine',{get:()=>window.__online!==false,configurable:true})}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    off=lambda: page.evaluate("window.__online=false;dispatchEvent(new Event('offline'));render()")
    on=lambda: page.evaluate("window.__online=true;dispatchEvent(new Event('online'));render()")
    tryw=lambda js: page.evaluate(f"(async()=>{{try{{{js};return 'ok'}}catch(e){{return e.message}}}})()")
    # ---- guest
    page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill('離線麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
    page.wait_for_function("meta.state.pets.length===1")
    off()
    assert not page.locator('#connection-banner').is_hidden() and '本機資料' in page.locator('#connection-banner').inner_text()
    r=tryw("await write('diary_entries',{pet_id:currentPet().id,occurred_on:'2026-11-02',note:'離線也能寫',mood:'calm'})")
    assert r=='ok',r
    assert '離線也能寫' in page.evaluate("__store['pawdays-v2-guest']"),'saved on the device'
    page.evaluate("meta.tab='diary';render()");assert '離線也能寫' in page.locator('#screen').inner_text()
    lab=page.locator('#screen').inner_text();assert '未同步' not in lab
    on();assert page.locator('#connection-banner').is_hidden()
    # ---- cloud
    page.evaluate("""()=>{window.__calls=0;getClient=async()=>{window.__calls++;return {from:()=>{throw Error('network should not be touched')}}};
      const now=new Date().toISOString();meta.mode='cloud';meta.user={id:'u1',email:'u1@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;
      meta.state=fresh();meta.state.pets.push({id:'p1',owner_id:'u1',name:'雲端麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
      meta.state.diary_entries.push({id:'d1',pet_id:'p1',owner_id:'u1',occurred_on:'2026-11-01',note:'已讀取的雲端日記',mood:'calm',created_at:now,updated_at:now});
      meta.state.medications.push({id:'m1',pet_id:'p1',owner_id:'u1',name:'測試保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',alarm_offsets:[0],created_at:now});
      meta.currentPet='p1';meta.tab='diary';render()}""")
    off()
    assert '雲端新增與修改暫停' in page.locator('#connection-banner').inner_text()
    assert '已讀取的雲端日記' in page.locator('#screen').inner_text(),'already-loaded records stay readable'
    for js in ["await write('diary_entries',{pet_id:'p1',occurred_on:'2026-11-02',note:'x',mood:'calm'})",
               "await write('diary_entries',{note:'y'},'update','d1')","await write('diary_entries',null,'delete','d1')"]:
        r=tryw(js);assert '離線' in r and '尚未儲存' in r,r
    assert page.evaluate('window.__calls')==0,'no network call was attempted'
    assert page.evaluate('meta.state.diary_entries.length')==1
    page.evaluate("meta.tab='health';render()")
    assert '未同步' in page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    # back online but the first read has not finished: still refused
    on();page.evaluate("meta.cloudStatus='loading'")
    r=tryw("await write('diary_entries',{pet_id:'p1',occurred_on:'2026-11-02',note:'x',mood:'calm'})");assert '尚未讀取成功' in r,r
    assert page.evaluate('window.__calls')==0
    assert not errors,errors
    browser.close()
print('PASS: guest works offline on the device; cloud offline keeps loaded records readable and refuses changes before any network call')
