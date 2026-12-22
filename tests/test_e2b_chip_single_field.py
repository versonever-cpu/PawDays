"""E2b one microchip number per pet (fake data only, real local origin). The profile number and the older emergency copy share one
input; two different or malformed old values stay untouched until the owner confirms; every card, sheet, poster and shared text
reads one source; a real ZIP export, wipe and restore keeps both raw values; the confirmed number is written in one update (cloud
part uses an in-page fake client, not a real account). 390 and 320 px; every check prints PASS/FAIL.
PAWDAYS_BROWSER=webkit runs WebKit. PAWDAYS_SHOT_DIR saves screenshots; PAWDAYS_APP_JS points at another app.js."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
KIND = os.environ.get('PAWDAYS_BROWSER', 'chromium')
SHOTS = os.environ.get('PAWDAYS_SHOT_DIR')
APP = Path(os.environ.get('PAWDAYS_APP_JS') or ROOT / 'app.js')
fails = []
A, B, C = '900111111111111', '900222222222222', '900333333333333'
FORM = "document.querySelector('form[data-form=petEdit]')"
SEED = """async a=>{
 const [main,other,lang]=a;localStorage.clear();
 const emergency={clinic:'假醫院',clinic_phone:'02-0000-0000',contact_name:'假主人',contact_phone:'0900-000-000'};if(other!==null)emergency.chip=other;
 const pet={id:'p1',name:'假狗一',species:'dog',breed:'假米克斯',joined_on:'2025-01-01',birthday:null,fund_target_minor:1000000,allergies:'假過敏：雞肉、牛肉與奶製品都不能吃，吃了會一直抓癢並且拉肚子，請保母不要餵任何零食',profile_details:{emergency}};
 if(main!==null)pet.microchip_no=main;
 localStorage.setItem(STORE_KEY,JSON.stringify({state:{...fresh(),pets:[pet]},currentPet:'p1'}));
 if(lang)localStorage.setItem('pawdays-locale:'+appearanceScope(),lang)}"""
RAW = "()=>{const p=meta.state.pets[0];return [p.microchip_no??null,p.profile_details?.emergency?.chip??null]}"
# Loaded before app.js: records the text really drawn (after the app translates it) with its box, to measure clipping and overlap.
SPY = """window.drawn=[];{const proto=CanvasRenderingContext2D.prototype,real=proto.fillText,measure=proto.measureText;
 proto.fillText=function(t,x,y){const w=measure.call(this,t).width,s=Number(/([0-9.]+)px/.exec(this.font)[1]),l=this.textAlign==='center'?x-w/2:this.textAlign==='right'?x-w:x;
  window.drawn.push({t:String(t),l,r:l+w,y,b:y+s});return real.apply(this,arguments)}}"""
# A fake cloud: one pet, every update is logged, nothing leaves the page.
CLOUD = """async a=>{
 const [main,other]=a;window.updates=[];window.failNext=false;
 const row={id:'c1',name:'雲端假狗',species:'dog',joined_on:'2025-01-01',owner_id:'alice',breed:'',sex:null,neutered:null,microchip_no:main,allergies:'',care_notes:'',profile_details:{emergency:{chip:other,clinic:'假醫院'}}};window.cloudRow=row;
 getClient=async()=>({from:t=>{let change=null;const q={then:(ok,no)=>{let error=null;
    if(change){window.updates.push([t,change]);if(window.failNext)error={message:'假雲端失敗'};else Object.assign(row,change)}
    const data=t==='pets'?(change?{...row}:[JSON.parse(JSON.stringify(row))]):[];return Promise.resolve({data:error?null:data,error}).then(ok,no)}};
  for(const k of ['select','order','eq','is','limit','range','single'])q[k]=()=>q;q.update=v=>{change=JSON.parse(JSON.stringify(v));return q};return q}});
 enterCloudUser({id:'alice',email:'alice@example.invalid'});await loadCloud();return currentPet()?.id}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def same(got, want):
    assert got == want, f'got {got!r}, want {want!r}'


