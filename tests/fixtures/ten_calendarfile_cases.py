"""Cycle 7: actual local ICS selection, original time representations and safe downloads."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english

CALENDAR='''BEGIN:VCALENDAR\r
VERSION:2.0\r
BEGIN:VEVENT\r
UID:private-id@example.invalid\r
DTSTART;VALUE=DATE:20261101\r
SUMMARY:=Care\\, one\r
SEQUENCE:0\r
END:VEVENT\r
BEGIN:VEVENT\r
UID:private-id@example.invalid\r
DTSTART;VALUE=DATE:20261102\r
SUMMARY:Changed care\r
SEQUENCE:1\r
END:VEVENT\r
BEGIN:VEVENT\r
UID:named-zone\r
DTSTART;TZID=America/New_York:20261103T083000\r
DTEND;TZID=America/New_York:20261103T090000\r
SUMMARY:Long folded\r
  title\r
DESCRIPTION:PRIVATE NOTE\\n<script>window.__icsXss=1</script>\r
LOCATION:PRIVATE PLACE\r
URL:https://example.invalid/private\r
RRULE:FREQ=MONTHLY;COUNT=3\r
BEGIN:VALARM\r
ACTION:DISPLAY\r
TRIGGER:-PT15M\r
END:VALARM\r
END:VEVENT\r
BEGIN:VEVENT\r
UID:floating\r
DTSTART:20261104T193015\r
SUMMARY:Floating record\r
STATUS:CANCELLED\r
END:VEVENT\r
BEGIN:VEVENT\r
UID:utc\r
DTSTART:20261105T010000Z\r
DTEND:20261104T230000Z\r
SUMMARY:UTC record\r
STATUS:CONFIRMED\r
END:VEVENT\r
BEGIN:VEVENT\r
DTSTART:20260230T110000\r
SUMMARY:Invalid start\r
SEQUENCE:bad\r
END:VEVENT\r
END:VCALENDAR\r
'''


def run_ten_calendarfile_cases(pw,root):
    with document_test_page(pw,root) as (p,site):
        errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));seed(p);instrument_tracking(p);open_tool(p,'calendarfile')
        box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        def choose(data=CALENDAR,name='calendar.ics'):
            box('calendar-file').set_input_files({'name':name,'mimeType':'text/calendar','buffer':data.encode() if isinstance(data,str) else data})
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('.ics file')
        choose();report=build();assert report['total_events']==6 and len(report['events'])==6
        assert 'PRIVATE' not in json.dumps(report) and 'example.invalid' not in json.dumps(report)
        assert {r['time_kind'] for r in report['events']}=={'date','floating','utc','named','invalid'}
        named=next(r for r in report['events'] if r['time_kind']=='named');assert named['summary']=='Long folded title' and named['original_time']=='08:30:00' and named['alarm_count']==1 and 'recurrence_not_expanded' in named['issues']
        assert next(r for r in report['events'] if r['time_kind']=='floating')['original_time']=='19:30:15'
        assert 'end_before_start' in next(r for r in report['events'] if r['time_kind']=='utc')['issues']
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert rows[0]['summary']=="'=Care, one" and 'uid' not in rows[0]
        for kind,count in [('date',2),('named',1),('floating',1),('utc',1)]:
            box('time-kind').select_option(kind);assert len(build()['events'])==count
        box('time-kind').select_option('');box('status').select_option('CANCELLED');assert len(build()['events'])==1
        box('status').select_option('CONFIRMED');assert len(build()['events'])==1
        box('status').select_option('TENTATIVE');assert not build()['events']
        box('status').select_option('');box('from').fill('2026-11-02');box('to').fill('2026-11-04');box('invalid').uncheck();assert len(build()['events'])==3
        box('invalid').check();assert len(build()['events'])==4
        box('from').fill('2026-11-09');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('ascending order');assert box('from').input_value()=='2026-11-09'
        box('from').fill('');box('to').fill('');box('duplicates').check();report=build();assert [r['event'] for r in report['events']]==[1,2]
        box('duplicates').uncheck();box('recurring').check();assert len(build()['events'])==1
        box('recurring').uncheck();box('query').fill('PRIVATE');assert not build()['events']
        box('details').check();report=build();assert len(report['events'])==1 and 'PRIVATE NOTE' in report['events'][0]['description']
        assert p.evaluate('window.__icsXss') is None
        box('query').fill('');box('identifiers').check();box('alarms').check();report=build();named=next(r for r in report['events'] if r['time_kind']=='named');assert named['tzid']=='America/New_York' and named['rrule']=='FREQ=MONTHLY;COUNT=3' and named['alarm_triggers']=='-PT15M'
        assert report['events'][0]['uid']=='private-id@example.invalid'
        for order in ['date','summary','file']:
            box('order').select_option(order);report=build();assert len(report['events'])==6
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored')
        for raw,name,message in [(b'\xff','x.ics','valid UTF-8'),('BEGIN:VCALENDAR\n','x.ics','incomplete'),('a\0b','x.ics','NUL'),(CALENDAR,'x.pdf','.ics file'),('x'*(1048576+1),'big.ics','1 MB')]:
            choose(raw,name);action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text(message);assert box('calendar-file').evaluate('n=>n.files.length')==1
        choose();report=build();assert len(report['events'])==6
        # A UID with different recurrence identities is not a duplicate. Malformed
        # duration/end value types are reported without guessing or expanding.
        extra='BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VTIMEZONE\nTZID:Example/Preserved\nEND:VTIMEZONE\n'
        for recurrence,duration,end in [('20261101T080000','P1DT','20261101'),('20261102T080000','PT1H','20261102T080000')]:
            extra+='BEGIN:VEVENT\nUID:same-series\nRECURRENCE-ID:'+recurrence+'\nDTSTART:'+recurrence+'\nDURATION:'+duration+'\nDTEND:'+end+'\nSUMMARY:Exception\nEND:VEVENT\n'
        extra+='END:VCALENDAR\n';choose(extra);report=build();assert report['timezone_components']==1 and len(report['events'])==2
        assert 'unsupported_duration' in report['events'][0]['issues'] and 'end_value_type_mismatch' in report['events'][0]['issues']
        assert 'end_equals_start' in report['events'][1]['issues'] and 'unsupported_duration' not in report['events'][1]['issues']
        box('duplicates').check();assert not build()['events'];box('duplicates').uncheck()
        assert not [url for url in requests if 'example.invalid' in url]
        choose();report=build();assert len(report['events'])==6
        # A superseded failed read cannot erase a newer successful file preview.
        p.evaluate("()=>{window.__icsBuffer=File.prototype.arrayBuffer;let first=true;File.prototype.arrayBuffer=function(){if(first){first=false;return new Promise((resolve,reject)=>window.__icsReject=reject).finally(()=>window.__icsSettled=true)}return __icsBuffer.call(this)}}")
        action('build').click();choose(CALENDAR.replace('Changed care','Newer care'));report=build();assert any(r['summary']=='Newer care' for r in report['events'])
        p.evaluate("()=>{File.prototype.arrayBuffer=__icsBuffer;__icsReject(Error('superseded read'))}")
        p.wait_for_function('window.__icsSettled===true');p.evaluate('async()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
        expect(p.locator('[data-wb-error]')).to_be_hidden();expect(p.locator('[data-wb-download]')).to_have_count(1)
        action('reset').click();assert box('calendar-file').evaluate('n=>n.files.length')==0
        choose();report=build();action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=calendarfile]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,site,7,['calendar-file','from','to','time-kind','status','order','query','invalid','duplicates','recurring','details','identifiers','alarms'],['build','reset','launcher'])
        print('PASS cycle 7: local ICS parsing, original time kinds, filters, recurrence/UID candidates, alarm/privacy choices, format errors, actual files and unchanged records',flush=True)
