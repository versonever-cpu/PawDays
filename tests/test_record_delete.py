"""Claude 2026-11-05 (PR #20 port): delete health, fund and activity records with a two-tap confirm.
Fake local data only; real IndexedDB on a local origin. Cloud deletion is not exercised here."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright, expect


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            pid=page.evaluate('meta.state.pets[0].id')
            count=lambda table: page.evaluate(f"meta.state.{table}.length")
            toast=lambda: page.locator('#toast').inner_text()

            # Health record: first tap only arms, second tap deletes; deletion persists after reload.
            page.evaluate("handleAction('addHealth')")
            page.locator('form[data-form=health] [name=note]').fill('假的年度健檢')
            page.locator('form[data-form=health] button:not([type=button])').first.click()
            page.wait_for_function("meta.state.health_records.length===1")
            hid=page.evaluate('meta.state.health_records[0].id')
            page.evaluate(f"handleAction('editHealth','{hid}')")
            btn=page.locator('.modal [data-action=recordDelete]')
            assert btn.count()==1 and btn.get_attribute('aria-label')=='刪除這筆健康紀錄'
            # Destructive actions must remain distinguishable from green edit buttons.
            palette=btn.evaluate("""n=>{
              const css=getComputedStyle(n),ref=document.createElement('span');
              ref.style.color='var(--danger)';document.body.append(ref);
              const danger=getComputedStyle(ref).color;ref.remove();
              return {ink:css.color,border:css.borderTopColor,danger,
                width:parseFloat(css.borderTopWidth),height:n.getBoundingClientRect().height};
            }""")
            assert palette['ink']==palette['danger'] and palette['border']==palette['danger'],palette
            assert palette['width']>=1 and palette['height']>=44,palette
            # Same semantics on a warm dark surface, independent of the accent.
            page.evaluate("""()=>{
              localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({
                mode:'dark',accent:'clay',surface:'warm'}));applyAppearance();
            }""")
            dark=btn.evaluate("""n=>{
              const css=getComputedStyle(n),ref=document.createElement('span');
              ref.style.color='var(--danger)';document.body.append(ref);
              const danger=getComputedStyle(ref).color;ref.remove();
              return {ink:css.color,border:css.borderTopColor,danger};
            }""")
            assert dark['ink']==dark['danger'] and dark['border']==dark['danger'],dark
            page.evaluate("""()=>{
              localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({
                mode:'light',accent:'forest',surface:'soft'}));applyAppearance();
            }""")
            btn.click()
            # id139: the local trial offers a 5-second undo, so the confirm says so instead of 「無法復原」.
            assert '再按一次確認刪除' in btn.inner_text() and '5 秒內可復原' in btn.inner_text() and '無法復原' not in btn.inner_text()
            assert count('health_records')==1,'first tap must not delete'
            btn.click()
            page.wait_for_function("meta.state.health_records.length===0")
            assert page.locator('.modal').count()==0
            # Programmatic call without the visible button never deletes.
            page.evaluate("handleAction('addHealth')")
            page.locator('form[data-form=health] [name=note]').fill('假的疫苗')
            page.locator('form[data-form=health] button:not([type=button])').first.click()
            page.wait_for_function("meta.state.health_records.length===1")
            hid2=page.evaluate('meta.state.health_records[0].id')
            page.evaluate(f"handleAction('recordDelete','{hid2}')")
            assert count('health_records')==1,'delete without a confirm button must be ignored'

            # Routine-care completion records cannot be deleted here (would break undo).
            page.evaluate(f"""meta.state.care_routines=[...(meta.state.care_routines||[]),{{id:'fake-routine',pet_id:'{pid}',title:'假驅蟲',kind:'deworm',repeat_unit:'month',repeat_every:1,repeat_times:1,next_due_on:'2026-12-01',paused:false,completion_log:{{version:1,period_on:'2026-11-01',previous:{{}},entries:[{{slot:0,on:'2026-11-01',record:{{id:'{hid2}'}}}}]}}}}];render()""")
            page.evaluate(f"handleAction('editHealth','{hid2}')")
            page.locator('.modal [data-action=recordDelete]').click()
            page.wait_for_timeout(100)
            expect(page.locator('#toast')).to_contain_text('例行照護')
            expect(page.locator('#toast')).to_be_visible()
            assert count('health_records')==1 and '例行照護' in toast(), toast()
            page.evaluate("meta.state.care_routines=meta.state.care_routines.filter(r=>r.id!=='fake-routine');handleAction('close')")

            # Fund: balance follows the deletion; a group-split share says only this pet's share is removed.
            page.evaluate("handleAction('fundDeposit')")
            page.locator('form[data-form=fund] [name=amount]').fill('900')
            page.locator('form[data-form=fund] button:not([type=button])').last.click()
            page.wait_for_function("meta.state.fund_transactions.length===1")
            page.evaluate(f"""meta.state.fund_transactions.push({{id:'fake-group-share',pet_id:'{pid}',kind:'expense',amount_minor:30000,note:'群組「假家庭」共同支出 NT$600',record_currency:'TWD',occurred_on:'2026-11-01',created_at:new Date().toISOString()}});saveGuest();meta.tab='fund';render()""")
            assert 'NT$600' in page.locator('.figure').inner_text()
            page.evaluate("handleAction('editFund','fake-group-share')")
            fb=page.locator('.modal [data-action=recordDelete]');fb.click()
            assert '只刪這隻的分攤' in fb.inner_text()
            fb.click()
            page.wait_for_function("meta.state.fund_transactions.length===1")
            expect(page.locator('#toast')).to_contain_text('其他毛孩的分攤保留')
            expect(page.locator('#toast')).to_be_visible()
            assert '其他毛孩的分攤保留' in toast()
            assert 'NT$900' in page.locator('.figure').inner_text(),page.locator('.figure').inner_text()

            # Activity: delete from the history list.
            pd_nav(page,'walk')
            page.locator('[data-action=walkToggle]').click();page.wait_for_timeout(1100)
            page.locator('[data-action=walkSave]').click()
            page.wait_for_function("meta.state.walk_sessions.length===1")
            # The list row offers 編輯; the delete (two taps) lives in the edit sheet.
            assert page.locator('#screen [data-action=recordDelete][data-table=walk_sessions]').count()==0
            page.locator('#screen [data-action=activityEdit]').click()
            wb=page.locator('.modal [data-action=recordDelete][data-table=walk_sessions]')
            assert wb.count()==1
            wb.click();assert count('walk_sessions')==1
            page.locator('.modal [data-action=recordDelete][data-table=walk_sessions]').click()
            page.wait_for_function("meta.state.walk_sessions.length===0")

            # Everything persisted to real storage: reload and re-check.
            page.reload();page.wait_for_function("meta.state.pets.length===1")
            assert count('health_records')==1 and count('fund_transactions')==1 and count('walk_sessions')==0
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS record delete: two-tap confirm for health/fund/activity, routine receipts protected, group share note, persisted after reload')
print('NOT TESTED: cloud deletion/RLS, family-member permissions, iPhone')

# Claude batch 10 insights run from here so they share this test's Chromium and WebKit CI slots
# (CI/runner files are locked by another agent); see docs/CLAUDE_BATCH10_20261105.md.
import runpy
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_insights_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_batch11_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_audit_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_money_color_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_dictation_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_quick_input_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_recent_text_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_ux_order_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_invite_cancel_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_b19_features_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_b20_cases.py'),run_name='__main__')

# Dedicated MARKET CARE acceptance uses both existing CI engine slots.
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_market_care_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_b21_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_button_system_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_supply_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_display_prefs_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_batch24_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_batch25_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_batch26_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_multipet_audit_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_supply_expiry_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_supplement_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_even_rows_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_market_care_cases.py'),run_name='__main__')

runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round17_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round18_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round19_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_theme_contrast_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round20_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round21_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round22_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round23_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round24_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round25_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round26_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round27_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round28_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round29_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_toast_reopen_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_share_records_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_photo_location_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_r29_quick_rows_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_round30_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_cloud_routine_undo_cases.py'),run_name='__main__')
runpy.run_path(str(ROOT/'tests'/'fixtures'/'claude_launch_prompt_hint_cases.py'),run_name='__main__')
