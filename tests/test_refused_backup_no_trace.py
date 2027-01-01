"""A refused backup file must leave nothing behind, not even an empty tracker database, also in a browser that cannot list its
databases. A good file still restores. 390 and 320 px. Fake data. PAWDAYS_BROWSER=chromium|webkit."""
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
DB = 'pawdays-custom-tracker-data-v1'
DBS = "async()=>(await __list()).map(d=>d.name).sort()"
STATE = "()=>JSON.stringify([meta.state,{...localStorage}])"
# the browser lists its databases / has no such list / refuses to give it
LISTS = {'list': '', 'no list': "Object.defineProperty(indexedDB,'databases',{value:undefined,configurable:true});",
         'list refused': "Object.defineProperty(indexedDB,'databases',{value:()=>Promise.reject(Error('no')),configurable:true});"}

with sync_playwright() as pw, document_test_page(pw, ROOT) as (p, _):
    errors = []; p.on('pageerror', lambda e: errors.append(str(e)))

    def fresh(how, width):
        """a new visitor: nothing stored, no tracker database"""
        p.set_viewport_size({'width': width, 'height': 844})
        p.evaluate("async n=>{localStorage.clear();for(const d of await (window.__list||indexedDB.databases.bind(indexedDB))())await new Promise(r=>{const q=indexedDB.deleteDatabase(d.name);q.onsuccess=q.onerror=q.onblocked=r})}", DB)
        p.reload(wait_until='domcontentloaded'); p.wait_for_selector('[data-action=addPet]'); p.wait_for_timeout(300)
        p.evaluate("()=>{const real=indexedDB.databases.bind(indexedDB);window.__list=real;" + LISTS[how] + "}")
        assert DB not in p.evaluate(DBS), 'the tracker database must not be there before the file is checked'

    def attempt(name, data):
        p.evaluate("handleAction('restoreGuest')") if p.evaluate("!document.querySelector('form[data-form=restoreGuest]')") else None
        f = p.locator('form[data-form=restoreGuest]'); f.locator('[name=archive]').set_input_files({'name': name, 'mimeType': 'application/zip', 'buffer': data})
        f.locator('[name=accept]').check(); f.evaluate('f=>f.requestSubmit()'); return f

    # a real backup, made by the app itself
    fresh('list', 390)
    p.evaluate("handleAction('addPet')"); p.locator('form[data-form=pet] [name=name]').fill('假好檔'); p.locator('form[data-form=pet] button[type=submit]').click(); p.wait_for_function('meta.state.pets.length===1')
    p.evaluate("()=>{close();handleAction('exportFull')}"); p.locator('.backup-save-link').wait_for()
    with p.expect_download() as d: p.locator('.backup-save-link').click()
    good = Path(d.value.path()).read_bytes()

    for width in (390, 320):
        for how in LISTS:
            fresh(how, width); before = p.evaluate(DBS), p.evaluate(STATE)
            for name, data in JUNK.items():
                attempt(name, data); p.wait_for_function("/請選擇|格式|ZIP|備份/.test(document.getElementById('toast')?.textContent||'')"); p.wait_for_timeout(250)
                assert (p.evaluate(DBS), p.evaluate(STATE)) == before, (width, how, name, p.evaluate(DBS)); assert p.locator('form[data-restore-review],[data-restore-review]').count() == 0
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1"), (width, how, name, 'fits')
                p.evaluate("document.getElementById('toast').textContent='';close()")
            # then the right file, in the same visit
            attempt('good.zip', good); p.wait_for_function("meta.state.pets.length===1||document.querySelector('[data-restore-review]')||document.querySelector('form[data-form=restoreGuest] button[type=submit]')")
            p.wait_for_timeout(600)
            if p.evaluate('meta.state.pets.length') == 0: p.locator('form[data-form=restoreGuest] button[type=submit]').click()
            p.wait_for_function("meta.state.pets.length===1"); assert p.evaluate('meta.state.pets[0].name') == '假好檔', (width, how)
            print('ok', width, how, '| refused:', ', '.join(JUNK), '| databases:', before[0], '| good file restored')
    # tracker data saved by another tab while the file is being checked still stops the restore
    for how in LISTS:
        fresh(how, 390)
        assert p.evaluate("""async()=>{const none=await customStoredPeek();await customDataTx('readwrite',(s,done)=>{s.put('{"kept":1}',CUSTOM_GUEST_KEY);done(1)});const some=await customStoredPeek();return none.raw===null&&none.epoch===0&&some.raw==='{"kept":1}'}"""), (how, 'existing data is read')
        p.evaluate("async n=>{await new Promise(r=>{const q=indexedDB.deleteDatabase(n);q.onsuccess=q.onerror=r})}", DB)
        p.evaluate("""()=>{const real=readGuestBackupFile;window.__calls=0;readGuestBackupFile=async f=>{const r={preferences:{},pets:[]};window.__calls++;await customDataTx('readwrite',(s,done)=>{s.put('{"changed":1}',CUSTOM_GUEST_KEY);done(1)});readGuestBackupFile=real;return r}}""")
        attempt('any.zip', b'x' * 30); p.wait_for_function("document.getElementById('toast')?.textContent.includes('已改變')"); assert p.evaluate('window.__calls') == 1
    # the same with a real second tab and a real backup file: it is stopped, and what the other tab saved stays
    for how in LISTS:
        fresh(how, 390); before = p.evaluate(STATE); q = p.context.new_page(); q.on('pageerror', lambda e: errors.append(str(e)))
        q.goto(p.url, wait_until='domcontentloaded'); q.wait_for_selector('[data-action=addPet]')
        p.evaluate("()=>{const real=readGuestBackupFile;window.__read=0;readGuestBackupFile=async f=>{const r=await real(f);window.__read=1;await new Promise(done=>window.__go=done);readGuestBackupFile=real;return r}}")
        attempt('good.zip', good); p.wait_for_function('window.__read===1')
        q.evaluate("""async()=>customDataTx('readwrite',(s,done)=>{s.put('{"other":"tab"}',CUSTOM_GUEST_KEY);done(1)})""")
        p.evaluate('window.__go()'); p.wait_for_function("document.getElementById('toast')?.textContent.includes('已改變')"); p.wait_for_timeout(250)
        assert p.evaluate(STATE) == before and p.locator('[data-restore-review]').count() == 0, (how, 'nothing restored, no review')
        assert q.evaluate('async()=>(await customStoredState()).raw') == '{"other":"tab"}', (how, "the other tab's data stays")
        q.close(); print('ok', how, '| a second tab saved during the check: stopped, its data kept')
    assert not errors, errors
print('PASS a refused backup file creates no database and changes nothing; a good file restores')
