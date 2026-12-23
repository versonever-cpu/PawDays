"""Inactive retention plans: explicit consent, scope, stale edits, failures and mobile UI.
No retention backend/executor is connected; records must remain byte-for-byte intact.
"""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei');p.clock.set_fixed_time('2026-10-29T23:59:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(5000)
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>{if(window.failRead)throw Error('read');return __store[k]??null},setItem:(k,v)=>{if(window.failWrite)throw Error('quota');__store[k]=v},removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 ev("""()=>{meta.state.pets=[{id:'p1',name:'麻糬 <家人>',species:'dog',joined_on:'2025-01-01'},{id:'p2',name:'第二隻',species:'cat',joined_on:'2025-01-01'}];meta.currentPet='p1';meta.state.medication_logs=[{id:'log',pet_id:'p1',status:'taken',dose_on:'2024-01-01',dose_time:'08:00',medication_id:'m'}];meta.state.health_records=[{id:'care',pet_id:'p1',kind:'other',occurred_on:'2024-01-01',note:'例行照護｜梳毛'}];saveGuest();render();window.originalRecords=JSON.stringify(meta.state);window.networkCalls=0;meta.client={from:()=>{networkCalls++;throw Error('unexpected database call')},rpc:()=>{networkCalls++;throw Error('unexpected database RPC')}}}""")
 def open_settings():
  ev('close();retentionModal()');return p.locator('form[data-form=retention]')
 def review(method='archive',days='90'):
  f=open_settings();f.locator('[name=method]').select_option(method);f.locator('[name=days]').select_option(days);f.locator('[data-retention-review]').click();return f
 def confirm(f):
  f.locator('[name=retention_ack]').check();f.locator('[data-action=confirmRetentionPlan]').click()
 # The account-screen entry is hidden at launch (decision id187); the feature still opens directly. First visit is fully off.
 p.locator('#account-btn').click();assert p.locator('[data-action=retentionSettings]').count()==0
 p.evaluate("handleAction('retentionSettings')");f=p.locator('form[data-form=retention]')
 assert f.locator('[name=method]').input_value()=='off' and f.locator('[data-retention-options]').is_hidden()
 assert '自動處理：關閉' in p.locator('.retention-status').inner_text()
 assert ev('Object.keys(__store).filter(k=>k.startsWith("pawdays-retention-plan:")).length')==0
 # Checking settings alone cannot enable or save anything. Consent is explicit.
 f.locator('[name=method]').select_option('archive');f.locator('[data-retention-review]').click()
 expect(f.locator('.retention-review')).to_contain_text('2026-05-02 之前（不含當日）')
 assert '<家人>' in f.locator('.retention-review').inner_text()
 assert f.locator('.retention-review script').count()==0
 assert ev('Object.keys(__store).filter(k=>k.startsWith("pawdays-retention-plan:")).length')==0
 f.locator('[data-action=confirmRetentionPlan]').click();expect(f.locator('[data-retention-error]')).to_contain_text('勾選說明');assert f.is_visible()
 confirm(f);expect(f).to_have_count(0)
 saved=ev('JSON.parse(retentionRaw())');assert saved['method']=='archive' and saved['enabled'] is False and saved['revision']==1
 assert ev('JSON.stringify(meta.state)===originalRecords')
 f=open_settings();assert f.locator('[name=method]').input_value()=='archive';expect(p.locator('.modal')).to_contain_text('目前仍為關閉')
 # Edits invalidate consent; return-to-edit keeps all the entered choices.
 f.locator('[name=method]').select_option('delete');f.locator('[name=days]').select_option('custom');f.locator('[name=keep_days]').fill('45');f.locator('[data-retention-review]').click()
 # WebKit may deliver number-input change on blur after submit. An unchanged
 # value must not erase the confirmation that has just been reviewed.
 f.locator('[name=keep_days]').dispatch_event('change')
 expect(f.locator('.retention-review')).to_contain_text('永久刪除可能影響歷史統計')
 f.locator('[data-action=editRetentionPlan]').click();assert f.locator('[name=keep_days]').input_value()=='45';assert f.locator('.retention-review').count()==0
 f.locator('[data-retention-review]').click();f.locator('[name=kind_care]').uncheck();assert f.locator('.retention-review').count()==0
 f.locator('[name=kind_medication]').uncheck();f.locator('[data-retention-review]').click();expect(f.locator('[data-form-error]')).to_contain_text('至少選擇')
 f.locator('[name=kind_care]').check()
 for value in ('', '29', '3651', '30.5'):
  f.locator('[name=keep_days]').fill(value);f.locator('[data-retention-review]').click();expect(f.locator('[data-form-error]')).to_contain_text('30～3650')
 f.locator('[name=keep_days]').fill('45');f.locator('[data-retention-review]').click();confirm(f)
 saved=ev('JSON.parse(retentionRaw())');assert saved['method']=='delete' and saved['keep_days']==45 and saved['kinds']==['care'] and saved['enabled'] is False
 # Stale tabs and failed local storage writes leave the current plan and records intact.
 f=review();ev("__store[retentionStorageKey()]=JSON.stringify({...JSON.parse(retentionRaw()),revision:3,keep_days:180})")
 confirm(f);expect(p.locator('#toast')).to_contain_text('其他視窗更新');assert f.is_visible() and ev('JSON.parse(retentionRaw()).keep_days')==180
 f=review();ev('window.failWrite=true');confirm(f);expect(p.locator('#toast')).to_contain_text('未能儲存');assert f.is_visible() and ev('JSON.parse(retentionRaw()).keep_days')==180
 ev('window.failWrite=false');f.locator('[data-action=confirmRetentionPlan]').click();expect(f).to_have_count(0)
 # A stale confirmation cannot cross date, pet, account or guest/cloud boundaries.
 f=review();p.clock.set_fixed_time('2026-10-30T00:01:00+08:00');confirm(f);expect(p.locator('#toast')).to_contain_text('已改變');assert f.is_visible()
 f=review();ev("meta.currentPet='p2'");confirm(f);expect(p.locator('#toast')).to_contain_text('已改變');assert ev('retentionRaw()') is None
 f=open_settings();assert f.locator('[name=method]').input_value()=='off'
 ev("meta.currentPet='p1'");f=review();ev("meta.mode='cloud';meta.user={id:'owner-a'}");confirm(f);expect(p.locator('#toast')).to_contain_text('已改變');assert ev('retentionRaw()') is None
 # Cloud accounts now use the server-side sheet (tests/test_retention_cloud.py); the local plan stays guest-only.
 ev("meta.mode='guest';meta.user=null;close()")
 f=review('delete','365');confirm(f);assert ev('JSON.parse(retentionRaw()).enabled') is False
 # Corrupt/previously active local data cannot activate processing; new plans are inactive.
 ev("__store[retentionStorageKey()]=JSON.stringify({version:1,enabled:true,method:'archive',keep_days:90,kinds:['care'],revision:1})")
 assert ev('retentionPrefs(retentionRaw()).enabled') is False
 f=open_settings();expect(p.locator('.retention-status')).to_contain_text('關閉')
 ev("__store[retentionStorageKey()]='bad JSON'");f=open_settings();assert f.locator('[name=method]').input_value()=='off'
 # Saving off is immediate, and ignores hidden invalid/incomplete fields.
 f.locator('[name=method]').select_option('delete');f.locator('[name=days]').select_option('custom');f.locator('[name=keep_days]').fill('1');f.locator('[name=kind_care]').uncheck();f.locator('[name=kind_medication]').uncheck();f.locator('[name=method]').select_option('off');f.locator('[data-retention-review]').click()
 assert ev('JSON.parse(retentionRaw()).method')=='off'
 # Unsaved changes are recoverable via close, then discarded without writes.
 f=open_settings();raw=ev('retentionRaw()');f.locator('[name=method]').select_option('delete');p.locator('.modal-top .close').click();expect(p.locator('[data-draft-warning]')).to_be_visible();p.locator('[data-action=keepDraft]').click();assert f.locator('[name=method]').input_value()=='delete'
 p.locator('.modal-top .close').click();p.locator('[data-action=discardDraft]').click();assert ev('retentionRaw()')==raw
 # Both themes and all three accents retain readable, touch-friendly sheets at 320–430 px.
 for mode in ('light','dark'):
  for accent in ('forest','blue','plum'):
   ev("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));render()}",{'mode':mode,'accent':accent})
   for width in (320,390,430):
    p.set_viewport_size({'width':width,'height':844});f=review('delete','30')
    assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),(mode,accent,width)
    back=f.locator('[data-action=editRetentionPlan]').bounding_box()
    save=f.locator('[data-action=confirmRetentionPlan]').bounding_box()
    assert back and save and abs(back['y']-save['y'])<1,(mode,accent,width,back,save)
    assert abs(back['width']-save['width'])<1 and save['x']-(back['x']+back['width'])>=8,(mode,accent,width,back,save)
    small=p.locator('.modal button:visible,.modal .retention-check:visible').evaluate_all('ns=>ns.filter(n=>n.getBoundingClientRect().height<44).map(n=>n.textContent)');assert not small,(mode,accent,width,small)
 # Storage read errors fail closed and report the limitation; no records/network calls changed.
 ev('close();window.failRead=true');error=ev("handleAction('retentionSettings').then(()=>'',e=>e.message)");assert '維持關閉' in error
 ev('window.failRead=false');assert ev('JSON.stringify(meta.state)===originalRecords') and ev('networkCalls')==0
 assert not errors,errors;b.close()
print('PASS retention frontend: off default, explicit pending-only consent, no data mutation/API calls, stale date/scope/tab rejection, storage retry, cancel and 18 mobile theme layouts')
