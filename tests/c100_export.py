"""C100-041..050 (#31): data export acceptance (cross-check with Codex; verify only, backup.js and CSV code untouched).
Real local origin (real IndexedDB, real downloads), 390px. Fake records with quotes, commas, line breaks, blanks, zero,
formula-like text and Traditional Chinese are exported as CSV and read back with Python's csv module; the document
inventory CSV is checked for a BOM; a full ZIP is restored into a second empty browser profile (counts, photo bytes and
links); restoring into a profile that already has records is refused and changes nothing."""
from pathlib import Path
import os, shutil, tempfile, sys, base64, csv, io, zipfile, json
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
PDF=b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'
fails=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
QUOTE='他說："好吃"，還有,半形逗號'
LINES='第一行\n第二行'
FORMULAS=['=SUM(A1:A3)','+886912345','-3 片','@備註','\t=1+1']
SEED="""q=>{const d=currentPet(),t='2026-11-30T03:00:00.000Z';
 const di=(id,note)=>({id,pet_id:d.id,occurred_on:'2026-11-30',mood:'happy',note,created_at:t});
 meta.state.diary_entries.push(di('dq',q.quote),di('dl',q.lines),di('de',''),...q.formulas.map((f,i)=>di('df'+i,f)));
 const ob=(id,o,amount)=>({id,pet_id:d.id,kind:'water',status:'unobserved',occurred_at:t,occurred_on:'2026-11-30',utc_offset_minutes:o,amount,unit:amount==null?null:'mL',event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t});
 meta.state.health_observations.push(ob('oz',0,null),ob('o8',480,null));
 meta.state.fund_transactions.push({id:'fq',pet_id:d.id,kind:'expense',amount_minor:12000,currency:'TWD',occurred_on:'2026-11-30',category:'醫療',note:q.quote,created_at:t});
 saveGuest();meta.tab='home';render()}"""
def read_csv(raw):
    txt=raw.decode('utf-8-sig');return list(csv.reader(io.StringIO(txt,newline='')))
def csv_download(p,label):
    p.evaluate("close&&close()");p.evaluate("handleAction('csvExport')");p.wait_for_timeout(200);m=p.locator('.modal').last
    m.locator('select[data-csv-table]').select_option(label=label);m.locator('[data-action=csvReview]').click();p.wait_for_timeout(250)
    btn=p.locator('.modal').last.locator('[data-action=csvDownload]')
    if not btn.count():return None
    with p.expect_download() as dl:btn.click()
    raw=open(dl.value.path(),'rb').read();p.evaluate('close()');p.wait_for_timeout(100);return raw
def browser(pw):
    return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
