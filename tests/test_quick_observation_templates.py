"""PD-04 quick observations: template lifecycle, undo, lost response and pet isolation.
Uses only synthetic guest records and a simulated lost response.
"""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-30T10:30:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {
      window.__store={};window.PAWDAYS_CONFIG={};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,
       setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
    }""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('範本貓')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""() => {
      const p=currentPet();meta.state.pets.push({...p,id:'second-template-pet',name:'隔離毛孩'});
      meta.state.health_observations.push({
        id:'source-observation',pet_id:p.id,kind:'water',status:'usual',amount:125,unit:'mL',
        event_count:null,food_type:'',note:'來源紀錄',revision:1,
        occurred_on:'2026-10-29',occurred_at:'2026-10-29T08:00:00+08:00',
        utc_offset_minutes:480
      });
      meta.tab='health';render();
    }""")
    page.locator('.observation-history [data-action=observationTemplateSave]').first.click()
    values=page.evaluate('observationTemplates()')
    assert len(values)==1,values
    assert values[0]['values']['note']=='來源紀錄'
    page.locator('#screen [data-action=recordRecommendations]').click()
    page.locator('.modal [data-action=observationTemplateManage]').click()
    assert page.locator('.modal [data-action=observationTemplateRepeat]').count()==1
    page.locator('.modal [data-action=observationTemplateRepeat]').click()
    page.wait_for_function('meta.state.health_observations.length===2')
    assert page.locator('.modal').count()==0
    rows=page.evaluate('meta.state.health_observations')
    assert rows[1]['id']!=rows[0]['id'] and rows[1]['occurred_on']=='2026-10-30'
    assert rows[1]['amount']==125
    page.locator('#screen [data-action=observationUndo]').click()
    page.wait_for_function('meta.state.health_observations.length===1')
    assert page.evaluate('meta.state.health_observations[0].id')=='source-observation'
    page.evaluate("""() => {meta.currentPet='second-template-pet'}""")
    assert page.evaluate('observationTemplates()')==[]
    page.evaluate("""() => {meta.currentPet=meta.state.pets[0].id}""")
    assert len(page.evaluate('observationTemplates()'))==1
    # Simulate guest write succeeding but transport returning an error.
    # Repeating with the preserved ID must not create a second record.
    result=page.evaluate("""async () => {
      const original=writeObservation;
      let once=true;
      writeObservation=async (...args)=>{
        const saved=await original(...args);
        if(once){once=false;throw Error('simulated response lost')}
        return saved;
      };
      const source=observationRows().find(r=>r.id==='source-observation');
      const values=observationTemplateValues(source),key='history:'+source.id;
      let firstError='';
      try{await observationQuickRecord(values,key)}catch(e){firstError=e.message}
      const id=meta.quickObservationPending.context.id;
      const countAfterLost=meta.state.health_observations.length;
      await observationQuickRecord(values,key);
      const finalRows=meta.state.health_observations;
      writeObservation=original;
      return {id,countAfterLost,finalCount:finalRows.length,
        matching:finalRows.filter(r=>r.id===id).length,firstError,
        pending:meta.quickObservationPending};
    }""")
    assert result['firstError']=='simulated response lost',result
    assert result['countAfterLost']==2 and result['finalCount']==2,result
    assert result['matching']==1 and result['pending'] is None,result
    page.locator('#screen [data-action=recordRecommendations]').click()
    page.locator('.modal [data-action=observationTemplateManage]').click()
    page.locator('.modal [data-action=observationTemplateRemove]').click()
    assert page.evaluate('observationTemplates()')==[]
    assert page.evaluate('meta.state.health_observations.length')==2
    assert not errors,errors
    browser.close()
print('PASS: templates add/remove, one-tap replay, undo, pet isolation and lost-response same-ID replay')
