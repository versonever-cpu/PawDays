"""Simulated cloud commits: explicit save intent, refreshed values, no duplicate save or stale reminder."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BOOT = """() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});
}"""
HARNESS = """
window.__tables=Object.fromEntries(TABLES.map(t=>[t,[]]));
window.__tables.pets=[{id:'p1',owner_id:'owner-a',name:'雲端測試狗',species:'dog',joined_on:'2025-01-01',fund_target_minor:0}];
window.__writes=[];window.__calendar=[];window.__launch=[];window.__refreshError=false;window.__holdWrite=false;window.__releaseWrite=null;
const result=(table,values,id)=>async()=>{
 window.__writes.push({table,values,id});
 if(window.__holdWrite)await new Promise(resolve=>window.__releaseWrite=resolve);
 if(table==='pets'&&window.__failAvatarWrite)return {data:null,error:{message:'simulated avatar update failure'}};
 let row=id?window.__tables[table].find(r=>r.id===id):null;
 if(row)Object.assign(row,values);else{row={id:'new-'+window.__writes.length,...values};window.__tables[table].push(row)}
 return {data:{...row},error:null};
};
window.__client={from:table=>({
 select:()=>({limit:async()=>({data:[],error:null}),order:()=>({range:async(a,b)=>window.__refreshError?{data:null,error:{message:'offline refresh'}}:{data:window.__tables[table].slice(a,b+1),error:null}})}),
 insert:values=>({select:()=>({single:result(table,values)})}),
 update:values=>({eq:(column,id)=>({select:()=>({single:result(table,values,id)})})})
})};
getClient=async()=>window.__client;
calendarRouteReady=async()=>true;launchCalendarDraft=href=>window.__launch.push(href);
prepareCalendarDraft=async payload=>{if(window.__failCalendar)throw Error('simulated calendar preparation failure');window.__calendar.push(payload);return '00000000-0000-4000-8000-000000000001'};
window.__guestCount=()=>meta.state.pets.length;
window.__startAvatar=async()=>{
 const canvas=document.createElement('canvas');canvas.width=400;canvas.height=800;
 canvas.getContext('2d').fillRect(0,0,400,800);
 const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
 await beginAvatarCrop(new File([blob],'fake.png',{type:'image/png'}),'p1');
};
window.__mockPhotos=()=>{
 window.__photoSaves=[];
 savePhoto=async(file,diaryId,petId)=>{
  window.__photoSaves.push({petId,type:file.type,size:file.size});
  if(window.__holdPhoto)await new Promise(resolve=>window.__releasePhoto=resolve);
  return 'fake-photo-'+window.__photoSaves.length;
 };
};
enterCloudUser({id:'owner-a',email:'fake@example.invalid'});
"""
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':844}, timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate(BOOT);page.evaluate((ROOT/'app.js').read_text()+HARNESS);page.evaluate('loadCloud()')
    page.locator('.tabbar [data-tab=health]').click();page.locator('[data-action=addMedication]').click()
    form=page.locator('form[data-form=medication]');form.locator('[name=name]').fill('雲端提醒測試')
    form.locator('[name=reminder_time]').fill('08:00');form.locator('[name=time2]').fill('20:00')
    page.evaluate('window.__holdWrite=true')
    form.locator('button[value=calendar]').click()
    page.wait_for_function('window.__writes.length===1')
    assert form.locator('button[value=calendar]').is_disabled() and form.locator('button[value=save]').is_disabled()
    form.evaluate("f=>f.dispatchEvent(new SubmitEvent('submit',{bubbles:true,cancelable:true,submitter:f.querySelector('[value=calendar]')}))")
    assert page.evaluate('window.__writes.length')==1
    page.evaluate('window.__holdWrite=false;window.__releaseWrite()')
    page.locator('a.calendar-go').wait_for()
    assert page.evaluate('window.__tables.medications.length')==1
    assert page.evaluate('window.__launch.length')==1
    assert page.evaluate('window.__calendar[0].events.map(e=>e.start.slice(-5))')==['08:00','20:00']
    page.locator('[data-action=close]').click();page.locator('[data-action=editMedication]').click()
    form=page.locator('form[data-form=medicationEdit]');form.locator('[name=reminder_time]').fill('09:30')
    form.locator('button[value=calendar]').click();page.locator('a.calendar-go').wait_for()
    assert page.evaluate('window.__tables.medications.length')==1
    assert page.evaluate('window.__calendar.at(-1).events.map(e=>e.start.slice(-5))')==['09:30','20:00']
    page.locator('[data-action=close]').click();page.locator('[data-action=editMedication]').click()
    form=page.locator('form[data-form=medicationEdit]');form.locator('[name=reminder_time]').fill('10:15')
    calls=page.evaluate('window.__calendar.length')
    form.locator('button[value=save]').click();page.wait_for_function('!document.querySelector(".modal")')
    assert page.evaluate('window.__calendar.length')==calls
    assert page.evaluate('window.__tables.medications[0].dose_times')==['10:15','20:00']

    # A committed cloud update whose refresh fails must not be retried or export stale times.
    page.locator('[data-action=editMedication]').click()
    form=page.locator('form[data-form=medicationEdit]');form.locator('[name=reminder_time]').fill('11:20')
    page.evaluate('window.__refreshError=true')
    form.locator('button[value=calendar]').click();page.wait_for_function('!document.querySelector(".modal")')
    # A new sheet hides the previous toast. Wait for this write's feedback and
    # its visibility transition, rather than reading WebKit before its paint.
    page.wait_for_function("document.getElementById('toast').textContent.includes('用藥已寫入雲端') && document.getElementById('toast').classList.contains('show')")
    page.locator('#toast').wait_for(state='visible')
    assert '用藥已寫入雲端' in page.locator('#toast').inner_text(), page.locator('#toast').text_content()
    assert page.evaluate('window.__calendar.length')==calls
    assert page.evaluate('window.__tables.medications.length')==1
    assert page.evaluate('window.__tables.medications[0].dose_times')==['11:20','20:00']
    page.evaluate('window.__refreshError=false;loadCloud()')

    page.locator('[data-action=editMedication]').click()
    page.evaluate('window.__failCalendar=true')
    page.locator('form[data-form=medicationEdit] button[value=calendar]').click()
    page.wait_for_function("document.querySelector('.modal')?.textContent.includes('行事曆暫時無法準備')")
    assert '用藥已保存' in page.locator('.modal').inner_text() and page.evaluate('window.__tables.medications.length')==1
    assert page.evaluate('window.__calendar.length')==calls
    page.locator('[data-action=close]').click();page.evaluate('window.__failCalendar=false')

    # Switching account while the commit is pending cannot open the former user's reminder.
    page.locator('[data-action=editMedication]').click()
    form=page.locator('form[data-form=medicationEdit]');form.locator('[name=reminder_time]').fill('12:25')
    page.evaluate('window.__holdWrite=true')
    before=page.evaluate('window.__writes.length')
    form.locator('button[value=calendar]').click()
    page.wait_for_function('(n)=>window.__writes.length===n+1',arg=before)
    page.evaluate("enterCloudUser({id:'owner-b',email:'other@example.invalid'});window.__holdWrite=false;window.__releaseWrite()")
    page.wait_for_function("document.getElementById('toast').textContent.includes('帳號已變更')")
    assert page.locator('.modal').count()==0 and page.evaluate('window.__calendar.length')==calls
    assert page.evaluate('window.__guestCount()')==0

    # A failed avatar binding can be retried without uploading either photo twice.
    page.evaluate("enterCloudUser({id:'owner-a',email:'fake@example.invalid'});loadCloud()")
    page.evaluate('window.__mockPhotos();window.__failAvatarWrite=true;window.__startAvatar()')
    page.locator('[data-action=avatarCropSave]').click()
    page.wait_for_function("document.getElementById('toast').textContent.includes('大頭照尚未更新')")
    assert page.evaluate('window.__photoSaves.length')==2
    page.evaluate('window.__failAvatarWrite=false')
    page.locator('[data-action=avatarCropSave]').click();page.wait_for_function('!document.querySelector(".modal")')
    assert page.evaluate('window.__photoSaves.length')==2
    assert page.evaluate('window.__tables.pets[0].avatar_media_id')=='fake-photo-2'

    # If the account changes while the original upload is pending, never bind a crop to the new account.
    page.evaluate('window.__mockPhotos();window.__holdPhoto=true;window.__startAvatar()')
    page.locator('[data-action=avatarCropSave]').click();page.wait_for_function('window.__photoSaves.length===1')
    page.evaluate("enterCloudUser({id:'owner-b',email:'other@example.invalid'});window.__holdPhoto=false;window.__releasePhoto()")
    page.wait_for_function('!document.querySelector(".modal")')
    assert page.evaluate('window.__photoSaves.length')==1 and page.evaluate('window.__guestCount()')==0
    assert not errors,errors
    browser.close()
print('PASS: cloud save intent, duplicate-submit guard, edited calendar times, refresh-failure reporting and account isolation')
