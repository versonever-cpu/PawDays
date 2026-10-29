"""Module 13 local family draft: members, invite, accept, remove, and dose recorder.

Serves the repo files with an empty config. Does not call Supabase.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import os, shutil, tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with tempfile.TemporaryDirectory() as tmp:
    site = Path(tmp)
    for name in ('index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'manifest.webmanifest'):
        shutil.copy(ROOT / name, site / name)
    (site / 'features').mkdir()
    shutil.copy(ROOT / 'features' / 'family.js', site / 'features' / 'family.js')
    (site / 'icons').mkdir()
    for name in ('icon-192.png', 'icon-512.png', 'apple-touch-icon.png'):
        shutil.copy(ROOT / 'icons' / name, site / 'icons' / name)
    (site / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(site)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
                executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),
                args=['--no-sandbox'])
            page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', is_mobile=True, has_touch=True)
            page.clock.set_fixed_time('2026-10-29T10:05:00+08:00')
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click()
            page.locator('[name=name]').fill('豆豆')
            page.locator('form[data-form=pet] button').click()
            page.locator('form[data-form=pet]').wait_for(state='detached')
            page.locator('#account-btn').click()
            page.locator('[data-action=family]').click()
            sheet = page.locator('[data-family-root]')
            assert '尚未套用正式資料庫' in sheet.inner_text()
            assert '本機飼主' in sheet.inner_text()
            grant = page.locator('[data-action=familyGrant]')
            assert '尚未授權' in grant.inner_text() and grant.get_attribute('aria-pressed') == 'false'
            page.locator('[data-action=familyInvite][data-id=viewer]').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('請先授權')")
            grant.click()
            assert page.locator('[data-action=familyGrant]').get_attribute('aria-pressed') == 'true'
            page.locator('[data-action=familyInvite][data-id=caregiver]').click()
            code = page.locator('[data-family-root] input[readonly]').input_value()
            assert len(code) == 24
            page.locator('#family-code').fill(code)
            page.locator('#family-name').fill('媽媽')
            page.locator('[data-action=familyAccept]').click()
            assert '請確認再加入' in page.locator('[data-family-root]').inner_text()
            assert '豆豆' in page.locator('[data-family-root]').inner_text() and '照顧者' in page.locator('[data-family-root]').inner_text()
            page.locator('[data-action=familyAcceptConfirm]').click()
            assert page.locator('[data-family-root]').get_by_text('媽媽', exact=True).count() == 1
            page.locator('[data-family-root]').get_by_text('媽媽', exact=True).scroll_into_view_if_needed()
            page.screenshot(path='/tmp/pawdays-family-members.png')
            page.locator('[data-action=familyRemove]').click()
            assert '再按一次' in page.locator('[data-action=familyRemove]').inner_text()
            page.locator('[data-action=familyRemove]').click()
            assert page.locator('[data-family-root]').get_by_text('媽媽', exact=True).count() == 0
            page.locator('[data-action=familyInvite][data-id=viewer]').click()
            revoked = page.locator('[data-family-root] input[readonly]').last.input_value()
            page.locator('[data-action=familyRevoke]').first.click()
            page.wait_for_function("() => [...document.querySelectorAll('[data-family-root] small')].some(n => n.textContent.includes('已撤銷'))")
            page.locator('#family-code').fill(revoked)
            page.locator('#family-name').fill('叔叔')
            page.locator('[data-action=familyAccept]').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('已撤銷')")
            page.locator('[data-action=close]').click()
            page.locator('.tabbar [data-tab=health]').click()
            page.locator('[data-action=addMedication]').click()
            page.locator('form[data-form=medication] [name=name]').fill('心臟藥')
            page.locator('form[data-form=medication] [name=reminder_time]').fill('08:00')
            page.locator('form[data-form=medication] button[value=save]').click()
            page.locator('form[data-form=medication]').wait_for(state='detached')
            page.locator('[data-action=dose][data-slot="08:00"]').click()
            page.locator('[data-collapse-key^="med:"] summary').click()
            button = page.locator('[data-action=dose][data-slot="08:00"]')
            assert button.inner_text().strip() == '08:00 已吃藥 ✅'
            assert '記錄者：本機記錄' in page.locator('.dose-actor').inner_text()
            assert '不會再新增一筆' in page.locator('.dose-actor').inner_text()
            page.screenshot(path='/tmp/pawdays-family-dose.png')
            stored = page.evaluate("JSON.parse(localStorage.getItem('pawdays-v2-guest')).state.medication_logs")
            assert len(stored) == 1 and stored[0]['status'] == 'taken' and stored[0]['recorded_label'] == '本機記錄' and stored[0]['actual_at'] and stored[0]['dose_time'] == '08:00', stored
            assert "meta.mode==='guest'&&window.PawDaysFamily?.guestFields?.()" in (ROOT / 'app.js').read_text()
            page.locator('.tabbar [data-tab=home]').click()
            if page.locator('[data-completed]').get_attribute('open') is None:
                page.locator('[data-completed] summary').click()
            assert '記錄者：本機記錄' in page.locator('.today-overview .dose-actor').inner_text()
            page.locator('.today-overview [data-action=dose][data-slot="08:00"]').click()
            page.wait_for_function("JSON.parse(localStorage.getItem('pawdays-v2-guest')).state.medication_logs.length===0")
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
print('PASS: local family draft invite, accept, remove, and dose recorder')
