from observation_ui import open_observation
"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate('pdHomeShowAll()')  # 11/24 20:10: 今日快記 is off by default; switch it on as settings would
    assert page.locator('.daily-observations>.observation-grid>button').count()==4  # 11/24 20:10 今日快記 2×2: 3 observation groups + 梳理｜美容 (體重 joined the weight sheet)
    expect(page.locator('[data-action=observationGroup][data-id=diet] strong')).to_contain_text('飼糧｜補給')
    expect(page.locator('[data-action=observationGroup][data-id=elimination] strong')).to_contain_text('黃金｜泉水')
    expect(page.locator('.observation-grid [data-action=groomingMenu] strong')).to_contain_text('梳理｜美容')
    grid=page.locator('.observation-grid')
    diet=grid.locator('.diet .observation-description-phrase')
    expect(diet).to_have_text(['喝水、','乾糧、','罐頭、','零食'])
    assert diet.evaluate_all("""terms=>terms.every(term=>{
      const range=document.createRange();range.selectNodeContents(term);
      return range.getClientRects().length===1;
    })""")
    expect(grid.locator('.elimination .observation-description-phrase')).to_have_text(['便便、','尿尿與','排泄狀態'])
    expect(grid.locator('.vomit .observation-description-line').last).to_have_text('精神狀態')
    grooming_lines=grid.locator('.grooming .observation-description-line')
    expect(grooming_lines).to_have_text(['洗澡、剪指甲','刷牙、梳毛'])
    assert grooming_lines.first.bounding_box()['y'] < grooming_lines.last.bounding_box()['y']
    def save(): page.locator('form[data-form=observation] button[type=submit]').click()
    # Diet uses one sheet: several items, one save.
    page.locator('[data-action=observationGroup][data-id=diet]').click()
    page.locator('[data-batch-row=dry] label:has([value=finished])').click();page.locator('[data-batch-row=dry] summary').click();page.locator('[name=amt_dry]').fill('35.5')
    page.locator('[data-batch-row=water] label:has([value=usual])').click();page.locator('[data-batch-row=water] summary').click();page.locator('[name=amt_water]').fill('50')
    page.evaluate("window.__clicks=[];document.addEventListener('click',e=>__clicks.push((e.target.tagName||'')+'.'+(e.target.className||'')+'#'+(e.target.dataset?.action||'')),true)")
    # iOS blurs the field on tap-up (after touchend); desktop WebKit blurs on mousedown and can move a sticky button mid-click.
    page.evaluate('document.activeElement?.blur()')
    page.locator('[data-batch-submit]').click()
    try: page.wait_for_selector('form[data-form=observationBatch]',state='detached',timeout=8000)
    except Exception:
        raise AssertionError('batch did not close: toast='+page.locator('#toast').inner_text()+' | feedback='+page.locator('[data-observation-feedback]').inner_text()+' | checked='+str(page.evaluate("[...document.querySelectorAll('form[data-form=observationBatch] input:checked')].map(i=>i.name+'='+i.value)"))+' | chips='+str(page.evaluate("JSON.stringify(document.querySelector('form[data-form=observationBatch]')._batch.chips)"))+' | clicks='+str(page.evaluate('__clicks'))+' | hit='+str(page.evaluate("(()=>{const b=document.querySelector('[data-batch-submit]').getBoundingClientRect();const e=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return [b.x,b.y,b.width,b.height,innerHeight,e&&(e.tagName+'.'+e.className)]})()"))+' | disabled='+str(page.evaluate("document.querySelector('[data-batch-submit]').disabled"))+' | errors='+str(errors))
    open_observation(page,'stool');page.locator('[name=status][value=soft]').check();page.locator('[name=event_count]').fill('2');page.locator('[name=place]').select_option('貓砂盆');save()
    open_observation(page,'urine');page.locator('[name=status][value=more]').check();page.locator('[name=urine_appearance]').select_option('偏紅／可見血色');page.locator('[name=event_count]').fill('3');save()
    open_observation(page,'vomit');page.locator('[name=status][value=happened]').check();page.locator('[name=vomit_appearance]').select_option('吐毛球／毛髮');page.locator('[name=event_count]').fill('3');page.locator('[name=note]').fill('飯後');save()
    open_observation(page,'vomit');page.locator('[data-action=observationRepeat]').click();assert page.locator('[name=vomit_appearance]').input_value()=='吐毛球／毛髮';assert page.locator('[name=note]').input_value()=='飯後'
    page.locator('[name=vomit_appearance]').select_option('吐黃水');page.locator('[name=event_count]').fill('1');save()
    page.evaluate('loadGuest();render()')
    summary=page.evaluate('observationSummaryLines().join("\\n")')
    assert '乾糧 1 筆，已填 35.5 g' in summary and '50 mL' in summary
    assert '吐毛球／毛髮 1 筆' in summary and '吐黃水 1 筆' in summary and '已記錄次數合計：4 次' in summary
    assert '貓砂盆 1 筆' in summary and '偏紅／可見血色 1 筆' in summary
    assert '最新：' not in summary and '飯後（2 筆）' in summary
    assert page.evaluate("Object.keys(observationAttributes({kind:'vomit',note:'下午吐黃水'}).attrs).length")==0
    page.locator('.tabbar [data-tab=health]').click();page.locator('[data-action=vetSummary]').click();pack=page.locator('#care-handoff-text').input_value();assert '吐黃水 1' in pack and '吐毛球／毛髮 1' in pack and '共 4 次' in pack and '（乾糧 吃完）35.5 g' in pack, pack;assert '未填報日期' not in pack and len(pack.splitlines())<45, len(pack.splitlines())
    page.evaluate('close();meta.tab="home";render()');page.evaluate('pdHomeShowAll()');page.locator('.observation-grid [data-action=groomingMenu]').click();page.locator('[data-action=groomingDiary][data-id=刷牙]').click()
    assert page.locator('form[data-form=diary] [name=note]').input_value().startswith('美容／護理｜刷牙')
    assert len(page.evaluate('meta.state.diary_entries'))==0
    assert not errors,errors
    browser.close()
print('PASS: grouped entry, persisted classification, repeat, quantitative vet summary and recommendation routes')
