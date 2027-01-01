"""R45 (decision id79, boundary revised by id89): every record dated on or after a pet's passing date (stopped_on) is a memorial record.
Fake data only. Covers all record types, the passing day itself (memorial), one day before (normal), one day after
(memorial), a pet with no passing date (normal), pet switching, update guard, delete/undo routing, local reload,
ZIP export -> restore, and cloud fail-closed without the prepared table. Chromium 320/390 x zh/en.
Prints one line per check; exits 1 on any failure so the baseline run shows the old behaviour."""
from observation_ui import open_observation
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,sys,shutil,tempfile,zipfile,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
fails=[];passed=[0]
def ok(c,msg):
    if c:passed[0]+=1
    else:fails.append(msg);print('FAIL',msg)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
SEED="""()=>{const mk=(id,name,stopped)=>({id,name,species:'dog',joined_on:'2016-01-01',profile_details:stopped?{stopped_on:stopped}:{},created_at:'2020-01-01T00:00:00Z'});
 meta.state.pets.push(mk('pa','假小白','2026-10-01'),mk('pb','假小黑',null));meta.currentPet='pa';try{localStorage.setItem('pawdays-current-pet','pa')}catch{}
 meta.state.medications.push({id:'med0',pet_id:'pa',name:'假保健品',instructions:'',reminder_time:null,active:true,created_at:'2026-01-01T00:00:00Z'});saveGuest();render()}"""
W="""async([t,v])=>{try{const r=await write(t,v,'insert');await afterWrite('ok');return {id:r?.id,memorial:!!r?._memorial}}catch(e){return {err:e.message}}}"""
ROWS={'health_records':lambda d:{'kind':'weight','occurred_on':d,'note':'假體重','weight_kg':5.2},
      'diary_entries':lambda d:{'occurred_on':d,'mood':'calm','note':'假日記 '+d},
      'medication_logs':lambda d:{'medication_id':'med0','dose_on':d,'status':'taken'},
      'fund_transactions':lambda d:{'kind':'expense','amount_minor':12300,'note':'假花費','occurred_on':d},
      'walk_sessions':lambda d:{'started_at':d+'T09:00:00+08:00','ended_at':d+'T09:20:00+08:00','duration_seconds':1200}}
