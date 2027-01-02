from observation_ui import open_observation
"""PD-04/05/21: simulated cloud schema gating, retry identities and conflict protection."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}}})")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.evaluate("""()=>{
     window.rows=[];window.requests=[];window.schemaError='PGRST205';window.loseReply=false;window.pauseInsert=false;window.resumeInsert=null;window.pauseClient=false;window.withdrawalColumnMissing=false;
     window.pet={id:'pet-a',owner_id:'owner-a',name:'雲端觀察測試',species:'dog',joined_on:localDate()};
     meta.mode='cloud';meta.user={id:'owner-a'};meta.cloudStatus='ready';meta.currentPet=pet.id;meta.state.pets=[pet];
     const query=table=>({mode:'read',values:null,filters:[],select(columns){this.columns=columns;return this},order(){return this},limit(){return Promise.resolve({data:[],error:null})},
       eq(k,v){this.filters.push([k,v]);return this},insert(v){this.mode='insert';this.values=v;return this},update(v){this.mode='update';this.values=v;return this},delete(){this.mode='delete';return this},
       async range(a,b){
        if(table==='health_observations'&&schemaError)return {error:{code:schemaError,message:'simulated'}};
        if(table==='health_observations'&&withdrawalColumnMissing&&this.columns.includes('withdrawn_at'))return {error:{code:'42703',message:'column health_observations.withdrawn_at does not exist'}};
        const all=table==='health_observations'?rows.filter(r=>r.owner_id===meta.user.id):table==='pets'?[pet]:[];
        return {data:structuredClone(all.slice(a,b+1)),error:null};
       },async single(){
        requests.push({table,mode:this.mode,values:structuredClone(this.values),filters:structuredClone(this.filters),user:meta.user?.id});
        if(this.mode==='insert'){
         if(pauseInsert)await new Promise(r=>resumeInsert=r);
         if(rows.some(r=>r.id===this.values.id))return {error:{code:'23505'}};
         const now=new Date().toISOString(),r={...this.values,revision:1,created_at:now,updated_at:now};rows.push(r);
         if(loseReply){loseReply=false;return {error:{message:'connection interrupted after commit'}}}
         return {data:structuredClone(r)};
        }
        const row=rows.find(r=>this.filters.every(([k,v])=>r[k]===v));
        if(!row)return {error:{code:'PGRST116'}};
        if(this.mode==='update')Object.assign(row,this.values,{revision:row.revision+1,updated_at:new Date().toISOString()});
        if(this.mode==='delete')rows=rows.filter(r=>r!==row);
        return {data:structuredClone(row)};
       }});
     getClient=async()=>{if(pauseClient)await new Promise(r=>window.resumeClient=r);return {from:query}};
    }""")
    # Absent schema is compatible with existing tables; errors are not silently hidden.
    page.evaluate('loadCloud()')
    assert page.evaluate('meta.cloudStatus')=='ready' and not page.evaluate('meta.observationSchema')
    assert page.locator('[data-action=observation]').count()==0 and page.evaluate('meta.state.pets.length')==1
    for code in ('42501','42703','PGRST204','57014'):
        page.evaluate('(code)=>window.schemaError=code',code)
        assert page.evaluate("loadCloud().then(()=>false,()=>true)")
        assert page.evaluate('meta.cloudStatus')=='error' and page.evaluate('meta.state.pets.length')==1
    page.evaluate("window.schemaError='';loadCloud()")
    page.evaluate("window.schemaError='PGRST205'")
    assert page.evaluate("loadCloud().then(()=>false,()=>true)") # Never silently discard a module previously read.
    page.evaluate("window.schemaError='';loadCloud()")
    def begin(kind='appetite',status='finished'):
        open_observation(page,kind)
        page.locator('[name=status][value='+status+']').check()
    def save():page.locator('form[data-form=observation] button[type=submit]').click()
    def count():return page.evaluate('rows.length')
    begin();page.evaluate('window.pauseInsert=true');save()
    page.locator('form[data-form=observation]').evaluate('f=>f.requestSubmit()')
    assert page.evaluate('requests.filter(r=>r.mode==="insert").length')==1
    page.evaluate('window.pauseInsert=false;window.resumeInsert()');page.locator('.observation-saved').wait_for()
    assert count()==1 and page.evaluate('meta.state.health_observations.length')==1
    # Lost response after commit: exact retry reads the original ID, no upsert/overwrite.
    begin('water','usual');page.locator('[name=amount]').fill('25');page.evaluate('window.loseReply=true');save()
    assert count()==2 and '尚未確認' in page.locator('[data-observation-feedback]').inner_text()
    original_id=page.evaluate('rows.at(-1).id');save()
    assert count()==2 and page.evaluate('meta.state.health_observations.length')==2
    retries=page.evaluate('requests.filter(r=>r.mode==="insert").slice(-2).map(r=>r.values.id)')
    assert retries==[original_id,original_id]
    # Editing content after an uncertain commit never overwrites the saved row.
    begin('energy','lively');page.evaluate('window.loseReply=true');save()
    page.locator('[name=note]').fill('新內容');save()
    assert count()==3 and page.evaluate('rows.at(-1).note')==''
    assert '內容不同' in page.locator('[data-observation-feedback]').inner_text()
    page.locator('.modal [data-action=close]').first.click();page.locator('[data-action=discardDraft]').click();page.evaluate('loadCloud()')
    page.locator('.tabbar [data-tab=health]').click()
    # Conditional update refuses another device's revision.
    row_id=page.evaluate('rows[0].id')
    page.locator('[data-action=editObservation][data-id="'+row_id+'"]').click()
    page.evaluate("rows[0].revision++;rows[0].note='其他裝置'")
    page.locator('[name=note]').fill('舊內容');save()
    assert page.evaluate('rows[0].note')=='其他裝置' and '其他裝置' in page.locator('[data-observation-feedback]').inner_text()
    keys=page.evaluate('requests.at(-1).filters.map(([k])=>k)')
    assert set(keys)=={'id','owner_id','pet_id','revision'}
    page.locator('.modal [data-action=close]').first.click();page.locator('[data-action=discardDraft]').click();page.evaluate('loadCloud()')
    page.locator('[data-action=editObservation][data-id="'+row_id+'"]').click();page.locator('[name=note]').fill('正確更新');save()
    assert page.evaluate('rows[0].note')=='正確更新' and page.evaluate('rows[0].revision')==3
    # Undo uses a revision condition and cannot erase another device's edit.
    page.evaluate("meta.tab='home';render()")
    page.evaluate("(()=>{const r=rows.find(r=>r.id===meta.observationUndo.id);r.revision++;r.note='不可撤回其他裝置更新'})()")
    page.locator('[data-action=observationUndo]').click()
    assert count()==3 and '其他裝置' in page.locator('#toast').inner_text()
    # Saved write + refresh error gets committed feedback, not an auto retry.
    begin('stool','soft');page.evaluate("window.schemaError='57014'");save()
    expect(page.locator('#toast')).to_contain_text('雲端操作已完成')
    assert count()==4
    page.evaluate("window.schemaError='';loadCloud()")
    # Old cloud schema still reads observations and blocks destructive withdrawal.
    page.evaluate("window.withdrawalColumnMissing=true;loadCloud()")
    assert not page.evaluate('meta.observationWithdrawalSchema') and count()==4
    page.locator('.tabbar [data-tab=health]').click()
    editor=page.locator('[data-action=editObservation][data-id="'+row_id+'"]')
    editor.click()
    before=page.evaluate('requests.length')
    page.locator('[data-action=observationDelete]').click()
    expect(page.locator('#toast')).to_contain_text('尚未支援可還原')
    assert page.evaluate('requests.length')==before and count()==4
    page.locator('.modal [data-action=close]').first.click()
    page.evaluate("window.withdrawalColumnMissing=false;loadCloud()")
    editor.click()
    page.locator('[data-action=observationDelete]').click()
    page.locator('form[data-form=observationDelete] button[type=submit]').click()
    expect(page.locator('#toast')).to_contain_text('已撤回')
    assert count()==4 and page.evaluate("activeRecords('health_observations').length")==3
    assert page.evaluate("requests.at(-1).mode")=='update'
    page.evaluate("pet.archived_at=new Date().toISOString();loadCloud()")
    assert not page.locator('[data-action=observationRestore]').count()
    page.evaluate("delete pet.archived_at;loadCloud()")
    page.get_by_text('已撤回的觀察（1 筆）',exact=True).click()
    page.locator('[data-action=observationRestore][data-id="'+row_id+'"]').click()
    expect(page.locator('#toast')).to_contain_text('已還原')
    assert count()==4 and page.evaluate("activeRecords('health_observations').length")==4
    assert page.evaluate("rows[0].withdrawn_at===null && rows[0].note==='正確更新'")
    # Identity switch while acquiring a client must issue no old payload under new user.
    begin('energy','usual');before=page.evaluate('requests.length');page.evaluate('window.pauseClient=true');save()
    page.evaluate("enterCloudUser({id:'owner-b'});window.pauseClient=false;window.resumeClient()")
    page.wait_for_timeout(50)
    assert page.evaluate('requests.length')==before and page.evaluate('meta.state.health_observations.length')==0
    assert page.locator('.observation-saved').count()==0
    browser.close()
print('PASS: old-schema compatibility, fail-closed reads, deduplicated retry, CAS update/undo and account races')
