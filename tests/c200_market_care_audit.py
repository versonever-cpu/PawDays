"""C200 market-care audit: fixes found by exercising the market-care, round 17 and round 18 blocks with fake data.
Fake data only (two living dogs + one rainbow cat). 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
SEED="""()=>{const d=currentPet(),t='2026-11-30T03:00:00.000Z';
 meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});
 meta.state.medications.push({id:'m2',pet_id:'c200-dog2',name:'假藥二號',dose:'一顆',instructions:'',reminder_time:'21:00',start_on:'2026-11-24',active:true,created_at:t});
 meta.state.care_routines=meta.state.care_routines||[];
 meta.state.care_routines.push({id:'r1',pet_id:d.id,kind:'brush',title:'假梳毛',repeat_unit:'day',repeat_every:1,next_due_on:'2026-11-30',paused:false,repeat_times:1,reminder_time:'09:00'});
 meta.state.walk_sessions=meta.state.walk_sessions||[];
 meta.state.walk_sessions.push({id:'w1',pet_id:d.id,started_at:'2026-11-30T00:10:00Z',ended_at:'2026-11-30T00:40:00Z',duration_seconds:1800,activity_type:'walk',created_at:'2026-11-30T00:40:00Z'});
 meta.state.medication_logs.push({id:'l1',pet_id:d.id,medication_id:'m1',dose_on:'2026-11-30',dose_time:'08:00',status:'skipped',created_at:'2026-11-30T00:05:00Z'});
 const docs=[['dA','假保險單','insurance'],['dB','假疫苗證明','vaccine'],['dC','假晶片','microchip']].map(([id,title,category])=>({id,pet_id:d.id,category,title,doc_date:'2026-01-01',note:'',mime_type:'application/pdf',size_bytes:1000,file_name:'x.pdf',created_at:t}));
 localStorage.setItem(DOC_KEY,JSON.stringify({version:1,docs}));
 localStorage.setItem('pawdays-doc-expiry:'+mcScope(),JSON.stringify({dA:'2026-11-29',dB:'2026-12-01',dC:'2026-12-20'}));
 const hr=(id,on,note)=>({id,pet_id:d.id,kind:'other',occurred_on:on,note,created_at:t});
 meta.state.health_records.push(hr('hs1','2026-10-20','🌸 生理週期開始'),hr('he1','2026-10-20','🌸 生理週期結束'),hr('hs2','2026-11-29','🌸 生理週期開始'));
 saveGuest();meta.tab='home';render()}"""
M="document.querySelector('.modal')?.innerText||''"
EN="localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});p.evaluate(SEED);p.wait_for_timeout(200)
      p.evaluate("handleAction('routineDone','r1','0')");p.wait_for_timeout(400)
      for en in (False,True):
        L=tag+(' en' if en else ' zh')
        if en:p.evaluate(EN);p.wait_for_timeout(150)
        # A1 expiry banner on Home: English uses ': ' and '; ' and says "1 day"
        ban=p.evaluate("document.querySelector('.mc-expiry')?.innerText||''")
        if en:ok('假保險單: Expired 1 day ago; 假疫苗證明: Expires in 1 day; 1 more' in ban and '：' not in ban and '；' not in ban,f'{L} A1 English banner punctuation and "1 day" {ban!r}')
        else:ok('假保險單：已過期 1 天；假疫苗證明：1 天後到期；還有 1 份' in ban,f'{L} A1 Chinese banner unchanged {ban!r}')
        h.layout(p,f'{L} A1 home')
        # A2 today log: the routine done at 19:00 shows 19:00 and sorts last, not "—" first
        p.evaluate("handleAction('mcTodayLog')");p.wait_for_timeout(200)
        rows=p.evaluate("[...document.querySelectorAll('[data-mc-log] li')].map(l=>l.innerText.replace(/\\s+/g,' '))")
        ok(len(rows)==4 and rows[0].startswith('08:05') and rows[-1].startswith('19:00') and '假梳毛' in rows[-1],f'{L} A2 routine row has its tick time and sorts by it {rows}')
        h.layout(p,f'{L} A2 today log');h.close(p)
        # A3 all pets: skipped is counted, the rainbow pet is listed last
        p.evaluate("handleAction('mcAllPets')");p.wait_for_timeout(200)
        pets=p.evaluate("[...document.querySelectorAll('[data-mc-all] [data-mc-pet]')].map(n=>[n.dataset.mcPet,n.querySelector('small').textContent])")
        ok([x[0] for x in pets][-1]=='c100-cat' and pets[1][0]=='c200-dog2',f'{L} A3 living pets first, rainbow pet last {pets}')
        ok(('1 skipped' if en else '略過 1') in pets[0][1],f'{L} A3 the skipped dose is counted {pets[0][1]!r}')
        h.layout(p,f'{L} A3 all pets');h.close(p)
        # A4 templates: in a browser that can only view trackers, the template shortcut is disabled and the action refuses
        p.evaluate("handleAction('customTrackers')");p.wait_for_timeout(250)
        st=p.evaluate("[document.querySelector('.modal [data-action=customDefine]')?.disabled,document.querySelector('.modal [data-mc-tpl]')?.disabled]")
        ok(st==[True,True],f'{L} A4 no Web Locks: 新增 and 範本 both disabled {st}')
        r=p.evaluate("handleAction('mcTemplate','water').then(()=>'opened',e=>e.message)")
        ok(r!='opened' and ('瀏覽器' in r if not en else 'browser' in r),f'{L} A4 the template action itself refuses with a message {r!r}')
        h.close(p)
        # A5 with Web Locks, a template fills the name and the character counter follows
        p.evaluate("Object.defineProperty(navigator,'locks',{value:{request:async(n,o,f)=>(typeof o==='function'?o:f)({})},configurable:true})")
        p.evaluate("handleAction('customTrackers')");p.wait_for_timeout(250);p.click('.modal [data-mc-tpl]');p.wait_for_timeout(200)
        p.click('.modal [data-action=mcTemplate][data-id=water]');p.wait_for_timeout(300)
        f=p.evaluate("(()=>{const f=document.querySelector('.modal form[data-form=customDefinition]');return [f.custom_name.value,f.custom_unit.value,f.innerText]})()")
        name='Daily water' if en else '每日喝水量'
        ok(f[0]==name and f[1]=='ml' and f'{len(name)} / 40' in f[2],f'{L} A5 template fills name/unit and the counter shows {len(name)} / 40')
        p.evaluate("delete navigator.locks");h.close(p)
        # B1 round 17 heat log: "1 day", "lasted 1 day"
        p.evaluate("handleAction('r17Heat')");p.wait_for_timeout(200);t=p.evaluate(M)
        ok(('1 day since the most recent start' in t and 'lasted 1 day' in t and '40 days after the previous start' in t) if en else ('距離最近一次開始：1 天' in t and '持續 1 天' in t),f'{L} B1 heat log counts')
        h.layout(p,f'{L} B1 heat');h.close(p)
        # B2 recap range and mood month: English separators
        p.evaluate("handleAction('r17Recap')");p.wait_for_timeout(200);rg=p.evaluate("document.querySelector('[data-r17-recap-range]').textContent")
        ok(rg==('假犬阿福 · 2026-11-01 to 2026-11-30' if en else '假犬阿福・2026-11-01 ～ 2026-11-30'),f'{L} B2 recap range {rg!r}');h.close(p)
        p.evaluate("handleAction('r17Moods')");p.wait_for_timeout(200);mo=p.evaluate("document.querySelector('[data-r17-cal-month]').textContent")
        ok(mo==('假犬阿福 · 2026-11' if en else '假犬阿福・2026-11'),f'{L} B2 mood month {mo!r}');h.close(p)
        # B3 number message: "1 decimal place"
        r=p.evaluate("(()=>{try{r17Num('1.25',0,10,'X',1)}catch(e){return e.message}})()")
        ok(r.endswith('(up to 1 decimal place)') if en else '最多 1 位小數' in r,f'{L} B3 decimals wording {r!r}')
        # B4 copied lists: English bullets and brackets
        p.evaluate("handleAction('r18Wish')");p.wait_for_timeout(200)
        if '假罐頭' not in p.evaluate(M):
          p.fill('.modal form[data-form=r18Add] [name=text]','假罐頭');p.click('.modal form[data-form=r18Add] button[type=submit]');p.wait_for_timeout(300)
        p.evaluate("window.__copied=null;handleAction('r18WishCopy')");p.wait_for_timeout(200);c=p.evaluate("window.__copied")or''
        ok(('\n• 假罐頭' in c) if en else ('\n・假罐頭' in c),f'{L} B4 to-buy list bullet {c!r}');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 market-care audit:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
