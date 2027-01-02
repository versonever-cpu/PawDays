"""PD-16 CSV: preview, pet isolation, iPhone sharing, download, injection and stale snapshots.
All rows are synthetic and the browser never contacts a real backend.
"""
from pathlib import Path
import csv
import io
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content((ROOT/'index.html').read_text())
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {
       window.PAWDAYS_CONFIG={};window.__store={};window.__shared=[];
       Object.defineProperty(window,'localStorage',{value:{
         getItem:k=>window.__store[k]??null,
         setItem:(k,v)=>window.__store[k]=v,
         removeItem:k=>delete window.__store[k]
       }});
       Object.defineProperty(navigator,'share',{configurable:true,value:async value=>{
         window.__shared.push({name:value.files?.[0]?.name, size:value.files?.[0]?.size});
       }});
       Object.defineProperty(navigator,'canShare',{configurable:true,value:()=>true});
    }""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('CSV 測試貓')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""() => {
       const pet=currentPet();
       meta.state.pets.push({...pet,id:'other-csv-pet',name:'別人的毛孩'});
       meta.state.diary_entries.push({
         id:'csv-1',pet_id:pet.id,occurred_on:'2026-10-30',mood:'happy',
         note:'=HYPERLINK("https://malicious.invalid")\\n第二行,"雙引號"'
       },{
         id:'csv-2',pet_id:pet.id,occurred_on:'2026-10-29',mood:'calm',
         note:'中文測試，跨行內容'
       },{
         id:'other-csv-1',pet_id:'other-csv-pet',occurred_on:'2026-10-30',
         mood:'happy',note:'不准洩漏的秘密'
       });
       render();
    }""")
    page.locator('#account-btn').click()
    page.locator('[data-action=csvExport]').click()
    sheet=page.locator('.modal')
    assert sheet.locator('[data-action=csvDownload]').count()==0
    sheet.locator('[data-csv-table]').select_option('diary_entries')
    # A select change is not consent: user must review snapshot explicitly.
    assert sheet.locator('[data-action=csvDownload]').count()==0
    sheet.locator('[data-action=csvReview]').click()
    assert '日記 · 2 筆' in sheet.locator('[data-csv-preview]').inner_text()
    assert '不准洩漏的秘密' not in sheet.inner_text()
    assert sheet.locator('[data-action=csvShare]').count()==1
    with page.expect_download(timeout=15000) as outcome:
        sheet.locator('[data-action=csvDownload]').click()
    payload=Path(outcome.value.path()).read_bytes()
    assert payload.startswith(b'\xef\xbb\xbf'),payload[:8]
    text=payload.decode('utf-8-sig')
    assert 'csv-1' in text and 'csv-2' in text
    assert " '=HYPERLINK" not in text
    assert "'=HYPERLINK" in text
    assert 'malicious.invalid' in text
    assert '""雙引號""' in text
    assert '不准洩漏的秘密' not in text
    assert '\r\n' in text
    reader=csv.DictReader(io.StringIO(text,newline=''))
    assert reader.fieldnames==['id','pet_id','occurred_on','mood','note','created_at','pet_name']
    assert {row['pet_name'] for row in reader}=={'CSV 測試貓'}
    sheet.locator('[data-action=csvShare]').click()
    page.wait_for_function('window.__shared.length===1')
    assert page.evaluate('window.__shared[0].name').endswith('.csv')
    # Data changes after consent invalidate the prior preview.
    page.evaluate("""() => {meta.state.diary_entries.push({
      id:'csv-new',pet_id:currentPet().id,occurred_on:'2026-10-30',note:'new',mood:'happy'
    })}""")
    assert page.evaluate("""() => {try{checkedCsvSheet();return false}catch(e){return e.message.includes('已變更')}}""")
    sheet.locator('[data-action=csvReview]').click()
    page.evaluate("""() => {currentPet().name='=1+1，改名'}""")
    assert page.evaluate("""() => {try{checkedCsvSheet();return false}catch(e){return e.message.includes('已變更')}}""")
    sheet.locator('[data-action=csvReview]').click()
    with page.expect_download(timeout=15000) as renamed:
        sheet.locator('[data-action=csvDownload]').click()
    renamed_csv=Path(renamed.value.path()).read_bytes().decode('utf-8-sig')
    assert {row['pet_name'] for row in csv.DictReader(io.StringIO(renamed_csv,newline=''))}=={"'=1+1，改名"}
    # Do not carry a download snapshot across pets.
    page.evaluate("""() => {meta.currentPet='other-csv-pet'}""")
    assert page.evaluate("""() => {try{checkedCsvSheet();return false}catch(e){return e.message.includes('帳號或毛孩')}}""")
    # English only changes what the page says: same file name, same columns, and the owner's own words (British spelling too) untouched
    def export(lang):
        page.evaluate("""l=>{close();localStorage.setItem('pawdays-locale:'+appearanceScope(),l);
          meta.state.diary_entries=[{id:'csv-words',pet_id:currentPet().id,occurred_on:'2026-10-30',mood:'happy',note:'My favourite diary'}];render()}""",lang)
        page.locator('#account-btn').click();page.locator('[data-action=csvExport]').click()
        sheet=page.locator('.modal');table=sheet.locator('[data-csv-table]');table.select_option('diary_entries')
        shown=table.locator('option:checked').inner_text();sheet.locator('[data-action=csvReview]').click()
        with page.expect_download(timeout=15000) as d: sheet.locator('[data-action=csvDownload]').click()
        return shown,d.value.suggested_filename,Path(d.value.path()).read_bytes()
    zh,en=export('zh'),export('en')
    assert zh[0]=='日記' and en[0]=='Journal',(zh[0],en[0])
    assert zh[1]==en[1] and zh[1].endswith('.csv'),(zh[1],en[1])
    assert zh[2]==en[2] and b'My favourite diary' in en[2],(zh[2],en[2])
    print('PASS English journal export:',en[1])
    assert not errors,errors
    browser.close()
print('PASS: UTF-8 CSV with pet name, BOM, formula protection, mobile share and stale preview rejection')
