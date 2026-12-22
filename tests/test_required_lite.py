"""Fewer required fields (owner direction 2026-12-22): a group diary saves without text, a document saves with only a
file (name from the file, type 其他文件), a route saves without a name (路線 N), an insurance claim saves with only the
amount (看診), a contact with only a phone, and training with one tap 今天有練習 or a session with blank tries/successes
(kept blank, never 0). Details can be filled in later.
Wrong values are still refused. Fake local data only. Chromium by default, WebKit with PAWDAYS_BROWSER=webkit;
widths 390 and 320, Chinese and English."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
VIS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden]')})"""
def serve(t):
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    return srv,f'http://127.0.0.1:{srv.server_port}/index.html'
def launch(pw,engine):
    return pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")
def set_english(page,url):
    page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.goto(url)

import csv, io
engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
PDF=b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'
def err_text(page):
    return page.evaluate("()=>[...document.querySelectorAll('.modal [data-form-error],.modal [role=alert],#toast')].map(e=>e.textContent.trim()).filter(Boolean).join(' | ')")
with tempfile.TemporaryDirectory() as td:
    srv,url=serve(Path(td))
    try:
        with sync_playwright() as pw:
            browser=launch(pw,engine)
            for width in (390,320):
                for lang in ('zh','en'):
                    ctx=browser.new_context(viewport={'width':width,'height':844},accept_downloads=True);page=ctx.new_page()
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(url);page.wait_for_selector('#screen');W=f'{engine} {width} {lang}'
                    if lang=='en':set_english(page,url);page.wait_for_selector('#screen')
                    for n in ('假狗一','假狗二'):
                        page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill(n);page.locator('form[data-form=pet] button[type=submit]').click()
                        page.wait_for_function(f"meta.state.pets.some(p=>p.name==='{n}')")
                    # --- group diary without text
                    page.evaluate("()=>{const ps=meta.state.pets.map(p=>p.id);const g=readPetGroups();g.groups.push({id:'g1',name:'假群組',members:ps});savePetGroups(g)}")
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('petGroupDiary','g1')}")
                    f=page.locator('form[data-form=petGroupDiary]')
                    ok(f.count()==1 and f.locator('[name=note]').get_attribute('required') is None,f'{W}: group diary text is optional')
                    ok(no_overflow(page),f'{W}: group diary sheet fits')
                    before=page.evaluate("meta.state.diary_entries.length")
                    f.locator('button[type=submit]').click();page.wait_for_timeout(300)
                    rows=page.evaluate("meta.state.diary_entries.filter(r=>!r.note)")
                    ok(page.evaluate("meta.state.diary_entries.length")==before+2 and len(rows)==2,f'{W}: one tap saves one empty diary per member {len(rows)} {err_text(page)}')
                    # CSV keeps the blank as blank
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('csvExport')}")
                    m=page.locator('.modal');m.locator('[data-csv-table]').select_option('diary_entries');m.locator('[data-action=csvReview]').click()
                    with page.expect_download(timeout=15000) as d:m.locator('[data-action=csvDownload]').click()
                    data=list(csv.reader(io.StringIO(Path(d.value.path()).read_text(encoding='utf-8-sig'))));h=data[0];ni=h.index('note')
                    blanks=data[1:]
                    ok(blanks and all(r[ni]=='' for r in blanks),f'{W}: CSV leaves the skipped text blank, never 0 {[r[ni] for r in blanks]}')
                    # fill in later
                    page.evaluate("()=>{if(document.querySelector('.modal'))close()}");rid=page.evaluate("meta.state.diary_entries.find(r=>!r.note&&r.pet_id===currentPet().id).id")
                    page.evaluate(f"()=>{{handleAction('editDiary','{rid}')}}")
                    page.locator('form[data-form=diaryEdit] [name=note]').fill('事後補上：一起曬太陽');page.locator('form[data-form=diaryEdit] button[type=submit]').click();page.wait_for_timeout(300)
                    ok(page.evaluate(f"meta.state.diary_entries.find(r=>r.id==='{rid}').note")=='事後補上：一起曬太陽',f'{W}: diary text can be added later')
                    # still refused: too long
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('petGroupDiary','g1')}")
                    page.locator('form[data-form=petGroupDiary] [name=note]').evaluate("(e)=>{e.removeAttribute('maxlength');e.value='x'.repeat(5001)}")
                    n0=page.evaluate("meta.state.diary_entries.length");page.locator('form[data-form=petGroupDiary] button[type=submit]').click();page.wait_for_timeout(300)
                    ok(page.evaluate("meta.state.diary_entries.length")==n0,f'{W}: over-long group diary is still refused')
                    # --- document with only a file
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('docAdd')}")
                    f=page.locator('form[data-form=docAdd]')
                    ok(f.locator('[name=doc_title]').get_attribute('required') is None,f'{W}: document name is optional')
                    ok(no_overflow(page),f'{W}: document sheet fits')
                    f.locator('[name=doc_file]').set_input_files({'name':'狂犬病疫苗2026.pdf','mimeType':'application/pdf','buffer':PDF})
                    f.locator('button[type=submit]').click();page.wait_for_timeout(500)
                    docs=page.evaluate("readDocs()")
                    ok(len(docs)==1 and docs[0]['title']=='狂犬病疫苗2026' and docs[0]['category']=='other',f'{W}: file alone saves; name from file, type 其他文件 {docs} {err_text(page)}')
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('docAdd')}")
                    page.locator('form[data-form=docAdd] button[type=submit]').click();page.wait_for_timeout(300)
                    ok(len(page.evaluate("readDocs()"))==1,f'{W}: a document without a file is still refused')
                    # --- route without a name
                    for i in (1,2):
                        page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('r24New')}")
                        f=page.locator('form[data-form=r24Route]')
                        if i==1:
                            ok(f.locator('[name=name]').get_attribute('required') is None,f'{W}: route name is optional');ok(no_overflow(page),f'{W}: route sheet fits')
                        f.locator('button[type=submit]').click();page.wait_for_timeout(300)
                    names=page.evaluate("r24Routes(currentPet()).map(r=>r.name)")
                    want=['路線 1','路線 2'] if lang=='zh' else ['Route 1','Route 2']
                    ok(sorted(names)==want,f'{W}: blank routes get 路線 1, 路線 2 {names} {err_text(page)}')
                    kms=page.evaluate("r24Routes(currentPet()).map(r=>r.km??null)")
                    ok(all(k in (None,'') for k in kms),f'{W}: skipped distance stays blank, not 0 {kms}')
                    rid2=page.evaluate("r24Routes(currentPet())[0].id")
                    page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();handleAction('r24Edit','{rid2}')}}")
                    f=page.locator('form[data-form=r24Route]');f.locator('[name=name]').fill('河堤一圈');f.locator('[name=km]').fill('abc');f.locator('button[type=submit]').click();page.wait_for_timeout(300)
                    ok('河堤一圈' not in page.evaluate("r24Routes(currentPet()).map(r=>r.name)"),f'{W}: a wrong distance is still refused')
                    f.locator('[name=km]').fill('2.5');f.locator('button[type=submit]').click();page.wait_for_timeout(300)
                    r=page.evaluate(f"r24Routes(currentPet()).find(r=>r.id==='{rid2}')")
                    ok(r['name']=='河堤一圈' and float(r['km'])==2.5,f'{W}: name and distance can be filled in later {r}')
                    # --- insurance claim: only the amount (owner decision 2026-12-22)
                    zh=lang=='zh'
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('r22New')}")
                    f=page.locator('form[data-form=r22Claim]')
                    ok(f.locator('[name=title]').get_attribute('required') is None,f'{W}: claim “what it was for” is optional');ok(no_overflow(page),f'{W}: claim sheet fits')
                    f.locator('button[type=submit]').click();page.wait_for_timeout(400)
                    ok(page.evaluate("r22List(currentPet()).length")==0,f'{W}: a claim without an amount is still refused')
                    page.locator('form[data-form=r22Claim] [name=amount]').fill('1200');page.locator('form[data-form=r22Claim] button[type=submit]').click();page.wait_for_timeout(500)
                    cl=page.evaluate("r22List(currentPet())")
                    ok(len(cl)==1 and cl[0]['title']==('看診' if zh else 'Vet visit') and cl[0]['amount']==120000 and cl[0]['approved'] is None and cl[0]['paid'] is None,f'{W}: amount alone saves; title 看診, skipped amounts stay blank {cl} {err_text(page)}')
                    page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();handleAction('r22Edit','{cl[0]['id']}')}}")
                    if page.locator('form[data-form=r22Claim]').count()==0:page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();r22Form('{cl[0]['id']}')}}")
                    page.locator('form[data-form=r22Claim] [name=title]').fill('皮膚炎回診');page.locator('form[data-form=r22Claim] button[type=submit]').click();page.wait_for_timeout(500)
                    ok(page.evaluate("r22List(currentPet())[0].title")=='皮膚炎回診',f'{W}: claim title can be filled in later')
                    # --- contact: phone only
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('r17ContactEdit','')}")
                    f=page.locator('form[data-form=r17Contact]');ok(no_overflow(page),f'{W}: contact sheet fits')
                    f.locator('[name=phone]').fill('02-1234-5678');f.locator('button[type=submit]').click();page.wait_for_timeout(400)
                    cs=page.evaluate("r17Read().contacts")
                    ok(len(cs)==1 and '02-1234-5678' in cs[0]['name'] and cs[0]['phone']=='02-1234-5678',f'{W}: phone alone saves a contact; name falls back to type and phone {cs} {err_text(page)}')
                    row=page.locator('[data-r17-contacts] strong').first.inner_text().strip()
                    ok('02-1234-5678' in row,f'{W}: the list row shows who it is (phone), never blank: {row!r}')
                    page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();handleAction('r17ContactEdit','{cs[0]['id']}')}}")
                    page.locator('form[data-form=r17Contact] [name=name]').fill('假資料動物醫院');page.locator('form[data-form=r17Contact] button[type=submit]').click();page.wait_for_timeout(400)
                    ok(page.evaluate("r17Read().contacts[0].name")=='假資料動物醫院',f'{W}: contact name can be filled in later')
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('r17ContactEdit','')}")
                    page.locator('form[data-form=r17Contact] button[type=submit]').click();page.wait_for_timeout(300)
                    ok(len(page.evaluate("r17Read().contacts"))==1,f'{W}: a contact without a phone is still refused')
                    # --- training: one tap 今天有練習, once per day
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('r17Tricks')}")
                    ok(no_overflow(page),f'{W}: training sheet fits')
                    for _ in (1,2):
                        page.locator('[data-action=r17QuickPractice]').click();page.wait_for_timeout(300)
                    tr=page.evaluate("r17PetView(currentPet()).tricks")
                    gen=[x for x in tr if x['name']==('一般練習' if zh else 'General practice')]
                    ok(len(gen)==1 and gen[0]['count']==1 and gen[0]['last']==page.evaluate("localDate()"),f'{W}: 今天有練習 records one session for today, a second tap does not double it {tr}')
                    # --- practice log: tries/successes may both be blank; blanks never count as 0
                    tid=gen[0]['id']
                    page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();handleAction('r23Plan','{tid}')}}")
                    f=page.locator('form[data-form=r23Log]');ok(no_overflow(page),f'{W}: practice sheet fits')
                    f.locator('[name=tries]').fill('5');f.locator('button[type=submit]').click();page.wait_for_timeout(300)
                    lg=lambda:page.evaluate(f"r17PetView(currentPet()).tricks.find(x=>x.id==='{tid}').plan?.log||[]")
                    ok(len(lg())==0,f'{W}: tries without successes is refused (fill both or neither)')
                    page.locator('form[data-form=r23Log] [name=tries]').fill('');page.locator('form[data-form=r23Log] button[type=submit]').click();page.wait_for_timeout(400)
                    L=lg();ok(len(L)==1 and L[0]['tries'] is None and L[0]['ok'] is None,f'{W}: one tap logs a session with blank counts (null, not 0) {L}')
                    txt=page.locator('[data-r23-logs]').inner_text()
                    ok(('有練習' if zh else 'Practised') in txt and '0/0' not in txt and '0%' not in txt,f'{W}: blank session shows as practised, never 0% {txt!r}')
                    # five rated + one blank: still fewer than six rated sessions, so no trend is computed from a fake 0%
                    page.evaluate(f"()=>{{const d=r17Read(),x=r17PetData(d,currentPet()).tricks.find(i=>i.id==='{tid}');for(let i=1;i<=5;i++)x.plan.log.push({{on:localDate(),tries:4,ok:2,note:''}});r17Save(d)}}")
                    ok(page.evaluate(f"r23Trend(r17PetView(currentPet()).tricks.find(x=>x.id==='{tid}').plan.log)") is None,f'{W}: trend ignores blank sessions instead of counting them as 0%')
                    page.evaluate(f"()=>{{const d=r17Read(),x=r17PetData(d,currentPet()).tricks.find(i=>i.id==='{tid}');x.plan.log.push({{on:localDate(),tries:4,ok:2,note:''}});r17Save(d)}}")
                    ok(page.evaluate(f"r23Trend(r17PetView(currentPet()).tricks.find(x=>x.id==='{tid}').plan.log)")=={'now':50,'before':50,'d':0},f'{W}: six rated sessions give 50% both sides, blank one excluded')
                    page.evaluate(f"()=>{{if(document.querySelector('.modal'))close();handleAction('r23LogEdit','{tid}:0')}}")
                    page.locator('form[data-form=r23Log] [name=tries]').fill('3');page.locator('form[data-form=r23Log] [name=ok]').fill('2');page.locator('form[data-form=r23Log] button[type=submit]').click();page.wait_for_timeout(400)
                    L=lg();ok(L[0]['tries']==3 and L[0]['ok']==2,f'{W}: counts can be filled in later {L[0]}')
                    page.reload();page.wait_for_selector('#screen')
                    after=page.evaluate(f"[r17Read().contacts.length,r22List(currentPet()).length,(r17PetView(currentPet()).tricks.find(x=>x.id==='{tid}')?.plan?.log||[]).length]")
                    ok(after==[1,1,7],f'{W}: claim, contact and blank practice session survive a reload (not dropped by the clean-up rules) {after}')
                    # medication name stays required; the message no longer implies vet instructions are required
                    page.evaluate("()=>{if(document.querySelector('.modal'))close();handleAction('addMedication')}")
                    page.locator('.modal form').first.evaluate("f=>{f.noValidate=true}");page.locator('.modal form button[type=submit]').first.click();page.wait_for_timeout(300)
                    msg=err_text(page);want='Vet instructions are optional' if lang=='en' else '獸醫指示可略過'
                    ok(want in msg,f'{W}: medication name still required, message says instructions are optional {msg}')
                    ok(not errors,f'{W}: no page errors {errors}')
                    ctx.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'Required-lite cases passed ({engine}): {passed}')
