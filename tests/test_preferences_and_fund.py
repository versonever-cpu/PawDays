"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect
from fixtures.record_review_cases import run_record_review_cases
from fixtures.voice_studio_cases import run_voice_studio_cases
from fixtures.voice_transport_cases import run_voice_transport_cases
from fixtures.voice_interrupt_cases import run_voice_interrupt_cases
from fixtures.review_workflow_cases import run_review_workflow_cases
from fixtures.document_browser_cases import run_document_browser_cases
from fixtures.voice_history_cases import run_voice_history_cases
from fixtures.care_workbench_cases import run_care_workbench_cases
from fixtures.market_ux_cases import run_market_ux_cases
from fixtures.tracking_review_cases import run_tracking_review_cases
from fixtures.tracking_statistics_cases import run_tracking_statistics_cases
from fixtures.p4_choice_workbench_cases import run_p4_choice_workbench_cases
from fixtures.ten_doses_cases import run_ten_doses_cases
from fixtures.ten_receipts_cases import run_ten_receipts_cases
from fixtures.ten_activity_cases import run_activity_cases
from fixtures.ten_ledger_cases import run_ledger_cases
from fixtures.ten_calendarfile_cases import run_ten_calendarfile_cases
from fixtures.ten_mapping_cases import run_ten_mapping_cases
from fixtures.ten_profilepack_cases import run_ten_profilepack_cases
from fixtures.ten_coverage_cases import run_ten_coverage_cases
from fixtures.fund_savings_cases import run_fund_savings_cases
from fixtures.fund_week_cases import run_fund_week_cases


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("currentPet().birthday='2020-02-29';saveGuest();render()")
    pd_nav(page,'diary')
    page.locator('#account-btn').click()  # 11/24 D: 紀念日 settings moved to 設定
    page.locator('.modal [data-action=anniversarySettings][data-id=birthday]').click()
    page.locator('[name=enabled]').check();page.locator('[name=ahead]').select_option('7');page.locator('[name=reminder_time]').fill('08:30');page.locator('form[data-form=anniversaryReminder] button[type=submit]').click()
    assert page.evaluate("anniversaryPrefs('birthday').enabled") is True
    assert page.evaluate("anniversaryPrefs('joined').enabled") is False
    assert page.evaluate("anniversaryPrefs('birthday').ahead")==7
    page.evaluate("window.oldRoute=calendarRouteReady;window.oldPrepare=prepareCalendarDraft;calendarRouteReady=async()=>true;prepareCalendarDraft=async(payload)=>{window.ap=payload;return '11111111-1111-4111-8111-111111111111'};handleAction('anniversaryCalendar','birthday')")
    assert page.locator('a.calendar-go').count()==1
    payload=page.evaluate('window.ap');assert payload['events'][0]['alarmsMin']==[10080] and 'repeat' not in payload['events'][0]
    assert '觀察測試狗' not in str(payload)
    page.evaluate('calendarRouteReady=window.oldRoute;prepareCalendarDraft=window.oldPrepare;close();meta.tab="health";render()')  # owner 11/24: observation tools are on the health page only
    page.locator('[data-action=trackerSettings]').click();page.locator('[name=show_water]').uncheck();page.locator('[data-action=trackerMoveUp][data-id=energy]').click()
    page.locator('form[data-form=trackerSettings] button[type=submit]').click()
    assert page.locator('.observation-grid [data-id=water]').count()==0
    assert page.evaluate("trackerPrefs().order.indexOf('energy')<trackerPrefs().order.indexOf('vomit')")
    page.locator('[data-action=trackerSettings]').click();page.locator('[name=show_water]').check();page.locator('form[data-form=trackerSettings] button[type=submit]').click();assert page.locator('.observation-grid button').count()==4
    page.evaluate("""()=>{const p=currentPet();meta.state.fund_transactions=[{id:'before',pet_id:p.id,occurred_on:'2026-01-01',kind:'deposit',amount_minor:100000,note:'期初'},{id:'in',pet_id:p.id,occurred_on:'2026-02-01',kind:'deposit',amount_minor:30000,note:'存入'},{id:'out',pet_id:p.id,occurred_on:'2026-02-02',kind:'expense',amount_minor:12000,note:'支出'},{id:'foreign',pet_id:'foreign',occurred_on:'2026-02-02',kind:'expense',amount_minor:999999,note:'不可顯示'}];fundPeriodSummary('2026-02-01','2026-02-28')}""")
    summary=page.locator('.fund-period-summary').inner_text();assert '1,000' in summary and '300' in summary and '120' in summary and '1,180' in summary
    assert '不可顯示' not in page.locator('.modal').inner_text()
    form=page.locator('form[data-form=fundPeriod]')
    form.locator('[name=period_from]').fill('2026-03-01');form.locator('button[type=submit]').click()
    # WebKit can return from click before the async submit catch has displayed this
    # attempt's error; wait for the persistent message as well as its visible toast.
    expect(form.locator('[data-form-error]')).to_contain_text('起訖日期')
    expect(page.locator('#toast')).to_be_visible();expect(page.locator('#toast')).to_contain_text('起訖日期')
    assert form.locator('[name=period_from]').input_value()=='2026-03-01'
    assert page.locator('.fund-period-summary').inner_text()==summary and '不可顯示' not in page.locator('.modal').inner_text()
    assert not errors,errors
    browser.close()
    run_record_review_cases(pw, ROOT)
    run_voice_studio_cases(pw, ROOT)
    run_voice_transport_cases(pw, ROOT)
    run_voice_interrupt_cases(pw, ROOT)
    run_review_workflow_cases(pw, ROOT)
    run_document_browser_cases(pw, ROOT)
    run_voice_history_cases(pw, ROOT)
    run_care_workbench_cases(pw, ROOT)
    run_market_ux_cases(pw, ROOT)
    run_tracking_review_cases(pw, ROOT)
    run_tracking_statistics_cases(pw, ROOT)
    run_p4_choice_workbench_cases(pw, ROOT)
    run_ten_doses_cases(pw, ROOT)
    run_ten_receipts_cases(pw, ROOT)
    run_activity_cases(pw, ROOT)
    run_ledger_cases(pw, ROOT)
    run_ten_calendarfile_cases(pw, ROOT)
    run_ten_mapping_cases(pw, ROOT)
    run_ten_profilepack_cases(pw, ROOT)
    run_ten_coverage_cases(pw, ROOT)
    run_fund_savings_cases(pw, ROOT)
    run_fund_week_cases(pw, ROOT)
print('PASS: independent anniversary intent/calendar, tracker visibility/order and exact scoped fund summary')

# Continuation acceptance uses the same two existing browser-engine entries.
from fixtures.fund_original_currency_cases import run_fund_original_currency_cases
from fixtures.visit_agenda_cases import run_visit_agenda_cases
from fixtures.temporary_care_cases import run_temporary_care_cases
from fixtures.agenda_reminder_bridge_cases import run_agenda_reminder_bridge_cases
with sync_playwright() as pw:
    run_fund_original_currency_cases(pw, ROOT)
    run_visit_agenda_cases(pw, ROOT)
    run_temporary_care_cases(pw, ROOT)
    run_agenda_reminder_bridge_cases(pw, ROOT)
