"""CC5 real controls / actual local writes, fixed source snapshots, privacy and genuine downloads."""
import hashlib,json,os
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.tracking_review_cases import seed_tracking


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()

def run_visit_agenda_cases(pw,root):
    root=Path(root)
    with document_test_page(pw,root) as (p,site):
        assert b'PawDaysVisitAgenda' in (site/'app.js').read_bytes()
        app_hash=hashlib.sha256((site/'app.js').read_bytes()).hexdigest();print('START CC5 browser='+os.environ.get('PAWDAYS_BROWSER','chromium')+' served-app='+app_hash,flush=True)
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p)
        p.evaluate("""async()=>{
          meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,keep_domain:{zero:0,flag:false}};
          meta.state.health_records=[{id:'va-health',pet_id:'wb-a',kind:'visit',occurred_on:'2026-11-01',weight_kg:0,note:'FAKE original visit'},{id:'va-missing-weight',pet_id:'wb-a',kind:'checkup',occurred_on:'2026-11-02',weight_kg:null,note:'FAKE no weight'}];
          meta.state.health_observations=[{id:'va-observation',pet_id:'wb-a',occurred_on:'2026-11-02',note:'FAKE observation'},{id:'va-foreign',pet_id:'wb-b',occurred_on:'2026-11-02',note:'FOREIGN PRIVATE'}];
          saveDocs([{id:'va-doc',pet_id:'wb-a',category:'checkup',title:'FAKE private report',doc_date:'2026-11-01',note:'PRIVATE DOC NOTE',mime_type:'application/pdf',size_bytes:40,file_name:'fake.pdf',created_at:'2026-11-01T00:00:00.000Z'}]);
          window.__vaSources=JSON.stringify([meta.state.health_records,meta.state.health_observations,meta.state.fund_transactions]);meta.currentPet='wb-a';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='health';saveGuest();render();
        }""")
        # Set document expiry through its real existing edit form (expiry lives in a separate local map).
        p.locator('[data-action=petDocuments]').first.click();p.locator('.modal [data-action=docEdit][data-id=va-doc]').click();document_form=p.locator('form[data-form=docEdit]');document_form.locator('[name=doc_expires]').fill('2026-11-05');document_form.locator('button[type=submit]').click();expect(document_form).to_have_count(0);p.locator('.modal [data-action=close]').click()
        pane=p.locator('[data-visit-agenda]')
        def action(a):return pane.locator(f'[data-va-action="{a}"]')
        def field(k):return pane.locator(f'[data-va-field="{k}"]')
        def click(a):action(a).click()
        def saved():expect(pane.locator('[data-va-status]')).to_contain_text('Saved on this device')
        def open_agenda():
            p.evaluate('close()');p.locator('[data-action=visitAgendaOpen]').click();expect(pane).to_be_visible()
        def agenda():return p.evaluate('currentPet().profile_details.visit_agenda.agendas[0]')
        source_before=p.evaluate('__vaSources');open_agenda();click('clinics');click('add-clinic');click('save-clinic');expect(pane.locator('[data-va-error]')).to_contain_text('valid text')
        for k,v in [('clinic-name','FAKE Alpha Clinic'),('clinic-phone','0123456789'),('clinic-address','PRIVATE FAKE address'),('clinic-note','Owner-selected contact')]:field(k).fill(v)
        click('save-clinic');saved();field('clinic-name').fill('FAKE Alpha Clinic edited');click('save-clinic');saved();click('list');click('clinics');click('add-clinic');field('clinic-name').fill('Unused clinic');click('save-clinic');saved();click('remove-clinic-ask');click('cancel');expect(field('clinic-name')).to_have_value('Unused clinic');click('remove-clinic-ask');click('remove-clinic-confirm');assert p.evaluate('currentPet().profile_details.visit_agenda.clinics.length')==1
        click('list');click('new');click('save');expect(pane.locator('[data-va-error]')).to_contain_text('valid text');field('reason').fill('FAKE questions for a planned visit');p.locator('.modal [data-action=close]').click();click('keep-editing');expect(field('reason')).to_have_value('FAKE questions for a planned visit');field('when').fill('2026-11-07T09:30');field('clinic').select_option(index=1);field('status').select_option('planned')
        q=pane.locator('[data-va-question]').first.get_attribute('data-va-question')
        for k,v in [('q-'+q,'What should we discuss?'),('detail-'+q,'=ORIGINAL owner details'),('answer-'+q,'Owner transcribed reply'),('answer-at-'+q,'2026-11-06T18:15')]:field(k).fill(v)
        field('provenance-'+q).select_option('owner_recollection');field('qstate-'+q).select_option('followup');click('add-question');q2=pane.locator('[data-va-question]').last.get_attribute('data-va-question');field('q-'+q2).fill('Draft extra question');pane.locator(f'[data-va-action=remove-question][data-va-id="{q2}"]').click();click('cancel');expect(field('q-'+q2)).to_have_value('Draft extra question');pane.locator(f'[data-va-action=remove-question][data-va-id="{q2}"]').click();click('remove-confirm')
        pane.locator('details').first.locator('summary').click();pane.locator('[data-va-check="source:health_records:va-health"]').check();pane.locator('[data-va-check="source:health_observations:va-observation"]').check();assert pane.locator('[data-va-check="source:health_observations:va-foreign"]').count()==0
        pane.locator('[data-va-check="doc:va-doc"]').check();field('previous').select_option('va-health');field('estimate').fill('-1');click('save');expect(pane.locator('[data-va-error]')).to_contain_text('nonnegative');field('estimate').fill('0');field('currency').select_option('USD');field('estimate-note').fill('FAKE estimate only')
        click('add-followup');fid=pane.locator('[data-va-followup]').first.get_attribute('data-va-followup');field('flabel-'+fid).fill('Owner-selected follow-up');field('fwhen-'+fid).fill('2026-11-08T15:45');field('fnote-'+fid).fill('No treatment inferred');field('fstate-'+fid).select_option('pending');click('add-followup');f2=pane.locator('[data-va-followup]').last.get_attribute('data-va-followup');pane.locator(f'[data-va-action=remove-followup][data-va-id="{f2}"]').click();click('remove-confirm')
        field('chart-from').fill('2026-11-01');field('chart-to').fill('2026-11-02');click('check-documents');expect(pane.locator('[data-va-document-status]')).to_contain_text('Original missing');click('chart');expect(pane.locator('[data-va-charts]')).to_contain_text('1/2');assert field('estimate').input_value()=='0.00'
        # Exercise the actual persistence failure path, without replacing write or its transaction logic.
        p.evaluate("""()=>{window.__vaSet=Storage.prototype.setItem;window.__vaFail=true;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY&&window.__vaFail)throw new DOMException('FAKE storage quota','QuotaExceededError');return __vaSet.call(this,k,v)}}""")
        click('save');expect(pane.locator('[data-va-error]')).not_to_be_empty();assert p.evaluate('currentPet().profile_details.visit_agenda.agendas.length')==0;expect(field('reason')).to_have_value('FAKE questions for a planned visit')
        p.evaluate('window.__vaFail=false');click('save');saved();p.evaluate('()=>{Storage.prototype.setItem=__vaSet;}');a=agenda();assert a['questions'][0]['answered_at']=='2026-11-06T10:15:00.000Z';assert len(a['source_refs'])==2;assert a['estimate']=={'amount_minor':0,'currency':'USD','note':'FAKE estimate only'};assert a['chart_snapshots'][0]['zero_count']==1
        pane.locator(f'[data-va-action=link-reminder][data-va-id="{fid}"]').click();click('cancel');pane.locator(f'[data-va-action=link-reminder][data-va-id="{fid}"]').click();click('reminder-confirm');saved();assert p.evaluate('PawDaysVisitAgenda.reminderRows(currentPet().profile_details.visit_agenda,currentPet().id).length')==1
        field('when').fill('2026-11-07T10:15');click('save');saved();assert agenda()['history'][-1]['kind']=='rescheduled';field('status').select_option('cancelled');click('save');saved();assert p.evaluate('PawDaysVisitAgenda.reminderRows(currentPet().profile_details.visit_agenda,currentPet().id).length')==0;field('status').select_option('completed');click('save');saved()
        click('report');expect(pane.locator('[data-va-download]')).to_be_visible()
        with p.expect_download() as task:pane.locator('[data-va-download]').click()
        private_bytes=Path(task.value.path()).read_bytes();shared=json.loads(private_bytes);assert 'clinic' not in shared;assert 'answer' not in shared['questions'][0];assert 'source_refs' not in shared
        with p.expect_download() as task:pane.locator('[data-va-readable]').click()
        readable_private=Path(task.value.path()).read_text();assert 'Visit agenda' in readable_private;assert 'What should we discuss?' in readable_private;assert '0123456789' not in readable_private
        for key in ['records','charts','documents','previous_visit','estimate','answers','contacts']:pane.locator(f'[data-va-check="share:{key}"]').check()
        click('report')
        with p.expect_download() as task:pane.locator('[data-va-download]').click()
        full_bytes=Path(task.value.path()).read_bytes();full=json.loads(full_bytes);assert full['clinic']['phone']=='0123456789';assert full['questions'][0]['answer']=='Owner transcribed reply';assert len(full['source_refs'])==2
        pane.locator('[data-va-check="share:contacts"]').uncheck();expect(pane.locator('[data-va-download]')).to_have_count(0);expect(pane.locator('[data-va-readable]')).to_have_count(0);pane.locator('[data-va-check="share:contacts"]').check();click('report')
        # Every theme and mobile width uses the real editor; record actual copied app bytes.
        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        for mode,accent,surface in themes:
            p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(x));applyAppearance()}",{'mode':mode,'accent':accent,'surface':surface})
            issues=p.evaluate("PawDaysControlAudit.inspect({scope:document.querySelector('[data-visit-agenda]')}).issues.filter(i=>i.kind!=='possible-duplicate-action')");assert not issues,(mode,accent,surface,issues,pane.locator('input').evaluate_all("ns=>ns.filter(n=>!n.getAttribute('aria-label')&&!(n.labels&&[...n.labels].some(l=>l.textContent.trim()))).map(n=>n.outerHTML)"))
        for width in [320,390,430]:
            p.set_viewport_size({'width':width,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        p.set_viewport_size({'width':390,'height':844});p.add_style_tag(content='[data-visit-agenda]{font-size:200%}');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        evidence=os.environ.get('PAWDAYS_EVIDENCE_DIR');browser=os.environ.get('PAWDAYS_BROWSER','chromium')
        if evidence:
            out=Path(evidence);out.mkdir(parents=True,exist_ok=True);p.screenshot(path=str(out/f'cc5-{browser}-390-dark.png'),full_page=True);(out/f'cc5-{browser}-app.sha256').write_text(app_hash+'\n');(out/f'cc5-{browser}-private.json').write_bytes(private_bytes);(out/f'cc5-{browser}-readable-private.txt').write_text(readable_private);(out/f'cc5-{browser}-full.json').write_bytes(full_bytes)
        click('archive-ask');click('cancel');click('archive-ask');click('archive-confirm');saved();assert agenda()['status']=='archived';expect(action('save')).to_have_count(0);click('list');click('edit');expect(pane).to_contain_text('Archived agenda')
        p.evaluate('close()');p.reload(wait_until='domcontentloaded');p.locator('.tabbar [data-tab=health]').click();p.locator('[data-action=visitAgendaOpen]').click();click('edit');expect(pane).to_contain_text('Archived agenda');assert p.evaluate('JSON.stringify([meta.state.health_records,meta.state.health_observations,meta.state.fund_transactions])')==source_before
        if evidence:
            for mode in ['light','dark']:
                p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:x,accent:'forest',surface:'soft'}));applyAppearance()}",mode);p.set_viewport_size({'width':390,'height':844});p.locator('.modal').evaluate('n=>n.scrollTop=0');p.screenshot(path=str(out/f'cc5-{browser}-390-{mode}-editor.png'),full_page=True);p.locator('.modal [data-action=close]').click()
                for tab in ['home','diary','health','walk','fund']:
                    pd_nav(p,tab);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.screenshot(path=str(out/f'cc5-{browser}-390-{mode}-{tab}.png'),full_page=True)
                p.locator('.tabbar [data-tab=health]').click();p.locator('[data-action=visitAgendaOpen]').click();click('edit')
        assert p.evaluate('currentPet().profile_details.keep_domain')=={'zero':0,'flag':False}
        p.evaluate("()=>{close();meta.currentPet='wb-a';meta.tab='health';render()}");p.locator('[data-action=visitAgendaOpen]').click();click('new');field('reason').fill('Discarded test draft');p.locator('.modal [data-action=close]').click();click('discard-leave');expect(pane).to_have_count(0);p.locator('[data-action=visitAgendaOpen]').click();click('new');field('reason').fill('Stale draft');before=p.evaluate('JSON.stringify(meta.state.pets)');p.evaluate("()=>{meta.currentPet='wb-b';render()}");expect(pane).to_have_count(0);assert p.evaluate('JSON.stringify(meta.state.pets)')==before
        assert not errors,errors
        print('PASS CC5 UI: actual clinic CRUD, planned visit save and invalid/quota retry, questions/answers/time/provenance, canonical observations, zero/unknown charts, selected documents/previous visit, zero USD estimate, follow-ups/reminder adapter, reschedule/cancel, true private/full downloads, archive/reload, scope and 20 themes/mobile. app='+app_hash,flush=True)
