from playwright.sync_api import expect
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.document_browser_cases import document_test_page
import csv,io


def run_care_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("""()=>{const base={pet_id:'wb-a',kind:'custom',repeat_every:1,repeat_times:2,anchor:'fixed',paused:false,note:'PRIVATE CARE NOTE',created_at:'2026-01-01T00:00:00Z'};meta.state.care_routines=[
         {...base,id:'care-month',title:'Monthly care',repeat_unit:'month',next_due_on:'2026-01-31',schedule_anchor_on:'2026-01-31'},
         {...base,id:'care-next',title:'Next only',kind:'bath',repeat_times:1,anchor:'done',repeat_unit:'week',next_due_on:'2026-02-02'},
         {...base,id:'care-paused',title:'Paused fake',paused:true,repeat_unit:'day',next_due_on:'2026-02-01'},
         {...base,id:'care-invalid',title:'Invalid interval',repeat_unit:'day',repeat_every:0,next_due_on:'2026-02-01'},
         {...base,id:'care-other',pet_id:'wb-b',title:'FOREIGN PRIVATE',repeat_unit:'day',next_due_on:'2026-02-01'}];saveGuest();window.__wbOriginal=JSON.stringify(meta.state);window.__wbStored=localStorage.getItem(STORE_KEY)}""")
        open_tool(p,'care');box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        box('from').fill('2026-01-31');box('to').fill('2026-04-30');action('build').click()
        expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
        assert len(rows)==5,rows
        assert [r['date'] for r in rows if r['item']=='Monthly care']==['2026-01-31','2026-02-28','2026-03-31','2026-04-30']
        assert sum(int(r['entered_repetitions']) for r in rows)==9
        assert all(not r['note'] for r in rows) and 'FOREIGN PRIVATE' not in str(rows)
        assert 'Completion-based schedule limits' in p.locator('[data-wb-output]').inner_text()
        assert 'Invalid interval' in p.locator('[data-wb-output]').inner_text()
        box('anchor').select_option('completion');action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==1
        box('anchor').select_option('fixed');box('notes').check();action('build').click()
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(rows)==4 and all(r['note']=='PRIVATE CARE NOTE' for r in rows)
        calendar=download(p,'ics').decode();assert calendar.count('BEGIN:VEVENT')==4 and 'DTSTART;VALUE=DATE:20260228' in calendar and 'RRULE' not in calendar
        box('anchor').select_option('');box('kind').select_option('bath');action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==1
        box('kind').select_option('');box('paused').check();action('build').click()
        assert 'Paused fake' in p.locator('[data-wb-output]').inner_text()
        box('from').fill('2026-02-01');action('build').click()
        assert 'Outstanding dates before the range' in p.locator('[data-wb-output]').inner_text()
        assert '2026-01-31' in p.locator('[data-wb-output]').inner_text()
        p.locator('[data-wb-input=routine][value=care-month]').uncheck();action('build').click()
        assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==1
        action('month').click();assert box('to').input_value()=='2026-03-02'
        action('quarter').click();assert box('to').input_value()=='2026-05-01'
        action('half').click();assert box('to').input_value()=='2026-07-30'
        box('to').fill('2026-12-31');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('183 days')
        assert box('to').input_value()=='2026-12-31'
        action('reset').click()
        for n in p.locator('[data-wb-input=routine]').all():n.uncheck()
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Select at least one care item')
        check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored')
        p.evaluate("meta.state.care_routines=[{id:'leap-care',pet_id:'wb-a',title:'Leap anchor',kind:'custom',repeat_unit:'year',repeat_every:1,repeat_times:1,anchor:'fixed',paused:false,next_due_on:'2024-02-29',schedule_anchor_on:'2024-02-29',created_at:'2024-01-01T00:00:00Z'}];saveGuest();window.__wbLeap=JSON.stringify(meta.state)")
        open_tool(p,'care')
        for year,day in [(2028,'29'),(2029,'28'),(2032,'29')]:
            box('from').fill(f'{year}-02-01');box('to').fill(f'{year}-03-01');action('build').click()
            rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
            assert [r['date'] for r in rows]==[f'{year}-02-{day}']
        assert p.evaluate('JSON.stringify(meta.state)===__wbLeap')
        assert not errors,errors
        print('PASS cycle 2: ten care schedule features, real fields, month-end anchors, completion-based limits, CSV/ICS and unchanged source',flush=True)
