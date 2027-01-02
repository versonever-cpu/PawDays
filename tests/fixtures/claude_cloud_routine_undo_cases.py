"""Claude 2026-11-24 (owner screen recording 06:55): in a cloud account, tapping a finished care task (已梳毛) to undo it always
failed with 「這筆完成紀錄已修改」. The cloud table adds recorded_by = the signed-in user to every row, which the saved receipt
does not carry. That marker is now accepted; any real edit (note, date, another recorder) still blocks the undo.
Mocked cloud client (no network, fake data, Chromium)."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
passed=0
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
STUB="""()=>{
 window.__rpc=[];
 // emulate the server: the stored row gets owner_id, recorded_by and the extra nullable columns, timestamps in Postgres format
 getClient=async()=>({rpc:async(name,a)=>{window.__rpc.push(a.p_operation);
   const routine={...a.p_expected,...a.p_changes};
   if(a.p_operation==='complete')return {data:{routine,record:{...a.p_record,owner_id:'u1',recorded_by:'u1',weight_kg:null,next_visit_at:null,clinic_name:null,clinic_phone:null,created_at:a.p_record.created_at.replace('Z','+00:00')}},error:null};
   return {data:{routine,record:null},error:null}},
  from:()=>({select:()=>({eq:()=>({}),then:r=>r({data:[],error:null})})})});
 loadCloud=async()=>{};
 const now=new Date().toISOString();
 meta.mode='cloud';meta.user={id:'u1',email:'u1@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;
 meta.state=fresh();
 meta.state.pets.push({id:'p1',owner_id:'u1',name:'雲端麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
 meta.state.care_routines.push({id:'r1',pet_id:'p1',owner_id:'u1',kind:'brush',title:'梳毛',repeat_unit:'day',repeat_every:1,repeat_times:1,anchor:'after_done',next_due_on:localDate(),last_done_on:null,reminder_time:'09:00',paused:false,note:'',completion_log:null});
 meta.currentPet='p1';meta.tab='home';render();
}"""
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or '/opt/pw-browsers/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.evaluate(STUB)
    def run(js):
        return page.evaluate("async()=>{try{"+js+";return 'ok'}catch(e){return 'ERR '+e.message}}")
    for rnd in (1,2):  # complete → undo, twice in a row, like the recording
        ok(run("await completeRoutineToday('r1',0)")=='ok',f'round {rnd}: complete saved')
        ok(page.evaluate("meta.state.care_routines[0].last_done_on===localDate()&&meta.state.health_records.length===1"),f'round {rnd}: done + one history row')
        ok(page.evaluate("meta.state.health_records[0].recorded_by")=='u1',f'round {rnd}: cloud row carries recorded_by')
        r=run("await completeRoutineToday('r1',0)")
        ok(r=='ok',f'round {rnd}: undo accepted, got {r}')
        ok(page.evaluate("meta.state.health_records.length===0&&!meta.state.care_routines[0].completion_log?.entries?.length"),f'round {rnd}: undone')
    ok(page.evaluate("__rpc")==['complete','undo','complete','undo'],page.evaluate("__rpc"))
    # real edits still block the undo, and nothing is sent
    for label,patch in (('note edited',"note:'例行照護｜梳毛｜改過'"),('another recorder',"recorded_by:'u2'"),('date edited',"occurred_on:'2020-01-01'")):
        ok(run("await completeRoutineToday('r1',0)")=='ok',label+': complete')
        page.evaluate("meta.state.health_records=meta.state.health_records.map(h=>({...h,"+patch+"}))")
        n=len(page.evaluate("__rpc"))
        r=run("await completeRoutineToday('r1',0)")
        ok('這筆完成紀錄已修改' in r,label+': blocked '+r)
        ok(len(page.evaluate("__rpc"))==n,label+': no request sent')
        page.evaluate("meta.state.health_records=[];meta.state.care_routines=meta.state.care_routines.map(x=>({...x,last_done_on:null,next_due_on:localDate(),completion_log:null}));render()")
    ok(not errors,str(errors))
    browser.close()
print(f'claude_cloud_routine_undo_cases: {passed} checks passed')
