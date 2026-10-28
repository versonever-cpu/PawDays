"""Cloud care uses RPC, stable retry IDs, context checks, and no unsafe two-write fallback."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text());p.evaluate('window.PAWDAYS_CONFIG={}')
 p.add_script_tag(content=(ROOT/'app.js').read_text())
 result=p.evaluate("""async()=>{
 const pet={id:'p1',name:'RPC 貓',species:'cat',joined_on:'2026-01-01'};
 meta.state.pets=[pet];meta.currentPet=pet.id;meta.mode='cloud';meta.user={id:'owner1'};meta.cloudStatus='ready';meta.routineSchema=true;
 const original={id:'r1',pet_id:'p1',owner_id:'owner1',kind:'bath',title:'洗澡',repeat_unit:'week',repeat_every:2,anchor:'after_done',next_due_on:'2026-10-29',last_done_on:null,paused:false};meta.state.care_routines=[original];
 const c={mode:'cloud',owner:'owner1',petId:'p1',original:{...original},recordId:'fixed-record'};
 const changes={last_done_on:'2026-10-29',next_due_on:'2026-11-12',paused:false},record={id:c.recordId,owner_id:'owner1',pet_id:'p1',kind:'other',note:'例行照護｜洗澡',occurred_on:'2026-10-29'};
 let calls=[],committed=null,failResponse=true,reads=0;
 getClient=async()=>({from(){reads++;throw Error('unsafe fallback')},rpc:async(name,args)=>{
  calls.push([name,JSON.stringify(args)]);committed??={routine:{...original,...args.p_changes},record:{...record,created_at:'stamp'}};
  if(failResponse){failResponse=false;return {error:{message:'network response lost'}}}return {data:committed,error:null};
 }});
 let failed=false;try{await writeRoutineTransaction(c,changes,record,'complete')}catch{failed=true}
 const ok=await writeRoutineTransaction(c,changes,record,'complete');
 if(!failed||calls.length!==2||calls[0][1]!==calls[1][1]||reads!==0||ok.record.id!=='fixed-record'||meta.busy)throw Error('unsafe retry');
 // Switching pets while acquiring the client must stop before sending any RPC.
 meta.state.pets.push({...pet,id:'other'});getClient=async()=>{meta.currentPet='other';return {rpc:()=>{throw Error('must not send')}}};
 let switched=false;try{await writeRoutineTransaction(c,changes,record,'complete')}catch(e){switched=e.message.includes('切換')}
 if(!switched||meta.busy)throw Error('context leak');meta.currentPet='p1';
 // No old separate INSERT/UPDATE fallback if the server has not installed the function.
 getClient=async()=>({rpc:async()=>({error:{code:'PGRST202'}})});
 let blocked=false;try{await writeRoutineTransaction(c,changes,record,'complete')}catch(e){blocked=e.message.includes('尚未開通')}
 if(!blocked||meta.busy)throw Error('missing RPC fallback');
 // Refuse old owner's undo, even when routine/pet IDs happen to be identical.
 meta.user={id:'other-owner'};let denied=false;try{await writeRoutineTransaction(c,changes,record,'undo')}catch{denied=true}
 if(!denied)throw Error('owner leak');return true;
 }""")
 assert result
 b.close()
print('PASS: RPC-only cloud care, fixed retry payload, response-loss recovery, account/pet race and missing-RPC fail-closed')
