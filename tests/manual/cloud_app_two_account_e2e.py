"""PawDays cloud app end-to-end with two real test accounts — the real app UI in Chromium, logged in to the real project.

NOT run in CI. Same account file as cloud_two_account_e2e.py:
  PAWDAYS_E2E_ACCOUNTS=/path/to/accounts.json  python3 tests/manual/cloud_app_two_account_e2e.py
Logs in inside the page with the app's own Supabase client (email/password test accounts; the public UI only offers
Google). Creates fake records through the UI, checks they reach the cloud and survive a reload, runs the family
invite → join → remove flow between the two accounts, then deletes everything it created.
"""
import json, os, re, shutil, tempfile, time, secrets
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]
ACC = json.load(open(os.environ['PAWDAYS_E2E_ACCOUNTS']))
src = (ROOT / 'tests/manual/cloud_two_account_e2e.py').read_text()
api = {'__file__': str(ROOT / 'tests/manual/cloud_two_account_e2e.py')}
exec(src[:src.index("TA, A = login('a')")], api)   # http/rest/rows/login helpers only
results = []
def check(name, ok, detail=''):
    results.append({'check': name, 'pass': bool(ok), 'detail': '' if ok else str(detail)[:300]})
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)[:300]), flush=True)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

TA, A = api['login']('a'); TB, B = api['login']('b')
pet_name = 'E2E假資料小白' + secrets.token_hex(2)
with tempfile.TemporaryDirectory() as td:
    t = Path(td)
    for f in ['style.css', 'app.js', 'backup.js', 'sw.js', 'manifest.webmanifest', 'config.js']: shutil.copy(ROOT / f, t / f)
    (t / 'index.html').write_text((ROOT / 'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>'))
    (t / 'icons').mkdir()
    for f in ['icon-192.png', 'icon-512.png', 'apple-touch-icon.png']: shutil.copy(ROOT / 'icons' / f, t / 'icons' / f)
    srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(t))); Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}/index.html'
    pet_id = None
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
            def session(k):
                ctx = browser.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
                page = ctx.new_page(); errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
                page.goto(url); page.wait_for_function("typeof getClient==='function'")
                r = page.evaluate("async a=>{const c=await getClient();const {error}=await c.auth.signInWithPassword(a);return error?error.message:'ok'}", ACC[k])
                assert r == 'ok', r
                page.wait_for_function("meta.mode==='cloud'&&meta.cloudStatus==='ready'", timeout=90000)
                return ctx, page, errs
            ctxA, pa, errA = session('a')
            check('A logs in inside the app; cloud mode ready', pa.evaluate("meta.user?.id") == A)
            modal = lambda p: p.locator('.modal')
            # Create a pet and records through the UI.
            pa.evaluate("handleAction('addPet')"); modal(pa).locator('[name=name]').fill(pet_name); modal(pa).locator('form[data-form=pet] button[type=submit]').click()
            pa.wait_for_function(f"meta.state.pets.some(p=>p.name==={pet_name!r})", timeout=20000)
            pet_id = pa.evaluate(f"meta.state.pets.find(p=>p.name==={pet_name!r}).id"); pa.evaluate(f"meta.currentPet='{pet_id}';render()")
            pa.evaluate("handleAction('addDiary')"); f = modal(pa).locator('form[data-form=diary]'); f.locator('[name=note]').fill('E2E 雲端日記'); f.locator('button[type=submit]').click()
            pa.wait_for_function("meta.state.diary_entries.some(r=>String(r.note||'').includes('E2E 雲端日記'))", timeout=20000)
            pa.evaluate("meta.tab='fund';render()"); pa.evaluate("handleAction('fundExpense')"); f = modal(pa).locator('form[data-form=fund]')
            f.locator('[data-insight-amount="300"]').click(); f.locator('button:not([type=button])').last.click()
            pa.wait_for_function("meta.state.fund_transactions.length>=1", timeout=20000)
            check('overspend popup appears in cloud mode', pa.locator('#fund-notice').count() == 1)
            r = api['rows']('diary_entries', TA, f'?select=note&pet_id=eq.{pet_id}'); check('diary written by the app is in the cloud', r and r[0]['note'] == 'E2E 雲端日記', r)
            r = api['rows']('fund_transactions', TA, f'?select=amount_minor,kind&pet_id=eq.{pet_id}'); check('expense from quick button (300) is in the cloud', r and r[0]['amount_minor'] == 30000 and r[0]['kind'] == 'expense', r)
            check('B cannot see A records through the API', api['rows']('diary_entries', TB, f'?select=id&pet_id=eq.{pet_id}') == [])
            pa.reload(); pa.wait_for_function("meta.mode==='cloud'&&meta.cloudStatus==='ready'", timeout=90000)
            check('after reload the app reloads records from the cloud', pa.evaluate(f"meta.state.pets.some(p=>p.id==='{pet_id}')&&meta.state.diary_entries.some(r=>r.pet_id==='{pet_id}')"))
            # Family invite through the UI.
            pa.evaluate(f"handleAction('familyInvite','{pet_id}')"); pa.wait_for_timeout(1500)
            link = pa.evaluate("(document.querySelector('.modal')?.innerText.match(/\\S*#join=\\S+/)||[document.querySelector('.modal input[value*=\"#join=\"]')?.value])[0]||''")
            check('A gets an invite link', '#join=' in link, link)
            code = (re.search(r'#join=([A-Za-z0-9]{24,64})', link) or [None, ''])[1]
            ctxB, pb, errB = session('b')
            check('B does not see the pet before joining', not pb.evaluate(f"meta.state.pets.some(p=>p.id==='{pet_id}')"))
            pb.goto(url + '#join=' + code); pb.reload(); pb.wait_for_function("meta.mode==='cloud'&&meta.cloudStatus==='ready'", timeout=90000); pb.wait_for_timeout(800)
            jf = pb.locator('form[data-form=familyJoin]'); check('B opening the link sees the join form', jf.count() == 1)
            if jf.count():
                jf.locator('[name=display_name]').fill('E2E 家人'); jf.locator('button[type=submit]').click()
                pb.wait_for_function(f"meta.state.pets.some(p=>p.id==='{pet_id}')", timeout=90000)
            check('after joining, B sees the shared pet and its diary', pb.evaluate(f"meta.state.pets.some(p=>p.id==='{pet_id}')&&meta.state.diary_entries.some(r=>r.pet_id==='{pet_id}')"))
            pb.evaluate(f"meta.currentPet='{pet_id}';meta.tab='home';render()"); pb.wait_for_timeout(300)
            check('shared pet is marked as shared for B', pb.evaluate(f"isSharedPet(meta.state.pets.find(p=>p.id==='{pet_id}'))"))
            # A removes B through the family sheet (two taps).
            pa.reload(); pa.wait_for_function("meta.mode==='cloud'&&meta.cloudStatus==='ready'", timeout=90000)
            pa.evaluate(f"meta.currentPet='{pet_id}';render();handleAction('family')"); pa.wait_for_timeout(800)
            btn = pa.locator('[data-action=familyRemove]').first
            check('A sees B in the family list with a remove button', btn.count() == 1)
            if btn.count():
                btn.click(); pa.wait_for_timeout(300); btn = pa.locator('[data-action=familyRemove]').first
                if btn.count(): btn.click()
                pa.wait_for_timeout(2000)
            check('membership removed in the cloud', api['rows']('pet_members', TA, f'?select=member_id&pet_id=eq.{pet_id}') == [])
            pb.reload(); pb.wait_for_function("meta.mode==='cloud'&&meta.cloudStatus==='ready'", timeout=90000)
            check('after removal, B no longer sees the pet', not pb.evaluate(f"meta.state.pets.some(p=>p.id==='{pet_id}')"))
            # A cancels an open invite in the family sheet (two taps); the cancelled link no longer works for B.
            pa.evaluate(f"handleAction('familyInvite','{pet_id}')"); pa.wait_for_timeout(1500)
            link2 = pa.evaluate("document.querySelector('.modal input[data-invite-link]')?.value||''")
            code2 = (re.search(r'#join=([A-Za-z0-9]{24,64})', link2) or [None, ''])[1]
            pa.evaluate(f"handleAction('family','{pet_id}')"); pa.wait_for_selector('.modal [data-invite-row]', timeout=20000)
            check('A sees the open invite in the family sheet', pa.locator('.modal [data-invite-row]').count() == 1)
            b2 = pa.locator('.modal [data-action=familyInviteCancel]').first; b2.click(); pa.wait_for_timeout(200); b2.click()
            pa.wait_for_selector('.modal [data-invite-none]', timeout=20000)
            check('cancelled invite is gone in the cloud', api['rows']('pet_invites', TA, f'?select=id&pet_id=eq.{pet_id}&used_at=is.null') == [])
            s, j = api['http']('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': code2, 'member_name': 'x'})
            check('B cannot join with the cancelled link', bool(code2) and s >= 400, (code2, s, j))
            check('B still has no access after the cancelled link', api['rows']('pets', TB, f'?select=id&id=eq.{pet_id}') == [])
            check('no page errors in either session', not errA and not errB, errA + errB)
            browser.close()
    finally:
        srv.shutdown()
        if pet_id:
            for tok in (TA, TB): api['rest']('DELETE', 'pets', tok, f'?id=eq.{pet_id}')
        left = api['rows']('pets', TA, '?select=id&name=eq.' + __import__('urllib.parse').parse.quote(pet_name))
        check('cleanup: test pet deleted', not left, left)
fails = [r for r in results if not r['pass']]
print(json.dumps({'passed': sum(r['pass'] for r in results), 'failed': len(fails), 'failures': fails}, ensure_ascii=False))
raise SystemExit(1 if fails else 0)
