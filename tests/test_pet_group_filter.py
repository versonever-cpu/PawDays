"""PD-24-01: filter the pet list and record search by group. Fake local pets only.
Groups stay a collection of the owner's pets; this screen does not invite family."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text()
CSS = (ROOT / 'style.css').read_text()
JS = (ROOT / 'app.js').read_text()
SEED = """()=>{
 meta.state.pets=[
  {id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},
  {id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'},
  {id:'p3',name:'阿白',species:'dog',joined_on:'2024-01-01'}
 ];
 meta.currentPet='p1';
 saveGuest();
 savePetGroups({groups:[{id:'cats',name:'家裡的貓',members:['p1','p2']}],batches:[]});
 render();
}"""

def names(page):
    return page.locator('.modal .pet-card:not([data-pet-group]) strong').all_inner_texts()

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),
        args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.set_content(HTML)
    page.add_style_tag(content=CSS)
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{
      getItem:k=>window.__store[k]??null,setItem:(k,v)=>{window.__store[k]=String(v)},removeItem:k=>delete window.__store[k]
    }});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=JS)
    page.evaluate(SEED)
    page.evaluate("()=>openModal('pets')")
    assert names(page) == ['大橘', '小黑', '阿白'], names(page)
    assert '不會邀請家人' in page.locator('.modal').inner_text()
    assert page.locator('.modal [data-action=family], .modal [data-action=familyInvite]').count() == 0
    page.locator('[data-action=petListFilter][data-id=cats]').click()
    page.wait_for_timeout(80)
    assert names(page) == ['大橘', '小黑'], names(page)
    assert page.locator('.modal [data-action=choosePet]').count() == 2
    page.locator('[data-action=petListFilter][data-id=""]').click()
    page.wait_for_timeout(80)
    assert names(page) == ['大橘', '小黑', '阿白']
    print('ok   pet list filters by group and can show every pet again')

    page.evaluate("()=>{close();handleAction('recordSearch')}")
    page.wait_for_timeout(80)
    form = page.locator('form[data-form=recordSearch]')
    assert form.locator('[name=search_pet] option').count() == 3
    form.locator('[name=search_group]').select_option('cats')
    options = form.locator('[name=search_pet] option').all_inner_texts()
    assert options == ['大橘', '小黑'], options
    form.locator('[name=search_pet]').select_option('p2')
    form.locator('button[type=submit]').click()
    page.wait_for_timeout(80)
    assert page.locator('[data-form-error]').count() == 0
    page.evaluate("""()=>{
      const form=document.querySelector('form[data-form=recordSearch]');
      form.elements.search_pet.innerHTML='<option value="p3" selected>阿白</option>';
    }""")
    form.locator('button[type=submit]').click()
    page.wait_for_timeout(80)
    assert '不在所選群組' in page.locator('[data-form-error]').inner_text()
    print('ok   record search limits the pet list to the group and refuses a pet outside it')

    page.evaluate("()=>{close();meta.petListGroup='cats';openModal('pets')}")
    page.locator('[data-pet-group=cats] [data-action=petGroupEdit]').click()
    editor = page.locator('form[data-form=petGroup]')
    editor.locator('input[name=member][value=p2]').uncheck()
    editor.locator('input[name=member][value=p3]').check()
    editor.locator('button[type=submit]').click()
    page.wait_for_timeout(150)
    assert page.evaluate("()=>readPetGroups().groups[0].members.join()") == 'p1,p3'
    assert names(page) == ['大橘', '阿白'], names(page)
    print('ok   removing a pet and adding another updates the filtered list')
    assert not errors, errors
    browser.close()
print('PASS pet group filter')
