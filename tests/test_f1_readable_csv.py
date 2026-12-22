"""F1 / UX S11 (2026-12-22): CSV export can use readable column names. Raw format stays byte-compatible; the fund ledger
shows amounts in the original currency only when the record currency is known, otherwise blank with raw minor units.
Fake local data only. Chromium by default, WebKit with PAWDAYS_BROWSER=webkit; widths 390 and 320."""
from pathlib import Path
import os, shutil, tempfile, csv, io
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
VIS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden]')})"""
def serve(t):
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    return srv,f'http://127.0.0.1:{srv.server_port}/index.html'
def launch(pw,engine):
    return pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")
def set_english(page,url):
    page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.goto(url)

engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
def export(page,table,fmt):
    page.evaluate("handleAction('csvExport')");sheet=page.locator('.modal')
    sheet.locator('[data-csv-table]').select_option(table)
    sheet.locator('[data-csv-format]').select_option(fmt) if sheet.locator('[data-csv-format]').count() else None
    sheet.locator('[data-action=csvReview]').click()
    if sheet.locator('[data-csv-format]').input_value()!=fmt:
        sheet.locator('[data-csv-format]').select_option(fmt);sheet.locator('[data-action=csvReview]').click()
    with page.expect_download(timeout=15000) as d: sheet.locator('[data-action=csvDownload]').click()
    dl=d.value;return dl.suggested_filename,list(csv.reader(io.StringIO(Path(dl.path()).read_text(encoding='utf-8-sig')))),sheet
with tempfile.TemporaryDirectory() as td:
    srv,url=serve(Path(td))
    try:
        with sync_playwright() as pw:
            browser=launch(pw,engine)
            for width in (390,320):
                ctx=browser.new_context(viewport={'width':width,'height':844},accept_downloads=True);page=ctx.new_page()
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url);W=f'{engine} {width}'
                page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill('假資料甲');page.locator('form[data-form=pet] button[type=submit]').click()
                page.wait_for_function("meta.state.pets.length===1")
                page.evaluate("""()=>{const p=currentPet().id;
                  meta.state.fund_transactions.push({id:'f-twd',pet_id:p,occurred_on:'2026-12-01',kind:'expense',amount_minor:12345,note:'假看診',category:'醫療',memo:'',record_currency:'TWD'},
                   {id:'f-old',pet_id:p,occurred_on:'2026-11-02',kind:'deposit',amount_minor:500,note:'舊帳',category:'',memo:''});
                  meta.state.diary_entries.push({id:'d-1',pet_id:p,occurred_on:'2026-12-02',mood:'happy',note:'假日記'});render()}""")
                # raw stays the old schema
                name,raw,sheet=export(page,'diary_entries','raw')
                ok(raw[0]==['id','pet_id','occurred_on','mood','note','created_at','pet_name'],f'{W}: raw header unchanged {raw[0]}')
                ok('_readable' not in name,f'{W}: raw file name {name}')
                ok(no_overflow(page),f'{W}: no horizontal scroll in export sheet')
                small=page.evaluate("[...document.querySelectorAll('.modal select,.modal button')].filter(e=>e.getBoundingClientRect().height&&e.getBoundingClientRect().height<44).length")
                ok(small==0,f'{W}: export controls at least 44px')
                page.evaluate("close()")
                name,txt,sheet=export(page,'diary_entries','readable')
                ok(txt[0][:4]==['紀錄編號','毛孩編號','紀錄日期','心情'],f'{W}: readable diary header {txt[0]}')
                ok(name.endswith('.csv') and '_readable' in name,f'{W}: readable file name {name}')
                ok('紀錄日期' in sheet.locator('[data-csv-preview]').inner_text(),f'{W}: preview shows readable header')
                page.evaluate("close()")
                name,txt,sheet=export(page,'fund_transactions','readable')
                lines=txt
                ok(lines[0]==['交易編號','毛孩名稱','日期','收支類型','原幣別','金額（原幣元）','原始最小單位（未換算）','分類','備註'],f'{W}: fund header {lines[0]}')
                twd=[l for l in lines if l and l[0]=='f-twd'][0];old=[l for l in lines if l and l[0]=='f-old'][0]
                ok(twd[3]=='支出' and twd[4]=='TWD' and twd[5]=='123.45' and twd[6]=='12345',f'{W}: known currency shows amount {twd}')
                ok(old[3]=='存入' and old[4]=='未核對' and old[5]=='' and old[6]=='500',f'{W}: unknown currency stays blank {old}')
                page.evaluate("close()")
                name,raw,sheet=export(page,'fund_transactions','raw')
                ok(raw[0][:9]==['id','pet_id','occurred_on','kind','amount_minor','note','category','memo','pet_name'] and 'record_currency' in raw[0],f'{W}: raw fund header keeps original keys {raw[0]}')
                ok(not errors,f'{W}: no page errors {errors}')
                ctx.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'F1 S11 readable CSV cases passed ({engine}): {passed}')
