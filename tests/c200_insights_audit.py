"""C200 insights audit: fixes inside features/claude-insights.js. Fake data only (假犬阿福 plus invented fund,
weight and activity rows), 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CJK=re.compile(r'[一-鿿]')
SEED="""()=>{const d=currentPet(),t='2026-11-01T03:00:00.000Z';
 const f=(id,kind,on,minor,note,extra={})=>({id,pet_id:d.id,kind,occurred_on:on,amount_minor:minor,note,created_at:on+'T03:00:00.000Z',...extra});
 meta.state.fund_transactions.push(f('a1','expense','2026-11-05',120000,'分類：醫療\\n假疫苗費'),f('a2','expense','2026-11-06',5000,'分類：飼料零食\\n假零食'),
  f('a3','deposit','2026-01-03',500000,'假存入'),f('a4','deposit','2026-02-03',70000,'假換匯',{record_fx:true}),f('a5','deposit','2026-03-03',90000,'假撤回',{record_withdrawn_at:'2026-03-04T00:00:00.000Z'}));
 const w=(id,on,kg)=>({id,pet_id:d.id,kind:'weight',occurred_on:on,note:'',weight_kg:kg,created_at:t});
 meta.state.health_records.push(w('w1','2025-11-01',5.2),w('w2','2026-08-30',5.6),w('w3','2026-10-31',5.8),w('w4','2026-11-28',6.0));
 const s=(id,iso,min)=>({id,pet_id:d.id,started_at:iso,ended_at:new Date(Date.parse(iso)+min*60000).toISOString(),duration_seconds:min*60,activity_type:'walk',entry_mode:'manual',created_at:iso});
 meta.state.walk_sessions.push(s('s1','2026-11-30T01:00:00.000Z',30));
 d.profile_details={...d.profile_details,supplies:[{id:'sup1',name:'假乾飼料',kind:'food',opened_on:'2026-11-01',days:60,expires_on:'2026-12-03',remind:true,remind_days:7}]};
 saveGuest();meta.tab='home';render()}"""
def mt(p):return p.evaluate("document.querySelector('.modal')?.innerText||''")
def act(p,tab,a,arg=None):
  h.close(p);p.evaluate(f"meta.tab='{tab}';render()");p.evaluate("([a,b])=>handleAction(a,b)",[a,arg]);p.wait_for_timeout(250)
def weights(p,rows):
  p.evaluate("rows=>{const d=currentPet();meta.state.health_records=meta.state.health_records.filter(r=>!(r.pet_id===d.id&&Number(r.weight_kg)>0));rows.forEach(([on,kg],i)=>meta.state.health_records.push({id:'wx'+i,pet_id:d.id,kind:'weight',occurred_on:on,note:'',weight_kg:kg,created_at:'2026-11-01T03:00:00.000Z'}))}",rows)
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});p.evaluate(SEED)
      # 1 weight: each span uses the record nearest its own target date
      act(p,'health','insightWeight');t=mt(p)
      li=p.evaluate("[...document.querySelectorAll('.modal [data-weight-span]')].map(e=>e.innerText)")
      ok('2026-10-31' in li[0] and '+0.20 kg' in li[0],f'{tag} fix1 30-day row compares with 10-31, not 08-30: {li[0]}')
      ok('2026-08-30' in li[1] and '+0.40 kg' in li[1],f'{tag} fix1 90-day row compares with 08-30: {li[1]}')
      ok('2025-11-01' in li[2] and '+0.80 kg' in li[2],f'{tag} fix1 1-year row compares with 2025-11-01: {li[2]}')
      h.layout(p,f'{tag} weight sheet')
      weights(p,[('2026-05-01',5.0),('2026-11-28',6.0)]);act(p,'health','insightWeight')
      li=p.evaluate("[...document.querySelectorAll('.modal [data-weight-span]')].map(e=>e.innerText+'|'+e.hasAttribute('data-weight-gap'))")
      ok(li[0].endswith('|true') and '前後' in li[0] and 'kg' not in li[0],f'{tag} fix1 30-day row reports a gap instead of a 7-month-old weight: {li[0]}')
      ok(li[1].endswith('|true'),f'{tag} fix1 90-day row also reports the gap: {li[1]}')
      ok('沒有足夠早' in li[2],f'{tag} fix1 1-year row still says no record that early: {li[2]}')
      # 2 deposited total excludes exchange legs and withdrawn rows
      act(p,'fund','insightFundYear');t=mt(p)
      ok('同年存入 NT$5,000' in t,f'{tag} fix2 deposits count only the real deposit: '+(re.search(r'同年存入[^；]*',t) or [''])[0])
      h.layout(p,f'{tag} year sheet')
      # main views open without layout problems (Chinese)
      for tab,a,arg in [('fund','insightFundTop',None),('fund','fundSearch',None),('walk','insightActivityWeeks',None),('walk','insightActivityHours',None),('home','insightOverview',None),('health','supplyOpen',None),('health','healthYear',None)]:
        act(p,tab,a,arg);ok(p.locator('.modal').count()==1,f'{tag} {a} opens');h.layout(p,f'{tag} {a}')
      # 5 voice storage error is localised (opaque test page denies IndexedDB)
      act(p,'home','voiceManage');t=mt(p)
      ok('本機錄音儲存' in t and 'IDBFactory' not in t and 'Failed' not in t,f'{tag} fix5 voice sheet shows a Chinese storage message: {t[-60:]!r}')
      # English
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      weights(p,[('2025-11-01',5.2),('2026-08-30',5.6),('2026-10-31',5.8),('2026-11-28',6.0)]);act(p,'health','insightWeight')
      li=p.evaluate("[...document.querySelectorAll('.modal [data-weight-span]')].map(e=>e.innerText)")
      ok('+0.20 kg (+3.4%)' in li[0] and not CJK.search(li[0]) and '（' not in li[0],f'{tag} fix1 English weight row uses ASCII brackets: {li[0]}')
      act(p,'fund','insightFundYear');t=mt(p)
      ok('Deposited NT$5,000' in t and 'Nov' in t and 'M11' not in t,f'{tag} fix2/6 English year sheet: deposits and month names')
      p.evaluate("window.__copied=''");p.locator('.modal [data-action=insightYearCopy]').first.click();p.wait_for_timeout(200)
      c=p.evaluate("window.__copied||''")
      ok(bool(c) and '• Medical −NT$1,200' in c and '• Food & treats −NT$50' in c and not CJK.search(c.replace('假犬阿福','')),f'{tag} fix4 copied year text has English categories: {c.splitlines()[-2:] if c else c}')
      act(p,'fund','fundSearch');p.evaluate("window.__copied=''");p.locator('.modal [data-action=fundSearchCopy]').first.click();p.wait_for_timeout(200)
      c=p.evaluate("window.__copied||''")
      line=[l for l in c.splitlines() if l.startswith('2026-11-06')]
      ok(bool(line) and 'Food & treats' in line[0] and '飼料零食' not in line[0] and '假零食' in line[0],f'{tag} fix4 copied search line translates the category, keeps the note: {line}')
      act(p,'walk','insightActivityWeeks');t=mt(p)
      ok('30 min · 1 session' in t and '1 sessions' not in t,f'{tag} fix3 weeks bar says "1 session"')
      act(p,'walk','insightActivityHours');t=mt(p)
      ok('1 time' in t and '1 times' not in t and '1 sessions' not in t,f'{tag} fix3 hours bar says "1 time"')
      act(p,'home','insightOverview');t=mt(p)
      ok(' entries' not in t.split('\n')[0] and not re.search(r'\b1 entries',t),f'{tag} fix3 overview has no "1 entries"')
      h.close(p);p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(250)
      s=p.evaluate("document.querySelector('#screen')?.innerText||''")
      ok('Today: 1 session,' in s and '1 sessions' not in s,f'{tag} fix3 walk tab says "Today: 1 session"')
      act(p,'health','supplyOpen');t=p.evaluate("document.querySelector('.modal [data-sup-summary]')?.innerText||''")
      ok('1 expires within 7 days' in t and '・' not in t,f'{tag} fix3/6 supply summary: {t!r}')
      h.layout(p,f'{tag} EN supplies')
      act(p,'home','voiceManage');t=mt(p)
      ok('cannot store recordings' in t and 'IDBFactory' not in t,f'{tag} fix5 English voice message')
      for tab,a in [('fund','insightFundYear'),('walk','insightActivityWeeks'),('home','insightOverview')]:
        act(p,tab,a);h.layout(p,f'{tag} EN {a}')
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 insights audit:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
