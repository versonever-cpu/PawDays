"""WebKit approximation of iPhone Safari basic pet-journal workflows (not iOS hardware)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
BACKUP=(ROOT/'backup.js').read_text()
JS=(ROOT/'app.js').read_text()
BOOT="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{
 getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v
 }});
}"""
with sync_playwright() as pw:
 browser=pw.webkit.launch()
 ctx=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=3,accept_downloads=True,timezone_id='Asia/Taipei')
 page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate(BOOT);page.evaluate(BACKUP);page.evaluate(JS)
 page.locator('[data-action=addPet]').click()
 page.locator('form[data-form=pet] [name=name]').fill('Safari 測試')
 page.locator('form[data-form=pet] button').click()
 assert page.locator('.hero h2').inner_text()=='Safari 測試'
 page.locator('.tabbar [data-tab=diary]').click()
 page.locator('[data-action=addDiary]').click()
 page.locator('form[data-form=diary] [name=note]').fill('WebKit 日記')
 page.locator('form[data-form=diary] button').click()
 page.locator('[data-action=editDiary]').click()
 page.locator('form[data-form=diaryEdit] [name=note]').fill('WebKit 日記更新')
 page.locator('form[data-form=diaryEdit] button').click()
 assert page.get_by_text('WebKit 日記更新',exact=True).count()==1
 page.locator('.tabbar [data-tab=fund]').click()
 page.locator('[data-action=fundDeposit]').click()
 page.locator('form[data-form=fund] [name=amount]').fill('120')
 page.locator('form[data-form=fund] [name=note]').fill('醫療基金')
 page.locator('form[data-form=fund] button').click()
 assert 'NT$120' in page.locator('.figure').inner_text()
 page.locator('#account-btn').click()
 page.locator('[data-action=exportFull]').click()
 page.locator('.backup-save-link').wait_for()
 with page.expect_download(timeout=15000) as download:
  page.locator('.backup-save-link').click()
 assert download.value.suggested_filename.endswith('.zip')
 assert not errs,errs
 browser.close()
print('PASS: WebKit narrow-screen pet, diary edit, fund and ZIP export')
