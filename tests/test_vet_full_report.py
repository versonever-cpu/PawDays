"""完整看診報告 preview and A4 layout, on fake data only (Chromium, or WebKit with PAWDAYS_BROWSER=webkit).
Checks the numbers against the seed, not just that text appears. The PDF page checks need Chromium and pdftotext."""
import os, pathlib, re, shutil, subprocess, sys, tempfile, types
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text();h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
WK=os.environ.get('PAWDAYS_BROWSER')=='webkit';SHOTS=os.environ.get('VR_SHOTS');fails=0;n=0
def ok(c,msg):
    global fails,n;n+=1
    if not c:fails+=1;print('FAIL',msg)
# Today is 2026-11-30. 90 days start on 2026-09-02.
SEED="""()=>{const d=currentPet(),day=n=>addDays('2026-11-30',-n),t=n=>day(n)+'T02:00:00.000Z',S=meta.state;d.birthday='2020-01-01';d.allergies='假過敏<b>雞肉</b>';
 S.health_records=[];S.health_observations=[];S.medications=[];S.medication_logs=[];
 for(let i=0;i<13;i++)S.health_records.push({id:'w'+i,pet_id:d.id,kind:'weight',occurred_on:day(84-i*7),weight_kg:10+i*0.1,note:'',created_at:t(84-i*7)});
 S.health_records.push({id:'v1',pet_id:d.id,kind:'visit',occurred_on:day(3),note:'假回診內容',clinic_name:'假動物醫院',created_at:t(3)},{id:'old',pet_id:d.id,kind:'visit',occurred_on:day(120),note:'期間外回診',created_at:t(120)});
 const ob=(i,n,k,s,x)=>S.health_observations.push({id:'o'+i,pet_id:d.id,kind:k,status:s,occurred_at:t(n),occurred_on:day(n),utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t(n),updated_at:t(n),...x});
 for(let i=0;i<14;i++)ob(i,i*2,i%2?'stool':'vomit',i%2?'soft':'happened',{note:'假觀察'+i+(i===0?'<img src=x onerror=window.__xss=1>':'')});
 S.health_observations.push({...S.health_observations[0],id:'gone',note:'已撤回觀察',withdrawn_at:t(0)});
 S.medications.push({id:'mA',pet_id:d.id,name:'假藥甲',dose:'半顆',instructions:'飯後',reminder_time:'08:00',start_on:day(89),active:true,created_at:t(89)},
  {id:'mB',pet_id:d.id,name:'假藥乙',dose:'',instructions:'',reminder_time:'20:00',active:true,created_at:t(4)},
  {id:'mC',pet_id:d.id,name:'停用假藥',dose:'',instructions:'',reminder_time:'09:00',start_on:day(60),active:false,created_at:t(60)},
  {id:'mD',pet_id:d.id,name:'未開始假藥',dose:'',instructions:'',reminder_time:'09:00',start_on:'2026-12-20',active:true,created_at:t(1)});
 for(let i=1;i<=10;i++)S.medication_logs.push({id:'l'+i,pet_id:d.id,medication_id:'mA',dose_on:day(i),dose_time:'08:00',status:i===5?'skipped':'taken',note:i===5?'假備註吐藥':null,given_at:i===2?day(2)+'T00:30:00Z':null,created_at:t(i)});
 S.medication_logs.push({id:'lC',pet_id:d.id,medication_id:'mC',dose_on:day(6),dose_time:'09:00',status:'taken',created_at:t(6)});
 const other=S.pets.find(p=>p.id!==d.id);S.health_observations.push({...S.health_observations[1],id:'cat',pet_id:other.id,note:'別隻的觀察'});
 const c=document.createElement('canvas');c.width=1600;c.height=900;const x=c.getContext('2d');x.fillStyle='#386';x.fillRect(0,0,1600,900);x.fillStyle='#fff';x.font='200px sans-serif';x.fillText('PHOTO',400,500);
 const u=c.toDataURL('image/png');for(let i=0;i<14;i++){S.media_assets.push({id:'p'+i,pet_id:d.id,observation_id:'o'+i,object_path:'local:p'+i,created_at:t(i)});meta.photoUrls['p'+i]=u}
 localStorage.setItem(vqKey(),JSON.stringify(['假問題一']));saveGuest();render()}"""
def start(pw,dark=False,width=390,en=False):
    b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':width,'height':844});p.evaluate(SEED)
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
    p.evaluate("handleAction('vetSummary')");p.wait_for_selector('[data-vr=open]');return b,p,errs
