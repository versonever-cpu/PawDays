"""Cycle 9: actual profile field selection, redaction and four real downloads."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def run_ten_profilepack_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("""()=>{Object.assign(currentPet(),{name:'=Mochi <script>',birthday:'2018-03-01',breed:'Mixed',sex:'female',neutered:false,microchip_no:'900123456789012',allergies:'PRIVATE ALLERGY',care_notes:'PRIVATE CARE',profile_details:{memo:'PRIVATE MEMO',emergency:{chip:'EM-PRIVATE-CHIP',clinic:'PRIVATE CLINIC',clinic_phone:'+886 PRIVATE PHONE',contact_name:'PRIVATE CONTACT',contact_phone:'PRIVATE CONTACT PHONE'}}});saveGuest();window.__profileBefore=JSON.stringify(meta.state);window.__profileStored=localStorage.getItem(STORE_KEY)}""")
        instrument_tracking(p);open_tool(p,'profilepack')
        box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        for field in box('section').all():
            original=field.is_checked();field.set_checked(not original);field.set_checked(original)
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();text=json.dumps(report,ensure_ascii=False)
        assert report['schema']=='pawdays-profile-sharing-draft' and 'PRIVATE' not in text and '900123456789012' not in text
        age=next(r for r in report['fields'] if r['section']=='age');assert age['raw_value']==104 and age['precision']=='calendar_month' and age['source_date']=='2018-03-01'
        assert all('source_key' not in r for r in report['fields'])
        assert report['omitted_fields'] and all(set(r)=={'field','reason'} for r in report['omitted_fields'])
        # A private field never becomes selected merely because a query matches it.
        box('query').fill('PRIVATE PHONE');action('build').click();expect(p.locator('[data-wb-export=json]')).to_be_disabled()
        assert 'PRIVATE PHONE' not in p.locator('[data-wb-output]').inner_text()
        box('query').fill('');action('preset-care').click();report=build()
        assert {'identity','age','health','care'}==set(report['selected_sections']) and 'PRIVATE CARE' in json.dumps(report)
        assert 'PRIVATE CONTACT' not in json.dumps(report)
        no=next(r for r in report['fields'] if r['field']=='Neutering status');assert no['raw_value'] is False and no['value']=='No'
        action('preset-vet').click();report=build();assert 'PRIVATE ALLERGY' in json.dumps(report) and 'PRIVATE CARE' not in json.dumps(report)
        action('preset-basic').click();report=build();assert 'PRIVATE' not in json.dumps(report)
        # Each optional section is explicitly chosen; source chips stay distinct.
        for key in ['health','care','memo','contact','chip']:p.locator(f'[data-wb-input=section][value={key}]').check()
        box('sources').check();box('order').select_option('contact');report=build()
        assert report['fields'][0]['section']=='contact'
        assert all('source_key' in r for r in report['fields'])
        assert next(r for r in report['fields'] if r['source_key']=='chip_profile')['raw_value']=='900123456789012'
        assert next(r for r in report['fields'] if r['source_key']=='chip_emergency')['raw_value']=='EM-PRIVATE-CHIP'
        box('order').select_option('care');report=build();assert report['fields'][0]['section']=='care'
        box('order').select_option('identity');report=build();assert report['fields'][0]['section']=='identity'
        message='<script>window.__profileXss=1</script>\n=SUM(1,2)'
        box('message').fill(message);report=build();assert message not in json.dumps(report)
        box('message-included').check();report=build();assert report['fields'][-1]['raw_value']==message
        raw=download(p,'csv').decode('utf-8-sig');rows=list(csv.DictReader(io.StringIO(raw)))
        assert any(r['value'].startswith("'=Mochi") for r in rows)
        assert len(rows)==len(report['fields'])
        plain=download(p,'txt').decode();assert message in plain and 'PRIVATE CONTACT' in plain
        html=download(p,'html').decode();assert '<script>' not in html and '&lt;script&gt;' in html
        view=p.context.new_page();view.set_content(html);assert view.evaluate('window.__profileXss') is None;view.close()
        box('query').fill('not a matching value');action('build').click();expect(p.locator('[data-wb-export=html]')).to_be_disabled()
        box('query').fill('');box('empty').check();report=build();assert report['fields']
        box('reference').fill('2099-01-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('through today');assert box('reference').input_value()=='2099-01-01'
        action('reset').click();assert box('message').input_value()=='';expect(box('message-included')).not_to_be_checked()
        for field in box('section').all():field.uncheck()
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least one section')
        action('preset-basic').click();report=build();assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__profileBefore && localStorage.getItem(STORE_KEY)===__profileStored')
        # Reference age uses a saved estimate without fabricating a birthday.
        p.evaluate("currentPet().birthday='';currentPet().profile_details.age_estimate={months:18,precision:'month',as_of:'2026-10-09'};saveGuest()")
        action('reset').click();report=build();age=next(r for r in report['fields'] if r['section']=='age')
        assert age['raw_value']==19 and age['precision']=='estimated_month' and age['source_date']=='2026-10-09'
        assert not any(r['field']=='Saved birthday' for r in report['fields'])
        p.evaluate("currentPet().birthday='2018-03-01';currentPet().profile_details.stopped_on='2025-02-15';saveGuest()")
        action('reset').click();report=build();age=next(r for r in report['fields'] if r['section']=='age');assert age['raw_value']==83 and age['reference_date']=='2025-02-15'
        p.evaluate("currentPet().care_notes='Changed elsewhere';saveGuest()")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=profilepack]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,root,9,['section','reference','order','query','empty','sources','message','message-included'],['build','reset','launcher','preset-basic','preset-care','preset-vet'])
        print('PASS cycle 9 profilepack: ten field-level sharing capabilities, all controls, four real files, explicit private opt-ins, false and age evidence, HTML escaping, source guards, 20 themes and original records preserved',flush=True)
