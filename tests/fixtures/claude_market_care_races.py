"""Real controls with delayed fake Supabase promises; no real account or cloud writes."""


def run_market_care_races(page, cloud, pdf):
    modal = lambda: page.locator('.modal')
    evidence = []

    def mark(case):
        evidence.append(case)
        print('PASS market-care race:', case, flush=True)

    def reset():
        page.evaluate("close();mcState.docs.clear();mcState.loading.clear();mcState.failed.clear();document.getElementById('toast').textContent=''")
        page.evaluate(cloud)
        page.wait_for_function("mcState.loading.size===0")

    def document():
        reset()
        page.evaluate("""()=>{const d={id:'qa-doc',owner_id:'u-owner',pet_id:'p-own',category:'insurance',title:'PRIVATE A PDF',doc_date:localDate(),mime_type:'application/pdf',size_bytes:100,pages:1,object_path:'u-owner/p-own/private.pdf',revision:1,created_at:new Date().toISOString()};__docs=[d];mcState.docs.clear()}""")
        page.evaluate("handleAction('petDocuments')")
        page.wait_for_selector('.modal [data-action=docOpen]')

    def add_form():
        reset()
        page.evaluate("handleAction('petDocuments')")
        modal().locator('[data-action=docAdd]').click()
        form = modal().locator('form[data-form=docAdd]')
        form.locator('[name=doc_file]').set_input_files({'name': 'private.pdf', 'mimeType': 'application/pdf', 'buffer': pdf})
        form.locator('[name=doc_category]').select_option('insurance')
        form.locator('[name=doc_title]').fill('PRIVATE A PDF')
        return form

    def change_account():
        page.evaluate("close();meta.user={id:'u-other',email:'other@example.invalid'};meta.state=fresh();meta.state.pets.push({id:'p-other',owner_id:'u-other',name:'Account B pet',species:'cat',joined_on:'2025-01-01'});meta.currentPet='p-other';meta.tab='health';render()")

    # A late signed bearer URL must never reopen an old private sheet.
    for kind in ['close', 'pet', 'account', 'error']:
        document()
        page.evaluate("__signedStarted=false;__signedReturned=false;__store.createSignedUrl=async()=>{__signedStarted=true;const result=await new Promise(resolve=>{window.__finishSigned=resolve});__signedReturned=true;return result};0")
        modal().locator('[data-action=docOpen]').click()
        page.wait_for_function('__signedStarted')
        if kind == 'account':
            change_account()
        elif kind == 'pet':
            page.evaluate("close();meta.state.pets.push({id:'p-second',owner_id:'u-owner',name:'Second pet',species:'dog',joined_on:'2025-01-01'});meta.currentPet='p-second';render()")
        else:
            modal().locator('[data-action=close]').click()
        page.evaluate("__finishSigned(" + ("{data:null,error:{message:'late fake failure'}}" if kind == 'error' else "{data:{signedUrl:'https://example.invalid/PRIVATE-A-TOKEN'},error:null}") + ")")
        page.wait_for_function('__signedReturned')
        page.wait_for_timeout(50)
        assert modal().count() == 0, f'{kind}: late private document reopened'
        assert page.locator('[href*="PRIVATE-A-TOKEN"]').count() == 0
        mark('signed-url-' + kind)

    # Changing an input after submit must not upload the earlier private file.
    for kind in ['input', 'account', 'file']:
        form = add_form()
        if kind == 'file':
            page.evaluate(r"""()=>{const input=document.querySelector('[name=doc_file]'),dt=new DataTransfer();dt.items.add(new File(['%PDF-1.4\nA\n%%EOF'],'same.pdf',{type:'application/pdf',lastModified:1234}));input.files=dt.files;input.dispatchEvent(new Event('change',{bubbles:true}))}""")
        page.evaluate("__getStarted=false;getClient=async()=>{__getStarted=true;return new Promise(resolve=>{window.__finishGet=resolve})};__calls.length=0")
        form.locator('button[type=submit]').click()
        page.wait_for_function('__getStarted')
        if kind == 'input':
            form.locator('[name=doc_title]').fill('Changed during preparation')
        elif kind == 'file':
            page.evaluate(r"""()=>{const input=document.querySelector('[name=doc_file]'),dt=new DataTransfer();dt.items.add(new File(['%PDF-1.4\nB\n%%EOF'],'same.pdf',{type:'application/pdf',lastModified:1234}));input.files=dt.files;input.dispatchEvent(new Event('change',{bubbles:true}))}""")
        else:
            change_account()
        page.evaluate('__finishGet(__client);getClient=async()=>__client;0')
        page.wait_for_timeout(100)
        assert page.evaluate("__calls.filter(c=>c.upload||c.op==='insert').length") == 0, kind
        mark('upload-preparation-' + kind)

    # An already-started upload stays attributed to A and cannot insert under B.
    form = add_form()
    page.evaluate("__uploadStarted=false;__uploadReturned=false;__calls.length=0;__store.upload=async(path)=>{__calls.push({upload:path});__uploadStarted=true;const result=await new Promise(resolve=>{window.__finishUpload=resolve});__uploadReturned=true;return result};0")
    form.locator('button[type=submit]').click()
    page.wait_for_function('__uploadStarted')
    assert page.evaluate("__calls.find(c=>c.upload).upload.startsWith('u-owner/p-own/')")
    change_account()
    page.evaluate('__finishUpload({error:null})')
    page.wait_for_function('__uploadReturned')
    page.wait_for_timeout(50)
    assert page.evaluate("__calls.filter(c=>c.op==='insert'||c.remove).length") == 0
    assert modal().count() == 0
    mark('upload-in-flight-account-change')

    # Error, empty success and rejection are independently unconfirmed removals.
    for kind in ['error', 'empty', 'rejected']:
        form = add_form()
        response = {
            'error': "return {data:null,error:{message:'cleanup denied'}}",
            'empty': "return {data:[],error:null}",
            'rejected': "throw Error('fake cleanup rejected')",
        }[kind]
        page.evaluate("__failInsert=true;__store.remove=async paths=>{__calls.push({remove:paths});" + response + "};0")
        form.locator('button[type=submit]').click()
        page.wait_for_function("document.getElementById('toast').textContent.includes('清理尚未確認')||document.getElementById('toast').textContent.includes('cleanup is not confirmed')")
        assert '已移除剛上傳' not in page.locator('#toast').inner_text()
        assert page.evaluate('__docs.length') == 0
        assert page.evaluate('__calls.filter(c=>c.remove).length') == 1
        mark('cleanup-failure-truthful-' + kind)

    # A deleted row does not imply its object or cleanup queue is confirmed.
    for kind in ['empty-removal', 'rpc-error']:
        document()
        if kind == 'empty-removal':
            page.evaluate("__removeEmpty=true")
        else:
            page.evaluate("__client.rpc=async(fn,args)=>{__calls.push({rpc:fn,args});return {data:null,error:{message:'fake confirm failure'}}};0")
        modal().locator('[data-action=docEdit]').click()
        modal().locator('[data-action=docDeleteAsk]').click()
        modal().locator('[data-action=docDeleteNow]').click()
        page.wait_for_function("document.getElementById('toast').textContent.includes('清理尚未確認')||document.getElementById('toast').textContent.includes('cleanup is not confirmed')")
        assert page.evaluate('__docs.length') == 0
        assert page.evaluate("__calls.some(c=>c.rpc==='pawdays_storage_cleanup_confirm')") is (kind == 'rpc-error')
        mark('delete-cleanup-unconfirmed-' + kind)

    def family():
        reset()
        page.evaluate("""()=>{const now=new Date().toISOString();meta.sharing={available:true,rows:[{pet_id:'p-own',owner_id:'u-owner',member_id:'u-member',display_name:'Family',can_dose:true,created_at:now}]};meta.state.medications.push({id:'qa-med',pet_id:'p-own',owner_id:'u-owner',name:'Family medication',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',created_at:now});meta.state.medication_logs.push({id:'qa-log',pet_id:'p-own',owner_id:'u-owner',recorded_by:'u-member',medication_id:'qa-med',dose_on:localDate(),dose_time:medSlots(meta.state.medications.at(-1))[0]||null,status:'taken',revision:1,given_at:now,created_at:now});render();todayTasksModal()}""")
        modal().locator('[data-completed] summary').click()
        page.evaluate("window.__originalTaskSession=document.querySelector('.modal')._taskSession")
        modal().locator('[data-action=dose][data-id=qa-med]').click()
        page.wait_for_selector('.modal [data-mc-undo]')

    # The confirmation must refer to exactly the record that was displayed.
    changes = {
        'removed': "meta.state.medication_logs=[]",
        'status': "meta.state.medication_logs[0].status='skipped'",
        'replacement-id': "meta.state.medication_logs[0].id='replacement-log'",
        'revision': "meta.state.medication_logs[0].revision=2",
    }
    for kind, change in changes.items():
        family()
        page.evaluate(change + ';__calls.length=0;render()')
        modal().locator('[data-action=mcDoseUndo]').click()
        page.wait_for_timeout(100)
        assert page.evaluate("__calls.filter(c=>c.table==='medication_logs').length") == 0, kind
        assert modal().locator('.all-tasks').count() == 1
        mark('family-stale-' + kind)

    # Keep, X, Escape and backdrop all preserve given and restore the same task view.
    for method in ['keep', 'close', 'escape', 'backdrop']:
        family()
        if method == 'keep':
            modal().locator('[data-action=mcClose]').click()
        elif method == 'close':
            modal().locator('[data-action=close]').click()
        elif method == 'escape':
            page.keyboard.press('Escape')
        else:
            page.locator('.modal-backdrop').click(position={'x': 2, 'y': 2})
        page.wait_for_selector('.modal .all-tasks')
        assert page.evaluate("meta.state.medication_logs[0].status") == 'taken'
        assert page.evaluate("document.querySelector('.modal')._taskSession===__originalTaskSession")
        assert modal().locator('[data-completed]').get_attribute('open') is not None
        assert page.evaluate("document.activeElement?.dataset.action==='dose'&&document.activeElement?.dataset.id==='qa-med'")
        mark('family-return-' + method)

    # Link Google may not start for a replacement identity after getClient resolves.
    reset()
    page.evaluate("handleAction('account')")
    page.wait_for_selector('.modal [data-action=mcLinkGoogle]')
    page.evaluate("__getStarted=false;__calls.length=0;getClient=async()=>{__getStarted=true;return new Promise(resolve=>{window.__finishGet=resolve})};0")
    modal().locator('[data-action=mcLinkGoogle]').click()
    page.wait_for_function('__getStarted')
    change_account()
    page.evaluate('__finishGet(__client);getClient=async()=>__client;0')
    page.wait_for_timeout(100)
    assert page.evaluate("__calls.some(c=>c.link)") is False
    mark('google-link-stale-account')

    # The SDK must not auto-redirect before our post-response identity/view check.
    for kind in ['account', 'close']:
        reset()
        page.evaluate("handleAction('account')")
        page.wait_for_selector('.modal [data-action=mcLinkGoogle]')
        page.evaluate("__linkStarted=false;__linkReturned=false;__calls.length=0;__client.auth.linkIdentity=async options=>{__calls.push({link:options.provider,skipRedirect:options.options?.skipBrowserRedirect});__linkStarted=true;const result=await new Promise(resolve=>{window.__finishLink=resolve});__linkReturned=true;return result};0")
        modal().locator('[data-action=mcLinkGoogle]').click()
        page.wait_for_function('__linkStarted')
        assert page.evaluate('__calls.find(c=>c.link).skipRedirect') is True
        if kind == 'account':
            change_account()
        else:
            modal().locator('[data-action=close]').click()
        page.evaluate("__finishLink({data:{url:'https://accounts.google.com/o/oauth2/v2/auth?state=late-synthetic'},error:null});0")
        page.wait_for_function('__linkReturned')
        page.wait_for_timeout(50)
        assert page.evaluate('__calls.filter(c=>c.navigate).length') == 0
        mark('google-response-stale-' + kind)

    reset()
    page.evaluate("handleAction('account')")
    page.wait_for_selector('.modal [data-action=mcLinkGoogle]')
    page.evaluate("__calls.length=0;__client.auth.linkIdentity=async()=>({data:{url:'javascript:alert(1)'},error:null});0")
    modal().locator('[data-action=mcLinkGoogle]').click()
    page.wait_for_function("document.getElementById('toast').textContent.includes('綁定連結無法使用')||document.getElementById('toast').textContent.includes('linking URL is unavailable')")
    assert page.evaluate('__calls.filter(c=>c.navigate).length') == 0
    mark('google-reject-non-https-url')

    # Account linking is also available before a cloud owner adds their first pet.
    reset()
    page.evaluate("close();meta.state=fresh();meta.currentPet=null;render();handleAction('account')")
    page.wait_for_selector('.modal [data-action=mcLinkGoogle]')
    modal().locator('[data-action=mcLinkGoogle]').click()
    page.wait_for_function("__calls.some(c=>c.link==='google'&&c.skipRedirect===true)&&__calls.some(c=>c.navigate)")
    mark('google-link-zero-pets')

    print('PASS market-care async race controls:', len(evidence), ', '.join(evidence))
