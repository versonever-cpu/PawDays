"""Screen-recording regressions: native numeric entry everywhere and usable sheets.
Only synthetic guest records and an intentionally delayed guest write are used.
DOM/touch/viewport tests do not claim to display a real iPhone system keyboard.
"""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect

R=Path(__file__).resolve().parents[1]
JS=(R/'app.js').read_text()
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei')
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content((R/'index.html').read_text());p.add_style_tag(content=(R/'style.css').read_text())
    p.evaluate("""()=>{window.PAWDAYS_CONFIG={};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}})}""")
    p.add_script_tag(content=JS)
    p.evaluate("""()=>{
      meta.state.pets=[{id:'numeric-pet',name:'數字測試犬',species:'dog',joined_on:'2025-01-01',profile_details:{}},{id:'numeric-other',name:'另一隻',species:'cat',joined_on:'2025-01-01'}];
      meta.currentPet='numeric-pet';saveGuest();render();
    }""")
    def open_action(action, arg=None):
        p.evaluate('close()')
        p.evaluate('([a,id])=>handleAction(a,id)',[action,arg])
    def inspect_fields(label):
        assert p.locator('.modal .numpad,[data-numkey]').count()==0,label
        assert p.locator('.modal [inputmode=none]').count()==0,label
        fields=p.locator('.modal [data-numeric-input="1"],.modal input[type=number]')
        assert fields.count()>0,label
        for i in range(fields.count()):
            field=fields.nth(i)
            step=field.get_attribute('step') or '1'
            decimal=step=='any' or '.' in step or float(step)<1
            assert field.get_attribute('inputmode')==('decimal' if decimal else 'numeric'),(label,field.get_attribute('name'))
            if field.is_visible() and field.is_enabled():
                field.tap()
                assert field.evaluate('(e)=>document.activeElement===e'),label
        print('ok native',label,fields.count(),flush=True)

    for action,arg in [('quickWeight',None),('addHealth',None),('addPet',None),('addRoutine',None),('addActivity',None),('observation','appetite'),('observation','stool'),('observationGroup','diet'),('observationGroup','elimination'),('observationGroup','vomit'),('fundDeposit',None),('fundExpense',None),('fundGoal',None)]:
        open_action(action,arg)
        p.locator('.modal details').evaluate_all('ns=>ns.forEach(n=>n.open=true)')
        inspect_fields(action+' '+str(arg))
    open_action('petProfile','numeric-pet')
    p.locator('.modal details').evaluate_all('ns=>ns.forEach(n=>n.open=true)')
    inspect_fields('profile age')
    chip=p.locator('[name=microchip_no]');chip.fill('001234567890123');assert chip.input_value().startswith('00') and chip.get_attribute('inputmode')=='numeric'
    open_action('addMedication')
    p.locator('[name=repeat_kind]').select_option('every_n_days');inspect_fields('medication day interval')
    p.locator('[name=repeat_kind]').select_option('cycle');inspect_fields('medication cycle')
    p.locator('[name=cycle_days]').fill('3');p.locator('[name=cycle_times]').fill('4')
    p.locator('[name=cycle_times]').dispatch_event('change')
    assert p.locator('[data-cycle-slot]').count()==4
    inspect_fields('dynamic medication slots')
    assert p.locator('[name=dose]').get_attribute('inputmode')!='none'
    p.evaluate('close();weightAxisModal()');p.locator('[name=axis_mode]').select_option('custom');inspect_fields('weight axis')
    p.evaluate('close();retentionModal()');p.locator('[name=method]').select_option('archive');p.locator('[name=days]').select_option('custom');inspect_fields('retention custom days')
    p.evaluate("""()=>{close();const d=readPetGroups();d.groups.push({id:'numeric-group',name:'數字群組',members:['numeric-pet','numeric-other']});savePetGroups(d);handleAction('petGroupFund','numeric-group')}""")
    inspect_fields('group expense')

    # Native text decimals preserve partial edits, selection and exact kg/g switches.
    open_action('quickWeight');f=p.locator('form[data-form=quickWeight]');weight=f.locator('[name=weight_value]')
    weight.tap();p.keyboard.type('3.')
    assert weight.input_value()=='3.' and f.locator('[data-weight-preview]').inner_text()==''
    p.keyboard.type('80');assert weight.input_value()=='3.80'
    weight.evaluate('(e)=>e.setSelectionRange(2,4)');p.keyboard.type('25');assert weight.input_value()=='3.25'
    f.locator('[data-weight-unit]').select_option('g');assert weight.input_value()=='3250' and weight.get_attribute('inputmode')=='numeric'
    f.locator('[data-weight-unit]').select_option('kg');assert weight.input_value()=='3.25' and weight.get_attribute('inputmode')=='decimal'
    weight.focus();p.keyboard.press('Enter')
    assert p.locator('form[data-form=quickWeight]').count()==1 and p.evaluate('meta.state.health_records.length')==0

    # A close warning stops taking space as soon as the user resumes editing.
    p.locator('.modal .close').click();expect(p.locator('[data-draft-warning]')).to_be_visible()
    weight.fill('3.26');assert p.locator('[data-draft-warning]').count()==0 and weight.input_value()=='3.26'
    p.locator('.modal .close').click();expect(p.locator('[data-draft-warning]')).to_be_visible()
    p.locator('[data-action=keepDraft]').click();assert weight.input_value()=='3.26'

    # Use the visible viewport above a native keyboard; the header/save row stay inside it.
    p.evaluate("""()=>{window.__viewportMock=new EventTarget();Object.assign(__viewportMock,{height:390,offsetTop:40});Object.defineProperty(window,'visualViewport',{configurable:true,value:__viewportMock});__viewportMock.addEventListener('resize',syncUsableViewport);syncUsableViewport()}""")
    open_action('observationGroup','elimination')
    assert p.locator('[data-batch-submit]').count()==1
    for scroll in [0,100,5000]:
        p.locator('.modal').evaluate('(e,y)=>e.scrollTop=y',scroll)
        box=p.locator('.modal').bounding_box();header=p.locator('.modal-top').bounding_box();save=p.locator('.batch-savebar').bounding_box()
        assert box['y']>=39 and box['y']+box['height']<=431,(box,header,save)
        assert abs(header['y']-box['y'])<=1 and save['y']+save['height']<=431,(box,header,save)
    p.evaluate('__viewportMock.height=844;__viewportMock.offsetTop=0;syncUsableViewport()')

    # Long share text follows the sheet's scroll rather than trapping vertical swipes.
    p.evaluate("close();shareTextModal('分享測試',Array.from({length:65},(_,i)=>'第 '+i+' 行，測試文字及欄位').join('\\n'),'先核對再分享')")
    box=p.locator('#care-handoff-text')
    for width in [320,390,430]:
        p.set_viewport_size({'width':width,'height':844});p.evaluate("fitSharePreview(document.querySelector('.modal'))")
        assert box.evaluate('(e)=>e.scrollHeight<=e.clientHeight+2')
        assert p.locator('.modal').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
    p.set_viewport_size({'width':390,'height':844});p.evaluate("fitSharePreview(document.querySelector('.modal'))")
    box.focus();box.evaluate('(e)=>e.setSelectionRange(e.value.length,e.value.length)')
    p.locator('.modal').evaluate('(e)=>e.scrollTop=e.scrollHeight')
    before=p.locator('.modal').evaluate('(e)=>[e.scrollTop,e.scrollHeight]');p.keyboard.type('x')
    after=p.locator('.modal').evaluate('(e)=>[e.scrollTop,e.scrollHeight]')
    assert before[1]==after[1] and abs(before[0]-after[0])<10,(before,after)
    assert box.input_value().endswith('x')
    box.fill('手動修改\n第二行');assert box.input_value()=='手動修改\n第二行'
    p.locator('.modal .close').click();expect(p.locator('[data-draft-warning]')).to_be_visible()
    box.fill('繼續修改\n第二行');assert p.locator('[data-draft-warning]').count()==0

    # Same template cannot be inserted repeatedly, including when the quota is full.
    p.evaluate("""()=>{close();meta.state.health_observations=[{id:'template-source',pet_id:'numeric-pet',kind:'water',status:'usual',amount:25,unit:'mL',event_count:null,food_type:'',note:'假資料',occurred_on:localDate(),occurred_at:new Date().toISOString(),utc_offset_minutes:-480,created_at:new Date().toISOString(),revision:1}];observationTemplateSave('template-source');observationTemplateSave('template-source')}""")
    assert p.evaluate('observationTemplates().length')==1
    p.evaluate("()=>{const t=observationTemplates()[0];saveObservationTemplates(Array.from({length:20},(_,i)=>({...t,id:'template-'+i})));observationTemplateSave('template-source')}")
    assert p.evaluate('observationTemplates().length')==20

    # A pending write is clear and cannot be repeated; failure retains the typed value.
    p.set_viewport_size({'width':390,'height':844});open_action('fundDeposit');f=p.locator('form[data-form=fund]');f.locator('[name=amount]').fill('125')
    p.evaluate("()=>{window.__writes=0;window.__originalWrite=write;write=async(...a)=>{window.__writes++;await new Promise((ok,bad)=>{window.__resolveSave=ok;window.__rejectSave=bad});return __originalWrite(...a)}}")
    f.locator('button').last.click();expect(f.locator('button').last).to_have_text('儲存中…')
    f.evaluate('(e)=>e.requestSubmit()');assert p.evaluate('__writes')==1
    expect(f.locator('[data-form-progress]')).to_contain_text('仍在處理',timeout=11000)
    p.locator('.modal .close').click();assert f.count()==1
    p.evaluate("__rejectSave(Error('測試失敗'))")
    expect(f.locator('[data-form-error]')).to_contain_text('測試失敗')
    assert f.locator('[name=amount]').input_value()=='125' and f.locator('[data-form-progress]').count()==0
    expect(f.locator('button').last).to_have_text('保存基金紀錄')
    p.evaluate('()=>{write=__originalWrite}')
    f.locator('button').last.click();f.wait_for(state='detached')
    assert p.evaluate('meta.state.fund_transactions.length')==1 and p.evaluate('meta.state.fund_transactions[0].amount_minor')==12500

    # Pending feedback must keep a two-action save row aligned and reachable.
    open_action('addRoutine');routine=p.locator('form[data-form=routine]');p.locator('[data-action=routinePreset][data-id=deworm]').click()
    p.evaluate("()=>{write=async()=>{await new Promise((ok,bad)=>{window.__rejectRoutine=bad})}}")
    buttons=routine.locator('button[type=submit]');assert buttons.count()==2
    buttons.first.click();expect(routine.locator('[data-form-progress]')).to_be_visible()
    boxes=[buttons.nth(i).bounding_box() for i in range(2)]
    assert abs(boxes[0]['y']-boxes[1]['y'])<=1,boxes
    assert all(box['y']+box['height']<=844 for box in boxes),boxes
    assert buttons.evaluate_all('ns=>ns.every(n=>n.disabled)')
    p.evaluate("__rejectRoutine(Error('測試未儲存'))")
    expect(routine.locator('[data-form-error]')).to_contain_text('測試未儲存')
    assert p.evaluate('meta.state.care_routines.length')==0
    p.evaluate('()=>{write=__originalWrite}')
    assert not errors,errors
    b.close()
print('PASS video numeric coverage, keyboard viewport, single save row, share scroll, safe pending writes and template dedupe')
