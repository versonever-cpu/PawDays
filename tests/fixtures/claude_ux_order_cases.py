"""Claude batch 17 part 3 (2026-11-06): each tab shows its main job first (balance and deposit/expense, walk timer, health
record buttons, pet card); insight panels follow. Fake local data only."""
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
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal')
            page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿福');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            page.evaluate('pdHomeShowAll()')  # 11/24 20:10: 今天的摘要 is off on home by default; switch it on as settings would
            order="(()=>{const k=[...document.getElementById('screen').children];return k.map(e=>e.matches('[data-insight-panel]')?'P':e.className)})()"
            top=lambda sel: page.evaluate(f"document.querySelector('#screen {sel}')?.getBoundingClientRect().top??-1")
            # Each tab's main job comes before the insight panel, and the panel is still there exactly once.
            for tab,main in [('fund','[data-action=fundDeposit]'),('walk','.walk-circle'),('health','[data-action=addHealth]'),('home','.pet-overview')]:
                page.evaluate(f"meta.tab='{tab}';render()");page.wait_for_timeout(50)
                assert page.locator('#screen [data-insight-panel]').count()==1,tab
                pt=top('[data-insight-panel]' if tab!='home' else '[data-action=insightOverview]');mt=top(main)  # owner 11/24: home's panel is merged into 今天的摘要
                assert 0<=mt<pt,(tab,mt,pt,page.evaluate(order))
                assert mt<844-120,(tab,'main action must be on the first screen',mt)
                page.evaluate("render()");page.wait_for_timeout(30)
                assert page.locator('#screen [data-insight-panel]').count()==1 and top(main)<top('[data-insight-panel]' if tab!='home' else '[data-action=insightOverview]'),(tab,'after re-render')
            page.evaluate("meta.tab='fund';render()")
            assert top('[data-action=fundExpense]')<top('[data-insight-panel]')
            assert top('button.wide')<top('[data-insight-panel]'),'fund summary buttons stay with the balance'
            # Panel buttons still work after moving.
            page.locator('#screen [data-insight-panel] [data-action=insightBudget]').click();page.wait_for_timeout(50)
            assert modal().count()==1;page.evaluate("handleAction('close')")
            # Three medication times fit at 390px: each value is fully visible (no clipped "08:00 P").
            page.evaluate("handleAction('addMedication')");page.wait_for_timeout(50)
            row=modal().locator('.time-row').first
            assert row.locator('input').count()==3
            w=page.evaluate("[...document.querySelectorAll('.modal .time-row input')].map(i=>Math.round(i.getBoundingClientRect().width))");w=[x for x in w if x];assert len(w)==3 and all(x>=90 for x in w),w
            assert not page.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS UX order: fund/walk/health/home put the main action before the insight panel, stable across re-render; three medication times fit at 390px')
