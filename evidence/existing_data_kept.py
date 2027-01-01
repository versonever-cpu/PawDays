"""A refused backup file must leave nothing behind, not even an empty tracker database, also in a browser that cannot list its
databases. A good file still restores. 390 and 320 px. Fake data. PAWDAYS_BROWSER=chromium|webkit."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(os.environ.get('PAWDAYS') or Path(__file__).resolve().parents[1])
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


    # B2: everything a visitor already has stays exactly the same: every record of every database (photo bytes too), localStorage, the state on screen
    SNAP = """async()=>{const enc=async v=>v instanceof Blob?{blob:v.type,bytes:Array.from(new Uint8Array(await v.arrayBuffer()))}:v instanceof ArrayBuffer||ArrayBuffer.isView(v)?{bytes:Array.from(new Uint8Array(v.buffer||v))}:Array.isArray(v)?Promise.all(v.map(enc)):v&&typeof v==='object'?Object.fromEntries(await Promise.all(Object.entries(v).map(async([k,x])=>[k,await enc(x)]))):v;
      const dbs={};for(const {name} of await indexedDB.databases()){const db=await new Promise((r,j)=>{const q=indexedDB.open(name);q.onsuccess=()=>r(q.result);q.onerror=j});dbs[name]={};
       for(const st of db.objectStoreNames){const s=db.transaction(st).objectStore(st),get=q=>new Promise((r,j)=>{q.onsuccess=()=>r(q.result);q.onerror=j});const[k,v]=await Promise.all([get(s.getAllKeys()),get(s.getAll())]);dbs[name][st]=[k,await enc(v)]}db.close()}
      return JSON.stringify({dbs,local:Object.entries({...localStorage}).sort(),state:meta.state})}"""
    def tracker():
        """a tracker with one record, saved by the app's own functions"""
        p.evaluate("""async()=>{const CT=PawDaysCustomTrackers,now=new Date().toISOString(),pet=meta.state.pets[0]?.id||'pet-kept';let s=CT.empty();
          s=CT.apply(s,pet,{op_id:'op-1',kind:'define',id:'t-1',base:0,values:{name:'假追蹤',kind:'number',unit:'次',min:null,max:null}},now).snapshot;const d=CT.pet(s,pet).definitions[0];
          s=CT.apply(s,pet,{op_id:'op-2',kind:'record',id:'e-1',base:d.revision,values:{tracker_id:'t-1',definition_version:d.versions.at(-1).version,event:{occurred_on:'2026-10-01',occurred_at:'2026-10-01T04:00:00.000Z',utc_offset_minutes:480,value:3,note:'假紀錄'}}},now).snapshot;
          await customDataTx('readwrite',(st,done)=>{st.put(JSON.stringify(s),CUSTOM_GUEST_KEY);done(1)})}""")
    def tell(): p.wait_for_function("(document.getElementById('toast')?.textContent||'').trim().length>3"); t = p.evaluate("document.getElementById('toast').textContent.trim()"); p.wait_for_timeout(300); p.evaluate("document.getElementById('toast').textContent=''"); return t
    for width in (390, 320):
        # tracker data but no pet: the form opens, so a wrong file can really be chosen
        fresh('list', width); tracker(); p.reload(wait_until='domcontentloaded'); p.wait_for_selector('[data-action=addPet]'); p.wait_for_timeout(300)
        before = p.evaluate(SNAP); assert '假紀錄' in before
        for name, data in {**JUNK, 'good.zip': good}.items():
            attempt(name, data); said = tell()
            if name == 'good.zip' and p.locator('[data-restore-review]').count(): p.locator('form[data-form=restoreGuest] button[type=submit]').click(); said = tell()
            assert p.evaluate(SNAP) == before, (width, name, 'changed'); print('ok', width, '| tracker data, no pet |', name, '| refused, everything the same |', said[:60]); p.evaluate('close()')
        # a pet with a journal entry, a photo and a tracker: the app offers no file to choose, and checking a file changes nothing
        fresh('list', width); p.evaluate("handleAction('addPet')"); p.locator('form[data-form=pet] [name=name]').fill('假原有'); p.locator('form[data-form=pet] button[type=submit]').click(); p.wait_for_function('meta.state.pets.length===1')
        png = bytes(p.evaluate("async()=>{const c=document.createElement('canvas');c.width=c.height=8;return Array.from(new Uint8Array(await (await new Promise(r=>c.toBlob(r,'image/png'))).arrayBuffer()))}"))
        p.evaluate("()=>{close();handleAction('addDiary')}"); f = p.locator('form[data-form=diary]'); f.locator('[name=note]').fill('原有內容'); f.locator('[name=photo]').set_input_files({'name': 'a.png', 'mimeType': 'image/png', 'buffer': png})
        f.locator('button:not([type=button])').last.click(); p.wait_for_function('meta.state.diary_entries.length===1&&meta.state.media_assets.length===1'); p.wait_for_timeout(600); tracker()
        p.reload(wait_until='domcontentloaded'); p.wait_for_function('meta.state.pets.length===1'); p.wait_for_timeout(300); before = p.evaluate(SNAP); assert all(x in before for x in ('假原有', '原有內容', '假紀錄', '"bytes":['))
        p.evaluate("handleAction('restoreGuest')"); assert p.get_by_text('目前已有本機資料').count() and not p.locator('.modal input[type=file]').count(); assert p.evaluate(SNAP) == before
        print('ok', width, '| pet, journal, photo, tracker | restore offers no file field, everything the same'); p.evaluate('close()')
        for name, data in JUNK.items():
            p.evaluate("handleAction('verifyBackup')"); f = p.locator('form[data-form=verifyBackup]'); f.locator('input[type=file]').set_input_files({'name': name, 'mimeType': 'application/zip', 'buffer': data}); f.evaluate('f=>f.requestSubmit()'); said = tell()
            assert p.evaluate(SNAP) == before, (width, name, 'changed'); print('ok', width, '| pet, journal, photo, tracker | check', name, '| refused, everything the same |', said[:60]); p.evaluate('close()')
    # the comparison itself notices a single changed note and a single changed photo byte
    p.evaluate("()=>{meta.state.diary_entries[0].note='x'}"); assert p.evaluate(SNAP) != before; p.evaluate("()=>{meta.state.diary_entries[0].note='原有內容'}"); assert p.evaluate(SNAP) == before
    p.evaluate("async()=>{const c=document.createElement('canvas');c.width=c.height=9;await idbPut(meta.state.media_assets[0].id,await new Promise(r=>c.toBlob(r,'image/png')))}"); assert p.evaluate(SNAP) != before
    assert not errors, errors
print('PASS existing data is exactly the same after every refused file')
