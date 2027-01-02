"""Claude batch 16 (2026-11-06): text fields offer "recently used" chips (clinic, medicine name, dose, fund note …) taken
only from records already loaded; tapping one fills the field. Fake local data only. Run from tests/test_record_delete.py."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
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
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':320,'height':700})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal')
            page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿福');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            # No history yet: no recent chips anywhere.
            page.evaluate("handleAction('addMedication')");page.wait_for_timeout(80)
            assert modal().locator('[data-recent-for]').count()==0
            page.evaluate("handleAction('close')")
            # Fake history in memory (newest first by created_at); duplicates and blanks are dropped, at most 4 shown.
            page.evaluate("""(()=>{const p=meta.state.pets[0].id;meta.state.medications=[...(meta.state.medications||[]),
              {id:'m1',pet_id:p,name:'假資料止癢藥',dose:'半顆',created_at:'2026-11-01T01:00:00Z'},
              {id:'m2',pet_id:p,name:'假資料益生菌',dose:'1 包',created_at:'2026-11-03T01:00:00Z'},
              {id:'m3',pet_id:p,name:'假資料止癢藥',dose:'',created_at:'2026-10-01T01:00:00Z'}];
              meta.state.health_records=[...(meta.state.health_records||[]),{id:'h1',pet_id:p,kind:'visit',clinic_name:'假資料動物醫院',occurred_on:'2026-11-02',created_at:'2026-11-02T01:00:00Z'}]})()""")
            page.evaluate("handleAction('addMedication')");page.wait_for_timeout(80)
            f=modal().locator('form').first
            chips=f.locator('[data-recent-for=name] [data-recent-value]').all_inner_texts()
            assert chips==['假資料益生菌','假資料止癢藥'],chips
            f.locator('[data-recent-for=name] [data-recent-value]',has_text='假資料止癢藥').click()
            assert f.locator('[name=name]').input_value()=='假資料止癢藥'
            dose=f.locator('[data-recent-for=dose] [data-recent-value]').all_inner_texts()
            assert dose==['1 包','半顆'],dose
            h=page.evaluate("Math.min(...[...document.querySelectorAll('.modal [data-recent-value]')].map(b=>b.getBoundingClientRect().height))")
            assert h>=44,h
            page.evaluate("handleAction('close')")
            page.evaluate("handleAction('addHealth')");page.wait_for_timeout(80)
            f=modal().locator('form[data-form=health]')
            if f.locator('[data-recent-for=clinic_name]').count()==0 and f.locator('[name=kind]').count(): f.locator('[name=kind]').select_option('visit');page.wait_for_timeout(80)
            page.evaluate("document.querySelector('.modal [name=clinic_name]')?.closest('details')?.setAttribute('open','')")
            box=f.locator('[data-recent-for=clinic_name]')
            assert box.count()==1 and box.locator('[data-recent-value]').all_inner_texts()==['假資料動物醫院']
            box.locator('[data-recent-value]').click();assert f.locator('[name=clinic_name]').input_value()=='假資料動物醫院'
            page.evaluate("handleAction('close')")
            # Fund notes: expense notes are offered on the expense form only.
            page.evaluate("meta.tab='fund';render()")
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]')
            f.locator('[name=amount]').fill('120');f.locator('[name=note]').fill('假資料回診');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===1")
            page.evaluate("handleAction('fundExpense')");page.wait_for_timeout(80);f=modal().locator('form[data-form=fund]')
            assert '假資料回診' in f.locator('[data-fund-quick-kind=recent]').inner_text()
            assert f.locator('[data-recent-for=note]').count()==0
            page.evaluate("handleAction('close')")
            page.evaluate("handleAction('fundDeposit')");page.wait_for_timeout(80)
            assert modal().locator('[data-recent-for=note]').count()==0
            page.evaluate("""()=>{close();
              const pet=currentPet(),stamp=new Date().toISOString(),day=localDate();
              const other={...pet,id:'other-fund-pet',name:'隔離驗收犬'};meta.state.pets.push(other);
              pet.profile_details={...pet.profile_details,currency:'USD'};
              const record=(id,petId,kind,minor,note,extra={})=>({id,pet_id:petId,kind,amount_minor:minor,note,occurred_on:day,created_at:stamp,...extra});
              meta.state.fund_transactions=[
               record('usd-expense',pet.id,'expense',1250,'美元本人支出'+('很長的測試備註'.repeat(18)),{record_currency:'USD'}),
               record('twd-expense',pet.id,'expense',90000,'台幣本人支出',{record_currency:'TWD'}),
               record('unknown-expense',pet.id,'expense',80000,'未核對支出'),
               record('withdrawn-expense',pet.id,'expense',70000,'已撤回支出',{record_currency:'USD',record_withdrawn_at:stamp}),
               record('exchange-expense',pet.id,'expense',60000,'換匯支出',{record_currency:'USD',record_fx:{side:'from'}}),
               record('other-expense',other.id,'expense',30000,'另一隻毛孩支出',{record_currency:'USD'}),
               record('usd-deposit',pet.id,'deposit',4250,'美元本人存入',{record_currency:'USD'}),
               record('twd-deposit',pet.id,'deposit',81100,'台幣本人存入',{record_currency:'TWD'}),
               record('other-deposit',other.id,'deposit',82200,'另一隻毛孩存入',{record_currency:'USD'}),
              ];render();
            }""")
            page.locator('#screen [data-action=fundDeposit]').click()
            deposit=modal().locator('form[data-form=fund]')
            assert deposit.locator('[data-recent-for=note] [data-recent-value]').all_inner_texts()==['美元本人存入']
            page.evaluate('close()')
            page.locator('#screen [data-action=fundExpense]').click()
            expense=modal().locator('[data-fund-quick-kind=recent]')
            assert expense.count()==1 and expense.get_attribute('data-id')=='usd-expense'
            assert 44<=expense.bounding_box()['height']<=60
            assert expense.get_attribute('aria-label').endswith('US$12.50')
            assert expense.locator('.fund-quick-title').evaluate('e=>e.scrollWidth>e.clientWidth')
            assert expense.locator('span').last.inner_text()=='US$12.50'
            expense.click()
            assert modal().locator('[name=amount]').input_value()=='-12.5'
            page.evaluate('close()')
            page.locator('#screen [data-action=insightFundTop]').click()
            ranked=modal().locator('[data-insight-top] .entry')
            assert ranked.count()==1 and '美元本人支出' in ranked.inner_text()
            page.evaluate('close()')
            page.locator('#screen [data-action=insightFundYear]').click()
            assert 'US$12.50' in modal().locator('[data-insight-total]').inner_text()
            assert not page.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS recent text chips: medicine name/dose, clinic, fund expense note; newest first, de-duplicated, 44 px, none without history')
print('NOT TESTED: cloud accounts (same code reads the loaded records), iPhone')
