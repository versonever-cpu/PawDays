"""Five-cycle workbench: real localhost UI, synthetic data, downloads, scope and source preservation."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def assert_workbench_sync(root):
    manifest=json.loads((root/'features/care-workbench-manifest.json').read_text())
    source='\n'.join((root/name).read_text().rstrip() for name in manifest['sources'])
    begin,end='/* CARE_WORKBENCH_GENERATED_BEGIN */','/* CARE_WORKBENCH_GENERATED_END */'
    app=(root/'app.js').read_text()
    assert app.count(begin)==app.count(end)==1
    assert app[app.index(begin):app.index(end)+len(end)]==begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysWorkbench.install();\n"+end


def seed(page):
    page.clock.set_fixed_time('2026-11-09T12:00:00+08:00')
    page.wait_for_function('renderedLocalDay===localDate()')  # the app redraws the page once when the day changes; a tap during that redraw is lost
    page.evaluate("""()=>{
      meta.state.pets=[{id:'wb-a',name:'Mochi',species:'cat',joined_on:'2024-01-01',profile_details:{currency:'USD'}},{id:'wb-b',name:'Biscuit',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='wb-a';meta.tab='home';
      const base={pet_id:'wb-a',dose:'Owner-entered label',instructions:'PRIVATE DIRECTIONS',active:true,start_on:'2026-11-09',end_on:'',repeat_kind:'daily',reminder_time:'08:00',created_at:'2026-01-01T00:00:00Z'};
      meta.state.medications=[{...base,id:'wb-med-a',name:'Fake A',dose_times:['08:00','20:00']},{...base,id:'wb-med-b',name:'Fake B',repeat_kind:'weekly',weekdays:[1,3,5]},{...base,id:'wb-med-c',name:'Inactive',active:false},{...base,id:'wb-med-d',name:'Ended',start_on:'2026-01-01',end_on:'2026-11-08'},{...base,id:'wb-med-e',name:'Time missing',reminder_time:''},{...base,id:'wb-med-g',name:'Once date missing',start_on:'',repeat_kind:'once',reminder_time:'09:00'},{...base,id:'foreign-med',pet_id:'wb-b',name:'FOREIGN PRIVATE'}];
      saveGuest();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render();
      window.__wbOriginal=JSON.stringify(meta.state);window.__wbStored=localStorage.getItem(STORE_KEY);
    }""")


def open_tool(page,name):
    page.evaluate("close();handleAction('account')")
    page.locator('[data-wb-open]').click()
    page.locator(f'[data-wb-tool="{name}"]').click()
    expect(page.locator(f'[data-care-workbench="{name}"]')).to_be_visible()


def download(page,kind):
    page.locator(f'[data-wb-export={kind}]').click()
    link=page.locator('[data-wb-download]');expect(link).to_be_visible()
    page.locator('[data-wb-ready] summary').click()
    preview=page.locator('[data-wb-ready] pre').text_content()
    with page.expect_download() as task:link.click()
    raw=Path(task.value.path()).read_bytes()
    assert raw.decode('utf-8-sig')==preview
    return raw


def check_workbench_ui(page,root):
    page.add_script_tag(content=(Path(root)/'tests/fixtures/control_accessibility_audit.js').read_text())
    themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
    for theme in themes:
        page.evaluate("([mode,accent,surface])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent,surface}));applyAppearance()}",list(theme))
        report=page.locator('[data-care-workbench]').evaluate('n=>PawDaysControlAudit.inspect({scope:n})')
        problems=[p for p in report['issues'] if p['kind']!='possible-duplicate-action']
        assert not problems,(theme,problems)
    for width in (320,390,430):
        page.set_viewport_size({'width':width,'height':844});assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
    page.add_style_tag(content='html{font-size:200%}')
    assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')


def run_medication_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p);open_tool(p,'medication')
        box=lambda k:p.locator(f'[data-wb-input="{k}"]')
        action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        raw=download(p,'csv');rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        assert len(rows)==17,[(r['medicine'],r['time']) for r in rows]
        assert {r['medicine'] for r in rows}=={'Fake A','Fake B'}
        assert all(not r['entered_instructions'] for r in rows)
        assert 'FOREIGN' not in raw.decode() and 'PRIVATE DIRECTIONS' not in raw.decode()
        assert 'Once date missing' in p.locator('[data-wb-output]').inner_text()
        assert 'No explicit time' in p.locator('[data-wb-output]').inner_text()
        assert 'Same-time groups' in p.locator('[data-wb-output]').inner_text()
        assert not any(r['date']<'2026-11-09' for r in rows)
        box('query').fill('Fake A');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('build').click();assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==14
        box('query').fill('')
        p.locator('[data-wb-input=medicine][value=wb-med-b]').uncheck();action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==14
        p.locator('[data-wb-input=medicine][value=wb-med-b]').check()
        for n in p.locator('[data-wb-input=weekday]').all():n.uncheck()
        p.locator('[data-wb-input=weekday][value="1"]').check();action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==3
        for n in p.locator('[data-wb-input=weekday]').all():n.check()
        box('to').fill('2026-12-10');action('build').click()
        expect(p.locator('[data-wb-error]')).to_contain_text('31 days')
        assert box('to').input_value()=='2026-12-10'
        expect(p.locator('[data-wb-export=csv]')).to_be_disabled()
        action('seven').click();action('build').click()
        box('group').select_option('medicine');box('instructions').check();box('inactive').check();action('build').click()
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(rows)==17 and all(r['entered_instructions']=='PRIVATE DIRECTIONS' for r in rows)
        assert 'Not scheduled as doses' in p.locator('[data-wb-output]').inner_text()
        calendar=download(p,'ics').decode();assert calendar.count('BEGIN:VEVENT')==17 and 'RRULE' not in calendar and 'FOREIGN' not in calendar
        assert 'DTSTART:20261109T080000' in calendar
        box('group').select_option('time');action('thirty').click();action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==73
        box('query').fill('no such medicine');action('build').click()
        expect(p.locator('[data-wb-export=ics]')).to_be_disabled()
        action('reset').click();assert box('query').input_value()==''
        for n in p.locator('[data-wb-input=medicine]').all():n.uncheck()
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Select at least one medicine')
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored')
        for width in (320,390,430):
            p.set_viewport_size({'width':width,'height':844});assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        p.add_style_tag(content='html{font-size:200%}')
        assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        assert all(h>=43.9 for h in p.locator('[data-care-workbench] button:visible,.wb-check:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
        check_workbench_ui(p,root)
        p.evaluate("meta.currentPet='wb-b';render()")
        expect(p.locator('[data-care-workbench]')).to_have_count(0)
        assert not errors,errors
        print('PASS cycle 1: ten medication plan features, actual fields/buttons, CSV/ICS, incomplete legacy schedules, phone layout and unchanged records',flush=True)


def run_care_workbench_cases(pw,root):
    root=Path(root);assert_workbench_sync(root)
    run_medication_cases(pw,root)
    from fixtures.care_workbench_care_cases import run_care_cases
    run_care_cases(pw,root)
    from fixtures.care_workbench_fund_cases import run_fund_cases
    run_fund_cases(pw,root)
    from fixtures.care_workbench_quality_cases import run_quality_cases
    run_quality_cases(pw,root)
    from fixtures.care_workbench_inspector_cases import run_inspector_cases
    run_inspector_cases(pw,root)
    from fixtures.care_workbench_recording_policy_cases import run_recording_policy_cases
    run_recording_policy_cases(pw,root)
