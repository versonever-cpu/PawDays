"""Custom tracking reached from the app home. Not part of GitHub CI."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import os, shutil, threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return

server = ThreadingHTTPServer(('127.0.0.1', 0), Quiet)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(f'http://127.0.0.1:{port}/index.html')
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('豆豆')
    page.locator('form[data-form=pet] button').click()
    expect(page.locator('[data-action=customTrack]')).to_be_visible()
    page.locator('#account-btn').click()
    expect(page.locator('.modal [data-action=customTrack]')).to_be_visible()
    page.locator('.modal [data-action=close]').click()
    page.locator('[data-action=customTrack]').click()
    expect(page.locator('.modal')).to_contain_text('預設先關著')
    expect(page.locator('.modal')).to_contain_text('選一個')
    gate = page.locator('.modal').inner_text().lower()
    for word in ('decimal', 'check', 'schema'):
        assert word not in gate, word
    page.locator('[data-action=customTrackEnable]').click()
    expect(page.locator('[data-custom-track-root]')).to_contain_text('這台裝置已打開')
    page.locator('[data-custom-track-root] [data-action=settings]').click()
    expect(page.locator('[data-settings-item]')).to_have_count(6)
    page.locator('[data-settings-item=track]').click()
    form = page.locator('form[data-form=field]')
    expect(form).to_contain_text('數量')
    expect(form).to_contain_text('選一個')
    expect(form).to_contain_text('開關')
    expect(form).to_contain_text('短文')
    expect(form).to_contain_text('時間')
    form.locator('[name=name]').fill('喝水量')
    form.locator('[name=unit]').fill('毫升')
    form.locator('button[type=submit]').click()
    expect(page.locator('[data-status]')).to_contain_text('已儲存這個項目')
    page.locator('[data-field-id] [data-action=entry]').click()
    page.locator('form[data-form=value] [name=raw]').fill('120')
    page.locator('form[data-form=value] button[type=submit]').click()
    expect(page.locator('[data-status]')).to_contain_text('120 毫升')
    page.locator('[data-field-id] [data-action=delete]').click()
    expect(page.locator('[data-delete-prompt]')).to_contain_text('不能直接刪除')
    page.locator('[data-action=archive]').click()
    expect(page.locator('[data-archived-id]')).to_contain_text('120 毫升')
    stored = page.evaluate("() => localStorage.getItem('pawdays-custom-track-v1:'+JSON.stringify(['guest','guest']))")
    guest = page.evaluate("() => localStorage.getItem('pawdays-v2-guest')")
    assert stored and '喝水量' in stored and '120' in stored
    assert '喝水量' not in guest
    page.reload()
    page.locator('[data-action=customTrack]').click()
    expect(page.locator('[data-custom-track-root]')).to_contain_text('這台裝置已打開')
    page.locator('[data-custom-track-root] [data-action=settings]').click()
    page.locator('[data-settings-item=track]').click()
    expect(page.locator('[data-archived-id]')).to_contain_text('120 毫升')
    visible = page.locator('[data-custom-track-root]').inner_text().lower()
    for word in ('decimal', 'check', 'schema'):
        assert word not in visible, word
    assert not errors, errors
    browser.close()

server.shutdown()
print('PASS: app home reaches custom tracking, device switch starts off, filled items archive, and reload reads them back')