def toast(p):return p.evaluate("document.getElementById('toast')?.textContent||''")
def doc(p):return p.frame_locator('.vr-paper iframe')
def preview(p):
    p.locator('[data-vr=preview]').click();p.wait_for_selector('.vr-paper iframe');p.wait_for_function("document.querySelector('.vr-paper iframe').contentDocument?.querySelector('footer')")
    p.wait_for_timeout(150);return doc(p).locator('body').inner_text()
def days(p,k):p.locator(f'[data-vr=days][data-n="{k}"]').click()
def cells(p,col):return p.evaluate("c=>[...document.querySelector('.vr-paper iframe').contentDocument.querySelectorAll('[data-part=meds] tbody tr')].map(r=>[r.cells[0].innerText,r.cells[c].innerText])",col)
GAPS="""()=>{const v=[...document.querySelectorAll('.vr')].find(e=>!e.hidden),q=[...v.querySelectorAll('button,a.button,input:not([type=checkbox]),textarea,label')].filter(e=>e.offsetParent&&!e.matches('label.field'));
 return {over:document.documentElement.scrollWidth>innerWidth||document.querySelector('.modal').scrollWidth>document.querySelector('.modal').clientWidth+1,
  small:q.filter(e=>e.getBoundingClientRect().height<43.5).map(e=>e.textContent.trim().slice(0,20)),cut:q.filter(e=>e.matches('button,a')&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)}}"""
def layout(p,tag):
    g=p.evaluate(GAPS);ok(not g['over'],tag+' no sideways scroll');ok(not g['small'],f"{tag} 44px targets {g['small']}");ok(not g['cut'],f"{tag} nothing clipped {g['cut']}")
    if SHOTS:p.screenshot(path=f"{SHOTS}/{'wk-' if WK else ''}{tag}.png".replace(' ','-'))