def run(page, base, width, errors):
    ev = page.evaluate

    def seed(main, other, lang=''):
        ev(SEED, [main, other, lang])
        page.reload()

    def check(name, fn):
        try:
            errors.clear()
            page.goto(base)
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

    def save_card(name):
        if SHOTS:
            data = ev("async ()=>{const b=await (await fetch(document.querySelector('.modal img.card-preview').src)).arrayBuffer();return [...new Uint8Array(b)]}")
            Path(f'{SHOTS}/{name}-{KIND}-{width}.png').write_bytes(bytes(data))

    def edit(pet='p1'):
        ev(f"()=>{{if(document.querySelector('.modal'))close();handleAction('petProfile','{pet}')}}")
        page.wait_for_timeout(150)
        ev("()=>{document.querySelectorAll('.modal details').forEach(d=>d.open=true)}")

    def submit():
        return ev(f"async ()=>{{try{{await handleSubmit({FORM});return 'ok'}}catch(e){{return e.message}}}}")

    def chip(text):
        page.locator('form[data-form=petEdit] [name=microchip_no]').fill(text)

    def pick(value):
        page.locator(f'form[data-form=petEdit] [name=chip_confirm][value="{value}"]').check()

    def asks():
        return ev("!!document.querySelector('form[data-form=petEdit] [data-chip-confirm]')")

    def rename():
        page.locator('form[data-form=petEdit] [name=name]').fill('假狗改名')

    def layout(rows, height):
        for r in rows:
            assert r['l'] >= 0 and r['r'] <= 1080 and r['b'] <= height, f'clipped: {r}'
        body = sorted((r for r in rows if r['l'] > 150 and r['t'] != '🐶'), key=lambda r: r['y'])
        for a, b in zip(body, body[1:]):
            assert b['y'] >= a['b'] or b['l'] >= a['r'] or a['l'] >= b['r'], f'overlap: {a} {b}'

    def picture():
        page.locator('.modal img.card-preview').wait_for()
        page.wait_for_function("document.querySelector('.modal img.card-preview').naturalHeight>0")
        return ev("document.querySelector('.modal img.card-preview').naturalHeight")

    def card():
        ev("()=>{if(document.querySelector('.modal'))close();window.drawn=[];handleAction('emergencyCard')}")
        height = picture()
        rows = ev('window.drawn')
        layout(rows, height)
        return ' '.join(r['t'] for r in rows)

    def poster(show=True):
        ev("()=>{if(document.querySelector('.modal'))close();window.drawn=[];handleAction('lostPoster')}")
        page.locator('[name=lost_place]').fill('假公園')
        same(page.locator('[data-b20-chip]').count(), 1)
        if not show:
            page.locator('[data-b20-chip]').click()
        ev("async ()=>{await handleSubmit(document.querySelector('form[data-form=lostPoster]'))}")
        height = picture()
        rows = ev('window.drawn')
        layout(rows, height)
        for r in rows:
            assert not (A in r['t'] or '晶片' in r['t']) or r['b'] <= height - 190, f'under the footer: {r}'
        return ' '.join(r['t'] for r in rows)

    def sheet():
        ev("()=>{if(document.querySelector('.modal'))close();handleAction('emergencySheet')}")
        page.wait_for_timeout(100)
        return page.locator('.modal').inner_text()

    def handoff(action='careHandoff', share=True):
        ev(f"()=>{{if(document.querySelector('.modal'))close();handleAction('{action}')}}")
        page.wait_for_timeout(500)
        if not share:
            ev("()=>{const c=document.querySelector('.modal [data-share-part=chip]');c.closest('details').open=true;c.click()}")
            page.wait_for_timeout(300)
        return ev("document.querySelector('.modal #care-handoff-text').value")

    def contact_card(share):
        return ev("a=>r27CardText({id:'c',name:'假保母'},{...r27Of({c:{}},'c'),share:a},currentPet())", share)

    def temporary():
        ev("()=>{if(document.querySelector('.modal'))close();handleAction('temporaryCareOpen')}")
        page.locator('[data-tc-action=new]').click()
        return ev("document.querySelector('[data-tc-field=\"chip-p1\"]').value")

    # ---- form
    def one_input():
        seed(None, None)
        edit()
        same(ev("document.querySelectorAll('form[data-form=petEdit] [name=em_chip]').length"), 0)
        same([page.locator('form[data-form=petEdit] [name=microchip_no]').count(), asks()], [1, False])
        assert '晶片號碼：未填' in page.locator('[data-em-chip]').inner_text()
        for bad in ('ABC1234567890', '123456789', '1234567890123456', '---'):
            chip(bad)
            assert '晶片號碼應為 10 到 15 位數字' in submit(), bad
        chip('900 111-111-111-111')
        same(submit(), 'ok')
        same(ev(RAW), [A, None])
        edit()
        chip('')
        same(submit(), 'ok')
        same(ev(RAW), [None, None])

    def one_side():
        for main, other in ((A, None), (None, A), (A, A), (A, '900-111 111111111'), ('', A)):
            seed(main, other)
            edit()
            same([asks(), page.locator('form[data-form=petEdit] [name=microchip_no]').input_value()], [False, A])
            rename()
            same(submit(), 'ok')
            same(ev(RAW), [main, other])
            text = sheet()
            assert A in text and '待確認' not in text and '還沒確認' not in text, text
        edit()
        chip(B)
        same(submit(), 'ok')
        same(ev(RAW), [B, B])

    def differ_kept():
        seed(A, B)
        edit()
        same([asks(), page.locator('form[data-form=petEdit] [name=microchip_no]').input_value()], [True, ''])
        text = page.locator('[data-chip-confirm]').inner_text()
        assert A in text and B in text and '其他舊號碼會清除' in text, text
        page.locator('[data-chip-confirm] legend').evaluate("e=>e.scrollIntoView({block:'center'})")
        shot('form-unconfirmed')
        rename()
        same(submit(), 'ok')
        same([ev('meta.state.pets[0].name'), ev(RAW)], ['假狗改名', [A, B]])

    def differ_confirmed():
        for choose, want in ((lambda: pick(A), A), (lambda: pick(B), B), (lambda: chip(C), C), (lambda: pick('none'), None)):
            seed(A, B)
            edit()
            choose()
            same(submit(), 'ok')
            same(ev(RAW), [want, want])
            same(ev('meta.state.pets[0].profile_details.emergency.clinic'), '假醫院')
            edit()
            same(asks(), False)
        seed(A, B)
        edit()
        pick('new')
        assert '請輸入正確的晶片號碼' in submit()
        chip('123')
        assert '10 到 15 位數字' in submit()
        same(ev(RAW), [A, B])
        chip(C)
        pick('')
        same(submit(), 'ok')
        same(ev(RAW), [A, B])

    def old_values():
        for main, other in ((None, 'TW-AB12'), (None, '---'), (A, '---'), ('12345678901234567890', None), ('AB12', 'TW-AB12')):
            seed(main, other)
            edit()
            same(asks(), True)
            text = page.locator('[data-chip-confirm]').inner_text()
            for old in (main, other):
                assert old is None or old in text, text
            same(ev("[...document.querySelectorAll('[name=chip_confirm]')].map(r=>r.value)"), [''] + ([A] if main == A else []) + ['new', 'none'])
            rename()
            same(submit(), 'ok')
            same(ev(RAW), [main, other])
        edit()
        page.locator('[data-chip-confirm] legend').evaluate("e=>e.scrollIntoView({block:'center'})")
        shot('form-old-value')
        chip(C)
        same(submit(), 'ok')
        same(ev(RAW), [C, C])

    # ---- display
    def shown_unconfirmed():
        seed(A, B)
        text = sheet()
        assert A in text and B in text and '待確認' in text and '前往確認' in text, text
        shot('sheet-unconfirmed')
        page.locator('[data-chip-pending] [data-action=petProfile]').click()
        page.wait_for_function("document.activeElement?.name==='microchip_no'")
        for name, read in (('card', card), ('poster', poster), ('handoff', handoff), ('vet pack', lambda: handoff('vetSummary')),
                           ('contact card', lambda: contact_card(['chip'])), ('temporary care', temporary)):
            text = read()
            assert A in text and B in text and '待確認' in text, f'{name}: {text[:300]}'
            if name in ('card', 'poster'):
                save_card(f'{name}-unconfirmed-zh')

    def shown_english():
        seed(A, B, 'en')
        edit()
        page.locator('[data-chip-confirm] legend').evaluate("e=>e.scrollIntoView({block:'center'})")
        page.wait_for_timeout(300)
        shot('form-unconfirmed-en')
        assert not any('\u4e00' <= c <= '\u9fff' for c in page.locator('[data-chip-confirm]').inner_text()), page.locator('[data-chip-confirm]').inner_text()
        for action in ('careHandoff', 'vetSummary'):
            text = handoff(action)
            line = next(x for x in text.split('\n') if A in x)
            assert line.startswith('Microchip number: ') and B in line and 'unconfirmed' in line, line
            text = handoff(action, False)
            assert A not in text and B not in text, text
        for name, read in (('card', card), ('poster', poster)):
            text = read()
            assert A in text and B in text and text.count('unconfirmed') == 2 and '待確認' not in text, text
            save_card(f'{name}-unconfirmed-en')

    def shown_single():
        for main, other in ((A, None), (None, A), (A, '---')):
            seed(main, other)
            for name, read in (('sheet', sheet), ('card', card), ('poster', poster), ('handoff', handoff), ('vet pack', lambda: handoff('vetSummary')),
                               ('contact card', lambda: contact_card(['chip'])), ('temporary care', temporary)):
                text = read()
                assert text.count(A) == 1 and '待確認' not in text and '---' not in text, f'{name} {main} {other}: {text[:300]}'

    def symbols_not_printed():
        seed('---', '-')
        for name, read in (('sheet', sheet), ('card', card), ('handoff', handoff), ('vet pack', lambda: handoff('vetSummary'))):
            text = read()
            assert '---' not in text and '晶片號碼：' not in text and '晶片 ' not in text, f'{name}: {text[:300]}'
        same(temporary(), '')

    def long_old_values():
        one, two = 'TW-ABCDEFGHJKLMNPQRSTUVWX12345', 'JP-ZYXWVUTSRQPNMLKJHGFEDCB67890'
        seed(one[:30], two[:30])
        for name, read in (('card', card), ('poster', poster)):
            text = read()
            assert one[:30] in text and two[:30] in text and text.count('待確認') == 2, f'{name}: {text}'
            save_card(f'{name}-long-old-values')
        edit()
        same(ev("()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth}"), True)

    def not_shared():
        seed(A, B)
        for name, read in (('handoff', lambda: handoff(share=False)), ('vet pack', lambda: handoff('vetSummary', False)),
                           ('contact card', lambda: contact_card(['basic', 'sos'])), ('poster', lambda: poster(False))):
            text = read()
            assert A not in text and B not in text, f'{name}: {text[:300]}'

    # ---- backup
    def zip_round_trip():
        for main, other in ((A, None), (None, A), (A, A), (A, B), (None, '---'), ('---', None), ('AB12', 'TW-AB12')):
            seed(main, other)
            ev("handleAction('exportFull')")
            page.locator('.backup-save-link').wait_for()
            data = ev("async ()=>[...new Uint8Array(await (await fetch(document.querySelector('.backup-save-link').href)).arrayBuffer())]")
            assert bytes(data[:2]) == b'PK'
            ev('()=>{localStorage.clear()}')
            page.reload()
            same(ev('meta.state.pets.length'), 0)
            same(ev("async a=>{try{await restoreGuestArchive(new File([new Uint8Array(a)],'b.zip',{type:'application/zip'}));return 'ok'}catch(e){return e.message}}", data), 'ok')
            page.reload()
            same(ev(RAW), [main, other])
            text = sheet()
            for value in (main, other):
                if value and any(c.isalnum() for c in value):
                    assert value in text, text
            assert '---' not in text and ('待確認' in text) == ((main, other) in ((A, B), ('AB12', 'TW-AB12'))), text

    # ---- keyboard focus
    def focused():
        return ev("()=>{const a=document.activeElement;return a.dataset?.action||[a.name||a.tagName,a.value||'']}")

    def open_editor(value):
        ev("()=>document.querySelector('#screen [data-action=emergencySheet]').focus()")
        page.keyboard.press('Enter')
        page.locator('.modal [data-chip-pending] [data-action=petProfile]').press('Enter')
        page.wait_for_function("document.activeElement?.name==='microchip_no'")
        ev(f"()=>document.querySelector('[name=chip_confirm][value=\"{value}\"]').focus()")
        page.keyboard.press('Space')

    def focus_keep():
        seed(A, B)
        open_editor(B)
        page.keyboard.press('Escape')
        same(focused(), 'keepDraft')
        page.keyboard.press('Enter')
        same([page.locator('[data-draft-warning]').count(), focused(), page.locator(f'[name=chip_confirm][value="{B}"]').is_checked()], [0, ['chip_confirm', B], True])
        # Closing with the button moves focus away from the field first; it still comes back to the field.
        page.locator('.modal .close').press('Enter')
        page.locator('[data-action=keepDraft]').press('Enter')
        same(focused(), ['chip_confirm', B])
        page.keyboard.press('Escape')
        page.locator('[data-action=discardDraft]').press('Enter')
        same([page.locator('.modal').count(), focused(), ev(RAW)], [0, 'emergencySheet', [A, B]])

    def focus_save():
        seed(A, B)
        open_editor(B)
        page.locator('form[data-form=petEdit] button[type=submit]').press('Enter')
        page.wait_for_function("!document.querySelector('.modal')")
        page.wait_for_timeout(100)
        same([focused(), ev(RAW)], ['emergencySheet', [B, B]])
        # Another pet on screen by the time the sheet closes: its look-alike button must not take the focus.
        seed(A, B)
        ev("()=>document.querySelector('#screen [data-action=emergencySheet]').focus()")
        page.keyboard.press('Enter')
        ev("()=>{meta.state.pets.push({...meta.state.pets[0],id:'p2',name:'假貓二'});meta.currentPet='p2';render();close()}")
        page.wait_for_timeout(100)
        same([ev('currentPet().id'), focused()], ['p2', ['BODY', '']])

    # ---- one write
    def cloud_write():
        same(ev(CLOUD, [A, B]), 'c1')
        edit('c1')
        rename()
        same(submit(), 'ok')
        update = ev('window.updates')
        same([len(update), 'microchip_no' in update[0][1], update[0][1]['profile_details']['emergency']['chip']], [1, False, B])
        edit('c1')
        pick(B)
        ev('()=>{window.failNext=true;window.updates=[]}')
        assert '假雲端失敗' in submit()
        same(ev(RAW), [A, B])
        same(ev("()=>[cloudRow.microchip_no,cloudRow.profile_details.emergency.chip]"), [A, B])
        ev('()=>{window.failNext=false;window.updates=[]}')
        same(submit(), 'ok')
        update = ev('window.updates')
        same([len(update), update[0][0], update[0][1]['microchip_no'], update[0][1]['profile_details']['emergency']], [1, 'pets', B, {'chip': B, 'clinic': '假醫院'}])
        same(ev(RAW), [B, B])

    def cloud_changed_elsewhere():
        ev(CLOUD, [A, B])
        edit('c1')
        pick(A)
        ev(f"()=>{{const p=meta.state.pets[0];p.microchip_no='{C}';p.profile_details={{emergency:{{chip:'{C}',clinic:'假醫院'}}}}}}")
        assert '剛在別處改過' in submit()
        same([ev(RAW), ev('window.updates.length')], [[C, C], 0])
        pick('')
        same(submit(), 'ok')
        same(ev("window.updates.map(u=>[u[1].microchip_no??null,u[1].profile_details.emergency.chip])"), [[None, C]])

    for name, fn in (
        ('form: one microchip input with one rule', one_input),
        ('form: a number saved on one side, or twice, is just used', one_side),
        ('form: two different numbers are listed and kept until confirmed', differ_kept),
        ('form: choosing or entering a number settles both copies', differ_confirmed),
        ('form: old malformed values are kept, listed and not selectable', old_values),
        ('display: two numbers are both shown as unconfirmed everywhere', shown_unconfirmed),
        ('display: English form, cards and shared text; toggle hides both', shown_english),
        ('display: one number from either side shows everywhere, unmarked', shown_single),
        ('display: symbols only are never shown as a number', symbols_not_printed),
        ('display: two long old values are not clipped or overlapped', long_old_values),
        ('sharing: switching the microchip off hides both numbers', not_shared),
        ('backup: ZIP export, wipe and restore keeps both raw values', zip_round_trip),
        ('keyboard: keep editing returns to the field, discard to the opening button', focus_keep),
        ('keyboard: saving returns to the opening button of the same pet only', focus_save),
        ('cloud (simulated): one update for both copies; a failure changes neither', cloud_write),
        ('cloud (simulated): a number changed elsewhere is not overwritten', cloud_changed_elsewhere),
    ):
        check(name, fn)


with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
    temp = Path(td)
    # Classic script (as in the other real-origin tests) so the checks can reach the app's functions.
    (temp / 'index.html').write_text((ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', f'<script>{SPY}</script><script src="app.js">'))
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
print(f'{len(fails)} failed' if fails else 'All E2b checks passed')
sys.exit(1 if fails else 0)
