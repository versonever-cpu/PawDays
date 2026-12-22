"""PD-13-06: when another device or family member already logged the same medicine/day/slot, the server's unique
index rejects the second insert; the app shows the existing record and a clear note, never a raw database error and
never a second dose. PD-13-07: a cloud account that is offline, still loading, or has been offline since its last
read shows "未同步・無法確認" instead of "待吃藥"; after a successful re-read it shows the real state again.
Guest mode is unaffected. Fake cloud client, fake data only."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
STUB="""()=>{
 window.__inserts=0;window.__other={id:'log-other',pet_id:'p1',owner_id:'u1',medication_id:'m1',dose_on:localDate(),dose_time:'08:00:00',status:'taken',created_at:new Date().toISOString()};
 const chain=(result)=>{const o={eq:()=>o,select:()=>o,single:async()=>result,then:(res,rej)=>Promise.resolve(result).then(res,rej)};return o};
 getClient=async()=>({from:table=>({
   insert:v=>{window.__inserts++;return chain({data:null,error:{code:'23505',message:'duplicate key value violates unique constraint "medication_logs_dose_slot_uq"'}})},
   select:()=>chain({data:table==='medication_logs'?[window.__other]:[],error:null}),
   update:()=>chain({data:null,error:{message:'unexpected'}}),delete:()=>chain({data:null,error:{message:'unexpected'}})})});
 const now=new Date().toISOString();
 meta.mode='cloud';meta.user={id:'u1',email:'u1@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;meta.schemaV25=true;
 meta.state=fresh();
 meta.state.pets.push({id:'p1',owner_id:'u1',name:'雲端麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
 meta.state.medications.push({id:'m1',pet_id:'p1',owner_id:'u1',name:'測試保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',alarm_offsets:[0],created_at:now});
 meta.currentPet='p1';meta.tab='health';render();
}"""
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.evaluate(STUB)
    btn=page.locator('#screen [data-action=dose][data-id=m1]').first
    assert '待吃藥' in btn.inner_text(),btn.inner_text()
    # ---- PD-13-06: the other device logged this slot first
    btn.click()
    page.wait_for_function("meta.state.medication_logs.length===1&&!meta.busy")
    toast=page.locator('#toast').inner_text()
    page.wait_for_function("document.querySelector('#toast').textContent.includes('沒有重複新增')");toast=page.evaluate("document.querySelector('#toast').textContent")  # textContent: innerText is empty once the toast starts hiding on a slow runner
    assert '沒有重複新增' in toast and '已記錄為已吃藥' in toast,toast
    assert 'duplicate key' not in toast and '23505' not in toast,toast
    assert page.evaluate('window.__inserts')==1,'exactly one insert attempt'
    assert page.evaluate("meta.state.medication_logs.map(l=>l.id)")==['log-other']
    page.wait_for_function("document.querySelector('#screen [data-action=dose][data-id=m1][aria-pressed=true]')")
    assert '已吃藥' in page.locator('#screen [data-action=dose][data-id=m1][aria-pressed=true]').first.text_content()
    # a different, non-conflict cloud error is still reported, not swallowed
    page.evaluate("meta.state.medication_logs=[];render();getClient=async()=>({from:()=>({insert:()=>({select:()=>({single:async()=>({data:null,error:{code:'42501',message:'permission denied'}})})})})})")
    page.locator('#screen [data-action=dose][data-id=m1]').first.click();page.wait_for_function('!meta.busy');page.wait_for_timeout(100)
    assert page.evaluate('meta.state.medication_logs.length')==0
    assert '沒有重複新增' not in page.locator('#toast').inner_text()
    # ---- PD-13-07: offline -> unknown, not "pending"
    page.evaluate("Object.defineProperty(navigator,'onLine',{get:()=>window.__online!==false,configurable:true});window.__online=false;dispatchEvent(new Event('offline'))")
    lab=page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    assert '未同步' in lab and '待吃藥' not in lab,lab
    assert page.evaluate('meta.cloudStale')==True
    # back online but not re-read yet: still unknown
    page.evaluate("window.__online=true;dispatchEvent(new Event('online'))")
    assert '未同步' in page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    # a re-read in progress is still not "pending": it says 確認中… (Claude 11/24: no 未同步 flash after every save)
    page.evaluate("meta.cloudStale=false;meta.cloudStatus='loading';render()")
    lab=page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    assert '確認中' in lab and '待吃藥' not in lab,lab
    # a failed read is unknown again
    page.evaluate("meta.cloudStatus='error';render()")
    assert '未同步' in page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    # after a successful re-read: real state again
    page.evaluate("meta.cloudStatus='ready';meta.cloudStale=false;render()")
    assert '待吃藥' in page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    # today's task list uses the same wording
    page.evaluate("meta.cloudStale=true;meta.tab='home';render()")
    t=page.locator('#screen .task-entry [data-action=dose]')
    if t.count(): assert '未同步' in t.first.inner_text(),t.first.inner_text()
    # ---- guest mode offline keeps the local truth ("待吃藥")
    page.evaluate("""()=>{meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudStale=false;window.__online=false;meta.state.medications[0].owner_id=undefined;meta.tab='health';render()}""")
    assert '待吃藥' in page.locator('#screen [data-action=dose][data-id=m1]').first.inner_text()
    assert not errors,errors
    browser.close()
print('PASS: duplicate dose from another device shows the existing record without adding twice; offline/stale cloud shows 未同步 instead of 待吃藥')
