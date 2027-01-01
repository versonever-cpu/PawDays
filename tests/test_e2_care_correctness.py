"""E2 care correctness (fake data only, real local origin, real reloads): a new routine starts with no item chosen; the two
microchip fields share one rule without blocking profiles saved under the older rule; the last chosen pet survives a reload in
guest mode and (with an in-page fake client, not a real account) per cloud account. 390 and 320 px; every check prints PASS/FAIL.
PAWDAYS_BROWSER=webkit runs WebKit. PAWDAYS_SHOT_DIR saves screenshots; PAWDAYS_APP_JS points at another app.js."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
KIND = os.environ.get('PAWDAYS_BROWSER', 'chromium')
SHOTS = os.environ.get('PAWDAYS_SHOT_DIR')
APP = Path(os.environ.get('PAWDAYS_APP_JS') or ROOT / 'app.js')
fails = []
ROUTINE = "document.querySelector('form[data-form=routine]')"
CHIP = '[data-action=routinePreset][data-id=%s]'
SEED = """()=>{localStorage.clear();
 const pet=(id,name,extra)=>({id,name,species:'dog',joined_on:'2025-01-01',birthday:null,fund_target_minor:1000000,...extra});
 localStorage.setItem(STORE_KEY,JSON.stringify({state:{...fresh(),pets:[pet('p1','假狗一',{}),pet('p2','假狗二',{microchip_no:'AB12',profile_details:{emergency:{chip:'TW-AB12',clinic:'假醫院'}}})]},currentPet:'p1'}))}"""
# A fake cloud: each account has its own pets; nothing leaves the page.
CLOUD = """async a=>{
 const [user,pets]=a;
 const rows={pets:pets.map(id=>({id,name:id,species:'dog',joined_on:'2025-01-01',owner_id:user}))};
 getClient=async()=>({from:t=>{const q={then:(ok,no)=>Promise.resolve({data:rows[t]||[],error:null}).then(ok,no)};
  for(const k of ['select','order','eq','is','limit','range'])q[k]=()=>q;return q}});
 enterCloudUser({id:user,email:user+'@example.invalid'});await loadCloud();return currentPet()?.id}"""

# The same kind of fake cloud, but it keeps what the app writes across page loads, so a real "add pet" can be followed end to end.
KEPT_CLOUD = """async _=>{
 const load=()=>JSON.parse(localStorage.getItem('test-fake-cloud')||'null')||{pets:[{id:'A',name:'假狗A',species:'dog',joined_on:'2025-01-01',owner_id:'alice',fund_target_minor:1000000}]};
 getClient=async()=>({from:t=>{let added=null;const q={then:(ok,no)=>Promise.resolve({data:added||load()[t]||[],error:null}).then(ok,no)};
  for(const k of ['select','order','eq','is','limit','range'])q[k]=()=>q;
  q.single=()=>q;q.insert=v=>{const db=load();added={id:'new-'+t,created_at:new Date().toISOString(),...v};(db[t]||(db[t]=[])).push(added);localStorage.setItem('test-fake-cloud',JSON.stringify(db));return q};return q}});
 enterCloudUser({id:'alice',email:'alice@example.invalid'});await loadCloud();return currentPet()?.name}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def same(got, want):
    assert got == want, f'got {got!r}, want {want!r}'


