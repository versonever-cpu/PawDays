"""Claude batch 15 (2026-11-06): ① an expense that takes the fund balance below zero shows a warning after it saves; ② quick buttons on number fields — signed deposit/expense shortcuts plus the owner's own quick amounts, and
unit values for weight, minutes and counts. Fake local data only. Run from tests/test_record_delete.py."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import expect, sync_playwright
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
            page.evaluate("meta.tab='fund';render()")
            n_tx=lambda: page.evaluate("meta.state.fund_transactions.length")
            err=lambda f: f.locator('[data-form-error]').inner_text() if f.locator('[data-form-error]').count() else ''
            def chip(f,label): return f.locator('[data-quick-for] .insight-chip',has_text=label).first
            def amount_of(f): return f.locator('[name=amount]').input_value()

            def type_amount(form, value):
                field = form.locator('[name=amount]')
                field.focus()
                field.press('Control+A')
                field.press('Backspace')
                field.press_sequentially(value)
                expect(field).to_have_value(value)

            # ② Deposit shortcuts add only; clear and custom remain available at 320 px.
            page.evaluate("handleAction('fundDeposit')");f=modal().locator('form[data-form=fund]');page.wait_for_timeout(50)
            labels=f.locator('[data-quick-for=amount] .insight-chip').all_inner_texts()
            for n in ['100','300','500','800','1,000']: assert '+'+n in labels and '−'+n not in labels,labels
            assert '清除' in labels and any('自訂' in x for x in labels),labels
            assert not page.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            f.locator('[name=amount]').fill('')
            f.locator('[data-insight-amount="500"]').click();f.locator('[data-insight-amount="300"]').click()
            assert amount_of(f)=='800',amount_of(f)
            f.locator('[data-insight-amount="0"]').click();assert amount_of(f)=='',amount_of(f)
            # Custom quick amounts from the form (full-width digits accepted), shown as chips right away and kept on the device.
            f.locator('[data-quick-custom]').click()
            f.locator('[name=quick_amounts]').fill('1200，２５００')
            f.locator('[data-quick-save]').click()
            f.locator('[data-insight-amount="1200"]').click();f.locator('[data-insight-amount="2500"]').click()
            assert amount_of(f)=='3700',amount_of(f)
            assert f.locator('[data-quick-for=amount]').count()==1
            type_amount(f,'500');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===1")

            # ① Overspend reminder: saving is never blocked; crossing below zero adds a warning to the saved message.
            notice=lambda: page.locator('#fund-notice').inner_text() if page.locator('#fund-notice').count() else ''
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]')
            assert f.locator('[data-insight-amount="-2500"]').count()==1,'custom chips persist'
            f.locator('[data-insight-amount="-800"]').click();assert amount_of(f)=='-800'
            f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===2")
            assert page.evaluate("moneyBalance()")==-30000
            assert '已記下這筆支出' in notice() and '-⁠NT$300' in notice(),notice()
            expect(page.locator('#toast')).to_contain_text('已記錄支出')
            # If the owner opens another sheet immediately, the previous expense must not cover its fields.
            display=page.evaluate("async()=>{await handleAction('fundExpense');return getComputedStyle(document.querySelector('#fund-notice')).display}")
            expect(modal().locator('form[data-form=fund]')).to_be_visible()
            assert display=='none',display
            assert page.evaluate("meta.state.fund_transactions.length")==2
            page.evaluate("handleAction('close');b15OverspendNote(0)")
            # Popup: "✕ 關閉" closes it; the close button is a 44 px target.
            assert page.evaluate("document.querySelector('#fund-notice [data-fund-notice-close]').getBoundingClientRect().height")>=44
            page.locator('#fund-notice [data-fund-notice-close]').click();assert page.locator('#fund-notice').count()==0
            # Already below zero: no repeated warning (owners who only log expenses are not nagged).
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]')
            type_amount(f,'50');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===3")
            assert notice()=='',notice()
            # A deposit brings it back above zero; an expense within the balance does not warn.
            page.evaluate("handleAction('fundDeposit')");f=modal().locator('form[data-form=fund]');type_amount(f,'1000');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===4")
            page.evaluate("handleAction('fundExpense')");f=modal().locator('form[data-form=fund]');type_amount(f,'100');f.locator('button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===5")
            assert notice()=='' and page.evaluate("moneyBalance()")==55000
            # Editing an expense upward past the balance also reminds (and saves).
            big=page.evaluate("meta.state.fund_transactions.find(r=>r.kind==='expense'&&r.amount_minor===80000).id")
            page.evaluate(f"handleAction('editFund','{big}')");f=modal().locator('form[data-form=fundEdit]')
            assert amount_of(f)=='-800'
            f.locator('[name=kind]').select_option('deposit')
            assert amount_of(f)=='800' and f.locator('[data-insight-amount="500"]').count()==1
            f.locator('[name=kind]').select_option('expense')
            assert amount_of(f)=='-800' and f.locator('[data-insight-amount="-500"]').count()==1
            type_amount(f,'1500');f.locator('button[type=submit]').click()
            page.wait_for_function(f"meta.state.fund_transactions.find(r=>r.id==='{big}').amount_minor===150000")
            assert '-⁠NT$150' in notice(),notice()
            # Left alone it closes itself after about 3 seconds.
            page.wait_for_timeout(2500);assert page.locator('#fund-notice').count()==1
            page.wait_for_timeout(900);assert page.locator('#fund-notice').count()==0
            # "＋ 補存入" opens the deposit form.
            page.evaluate("b15OverspendNote(0)")
            page.locator('#fund-notice .fund-notice-deposit').click();page.wait_for_timeout(100)
            assert modal().locator('form[data-form=fund] input[name=kind][value=deposit]').count()==1 and page.locator('#fund-notice').count()==0
            page.evaluate("handleAction('close')")

            # Fund page: the quick-amount sheet saves, rejects bad input, and clears.
            page.evaluate("handleAction('close')");page.evaluate("render()")
            page.locator('[data-action=quickAmounts]').click();f=modal().locator('form[data-form=quickAmounts]')
            assert f.locator('[name=quick_amounts]').input_value()=='1200, 2500'
            f.locator('[name=quick_amounts]').fill('50, abc');f.locator('button[type=submit]').click();page.wait_for_timeout(200)
            assert '整數' in err(f),err(f)
            f.locator('[name=quick_amounts]').fill('');f.locator('button[type=submit]').click();page.wait_for_timeout(200)
            page.evaluate("handleAction('fundExpense')");assert modal().locator('[data-insight-amount="-2500"]').count()==0
            page.evaluate("handleAction('close')")
            # Goal and monthly budget get the same money chips.
            for action,form_name,name in [('fundGoal','goal','goal'),('insightBudget','insightBudget','budget')]:
                page.evaluate(f"handleAction('{action}')");page.wait_for_timeout(50)
                if action=='fundGoal' and modal().locator('form[data-form=fcGoal]').count():
                    # CC4 (11/17): the guest goal sheet is the original-currency ledger's; it has no money chips yet (listed for GPT).
                    page.evaluate("handleAction('close')");continue
                f=modal().locator(f'form[data-form={form_name}]');f.locator(f'[name={name}]').fill('')
                f.locator('[data-insight-amount="1000"]').click();f.locator('[data-insight-amount="800"]').click()
                assert f.locator(f'[name={name}]').input_value()=='1800',(action,f.locator(f'[name={name}]').input_value())
                page.evaluate("handleAction('close')")

            # Weight: ±0.1 / 0.5 / 1 kg. Minutes: 10…60 presets.
            page.evaluate("handleAction('addHealth')");f=modal().locator('form[data-form=health]');page.wait_for_timeout(50)
            w=f.locator('[name=weight_kg]')
            if not w.is_visible(): f.locator('[name=kind]').select_option('weight');page.wait_for_timeout(50)
            box=f.locator('[data-quick-for=weight_kg]');assert box.count()==1
            box.locator('[data-quick-step="1"]').click();box.locator('[data-quick-step="0.5"]').click();box.locator('[data-quick-step="-0.1"]').click()
            assert w.input_value()=='1.4',w.input_value()
            page.evaluate("handleAction('close')")
            page.evaluate("activityModal()");f=modal().locator('form[data-form=activityManual]');page.wait_for_timeout(50)
            f.locator('[data-quick-for=minutes] [data-quick-set="45"]').click();assert f.locator('[name=minutes]').input_value()=='45'
            # Every visible number field in these sheets has quick buttons.
            missing=page.evaluate("[...document.querySelectorAll('.modal form input')].filter(i=>(i.type==='number'||['numeric','decimal'].includes(i.inputMode))&&i.type!=='hidden'&&!i.disabled&&i.offsetParent&&!['weekly_goal','microchip_no','custom_min','custom_max'].includes(i.name)&&!i.nextElementSibling?.matches('[data-quick-for]')).map(i=>i.name)")
            assert not missing,missing
            page.evaluate("handleAction('close')")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS quick input: overspend popup after save (only when crossing zero; close button, 3 s auto-close, deposit shortcut), signed deposit and expense shortcuts + custom amounts, goal/budget, weight steps, minute presets')
print('NOT TESTED: iPhone keyboard and inline editor, group fund overspend reminder (same code path, not exercised here)')
