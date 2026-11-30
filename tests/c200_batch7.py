"""C200 batch 7 (043-046): the quick log on the simulated cloud path. No duplicate rows when a reply is lost or a save fails;
retries replay the same ID and time; undo deletes the cloud row. Mock Supabase client in Chromium, fake data only:
this is not a real Supabase, RLS or two-account test."""
from pathlib import Path
import os,shutil,sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];fails=[]
def ok(c,m):print(('ok   ' if c else 'FAIL ')+m);(None if c else fails.append(m))
with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
  for W in (390,320):
    p=b.new_page(viewport={'width':W,'height':844},timezone_id='Asia/Taipei');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.clock.set_fixed_time('2026-11-30T19:00:00+08:00')
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("window.PAWDAYS_CONFIG={};window.__s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__s[k]??null,setItem:(k,v)=>__s[k]=String(v),removeItem:k=>delete __s[k],key:i=>Object.keys(__s)[i]??null,get length(){return Object.keys(__s).length}}})")
    p.add_script_tag(content=(ROOT/'app.js').read_text())
    p.evaluate("""()=>{
     window.rows=[];window.requests=[];window.loseReply=false;window.failInsert=false;window.failRead=false;
     window.pet={id:'pet-a',owner_id:'owner-a',name:'雲端快記犬',species:'dog',joined_on:'2024-01-01'};
     meta.mode='cloud';meta.user={id:'owner-a'};meta.cloudStatus='ready';meta.currentPet=pet.id;meta.state.pets=[pet];
     const query=table=>({mode:'read',values:null,filters:[],select(){return this},order(){return this},limit(){return Promise.resolve({data:[],error:null})},
       eq(k,v){this.filters.push([k,v]);return this},in(){return this},is(){return this},gte(){return this},lte(){return this},
       insert(v){this.mode='insert';this.values=v;return this},update(v){this.mode='update';this.values=v;return this},delete(){this.mode='delete';return this},
       async range(a,z){if(failRead)return {error:{message:'Failed to fetch'}};
        const all=table==='health_observations'?rows.filter(r=>r.owner_id===meta.user.id):table==='pets'?[pet]:[];return {data:structuredClone(all.slice(a,z+1)),error:null}},
       async single(){requests.push({table,mode:this.mode,values:structuredClone(this.values),filters:structuredClone(this.filters)});
        if(this.mode==='insert'){if(failInsert)return {error:{message:'Failed to fetch'}};
         if(rows.some(r=>r.id===this.values.id))return {error:{code:'23505'}};
         const now=new Date().toISOString(),r={...this.values,revision:1,created_at:now,updated_at:now};rows.push(r);
         if(loseReply){loseReply=false;return {error:{message:'connection interrupted after commit'}}}return {data:structuredClone(r)}}
        const row=rows.find(r=>this.filters.every(([k,v])=>r[k]===v));if(!row)return {error:{code:'PGRST116'}};
        if(this.mode==='delete')rows=rows.filter(r=>r!==row);return {data:structuredClone(row)}}});
     getClient=async()=>({from:query});
    }""")
    p.evaluate("loadCloud()");p.wait_for_timeout(200)
    tag=f'{W}'
    ok(p.evaluate("meta.observationSchema===true&&meta.cloudStatus==='ready'"),f'{tag} cloud observations ready')
    def sheet():
      if p.locator('.modal').count():p.evaluate("close()")
      p.evaluate("pdAct('fab')");p.wait_for_timeout(200)
    def tap(key,st):p.click(f'.modal [data-pd-id="{key}:{st}"]');p.wait_for_timeout(300)
    T="document.getElementById('toast').textContent"
    ins=lambda:p.evaluate("requests.filter(r=>r.mode==='insert').map(r=>r.values.id)")
    sheet();ok(p.locator('.modal [data-pd-ql]').count()==1,f'{tag} 043 quick log shows in cloud mode')
    # 043 plain save
    tap('water','usual')
    ok(p.evaluate("rows.length")==1 and p.evaluate("rows[0].pet_id==='pet-a'&&rows[0].owner_id==='owner-a'&&rows[0].recorded_by==='owner-a'&&rows[0].status==='usual'"),f'{tag} 043 one cloud row for this pet, recorded by this account')
    ok('已記' in p.evaluate(T),f'{tag} 043 toast {p.evaluate(T)}')
    # 044 reply lost after commit: shown as saved, no duplicate, no second insert needed
    sheet();p.evaluate("loseReply=true");tap('stool','soft')
    ok(p.evaluate("rows.length")==2 and len(ins())==2,f'{tag} 044 lost reply: row kept once ({p.evaluate("rows.length")} rows)')
    ok(p.locator('.modal [data-pd-ql-row=stool] [data-pd-act=qlUndo]').count()==1,f'{tag} 044 lost reply that committed shows as saved')
    # 045 a real failure, then retry: same ID and time
    sheet();p.evaluate("failInsert=true");tap('urine','usual')
    t=p.evaluate(T);ok(('不會重複' in t or '重試' in t) and p.evaluate("rows.length")==2,f'{tag} 045 failed save says retry is safe: {t}')
    first=ins()[-1];p.evaluate("failInsert=false");tap('urine','usual')
    ok(ins()[-1]==first and p.evaluate("rows.length")==3,f'{tag} 045 retry reused the same ID')
    ok(p.evaluate("rows.filter(r=>r.kind==='urine').length")==1,f'{tag} 045 exactly one pee row')
    # 045 failed, server down for reading too, then reload and tap again: still one row
    sheet();p.evaluate("loseReply=true;failRead=true");tap('dry','left')
    ok(p.evaluate("rows.filter(r=>r.kind==='appetite').length")==1,f'{tag} 045 committed but unconfirmed')
    p.evaluate("failRead=false");p.evaluate("loadCloud()");p.wait_for_timeout(200);sheet()
    dry_btn=p.locator('.modal [data-pd-id="dry:left"]')
    if dry_btn.count():tap('dry','left')
    ok(p.evaluate("rows.filter(r=>r.kind==='appetite').length")==1,f'{tag} 045 after reload no second appetite row')
    # 045 a different choice after an unconfirmed save that landed: told to undo first
    sheet();p.click('.modal [data-pd-ql-row=water] [data-pd-act=qlUndo]');p.wait_for_timeout(300)
    p.evaluate("loseReply=true;failRead=true");sheet();tap('water','less')
    p.evaluate("failRead=false");p.evaluate("loadCloud()");p.wait_for_timeout(200)
    n=p.evaluate("rows.filter(r=>r.kind==='water').length")
    sheet()
    if p.locator('.modal [data-pd-id="water:more"]').count():
      tap('water','more');t=p.evaluate(T)
      ok(p.evaluate("rows.filter(r=>r.kind==='water').length")==n and ('已經存好' in t or '已記' not in t),f'{tag} 045 different choice: no extra row, says {t}')
    else:ok(n==2,f'{tag} 045 earlier water entry shows as saved ({n} water rows)')
    # 046 undo deletes the cloud row
    before=p.evaluate("rows.length");sheet()
    u=p.locator('.modal [data-pd-ql-row=urine] [data-pd-act=qlUndo]')
    ok(u.count()==1,f'{tag} 046 saved pee row offers undo')
    if u.count():u.click();p.wait_for_timeout(300)
    ok(p.evaluate("rows.length")==before-1 and p.evaluate("rows.filter(r=>r.kind==='urine').length")==0,f'{tag} 046 undo removed the cloud row')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    p.close()
  b.close()
print('C200 batch 7:',('FAIL '+str(len(fails))) if fails else 'PASS')
sys.exit(1 if fails else 0)