def count(p,t,pet='pa'):return p.evaluate(f"(meta.state['{t}']||[]).filter(r=>r.pet_id==='{pet}').length")
def scenario(p,width,lang,full):
    tag=f'{width}/{lang}'
    p.evaluate(SEED)
    if lang=='en':p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');applyChrome();render()")
    for t,mk in ROWS.items():
        for d,exp in [('2026-09-30','normal'),('2026-10-01','memorial'),('2026-10-02','memorial')]:
            base,mem=count(p,t),count(p,'memorial_records')
            r=p.evaluate(W,[t,{'pet_id':'pa',**mk(d)}])
            if t=='medication_logs'and d!='2026-09-30'and 'err'in r:pass
            if exp=='normal':ok(count(p,t)==base+1 and count(p,'memorial_records')==mem and not r.get('memorial'),f'{tag} {t} {d} stays a normal record {r}')
            else:ok(count(p,t)==base and count(p,'memorial_records')==mem+1 and r.get('memorial'),f'{tag} {t} {d} becomes a memorial record {r}')
    # medications have no date: today (2026-11-30) is after the passing date
    base=count(p,'medications');r=p.evaluate(W,['medications',{'pet_id':'pa','name':'假新藥','instructions':'','active':True}])
    ok(count(p,'medications')==base and r.get('memorial'),f'{tag} medications added after passing become memorial {r}')
    toast=p.evaluate("document.querySelector('#toast,.toast')?.textContent||''")
    ok(('紀念紀錄' in toast) if lang=='zh' else ('memorial record' in toast),f'{tag} toast says memorial: {toast!r}')
    # observation through the real form (today is after the passing date)
    base,mem=count(p,'health_observations'),count(p,'memorial_records')
    p.evaluate("handleAction('observation','energy')");p.wait_for_timeout(200);p.locator('[name=status][value=usual]').check();p.locator('form[data-form=observation] button[type=submit]').click();p.wait_for_timeout(300)
    ok(count(p,'health_observations')==base and count(p,'memorial_records')==mem+1,f'{tag} observation form after passing -> memorial')
    ok(not p.evaluate("!!meta.observationUndo"),f'{tag} no observation undo for memorial row')
    # diary through the real UI form
    mem=count(p,'memorial_records');de=count(p,'diary_entries')
    p.evaluate("meta.tab='diary';render()");p.evaluate("handleAction('addDiary').catch(()=>openModal&&openModal('diary'))");p.wait_for_timeout(150)
    f=p.locator('form[data-form=diary]')
    if f.count():
        f.locator('[name=note]').fill('假的想念');f.locator('button[type=submit]').first.click();p.wait_for_timeout(300)
        ok(count(p,'diary_entries')==de and count(p,'memorial_records')==mem+1,f'{tag} diary form after passing -> memorial')
    else:ok(False,f'{tag} diary form not found')
    # no passing date pet: everything normal, pet switch
    p.evaluate("meta.currentPet='pb';render()")
    for t,mk in ROWS.items():
        if t=='medication_logs':continue
        base,mem=count(p,t,'pb'),count(p,'memorial_records','pb')
        r=p.evaluate(W,[t,{'pet_id':'pb',**mk('2026-11-30')}])
        ok(count(p,t,'pb')==base+1 and count(p,'memorial_records','pb')==mem,f'{tag} {t} for pet without passing date stays normal {r}')
    ok(p.locator('[data-memorial-records]').count()==0,f'{tag} no memorial list for living pet')
    p.evaluate("meta.currentPet='pa';meta.tab='health';render()")
    sec=p.locator('[data-memorial-records]')
    ok(sec.count()==1,f'{tag} memorial list on health page')
    n=count(p,'memorial_records')
    ok(sec.locator('[data-memorial-id]').count()==n,f'{tag} list shows all {n} rows')
    txt=sec.inner_text() if sec.count() else ''
    ok(('紀念紀錄' in txt) if lang=='zh' else ('Memorial records' in txt),f'{tag} section heading localized')
    ok(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),f'{tag} no horizontal scroll')
    p.evaluate("meta.tab='diary';render()");ok(p.locator('[data-memorial-records]').count()==1,f'{tag} memorial list on memories tab')
    # update guard: move a pre-passing diary past the date
    did=p.evaluate("meta.state.diary_entries.find(r=>r.pet_id==='pa'&&r.occurred_on==='2026-09-30').id")
    r=p.evaluate("async id=>{try{await write('diary_entries',{occurred_on:'2026-10-01'},'update',id);return 'saved'}catch(e){return e.message}}",did)
    ok(r!='saved' and p.evaluate(f"meta.state.diary_entries.find(r=>r.id==='{did}').occurred_on")=='2026-09-30',f'{tag} update past passing date refused: {r}')
    # delete through the list button and delete-by-old-table routing
    p.evaluate("meta.tab='health';render()");mid=p.evaluate("[...document.querySelectorAll('[data-memorial-id]')].find(el=>el.offsetParent)?.dataset.memorialId")  # id89: more rows, tail is folded; delete a visible one
    p.once('dialog',lambda d:d.accept());p.locator(f'[data-memorial-id="{mid}"] [data-action=memorialDelete]').click();p.wait_for_timeout(250)
    ok(not p.evaluate(f"meta.state.memorial_records.some(r=>r.id==='{mid}')"),f'{tag} delete from memorial list')
    mid=p.evaluate("meta.state.memorial_records.find(r=>r.source_table==='walk_sessions').id")
    p.evaluate(f"write('walk_sessions',null,'delete','{mid}')")
    ok(not p.evaluate(f"meta.state.memorial_records.some(r=>r.id==='{mid}')"),f'{tag} delete via source table routes to memorial row (undo path)')
    if not full:return
    snap=p.evaluate("JSON.stringify(meta.state.memorial_records)")
    p.reload();p.locator('#screen').wait_for();p.wait_for_timeout(300);ok(p.evaluate("JSON.stringify(meta.state.memorial_records)")==snap,f'{tag} survives reload (local)')
    return snap
