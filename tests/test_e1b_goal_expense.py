"""E1b: an older savings goal with no currency stays visible until the owner confirms it, and a negative expense says how it is saved.
Synthetic records only; an isolated local server with an empty config never contacts a backend.
PAWDAYS_BROWSER=chromium|webkit. Each check runs at 390 and 320 px and prints its own PASS/FAIL line."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1])
SHOTS = os.environ.get('PAWDAYS_SHOTS')
ENGINE = os.environ.get('PAWDAYS_BROWSER', 'chromium')
failed = 0

LANG = "()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}"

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
    # An older pet: the app used to store this goal by itself; since PR #97 a new pet has none.
    page.evaluate('n=>{meta.state.pets.find(p=>p.name===n).fund_target_minor=1000000;if(meta.mode==="guest")saveGuest();render()}', name)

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

def savings(page):
    fund_tab(page)
    return page.evaluate("()=>{const e=document.querySelector('[data-fund-savings]');return [e.dataset.fundSavings,e.innerText.replace(/\\s+/g,' ')]}")

def no_overflow(page):
    assert page.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"), 'horizontal overflow'
    assert page.evaluate("()=>{const m=document.querySelector('.modal');return !m||m.scrollWidth<=m.clientWidth+1}"), 'sheet overflow'

def shot(page, name, width):
    if SHOTS:
        page.evaluate("()=>{document.getElementById('toast')?.classList.remove('show');if(!document.querySelector('.modal'))document.querySelector('[data-goal-pending]')?.scrollIntoView({block:'center'})}")
        page.wait_for_timeout(400); page.screenshot(path=f'{SHOTS}{name}-{ENGINE}-{width}.png')

def main(browser, url):
    global failed
    for width in (390, 320):
        errors = []
        opened = []
        def device(): opened.append(browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')); return open_app(opened[-1], url, errors)
        def check(name, fn):
            global failed
            del errors[:]
            try: fn(); assert not errors, errors; print(f'PASS {ENGINE} {width} {name}', flush=True)
            except Exception as e: failed += 1; print(f'FAIL {ENGINE} {width} {name}: {' '.join(str(e).split())[:300] if str(e) else type(e).__name__}', flush=True)
            while opened: opened.pop().close()

        def goals(page): return page.evaluate("()=>currentPet().profile_details?.fund_currency_v1?.goals?.map(g=>[g.currency,g.target_minor])||[]")
        def patch(page, js): page.evaluate("()=>{(" + js + ")(currentPet());saveGuest();render()}")
        def pending(page, number, currency, money):
            text = savings(page)[1]
            assert '待核對幣別' in text and '儲蓄目標 ' + number + ' ' in text, text[:200]
            status = page.locator('[data-goal-pending] .stat').inner_text()
            assert 'NT$' not in status and 'US$' not in status and '%' not in status, status
            assert page.locator('[data-fund-savings] .progress').count() == 0 and page.locator('[data-goal-eta]').count() == 0
            button = page.locator('[data-action=fcGoalConfirm]').inner_text()
            assert currency in button and money in button, button
            no_overflow(page)
        def deposit(page, amount):
            page.evaluate("()=>{close();handleAction('fundDeposit')}")
            page.locator('form[data-form=fund] [name=amount]').fill(amount)
            page.locator('form[data-form=fund] button.wide:not([type=button])').last.click()
            page.wait_for_function("()=>!document.querySelector('form[data-form=fund]')")

        def original_path():
            a = device(); add_pet(a, '假貓一號'); pending(a, '10,000', 'TWD', 'NT$10,000')
            deposit(a, '1'); pending(a, '10,000', 'TWD', 'NT$10,000'); shot(a, 'goal-zh', width)
            assert goals(a) == [] and a.evaluate('currentPet().fund_target_minor') == 1000000
            a.locator('[data-action=fcGoalConfirm]').click(); a.wait_for_function("()=>!document.querySelector('[data-goal-pending]')")
            assert goals(a) == [['TWD', 1000000]] and a.evaluate('currentPet().fund_target_minor') == 1000000
            a.reload(); text = savings(a)[1]
            assert 'NT$10,000' in text and '0%' in text and '待核對' not in text and goals(a) == [['TWD', 1000000]], text[:200]
        check('first deposit keeps the goal visible; one tap saves it as TWD and it survives reload', original_path)

        def no_false_progress():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a); deposit(a, '20000')
            pending(a, '10,000', 'TWD', 'NT$10,000')
            assert a.locator('[data-goal-celebrate]').count() == 0 and a.evaluate('goalHistory().length') == 0
            assert a.evaluate('n24GoalEta()') == '' and a.evaluate('fundSavings().goal') == 0
            a.locator('[data-action=fcGoalConfirm]').click(); a.wait_for_function("()=>!document.querySelector('[data-goal-pending]')")
            assert '100%' in savings(a)[1] and a.locator('[data-goal-celebrate]').count() == 0
        check('no percentage, estimate or celebration before confirmation', no_false_progress)

        def changed_currency():
            a = device(); add_pet(a, '假貓一號'); patch(a, "p=>{p.profile_details={...p.profile_details,currency:'USD'};p.fund_target_minor=123450}")
            pending(a, '1,234.50', 'USD', 'US$1,234.50'); stale = a.locator('[data-action=fcGoalConfirm]').get_attribute('data-id')
            patch(a, "p=>{p.profile_details={...p.profile_details,currency:'TWD'}}")
            message = a.evaluate("async v=>{try{await handleAction('fcGoalConfirm',v);return ''}catch(e){return e.message}}", stale)
            assert '沒有保存' in message and goals(a) == [], (message, goals(a))
            patch(a, "p=>{p.profile_details={...p.profile_details,currency:'USD'}}"); fund_tab(a)
            a.locator('[data-action=fcGoalConfirm]').click(); a.reload()
            assert 'US$1,234.50' in savings(a)[1] and goals(a) == [['USD', 123450]]
        check('changed currency: the button names the current currency and a stale tap saves nothing', changed_currency)

        def other_currency():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a)
            a.locator('[data-action=fcGoalConfirm]').click(); patch(a, "p=>{p.profile_details={...p.profile_details,currency:'USD'}}")
            text = savings(a)[1]; assert '待核對' not in text and '10,000' not in text and goals(a) == [['TWD', 1000000]], text[:200]
        check('a goal already set in another currency is not offered twice', other_currency)

        def zero_invalid():
            a = device(); add_pet(a, '假貓一號')
            for bad in ('0', '-500', '1.5', "'x'", 'null', '1e17'):
                patch(a, 'p=>{p.fund_target_minor=' + bad + '}'); text = savings(a)[1]
                assert '待核對' not in text and 'NT$0' in text and 'NaN' not in text, (bad, text[:160])
        check('zero or invalid older goals show no confirmation', zero_invalid)

        def combined():
            a = device(); add_pet(a, '假貓一號'); add_pet(a, '假狗二號'); fund_tab(a)
            a.locator('[data-action=fundSavingsMode][data-id=combined]').click(); mode, text = savings(a)
            assert mode == 'combined' and '待核對' not in text, text[:160]
            a.locator('[data-action=fundSavingsMode][data-id=separate]').click(); pending(a, '10,000', 'TWD', 'NT$10,000')
        check('combined savings keep their own goal', combined)

        def failed_save():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a)
            message = a.evaluate("""async () =>{const real=saveGuest;saveGuest=()=>{throw Error('full')};
              try{await handleAction('fcGoalConfirm',document.querySelector('[data-action=fcGoalConfirm]').dataset.id);return ''}catch(e){return e.message}finally{saveGuest=real}}""")
            assert message == 'full' and goals(a) == [], (message, goals(a)); a.reload(); pending(a, '10,000', 'TWD', 'NT$10,000')
        check('a failed save leaves nothing half written', failed_save)

        def old_backup():
            a = device(); add_pet(a, '假貓一號'); deposit(a, '1')
            old = rewrite(a, export_zip(a), "m=>{m.tables.pets[0].fund_target_minor=560000}")
            b = device(); choose_zip(b, old); b.wait_for_function("()=>meta.state.pets.length===1||!!document.querySelector('[data-restore-review]')")
            if b.locator('[data-restore-review]').count(): b.locator('form[data-form=restoreGuest] button[type=submit]').click()
            b.wait_for_function('()=>meta.state.pets.length===1&&!meta.restoring'); pending(b, '5,600', 'TWD', 'NT$5,600')
            b.locator('[data-action=fcGoalConfirm]').click(); b.reload(); assert goals(b) == [['TWD', 560000]]
        check('older backup with only the old goal restores as unconfirmed', old_backup)

        def ledger():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a)
            for action in ('fcOpen', 'fundGoal'):
                a.evaluate("name=>{close();return handleAction(name)}", action)
                assert '10,000（待核對幣別）' in a.locator('[data-fc-goal-pending]').inner_text(); no_overflow(a)
        check('currency ledger and goal form describe the same unconfirmed goal', ledger)

        def cloud():
            a = device(); add_pet(a, '假貓一號')
            text = a.evaluate("""()=>{const mode=meta.mode;try{meta.mode='cloud';return [fundSavings().goal,fundSavings().pendingGoal||0,fund()]}finally{meta.mode=mode}}""")
            assert text[:2] == [1000000, 0] and 'NT$10,000' in text[2] and '0%' in text[2] and 'fcGoalConfirm' not in text[2], text[:2]
        check('cloud goal view is unchanged', cloud)

        HINT = '[data-fund-sign-hint]'
        def hint(page): return page.locator(HINT).inner_text().strip()
        def expense(page, name='fundExpense'): page.evaluate("n=>{close();return handleAction(n)}", name); page.locator('form[data-form=fund] [name=amount]').wait_for()

        def new_expense():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a); expense(a); field = a.locator('form[data-form=fund] [name=amount]')
            assert hint(a) == ''; field.fill('-5'); assert hint(a) == '會記為支出 NT$5', hint(a); shot(a, 'hint-zh', width); no_overflow(a)
            assert a.locator(HINT).get_attribute('aria-live') == 'polite' and field.get_attribute('aria-describedby') == a.locator(HINT).get_attribute('id')
            # Digits without a sign: nothing while typing; the sign and the hint appear together once the field is committed.
            a.evaluate("()=>{const f=document.querySelector('form[data-form=fund] [name=amount]');f.value='5';f.dispatchEvent(new Event('input',{bubbles:true}))}"); assert hint(a) == '', hint(a)
            a.evaluate("()=>document.querySelector('form[data-form=fund] [name=amount]').dispatchEvent(new Event('change',{bubbles:true}))"); assert field.input_value() == '-5' and hint(a) == '會記為支出 NT$5'
            for value, want in (('-0', ''), ('-1.5', ''), ('', ''), ('-1200', '會記為支出 NT$1,200'), ('-5', '會記為支出 NT$5')): field.fill(value); assert hint(a) == want, (value, hint(a))
            a.locator('form[data-form=fund] button.wide:not([type=button])').last.click(); a.wait_for_function("()=>!document.querySelector('form[data-form=fund]')")
            row = a.evaluate("()=>meta.state.fund_transactions.map(r=>[r.id,r.kind,r.amount_minor])[0]"); assert row[1:] == ['expense', 500], row
            a.evaluate("id=>{close();return handleAction('editFund',id)}", row[0]); a.locator('form[data-form=fundEdit]').wait_for(); field = a.locator('form[data-form=fundEdit] [name=amount]')
            assert field.input_value() == '-5' and hint(a) == '會記為支出 NT$5', hint(a)
            kind = a.locator('form[data-form=fundEdit] [name=kind]'); kind.select_option('deposit'); assert hint(a) == '' and field.input_value() == '5'
            kind.select_option('expense'); assert hint(a) == '會記為支出 NT$5'
        check('new and edited expenses say how a negative amount is saved', new_expense)

        def shortcuts():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a); expense(a)
            a.locator('[data-insight-amount="-100"]').click(); assert hint(a) == '會記為支出 NT$100', hint(a)
            a.locator('[data-insight-amount="-300"]').click(); assert hint(a) == '會記為支出 NT$400', hint(a)
            a.locator('[data-insight-amount="0"]').click(); assert hint(a) == ''
            a.evaluate("()=>{const f=document.querySelector('form[data-form=fund]');fillFundExpense(f,25000,'醫療','假資料',localDate())}"); assert hint(a) == '會記為支出 NT$250'
        check('amount shortcuts and saved expenses update the hint', shortcuts)

        def deposit_blocked():
            a = device(); add_pet(a, '假貓一號'); fund_tab(a); a.evaluate("()=>handleAction('fundDeposit')")
            field = a.locator('form[data-form=fund] [name=amount]'); field.fill('-5'); assert hint(a) == ''
            a.locator('form[data-form=fund] button.wide:not([type=button])').last.click(); a.wait_for_timeout(300)
            assert a.evaluate('meta.state.fund_transactions.length') == 0 and a.locator('form[data-form=fund]').count() == 1
        check('a negative deposit is still refused, with no hint', deposit_blocked)

        def group_expense():
            # Shared expenses never used the sign helper: a negative total is refused there, before and after this change.
            a = device(); add_pet(a, '假貓一號'); add_pet(a, '假狗二號')
            a.evaluate("()=>{const g={id:crypto.randomUUID(),name:'假群組',members:meta.state.pets.map(p=>p.id)};savePetGroups({groups:[g],batches:[]});return handleAction('petGroupFund',g.id)}")
            form = a.locator('form[data-form=petGroupFund]'); form.locator('[name=fc_group_confirm]').check(); form.locator('[name=amount]').fill('-5')
            assert form.locator(HINT).count() == 0
            message = a.evaluate("async () =>{try{await handleSubmit(document.querySelector('form[data-form=petGroupFund]'));return ''}catch(e){return e.message}}")
            assert '金額' in message and a.evaluate('meta.state.fund_transactions.length') == 0, message
        check('a negative shared expense is refused', group_expense)

        def english_usd():
            a = device(); add_pet(a, 'Sample Cat'); patch(a, "p=>{p.profile_details={...p.profile_details,currency:'USD'}}")
            a.evaluate(LANG); text = savings(a)[1]; assert 'Currency not confirmed' in text and 'Confirm as a USD goal (US$10,000.00)' in text, text[:300]
            no_overflow(a); shot(a, 'goal-en', width); expense(a); a.locator('form[data-form=fund] [name=amount]').fill('-5.25')
            assert hint(a) == 'Will be saved as an expense of US$5.25', hint(a); no_overflow(a); shot(a, 'hint-en', width)
        check('English text and US dollar cents', english_usd)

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
print('E1b goal and expense hint:', 'FAIL' if failed else 'PASS', f'({failed} failed)')
sys.exit(1 if failed else 0)
