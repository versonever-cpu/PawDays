"""Test editable guest records, balances and medication inactive history."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
JS=(ROOT/'app.js').read_text()
MOCK="""() => {
 window.__store={};
 Object.defineProperty(window,'localStorage',{value:{
  getItem:k=>window.__store[k]??null,
  setItem:(k,v)=>window.__store[k]=v,
  removeItem:k=>delete window.__store[k]
 }});
 window.PAWDAYS_CONFIG={};
}"""
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
 errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate(MOCK);page.evaluate(JS)
 page.locator('[data-action=addPet]').click()
 page.locator('form[data-form=pet] [name=name]').fill('咪咪')
 page.locator('form[data-form=pet] button').click()
 page.locator('.tabbar [data-tab=diary]').click()
 page.locator('[data-action=addDiary]').click()
 page.locator('[name=note]').fill('   ')
 page.locator('form[data-form=diary] button').click()
 assert page.get_by_text('未能儲存',exact=False).count()>0
 page.locator('[name=note]').fill('舊日記')
 page.locator('form[data-form=diary] button').click()
 page.locator('[data-action=editDiary]').click()
 page.locator('form[data-form=diaryEdit] [name=note]').fill('新日記')
 page.locator('form[data-form=diaryEdit] [name=mood]').select_option('calm')
 page.locator('form[data-form=diaryEdit] button').click()
 assert page.get_by_text('新日記',exact=True).count()==1
 page.locator('.tabbar [data-tab=health]').click()
 page.locator('[data-action=addHealth]').click()
 page.locator('form[data-form=health] [name=note]').fill('原健康紀錄')
 page.locator('form[data-form=health] [name=occurred_on]').fill('2035-01-01')
 page.locator('form[data-form=health] button').click()
 assert page.get_by_text('未能儲存',exact=False).count()>0
 page.locator('form[data-form=health] [name=occurred_on]').fill('2026-10-27')
 page.locator('form[data-form=health] button').click()
 page.locator('[data-action=editHealth]').click()
 page.locator('form[data-form=healthEdit] [name=note]').fill('已更新健康紀錄')
 page.locator('form[data-form=healthEdit] [name=kind]').select_option('weight')
 page.locator('form[data-form=healthEdit] [name=weight_kg]').fill('4.50')
 page.locator('form[data-form=healthEdit] button').click()
 assert page.get_by_text('體重 · 已更新健康紀錄').count()==1
 page.locator('[data-action=addMedication]').click()
 page.locator('form[data-form=medication] [name=name]').fill('獸醫備忘')
 page.locator('form[data-form=medication] button').click()
 page.locator('[data-action=medCalendar]').click()
 page.locator('form[data-form=medCalendar] [name=date]').fill('2026-10-29')
 page.locator('form[data-form=medCalendar] [name=time]').fill('20:00')
 page.locator('form[data-form=medCalendar] button[type=submit]').click()
 link=page.locator('a[download="pawdays-medication.ics"]').get_attribute('href')
 from urllib.parse import unquote
 calendar=unquote(link.split(',',1)[1])
 assert 'DTSTART:20261029T120000Z' in calendar and 'BEGIN:VALARM' in calendar and '獸醫備忘' in calendar
 page.locator('[data-action=close]').first.click()
 page.locator('[data-action=vetSummary]').click()
 summary=page.locator('#care-handoff-text').input_value()
 assert '咪咪' in summary and '已更新健康紀錄' in summary and '獸醫備忘' in summary
 page.locator('#vet-from').fill('2026-10-28')
 page.locator('[data-action=vetSummaryFilter]').click()
 filtered=page.locator('#care-handoff-text').input_value()
 assert '已更新健康紀錄' not in filtered and '獸醫備忘' in filtered
 page.locator('[data-action=close]').first.click()
 page.locator('[data-action=careHandoff]').click()
 card=page.locator('#care-handoff-text').input_value()
 assert '咪咪' in card and '獸醫備忘' in card and '20:00' in card
 page.locator('[data-action=close]').first.click()
 page.locator('[data-action=editMedication]').click()
 page.locator('form[data-form=medicationEdit] [name=active]').select_option('no')
 page.locator('form[data-form=medicationEdit] button').click()
 assert page.locator('[data-action=dose]').count()==0
 assert page.get_by_text('已停用',exact=False).count()>=1
 page.locator('.tabbar [data-tab=fund]').click()
 page.locator('[data-action=fundDeposit]').click()
 page.locator('form[data-form=fund] [name=amount]').fill('500')
 page.locator('form[data-form=fund] [name=note]').fill('起始基金')
 page.locator('form[data-form=fund] button').click()
 assert 'NT$500' in page.locator('.figure').inner_text()
 page.locator('[data-action=editFund]').click()
 page.locator('form[data-form=fundEdit] [name=amount]').fill('750')
 page.locator('form[data-form=fundEdit] [name=kind]').select_option('expense')
 page.locator('form[data-form=fundEdit] button').click()
 assert '-NT$750' in page.locator('.figure').inner_text()
 assert len(page.evaluate('JSON.parse(window.__store["pawdays-v2-guest"]).state.fund_transactions'))==1
 assert not errs,errs
 browser.close()
print('PASS: diary/health/medication/fund edits without deleting prior rows')
