"""Cloud weight feedback and guarded undo; no real accounts or network mutations."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.evaluate("""()=>{
      window.calls=[];window.cloudRows=[];window.failRefresh=false;window.failDelete=false;window.pauseSave=false;window.resumeSave=null;
      meta.mode='cloud';meta.user={id:'owner-a'};meta.cloudStatus='ready';meta.schemaV25=true;
      meta.state.pets=[{id:'pet-a',name:'雲端測試',species:'dog',joined_on:localDate()}];meta.currentPet='pet-a';render();
      getClient=async()=>({from:table=>{
        const q={mode:null,values:null,filters:[],insert(v){this.mode='insert';this.values=v;return this},delete(){this.mode='delete';return this},eq(k,v){this.filters.push([k,v]);return this},select(){return this},async single(){
          calls.push({mode:this.mode,table,values:this.values,filters:this.filters});
          if(this.mode==='insert'){
            if(pauseSave)await new Promise(r=>resumeSave=r);
            const row={...this.values,id:'cloud-weight-'+cloudRows.length,created_at:new Date().toISOString()};cloudRows.push(row);return {data:row,error:null};
          }
          if(failDelete)return {error:{message:'concurrent edit'}};
          const row=cloudRows.find(r=>this.filters.every(([k,v])=>r[k]===v));
          if(!row)return {error:{message:'no matching row'}};
          cloudRows=cloudRows.filter(r=>r!==row);return {data:row,error:null};
        }};return q;
      }});
      loadCloud=async()=>{if(failRefresh)throw Error('refresh');meta.state.health_records=structuredClone(cloudRows);render()};
    }""")
    page.evaluate('pdHomeShowAll()')  # 11/24 20:10: home shows three sections by default; this test uses 快速記錄
    def enter(value='4.25'):
        page.locator('[data-action=quickWeight]').first.click();page.locator('[name=weight_value]').fill(value)
    enter();page.evaluate('window.pauseSave=true')
    page.locator('form[data-form=quickWeight] button[type=submit]').click()
    page.locator('form[data-form=quickWeight]').evaluate('f=>f.requestSubmit()')
    assert page.evaluate('calls.length')==1 # a double submit cannot insert twice
    page.evaluate('window.resumeSave()')
    page.locator('.quick-weight-saved').wait_for()
    assert page.evaluate('cloudRows.length')==1
    page.evaluate('window.failDelete=true')
    page.locator('[data-action=weightUndo]').click()
    assert page.evaluate('cloudRows.length')==1 and '無法復原' in page.locator('#toast').inner_text()
    # The conditional delete compares identity, pet and all original content.
    keys=page.evaluate('calls.at(-1).filters.map(([k])=>k)')
    assert set(keys)=={'id','owner_id','pet_id','occurred_on','kind','note','weight_kg','created_at'}
    page.evaluate('window.failDelete=false')
    page.locator('[data-action=weightUndo]').click()
    assert page.evaluate('cloudRows.length')==0
    page.evaluate('window.pauseSave=false;window.failRefresh=true')
    enter();page.locator('form[data-form=quickWeight] button[type=submit]').click()
    assert page.evaluate('cloudRows.length')==1
    expect(page.locator('#toast')).to_contain_text('已寫入雲端，但畫面重新讀取失敗')
    # Commit feedback is not misreported as a save failure or retried automatically.
    assert page.evaluate('calls.filter(c=>c.mode==="insert").length')==2
    page.evaluate('window.failRefresh=false;loadCloud()')
    enter('4.3');page.evaluate('window.pauseSave=true')
    page.locator('form[data-form=quickWeight] button[type=submit]').click()
    page.evaluate("meta.user={id:'owner-b'};meta.state=fresh();meta.quickWeightUndo=null;close();render();window.resumeSave()")
    page.wait_for_timeout(30)
    assert page.locator('.quick-weight-saved').count()==0
    assert page.evaluate('meta.state.health_records.length')==0
    browser.close()
print('PASS: cloud weight double-submit, conditional undo, refresh failure and changed-account isolation')
