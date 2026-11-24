"""PD-22-08: export, full backup, backup check, restore and deletion are never behind a plan/upgrade sheet,
even when the free pet limit is reached. PD-20-10: full drill export -> clear -> restore -> compare every table
and photo byte. Mocked local storage only; never contacts Supabase."""
from pathlib import Path
import base64, json, os, shutil, tempfile
from playwright.sync_api import sync_playwright, expect


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text();BACKUP=(ROOT/'backup.js').read_text()
IMAGE=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
MOCK="""()=>{window.__store={};window.__images=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});window.PAWDAYS_CONFIG={}}"""
STUB="""
 idbPut=async(id,blob)=>window.__images.set(id,blob);
 idbGet=async(id)=>window.__images.get(id);
 idbDelete=async(id)=>window.__images.delete(id);
 photosTransaction=async(photos,method)=>{if(method==='add'){if(photos.some(x=>window.__images.has(x.id)))throw Error('照片 ID 已存在');for(const x of photos)window.__images.set(x.id,x.blob)}else for(const x of photos)window.__images.delete(x.id)};
 window.__snapshot=()=>{const out={};for(const k of TABLES)out[k]=meta.state[k].map(r=>{const c={...r};delete c.owner_id;return c}).sort((a,b)=>String(a.id).localeCompare(String(b.id)));return JSON.stringify(out)};
 window.__imageBytes=async()=>{const out={};for(const [k,v] of window.__images){const b=v instanceof Blob?new Uint8Array(await v.arrayBuffer()):new Uint8Array(v.bytes||v);out[k]=Array.from(b)}return out};
"""
PLAN_WORDS=['會員方案','升級','終身版','付費解鎖']
def mount(page):
    page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate(MOCK);page.add_script_tag(content=BACKUP);page.add_script_tag(content=JS+STUB)
