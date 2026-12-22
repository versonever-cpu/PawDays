"""F1 / UX S11 (2026-12-22): CSV export can use readable column names. Raw format stays byte-compatible; the fund ledger
shows amounts in the original currency only when the record currency is known, otherwise blank with raw minor units.
The readable file also ends with a "possible duplicate" column (Verso 2026-12-22, option b): rows identical in
every column except record ID / creation time are marked, similar rows are not, and no row is removed.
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
saved=[]
def wb_open(page,tool):
    page.evaluate("close()");page.evaluate("handleAction('account')");page.wait_for_selector('[data-wb-open]')
    page.locator('[data-wb-open]').first.click();page.locator(f'[data-wb-tool={tool}]').click();page.wait_for_selector('.modal [data-wb-input]',state='attached');return page.locator('.modal')

def export(page,table,fmt):
    page.evaluate("handleAction('csvExport')");sheet=page.locator('.modal')
    sheet.locator('[data-csv-table]').select_option(table)
    sheet.locator('[data-csv-format]').select_option(fmt) if sheet.locator('[data-csv-format]').count() else None
    sheet.locator('[data-action=csvReview]').click()
    if sheet.locator('[data-csv-format]').input_value()!=fmt:
        sheet.locator('[data-csv-format]').select_option(fmt);sheet.locator('[data-action=csvReview]').click()
    with page.expect_download(timeout=15000) as d: sheet.locator('[data-action=csvDownload]').click()
    dl=d.value;keep=Path(tempfile.mkdtemp())/dl.suggested_filename;shutil.copy(dl.path(),keep);saved.append(str(keep));return dl.suggested_filename,list(csv.reader(io.StringIO(Path(dl.path()).read_text(encoding='utf-8-sig')))),sheet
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
                  meta.state.fund_transactions.push({id:'f-twd2',pet_id:p,occurred_on:'2026-12-01',kind:'expense',amount_minor:12345,note:'假看診',category:'醫療',memo:'',record_currency:'TWD'});
                  meta.state.diary_entries.push({id:'d-1',pet_id:p,occurred_on:'2026-12-02',mood:'happy',note:'假日記'},
                   {id:'d-2',pet_id:p,occurred_on:'2026-12-02',mood:'happy',note:'假日記'},
                   {id:'d-3',pet_id:p,occurred_on:'2026-12-02',mood:'happy',note:'假日記，另一件事'},
                   {id:'d-4',pet_id:p,occurred_on:'2026-12-02',mood:'happy',note:'假日記 '},
                   {id:'d-5',pet_id:p,occurred_on:'2026-12-03',mood:'happy',note:'假日記'});saveGuest();render()}""")
                # raw stays the old schema
                name,raw,sheet=export(page,'diary_entries','raw')
                ok(raw[0]==['id','pet_id','occurred_on','mood','note','created_at','pet_name'],f'{W}: raw header unchanged {raw[0]}')
                ok('_readable' not in name,f'{W}: raw file name {name}')
                ok(len(raw)==6 and '可能重複' not in raw[0],f'{W}: raw keeps 5 rows and no duplicate column {len(raw)}')
                ok(no_overflow(page),f'{W}: no horizontal scroll in export sheet')
                small=page.evaluate("[...document.querySelectorAll('.modal select,.modal button')].filter(e=>e.getBoundingClientRect().height&&e.getBoundingClientRect().height<44).length")
                ok(small==0,f'{W}: export controls at least 44px')
                page.evaluate("close()")
                name,txt,sheet=export(page,'diary_entries','readable')
                ok(txt[0][:4]==['紀錄編號','毛孩編號','紀錄日期','心情'],f'{W}: readable diary header {txt[0]}')
                ok(name.endswith('.csv') and '_readable' in name,f'{W}: readable file name {name}')
                ok(len(txt)==6 and txt[0][-1]=='可能重複',f'{W}: readable keeps 5 rows and adds the duplicate column {len(txt)} {txt[0]}')
                dup={r[0]:r[-1] for r in txt[1:]}
                ok(dup['d-1']=='可能重複：與 d-2 內容相同' and dup['d-2']=='可能重複：與 d-1 內容相同',f'{W}: exact duplicates marked {dup}')
                ok(dup['d-3']=='' and dup['d-4']=='' and dup['d-5']=='',f'{W}: similar rows (other note, extra space, other date) not marked {dup}')
                ok(sheet.locator('[data-csv-duplicate-rule]').count()==1,f'{W}: duplicate rule explained on the sheet')
                ok('紀錄日期' in sheet.locator('[data-csv-preview]').inner_text(),f'{W}: preview shows readable header')
                readable_file=saved[-1];before=page.evaluate("JSON.stringify([meta.state.diary_entries.length,meta.state.fund_transactions.length])")
                m=wb_open(page,'inspector');m.locator('[data-wb-input=file-a]').set_input_files(readable_file);m.locator('[data-wb-action=build]').click();page.wait_for_timeout(800)
                summary=m.locator('table').first.inner_text();head=m.locator('table').nth(1).inner_text()
                ok('主要原列數\t5' in summary and '可能重複' in head,f'{W}: export inspector reads the readable file, 5 rows, duplicate column shown {summary!r}')
                after=page.evaluate("JSON.stringify([meta.state.diary_entries.length,meta.state.fund_transactions.length])")
                ok(before==after,f'{W}: reading the readable file in the read-only tools writes no records {before} {after}')
                page.evaluate("close()")
                name,txt,sheet=export(page,'fund_transactions','readable')
                lines=txt
                ok(lines[0]==['交易編號','毛孩名稱','日期','收支類型','原幣別','金額（原幣元）','原始最小單位（未換算）','分類','備註','紀錄狀態','可能重複'] and len(lines)==4,f'{W}: fund header {lines[0]}')
                twd=[l for l in lines if l and l[0]=='f-twd'][0];old=[l for l in lines if l and l[0]=='f-old'][0]
                ok(twd[3]=='支出' and twd[4]=='TWD' and twd[5]=='123.45' and twd[6]=='12345' and twd[9]=='' and twd[10]=='可能重複：與 f-twd2 內容相同',f'{W}: known currency shows amount and duplicate {twd}')
                ok(old[3]=='存入' and old[4]=='未核對' and old[5]=='' and old[6]=='500' and old[9]=='' and old[10]=='',f'{W}: unknown currency stays blank, not a duplicate {old}')
                page.evaluate("close()")
                name,raw,sheet=export(page,'fund_transactions','raw')
                ok(len(raw)==4 and raw[0][:9]==['id','pet_id','occurred_on','kind','amount_minor','note','category','memo','pet_name'] and 'record_currency' in raw[0],f'{W}: raw fund header keeps original keys {raw[0]}')
                # Pure-function checks: hidden columns never decide a duplicate; withdrawn rows say so.
                fx=page.evaluate("""()=>{const keys=CSV_SCHEMAS.fund_transactions;const row=o=>keys.map(k=>o[k]??'');
                  const base={pet_id:'p',occurred_on:'2026-12-03',kind:'expense',amount_minor:320000,note:'',category:'',memo:'',pet_name:'甲',record_currency:'TWD'};
                  const rows=[row({...base,id:'x1',record_fx:JSON.stringify({group:'g1'})}),row({...base,id:'x2',record_fx:JSON.stringify({group:'g2'})}),
                    row({...base,id:'w1',record_withdrawn_at:'2026-12-04T00:00:00Z'}),row({...base,id:'w2',occurred_on:'2026-12-05'})];
                  return csvReadableOutput('fund_transactions',rows).values.map(v=>[v[0],v[9],v[10]])}""")
                ok(fx[0]==['x1','','可能重複：與 x2 內容相同'] and fx[1][2]=='可能重複：與 x1 內容相同',f'{W}: rows identical in every written column are marked even if a hidden exchange group differs {fx}')
                ok(fx[2][1]=='已撤回，不計入金額' and fx[2][2]=='' and fx[3][1]=='',f'{W}: withdrawn transaction is labelled and not matched with live rows {fx}')
                page.evaluate("close()")
                if width==390:
                    set_english(page,url)
                    name,txt,sheet=export(page,'diary_entries','readable')
                    ok(txt[0][-1]=='Possible duplicate' and {r[0]:r[-1] for r in txt[1:]}['d-1']=='Possible duplicate: same content as d-2',f'{W}: English duplicate column {txt[0][-1]}')
                    page.evaluate("close()")
                ok(not errors,f'{W}: no page errors {errors}')
                ctx.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'F1 S11 readable CSV cases passed ({engine}): {passed}')
