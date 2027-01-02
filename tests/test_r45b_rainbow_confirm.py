"""R45b: setting a pet as a rainbow pet asks first (name, photo, fund note, 確認／再想想), then shows one thank-you
line and one companionship line; the setting can be cancelled with a second confirmation, and memorial records
then move back to the regular records without deleting anything (default pending Verso). Fake data only.
Chromium 320/390 x zh/en. Prints one line per failure; exits 1 on any failure so the baseline run shows the old behaviour."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import sys,shutil,tempfile,zipfile,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
fails=[];passed=[0]
def ok(c,msg):
    if c:passed[0]+=1
    else:fails.append(msg);print('FAIL',msg)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
SEED="""()=>{meta.state.pets.push({id:'pa',name:'假小白',species:'dog',joined_on:'2016-01-01',profile_details:{},created_at:'2020-01-01T00:00:00Z'});meta.currentPet='pa';
 meta.state.diary_entries.push({id:'d0',pet_id:'pa',occurred_on:'2026-09-01',mood:'calm',note:'假日記 舊',created_at:'2026-09-01T00:00:00Z'});saveGuest();render()}"""
W="""async([t,v])=>{try{const r=await write(t,v,'insert');await afterWrite('ok');return {memorial:!!r?._memorial}}catch(e){return {err:e.message}}}"""
# Fails the next local save that empties memorial_records once (fake disk error), as in board 1596.
ARM="""()=>{window.__fired=false;const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(!window.__fired&&typeof v==='string'&&v.includes('"memorial_records":[]')){window.__fired=true;Storage.prototype.setItem=o;throw new Error('fake storage failure')}return o.call(this,k,v)}}"""
FORBID=['堅強','振作','節哀','復活','revive','resurrect','be strong']
def pet(p):return p.evaluate("meta.state.pets.find(x=>x.id==='pa').profile_details?.stopped_on||null")
def n(p,t):return p.evaluate(f"(meta.state['{t}']||[]).filter(r=>r.pet_id==='pa').length")
def open_edit(p):p.evaluate("handleAction('petProfile','pa')");p.locator('form[data-form=petEdit]').wait_for(timeout=3000)
def submit(p):p.locator('form[data-form=petEdit] button[type=submit]').last.click();p.wait_for_timeout(350)
FUND7K="meta.state.fund_transactions.filter(r=>r.pet_id==='pa'&&r.amount_minor===7000)"
def zip_half_state(p,tag):
    """Interrupted move-back (regular row written, memorial copy still there) -> ZIP -> clean fake profile -> restore,
    reopen: the 7,000 counts once; retry leaves one regular row and no memorial copy (board 1607/1608)."""
    try:
        p.evaluate("close&&close()") if p.evaluate("typeof close==='function'") else None
        p.locator('#account-btn').click();p.locator('[data-action=exportFull]').click();p.locator('.backup-save-link').wait_for()
        with p.expect_download() as dl:p.locator('.backup-save-link').click()
        zp=Path(TEMP)/'r45b-half.zip';dl.value.save_as(str(zp))
        with zipfile.ZipFile(zp) as z:man=json.loads(z.read('records.json'))
        ok(len([r for r in man['tables'].get('memorial_records',[]) if r.get('pet_id')=='pa'])==1 and len([r for r in man['tables']['fund_transactions'] if r.get('amount_minor')==7000])==1,f'{tag} ZIP holds the half state (memorial 1, regular 1)')
        c2=BROWSER.new_context(viewport={'width':390,'height':780},timezone_id='Asia/Taipei');p2=c2.new_page();p2.clock.set_fixed_time('2026-11-30T19:00:00+08:00');e2=[];p2.on('pageerror',lambda e:e2.append(str(e)))
        p2.goto(URL);p2.locator('#screen').wait_for();p2.wait_for_timeout(300)
        ok(p2.evaluate("meta.state.pets.length")==0,f'{tag} restore target is a clean profile')
        p2.locator('#account-btn').click();p2.locator('[data-action=restoreGuest]').click()
        f=p2.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files(str(zp));f.locator('[name=accept]').check();f.locator('button[type=submit]').click();p2.wait_for_timeout(1500)
        if f.locator('[data-restore-review]').count():f.locator('button[type=submit]').click();p2.wait_for_timeout(1500)
        p2.reload();p2.locator('#screen').wait_for();p2.wait_for_timeout(300)
        ok(p2.evaluate(FUND7K+".length")==1 and p2.evaluate(FUND7K+".reduce((a,r)=>a+r.amount_minor,0)")==7000,f'{tag} after restore+reopen the fund holds 7,000 once')
        ok(p2.evaluate("meta.state.memorial_records.filter(r=>r.pet_id==='pa').length")==1,f'{tag} restored memorial copy still there (nothing lost)')
        p2.evaluate("handleAction('petProfile','pa')");p2.locator('form[data-form=petEdit]').wait_for(timeout=3000);p2.locator('form[data-form=petEdit] button[type=submit]').last.click();p2.wait_for_timeout(500)
        ok(p2.evaluate(FUND7K+".length")==1 and p2.evaluate("meta.state.memorial_records.filter(r=>r.pet_id==='pa').length")==0,f'{tag} retry after restore: regular 1, memorial 0')
        ok(not e2,f'{tag} restore page errors {e2[:2]}');c2.close()
    except Exception as e:ok(False,f'{tag} ZIP half-state crashed: {str(e)[:300]}')
def scenario(p,width,lang):
    tag=f'{width}/{lang}';zh=lang=='zh'
    p.evaluate(SEED)
    if not zh:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');applyChrome();render()")
    open_edit(p);f=p.locator('form[data-form=petEdit]')
    f.locator('[name=stopped_on]').fill('2026-10-01');submit(p)
    box=p.locator('[data-rainbow-confirm]')
    ok(box.count()==1,f'{tag} confirm shown before setting');ok(pet(p) is None,f'{tag} nothing saved before confirm')
    t=box.inner_text() if box.count() else ''
    ok('假小白' in t,f'{tag} confirm names the pet')
    ok(box.locator('.pet-face').count()==1,f'{tag} confirm shows the pet photo/face')
    ok(('之後新增的紀錄會收在紀念紀錄裡，不算進基金' in t) if zh else ('New entries will be kept in Memorial Records and will not count toward the fund.' in t),f'{tag} fund/memorial note {t!r}')
    ok(box.get_by_role('button',name='確認' if zh else 'Confirm').count()==1 and box.get_by_role('button',name='再想想' if zh else 'Not yet').count()==1,f'{tag} 確認／再想想 buttons')
    ok(p.evaluate("document.activeElement?.id")=='rainbow-confirm-title',f'{tag} focus moves to the question')
    bb=box.bounding_box() or {'x':-1,'width':9999}
    ok(bb['x']>=0 and bb['x']+bb['width']<=width,f'{tag} confirm fits the screen {bb}')
    hs=[b['height'] for b in [x.bounding_box() for x in box.locator('button').all()] if b];ok(hs and min(hs)>=44,f'{tag} buttons >=44px {hs}')
    ok(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),f'{tag} no horizontal scroll')
    box.get_by_role('button',name='再想想' if zh else 'Not yet').click();p.wait_for_timeout(150)
    ok(p.locator('[data-rainbow-confirm]').count()==0 and pet(p) is None and f.count()==1,f'{tag} 再想想 keeps form, saves nothing')
    submit(p);p.locator('[data-rainbow-confirm]').get_by_role('button',name='確認' if zh else 'Confirm').click();p.wait_for_timeout(500)
    ok(pet(p)=='2026-10-01',f'{tag} confirm saves the date')
    cond=p.locator('[data-rainbow-condolence]');ct=cond.inner_text() if cond.count() else ''
    ok(cond.count()==1,f'{tag} thank-you message shown')
    ok(('謝謝你一直這麼用心照顧 假小白。' in ct and '假小白 的紀錄都好好留著，想念的時候隨時可以回來看看。' in ct) if zh else ('Thank you for taking such loving care of 假小白.' in ct and 'The records for 假小白 are all kept safe here — come back and look through them whenever you miss them.' in ct),f'{tag} thank-you + companionship lines {ct!r}')
    ok(not any(w in ct.lower() for w in FORBID),f'{tag} no forbidden words in message')
    p.evaluate("document.querySelector('[data-rainbow-condolence] [data-action=close]')?.click()");p.wait_for_timeout(150)
    # records after the passing date go to memorial records
    for t,v in [('diary_entries',{'occurred_on':'2026-10-05','mood':'calm','note':'假的想念'}),('fund_transactions',{'kind':'expense','amount_minor':5000,'note':'假花費','occurred_on':'2026-10-06'})]:
        r=p.evaluate(W,[t,{'pet_id':'pa',**v}]);ok(r.get('memorial'),f'{tag} {t} after passing -> memorial {r}')
    mem,dia,fund=n(p,'memorial_records'),n(p,'diary_entries'),n(p,'fund_transactions')
    ok(mem==2,f'{tag} two memorial rows {mem}')
    # cancel: label, second confirmation, 再想想 keeps the date
    open_edit(p);btn=p.locator('form[data-form=petEdit] [data-action=clearRainbowDate]')
    lbl=btn.inner_text() if btn.count() else ''
    ok(lbl.strip()==('取消彩虹毛孩設定' if zh else 'Remove from memorial mode'),f'{tag} cancel label {lbl!r}')
    ok(not any(w in p.locator('form[data-form=petEdit]').inner_text().lower() for w in FORBID),f'{tag} no revive wording in pet form')
    btn.click();p.wait_for_timeout(150);box=p.locator('[data-rainbow-confirm]');t=box.inner_text() if box.count() else ''
    ok(box.count()==1 and ('不會刪除任何資料' in t if zh else 'Nothing is deleted' in t),f'{tag} cancel asks again {t!r}')
    ok(p.locator('form[data-form=petEdit] [name=stopped_on]').input_value()=='2026-10-01',f'{tag} date untouched while asking')
    box.get_by_role('button',name='再想想' if zh else 'Not yet').click();p.wait_for_timeout(150)
    ok(p.locator('form[data-form=petEdit] [name=stopped_on]').input_value()=='2026-10-01' and pet(p)=='2026-10-01',f'{tag} 再想想 keeps rainbow setting')
    btn.click();p.wait_for_timeout(100);p.locator('[data-rainbow-confirm]').get_by_role('button',name='確認' if zh else 'Confirm').click();p.wait_for_timeout(600)
    ok(pet(p) is None,f'{tag} cancel clears the date')
    ok(n(p,'memorial_records')==0,f'{tag} memorial rows moved out')
    ok(n(p,'diary_entries')==dia+1 and n(p,'fund_transactions')==fund+1,f'{tag} rows back in their own tables')
    ok(p.evaluate("meta.state.diary_entries.some(r=>r.pet_id==='pa'&&r.note==='假的想念'&&r.occurred_on==='2026-10-05')"),f'{tag} moved diary keeps its content and date')
    ok(p.evaluate("meta.state.fund_transactions.some(r=>r.pet_id==='pa'&&r.amount_minor===5000&&r.occurred_on==='2026-10-06')"),f'{tag} moved expense keeps amount and date')
    ok(p.evaluate("meta.state.diary_entries.some(r=>r.id==='d0')"),f'{tag} older record untouched')
    toast=p.evaluate("document.querySelector('#toast')?.textContent||''")
    ok(('2 筆紀念紀錄已搬回一般紀錄' in toast) if zh else ('2 memorial records moved back' in toast),f'{tag} toast reports move {toast!r}')
    ok(p.locator('[data-memorial-records]').count()==0,f'{tag} no memorial list after cancel')
    # clearing the date by hand still asks
    open_edit(p);p.locator('form[data-form=petEdit] [name=stopped_on]').fill('2026-10-01');submit(p);p.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();p.wait_for_timeout(500)
    p.evaluate("document.querySelector('[data-rainbow-condolence] [data-action=close]')?.click()");open_edit(p)
    p.locator('form[data-form=petEdit] [name=stopped_on]').fill('');submit(p)
    ok(p.locator('[data-rainbow-confirm]').count()==1 and pet(p)=='2026-10-01',f'{tag} manual clear also asks before saving')
    p.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();p.wait_for_timeout(500);ok(pet(p) is None,f'{tag} manual clear saves after confirm')
    # half success (board 1596): the regular row is written, removing the memorial copy fails; reopen, retry -> still one row
    open_edit(p);p.locator('form[data-form=petEdit] [name=stopped_on]').fill('2026-10-01');submit(p);p.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();p.wait_for_timeout(500)
    p.evaluate("document.querySelector('[data-rainbow-condolence] [data-action=close]')?.click()")
    r=p.evaluate(W,['fund_transactions',{'pet_id':'pa','kind':'expense','amount_minor':7000,'note':'假中斷','occurred_on':'2026-10-07'}]);ok(r.get('memorial'),f'{tag} half-success seed is memorial {r}')
    def total7k():return p.evaluate("meta.state.fund_transactions.filter(r=>r.pet_id==='pa'&&r.amount_minor===7000).reduce((a,r)=>a+r.amount_minor,0)")
    p.evaluate(ARM)
    open_edit(p);p.locator('form[data-form=petEdit] [data-action=clearRainbowDate]').click();p.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();p.wait_for_timeout(600)
    ok(p.evaluate("window.__fired===true"),f'{tag} copy removal failure was injected')
    ok(pet(p) is None and n(p,'memorial_records')==1 and total7k()==7000,f'{tag} half success: memorial 1, regular 7000 ({n(p,"memorial_records")}, {total7k()})')
    toast=p.evaluate("document.querySelector('#toast')?.textContent||''");ok(('1 筆仍留在紀念紀錄' in toast) if zh else ('1 still kept as memorial' in toast),f'{tag} warning names the leftover {toast!r}')
    p.reload();p.locator('#screen').wait_for();p.wait_for_timeout(300)
    if not zh:p.evaluate("applyChrome();render()")
    ok(n(p,'memorial_records')==1 and total7k()==7000,f'{tag} after reopen: still memorial 1, regular 7000')
    p.evaluate("meta.tab='diary';render()");ok(p.locator('[data-memorial-records] [data-memorial-id]').count()==1,f'{tag} leftover stays visible after reopen (memories tab)')
    if width==390 and zh:zip_half_state(p,tag)
    open_edit(p);submit(p);p.wait_for_timeout(300)
    ok(n(p,'memorial_records')==0 and total7k()==7000 and p.evaluate("meta.state.fund_transactions.filter(r=>r.amount_minor===7000).length")==1,f'{tag} retry: one row, total 7000 not 14000 ({total7k()})')
    snap=p.evaluate("JSON.stringify([meta.state.pets.find(x=>x.id==='pa').profile_details,meta.state.diary_entries.length,meta.state.memorial_records.length])")
    p.reload();p.locator('#screen').wait_for();p.wait_for_timeout(300)
    ok(p.evaluate("JSON.stringify([meta.state.pets.find(x=>x.id==='pa').profile_details,meta.state.diary_entries.length,meta.state.memorial_records.length])")==snap,f'{tag} survives reload')
with tempfile.TemporaryDirectory() as td:
    temp=Path(td)
    for name in ['index.html','app.js','style.css','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/name,temp/name)
    (temp/'app.js').write_text((ROOT/'app.js').read_text()+"\nObject.assign(window,{meta,write,afterWrite,saveGuest,render,applyChrome,appearanceScope,handleAction});\n")
    shutil.copytree(ROOT/'icons',temp/'icons');(temp/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(temp)));Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/index.html';URL=url;TEMP=td
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox']);BROWSER=browser
        for width in (320,390):
            for lang in ('zh','en'):
                c=browser.new_context(viewport={'width':width,'height':780},timezone_id='Asia/Taipei',accept_downloads=True);p=c.new_page()
                p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
                p.goto(url);p.locator('#screen').wait_for();p.wait_for_timeout(300)
                try:scenario(p,width,lang)
                except Exception as e:ok(False,f'{width}/{lang} scenario aborted: {str(e)[:200]}')
                ok(not errs,f'{width}/{lang} page errors {errs[:2]}');c.close()
        browser.close()
    server.shutdown()
print(f'R45b rainbow confirm: {passed[0]} passed, {len(fails)} failed');sys.exit(1 if fails else 0)
