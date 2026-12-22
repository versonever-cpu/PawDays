"""V2.6.2: readable controls and honest interaction feedback with disposable data.
No production connection, credentials, account creation or real records.
"""
from pathlib import Path
import os, re, shutil
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

def contrast(fg, bg):
    def lum(rgb):
        values = [int(x) / 255 for x in re.findall(r'\d+', rgb)[:3]]
        linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
        return sum(v * w for v, w in zip(linear, [.2126, .7152, .0722]))
    lo, hi = sorted([lum(fg), lum(bg)])
    return (hi + .05) / (lo + .05)

def setup(browser):
    p = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True,
                         has_touch=True, timezone_id='Asia/Taipei')
    p.set_default_timeout(5000)
    p.clock.set_fixed_time('2026-10-30T15:00:00+08:00')
    p.set_content((ROOT / 'index.html').read_text())
    p.add_style_tag(content=(ROOT / 'style.css').read_text())
    p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,
      setItem:(k,v)=>{if(window.__failSave)throw Error('隔離測試：儲存空間不足');__store[k]=v},
      removeItem:k=>delete __store[k]}})}""")
    p.add_script_tag(content=(ROOT / 'app.js').read_text())
    p.evaluate("""()=>{meta.state.pets=[{id:'p',name:'自驗毛孩',species:'dog',birthday:'2022-04-01',joined_on:'2023-01-01'}];
      meta.currentPet='p';meta.state.medications=[{id:'m',pet_id:'p',name:'早晚照護用藥',active:true,repeat_kind:'daily',dose_times:['08:00','20:00']}];
      meta.state.care_routines=[{id:'r',pet_id:'p',title:'梳毛',kind:'brush',repeat_unit:'day',repeat_every:1,repeat_times:1,
      next_due_on:localDate(),last_done_on:null,reminder_time:'09:00',anchor:'after_done',paused:false,note:''}];
      meta.state.health_records=[{id:'w',pet_id:'p',kind:'weight',occurred_on:localDate(),weight_kg:4.25,note:''}];saveGuest();render()}""")
    return p

def readable_controls(p):
    for mode, surface in [('light','soft'), ('dark','soft'), ('dark','black'), ('dark','warm')]:
        for accent in ['forest','blue','plum','clay','tide']:
            theme = {'mode':mode, 'surface':surface, 'accent':accent}
            p.evaluate("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));render()}", theme)
            for tab in ['home','health','walk','fund','diary','calendar']:
                p.evaluate("v=>{meta.tab=v;render()}", tab)
                current = p.locator('.tabbar [aria-current=page]')
                assert current.count() == 1
                assert current.get_attribute('data-tab') == ('diary' if tab in ('calendar','walk') else tab)  # 11/24 D: 回憶·活動
                nav = p.locator('.tabbar button').evaluate_all("""ns=>ns.map(n=>({
                  fg:getComputedStyle(n).color,bg:getComputedStyle(n).backgroundColor,
                  parent:getComputedStyle(n.parentElement).backgroundColor}))""")
                for c in nav:
                    assert contrast(c['fg'], c['parent'] if c['bg'] == 'rgba(0, 0, 0, 0)' else c['bg']) >= 4.5, (theme, tab, c)
                for selector in ['.weight-ranges [aria-pressed=true]', '.segmented button.on']:
                    n = p.locator(selector)
                    if n.count():
                        handle=p.wait_for_function("""selector=>{const n=document.querySelector(selector);if(!n||!n.isConnected)return false;const s=getComputedStyle(n),p=getComputedStyle(n.parentElement);return s.color&&s.backgroundColor?{fg:s.color,bg:s.backgroundColor,parent:p.backgroundColor}:false}""",arg=selector)
                        c=handle.json_value();handle.dispose()
                        assert contrast(c['fg'], c['bg']) >= 4.5, (theme, selector, c)
                        assert c['bg'] != c['parent'], (theme, selector, 'selected background disappeared')
                if tab == 'home':
                    c = p.locator('.hero p').evaluate("n=>({fg:getComputedStyle(n).color,bgs:getComputedStyle(n.closest('.hero')).backgroundImage.match(/rgba?\\([^)]+\\)/g)})")
                    assert all(contrast(c['fg'], bg) >= 4.5 for bg in c['bgs']), (theme, c)
                for width in [320,390,430]:
                    p.set_viewport_size({'width':width, 'height':844})
                    assert p.locator('#screen').evaluate('n=>n.scrollWidth<=n.clientWidth+1'), (theme, tab, width)
                    assert min(p.locator('.tabbar button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)')) >= 44  # 11/24 D: the old 活動 tab is hidden
            p.set_viewport_size({'width':390,'height':844})
            for tone in ['info','success','warning','error']:
                p.evaluate("v=>toast('自驗狀態訊息',v)", tone)
                c = p.locator('#toast').evaluate("n=>({fg:getComputedStyle(n).color,bg:getComputedStyle(n).backgroundColor,pointer:getComputedStyle(n).pointerEvents})")
                assert contrast(c['fg'],c['bg']) >= 4.5, (theme,tone,c)
                assert c['pointer'] == 'none', 'Feedback intercepted the next button tap'

def task_keyboard_roundtrip(p):
    dose = p.locator('.task-preview [data-action=dose]').first
    dose.focus(); dose.press('Enter')
    expect(p.locator('#toast')).to_contain_text('早晚照護用藥 · 08:00 已吃藥')
    expect(p.locator('#toast')).to_have_attribute('data-tone','success')
    expect(p.locator('[data-completed]')).not_to_have_attribute('open','')
    assert p.evaluate("document.activeElement.matches('[data-completed]>summary')"), 'Completion lost keyboard focus'
    p.keyboard.press('Enter')
    green = p.locator('[data-completed] [data-action=dose]')
    green.focus(); green.press('Enter')
    expect(p.locator('#toast')).to_contain_text('已還原：早晚照護用藥 · 08:00，待吃藥')
    expect(p.locator('#toast')).to_have_attribute('data-tone','info')
    assert p.evaluate("document.activeElement.matches('.task-preview [data-action=dose]')"), 'Undo did not return focus to pending task'
    assert p.evaluate('meta.state.medication_logs.length') == 0
    care = p.locator('.task-preview [data-action=routineDone]')
    care.focus(); care.press('Enter')
    expect(p.locator('#toast')).to_contain_text('梳毛 已完成')
    assert p.evaluate("document.activeElement.matches('[data-completed]>summary')")
    assert p.locator('.modal').count() == 0, 'One-tap brushing opened an extra completion sheet'
    p.keyboard.press('Enter')
    green = p.locator('[data-completed] [data-action=routineDone]')
    green.focus(); green.press('Enter')
    expect(p.locator('#toast')).to_contain_text('梳毛 已改回待完成')
    assert p.evaluate("document.activeElement.matches('.task-preview [data-action=routineDone]')")
    assert p.evaluate("meta.state.health_records.filter(r=>r.kind!=='weight').length") == 0

def task_sheet_keyboard(p):
    p.evaluate('todayTasksModal()')
    button = p.locator('.modal [data-action=dose]').first
    button.focus(); button.press('Enter')
    expect(p.locator('#toast')).to_contain_text('早晚照護用藥')
    assert p.evaluate("document.activeElement.matches('.modal [data-completed]>summary')"), 'Task sheet reset focus to Close'
    assert p.locator('.modal [data-completed]').get_attribute('open') is None
    p.keyboard.press('Enter')
    button = p.locator('.modal [data-completed] [data-action=dose]')
    expect(button).to_be_enabled()
    button.focus(); button.press('Enter')
    expect(p.locator('#toast')).to_contain_text('已還原')
    assert p.evaluate("document.activeElement.matches('.modal [data-action=dose]')")
    button = p.locator('.modal [data-action=routineDone]')
    button.focus(); button.press('Enter')
    expect(p.locator('#toast')).to_contain_text('梳毛 已完成')
    assert p.evaluate("document.activeElement.matches('.modal [data-completed]>summary')")
    p.keyboard.press('Enter')
    button = p.locator('.modal [data-completed] [data-action=routineDone]')
    expect(button).to_be_enabled()
    button.focus(); button.press('Enter')
    expect(p.locator('#toast')).to_contain_text('梳毛 已改回待完成')
    assert p.evaluate("document.activeElement.matches('.modal [data-action=routineDone]')")

def sheet_refresh_isolation(p):
    p.evaluate("todayTasksModal();window.originalSheet=document.querySelector('.modal');refreshTodayTasksModal()")
    assert p.evaluate('taskSheetIsCurrent(originalSheet)'), 'A redraw lost the task-view identity'
    p.evaluate('close();todayTasksModal()')
    assert p.evaluate('!taskSheetIsCurrent(originalSheet)'), 'An old finalizer could replace a newly opened task sheet'
    p.evaluate("window.originalSheet=document.querySelector('.modal')")
    p.clock.set_fixed_time('2026-10-31T00:01:00+08:00')
    assert p.evaluate('!taskSheetIsCurrent(originalSheet)'), 'Old-day task identity remained valid'
    p.evaluate('refreshTodayTasksModal()')
    assert p.evaluate('!taskSheetIsCurrent(originalSheet)&&taskSheetIsCurrent(document.querySelector(".modal"))')

def selected_control_focus(p):
    p.evaluate("meta.tab='health';render()")
    button = p.locator('[data-action=weightRange][data-id="7"]')
    button.focus(); button.press('Enter')
    expect(p.locator('[data-action=weightRange][data-id="7"]')).to_have_attribute('aria-pressed','true')
    assert p.evaluate("document.activeElement.matches('[data-action=weightRange][data-id=\"7\"]')")
    p.evaluate("meta.tab='walk';render()")
    button = p.locator('[data-action=activityType][data-id=walk]')
    button.focus(); button.press('Enter')
    expect(p.locator('[data-action=activityType][data-id=walk]')).to_have_attribute('aria-checked','true')
    assert p.evaluate("document.activeElement.matches('[data-action=activityType][data-id=walk]')")
    p.evaluate("""()=>{meta.state.pets.push({id:'other',name:'另一隻',species:'cat',joined_on:localDate()});
      meta.tab='home';render();document.querySelector('[data-action=dose]').focus();
      window.savedControl=rememberTaskControl();changePet('other');restoreTaskControl(savedControl)}""")
    assert p.evaluate('document.activeElement===document.body'), 'Old pet focus escaped its scope'

def busy_and_failed_save(p):
    # Delay a real guest write: the pending control must remain readable and reject double taps.
    p.evaluate("""()=>{window.realWrite=write;window.writeCalls=0;write=async(...args)=>{
      window.writeCalls++;await new Promise(resolve=>window.releaseWrite=resolve);return realWrite(...args)}}""")
    button = p.locator('.task-preview [data-action=dose]').first
    button.click(); expect(button).to_be_disabled(); expect(button).to_have_attribute('aria-busy','true')
    expect(button).to_have_text('儲存中…')
    assert button.get_attribute('aria-pressed') == 'false'
    assert p.evaluate('meta.state.medication_logs.length') == 0, 'Unconfirmed write appeared completed'
    c = button.evaluate("n=>({fg:getComputedStyle(n).color,bg:getComputedStyle(n).backgroundColor,opacity:getComputedStyle(n).opacity})")
    assert contrast(c['fg'],c['bg']) >= 4.5 and c['opacity'] == '1', c
    button.evaluate('n=>n.click()'); assert p.evaluate('writeCalls') == 1
    p.evaluate('releaseWrite()'); expect(p.locator('#toast')).to_contain_text('早晚照護用藥')
    assert p.evaluate('meta.state.medication_logs.length') == 1
    p.evaluate('write=realWrite;handleAction("addActivity")')
    form = p.locator('form[data-form=activityManual]')
    form.locator('[name=minutes]').fill('12')
    p.evaluate('window.__failSave=true')
    form.locator('button[type=submit]').click()
    expect(form.locator('[data-form-error]')).to_be_visible()
    expect(p.locator('#toast')).to_have_attribute('data-tone','error')
    assert form.locator('[name=minutes]').input_value() == '12'
    assert p.evaluate('meta.state.walk_sessions.length') == 0
    p.evaluate('window.__failSave=false')
    form.locator('button[type=submit]').click()
    expect(p.locator('#toast')).to_have_attribute('data-tone','success')
    assert p.evaluate('meta.state.walk_sessions.length') == 1

def refresh_warning(p):
    p.evaluate("""async()=>{meta.mode='cloud';meta.user={id:'fake-owner'};loadCloud=async()=>{throw Error('自驗斷線')};
      await afterWrite('這則成功訊息不應出現')}""")
    expect(p.locator('#toast')).to_have_attribute('data-tone','warning')
    expect(p.locator('#toast')).to_contain_text('已寫入雲端，但畫面重新讀取失敗')
    assert '這則成功訊息' not in p.locator('#toast').inner_text()

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    failed = []
    for test in [readable_controls, task_keyboard_roundtrip, task_sheet_keyboard, sheet_refresh_isolation, selected_control_focus, busy_and_failed_save, refresh_warning]:
        page = setup(browser); errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        try:
            test(page); assert not errors, errors; print('PASS',test.__name__,flush=True)
        except Exception as error:
            failed.append(test.__name__); print('FAIL',test.__name__,str(error),flush=True)
        finally:
            page.close()
    browser.close()
    assert not failed, failed
print('PASS visual feedback: 20 themes, readable selected controls, scoped focus, busy double-tap, failure/retry and refresh warning')
