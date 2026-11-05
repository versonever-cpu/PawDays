"""Lab preview only. Not part of GitHub CI. The shipping app does not load this page."""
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
    page.goto(f'http://127.0.0.1:{port}/features/preview.html')
    page.evaluate("localStorage.setItem('pawdays-v2-guest','sentinel')")
    expect(page.locator('[data-action=settings]')).to_have_text('設定')
    expect(page.locator('[data-product-flag=off]')).to_be_visible()
    expect(page.locator('body')).to_contain_text('產品開關是關閉的')
    assert page.evaluate('window.__CUSTOM_TRACK_ENABLED') is False
    text = page.locator('body').inner_text()
    lowered = text.lower()
    for word in ('decimal', 'check', 'rating', 'boolean', 'schema'):
        assert word not in lowered, word

    page.locator('[data-action=settings]').click()
    items = page.locator('[data-settings-item]')
    assert items.count() == 6 and items.count() <= 8
    page.locator('[data-settings-item=pet]').click()
    expect(page.locator('[data-settings-detail]')).to_contain_text('首頁毛孩卡片')
    page.locator('[data-settings-item=track]').click()
    body = page.locator('body').inner_text()
    for phrase in ('用來記數量', '選一個', '用來記有或沒有', '用來留一句文字', '用來記時間'):
        assert phrase in body, phrase

    form = page.locator('form[data-form=field]')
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
    assert page.locator('[data-field-id]').count() == 1
    page.locator('[data-action=archive]').click()
    expect(page.locator('[data-status]')).to_contain_text('已封存')
    expect(page.locator('[data-archived-id]')).to_contain_text('120 毫升')
    assert page.locator('[data-field-id]').count() == 0

    page.locator('[data-action=export]').click()
    exported = page.locator('[data-export]').input_value()
    assert '120 毫升' in exported and '毫升' in exported
    assert 'schema' not in exported.lower() and 'decimal' not in exported.lower() and 'check' not in exported.lower()
    page.locator('[data-export]').fill(exported.replace('120 毫升', '0 毫升'))
    page.locator('[data-action=reread]').click()
    expect(page.locator('[data-status]')).to_contain_text('不一致')
    expect(page.locator('[data-archived-id]')).to_contain_text('120 毫升')
    page.locator('[data-action=export]').click()
    page.locator('[data-action=reread]').click()
    expect(page.locator('[data-status]')).to_contain_text('讀回成功：1 個項目、1 筆紀錄')

    page.locator('[data-action=restore]').click()
    page.locator('[data-field-id] [data-action=visible]').click()
    expect(page.locator('[data-status]')).to_contain_text('已從每天要記的清單隱藏')
    page.get_by_role('button', name='返回', exact=True).click()
    page.get_by_role('button', name='返回', exact=True).click()
    expect(page.locator('body')).to_contain_text('還沒有要顯示的項目')
    page.locator('[data-action=settings]').click()
    page.locator('[data-settings-item=track]').click()
    page.locator('[data-field-id] [data-action=visible]').click()
    page.get_by_role('button', name='返回', exact=True).click()
    page.get_by_role('button', name='返回', exact=True).click()
    expect(page.locator('[data-action=entry]')).to_be_visible()
    assert page.evaluate("localStorage.getItem('pawdays-v2-guest')") == 'sentinel'
    assert not errors, errors
    browser.close()

server.shutdown()
print('PASS: custom-track lab stays off the shipping app, refuses deleting filled fields, and round-trips the export')
