"""Claude batch 13 (2026-11-06): money colours — deposits and positive amounts green, expenses and negative amounts red,
in light and dark mode, with the + / − / - signs kept. Fake local data only. Run from tests/test_record_delete.py."""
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
GREEN,RED='rgb(29, 122, 58)','rgb(192, 57, 43)'
DGREEN,DRED='rgb(143, 224, 166)','rgb(255, 158, 148)'
# Codex 76be965: the soft dark surface uses a lighter expense red (#ffc0b9) so it keeps 4.5:1 on that surface
DRED_SOFT='rgb(255, 192, 185)'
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
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal')
            page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿福');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            page.evaluate("meta.tab='fund';render()")
            def add(kind,amount,n):
                page.evaluate(f"handleAction('{'fundDeposit' if kind=='d' else 'fundExpense'}')");f=modal().locator('form[data-form=fund]')
                f.locator('[name=amount]').fill(amount);f.locator('button:not([type=button])').last.click()
                page.wait_for_function(f"meta.state.fund_transactions.length==={n}")
            color=lambda sel: page.evaluate(f"(()=>{{const e=document.querySelector({sel!r});return e?getComputedStyle(e).color:null}})()")
            colors=lambda sel: page.evaluate(f"[...document.querySelectorAll({sel!r})].map(e=>[e.textContent.trim(),getComputedStyle(e).color])")
            settle=lambda: page.wait_for_timeout(50)

            # ① Positive balance is green; deposit rows green with "+", expense rows red with "−".
            add('d','500',1);add('e','120',2);settle()
            assert page.locator('#screen .figure').inner_text().startswith('NT$'),page.locator('#screen .figure').inner_text()
            assert color('#screen .figure')==GREEN,color('#screen .figure')
            rows=colors('#screen .fund-amount')
            assert any(t.startswith('+') and c==GREEN for t,c in rows) and any(t.startswith('−') and c==RED for t,c in rows),rows
            assert color('#screen .fund-month-total')==RED,color('#screen .fund-month-total')

            # ② Expense beyond the balance: the balance shows "-NT$…" and turns red.
            add('e','1000',3);settle()
            fig=page.locator('#screen .figure').inner_text()
            assert fig.startswith('-NT$') and color('#screen .figure')==RED,(fig,color('#screen .figure'))

            # ③ Period summary: deposits green, expenses red, net change and closing balance by sign; row amounts too.
            page.evaluate("handleAction('fundPeriod')");settle()
            summary=colors('.modal .fund-period-summary .entry > strong')
            byLabel=dict(zip(page.evaluate("[...document.querySelectorAll('.modal .fund-period-summary .entry .entry-text')].map(e=>e.textContent.trim())"),summary))
            assert byLabel['期間存入（不算消費）'][1]==GREEN and byLabel['期間支出'][1]==RED,byLabel
            assert byLabel['期間淨變動'][1]==RED and byLabel['期末帳面餘額'][1]==RED,byLabel
            small=colors('.modal .entry-text small')
            assert sum(c==GREEN for _,c in small)==1 and sum(c==RED for _,c in small)==2,small
            page.evaluate("handleAction('close')")

            # ④ Dark mode uses lighter green/red that stay readable on the dark background.
            page.evaluate("document.documentElement.dataset.theme='dark'");settle()
            dred=DRED_SOFT if page.evaluate("document.documentElement.dataset.surface||''")=='soft' else DRED
            assert color('#screen .figure')==dred,(color('#screen .figure'),dred)
            rows=colors('#screen .fund-amount')
            assert any(c==DGREEN for _,c in rows) and any(c==dred for _,c in rows),rows
            page.evaluate("document.documentElement.dataset.theme='light'")

            # ⑤ Back to positive: green again (classes follow re-renders, not stuck).
            add('d','2000',4);settle()
            assert page.locator('#screen .figure').inner_text().startswith('NT$') and color('#screen .figure')==GREEN
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS money colours: balance green/red by sign, deposits green, expenses red, period summary, dark mode')
print('NOT TESTED: iPhone Safari rendering, colour-blind review (signs + − - are kept as the non-colour cue)')
