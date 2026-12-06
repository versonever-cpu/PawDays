"""Open task boxes stay warm apricot and distinct from the soft green completed state (Claude 11/24: lighter fills, 1px edge, no ✅ emoji).

Fake guest records only. Clicks toggle the same dose and care buttons between
pending and done, including dark mode, without cloud writes.
"""
from pathlib import Path
import os, re, shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LIGHT = {'bg':'rgb(255, 230, 196)','fg':'rgb(92, 52, 9)','border':'rgb(184, 105, 31)','width':'1px'}
DARK = {'bg':'rgb(224, 168, 106)','fg':'rgb(58, 36, 16)','border':'rgb(141, 79, 18)','width':'1px'}
DONE = {'bg':'rgb(226, 242, 213)','fg':'rgb(35, 74, 43)','border':'rgb(79, 138, 85)','width':'1px'}
PAINT = """n=>({bg:getComputedStyle(n).backgroundColor,fg:getComputedStyle(n).color,border:getComputedStyle(n).borderTopColor,width:getComputedStyle(n).borderTopWidth})"""

def channels(rgb):
    return [int(x) for x in re.findall(r'\d+', rgb)[:3]]

def luminance(rgb):
    c=[v/255 for v in channels(rgb)]
    c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
    return .2126*c[0]+.7152*c[1]+.0722*c[2]

def contrast(a,b):
    x,y=sorted([luminance(a),luminance(b)])
    return (y+.05)/(x+.05)

