"""Real CSV download: dose metadata, legacy blanks, injection and preview CAS.
Synthetic records only; English copy never rewrites stored Chinese content.
"""
from pathlib import Path
import os,shutil,csv,io
from playwright.sync_api import sync_playwright,expect
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},accept_downloads=True)
    p.set_content((R/'index.html').read_text());p.add_style_tag(content=(R/'style.css').read_text())
    p.evaluate("""()=>{window.PAWDAYS_CONFIG={};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
    p.add_script_tag(content=(R/'app.js').read_text())
    p.evaluate("""()=>{meta.state.pets=[{id:'csv-pet',name:'中文名字',species:'cat',joined_on:'2026-01-01'},{id:'csv-other',name:'另一隻',species:'dog'}];meta.currentPet='csv-pet';meta.state.medication_logs=[
    {id:'actual',pet_id:'csv-pet',medication_id:'m',dose_on:'2026-11-03',dose_time:'23:30',status:'taken',given_at:'2026-11-04T00:15:00+08:00',created_at:'2026-11-04T01:00:00+08:00',note:'=SUM(1,2)\\n中文備註'},
    {id:'legacy',pet_id:'csv-pet',medication_id:'m',dose_on:'2026-11-02',dose_time:'08:00',status:'taken',created_at:'2026-11-02T01:00:00Z'},
    {id:'skipped',pet_id:'csv-pet',medication_id:'m',dose_on:'2026-11-03',dose_time:'08:00',status:'skipped',given_at:null,note:'飼主略過'},
    {id:'private',pet_id:'csv-other',medication_id:'n',dose_on:'2026-11-03',status:'taken',note:'不得匯出'}];saveGuest();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render();csvExportModal('medication_logs')}""")
    f=p.locator('.modal');expect(f.locator('h3')).to_have_text('Export CSV for this pet')
    expect(f.locator('[data-csv-preview]')).to_contain_text('Medication administration · 3 records')
    expect(f).to_contain_text('中文名字');expect(f).to_contain_text('中文備註')
    assert f.locator('.close').get_attribute('aria-label')=='Close'
    for width in [320,390,430]:
        p.set_viewport_size({'width':width,'height':844});assert f.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
    with p.expect_download() as d:f.locator('[data-action=csvDownload]').click()
    raw=Path(d.value.path()).read_bytes();assert raw.startswith(b'\xef\xbb\xbf')
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))));assert len(rows)==3
    assert rows[0]['given_at']=='2026-11-04T00:15:00+08:00' and rows[0]['dose_time']=='23:30'
    assert rows[0]['created_at']=='2026-11-04T01:00:00+08:00' and rows[0]['note']=="'=SUM(1,2)\n中文備註"
    assert rows[1]['given_at']=='' and rows[2]['given_at']==''
    assert '不得匯出' not in raw.decode('utf-8-sig')
    p.evaluate("meta.state.medication_logs[0].given_at='2026-11-04T00:16:00+08:00'")
    expect_error=p.evaluate("()=>{try{checkedCsvSheet();return ''}catch(e){return e.message}}")
    assert expect_error=='Records have changed. Review a new CSV preview.'
    p.evaluate("csvExportModal('medication_logs');meta.state.medication_logs[0].note='新備註'")
    assert p.evaluate("()=>{try{checkedCsvSheet();return false}catch(e){return e.message.startsWith('Records have changed')}}")
    p.evaluate("close();localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');csvExportModal('medication_logs')")
    expect(p.locator('.modal h3')).to_have_text('匯出 CSV（目前毛孩）')
    # Pending home medication and care use the same corner radius; done remains green.
    p.evaluate("""()=>{close();document.querySelector('#screen').innerHTML='<button id="shape-dose" class="mini-button dose-check">待吃藥</button><button id="shape-care" class="mini-button routine-check">待梳毛</button>'}""")
    assert p.locator('#shape-dose').evaluate('(e)=>getComputedStyle(e).borderRadius')==p.locator('#shape-care').evaluate('(e)=>getComputedStyle(e).borderRadius')
    assert p.evaluate("meta.state.medication_logs[1].given_at===undefined")
    b.close()
print('PASS dose CSV actual/creation timestamps, legacy blanks, private scope, formula-safe download, English/Chinese copy, stale actual-time/note guards and consistent corners')
