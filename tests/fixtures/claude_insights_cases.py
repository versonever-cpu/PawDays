"""Claude batch 10 (2026-11-05): insights and entry shortcuts, verified with fake local data only.
Real IndexedDB on a local origin; no cloud. Covers the 16 items in docs/CLAUDE_BATCH10_20261105.md."""
from pathlib import Path
import os, shutil, tempfile, datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright, expect


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[2]
# The browser copy in app.js must match features/claude-insights.js (no CI file edit needed).
# Checked in Python so it also runs in the WebKit CI container, which has no node.
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app.count(_start)==1 and _app.count(_end)==1,'generated insights markers missing'
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
print('PASS claude insights block in app.js matches features/claude-insights.js')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料小豆');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            pid=page.evaluate('meta.state.pets[0].id')
            today=page.evaluate('localDate()');ago=lambda n: page.evaluate(f"addDays(localDate(),{-n})")
            year=today[:4];month=today[:7]
            modal=lambda: page.locator('.modal')
            toast=lambda: page.locator('#toast').inner_text()

            # Fake fund data: this month 1,200 spent (900 medical + 300 food), one deposit; an older expense last year.
            seed=[('d1','deposit',500000,'每月存入',today),('e1','expense',90000,'分類：醫療\n假回診',today),('e2','expense',30000,'分類：飼料零食\n假飼料',today),('e3','expense',250000,'分類：醫療\n假手術',f'{int(year)-1}-06-01')]
            page.evaluate("""rows=>{for(const [id,kind,amt,note,on] of rows){
                const stamp=new Date(Math.min(Date.parse(on+'T10:00:00Z'),Date.now()-60000)).toISOString();
                meta.state.fund_transactions.push({id:'fake-'+id,pet_id:meta.state.pets[0].id,kind,amount_minor:amt,note,
                    occurred_on:on,created_at:stamp,record_currency:'TWD',
                    record_currency_meta:{version:1,source:'entry',operation_id:'fake-'+id,updated_at:stamp}});
            }saveGuest()}""",seed)  # Seeded rows are older than rows saved during the test.
            page.locator('.tabbar [data-tab=fund]').click()
            panel=page.locator('[data-insight-panel=fund]');assert panel.count()==1
            # 1. Budget: legacy amount needs its currency confirmed; valid values survive independently by currency.
            page.evaluate("localStorage.setItem(insightPrefKey(),JSON.stringify({budget_minor:200000,weekly_goal_min:45}));render()")
            expect(page.locator('[data-insight-budget]')).to_have_count(0)
            budget_button=panel.locator('[data-action=insightBudget]')
            budget=modal().locator('[name=budget]')
            budget_button.click()
            expect(budget).to_have_value('2000')
            expect(budget).to_have_attribute('type','text')
            expect(budget).to_have_attribute('inputmode','numeric')
            expect(modal()).to_contain_text('舊預算沒有幣別')
            budget.fill('１，０００');modal().locator('button[type=submit]').click()
            page.wait_for_selector('[data-insight-budget][data-over]')
            assert 'NT$200' in page.locator('[data-insight-budget]').inner_text(),page.locator('[data-insight-budget]').inner_text()
            page.reload();page.wait_for_function("meta.state.pets.length===1");page.locator('.tabbar [data-tab=fund]').click()
            assert page.locator('[data-insight-budget][data-over]').count()==1,'budget preference must survive reload'
            budget_button.click()
            for invalid in ('1e3','12.5','2,50','12345678'):
                budget.fill(invalid);modal().locator('button[type=submit]').click()
                expect(modal().locator('[data-form-error]')).to_be_visible()
                expect(budget).to_have_attribute('aria-invalid','true')
                assert page.evaluate('insightPrefs().budget_minor')==100000
            budget.fill('1000');modal().locator('.close').click()
            expect(modal()).to_have_count(0)

            def change_budget_currency(currency):
                page.locator('#screen [data-action=fcOpen]').click()
                modal().locator('[data-action=fcDefault]').click()
                editor=modal().locator('form[data-form=fcDefault]')
                editor.locator('[name=currency]').select_option(currency)
                editor.locator('button[type=submit]').click()
                page.wait_for_function('currency=>petCurrency()===currency',arg=currency)
                modal().locator('.close').click()

            change_budget_currency('USD')
            expect(page.locator('[data-insight-budget]')).to_have_count(0)
            budget_button.click()
            expect(budget).to_have_attribute('inputmode','decimal')
            budget.fill('1,012.05')
            modal().locator('[data-insight-amount="100"]').click()
            expect(budget).to_have_value('1112.05')
            budget.fill('12.05');modal().locator('button[type=submit]').click()
            expect(budget).to_have_count(0)
            page.reload();page.wait_for_function("meta.state.pets.length===1");page.locator('.tabbar [data-tab=fund]').click()
            expect(page.locator('[data-insight-budget]')).to_contain_text('US$12.05')
            expect(page.locator('[data-insight-budget]')).to_contain_text('US$0.00')
            change_budget_currency('TWD')
            expect(page.locator('[data-insight-budget]')).to_contain_text('NT$1,000')
            budget_button.click();budget.fill('0');modal().locator('button[type=submit]').click()
            page.wait_for_function("!document.querySelector('[data-insight-budget]')")
            assert page.evaluate("insightPrefs().weekly_goal_min")==45
            change_budget_currency('USD');expect(page.locator('[data-insight-budget]')).to_contain_text('US$12.05')
            change_budget_currency('TWD')
            page.evaluate("saveInsightPrefs({weekly_goal_min:0});render()")
            # 2. Yearly spending: this year total 1,200; navigate to last year 2,500.
            page.locator('[data-action=insightFundYear]').click()
            assert 'NT$1,200' in modal().locator('[data-insight-total]').inner_text()
            assert modal().locator('.insight-bars li').count()==12
            modal().locator(f'[data-action=insightFundYear][data-id="{int(year)-1}"]').click()
            assert 'NT$2,500' in modal().locator('[data-insight-total]').inner_text()
            page.evaluate("handleAction('close')")
            # 3. Largest expenses this year: medical 900 first, last year's surgery excluded.
            page.locator('[data-action=insightFundTop]').click()
            top=modal().locator('[data-insight-top] .entry')
            assert top.count()==2 and '900' in top.first.inner_text() and '假回診' in top.first.inner_text(),modal().inner_text()
            page.evaluate("handleAction('close')")
            # Expense shortcuts share the primary form, which opens untouched.
            assert page.locator('[data-action=insightRepeatExpense]').count()==0
            page.locator('[data-action=fundExpense]').click()
            form=modal().locator('form[data-form=fund]')
            expect(form.locator('[name=amount]')).to_have_value('')
            modal().locator('.close').click()
            expect(form).to_have_count(0)

            page.locator('[data-action=fundExpense]').click()
            form.locator('[data-fund-quick-kind=recent]').first.click()
            assert form.locator('[name=amount]').input_value() in ('-900','-300')
            note=form.locator('[name=note]')
            note.fill('這次才新增的備註')
            modal().locator('.close').click()
            expect(modal().locator('[data-draft-warning]')).to_be_visible()
            modal().locator('[data-action=keepDraft]').click()
            expect(note).to_have_value('這次才新增的備註')
            modal().locator('.close').click()
            modal().locator('[data-action=discardDraft]').click()
            expect(form).to_have_count(0)
            assert page.evaluate('meta.state.fund_transactions.length')==4

            page.locator('[data-action=fundExpense]').click()
            form.locator('[data-fund-quick-kind=recent]').first.click()
            form.locator('[data-insight-amount="0"]').click();assert form.locator('[name=amount]').input_value()==''
            form.locator('[data-insight-amount="-500"]').click();form.locator('[data-insight-amount="-100"]').click()
            assert form.locator('[name=amount]').input_value()=='-600'
            form.locator('[data-insight-date="-1"]').click();assert form.locator('[name=occurred_on]').input_value()==ago(1)
            form.locator('[data-insight-date="0"]').click();assert form.locator('[name=occurred_on]').input_value()==today
            form.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===5")
            assert page.evaluate("meta.state.fund_transactions.at(-1).amount_minor")==60000
            # Plain expense sheet offers "fill from last expense".
            page.locator('[data-action=fundExpense]').click()
            modal().locator('[data-fund-quick-kind=recent]').first.click()
            v=modal().locator('[name=amount]').input_value();assert v=='-600',v
            modal().locator('.close').click()
            expect(modal().locator('[data-draft-warning]')).to_be_visible()
            modal().locator('[data-action=discardDraft]').click()
            expect(form).to_have_count(0)
            assert page.evaluate('meta.state.fund_transactions.length')==5

            # Fake health data: visit 10 days ago, vaccine 40 days ago, weights 4.0 (100 days ago) -> 4.2 (35 days ago) -> 4.5 (today).
            hs=[('h1','visit',None,'假回診：耳朵',10),('h2','vaccine',None,'假疫苗',40),('h3','weight',4.0,'',100),('h4','weight',4.2,'',35),('h5','weight',4.5,'',0)]
            page.evaluate("rows=>{for(const [id,kind,w,note,n] of rows)meta.state.health_records.push({id:'fake-'+id,pet_id:meta.state.pets[0].id,kind,weight_kg:w,note,occurred_on:addDays(localDate(),-n),created_at:new Date().toISOString()});saveGuest()}",hs)
            page.locator('.tabbar [data-tab=health]').click()
            # 5. Days since last of each kind.
            since=page.locator('[data-insight-panel=health]')
            assert '10 天前' in since.locator('[data-since=visit]').inner_text() and '40 天前' in since.locator('[data-since=vaccine]').inner_text()
            assert '今天' in since.locator('[data-since=weight]').inner_text() and since.locator('[data-since=test]').count()==0
            # 6. Browse by type with counts.
            since.locator('[data-action=insightHealthKind]').click()
            assert modal().locator('[data-insight-kind=visit] .entry').count()==1
            modal().locator('[data-action=insightHealthKind][data-id=weight]').click()
            assert modal().locator('[data-insight-kind=weight] .entry').count()==3
            assert modal().locator('[role=radio][aria-checked=true]').inner_text().strip().endswith('3')
            page.evaluate("handleAction('close')")
            # 7. Weight change: vs 30 days (4.2 -> +0.30 kg, +7.1%), vs 90 days (4.0 -> +0.50 kg), 1 year has no data.
            since.locator('[data-action=insightWeight]').click()
            w=modal().locator('[data-insight-weight]')
            assert '+0.30 kg（+7.1%）' in w.locator('[data-weight-span="30"]').inner_text(),w.inner_text()
            assert '+0.50 kg' in w.locator('[data-weight-span="90"]').inner_text()
            assert '沒有足夠早' in w.locator('[data-weight-span="365"]').inner_text()
            assert '不代表健康判斷' in w.inner_text()
            page.evaluate("handleAction('close')")
            # 8. Template: guard against unsaved edits, then copy type + notes into a new record dated today.
            page.evaluate("handleAction('editHealth','fake-h1')")
            note=modal().locator('form[data-form=healthEdit] [name=note]')
            assert modal().locator('[data-insight-count]').inner_text()=='6 / 5000'
            note.fill('改過但沒存');assert modal().locator('[data-insight-count]').inner_text()=='5 / 5000'
            modal().locator('[data-action=insightHealthCopy]').click()
            expect(page.locator('#toast')).to_contain_text('請先儲存或取消',timeout=5000)
            # The toast can already be fading on a slow runner, so read its text rather than its visible text.
            assert modal().locator('form[data-form=healthEdit]').count()==1,'unsaved edit must stay open'
            assert '請先儲存或取消' in (page.locator('#toast').text_content() or ''),page.locator('#toast').text_content()
            note.fill('假回診：耳朵');modal().locator('[data-action=insightHealthCopy]').click()
            form=modal().locator('form[data-form=health]')
            assert form.locator('[name=kind]').input_value()=='visit' and form.locator('[name=note]').input_value()=='假回診：耳朵'
            assert form.locator('[name=occurred_on]').input_value()==today and form.locator('[data-insight-template-note]').count()==1
            form.locator('button:not([type=button])').first.click()
            page.wait_for_function("meta.state.health_records.length===6")
            assert '今天' in page.locator('[data-since=visit]').inner_text()

            # Fake activity: today 30 min, yesterday 20, two days ago 10, ten days ago 40 (evening).
            def at(n,h): return page.evaluate(f"(()=>{{const d=new Date();d.setDate(d.getDate()-{n});d.setHours({h},0,0,0);return d.toISOString()}})()")
            ws=[('w1',0,7,1800),('w2',1,12,1200),('w3',2,7,600),('w4',10,19,2400)]
            page.evaluate("rows=>{for(const [id,iso,sec] of rows)meta.state.walk_sessions.push({id:'fake-'+id,pet_id:meta.state.pets[0].id,started_at:iso,ended_at:new Date(Date.parse(iso)+sec*1000).toISOString(),duration_seconds:sec,activity_type:'walk',created_at:iso});saveGuest()}",[(i,at(n,h),s) for i,n,h,s in ws])
            pd_nav(page,'walk')
            wp=page.locator('[data-insight-panel=walk]')
            # 10. Streak: 3 days in a row, best 3.
            assert '連續 3 天' in wp.locator('[data-insight-streak]').inner_text() and '最長 3 天' in wp.locator('[data-insight-streak]').inner_text(),wp.inner_text()
            # 9. Weekly goal with preset chip: 60 min, last 7 days = 60 -> reached.
            wp.locator('[data-action=insightGoal]').click();modal().locator('[data-insight-goal-preset="60"]').click()
            assert modal().locator('[name=weekly_goal]').input_value()=='60'
            modal().locator('button[type=submit]').click()
            page.wait_for_selector('[data-insight-goal]')
            assert '已達成' in page.locator('[data-insight-goal]').inner_text(),page.locator('[data-insight-goal]').inner_text()
            # 11. Last 4 weeks: this week 60 min / 3, one week ago 40 min / 1.
            page.locator('[data-action=insightActivityWeeks]').click()
            weeks=modal().locator('[data-insight-weeks] li')
            assert weeks.count()==4 and '60 分・3 次' in weeks.nth(0).inner_text() and '40 分・1 次' in weeks.nth(1).inner_text(),modal().inner_text()
            page.evaluate("handleAction('close')")
            # 12. Time of day: 2 early, 1 daytime, 1 evening.
            page.locator('[data-action=insightActivityHours]').click()
            hrs=modal().locator('[data-insight-hours] li')
            assert '2 次' in hrs.nth(0).inner_text() and '1 次' in hrs.nth(1).inner_text() and '1 次' in hrs.nth(2).inner_text() and '0 次' in hrs.nth(3).inner_text(),modal().inner_text()
            page.evaluate("handleAction('close')")

            # 13. Home overview counts.
            page.locator('.tabbar [data-tab=home]').click()
            page.evaluate('pdHomeShowAll()')  # 11/24 20:10: 今天的摘要 is off by default; switch it on
            page.locator('[data-action=insightOverview]').click()
            ov=modal().locator('[data-insight-overview]').inner_text()
            assert '健康紀錄' in ov and '6 筆' in ov and '5 筆' in ov and '4 筆' in ov and f'第一筆紀錄 {int(year)-1}-06-01' in ov,ov
            page.evaluate("handleAction('close')")

            # Field polish: converted numeric inputs are length-capped; lost poster phone autofills.
            page.evaluate("handleAction('quickWeight')")
            assert modal().locator('input[data-numeric-input="1"]').first.get_attribute('maxlength')=='12'
            page.evaluate("handleAction('close')")
            page.evaluate("handleAction('lostPoster')")
            assert modal().locator('[name=lost_phone]').get_attribute('autocomplete')=='tel'
            page.evaluate("handleAction('close')")
            # Other pets do not see this pet's device preferences.
            page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill('假資料二號');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===2")
            page.evaluate("meta.currentPet=meta.state.pets.find(p=>p.name==='假資料二號').id;meta.tab='walk';render()")
            assert page.locator('[data-insight-goal]').count()==0 and '今天還沒有活動' in page.locator('[data-insight-streak]').inner_text()
            # English copy is provided for the new panels (uiCopy), no Chinese left in them.
            page.evaluate("Object.hasOwn(LOCALES,'en')&&localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
            assert page.evaluate("currentLocale()")=='en'
            if True:
                import re
                page.evaluate("meta.currentPet=meta.state.pets.find(p=>p.name==='假資料小豆').id")
                for tab,key in [('fund','fund'),('health','health'),('walk','walk')]:
                    page.evaluate(f"meta.tab='{tab}';render()")
                    txt=page.locator(f'[data-insight-panel={key}]').inner_text()
                    assert not re.search(r'[\u4e00-\u9fff]',txt),(tab,txt)
                page.evaluate("handleAction('insightWeight')")
                assert 'not a health judgement' in modal().inner_text()
                page.evaluate("handleAction('close')")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS claude insights: budget, yearly/top spending, repeat expense, since-last, browse by type, weight change, template, weekly goal, streak, 4 weeks, time of day, overview, date/amount chips, char counter; prefs per pet and persisted')
print('NOT TESTED: cloud accounts (preferences are device-only by design), real iPhone, English wording review')

# English-native layer (Claude, 2026-11-07): same fake-data harness, both engines via PAWDAYS_BROWSER.
import runpy as _runpy
_runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_english_cases.py'),run_name='__main__')
