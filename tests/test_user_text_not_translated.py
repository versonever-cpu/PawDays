"""What the owner typed is never translated in the English interface, even when it equals an interface word.

Two synthetic guest pets (one called 散步, one carrying HTML), 390 and 320 px, Chinese <-> English, and a
reload that opens straight in English. PAWDAYS_BROWSER=webkit uses Playwright WebKit. Not a real-device check.
"""
from pathlib import Path
import functools
import http.server
import os
import shutil
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = (ROOT / 'tests/user_text_scenario.js').read_text()


class Quiet(http.server.SimpleHTTPRequestHandler):
    def script(self, body):
        self.send_response(200)
        self.send_header('Content-Type', 'text/javascript')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        name = self.path.split('?')[0]
        if name == '/app.js':
            self.script((ROOT / 'app.js').read_bytes() + b'\n;globalThis.__run=s=>eval(s);')
        elif name == '/config.js':
            self.script(b'window.PAWDAYS_CONFIG={};')
        else:
            super().do_GET()

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}/'
failed = []
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    for width in (390, 320):
        page = browser.new_context(viewport={'width': width, 'height': 844}, locale='zh-TW',
                                   timezone_id='Asia/Taipei', service_workers='block').new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.route(lambda url: not url.startswith(base), lambda route: route.abort())
        page.goto(base)
        page.wait_for_function('()=>!!globalThis.__run')
        results = page.evaluate('s=>__run(s)', SCENARIO)
        page.reload()
        try:
            page.wait_for_function('()=>!!globalThis.__run', timeout=8000)
            page.wait_for_timeout(500)
            names = page.locator('#screen .hero h2').all_text_contents()
            results.append(['reload straight into English', '散步' in names, str(names)])
        except Exception as error:  # the app did not finish starting
            results.append(['reload straight into English', False, str(error)[:120]])
        results.append(['no page errors', not errors, str(errors)[:200]])
        for name, passed, got in results:
            if not passed:
                failed.append(f'{width}: {name} -> {got}')
        print(f'{width}: {sum(1 for r in results if r[1])}/{len(results)}')
    browser.close()
server.shutdown()
assert not failed, '\n'.join(failed)
print('PASS user text stays as typed; interface wording is still translated; HTML stays escaped')