COUNT="()=>Object.fromEntries(TABLES.map(t=>[t,meta.state[t].length]))"
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']:shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
      with sync_playwright() as pw:
        b=browser(pw)
        def page():
            ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',accept_downloads=True)
            p=ctx.new_page();p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
            p.goto(url);p.wait_for_function('typeof meta==="object"');return p,errs
        p,errs=page()
        p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button[type=submit]').click()
        p.wait_for_function('meta.state.pets.length===1')
        p.evaluate(SEED,{'quote':QUOTE,'lines':LINES,'formulas':FORMULAS});p.wait_for_timeout(200)
        # a diary entry with a real photo (IndexedDB) and a document, both through the real forms
        p.evaluate("meta.tab='diary';render()");p.wait_for_timeout(200);p.locator('[data-action=addDiary]').first.click()
        p.locator('form[data-form=diary] [name=note]').fill('假照片日記');p.locator('form[data-form=diary] [name=photo]').set_input_files({'name':'a.png','mimeType':'image/png','buffer':PNG})
        p.locator('form[data-form=diary] button:not([type=button])').last.click();p.wait_for_timeout(600)
        p.evaluate("close&&close();handleAction('docAdd')");p.wait_for_timeout(200);f=p.locator('form[data-form=docAdd]')
        f.locator('[name=doc_file]').set_input_files({'name':'假疫苗,證明.pdf','mimeType':'application/pdf','buffer':PDF});f.locator('[name=doc_category]').select_option(index=1);f.locator('[name=doc_title]').fill('假疫苗 "第一劑"')
        f.locator('button[type=submit]').click();p.wait_for_timeout(500)
        before=p.evaluate(COUNT)
        ok(before['media_assets']==1 and before['diary_entries']==len(FORMULAS)+4,f'seed: fake records, 1 photo and 1 document in place {before}')
        # 041/043..047 main CSV: diary and fund
        raw=csv_download(p,'日記');rows=read_csv(raw) if raw else []
        ok(raw is not None and raw.startswith(b'\xef\xbb\xbf'),'041 diary CSV starts with a UTF-8 BOM')
        head=rows[0] if rows else [];notes=[r[head.index('note')] for r in rows[1:]] if 'note' in head else []
        ok(any('假照片日記'==n for n in notes) and QUOTE in notes,f'043 Traditional Chinese reads back unchanged (header {head})')
        ok(head[-1]=='pet_name' and all(row[-1]=='假犬阿福' for row in rows[1:]),'043 diary rows include the selected pet name as the final column')
        ok(QUOTE in notes and all(len(r)==len(head) for r in rows),f'044 quotes and commas stay inside one cell; every row has {len(head)} columns')
        ok(LINES in notes and len(rows)-1==before['diary_entries'],f'045 a line break stays inside its cell; {len(rows)-1} data rows for {before["diary_entries"]} entries')
        ok('' in notes and not any(n in ('null','undefined','None') for n in notes),'046 an empty note is an empty cell, not null／undefined')
        guarded={f:("'"+f) in notes for f in FORMULAS}
        ok(all(guarded.values()),f'047 formula-like text is written with a leading apostrophe so Excel does not run it {guarded}')
        raw=csv_download(p,'日常觀察');rows=read_csv(raw) if raw else []
        h=rows[0] if rows else []
        if 'utc_offset_minutes' in h and 'amount' in h:
            vals={r[h.index('id')]:(r[h.index('utc_offset_minutes')],r[h.index('amount')]) for r in rows[1:]} if 'id' in h else {}
            ok(vals.get('oz')==('0','') and vals.get('o8')==('480',''),f'046 zero stays 0 and a missing amount stays blank {vals}')
        else:ok(False,f'046 observation CSV has utc_offset_minutes and amount columns {h}')
        raw=csv_download(p,'基金流水帳');rows=read_csv(raw) if raw else []
        ok(raw is not None and raw.startswith(b'\xef\xbb\xbf') and any(QUOTE in r for r in rows),'041/044 fund CSV: BOM, quote and comma note intact')
        # 042 document inventory CSV
        p.evaluate("close&&close();handleAction('petDocuments')");p.wait_for_timeout(250)
        p.locator('.modal [data-docb-action=open]').first.click();p.wait_for_timeout(300)
        p.locator('.modal [data-docb-action=export][data-docb-kind=csv]').first.click();p.wait_for_timeout(300)
        link=p.locator('.modal [data-docb-download]')
        if link.count():
            with p.expect_download() as dl:link.first.click()
            raw=open(dl.value.path(),'rb').read();rows=read_csv(raw)
            ok(raw.startswith(b'\xef\xbb\xbf'),'042 document inventory CSV starts with a BOM')
            ok(any('假疫苗 "第一劑"' in r for r in rows) and any('假疫苗,證明.pdf' in r for r in rows),f'042 inventory keeps the title with quotes and the file name with a comma {rows[1:2]}')
        else:ok(False,'042 document inventory offers a CSV download')
        # 048 full ZIP → empty second profile: same counts
        p.evaluate("close&&close()");p.locator('#account-btn').click();p.locator('[data-action=exportFull]').click();p.locator('.backup-save-link').wait_for(timeout=15000)
        with p.expect_download(timeout=15000) as dl:p.locator('.backup-save-link').click()
        archive=open(dl.value.path(),'rb').read();names=zipfile.ZipFile(io.BytesIO(archive)).namelist()
        ok(any(n.endswith('.png') for n in names) and any(n.endswith('.pdf') for n in names),f'048 the ZIP holds the photo and the document file {names}')
        q,errs2=page();errs+=errs2
        q.locator('#account-btn').click();q.locator('[data-action=restoreGuest]').click();rf=q.locator('form[data-form=restoreGuest]')
        rf.locator('[name=archive]').set_input_files({'name':'backup.zip','mimeType':'application/zip','buffer':archive})
        if rf.locator('[name=accept]').count():rf.locator('[name=accept]').check()
        rf.locator('button[type=submit]').click();q.wait_for_function('meta.state.pets.length===1',timeout=15000);q.wait_for_timeout(400)
        after=q.evaluate(COUNT)
        ok(after==before,f'048 restored counts match table by table {[(k,before[k],after.get(k)) for k in before if before[k]!=after.get(k)]}')
        # 049 attachments: the photo is linked to the same diary entry and the bytes are identical
        link=q.evaluate("""async()=>{const m=meta.state.media_assets[0],d=meta.state.diary_entries.find(e=>e.note==='假照片日記');const blob=await idbGet(m.id);return {linked:!!d&&(m.diary_entry_id===d.id||d.media_asset_id===m.id||JSON.stringify(d).includes(m.id)||JSON.stringify(m).includes(d.id)),bytes:blob?Array.from(new Uint8Array(await blob.arrayBuffer())):null}}""")
        ok(link['linked'],'049 the restored photo is still attached to 假照片日記')
        ok(link['bytes'] is not None and bytes(link['bytes'])==PNG,'049 photo bytes are identical after restore')
        dq=q.evaluate("(()=>{try{return JSON.parse(localStorage.getItem(DOC_KEY)||'{}').docs||[]}catch{return []}})().map(d=>d.title+'|'+(d.filename||d.name||''))")
        ok(len(dq)==1 and '假疫苗 "第一劑"' in dq[0],f'049 the document comes back with its title {dq}')
        notes=q.evaluate("meta.state.diary_entries.map(e=>e.note)")
        ok(QUOTE in notes and LINES in notes and all(f in notes for f in FORMULAS),'049 restored notes keep quotes, line breaks and formula-like text exactly (no apostrophe added)')
        # 050 a profile with records refuses a restore and keeps its data
        q.evaluate("close&&close()");q.locator('#account-btn').click();q.locator('[data-action=restoreGuest]').click();q.wait_for_timeout(200)
        mt=q.locator('.modal').last.inner_text()
        ok('目前已有本機資料' in mt and q.locator('form[data-form=restoreGuest]').count()==0,'050 a profile with records gets 「目前已有本機資料」 and no restore form')
        res=q.evaluate("""async a=>{try{await restoreGuestArchive(new File([new Uint8Array(a)],'b.zip',{type:'application/zip'}));return 'restored'}catch(e){return e.message}}""",list(archive))
        ok(res!='restored' and q.evaluate(COUNT)==after,f'050 calling restore directly is refused too, nothing changes ({res[:40]})')
        p.evaluate("close&&close()");p.locator('#account-btn').click();p.locator('[data-action=restoreGuest]').click();p.wait_for_timeout(200)
        ok('目前已有本機資料' in p.locator('.modal').last.inner_text() and p.evaluate(COUNT)==before,'050 the original profile is also protected')
        over=p.evaluate("document.documentElement.scrollWidth>innerWidth")
        ok(not over,'390px: no sideways scroll on the restore sheet')
        ok(not errs,f'no page errors {errs[:2]}')
        b.close()
    finally:srv.shutdown()
print('C100 export:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
