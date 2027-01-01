"""M4 r2 medication amount: new 0/negative amounts are blocked; an unchanged legacy amount is kept as-is
and flagged, including amounts with line breaks from imports or old data (text inputs drop line breaks)."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WARN='原份量格式需核對。若不更改份量，會保留原紀錄。'
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-17T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('藥狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    legacy={'z':'0','neg':'-2','sp':' 0 ','nl':'1 顆\n早上','nlbad':'0\n','crlf':'早 1 顆\r\n晚 0.5 顆','fix':'-5','nl0':'1 顆\n晚上'}
    page.evaluate("""legacy=>{const p=currentPet(),b={pet_id:p.id,instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,alarm_offsets:[0],dose_times:['08:00'],start_on:'2026-12-01',created_at:new Date().toISOString()};
     for(const [id,dose] of Object.entries(legacy))meta.state.medications.push({...b,id,name:'藥'+id,dose});saveGuest();meta.tab='health';render()}""",legacy)
    def med(i):return page.evaluate("id=>meta.state.medications.find(m=>m.id===id)",i)
    def edit(i,dose=None,note=None):
        page.evaluate("id=>{document.querySelector('.modal-backdrop,.sheet')?.remove?.();meta.tab='health';render()}",i)
        page.evaluate("id=>handleAction('editMedication',id)",i);page.wait_for_timeout(120)
        f=page.locator('form[data-form=medicationEdit]');assert f.count()==1,i
        warn=WARN in page.locator('.modal').inner_text()
        if dose is not None:f.locator('[name=dose]').fill(dose)
        if note is not None:f.locator('[name=instructions]').fill(note)
        page.evaluate("()=>{const t=document.getElementById('toast');t.textContent=''}")
        f.locator('button:not([type=button])').last.click();page.wait_for_timeout(200)
        return warn,page.locator('#toast').inner_text()
    ok=0
    # unchanged legacy amounts: warning shown, instruction-only edit saves, amount kept byte-for-byte
    for i,d in legacy.items():
        if i in ('fix','nl0'):continue
        warn,msg=edit(i,note='飯後')
        m=med(i);assert warn,(i,'no warning');assert m['dose']==d and m['instructions']=='飯後',(i,m['dose'],msg);ok+=1
    # changed values are validated again
    warn,msg=edit('fix',dose='-3');assert med('fix')['dose']=='-5' and msg,('neg change must block',msg);ok+=1
    warn,msg=edit('fix',dose='1 顆');assert med('fix')['dose']=='1 顆',msg;ok+=1
    warn,msg=edit('nl0',dose='0');assert med('nl0')['dose']=='1 顆\n晚上' and msg,('0 must block',msg);ok+=1
    warn,msg=edit('nl0',dose='-1');assert med('nl0')['dose']=='1 顆\n晚上' and msg,('-1 must block',msg);ok+=1
    warn,msg=edit('nl0',dose='');assert med('nl0')['dose']=='',msg;ok+=1
    # new medication: 0 and negative blocked, normal amount saved
    def add(dose):
        n=len(page.evaluate('meta.state.medications'))
        page.evaluate("()=>handleAction('addMedication')");page.wait_for_timeout(120)
        f=page.locator('form[data-form=medication]');f.locator('[name=name]').fill('新藥'+dose);f.locator('[name=dose]').fill(dose)
        f.locator('button:not([type=button])').last.click();page.wait_for_timeout(200)
        page.evaluate("()=>{document.querySelectorAll('.modal-backdrop').forEach(x=>x.remove())}")
        return len(page.evaluate('meta.state.medications'))-n
    assert add('0')==0;assert add('-1')==0;assert add('1 顆')==1;ok+=3
    # reload from storage: kept values survive
    raw=next(v for v in page.evaluate('Object.values(window.__store)') if '藥nl' in v)
    def walk(o):
        if isinstance(o,dict):
            if o.get('name','').startswith('藥') and 'dose' in o:yield o
            for v in o.values():yield from walk(v)
        elif isinstance(o,list):
            for v in o:yield from walk(v)
    rows={m['id']:m['dose'] for m in walk(json.loads(raw))}
    assert rows['nl']=='1 顆\n早上' and rows['crlf']=='早 1 顆\r\n晚 0.5 顆' and rows['nlbad']=='0\n',rows;ok+=1
    assert not errors,errors
    browser.close()
print(f'PASS: legacy medication amounts kept unchanged (incl. line breaks), changed and new 0/negative blocked ({ok} checks)')
