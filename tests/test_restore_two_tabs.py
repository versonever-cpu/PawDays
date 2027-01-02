"""#266 rule B, cell 4: another real tab saves data while a restore is reading the file; the restore must stop.
Two pages of one browser profile share localStorage and IndexedDB. Fake data, local server only.
usage: PAWDAYS=<product folder> python3 test_restore_two_tabs.py [--without-guard]
--without-guard serves a copy whose after-reading check is removed: the test must then fail (exit 1)."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(os.environ.get('PAWDAYS') or Path(__file__).resolve().parents[1]).resolve()
sys.path.insert(0, str(ROOT / 'tests'))
from fixtures.document_browser_cases import document_test_page

GUARD = "if(meta.mode!=='guest'||meta.user||!form.isConnected||form.elements.archive.files[0]!==file||!backupStorageMatches(initial)||await customStoredRaw()!==customInitial)throw Error('選取的備份、帳號或本機資料已改變，請重新確認');"
STOPPED = '已改變'
# everything a tab can see on disk: localStorage and every row of every database
DISK = """async()=>{const out={local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),db:{}};
 for(const {name} of (await indexedDB.databases()).sort((a,b)=>a.name<b.name?-1:1)){const db=await new Promise((y,n)=>{const r=indexedDB.open(name);r.onsuccess=()=>y(r.result);r.onerror=()=>n(r.error)});out.db[name]={};
  for(const s of [...db.objectStoreNames].sort()){const all=m=>new Promise((y,n)=>{const r=db.transaction(s).objectStore(s)[m]();r.onsuccess=()=>y(r.result);r.onerror=()=>n(r.error)});out.db[name][s]=[await all('getAllKeys'),await all('getAll')]}db.close()}
 return JSON.stringify(out)}"""
ADD_PET = """async()=>{meta.state.pets=[{id:'tab2-pet',name:'第二頁的貓',species:'cat',joined_on:'2026-01-01'}];meta.currentPet='tab2-pet';saveGuest();render()}"""
ADD_TRACKER = """async()=>{await commitCustomTracker(customContext(),{kind:'define',id:'tab2-tracker',base:0,values:{name:'第二頁的追蹤',kind:'text',unit:'',min:null,max:null}})}"""
# hold the real reader: the first snapshot is already taken, the file is not read yet
HOLD = """()=>{const real=readGuestBackupFile;window.__reads=0;window.__held=new Promise(r=>window.__release=r);readGuestBackupFile=async f=>{window.__reads++;if(window.__reads===1)await window.__held;return real(f)}}"""

bad = []
def check(name, ok):
    print(('PASS ' if ok else 'FAIL ') + name, flush=True)
    if not ok: bad.append(name)

def make_backup(page):
    page.evaluate("()=>{meta.state.pets=[{id:'zip-pet',name:'備份裡的狗',species:'dog',joined_on:'2026-01-01'}];meta.currentPet='zip-pet';saveGuest();render()}")
    page.evaluate("async()=>{await commitCustomTracker(customContext(),{kind:'define',id:'zip-tracker',base:0,values:{name:'備份裡的追蹤',kind:'text',unit:'',min:null,max:null}});await exportPhotosAndRecords()}")
    with page.expect_download() as d: page.locator('.backup-save-link').click()
    return Path(d.value.path()).read_bytes()

def start_restore(page, data):
    page.evaluate(HOLD); page.evaluate("handleAction('restoreGuest')"); f = page.locator('form[data-form=restoreGuest]'); f.wait_for()
    f.locator('[name=archive]').set_input_files({'name': 'backup.zip', 'mimeType': 'application/zip', 'buffer': data}); f.locator('[name=accept]').check(); f.locator('button[type=submit]').click()
    page.wait_for_function('window.__reads===1'); return f

with sync_playwright() as pw:
    with document_test_page(pw, ROOT) as (p, _): backup = make_backup(p)
    for case in ('nothing saved', 'a pet', 'a pet and a tracker'):
        with document_test_page(pw, ROOT) as (first, site):
            errors = []; first.on('pageerror', lambda e: errors.append(str(e)))
            if '--without-guard' in sys.argv:
                app = (site / 'app.js').read_text(); assert app.count(GUARD) == 1, 'the guard text changed'; (site / 'app.js').write_text(app.replace(GUARD, '')); first.reload(); first.wait_for_selector('[data-action=addPet]')
            second = first.context.new_page(); second.on('pageerror', lambda e: errors.append(str(e))); second.goto(first.url); second.wait_for_selector('[data-action=addPet]')
            form = start_restore(first, backup)
            if case != 'nothing saved': second.evaluate(ADD_PET)
            if case.endswith('tracker'): second.evaluate(ADD_TRACKER)
            saved = second.evaluate(DISK); first.evaluate('()=>window.__release()')
            first.wait_for_function("s=>document.querySelector('[data-restore-review]')||[...document.querySelectorAll('#toast,[data-form-error]')].some(e=>e.textContent.includes(s))||meta.state.pets.length", arg=STOPPED); first.wait_for_timeout(400)
            review = first.locator('[data-restore-review]').count(); said = first.evaluate("s=>[...document.querySelectorAll('#toast,[data-form-error]')].some(e=>e.textContent.includes(s))", STOPPED)
            if case == 'nothing saved':
                check('control, other tab saved nothing: the review opens', review > 0 and not said); form.locator('button[type=submit]').click(); form.wait_for(state='detached')
                check('control: the restore then finishes', first.evaluate("()=>meta.state.pets.map(p=>p.id).join()") == 'zip-pet')
            else:
                check(f'other tab saved {case}: the restore says the data changed', said); check(f'other tab saved {case}: no review opens', review == 0)
                check(f'other tab saved {case}: the restore wrote nothing', second.evaluate(DISK) == saved)
                for name, tab in (('restoring tab', first), ('other tab', second)):
                    tab.reload(); tab.wait_for_function('()=>meta.state.pets.length'); seen = tab.evaluate("async()=>{await refreshCustomTrackers();return [meta.state.pets.map(p=>p.name),readCustomTrackers().pets.flatMap(p=>p.definitions.map(d=>d.id))]}")
                    check(f'other tab saved {case}: after reload the {name} shows only that data', seen == [['第二頁的貓'], ['tab2-tracker'] if case.endswith('tracker') else []])
            check(f'{case}: no page errors', not errors)
print(f'{"FAIL" if bad else "PASS"} real two-tab restore, {len(bad)} failed'); sys.exit(bool(bad))
