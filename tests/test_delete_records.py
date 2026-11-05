"""Record deletion with confirmation, using fake data only.
Guest mode uses a mocked IndexedDB; the cloud path uses an in-page stub client (no real Supabase)."""
from pathlib import Path
import shutil, base64
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text()
CSS = (ROOT / 'style.css').read_text()
JS = (ROOT / 'app.js').read_text()
IMAGE = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
MOCK = """() => {window.__store={}; Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});window.PAWDAYS_CONFIG={};}"""
HOOK = """
window.__images=new Map();
idbPut=async(id,blob)=>window.__images.set(id,blob);idbGet=async(id)=>window.__images.get(id);idbDelete=async(id)=>window.__images.delete(id);
window.__t={meta,
 count:(t)=>meta.state[t].length,
 fakeCloud(removeError){
  window.__removed=[];window.__deleted=[];
  const del=(table)=>({delete:()=>({eq:(k,id)=>({select:()=>({single:async()=>{window.__deleted.push([table,id]);meta.state[table]=meta.state[table].filter(x=>x.id!==id);if(table==='diary_entries')meta.state.media_assets=meta.state.media_assets.filter(m=>m.diary_id!==id);return {data:{id},error:null}}})})})});
  meta.client={auth:{signOut:async()=>({error:null})},from:del,storage:{from:()=>({remove:async(paths)=>{window.__removed.push(...paths);return {data:null,error:removeError?{message:removeError}:null}},createSignedUrl:async()=>({data:null,error:null})})}};
  enterCloudUser({id:'fake-user',email:'fake@example.com'});
  meta.state.pets=[{id:'p1',name:'雲端假狗',species:'dog',joined_on:'2026-01-01',fund_target_minor:0}];
  meta.state.diary_entries=[{id:'d1',pet_id:'p1',occurred_on:'2026-11-01',mood:'happy',note:'雲端假日記',created_at:'2026-11-01T00:00:00Z'}];
  meta.state.media_assets=[{id:'m1',pet_id:'p1',diary_id:'d1',object_path:'fake-user/p1/m1.png',mime_type:'image/png',size_bytes:10,created_at:'2026-11-01T00:00:00Z'}];
  meta.cloudStatus='ready';
  loadCloud=async()=>{render()};// keep stub data; real reload is network-only
  render();
 }};void 0;"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or None, args=['--no-sandbox'])
    page = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei').new_page()
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    answer = {'accept': True, 'messages': []}
    def on_dialog(d):
        answer['messages'].append(d.message)
        d.accept() if answer['accept'] else d.dismiss()
    page.on('dialog', on_dialog)
    page.set_content(HTML)
    page.add_style_tag(content=CSS)
    page.evaluate(MOCK)
    page.evaluate(JS + HOOK)
    t = lambda table: page.evaluate(f"window.__t.count('{table}')")

    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('假資料貓')
    page.locator('form[data-form=pet] button').click()

    # Diary with a photo: cancelling keeps everything; confirming removes entry, photo row and image bytes.
    page.locator('.tabbar [data-tab=diary]').click()
    page.locator('[data-action=addDiary]').click()
    page.locator('[name=note]').fill('假日記含照片')
    page.locator('[name=photo]').set_input_files(files=[{'name': 'fake.png', 'mimeType': 'image/png', 'buffer': IMAGE}])
    page.locator('form[data-form=diary] button').click()
    page.wait_for_timeout(150)
    assert t('media_assets') == 1 and page.evaluate('window.__images.size') == 1
    answer['accept'] = False
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(80)
    assert '照片 1 張也會一併刪除' in answer['messages'][-1] and '無法復原' in answer['messages'][-1]
    assert t('diary_entries') == 1 and t('media_assets') == 1, 'Cancel must not delete'
    answer['accept'] = True
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(120)
    assert t('diary_entries') == 0 and t('media_assets') == 0 and page.evaluate('window.__images.size') == 0
    assert '假日記含照片' not in page.evaluate('window.__store["pawdays-v2-guest"]'), 'Deletion not persisted'

    # Health, fund and walk records.
    page.locator('.tabbar [data-tab=health]').click()
    page.locator('[data-action=addHealth]').click()
    page.locator('[name=note]').fill('假健康紀錄')
    page.locator('form[data-form=health] button').click()
    page.wait_for_timeout(80)
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(80)
    assert t('health_records') == 0
    page.locator('.tabbar [data-tab=fund]').click()
    for amount, note in (('900', '假存入'), ('300', '假存入二')):
        page.locator('[data-action=fundDeposit]').click()
        page.locator('[name=amount]').fill(amount)
        page.locator('[name=note]').fill(note)
        page.locator('form[data-form=fund] button').click()
        page.wait_for_timeout(80)
    assert page.locator('.figure').inner_text() == 'NT$1,200'
    page.get_by_role('button', name='刪除這筆紀錄：假存入二').click()
    page.wait_for_timeout(80)
    assert page.locator('.figure').inner_text() == 'NT$900', 'Balance must update after delete'
    page.locator('.tabbar [data-tab=walk]').click()
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(1100)
    page.locator('[data-action=walkSave]').click()
    page.wait_for_timeout(80)
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(80)
    assert t('walk_sessions') == 0

    # Cloud: if removing the private photo fails, nothing is deleted.
    page.evaluate("window.__t.fakeCloud('假的儲存錯誤')")
    page.locator('.tabbar [data-tab=diary]').click()
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(120)
    assert page.evaluate('window.__deleted') == [] and t('diary_entries') == 1
    assert '照片刪除失敗' in page.locator('#toast').inner_text()
    # Cloud success: photo object removed first, then the diary row (media row cascades).
    page.evaluate("window.__t.fakeCloud(null)")
    page.locator('.tabbar [data-tab=diary]').click()
    page.locator('[data-action=deleteRecord]').click()
    page.wait_for_timeout(120)
    assert page.evaluate('window.__removed') == ['fake-user/p1/m1.png']
    assert page.evaluate('window.__deleted') == [['diary_entries', 'd1']]
    assert t('diary_entries') == 0 and t('media_assets') == 0

    assert not errors, errors
    print('PASS: confirm-before-delete for diary (with photos), health, fund, walk; cancel keeps data; cloud photo removal failure keeps the record')
    print('NOT TESTED: real Supabase delete/RLS or Storage removal')
    browser.close()
