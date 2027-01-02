"""Water: one tap on 有喝水 saves without a number; it is never 0 mL and never shown as "same as usual". 沒有喝 stays apart and counts as 0.
Every way to log, edit, CSV, ZIP backup and restore, two pets, zh/en at 390 and 320 px. Fake local data only; the cloud rule is
checked in tests/check_observations_pglite.mjs. PAWDAYS_BROWSER=chromium|webkit."""
import re
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import os, shutil, tempfile
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1]);ENGINE=os.environ.get('PAWDAYS_BROWSER') or 'chromium';SHOTS=os.environ.get('PAWDAYS_SHOTS')
MARK='喝水：有喝水（沒有和平常比較）\u2063'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
n=0
def ok(c,msg):
    global n
    assert c,f'FAIL {ENGINE} {msg}'
    n+=1
def run(b,url,lang,width):
    W=f'{lang} {width}';en=lang=='en';DRANK='Drank' if en else '有喝水';errors=[]
    def device():
        p=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei').new_page();p.set_default_timeout(12000)
        p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);return p
    p=device()
    for name in ('FakeA','FakeB'):
        p.evaluate("()=>{close();openModal('addPet')}");p.locator('form[data-form=pet] [name=name]').fill(name)
        p.locator('form[data-form=pet] button[type=submit]').click();p.wait_for_function('n=>meta.state.pets.some(p=>p.name===n)',arg=name)
    p.evaluate("l=>localStorage.setItem('pawdays-locale:'+appearanceScope(),l)",lang);p.reload();p.wait_for_function('meta.state.pets.length===2')
    use=lambda name:p.evaluate("n=>{close();changePet(meta.state.pets.find(x=>x.name===n).id)}",name)
    rows=lambda name='FakeA':p.evaluate("n=>meta.state.health_observations.filter(r=>r.kind==='water'&&r.pet_id===meta.state.pets.find(x=>x.name===n).id)",name)
    form=p.locator('form[data-form=observation]');amount=form.locator('[name=amount]')
    pick=lambda v:form.locator(f'label:has([name=status][value={v}])').click()
    save=lambda:form.locator('button[type=submit]').first.click()
    def opened(): p.evaluate("()=>{close();handleAction('observation','water')}");form.wait_for()
    def shot(name):
        if SHOTS: p.screenshot(path=str(Path(SHOTS)/f'water-{name}-{ENGINE}-{lang}-{width}.png'))
    def fits(what): ok(p.evaluate("()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth}"),f'{W}: {what} fits the width')
    plain=lambda r:(r['status'],r['amount'],r['unit'],r['note'])

    # single form: tap 有喝水, save
    use('FakeA');opened();first=form.locator('.observation-choices label').first
    ok(first.inner_text().strip()==DRANK,f'{W}: 有喝水 is the first choice: {first.inner_text()}');ok(first.bounding_box()['height']>=43.5,f'{W}: 44px to tap')
    ok(form.locator('[name=water_not_measured]').count()==0 and ('必填' not in form.inner_text()) and ('required' not in form.inner_text().lower()),f'{W}: nothing extra is required')
    fits('water form');pick('drank');ok(amount.is_enabled(),f'{W}: a number can still be added');shot('form');save();form.wait_for(state='detached')
    ok([plain(r) for r in rows()]==[('usual',None,None,MARK)],f'{W}: saved without a number {rows()}');rid=rows()[0]['id']
    detail=p.evaluate("observationDetail(meta.state.health_observations[0])");ok(detail=='有喝水',f'{W}: label {detail}')
    # edit: comes back as 有喝水, takes a number, a zero is refused with a reason
    p.evaluate("id=>handleAction('editObservation',id)",rid);form.wait_for()
    ok(form.locator('[name=status]:checked').get_attribute('value')=='drank' and form.locator('[name=note]').input_value()=='',f'{W}: edit reopens 有喝水 with a clean note')
    amount.fill('0');save();p.wait_for_timeout(300);ok(form.count()==1 and rows()[0]['amount'] is None,f'{W}: 0 mL with 有喝水 is stopped')
    body=p.locator('body').inner_text();ok(('0 mL means your pet' if en else '0 mL 等於沒有喝') in body,f'{W}: the reason is shown')
    amount.fill('120.5');form.locator('[name=note]').fill('fake note');save();form.wait_for(state='detached')
    ok(plain(rows()[0])==('usual',120.5,'mL',MARK+'\nfake note'),f'{W}: number and note added {rows()[0]}')
    ok(p.evaluate("observationDetail(meta.state.health_observations[0])")=='有喝水 · 120.5 mL · fake note',f'{W}: detail with number')
    # edit to another status drops the mark; an older "usual" record is not relabelled
    p.evaluate("id=>handleAction('editObservation',id)",rid);form.wait_for();pick('less');save();form.wait_for(state='detached')
    ok(plain(rows()[0])==('less',120.5,'mL','fake note'),f'{W}: mark removed with the status {rows()[0]}')
    p.evaluate("()=>{const r={...meta.state.health_observations[0],id:uuid(),status:'usual',amount:null,unit:null,note:''};meta.state.health_observations.push(r);saveGuest()}")
    old=rows()[1]['id'];before=p.evaluate("id=>JSON.stringify(meta.state.health_observations.find(r=>r.id===id))",old);p.reload();p.wait_for_function('meta.state.health_observations.length===2')
    ok(p.evaluate("id=>JSON.stringify(meta.state.health_observations.find(r=>r.id===id))",old)==before,f'{W}: older record unchanged')
    p.evaluate("id=>handleAction('editObservation',id)",old);form.wait_for();ok(form.locator('[name=status]:checked').get_attribute('value')=='usual',f'{W}: older record stays usual')
    # did not drink: no number, counts as 0
    use('FakeA');opened();pick('none');ok(amount.is_disabled(),f'{W}: no number for 沒有喝');save();form.wait_for(state='detached')
    ok(plain(rows()[2])==('none',None,None,''),f'{W}: 沒有喝 {rows()[2]}')
    # one sheet for food and water, then 帶入上次
    use('FakeB');p.evaluate("handleAction('observationGroup','diet')");bf=p.locator('form[data-form=observationBatch]');bf.wait_for()
    bf.locator('[data-batch-row=water] label:has([value=drank])').click();fits('batch sheet');shot('batch');p.locator('[data-batch-submit]').click();bf.wait_for(state='detached')
    ok([plain(r) for r in rows('FakeB')]==[('usual',None,None,MARK)],f'{W}: batch saves with one tap {rows("FakeB")}')
    p.evaluate("handleAction('observationGroup','diet')");bf.wait_for();p.evaluate("handleAction('observationBatchRepeat')")
    ok(bf.locator('[name=st_water]:checked').get_attribute('value')=='drank',f'{W}: batch repeat brings 有喝水 back')
    opened();p.evaluate("handleAction('observationRepeat')");ok(form.locator('[name=status]:checked').get_attribute('value')=='drank' and form.locator('[name=note]').input_value()=='',f'{W}: repeat brings 有喝水 back')
    # quick log: one tap, nothing else
    p.evaluate("()=>{close();pdFabSheet()}");q=p.locator('.modal [data-pd-act=ql][data-pd-id="water:drank"]');q.wait_for()
    ok(q.inner_text().strip().endswith(DRANK) and q.bounding_box()['height']>=43.5,f'{W}: quick log button {q.inner_text()}');fits('quick log');shot('quick');q.click()
    p.wait_for_function("()=>meta.state.health_observations.length===5");ok(plain(rows('FakeB')[1])==('usual',None,None,MARK),f'{W}: quick log saves {rows("FakeB")}')
    p.evaluate("()=>{close();pdFabSheet()}");ok(DRANK in p.locator('.modal [data-pd-ql-row=water] [data-pd-ql-last]').inner_text(),f'{W}: quick log says 有喝水')
    # two pets: numbers stay apart; a blank is not 0; 沒有喝 is 0
    stats=lambda name:(use(name),p.evaluate("()=>{const d=localDate(),t=observationTrendData('water',d,d,'amount').days[0];return {v:t.value,m:t.measured,k:t.known,avg:b21Average('water','')?.avg??null}}"))[1]
    ok(stats('FakeB')=={'v':None,'m':0,'k':2,'avg':None},f'{W}: only 有喝水 has no amount {stats("FakeB")}')
    ok(stats('FakeA')=={'v':120.5,'m':2,'k':3,'avg':120.5},f'{W}: other pet keeps its own amount {stats("FakeA")}')
    ok(p.evaluate("()=>{const l=meta.state.health_observations.filter(r=>r.status==='none'&&r.kind==='water');return l.length===1&&observationAmount(l[0])===0}"),f'{W}: 沒有喝 counts as 0')
    use('FakeB');text=p.evaluate("()=>[healthAssessmentData(localDate(),localDate()).find(d=>d.kind==='water').counts,...observationSummaryLines(localDate(),localDate()),...observationBriefLines(localDate(),localDate())].join('\\n')")
    ok('有喝水 2 筆' in text and '有喝水 2' in text and '和平常差不多' not in text and MARK not in text,f'{W}: summaries count 有喝水 {text}')
    # CSV keeps the record readable; ZIP and restore keep every field
    csv=p.evaluate("()=>csvGenerate('health_observations',csvRowsForTable('health_observations'))");ok(csv.count(MARK)>=2 and ',"0",' not in csv,f'{W}: CSV names 有喝水 and writes no 0')
    p.evaluate("()=>{close();handleAction('account')}");p.locator('.modal [data-action=exportFull]').first.click();link=p.locator('.backup-save-link');link.wait_for()
    data=p.evaluate("async()=>Array.from(new Uint8Array(await (await fetch(document.querySelector('.backup-save-link').href)).arrayBuffer()))")
    d=device();d.evaluate("()=>openModal('restoreGuest')")
    d.evaluate("data=>{const i=document.querySelector('form[data-form=restoreGuest] [name=archive]'),t=new DataTransfer();t.items.add(new File([new Uint8Array(data)],'b.zip',{type:'application/zip'}));i.files=t.files;i.dispatchEvent(new Event('change',{bubbles:true}))}",data)
    d.locator('form[data-form=restoreGuest] [name=accept]').check();d.locator('form[data-form=restoreGuest] button[type=submit]').click()
    d.wait_for_function("()=>meta.state.pets.length===2||!!document.querySelector('[data-restore-review]')")
    if d.locator('[data-restore-review]').count(): d.locator('form[data-form=restoreGuest] button[type=submit]').click()
    d.wait_for_function('()=>meta.state.pets.length===2&&!meta.restoring')
    same="()=>JSON.stringify(meta.state.health_observations.map(r=>[r.id,r.pet_id,r.status,r.amount,r.unit,r.note]).sort())";ok(d.evaluate(same)==p.evaluate(same),f'{W}: restore keeps every water record')
    # an owner's own words are never taken for the mark: same text on line 1 (with and without a line 2), or the mark only on line 2
    use('FakeB');typed=['fake note','喝水：有喝水','喝水：有喝水\nfake line 2',MARK,MARK+'\nfake line 2','fake line 1\n'+MARK];clean=[x.replace('\u2063','') for x in typed]
    last=lambda:rows('FakeB')[-1]
    for note,saved in zip(typed,clean):
        opened();pick('usual');form.locator('[name=note]').fill(note);save();form.wait_for(state='detached');r=last()
        ok(plain(r)==('usual',None,None,saved),f'{W}: typed note is kept as typed {r}')
        look="id=>{const r=meta.state.health_observations.find(r=>r.id===id);return [observationStatus(r),observationDetail(r)]}"
        want=['和平常差不多','和平常差不多 · '+saved];ok(p.evaluate(look,r['id'])==want,f'{W}: history says 和平常差不多 {p.evaluate(look,r["id"])}')
        p.evaluate("id=>handleAction('editObservation',id)",r['id']);form.wait_for()
        ok(form.locator('[name=status]:checked').get_attribute('value')=='usual' and form.locator('[name=note]').input_value()==saved,f'{W}: edit shows the whole note');save();form.wait_for(state='detached')
        ok(plain(last())==plain(r),f'{W}: saving the edit changes nothing')
        # records of the same minute have no order, so repeat looks at this one alone
        p.evaluate("id=>{window.__all=meta.state.health_observations;meta.state.health_observations=__all.filter(r=>r.id===id)}",r['id'])
        opened();p.evaluate("handleAction('observationRepeat')");ok(form.locator('[name=status]:checked').get_attribute('value')=='usual' and form.locator('[name=note]').input_value()==saved,f'{W}: repeat keeps status and note')
        p.evaluate("()=>{close();meta.state.health_observations=__all}")
    opened();pick('drank');form.locator('[name=note]').fill('喝水：有喝水\nfake line 2');form.locator('[name=event_time]').fill('00:01');save();form.wait_for(state='detached');r=last()
    ok(plain(r)==('usual',None,None,MARK+'\n喝水：有喝水\nfake line 2') and r['occurred_at'].endswith('16:01:00.000Z'),f'{W}: real 有喝水 logged for earlier, same words in its note {r}')
    before=p.evaluate("()=>JSON.stringify(meta.state.health_observations)");p.reload();p.wait_for_function('meta.state.pets.length===2')
    ok(p.evaluate("()=>JSON.stringify(meta.state.health_observations)")==before,f'{W}: reload changes nothing')
    ok(p.evaluate("()=>meta.state.health_observations.filter(waterDrank).length")==3,f'{W}: only the real ones read as 有喝水')
    csv=p.evaluate("()=>csvGenerate('health_observations',csvRowsForTable('health_observations'))");ok(csv.count('喝水：有喝水（沒有和平常比較）\u2063')==3 and '"喝水：有喝水"' in csv,f'{W}: CSV tells them apart')
    # a stored note holds 2000 characters and 有喝水 takes a line of it: a note that no longer fits says by how much, and nothing typed is lost
    room=2000-len(MARK)-1;count=lambda:p.evaluate("()=>meta.state.health_observations.length");had=count();note=form.locator('[name=note]')
    opened();pick('drank');note.fill('a'*(room+3));save();told='Remove 3 characters to save.' if en else '備註太長，刪掉 3 個字就能存'
    p.wait_for_function("t=>document.querySelector('form[data-form=observation]')?.textContent.includes(t)",arg=told)
    ok(count()==had and note.input_value()=='a'*(room+3) and form.locator('[name=status]:checked').get_attribute('value')=='drank',f'{W}: a note 3 too long is refused and kept');fits('the note message');
    if en: ok(not p.evaluate("()=>/[\u4e00-\u9fff]/.test([...document.querySelectorAll('[data-observation-feedback],[data-form-error],#toast')].map(e=>e.textContent).join(' '))"),f'{W}: no Chinese in the English messages')
    shot('note-too-long')
    # an emoji takes two places or more, so the number is enough to delete, never promised as the least
    paws='a'*(room-2)+'🐾🐾';note.fill(paws);save();told='Remove 2 characters to save.' if en else '備註太長，刪掉 2 個字就能存'
    p.wait_for_function("t=>document.querySelector('form[data-form=observation]')?.textContent.includes(t)",arg=told);ok(count()==had and note.input_value()==paws,f'{W}: a note 2 too long with emoji is refused and kept')
    note.fill(paws[:-2]);ok(p.evaluate("([m,t])=>(m+'\\n'+t).length<=2000",[MARK,paws[:-2]]),f'{W}: deleting that many characters is enough')
    note.fill(paws[:-1]);save();form.wait_for(state='detached');kept=MARK+'\n'+paws[:-1]  # one emoji less is those 2 places: it saves, and the other emoji is whole
    ok(count()==had+1 and last()['note']==kept,f'{W}: with one emoji deleted it saves, the other kept');p.reload();p.wait_for_function("n=>meta.state.health_observations.length===n",arg=had+1);ok(last()['note']==kept,f'{W}: still whole after a reload')
    # what "characters" means: the places JavaScript counts (UTF-16), the same as the counter under the note. The database counts code points, never more than that.
    for kind,sign,places in (('a Chinese character','毛',1),('an accent typed as two','e\u0301',2),('one emoji','🐾',2),('a flag','🇹🇼',4),('a joined family emoji','👨‍👩‍👧',8)):
        had+=1;opened();pick('drank');full='b'*(room-places)+sign;note.fill(full+sign);save()
        told=f"Remove {places} character{'' if places==1 else 's'} to save." if en else f'備註太長，刪掉 {places} 個字就能存'
        p.wait_for_function("t=>document.querySelector('form[data-form=observation]')?.textContent.includes(t)",arg=told)
        ok(count()==had and note.input_value()==full+sign,f'{W}: {kind} too many asks for {places}, nothing saved or lost')
        ok(re.sub(r'\D+','/',p.evaluate("()=>document.querySelector('form[data-form=observation] [name=note]').parentElement.textContent.match(/\\d+ \\/ 2000/)[0]"))==f'{room+places}/2000',f'{W}: the counter counts {kind} the same way')
        note.fill(full);save();form.wait_for(state='detached');got=last()['note']
        ok(count()==had+1 and got==MARK+'\n'+full and len(got.encode('utf-16-le'))//2==2000 and len(got)<=2000,f'{W}: without that one sign it fills the 2000 places exactly and the other {kind} is whole')
    had+=1;opened();pick('drank')
    note.fill('a'*room);save();form.wait_for(state='detached');ok(count()==had+1 and last()['note']==MARK+'\n'+'a'*room,f'{W}: a note that just fits is saved whole')
    opened();pick('usual');note.fill('b'*2000);save();form.wait_for(state='detached');ok(count()==had+2 and last()['note']=='b'*2000,f'{W}: other choices keep the full 2000')
    ok(not errors,f'{W}: page errors {errors}');p.context.close();d.context.close()
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ('style.css','app.js','backup.js','sw.js','offline-queue.js','manifest.webmanifest'): shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.webkit.launch() if ENGINE=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for lang in ('zh-TW','en'):
                for width in (390,320): run(b,f'http://127.0.0.1:{srv.server_port}/index.html',lang,width)
            b.close()
    finally: srv.shutdown()
print(f'PASS water drank ({ENGINE}): {n} checks, zh/en at 390 and 320 px')