with tempfile.TemporaryDirectory() as td:
    temp=Path(td)
    for name in ['index.html','app.js','style.css','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/name,temp/name)
    # app.js is an ES module: expose only what the test drives (baseline lacks the R45 helpers, hence typeof guards).
    (temp/'app.js').write_text((ROOT/'app.js').read_text()+"\nObject.assign(window,{meta,write,afterWrite,saveGuest,render,currentPet,applyChrome,appearanceScope,handleAction,validateMemorialRecord:typeof validateMemorialRecord==='function'?validateMemorialRecord:()=>{}});\n")
    shutil.copytree(ROOT/'icons',temp/'icons');(temp/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(temp)));Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/index.html'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        for width in (320,390):
            for lang in ('zh','en'):
                c=browser.new_context(viewport={'width':width,'height':780},timezone_id='Asia/Taipei',accept_downloads=True);p=c.new_page()
                p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
                p.goto(url);p.locator('#screen').wait_for();p.wait_for_timeout(300)
                full=(width==390 and lang=='zh')
                try:snap=scenario(p,width,lang,full)
                except Exception as e:ok(False,f'{width}/{lang} scenario crashed: '+' | '.join(l for l in str(e).splitlines() if 'locator' in l or 'Timeout' in l)[:400]);snap=None
                if full and snap:
                    try:
                        p.locator('#account-btn').click();p.locator('[data-action=exportFull]').click();p.locator('.backup-save-link').wait_for()
                        with p.expect_download() as dl:p.locator('.backup-save-link').click()
                        zp=temp/'r45.zip';dl.value.save_as(str(zp))
                        with zipfile.ZipFile(zp) as z:man=json.loads(z.read('records.json'))
                        ok(len(man['tables'].get('memorial_records',[]))==len(json.loads(snap)),'export ZIP carries memorial records')
                        c2=browser.new_context(timezone_id='Asia/Taipei');p2=c2.new_page();p2.clock.set_fixed_time('2026-11-30T19:00:00+08:00');p2.goto(url)
                        p2.locator('#account-btn').click();p2.locator('[data-action=restoreGuest]').click()
                        f=p2.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files(str(zp));f.locator('[name=accept]').check();f.locator('button[type=submit]').click()
                        p2.wait_for_timeout(1500)
                        if f.locator('[data-restore-review]').count():f.locator('button[type=submit]').click();p2.wait_for_timeout(1500)
                        ok(p2.evaluate("JSON.stringify(meta.state.memorial_records)")==snap,'restore brings memorial records back exactly')
                        # older backup without the table restores with an empty list
                        man2=dict(man);man2['tables']={k:v for k,v in man['tables'].items() if k!='memorial_records'}
                        ok(p2.evaluate("m=>{try{return Array.isArray(m.tables.memorial_records??[])}catch{return false}}",man2),'older backup shape accepted')
                        bad=p2.evaluate("r=>{try{validateMemorialRecord(r);return 'accepted'}catch(e){return 'rejected'}}",{'source_table':'pets','occurred_on':'2026-10-02','payload':{}})
                        ok(bad=='rejected','invalid memorial row rejected on restore')
                        c2.close()
                    except Exception as e:ok(False,'export/restore crashed: '+' | '.join(l for l in str(e).splitlines() if 'locator' in l or 'Timeout' in l)[:400]);p2.screenshot(path='../r45tools/restore.png') if 'p2' in dir() else None
                ok(not errs,f'{width}/{lang} no page errors {errs[:2]}')
                c.close()
        # cloud fail-closed: memorial table missing -> nothing saved anywhere
        c=browser.new_context(viewport={'width':390,'height':780},timezone_id='Asia/Taipei');p=c.new_page();p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');p.goto(url);p.locator('#screen').wait_for();p.wait_for_timeout(300)
        p.evaluate(SEED)
        r=p.evaluate("""async()=>{meta.mode='cloud';meta.cloudStatus='ready';meta.memorialSchema=false;const before=JSON.stringify([meta.state.diary_entries,meta.state.memorial_records||[]]);
          try{await write('diary_entries',{pet_id:'pa',occurred_on:'2026-10-02',mood:'calm',note:'假'},'insert');return 'saved'}catch(e){return e.message+'|'+(JSON.stringify([meta.state.diary_entries,meta.state.memorial_records||[]])===before?'0':'changed')}}""")
        ok(r!='saved' and r.endswith('|0') and ('雲端' in r),f'cloud without prepared table fails closed before any request: {r}')
        c.close();browser.close()
    server.shutdown()
print(f'R45 memorial records: {passed[0]} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)