def paint(node):
    return node.evaluate(PAINT)

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    p = browser.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, timezone_id='Asia/Taipei')
    p.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[]; p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_content((ROOT/'index.html').read_text()); p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
    p.add_script_tag(content=(ROOT/'app.js').read_text())
    p.locator('[data-action=addPet]').click(); p.locator('[name=name]').fill('顏色測試貓'); p.locator('form[data-form=pet] button:not([type=button])').click()
    p.evaluate("""()=>{
      const id=currentPet().id;
      localStorage.setItem(dailyReminderKey(), JSON.stringify({enabled:true,time:'20:00',kinds:['appetite']}));
      meta.state.medications=[{id:'color-med',pet_id:id,name:'測試藥',active:true,repeat_kind:'daily',dose_times:['08:00','20:00']}];
      meta.state.medication_logs=[{id:'taken-morning',pet_id:id,medication_id:'color-med',dose_on:localDate(),dose_time:'08:00',status:'taken'}];
      meta.state.care_routines=[{id:'color-care',pet_id:id,kind:'brush',title:'梳毛',repeat_unit:'day',repeat_every:1,repeat_times:1,next_due_on:localDate(),last_done_on:null,paused:false,anchor:'after_done',reminder_time:'09:00',note:''}];
      saveGuest(); render();
    }""")

    def expect_open(node, palette, label):
        colors=paint(node)
        assert colors==palette,(label,colors)
        assert node.get_attribute('aria-pressed')!='true'
        assert 'done' not in (node.get_attribute('class') or '')
        red,green,_=channels(colors['bg'])
        assert red>green,'Open boxes stay warm, not green'
        assert contrast(colors['fg'], colors['bg'])>=4.5,(label,colors)
        assert contrast(colors['border'], colors['bg'])>=3,(label,colors)
        row = node.locator('xpath=ancestor::*[@data-task-id]')
        if row.count():
            frame = paint(row)
            red, green, blue = channels(frame['border'])
            assert red > green > blue,(label,frame)
            assert contrast(frame['border'], frame['bg'])>=3,(label,frame)

    def expect_done(node, label):
        colors=paint(node)
        assert colors==DONE,(label,colors)
        assert node.get_attribute('aria-pressed')=='true'
        red,green,_=channels(colors['bg'])
        assert green>red,'Completed boxes stay green'
        assert contrast(colors['fg'], colors['bg'])>=4.5
        assert contrast(colors['border'], colors['bg'])>=3,(label,colors)

    home_open=p.locator('.today-overview [data-action=dose][data-slot="20:00"]')
    home_care=p.locator('.today-overview [data-action=routineDone]')
    home_watch=p.locator('.today-overview [data-action=todayTaskOpen]')
    assert home_open.inner_text()=='待吃藥' and home_care.inner_text()=='待梳毛' and home_watch.inner_text()=='待觀察'
    assert '☑' not in p.locator('.today-overview').inner_text()
    expect_open(home_open, LIGHT, 'home dose')
    expect_open(home_care, LIGHT, 'home care')
    expect_open(home_watch, LIGHT, 'home observation')
    assert 'overdue' in p.locator('.today-overview [data-task-id="routine:color-care"]').get_attribute('class')
    expect_open(p.locator('.task-entry.overdue .routine-check'), LIGHT, 'overdue care')
    p.locator('.today-overview [data-completed] summary').click()
    expect_done(p.locator('.today-overview [data-action=dose][data-slot="08:00"]'), 'home taken')

    p.evaluate("meta.tab='health';render()")
    expect_open(p.locator('.med-actions [data-action=dose][data-slot="20:00"]'), LIGHT, 'health dose')
    expect_open(p.locator('.care-routines [data-action=routineDone]'), LIGHT, 'health care')
    p.locator('.med-actions .completed-tasks summary').click()
    expect_done(p.locator('.med-actions [data-action=dose][data-slot="08:00"]'), 'health taken')
    p.evaluate("meta.tab='home';render()")

    def reveal_done():
        node=p.locator('.today-overview [data-completed]')
        if node.count() and node.get_attribute('open') is None:
            node.locator('summary').click()

    p.locator('.today-overview [data-action=dose][data-slot="20:00"]').click()
    reveal_done()
    evening=p.locator('.today-overview [data-action=dose][data-slot="20:00"]')
    assert evening.inner_text()=='已吃藥'
    expect_done(evening, 'after taking')
    evening.click()
    evening=p.locator('.today-overview [data-action=dose][data-slot="20:00"]')
    assert evening.inner_text()=='待吃藥' and p.evaluate("meta.state.medication_logs.filter(l=>l.dose_time==='20:00').length")==0
    expect_open(evening, LIGHT, 'after undoing dose')

    p.locator('.today-overview [data-action=routineDone]').click()
    reveal_done()
    care=p.locator('.today-overview [data-action=routineDone]')
    assert care.inner_text()=='已梳毛'
    expect_done(care, 'after care')
    care.click()
    care=p.locator('.today-overview [data-action=routineDone]')
    assert care.inner_text()=='待梳毛' and p.evaluate('meta.state.health_records.length')==0
    expect_open(care, LIGHT, 'after undoing care')

    for mode,palette in [('light',LIGHT),('dark',DARK)]:
        for accent in ['forest','blue','plum']:
            p.evaluate("""v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));render()}""", {'mode':mode,'accent':accent})
            if p.locator('.today-overview [data-completed]').get_attribute('open') is None:
                p.locator('.today-overview [data-completed] summary').click()
            expect_open(p.locator('.today-overview [data-action=dose][data-slot="20:00"]'), palette, (mode,accent,'dose'))
            expect_open(p.locator('.today-overview [data-action=routineDone]'), palette, (mode,accent,'care'))
            expect_open(p.locator('.today-overview [data-action=todayTaskOpen]'), palette, (mode,accent,'watch'))
            expect_done(p.locator('.today-overview [data-action=dose][data-slot="08:00"]'), (mode,accent,'taken'))
            if mode=='dark':
                colors=paint(p.locator('.today-overview [data-action=dose][data-slot="20:00"]'))
                paper=p.evaluate("(()=>{const n=document.createElement('div');n.style.background='var(--paper)';document.body.append(n);const c=getComputedStyle(n).backgroundColor;n.remove();return c})()")
                assert luminance(colors['bg'])>luminance(paper)*4,'Dark open boxes must stay lifted off the card'
                assert luminance(colors['bg'])<.7,'Dark open boxes stay comfortable, not glaring'

    assert not errors, errors
    browser.close()
print('PASS open task boxes: apricot frame, lime completed state, click feedback, dark contrast')

