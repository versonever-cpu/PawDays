"""PD-07-07: the routine sheet lists common care items for the pet's species and life stage first
(dog: heartworm/flea first; cat: deworm first; 7 years+ puts check-ups first), says it is ordering only and that the
vet decides, never shows a vaccine course or dose, and tapping a chip only fills the form — nothing is created."""
from pathlib import Path
import os, shutil, re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-04T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    # fake pets: a young dog, an adult cat, a senior dog (12 years), a cat with no birthday
    page.evaluate("""()=>{const now=new Date().toISOString(),mk=(id,name,species,birthday)=>({id,user_id:null,name,species,breed:null,sex:null,birthday,joined_on:'2026-01-01',avatar_path:null,profile_details:null,created_at:now,updated_at:now});
      meta.state.pets.push(mk('p-pup','小狗','dog','2026-05-01'),mk('p-cat','成貓','cat','2021-03-10'),mk('p-old','老狗','dog','2014-06-01'),mk('p-unk','未知','cat',null));
      meta.currentPet='p-pup';saveGuest();render()}""")
    def sheet(pet):
        page.evaluate(f"close();meta.currentPet='{pet}';render();handleAction('addRoutine')")
        chips=page.locator('form[data-form=routine] [data-action=routinePreset]')
        ids=[chips.nth(i).get_attribute('data-id') for i in range(chips.count())]
        common=[chips.nth(i).get_attribute('data-id') for i in range(chips.count()) if 'common' in (chips.nth(i).get_attribute('class') or '')]
        hint=page.locator('[data-routine-hint]');return ids,common,(hint.inner_text() if hint.count() else '')
    ids,common,hint=sheet('p-pup')
    assert ids[:2]==['heartworm','flea'] and common==ids[:5] and ids[-1]=='custom',ids
    assert '狗狗' in hint and '未滿 1 歲' in hint and '只是排序參考' in hint and '獸醫' in hint and '不決定疫苗療程或劑量' in hint,hint
    assert len(set(ids))==len(ids),'no duplicate chips'
    ids,common,hint=sheet('p-cat')
    assert ids[0]=='deworm' and 'heartworm' not in common and '貓咪' in hint and '成年' in hint,(ids,hint)
    ids,common,hint=sheet('p-old')
    assert ids[0]=='checkup' and len(common)==5 and '7 歲以上' in hint,(ids,common)
    ids,common,hint=sheet('p-unk')
    assert ids[0]=='deworm' and '貓咪' in hint and '（' not in hint.split('排出')[0],hint
    # no dose/course wording or numbers of doses anywhere on the sheet
    text=page.locator('.modal').inner_text()
    assert not re.search(r'\d+\s*(劑|mg|毫克|ml|cc)',text),text
    # "常見" tags are a visual marker inside the chip, readable as part of the button name
    assert page.locator('.modal .chip-button.common .chip-tag').count()==5
    # tapping a chip only fills the form: nothing created, nothing saved
    before=page.evaluate('__store[STORE_KEY]');n=page.evaluate('meta.state.care_routines.length')
    page.locator('.modal [data-action=routinePreset][data-id=deworm]').click()
    f=page.locator('form[data-form=routine]')
    assert f.locator('[name=kind]').input_value()=='deworm' and f.locator('[name=title]').input_value()
    assert page.locator('.modal [data-action=routinePreset][data-id=deworm].on').count()==1
    assert page.evaluate('meta.state.care_routines.length')==n and page.evaluate('__store[STORE_KEY]')==before
    # editing an existing routine does not show the suggestion chips
    f.locator('button[type=submit]:not([data-with-calendar])').click();page.wait_for_function(f'meta.state.care_routines.length==={n+1}')
    rid=page.evaluate('meta.state.care_routines.at(-1).id')
    page.evaluate(f"close();handleAction('editRoutine','{rid}')")
    assert page.locator('.modal [data-routine-hint]').count()==0
    assert not errors,errors
    browser.close()
print('PASS: routine chips list species/age-common items first with a vet-confirm note, no dose wording; tapping only fills the form')
