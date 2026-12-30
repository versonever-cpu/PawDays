"""A refused backup file must leave nothing behind, not even an empty tracker database. A good file still restores. Fake data."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from fixtures.document_browser_cases import document_test_page

import io, json, zipfile
JUNK = {'empty.zip': b'', 'text.zip': b'this is not a zip archive at all, only text', 'photo.png': b'\x89PNG\r\n\x1a\n' + b'0' * 40}
z = io.BytesIO()
with zipfile.ZipFile(z, 'w') as f: f.writestr('hello.txt', 'not PawDays')
JUNK['other.zip'] = z.getvalue()
DBS = "async()=>(await indexedDB.databases()).map(d=>d.name).sort()"
STATE = "()=>JSON.stringify([meta.state,{...localStorage}])"

with sync_playwright() as pw, document_test_page(pw, ROOT) as (p, _):
    errors = []; p.on('pageerror', lambda e: errors.append(str(e)))

    def attempt(name, data):
        p.evaluate("handleAction('restoreGuest')") if p.evaluate("!document.querySelector('form[data-form=restoreGuest]')") else None
        f = p.locator('form[data-form=restoreGuest]'); f.locator('[name=archive]').set_input_files({'name': name, 'mimeType': 'application/zip', 'buffer': data})
        f.locator('[name=accept]').check(); f.evaluate('f=>f.requestSubmit()'); return f
    before = p.evaluate(DBS), p.evaluate(STATE)
    for name, data in JUNK.items():
        attempt(name, data); p.wait_for_function("/請選擇|格式|ZIP|備份/.test(document.getElementById('toast')?.textContent||'')"); p.wait_for_timeout(250)
        assert (p.evaluate(DBS), p.evaluate(STATE)) == before, (name, p.evaluate(DBS)); assert p.locator('form[data-restore-review],[data-restore-review]').count() == 0
        p.evaluate("document.getElementById('toast').textContent='';close()")
    print('refused:', ', '.join(JUNK), '| databases:', before[0])
    # tracker data saved by another tab while the file is being checked still stops the restore
    assert p.evaluate("""async()=>{const none=await customStoredPeek();await customStoredState();const some=await customStoredPeek();return none.raw===null&&none.epoch===0&&some.raw===null&&some.epoch===0}""")
    p.evaluate("""()=>{const real=readGuestBackupFile;window.__calls=0;readGuestBackupFile=async f=>{const r={preferences:{},pets:[]};window.__calls++;await customDataTx('readwrite',(s,done)=>{s.put('{"changed":1}',CUSTOM_GUEST_KEY);done(1)});readGuestBackupFile=real;return r}}""")
    attempt('any.zip', b'x' * 30); p.wait_for_function("document.getElementById('toast')?.textContent.includes('已改變')"); assert p.evaluate('window.__calls') == 1
    assert not errors, errors
print('PASS a refused backup file creates no database and changes nothing')
