"""Video regression: visible Home tasks, direct checks, pencil edits and safe retries."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    p = browser.new_page(viewport={'width':390,'height':844}, timezone_id='Asia/Taipei', is_mobile=True, has_touch=True)
    p.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[]; p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_content((ROOT/'index.html').read_text()); p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.failSave)throw Error('quota');__store[k]=v}}})}""")
    p.add_script_tag(content=(ROOT/'app.js').read_text()); ev=p.evaluate
    p.locator('[data-action=addPet]').click(); p.locator('[name=name]').fill('手機操作貓'); p.locator('form[data-form=pet] button:not([type=button])').click()
    assert p.locator('[data-action=todayTasks]').count()==0
    assert p.locator('.today-overview [data-action=addMedication]').is_visible()
    # The real add flow immediately previews the new routine without a list sheet.
    p.locator('.today-overview [data-pd-act=careAdd]').click();p.locator('.modal [data-action=addRoutine]').click()  # 11/24 20:10: 新增照護 opens a chooser first
    p.locator('[data-action=routinePreset][data-id=brush]').click()
    p.locator('form[data-form=routine] button[type=submit]:has-text("只儲存")').click()
    p.locator('form[data-form=routine]').wait_for(state='detached')
    rid=ev('meta.state.care_routines[0].id')
    task=p.locator('.today-overview [data-task-id="routine:'+rid+'"]')
    assert task.get_by_text('梳毛',exact=True).is_visible() and task.get_by_role('button',name='編輯梳毛或更換照護項目').is_visible()
    assert p.locator('[data-action=todayTasks]').count()==0
    # Failed local saving rolls back both schedule and history, then retries the SAME ID.
    ev('window.failSave=true'); task.locator('[data-action=routineDone]').click()
    p.wait_for_function('!!document.querySelector(".routine-error")')
    assert ev('meta.state.health_records.length')==0 and ev('meta.state.care_routines[0].next_due_on')=='2026-10-29'
    retry_id=ev('Array.from(routineQuickAttempts.values())[0].context.recordId')
    ev('window.failSave=false'); task.get_by_role('button',name='梳毛：重試原本的完成紀錄').click()
    p.wait_for_function('meta.state.health_records.length===1')
    assert p.locator('.modal').count()==0 and not task.get_by_text('已梳毛',exact=True).is_visible()
    p.locator('[data-completed] summary').click()
    assert task.get_by_text('已梳毛',exact=True).is_visible()
    assert ev('meta.state.health_records[0].id')==retry_id and ev('meta.state.care_routines[0].next_due_on')=='2026-10-30'
    ev('(id)=>Promise.all([handleAction("routineDone",id),handleAction("routineDone",id)])',rid)
    assert ev('meta.state.health_records.length')==0  # A green tap reopens; concurrent taps do not duplicate the reversal.
    ev('(id)=>Promise.all([handleAction("routineDone",id),handleAction("routineDone",id)])',rid)
    assert ev('meta.state.health_records.length')==1
    assert p.locator('.routine-today [data-action=routineDone]').count()==0
    p.locator('[data-action=routineUndo]').click()
    assert ev('meta.state.health_records.length')==0 and task.get_by_role('button',name='梳毛：記錄今天完成').is_visible()
    task.locator('[data-action=routineDone]').click()
    if p.locator('[data-completed]').get_attribute('open') is None:p.locator('[data-completed] summary').click()
    # The pencil edits/replaces the existing schedule; the old completion stays truthful.
    task.locator('[data-action=editRoutine]').click(); form=p.locator('form[data-form=routine]')
    form.locator('[name=kind]').select_option('nail')
    assert form.locator('[name=title]').input_value()=='剪指甲' and form.locator('[name=repeat_unit]').input_value()=='week'
    form.locator('[name=next_due_on]').fill('2026-10-29')
    form.locator('button[type=submit]:has-text("只儲存")').click(); form.wait_for(state='detached')
    assert ev('meta.state.care_routines.length')==1 and ev('meta.state.care_routines[0].last_done_on') is None
    assert ev('meta.state.health_records[0].note')=='例行照護｜梳毛'
    assert p.locator('[data-action=routineUndo]').count()==0
    assert task.get_by_role('button',name='剪指甲：記錄今天完成').inner_text()=='待剪指甲'
    # Three or fewer tasks are complete on Home; only >3 exposes the full list.
    ev("""()=>{const id=currentPet().id;meta.state.medications=[{id:'m1',pet_id:id,name:'測試藥',active:true,reminder_time:'08:00',dose_times:['08:00','12:00'],repeat_kind:'daily'}];saveGuest();render()}""")
    assert p.locator('.task-preview [data-task-id]').count()==3 and p.locator('[data-action=todayTasks]').count()==0
    assert p.locator('.today-overview [data-action=dose]').count()==2
    assert '待吃藥' in p.locator('.today-overview').inner_text() and '☑' not in p.locator('.today-overview').inner_text()
    p.locator('.today-overview [data-action=dose][data-slot="08:00"]').click()
    assert p.locator('.task-preview [data-action=dose][data-slot="08:00"]').count()==0
    if p.locator('[data-completed]').get_attribute('open') is None:p.locator('[data-completed] summary').click()
    taken=p.locator('.today-overview [data-action=dose][data-slot="08:00"]')
    assert taken.inner_text()=='已吃藥' and taken.get_attribute('aria-pressed')=='true'
    colors=taken.evaluate('(b)=>({bg:getComputedStyle(b).backgroundColor,fg:getComputedStyle(b).color})')
    assert colors=={'bg':'rgb(226, 242, 213)','fg':'rgb(35, 74, 43)'},colors
    taken.click(); assert ev('meta.state.medication_logs.length')==0
    ev("meta.state.medications[0].dose_times.push('18:00');saveGuest();render()")
    assert p.locator('.task-preview [data-task-id]').count()==3 and p.locator('[data-action=todayTasks]').count()==1
    assert '還有 1 項' in p.locator('[data-action=todayTasks]').inner_text()
    p.locator('[data-action=todayTasks]').click()
    assert p.locator('.modal [data-task-id]').count()==4
    p.locator('.modal [data-action=dose][data-slot="18:00"]').click()
    assert p.locator('.modal').get_attribute('aria-label')=='今日待辦'
    p.locator('.modal [data-completed] summary').click()
    assert p.locator('.modal [data-action=dose][data-slot="18:00"]').inner_text()=='已吃藥'
    p.locator('.modal [data-action=routineDone]').click()
    assert p.locator('.modal').get_attribute('aria-label')=='今日待辦' and '已剪指甲' in p.locator('.modal').inner_text()
    assert p.locator('form[data-form=routineDone]').count()==0
    ev('close()')
    # Form backfill and unsaved changes remain available only through the edit path.
    ev('(id)=>handleAction("editRoutine",id)',rid); form.locator('[name=title]').fill('剪指甲兩週一次')
    form.locator('[data-action=routineBackfill]').click()
    assert p.locator('[data-draft-warning]').count()==1
    p.locator('[data-action=keepDraft]').click(); assert form.locator('[name=title]').input_value()=='剪指甲兩週一次'
    ev('close()')
    # Updating a long full list does not throw the user back to its top.
    ev("""()=>{const base=meta.state.care_routines[0];for(let n=0;n<8;n++)meta.state.care_routines.push({...base,id:'extra-'+n,title:'其他照護 '+n,last_done_on:null,completion_log:null,next_due_on:localDate()});render()}""")
    p.locator('[data-action=todayTasks]').click()
    ev("document.querySelector('.modal').scrollTop=150")
    p.locator('.modal [data-action=dose][data-slot="12:00"]').evaluate('(b)=>b.click()')
    p.wait_for_function('doseLog(meta.state.medications[0],localDate(),"12:00")?.status==="taken"')
    assert p.locator('.modal').evaluate('(n)=>n.scrollTop')==150
    ev("close();meta.state.care_routines=meta.state.care_routines.filter(r=>!r.id.startsWith('extra-'));render()")
    # Narrow phones: touch areas, long titles, no clipped controls or horizontal scroll.
    for width in (320,390,430):
        p.set_viewport_size({'width':width,'height':844})
        ev("meta.state.care_routines[0].title='很長的梳毛照護名稱'.repeat(3);render()")
        for full in (False,True):
            if full:ev("handleAction('todayTasks')")
            root='.all-tasks' if full else '.task-preview'
            bad=p.locator(root+' button:visible').evaluate_all('ns=>ns.filter(n=>n.getBoundingClientRect().height<44||n.getBoundingClientRect().width<44).map(n=>n.textContent)')
            assert not bad,(width,bad)
            assert p.locator(root).evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),width
            if full:ev('close()')
    # Cloud: response loss keeps retry payload fixed; double taps send one RPC;
    # confirmed success is visible BEFORE a slow refresh finishes.
    ev("""()=>{
      const r=meta.state.care_routines[0];r.title='梳毛';r.kind='brush';r.repeat_unit='day';r.repeat_every=1;r.last_done_on=null;r.completion_log=null;r.repeat_times=1;r.next_due_on=localDate();r.owner_id='owner-a';
      meta.state.medications=[];meta.state.medication_logs=[];meta.state.health_records=[];meta.mode='cloud';meta.user={id:'owner-a'};meta.cloudStatus='ready';meta.routineSchema=true;
      window.rpcCalls=[];window.failResponse=true;window.committed=null;
      getClient=async()=>({rpc:async(name,args)=>{rpcCalls.push(JSON.stringify(args));await new Promise(r=>setTimeout(r,40));if(args.p_operation==='undo')return {data:{routine:{...args.p_expected,...args.p_changes},record:null},error:null};committed??={routine:{...args.p_expected,...args.p_changes},record:{...args.p_record}};if(failResponse){failResponse=false;return {error:{message:'response lost'}}}return {data:committed,error:null}}});
      loadCloud=async()=>new Promise(resolve=>window.releaseRefresh=resolve);render();
    }""")
    task.locator('[data-action=routineDone]').click()
    p.wait_for_function('!!document.querySelector(".routine-error")')
    assert ev('rpcCalls.length')==1 and ev('meta.state.health_records.length')==0
    ev('(id)=>{window.pending=Promise.all([handleAction("routineDone",id),handleAction("routineDone",id)]);}',rid)
    p.wait_for_function('!!window.releaseRefresh')
    assert ev('rpcCalls.length')==2 and ev('rpcCalls[0]===rpcCalls[1]')
    assert task.get_by_text('已梳毛',exact=True).count()==1 and ev('meta.state.health_records.length')==1
    if p.locator('[data-completed]').get_attribute('open') is None:p.locator('[data-completed] summary').click()
    assert task.get_by_text('已梳毛',exact=True).is_visible()
    ev('releaseRefresh();'); ev('window.pending')
    ev('(id)=>{window.releaseRefresh=null;window.cloudUndo=handleAction("routineDone",id)}',rid)
    p.wait_for_function('!!window.releaseRefresh')
    assert ev('rpcCalls.length')==3 and ev('JSON.parse(rpcCalls[2]).p_operation')=='undo' and ev('meta.state.health_records.length')==0
    ev('releaseRefresh()');ev('window.cloudUndo')
    # Scoped failure contexts never follow a user or pet into a different task.
    ev("meta.user={id:'owner-b'};meta.state.care_routines=[];meta.state.health_records=[];render()")
    assert p.locator('.routine-error').count()==0 and p.locator('[data-action=routineUndo]').count()==0
    assert not errors,errors
    browser.close()
print('PASS: Home first 3 tasks, overflow only >3, one-tap care, light-green medicine, pencil replacement, rollback/undo, stable RPC retry and 3-width touch layout')
