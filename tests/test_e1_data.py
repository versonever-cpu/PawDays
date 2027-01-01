"""E1 data accuracy: savings goals survive a real ZIP export/restore, and fund CSV files give the real amount.
Synthetic records only; an isolated local server with an empty config never contacts a backend.
PAWDAYS_BROWSER=chromium|webkit. Each check runs at 390 and 320 px and prints its own PASS/FAIL line."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import csv, io, os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1])
SHOTS = os.environ.get('PAWDAYS_SHOTS')
ENGINE = os.environ.get('PAWDAYS_BROWSER', 'chromium')
SAVINGS_KEY = "'pawdays-fund-savings:'+appearanceScope()"
failed = 0

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

# Downloads are captured as the exact Blob behind the tapped link, so both engines read the same bytes.
CAPTURE = """()=>{window.__blobs={};const make=URL.createObjectURL.bind(URL);
 URL.createObjectURL=b=>{const u=make(b);__blobs[u]=b;return u};
 window.addEventListener('click',e=>{const a=e.target.closest?.('a[download]');if(a){e.preventDefault();window.__saved=__blobs[a.href]}},true)}"""

def open_app(ctx, url, errors):
    page = ctx.new_page()
    if hasattr(page, 'set_default_timeout'): page.set_default_timeout(12000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url); page.evaluate(CAPTURE); return page

def add_pet(page, name):
    page.evaluate("()=>{close();openModal('addPet')}")
    page.locator('form[data-form=pet] [name=name]').fill(name)
    page.locator('form[data-form=pet] button:not([type=button])').first.click()
    page.wait_for_function('n=>meta.state.pets.some(p=>p.name===n)', arg=name)

def account(page): page.evaluate("()=>{close();handleAction('account')}")

def fund_tab(page): page.locator('.tabbar [data-tab=fund]').first.click()

def export_zip(page):
    account(page)
    page.locator('.modal [data-action=exportFull]').first.click()
    page.locator('.backup-save-link').wait_for()
    page.evaluate('()=>{window.__saved=null}')
    page.locator('.backup-save-link').click()
    return page.evaluate('async () =>Array.from(new Uint8Array(await __saved.arrayBuffer()))')

def rewrite(page, data, change):
    """Same archive with one edit to records.json, as an older or damaged file would hold."""
    return page.evaluate("""async ([data,change])=>{const files=PawDaysBackup.readZip(new Uint8Array(data));
      const m=JSON.parse(new TextDecoder().decode(files.get('records.json')));(0,eval)('('+change+')')(m);
      files.set('records.json',new TextEncoder().encode(JSON.stringify(m)));
      const zip=PawDaysBackup.zip([...files].map(([name,data])=>({name,data})));return Array.from(new Uint8Array(await zip.arrayBuffer()))}""", [data, change])

def choose_zip(page, data):
    page.evaluate("()=>{close();openModal('restoreGuest')}")
    page.evaluate("""data=>{const input=document.querySelector('form[data-form=restoreGuest] [name=archive]'),d=new DataTransfer();
      d.items.add(new File([new Uint8Array(data)],'backup.zip',{type:'application/zip'}));input.files=d.files;input.dispatchEvent(new Event('change',{bubbles:true}))}""", data)
    page.locator('form[data-form=restoreGuest] [name=accept]').check()
    page.locator('form[data-form=restoreGuest] button[type=submit]').click()

def restore(page, data, preferences=True):
    choose_zip(page, data)
    page.locator('[data-restore-review]').wait_for()
    text = page.locator('[data-restore-review]').inner_text()
    if preferences: page.locator('[name=restore_preferences]').check()
    page.locator('form[data-form=restoreGuest] button[type=submit]').click()
    page.wait_for_function('()=>meta.state.pets.length>0&&!meta.restoring&&!document.querySelector("form[data-form=restoreGuest]")')
    return text

def set_pool_goal(page, amount):
    fund_tab(page)
    page.locator('[data-action=fundSavingsMode][data-id=combined]').click()
    page.locator('#screen [data-action=fundGoal]').click()
    page.locator('form[data-form=fundPoolGoal] [name=goal]').fill(amount)
    page.locator('form[data-form=fundPoolGoal] button:not([type=button])').first.click()
    page.wait_for_function("()=>!document.querySelector('form[data-form=fundPoolGoal]')")

def savings(page):
    fund_tab(page)
    return page.evaluate("()=>{const e=document.querySelector('[data-fund-savings]');return [e.dataset.fundSavings,e.innerText.replace(/\\s+/g,' ')]}")

def no_overflow(page):
    assert page.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"), 'horizontal overflow'
    assert page.evaluate("()=>{const m=document.querySelector('.modal');return !m||m.scrollWidth<=m.clientWidth+1}"), 'sheet overflow'

def saved_csv(page):
    # arrayBuffer keeps the leading BOM; csv.DictReader receives text without it.
    raw = bytes(page.evaluate('async () =>Array.from(new Uint8Array(await __saved.arrayBuffer()))'))
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline='')))

def shot(page, name, width):
    if SHOTS: page.screenshot(path=f'{SHOTS}{name}-{ENGINE}-{width}.png')

def main(browser, url):
    global failed
    for width in (390, 320):
        errors = []
        def device(): return open_app(browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei'), url, errors)
        def check(name, fn):
            global failed
            del errors[:]
            try: fn(); assert not errors, errors; print(f'PASS {ENGINE} {width} {name}', flush=True)
            except Exception as e: failed += 1; print(f'FAIL {ENGINE} {width} {name}: {' '.join(str(e).split())[:300] if str(e) else type(e).__name__}', flush=True)
        store = {}

        def combined_goal():
            a = device(); add_pet(a, '假貓一號'); add_pet(a, '假狗二號')
            a.evaluate("()=>localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'light',accent:'clay',surface:'soft'}))")
            set_pool_goal(a, '4000')
            assert savings(a)[0] == 'combined' and 'NT$4,000' in savings(a)[1], savings(a)
            store.update(zip=export_zip(a), source=a)
            b = device(); assert b.evaluate('meta.state.pets.length') == 0
            review = restore(b, store['zip']); mode, text = savings(b); shot(b, 'pool-goal', width)
            assert mode == 'combined' and 'NT$4,000' in text, (mode, text[:120])
            assert 'NT$4,000' in review, review
            no_overflow(b); b.reload(); assert 'NT$4,000' in savings(b)[1]
        check('combined savings goal survives export, empty device, restore and reload', combined_goal)

        def pet_goal():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a)
            a.locator('#screen [data-action=fundGoal]').click()
            a.locator('form[data-form=fcGoal] [name=amount]').fill('1234')
            a.locator('form[data-form=fcGoal] button[type=submit]').click(); a.wait_for_timeout(300); a.evaluate('close()')
            assert 'NT$1,234' in savings(a)[1], savings(a)
            data = export_zip(a); b = device()
            choose_zip(b, data); b.wait_for_function("()=>meta.state.pets.length===1||!!document.querySelector('[data-restore-review]')")
            if b.locator('[data-restore-review]').count(): b.locator('form[data-form=restoreGuest] button[type=submit]').click()
            b.wait_for_function('()=>meta.state.pets.length===1&&!meta.restoring')
            mode, text = savings(b); assert mode == 'separate' and 'NT$1,234' in text, (mode, text[:120])
        check('one pet goal survives export and restore', pet_goal)

        def older_zip():
            source = store['source']
            # An older file: other preferences present, no savings block, goal only in fund_target_minor.
            old = rewrite(source, store['zip'], "m=>{delete m.preferences.app.fund_savings;m.tables.pets[0].fund_target_minor=560000}")
            b = device(); b.evaluate(f"()=>localStorage.setItem({SAVINGS_KEY},JSON.stringify({{mode:'separate',goals:{{TWD:70000,USD:0}}}}))")
            restore(b, old); mode, text = savings(b)
            assert mode == 'separate' and 'NT$5,600' in text, (mode, text[:120])
            assert b.evaluate('fundSavingsPrefs().goals.TWD') == 70000, 'older file replaced the device savings settings'
        check('older ZIP without savings settings restores and keeps the device setting', older_zip)

        def declined():
            b = device(); restore(b, store['zip'], preferences=False)
            assert b.evaluate(f'localStorage.getItem({SAVINGS_KEY})') is None and b.evaluate('meta.state.pets.length') == 2
        check('leaving device preferences unticked restores records only', declined)

        def invalid():
            source = store['source']
            for bad in ["{mode:'shared',goals:{TWD:0}}", "{mode:'combined',goals:{TWD:-100}}", "{mode:'combined',goals:{TWD:150}}", "{mode:'combined',goals:{TWD:'400000'}}",
                        "{mode:'combined',goals:{USD:1.5}}", "{mode:'combined',goals:{USD:99999999901}}", "{mode:'combined',goals:{JPY:100}}", "{mode:'combined'}", "{mode:'combined',goals:{},note:'x'}"]:
                message = source.evaluate("""async bytes=>{try{inspectGuestArchive(PawDaysBackup.readZip(new Uint8Array(bytes)));return ''}catch(e){return e.message}}""",
                    rewrite(source, store['zip'], 'm=>{m.preferences.app.fund_savings=' + bad + '}'))
                assert '儲蓄' in message or '本機偏好欄位' in message, (bad, message)
            b = device(); choose_zip(b, rewrite(source, store['zip'], "m=>{m.preferences.app.fund_savings={mode:'combined',goals:{TWD:-100}}}"))
            b.wait_for_function("()=>/儲蓄方式/.test(document.querySelector('.modal')?.innerText+document.getElementById('toast').textContent)")
            assert b.locator('[data-restore-review]').count() == 0 and b.evaluate('meta.state.pets.length') == 0
        check('invalid savings settings are rejected and nothing is restored', invalid)

        def ledger_page():
            a = device(); add_pet(a, '假貓一號')
            a.evaluate("""()=>{const p=currentPet(),row=(id,kind,minor,cur)=>({id,pet_id:p.id,kind,amount_minor:minor,occurred_on:localDate(),note:'假資料 '+id,created_at:new Date().toISOString(),
                ...(cur?{record_currency:cur,record_currency_meta:{version:1,source:'entry',confirmed_at:new Date().toISOString(),operation_id:id+'-op'}}:{})});
              window.__row=row;meta.state.fund_transactions.push(row('one','deposit',100));saveGuest();render()}""")
            return a

        def week_csv():
            a = ledger_page(); a.evaluate("()=>{meta.state.fund_transactions=[__row('twd','deposit',100,'TWD')];render()}")
            fund_tab(a); a.evaluate('fundWeekCsv(fundWeekContext())'); r = saved_csv(a)[0]
            assert (r['amount'], r['currency'], r['original_minor_units']) == ('1', 'TWD', '100'), r
        check('weekly CSV: NT$1 has amount 1', week_csv)

        def review_csv():
            a = ledger_page(); a.evaluate("()=>{meta.state.fund_transactions.push(__row('usd','expense',125,'USD'),__row('twd','deposit',100,'TWD'));render()}")
            a.locator('.tabbar [data-tab=health]').first.click(); a.locator('[data-record-review-entry]').click()
            a.locator('[data-review-export=csv]').click(); a.locator('[data-review-download]').wait_for(); a.locator('[data-review-download]').click()
            got = sorted((str(r.get('金額')), r['金額最小單位'], r['幣別']) for r in saved_csv(a) if r['金額最小單位'])
            assert got == [('', '100', 'unknown'), ('1', '100', 'TWD'), ('1.25', '125', 'USD')], got
        check('record review CSV: NT$1 is 1, US$1.25 is 1.25, unknown currency stays blank', review_csv)

        def toolbox_csv():
            a = ledger_page()
            def tool(name):
                account(a); a.locator('[data-wb-open]').click(); a.locator(f'[data-wb-tool={name}]').click()
                a.locator(f'[data-care-workbench={name}]').wait_for()
            def run():
                a.locator('[data-wb-action=build]').click(); a.wait_for_function("()=>!!document.querySelector('[data-wb-export=csv]:not([disabled])')")
                a.locator('[data-wb-export=csv]').click(); a.locator('[data-wb-download]').wait_for(); a.locator('[data-wb-download]').click(); return saved_csv(a)
            tool('ledger')
            for table, column in (('daily', 'deposits'), ('cashflow', 'net')):
                a.locator('[data-wb-input=csv-table]').select_option(table); r = run()[-1]
                assert (r.get(column), r.get('currency'), r[column + '_minor']) == ('1.00', 'TWD', '100'), (table, r)
            tool('mapping')
            a.evaluate("""()=>{const i=document.querySelector('[data-wb-input=mapping-file]'),d=new DataTransfer();d.items.add(new File(['Date,Amount\\n2026-11-01,1\\n'],'m.csv',{type:'text/csv'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}))}""")
            a.locator('[data-wb-input=target]').select_option('fund'); a.locator('[data-wb-action=read-columns]').click()
            a.wait_for_function("()=>document.querySelector('[data-wb-input=date-column]').options.length>2")
            a.locator('[data-wb-input=date-column]').select_option('0'); a.locator('[data-wb-input=value-column]').select_option('1')
            a.locator('[data-wb-input=direction]').select_option('expense')
            if not a.locator('[data-wb-input=currency-confirmed]').is_checked(): a.locator('[data-wb-input=currency-confirmed]').check()
            r = run()[0]; assert (r.get('amount'), r['amount_minor'], r['currency']) == ('1', '100', 'TWD'), r
        check('toolbox ledger and mapping CSV give amounts next to stored units', toolbox_csv)

with tempfile.TemporaryDirectory() as td:
    for name in ('index.html', 'style.css', 'app.js', 'backup.js', 'sw.js', 'offline-queue.js', 'manifest.webmanifest'): shutil.copy(ROOT / name, td)
    shutil.copytree(ROOT / 'icons', Path(td) / 'icons'); (Path(td) / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    index = Path(td) / 'index.html'; index.write_text(index.read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))  # expose app functions to the checks
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=td)); Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            if ENGINE == 'webkit': browser = pw.webkit.launch()
            else: browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome') or None, args=['--no-sandbox'])
            main(browser, f'http://127.0.0.1:{server.server_port}/index.html'); browser.close()
    finally: server.shutdown()
print('E1 data accuracy:', 'FAIL' if failed else 'PASS', f'({failed} failed)')
sys.exit(1 if failed else 0)