with sync_playwright() as pw:
    b,p,errs=start(pw)
    # The pack keeps what was typed, and it is carried into the report.
    ta=p.locator('#care-handoff-text');typed=ta.input_value().replace('• 主要狀況：','• 主要狀況：假咳嗽三天');ta.fill(typed)
    p.locator('[data-vr=open]').click();ok(p.locator('#vr-now').input_value()=='• 主要狀況：假咳嗽三天','typed condition carried over, empty prompts left out')
    ok(not ta.is_visible(),'the pack is hidden while the report form is open')
    ok(p.locator('[data-vr-chip]').is_checked() is False and p.locator('[data-vr-contact]').is_checked() is False,'chip and contact are off by default')
    ok(p.locator('[data-vr-photos] input:checked').count()==0,'no photo is chosen for the owner')
    ok(p.locator('#vr-from').input_value()=='2026-11-17' and p.locator('#vr-to').input_value()=='2026-11-30','default is the last 14 days')
    layout(p,'form 390 zh')
    # 90 days, 12 photos
    days(p,90);ok(p.locator('#vr-from').input_value()=='2026-09-02' and p.locator('[data-vr=days][data-n="90"]').get_attribute('aria-pressed')=='true','90 days starts 2026-09-02')
    boxes=p.locator('[data-vr-photos] input');ok(boxes.count()==14,'14 photos offered')
    for i in range(12):boxes.nth(i).check()
    boxes.nth(12).click();ok(not boxes.nth(12).is_checked() and '12' in toast(p),'the 13th photo is refused with a message');ok('12／12' in p.locator('[data-vr-count]').inner_text(),'count shows 12／12')
    t=preview(p);layout(p,'preview 390 zh')
    ok('2026-09-02 ～ 2026-11-30（90 天）' in t and '假咳嗽三天' in t,'period and typed condition shown')
    a=cells(p,1);ok(len(a)==90 and a[0][0]=='2026-09-02' and a[-1][0]=='2026-11-30','all 90 days are in the medication table')
    got={k:sum(1 for _,v in a if k in v) for k in('已給','略過','沒有紀錄','尚未記錄','未排定')};ok(got=={'已給':9,'略過':1,'沒有紀錄':79,'尚未記錄':1,'未排定':0},f'medication A cells {got}')
    ok('已給 9、略過 1、沒有紀錄 80' in t,'medication A totals match the table')
    ok('實際 08:30' in dict(a)['2026-11-28'] and '假備註吐藥' in dict(a)['2026-11-25'],'actual time and dose note kept')
    c=dict(cells(p,2));ok('未排定' in c['2026-11-25'] and '沒有紀錄' in c['2026-11-26'],'a medication without a start date counts from the day it was added')
    c=dict(cells(p,3));ok('已給' in c['2026-11-24'] and '未排定' in c['2026-11-23'],'a stopped medication shows only its records')
    ok('未開始假藥' not in t,'a medication that has not started is left out')
    ok(doc(p).locator('[data-part=weight] circle').count()==13 and doc(p).locator('[data-part=weight] tbody tr').count()==13,'13 weights in curve and table');ok('+1.2 kg' in t,'weight change is 10 to 11.2')
    ok(all('假觀察%d'%i in t for i in range(14)) and '已撤回觀察' not in t and '別隻的觀察' not in t,'every observation of this pet, no withdrawn one, none of the other pet')
    ok('期間外回診' not in t and '假回診內容' in t and '假問題一' in t,'visits limited to the period; questions included')
    ok(re.search(r'2026-09-02\s*～ 2026-11-03\s*沒有紀錄（63 天）',t) is not None,'empty days are one 沒有紀錄 row with the right count')
    ok(doc(p).locator('figure img').count()==12 and p.evaluate("[...document.querySelector('.vr-paper iframe').contentDocument.querySelectorAll('figure img')].every(i=>i.naturalWidth===1000&&i.src.startsWith('data:image/jpeg'))"),'12 photos embedded at 1000px')
    ok('900000000000001' not in t and '0900-000-000' not in t and '02-0000-0000' not in t and '假媽媽' not in t,'no chip or contact unless ticked')
    ok('假過敏<b>雞肉</b>' in t and p.evaluate("window.__xss===undefined") and doc(p).locator('img[src=x]').count()==0,'typed markup is text')
    ok(not re.search('一切正常|狀況正常|異常偏|建議劑量|應該服用',t) and '不判斷正常或異常' in t,'no judgement, and the note says so')
    # print file
    link=p.locator('[data-vr-out=print]');href=link.get_attribute('href');html=p.evaluate("u=>fetch(u).then(r=>r.text())",href)
    ok('blob:' not in html and 'http' not in html.replace('http://www.w3.org',''),'the file has no links to storage');ok('onclick="print()"' in html,'the print page has a print button')
    ok(link.bounding_box()['x']>p.locator('[data-vr-view=preview] [data-vr=form]').bounding_box()['x'],'print is on the right, back on the left')
    w=p.evaluate("document.querySelector('.vr-paper iframe').getBoundingClientRect().width");p.locator('[data-vr=zoom]').click();ok(abs(p.evaluate("document.querySelector('.vr-paper iframe').getBoundingClientRect().width")-2*w)<2,'zoom doubles the page');layout(p,'zoomed 390 zh')
    if not WK:
        q=b.new_page();q.set_content(html);q.wait_for_timeout(300)
        with tempfile.TemporaryDirectory() as d:
            f=d+'/r.pdf';q.pdf(path=f,prefer_css_page_size=True)
            if SHOTS:shutil.copy(f,SHOTS+'/report-90d-12photos.pdf')
            size=q.evaluate("[document.body.scrollWidth,innerWidth]");txt=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True,check=True).stdout
        pages=[x for x in txt.split('\f') if x.strip()];ok(size[0]<=max(794,size[1]),'fits A4 width');ok(5<=len(pages)<=16,f'{len(pages)} A4 pages')
        ok(all(d in txt for d in p.evaluate("vrDays('2026-09-02','2026-11-30')")),'all 90 dates are in the PDF');ok('假藥甲' in txt and '體重曲線' in txt and '\ufffd' not in txt,'Traditional Chinese text survives in the PDF')
        med=[x for x in pages if len(re.findall(r'2026-\d\d-\d\d\s+08:00',x))>5];ok(len(med)>1 and all('假藥甲' in x for x in med),'the medication table header repeats on every page');q.close()
    # every owner-typed field stays text
    p.evaluate("()=>{const x='<img src=x>',S=meta.state;window.__keep=JSON.stringify(S);S.health_records.forEach(r=>{r.note+=x;r.clinic_name=x});S.medications.forEach(m=>{m.name+=x;m.dose+=x;m.instructions+=x});S.medication_logs.forEach(l=>l.note=x);const d=currentPet();d.name+=x;d.breed=x;d.birthday=x;localStorage.setItem(vqKey(),JSON.stringify([x]))}")
    raw=p.evaluate("()=>{const e=document.createElement('div');e.innerHTML=vrHtml(currentPet(),{from:'2026-09-02',to:'2026-11-30',now:'<img src=x>',parts:VR_PARTS.map(x=>x[0]),chip:true,contact:true},[{src:'data:,',caption:'<img src=x>'}],false);return [e.querySelectorAll('img[src=x]').length,e.textContent.split('<img src=x>').length-1]}")
    ok(raw[0]==0 and raw[1]>40,f'no owner-typed field becomes markup {raw}');p.evaluate("()=>{Object.assign(meta.state,JSON.parse(window.__keep));localStorage.setItem(vqKey(),JSON.stringify(['假問題一']))}")
    # back to edit, tick personal data, narrow parts
    p.locator('[data-vr-view=preview] [data-vr=form]').click();ok(p.locator('[data-vr-photos] input:checked').count()==12,'choices are kept when going back')
    ok(p.evaluate("u=>fetch(u).then(()=>false,()=>true)",href),'the old file is released when going back')
    p.wait_for_timeout(100);errs[:]=[e for e in errs if 'access control' not in e] # WebKit reports the refused fetch above as a page error
    p.locator('[data-vr-chip]').check();p.locator('[data-vr-contact]').check();days(p,7);p.locator('[data-vr-part=weight]').uncheck();t=preview(p)
    ok('900000000000001' in t and '0900-000-000' in t and '02-0000-0000' in t,'ticked personal data is shown');ok('體重曲線' not in t and '（7 天）' in t,'unticked part is left out')
    # wrong input
    p.locator('[data-vr-view=preview] [data-vr=form]').click()
    for f,to,word in(('2026-11-20','2026-11-10','開始日期'),('2026-08-01','2026-11-30','90'),('','2026-11-30','有效日期')):
        p.fill('#vr-from',f);p.fill('#vr-to',to);p.locator('[data-vr=preview]').click();p.wait_for_timeout(100);ok(word in toast(p) and p.locator('[data-vr-view=form]').is_visible(),f'refused {f}~{to}: {toast(p)}')
    # empty period, single day
    p.fill('#vr-from','2026-07-01');p.fill('#vr-to','2026-07-01');p.locator('[data-vr-part=weight]').check();t=preview(p);ok(t.count('沒有紀錄')>=3 and '沒有排定的用藥' in t,'an empty day says 沒有紀錄');p.locator('[data-vr-view=preview] [data-vr=form]').click()
    # unreadable photo is reported
    days(p,7);p.evaluate("document.querySelectorAll('[data-vr-photos] input:checked').forEach(i=>i.click());meta.photoUrls.p1='data:image/png;base64,AAAA'");p.locator('[data-vr-photos] input[value=p1]').check();p.locator('[data-vr-photos] input[value=p0]').check();preview(p)
    ok('1 張照片讀不到' in p.locator('[data-vr-view=preview]').inner_text() and doc(p).locator('figure').count()==1,'an unreadable photo is reported, the other stays')
    # back to the pack: text intact
    p.locator('[data-vr-view=preview] [data-vr=form]').click();p.locator('[data-vr=pack]').click();ok(ta.is_visible() and ta.input_value()==typed and p.locator('.modal-top h3').inner_text()=='看診準備包','the pack comes back with the typed text')
    # pet switched while open
    p.locator('[data-vr=open]').click();p.evaluate("meta.currentPet=meta.state.pets.find(x=>x.id!==currentPet().id).id");p.locator('[data-vr=preview]').click();p.wait_for_timeout(150);ok('已切換' in toast(p) and not p.locator('.vr-paper').count(),'no report after the pet changed')
    ok(p.evaluate("PD_BILLING_ON")is False,'billing stays off');ok(not errs,f'no page errors {errs[:2]}');b.close()
    for dark,width,en in((True,390,False),(False,320,False),(False,390,True),(True,320,True)):
        tag=f"{width} {'en' if en else 'zh'}{' dark' if dark else ''}";b,p,errs=start(pw,dark,width,en);p.locator('[data-vr=open]').click();p.wait_for_timeout(200);layout(p,'form '+tag)
        ui=p.locator('[data-vr-view=form]').inner_text();p.locator('[data-vr-photos] input').first.check();t=preview(p);layout(p,'preview '+tag);ui+=p.locator('[data-vr-view=preview]').inner_text()+p.locator('.modal-top h3').inner_text()
        if en:
            left=[x for x in re.findall(r'[\u4e00-\u9fff][^\n]*',ui)];ok(not left,f'{tag} form is English {left[:4]}')
            body=re.sub(r'假[^\s｜·]*|停用假藥|飯後|半顆','',t);left=re.findall(r'.{0,12}[\u4e00-\u9fff]+.{0,6}',body);ok(not left,f'{tag} report labels are English {left[:6]}');ok('No record' in t and 'Given' in t,f'{tag} English words present')
        ok(not errs,f'{tag} no page errors {errs[:2]}');b.close()
print(('WebKit' if WK else 'Chromium')+f' full vet report: {n-fails}/{n}');sys.exit(1 if fails else 0)
