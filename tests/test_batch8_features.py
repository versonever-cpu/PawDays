"""Batch 8 (2026-11-05) front-end features, guest mode with fake data only (no network):
emergency info fields (validation, saved in profile_details.emergency, kept by restore validation), emergency
sheet + card PNG, lost-pet poster (validation; typed phone never stored), home birthday / joined banner,
vaccine & revisit overview, weekly review counts, memorial share card (memorial pets only), and every new
button opens without page errors.
Batch 9: the card avatar is read as bytes (IndexedDB / private storage download / loaded link) so it is drawn
instead of the emoji; unreadable photos still give a PNG with a visible note."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-05T09:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k],key:i=>Object.keys(__store)[i]??null,get length(){return Object.keys(__store).length}}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(R/'app.js').read_text())
    ev=page.evaluate
    sheet=lambda:page.locator('.modal').inner_text()
    ev("handleAction('addPet')");page.locator('[name=name]').fill('假小白');page.locator('form[data-form=pet] button[type=submit]').click()
    page.wait_for_function('meta.state.pets.length===1')
    # ---- emergency fields in the profile form
    ev("handleAction('petProfile',meta.state.pets[0].id)");page.wait_for_selector('[name=em_clinic]',state='attached')
    ev("document.querySelector('details.profile-group')&&(document.querySelector('details.profile-group').open=true)")
    page.locator('[name=microchip_no]').fill('ABC 123');page.locator('[name=em_clinic]').fill('假動物醫院')
    form="document.querySelector('[name=em_clinic]').form"
    r=ev(f"handleSubmit({form}).then(()=>'ok',e=>e.message)");assert '晶片號碼應為 10 到 15 位數字' in r,r
    page.locator('[name=microchip_no]').fill('900123456789012');page.locator('[name=em_clinic_phone]').fill('02-1234-5678')
    page.locator('[name=em_contact_name]').fill('假媽媽');page.locator('[name=em_contact_phone]').fill('0912-000-000')
    r=ev(f"handleSubmit({form}).then(()=>'ok',e=>e.message)");assert r=='ok',r
    e=ev("meta.state.pets[0].profile_details.emergency")
    assert ev("meta.state.pets[0].microchip_no")=='900123456789012'  # one microchip number, kept with the profile
    assert e=={'clinic':'假動物醫院','clinic_phone':'02-1234-5678','contact_name':'假媽媽','contact_phone':'0912-000-000'},e
    assert 'chip' in ev("(()=>{try{validateEmergency({chip:'x'.repeat(31)});return ''}catch(e){return 'chip'}})()")
    assert ev("validateEmergency({chip:'  '})") is None
    print('ok   emergency info validated and saved in profile_details.emergency')
    # ---- home: emergency button, sheet, card PNG
    ev("close();meta.tab='home';render()")
    page.locator('[data-action=emergencySheet]').click();page.wait_for_function("meta.modal==='緊急與走失'")
    assert '900123456789012' in sheet() and '假媽媽' in sheet()
    page.locator('.modal [data-action=emergencyCard]').click();page.wait_for_selector('.modal img.card-preview')
    assert ev("meta.cardFile?.type")=='image/png' and ev("meta.cardFile.size")>5000
    assert page.locator('.modal [data-card-download]').get_attribute('download').startswith('pawdays-emergency-')
    print('ok   emergency sheet lists saved info and renders a PNG card')
    # ---- lost poster
    ev("handleAction('emergencySheet')");page.locator('.modal [data-action=lostPoster]').click();page.wait_for_selector('form[data-form=lostPoster]')
    assert page.locator('[name=lost_phone]').input_value()=='0912-000-000','prefilled from emergency contact'
    pf="document.querySelector('form[data-form=lostPoster]')"
    page.locator('[name=lost_phone]').fill('abc')
    r=ev(f"handleSubmit({pf}).then(()=>'ok',e=>e.message)");assert '最後出現地點' in r,r
    page.locator('[name=lost_place]').fill('假公園附近')
    r=ev(f"handleSubmit({pf}).then(()=>'ok',e=>e.message)");assert '電話' in r,r
    page.locator('[name=lost_phone]').fill('0988-111-222')
    r=ev("(()=>{try{lostPosterValues({lost_on:'2026-11-09',lost_place:'x',lost_phone:'0988111222'});return 'ok'}catch(e){return e.message}})()");assert '晚於今天' in r,r
    page.locator('[name=lost_on]').fill('2026-11-04');page.locator('[name=lost_features]').fill('紅色項圈')
    r=ev(f"handleSubmit({pf}).then(()=>'ok',e=>e.message)");assert r=='ok',r
    page.wait_for_selector('.modal img.card-preview')
    assert ev("meta.cardFile.name")=='pawdays-lost-2026-11-04.png'
    dump=ev("JSON.stringify(__store)+JSON.stringify(meta.state)")
    assert '0988-111-222' not in dump and '假公園附近' not in dump,'poster inputs are never stored'
    ev("meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,stopped_on:'2026-11-01'}")
    r=ev("Promise.resolve().then(()=>handleAction('lostPoster')).then(()=>'ok',e=>e.message)");assert '紀念模式' in r,r
    ev("meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,stopped_on:null};close()")
    print('ok   lost poster validated, rendered, typed phone/place never stored; memorial pets refused')
    # ---- celebration banner
    ev("meta.state.pets[0].birthday='2020-11-05';meta.state.pets[0].joined_on='2025-11-07';meta.tab='home';render()")
    t=page.locator('.celebration-banner').inner_text();assert '今天是假小白的生日（6 歲）' in t and '再 2 天就是假小白的收編日' in t,t
    ev("meta.state.pets[0].birthday='2020-12-25';meta.state.pets[0].joined_on='2026-11-07';render()")
    assert page.locator('.celebration-banner').count()==0,'first-year joined day and far birthday: no banner'
    ev("meta.state.pets[0].birthday='2020-11-05';meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,stopped_on:'2026-11-01'};render()")
    assert page.locator('.celebration-banner').count()==0 and page.locator('[data-action=emergencySheet]').count()==0,'memorial: no banner, no lost/emergency entry'
    print('ok   birthday/joined banner (today, 3-day countdown), hidden in memorial mode')
    # ---- memorial share card
    ev("meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,memorial_words:[{id:'w1',text:'謝謝你陪我（假）',created_at:'2026-11-02T10:00:00Z'}]};render()")
    page.locator('[data-action=memorialShare]').click();page.wait_for_selector('form[data-form=memorialShare]')
    page.locator('form[data-form=memorialShare] [name=with_words]').check()
    r=ev("handleSubmit(document.querySelector('form[data-form=memorialShare]')).then(()=>'ok',e=>e.message)");assert r=='ok',r
    page.wait_for_selector('.modal img.card-preview');assert ev("meta.cardFile.name").startswith('pawdays-memorial-')
    ev("meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,stopped_on:null};close();render()")
    r=ev("Promise.resolve().then(()=>handleAction('memorialShare')).then(()=>'ok',e=>e.message)");assert '紀念模式' in r,r
    print('ok   memorial share card only for memorial pets, optional latest words')
    # ---- overview and weekly review with fake records
    pid=ev("meta.state.pets[0].id")
    ev("""(pid=>{const S=meta.state;
      S.health_records.push({id:'h1',pet_id:pid,kind:'vaccine',occurred_on:'2026-10-01',note:'假疫苗 A'},{id:'h2',pet_id:pid,kind:'visit',occurred_on:'2026-11-03',note:'假回診',next_visit_at:'2026-11-10T10:30:00+08:00',clinic_name:'假動物醫院'});
      S.care_routines=[{id:'r1',pet_id:pid,kind:'deworm',title:'假驅蟲',next_due_on:'2026-11-01',paused:false,last_done_on:'2026-10-01'},{id:'r2',pet_id:pid,kind:'bath',title:'洗澡',next_due_on:'2026-11-06',paused:false}];
      S.diary_entries.push({id:'d1',pet_id:pid,occurred_on:'2026-11-04',note:'假日記',mood:'happy'},{id:'d0',pet_id:pid,occurred_on:'2026-10-20',note:'舊',mood:'happy'});
      S.walk_sessions.push({id:'w1',pet_id:pid,started_at:'2026-11-04T08:00:00+08:00',duration_seconds:1800});
      S.fund_transactions.push({id:'f1',pet_id:pid,kind:'expense',amount_minor:500,occurred_on:'2026-11-03',category:'food'},{id:'f2',pet_id:pid,kind:'deposit',amount_minor:900,occurred_on:'2026-11-03'});
      S.health_observations=(S.health_observations||[]).concat([{id:'o1',pet_id:pid,kind:'water',status:'usual',occurred_on:'2026-11-04',occurred_at:'2026-11-04T08:00:00+08:00',utc_offset_minutes:480},{id:'o2',pet_id:pid,kind:'stool',status:'formed',occurred_on:'2026-11-04',occurred_at:'2026-11-04T08:05:00+08:00',utc_offset_minutes:480}]);
      meta.tab='health';render()})('%s')"""%pid)
    page.locator('[data-action=visitOverview]').click();page.wait_for_function("meta.modal==='疫苗與回診總覽'")
    t=sheet();assert '2026-11-10 10:30' in t and '假驅蟲' in t and '已過預定日 2026-11-01' in t and '假疫苗 A' in t and '洗澡' not in t,t
    assert '不提供施打時程建議' in t
    ev("close()");page.locator('[data-action=weeklyReview]').click();page.wait_for_function("meta.modal==='本週回顧'")
    d=ev("weeklyReviewData(meta.state.pets[0])")
    assert d['diary']==1 and d['walks']==1 and d['minutes']==30 and d['observations']==2 and d['observationDays']==1 and d['spend']==500 and d['health']==1,d
    t=sheet();assert '10/30 ～ 11/5' in t and '不代表健康狀態' in t,t
    print('ok   vaccine & revisit overview and weekly review counts from fake records')
    # ---- batch 9: card avatar uses the pet photo instead of falling back to the emoji
    def png(rgb):
        return ev("""(rgb=>new Promise(r=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.fillStyle=rgb;x.fillRect(0,0,64,64);c.toBlob(b=>b.arrayBuffer().then(a=>r(Array.from(new Uint8Array(a)))),'image/png')}))""",rgb)
    blue,green=bytes(png('rgb(0,0,255)')),bytes(png('rgb(0,200,0)'))
    page.route('https://photos.example/blocked.png',lambda r:r.fulfill(status=403,body='denied',headers={'Access-Control-Allow-Origin':'*'}))  # a link the browser cannot read (WebKit reports aborted/CORS fetches as page errors, so use a 403)
    page.route('https://photos.example/cors.png',lambda r:r.fulfill(status=200,content_type='image/png',body=blue,headers={'Access-Control-Allow-Origin':'*'}))
    page.route('https://photos.example/expired.png',lambda r:r.fulfill(status=400,body='expired',headers={'Access-Control-Allow-Origin':'*'}))
    pixel="""async()=>{const b=await createImageBitmap(meta.cardFile);const c=document.createElement('canvas');c.width=b.width;c.height=b.height;const x=c.getContext('2d');x.drawImage(b,0,0);return Array.from(x.getImageData(158,240,1,1).data)}"""
    def card(url):
        ev("""(u=>{const p=meta.state.pets[0];p.avatar_media_id='av1';meta.state.media_assets=(meta.state.media_assets||[]).filter(m=>m.id!=='av1').concat([{id:'av1',pet_id:p.id,object_path:'local:av1',created_at:'2026-11-01T00:00:00Z'}]);meta.photoUrls.av1=u;close()})""",url)
        ev("cardFileBefore=meta.cardFile")
        ev("handleAction('emergencySheet')");page.locator('.modal [data-action=emergencyCard]').click()
        page.wait_for_function("meta.cardFile&&meta.cardFile!==cardFileBefore&&document.querySelector('.modal img.card-preview')")
        return ev(pixel)
    ev("""window.cardFileBefore=null""")
    red_url=ev("""new Promise(r=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.fillStyle='rgb(255,0,0)';x.fillRect(0,0,64,64);c.toBlob(b=>r(URL.createObjectURL(b)),'image/png')})""")
    px=card(red_url);assert ev("meta.cardPhotoDrawn") is True and px[0]>230 and px[1]<30 and px[2]<30,px
    assert '沒有載入到大頭照' not in sheet()
    print('ok   on-device avatar (blob link) is drawn on the card, not the emoji')
    px=card('https://photos.example/cors.png');assert ev("meta.cardPhotoDrawn") is True and px[2]>230 and px[0]<30,px
    print('ok   cross-origin avatar link is read as bytes first, drawn without tainting the canvas')
    px=card('https://photos.example/blocked.png');assert ev("meta.cardPhotoDrawn") is False and not (px[2]>200 and px[0]<30),px
    assert '沒有載入到大頭照' in sheet() and ev("meta.cardFile.type")=='image/png'
    print('ok   unreadable avatar: PNG still produced with the emoji and a visible note')
    # cloud: expired signed link, but the private storage download still returns the bytes
    r=ev("""(async()=>{const g=window.getClient,m=meta.mode,ig=window.idbGet;const green=new Blob([new Uint8Array(%s)],{type:'image/png'});
      meta.state.media_assets.find(x=>x.id==='av1').object_path='u/pet/av1.png';meta.photoUrls.av1='https://photos.example/expired.png';
      window.getClient=async()=>({storage:{from:()=>({download:async path=>path==='u/pet/av1.png'?{data:green,error:null}:{data:null,error:{message:'x'}}})}});
      meta.mode='cloud';try{const img=await cardPhoto(meta.state.pets[0]);const c=document.createElement('canvas');c.width=c.height=8;const x=c.getContext('2d');x.drawImage(img,0,0,8,8);return [img.width,...x.getImageData(4,4,1,1).data]}
      finally{meta.mode=m;window.getClient=g}})()"""%list(green))
    assert r[0]==64 and r[2]>150 and r[1]<30,r
    r=ev("""(async()=>{const g=window.getClient,m=meta.mode;window.getClient=async()=>({storage:{from:()=>({download:async()=>({data:new Blob(['<html>'],{type:'text/html'}),error:null})})}});meta.mode='cloud';
      try{return await cardPhoto(meta.state.pets[0])}finally{meta.mode=m;window.getClient=g}})()""")
    assert r is None,'non-image download and expired link: emoji fallback'
    ev("delete meta.state.pets[0].avatar_media_id;delete meta.photoUrls.av1;close()")
    print('ok   cloud: expired signed link still works through the private storage download; non-image bytes refused')
    # ---- restore validation keeps a bad emergency object out
    r=ev("(()=>{try{validateEmergency({contact_phone:'<script>'});return 'accepted'}catch(e){return e.message}})()");assert '格式不正確' in r,r
    assert not errors,errors
    browser.close()
print('PASS batch 8 features: emergency info/card, lost poster, celebration banner, overview, weekly review, memorial card')