def run(page, base, width, errors):
    ev = page.evaluate

    def check(name, fn):
        try:
            errors.clear()
            page.goto(base)
            ev(SEED)
            page.reload()
            fn()
            page.wait_for_timeout(50)
            same(ev('document.documentElement.scrollWidth<=innerWidth'), True)
            assert not errors, errors
            print(f'PASS {KIND} {width} {name}', flush=True)
        except Exception as error:
            fails.append(name)
            print(f'FAIL {KIND} {width} {name}: {str(error).splitlines()[0][:220]}', flush=True)

    def shot(name):
        if SHOTS:
            page.screenshot(path=f'{SHOTS}/{name}-{KIND}-{width}.png')

    def value(name):
        return ev(f'{ROUTINE}.elements.{name}.value')

    def save_routine():
        page.locator('form[data-form=routine] button[type=submit]').first.click()
        page.wait_for_timeout(250)

    def add_routine():
        ev("close();handleAction('addRoutine')")
        page.wait_for_timeout(100)

    # ---- 1 routine
    def nothing_chosen():
        add_routine()
        shot('routine-new')
        same([value('kind'), value('title')], ['', ''])
        same(ev("document.querySelectorAll('.routine-presets .on').length"), 0)
        save_routine()
        same(ev('meta.state.care_routines.length'), 0)
        page.locator('form[data-form=routine] [name=title]').fill('點耳藥')
        save_routine()
        shot('routine-blocked')
        same(ev('meta.state.care_routines.length'), 0)
        assert '請先選擇照護項目' in page.locator('.modal').inner_text()

    def own_name_kept():
        add_routine()
        page.locator('form[data-form=routine] [name=title]').fill('點耳藥')
        page.locator('form[data-form=routine] [name=repeat_every]').fill('2')
        page.locator('form[data-form=routine] [name=repeat_unit]').select_option('week')
        page.locator(CHIP % 'custom').click()
        save_routine()
        same(ev('meta.state.care_routines.map(r=>[r.kind,r.title,r.repeat_every,r.repeat_unit])'), [['custom', '點耳藥', 2, 'week']])

    def presets_fill():
        add_routine()
        page.locator(CHIP % 'deworm').click()
        same([value(k) for k in ('kind', 'title', 'repeat_every', 'repeat_unit')], ['deworm', '體內驅蟲', '3', 'month'])
        page.locator(CHIP % 'bath').click()
        same([value(k) for k in ('kind', 'title', 'repeat_every', 'repeat_unit')], ['bath', '洗澡', '2', 'week'])
        save_routine()
        same(ev('meta.state.care_routines.map(r=>r.kind)'), ['bath'])
        ev("handleAction('editRoutine',meta.state.care_routines[0].id)")
        same([value('kind'), value('title')], ['bath', '洗澡'])

    def last_settings_match():
        add_routine()
        page.locator(CHIP % 'bath').click()
        save_routine()
        add_routine()
        same(ev("document.querySelectorAll('[data-pd-last=routine]').length"), 0)
        page.locator(CHIP % 'bath').click()
        page.wait_for_function("document.querySelector('[data-pd-last=routine]')?.textContent.includes('洗澡')")
        page.locator(CHIP % 'nail').click()
        page.wait_for_timeout(150)
        same(ev("document.querySelectorAll('[data-pd-last=routine]').length"), 0)

    # ---- 2 microchip
    def edit(pet):
        ev(f"close();changePet('{pet}');handleAction('petProfile','{pet}')")
        page.wait_for_timeout(150)
        ev("document.querySelectorAll('.modal details').forEach(d=>d.open=true)")

    def submit_pet():
        return ev("handleSubmit(document.querySelector('form[data-form=petEdit]')).then(()=>'ok',e=>e.message)")

    def one_rule():
        for name, read in (('microchip_no', "p.microchip_no"), ('em_chip', 'p.profile_details?.emergency?.chip')):
            for bad in ('ABC1234567890', '123456789', '1234567890123456', '---'):
                edit('p1')
                page.locator(f'form[data-form=petEdit] [name={name}]').fill(bad)
                message = submit_pet()
                assert '晶片號碼應為 10 到 15 位數字' in message, f'{name} accepted {bad}: {message}'
            edit('p1')
            page.locator(f'form[data-form=petEdit] [name={name}]').fill('900 123-456-789-012')
            same(submit_pet(), 'ok')
            same(ev(f"()=>{{const p=meta.state.pets[0];return {read}}}"), '900123456789012')
        edit('p1')
        page.locator('form[data-form=petEdit] [name=em_chip]').fill('')
        same(submit_pet(), 'ok')
        same(ev('meta.state.pets[0].profile_details.emergency'), None)

    def old_values_pass():
        edit('p2')
        page.locator('form[data-form=petEdit] [name=em_chip]').evaluate("e=>e.scrollIntoView({block:'center'})")
        shot('chip-old')
        page.locator('form[data-form=petEdit] [name=name]').fill('假狗改名')
        page.locator('form[data-form=petEdit] button[type=submit]').click()
        page.wait_for_timeout(300)
        same(ev("()=>{const p=meta.state.pets[1];return [p.name,p.microchip_no,p.profile_details.emergency]}"),
             ['假狗改名', 'AB12', {'chip': 'TW-AB12', 'clinic': '假醫院'}])
        edit('p2')
        page.locator('form[data-form=petEdit] [name=em_chip]').fill('TW-AB13')
        assert '晶片號碼應為' in submit_pet()

    def old_backup_reads():
        same(ev("validateEmergency({chip:'TW-AB12'})"), {'chip': 'TW-AB12'})

    # ---- 4 pet after a reload
    current = 'currentPet()?.id'

    def guest_choice():
        ev("changePet('p2')")
        page.reload()
        same(ev(current), 'p2')
        shot('guest-reload')
        ev("changePet('p1')")
        page.reload()
        same(ev(current), 'p1')

    def guest_new_pet():
        ev("()=>{const d=JSON.parse(localStorage.getItem(STORE_KEY));d.state.pets.pop();localStorage.setItem(STORE_KEY,JSON.stringify(d))}")
        page.reload()
        ev("handleAction('addPet')")
        page.locator('form[data-form=pet] [name=name]').fill('新來的')
        page.locator('form[data-form=pet] button[type=submit]').click()
        page.wait_for_function("meta.state.pets.length===2&&currentPet().name==='新來的'")
        page.reload()
        same(ev('currentPet().name'), '新來的')

    def guest_fallback():
        for change in ("d.currentPet='gone'", "d.currentPet='p2';d.state.pets[1].archived_at='2026-12-01T00:00:00Z'"):
            ev("()=>{const d=JSON.parse(localStorage.getItem(STORE_KEY));" + change + ";localStorage.setItem(STORE_KEY,JSON.stringify(d))}")
            page.reload()
            same([ev(current), ev('meta.currentPet'), ev('meta.guestError')], ['p1', 'p1', ''])

    def guest_timer():
        ev("changePet('p2');meta.tab='walk';render();handleAction('walkToggle')")
        page.wait_for_timeout(1200)
        same(ev('walkSessionOpen()'), True)
        ev("changePet('p1')")
        same(ev(current), 'p2')
        page.reload()
        same(ev("[currentPet().id,readWalkDraft()?.scope[2]]"), ['p2', 'p2'])

    def cloud_choice():
        ev("changePet('p2')")
        same(ev(CLOUD, ['alice', ['a1', 'a2']]), 'a1')
        ev("changePet('a2')")
        same(ev("Object.entries(localStorage).filter(([k,v])=>v.includes('a2')).map(([k,v])=>[k,v])"), [['pawdays-last-pet:alice', 'a2']])
        page.reload()
        same(ev(current), 'p2')
        same(ev(CLOUD, ['alice', ['a1', 'a2']]), 'a2')
        ev('loadCloud()')
        same(ev(current), 'a2')

    def cloud_accounts_apart():
        ev(CLOUD, ['alice', ['a1', 'a2']])
        ev("changePet('a2')")
        same(ev(CLOUD, ['bob', ['b1', 'b2']]), 'b1')
        ev('returnToGuest()')
        same(ev(current), 'p1')
        same(ev(CLOUD, ['alice', ['a1', 'a2']]), 'a2')

    def cloud_pet_gone():
        ev(CLOUD, ['alice', ['a1', 'a2']])
        ev("changePet('a2')")
        page.reload()
        same(ev(CLOUD, ['alice', ['a1']]), 'a1')
        ev("meta.state.pets=[{id:'x1',archived_at:'2026-12-01'},{id:'x2'}];meta.currentPet=null;chooseValidPet()")
        same(ev('meta.currentPet'), 'x2')

    def cloud_new_pet():
        same(ev(KEPT_CLOUD), '假狗A')
        ev("handleAction('addPet')")
        page.locator('form[data-form=pet] [name=name]').fill('假狗B')
        page.locator('form[data-form=pet] button[type=submit]').click()
        page.wait_for_function("meta.state.pets.length===2&&meta.cloudStatus==='ready'&&!document.querySelector('.modal')")
        same(ev('currentPet().name'), '假狗B')
        shot('cloud-new-pet')
        ev("handleAction('addDiary')")
        page.locator('form[data-form=diary] [name=note]').fill('測試標記')
        page.locator('form[data-form=diary] button[type=submit]').click()
        page.wait_for_function("meta.state.diary_entries.length===1&&meta.cloudStatus==='ready'")
        page.reload()
        same(ev(KEPT_CLOUD), '假狗B')
        same(ev("meta.state.diary_entries.map(r=>[meta.state.pets.find(p=>p.id===r.pet_id)?.name,r.note])"), [['假狗B', '測試標記']])
        ev("localStorage.removeItem('test-fake-cloud')")

    def cloud_new_pet_unread():
        ev(KEPT_CLOUD)
        ev("handleAction('addPet')")
        page.locator('form[data-form=pet] [name=name]').fill('假狗B')
        ev("()=>{const real=readCloudTable;readCloudTable=async()=>{readCloudTable=real;throw Error('假的讀取失敗')}}")
        page.locator('form[data-form=pet] button[type=submit]').click()
        page.wait_for_function("meta.cloudStatus==='error'&&!document.querySelector('.modal')")
        same(ev('currentPet().name'), '假狗B')
        ev('loadCloud()')
        same(ev('[currentPet().name,meta.state.pets.length]'), ['假狗B', 2])
        ev("localStorage.removeItem('test-fake-cloud')")

    for name, fn in (
        ('new routine: nothing preselected, saving asks for an item', nothing_chosen),
        ('new routine: typed name and cycle survive picking 自訂項目', own_name_kept),
        ('new routine: presets fill name and cycle; editing keeps the item', presets_fill),
        ('new routine: 帶入上次 follows the chosen item', last_settings_match),
        ('microchip: both fields accept and reject the same numbers', one_rule),
        ('microchip: untouched older values do not block saving', old_values_pass),
        ('microchip: older backup values still validate', old_backup_reads),
        ('guest: chosen pet survives a reload', guest_choice),
        ('guest: a newly added pet stays selected after a reload', guest_new_pet),
        ('guest: missing or archived pet falls back', guest_fallback),
        ('guest: running timer keeps its pet across a reload', guest_timer),
        ('cloud (simulated): chosen pet survives a reload', cloud_choice),
        ('cloud (simulated): accounts and guest stay apart', cloud_accounts_apart),
        ('cloud (simulated): removed or archived pet falls back', cloud_pet_gone),
        ('cloud (simulated): a newly added pet is shown, gets the next record, and stays after a reload', cloud_new_pet),
        ('cloud (simulated): a newly added pet stays selected when re-reading fails once', cloud_new_pet_unread),
    ):
        check(name, fn)


with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
    temp = Path(td)
    # Classic script (as in the other real-origin tests) so the checks can reach the app's functions.
    (temp / 'index.html').write_text((ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
    for file in ('style.css', 'backup.js', 'manifest.webmanifest'):
        shutil.copy(ROOT / file, temp / file)
    shutil.copy(APP, temp / 'app.js')
    shutil.copytree(ROOT / 'icons', temp / 'icons')
    (temp / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(temp)))
    Thread(target=server.serve_forever, daemon=True).start()
    if KIND == 'webkit':
        browser = pw.webkit.launch()
    else:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    for width in (390, 320):
        page = browser.new_page(viewport={'width': width, 'height': 844})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        run(page, f'http://127.0.0.1:{server.server_port}/', width, errors)
    browser.close()
    server.shutdown()
print(f'{len(fails)} failed' if fails else 'All E2 checks passed')
sys.exit(1 if fails else 0)
