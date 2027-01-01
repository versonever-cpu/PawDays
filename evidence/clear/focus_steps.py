"""Step-by-step focus record for cancelling a family invite (#260). Fake data, local server only.
usage: python3 focus_steps.py <product folder> <output folder> [--engine chromium|webkit] [--width 390 --width 320]
Every key press writes one line: key, focused control, its place in the tab order, inside the dialog or not.
The expected tab order is read from the page by this script (visible, enabled, tabIndex >= 0), not from the app's own selector."""
import argparse, datetime, hashlib, json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
a = argparse.ArgumentParser(); a.add_argument('product'); a.add_argument('out'); a.add_argument('--engine', default='chromium'); a.add_argument('--width', type=int, action='append')
a = a.parse_args(); product = Path(a.product).resolve(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
import os
server = subprocess.Popen(['node', str(Path(__file__).resolve().parent / 'fixture.mjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=dict(os.environ, PAWDAYS=str(product)))
def ask(line=None):
    if line: print(line, file=server.stdin, flush=True)
    return json.loads(server.stdout.readline())
base = ask()['url']; assert base.startswith('http://127.0.0.1:')
INV, DEL, SIT, CLOSE = ['.modal [data-action=%s]' % x for x in ('familyInvite', 'familyInviteCancel', 'sitterOwner', 'close')]
WHERE = """()=>{const m=document.querySelector('.modal'),e=document.activeElement;
 const list=m?[...m.querySelectorAll('*')].filter(x=>x.tabIndex>=0&&!x.matches(':disabled')&&x.checkVisibility({visibilityProperty:true})&&x.getClientRects().length):[];
 const name=x=>(x.dataset?.action||x.name||x.tagName)+(x.dataset?.action==='familyInviteCancel'?'#'+([...m.querySelectorAll('[data-action=familyInviteCancel]')].indexOf(x)+1):'');
 return {name:e?name(e):'none',index:list.indexOf(e),inside:!!m&&m.contains(e),body:e===document.body,order:list.map(name)}}"""
# How the button that PD-103 adds after the invites looks. The page is changed in the test only; the product is not.
CASES = {'button-shown': None, 'button-disabled': 'e=>{e.disabled=true}', 'button-hidden': 'e=>{e.hidden=true;e.style.display="none"}', 'button-absent': 'e=>{e.remove()}'}
lines, checks = [], []
def say(s): lines.append(s)
def check(name, ok): checks.append((name, bool(ok))); say(('    PASS ' if ok else '    FAIL ') + name)

def run(browser, width, case):
    ids = ask('new'); tag = f'{width}/{case}'; say(f'\n## {tag}')
    ctx = browser.new_context(viewport={'width': width, 'height': 844}, has_touch=True, locale='zh-TW', timezone_id='Asia/Taipei', service_workers='block')
    outside, errors = [], []
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base) else (outside.append(1), r.abort()))
    ctx.add_init_script("localStorage.setItem('lab-session'," + json.dumps(json.dumps({'id': ids['a'], 'email': 'a@example.invalid'})) + ')')
    p = ctx.new_page(); p.set_default_timeout(8000); p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(base); p.wait_for_function("window.__lab && __lab('meta.mode===\"cloud\" && meta.cloudStatus===\"ready\" && !meta.busy')"); p.wait_for_timeout(250)
    def where(label):
        w = p.evaluate(WHERE); say(f"  {label:<26} -> {w['name']:<24} place {w['index'] + 1}/{len(w['order'])}  {'in dialog' if w['inside'] else 'OUTSIDE'}{'  BODY' if w['body'] else ''}"); return w
    def key(k, wait=60): p.keyboard.press(k); p.wait_for_timeout(wait); return where(k)
    def open_family(rows):
        p.locator('[data-action=pets]').first.focus(); p.keyboard.press('Enter'); b = p.locator('.modal [data-action=family][data-id="' + ids['dog'] + '"]'); b.wait_for(); b.focus(); p.keyboard.press('Enter')
        p.locator(INV).wait_for(); p.locator('[data-invite-loading]').wait_for(state='detached'); p.wait_for_function('([s,n])=>document.querySelectorAll(s).length===n', arg=[DEL, rows]); p.locator(SIT).wait_for()
        if CASES[case]: p.locator(SIT).evaluate(CASES[case])
        p.locator(CLOSE).focus(); w = where('open, on close'); say('  tab order: ' + ' > '.join(w['order']))
        check(f'{tag} {rows} rows: the added button is {"in" if case == "button-shown" else "not in"} the tab order', ('sitterOwner' in w['order']) == (case == 'button-shown'))
        return w
    def add_invite():
        p.locator(INV).focus(); p.keyboard.press('Enter'); p.locator('[data-invite-link]').wait_for(); p.keyboard.press('Escape'); p.locator('.modal').wait_for(state='detached')
    def circle(label):
        w = p.evaluate(WHERE); n, at = len(w['order']), w['index']; start = at
        for k, step in (('Tab', 1), ('Shift+Tab', -1)):
            good = at >= 0
            for _ in range(n + 1): g = key(k); at = (at + step) % n; good = good and g['index'] == at and g['inside'] and not g['body'] and g['order'] == w['order']
            check(f'{tag} {label}: {k} x{n + 1} visits every control in order and wraps', good)
        check(f'{tag} {label}: back on the starting control', p.evaluate(WHERE)['index'] == start)
    def escape(label):
        p.keyboard.press('Escape'); p.locator('.modal').wait_for(state='detached'); w = p.evaluate(WHERE); say(f"  Escape                     -> {w['name']}"); check(f'{tag} {label}: Escape returns to the button that opened it', w['name'] == 'pets')
    def cancel(nth):
        b = p.locator(DEL).nth(nth); b.focus(); where(f'on row {nth + 1}'); left = p.locator(DEL).count() - 1; key('Enter'); p.keyboard.press('Enter')
        p.wait_for_function('([s,n])=>document.querySelectorAll(s).length===n', arg=[DEL, left]); p.wait_for_timeout(150); return where('Enter again, row gone')

    open_family(0); circle('no rows'); add_invite(); open_family(1); add_invite(); open_family(2); circle('two rows')
    keep = p.locator(DEL).nth(1).element_handle(); w = cancel(0)
    check(f'{tag} cancel first of two: focus on the next row, same node, not armed', w['inside'] and keep.evaluate('e=>e.isConnected&&e===document.activeElement&&e.dataset.confirm!=="1"')); circle('one row left')
    w = cancel(0); check(f'{tag} cancel the only row: focus on close', w['name'] == 'close' and w['inside'] and not w['body']); circle('after the last cancel'); escape('after the last cancel')
    open_family(0); add_invite(); open_family(1); held = []
    p.route(base + 'lab/query', lambda r: held.append(r) if '"delete"' in (r.request.post_data or '') and 'pet_invites' in (r.request.post_data or '') else r.continue_())
    p.locator(DEL).focus(); key('Enter'); p.keyboard.press('Enter')
    for _ in range(80):
        if held: break
        p.wait_for_timeout(50)
    check(f'{tag} reply held back', len(held) == 1); moved = key('Shift+Tab'); held[0].continue_(); p.locator(DEL).wait_for(state='detached'); p.wait_for_timeout(150); w = where('reply arrived, row gone')
    check(f'{tag} user moved while waiting: focus is left alone', w['name'] == moved['name'] == 'familyInvite' and w['inside']); circle('after moving'); escape('after moving')
    check(f'{tag} no page errors, no outside requests', not errors and not outside); ctx.close()

app = hashlib.sha256((product / 'app.js').read_bytes()).hexdigest(); crashed = ''
try:
    with sync_playwright() as pw:
        b = getattr(pw, a.engine).launch(); say(f'app.js SHA256 {app}\n{a.engine} {b.version}\nstart {datetime.datetime.now(datetime.timezone.utc).isoformat()}')
        for width in a.width or [390, 320]:
            for case in CASES: 
                try: run(b, width, case)
                except Exception as e: check(f'{width}/{case} finished', False); say('    ' + str(e).splitlines()[0])
        b.close()
finally:
    try: print('stop', file=server.stdin, flush=True); server.wait(timeout=10)
    except Exception: server.kill()
bad = [n for n, ok in checks if not ok]; say(f'\nend {datetime.datetime.now(datetime.timezone.utc).isoformat()}\nresult {len(checks) - len(bad)}/{len(checks)}, exit {int(bool(bad))}')
(out / f'focus-{a.engine}.log').write_text('\n'.join(lines) + '\n'); (out / f'focus-{a.engine}.json').write_text(json.dumps({'app_sha256': app, 'checks': checks}, ensure_ascii=False, indent=1))
print('\n'.join(['FAIL ' + n for n in bad] + [lines[-1].strip()])); sys.exit(bool(bad))