def no_plan_sheet(page,where):
    title=page.evaluate("document.querySelector('.modal h2, .modal h3')?.innerText||''")
    assert not any(w in title for w in PLAN_WORDS),(where,title)
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':390,'height':844},accept_downloads=True,timezone_id='Asia/Taipei')
    errors=[]
    a=ctx.new_page();a.on('pageerror',lambda e:errors.append(str(e)));mount(a)
    # reach the free pet limit with two pets and realistic fake records
    for name in ['麻糬','湯圓']:
        a.evaluate("handleAction('addPet')");a.locator('[name=name]').fill(name);a.locator('form[data-form=pet] button[type=submit]').click()
        a.wait_for_function(f"meta.state.pets.some(p=>p.name==='{name}')")
    pd_nav(a,'diary');a.locator('[data-action=addDiary]').first.click()
    a.locator('form[data-form=diary] [name=note]').fill('演練日記 🐾');a.locator('form[data-form=diary] [name=photo]').set_input_files({'name':'pet.png','mimeType':'image/png','buffer':IMAGE})
    a.locator('form[data-form=diary] button[type=submit]').click();a.wait_for_function('meta.state.media_assets.length===1')
    a.evaluate("""()=>{const p=currentPet(),now=new Date().toISOString();
      meta.state.health_records.push({id:'h1',pet_id:p.id,kind:'weight',occurred_on:'2026-11-01',note:'',weight_kg:5.05,created_at:now,updated_at:now});
      meta.state.medications.push({id:'m1',pet_id:p.id,name:'演練藥',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,start_on:'2026-10-01',dose_times:['08:00'],alarm_offsets:[0],created_at:now});
      meta.state.medication_logs.push({id:'l1',pet_id:p.id,medication_id:'m1',dose_on:addDays(localDate(),-2),dose_time:'08:00',status:'taken',given_at:addDays(localDate(),-2)+'T00:20:00.000Z',note:'拌飯',created_at:now});
      meta.state.health_observations.push({id:'o1',pet_id:p.id,kind:'stool',status:'soft',occurred_at:'2026-11-02T01:00:00.000Z',occurred_on:'2026-11-02',utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'演練觀察',recorded_by:null,revision:1,created_at:now,updated_at:now});
      const src=meta.state.media_assets[0];window.__images.set('obs-photo',window.__images.get(src.id));
      meta.state.media_assets.push({id:'obs-photo',pet_id:p.id,diary_id:null,observation_id:'o1',object_path:'local:obs-photo',mime_type:src.mime_type,size_bytes:src.size_bytes,created_at:now});
      saveGuest();render()}""")
    assert a.evaluate('meta.state.pets.length')==2
    # every data-ownership action stays reachable without a plan sheet
    a.locator('#account-btn').click();no_plan_sheet(a,'account')
    for act in ['export','exportFull','csvExport','verifyBackup','restoreGuest']:
        btn=a.locator(f'.modal [data-action={act}]')
        assert btn.count()>=1,act
        assert not btn.first.is_disabled(),act
    a.locator('.modal [data-action=csvExport]').first.click();no_plan_sheet(a,'csvExport');a.evaluate('close()')
    a.locator('#account-btn').click();a.locator('.modal [data-action=export]').first.click();a.wait_for_timeout(300);no_plan_sheet(a,'export');a.evaluate('close()')
    # full ZIP backup
    a.locator('#account-btn').click();a.locator('[data-action=exportFull]').click();no_plan_sheet(a,'exportFull')
    a.locator('.backup-save-link').wait_for()
    with a.expect_download(timeout=15000) as dl: a.locator('.backup-save-link').click()
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'drill.zip';dl.value.save_as(str(p));archive=p.read_bytes()
    a.evaluate('close()')
    before=a.evaluate('__snapshot()');before_imgs=a.evaluate('__imageBytes()')
    assert len(before_imgs)==2 and all(bytes(v)==IMAGE for v in before_imgs.values())
    # deletion paths are not gated either: delete flow opens a confirmation, never a plan sheet
    a.evaluate("handleAction('deletePetStart',currentPet().id)");no_plan_sheet(a,'deletePetStart')
    assert a.locator('.modal').count()==1;a.evaluate('close()')
    # clear: a brand-new empty device (fresh page, empty storage)
    b=ctx.new_page();b.on('pageerror',lambda e:errors.append(str(e)));mount(b)
    assert b.evaluate('meta.state.pets.length')==0
    b.locator('#account-btn').click();b.locator('[data-action=verifyBackup]').click()
    f=b.locator('form[data-form=verifyBackup]');f.locator('[name=archive]').set_input_files({'name':'drill.zip','mimeType':'application/zip','buffer':archive})
    f.locator('button[type=submit]').click();expect(b.get_by_text('備份檔案檢查通過',exact=True)).to_be_visible()
    assert b.evaluate('meta.state.pets.length')==0,'verification must not import'
    b.evaluate('close()')
    b.locator('#account-btn').click();b.locator('[data-action=restoreGuest]').click();no_plan_sheet(b,'restoreGuest')
    f=b.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files({'name':'drill.zip','mimeType':'application/zip','buffer':archive})
    f.locator('[name=accept]').check();f.locator('button[type=submit]').click()
    b.wait_for_function('meta.state.pets.length===2')
    after=b.evaluate('__snapshot()');after_imgs=b.evaluate('__imageBytes()')
    bj,aj=json.loads(before),json.loads(after)
    for k in bj: assert bj[k]==aj[k],(k,bj[k][:2],aj[k][:2])
    assert before_imgs==after_imgs
    assert b.evaluate("meta.state.media_assets.find(m=>m.id==='obs-photo').observation_id")=='o1','observation photo link survives restore'
    # restored data is usable: the restored dose detail still shows the actual time and note
    b.evaluate("meta.currentPet=meta.state.medications[0].pet_id;meta.tab='health';render();handleAction('medDoseHistory','m1')")
    t=b.locator('.modal').inner_text();assert '實際給藥' in t and '拌飯' in t,t
    assert not errors,errors
    browser.close()
print('PASS: export/CSV/full ZIP/backup check/restore/delete never show a plan sheet at the pet limit; export -> clear -> restore matches every table and photo byte')
