"""C100-061..070 (#31): vet prep pack, care handoff card, emergency card and lost-pet poster, after Claude's own checks.
One living fake dog with fake emergency info and one rainbow fake cat, 390px, light and dark. Verify only: date range,
unrecorded days, who is named, privacy toggles, the editable text preview, real PNG pixels, a long printable document,
cancelled sharing, the lost poster preview saying nothing was sent or saved, and the rainbow pet's entry points."""
from pathlib import Path
import os, shutil, sys, struct, base64
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
fails=[];notes=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
def boot(pw,dark):
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light')
    p.clock.set_fixed_time('2026-11-30T19:00:00+08:00');errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k],key:i=>Object.keys(__store)[i]??null,get length(){return Object.keys(__store).length}}});window.PAWDAYS_CONFIG={};
      window.__copied=null;Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__copied=t}},configurable:true})}""")
    p.add_script_tag(content=(ROOT/'app.js').read_text())
    p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button:not([type=button])').click()
    p.wait_for_function('meta.state.pets.length===1')
    p.evaluate(SEED);p.wait_for_timeout(150)
    return b,p,errs
SEED="""()=>{const d=currentPet(),t='2026-11-30T03:00:00.000Z';
 d.profile_details={...(d.profile_details||{}),emergency:{chip:'900000000000001',clinic:'假動物醫院',clinic_phone:'02-0000-0000',contact_name:'假媽媽',contact_phone:'0900-000-000'}};
 const hr=(id,on,note)=>({id,pet_id:d.id,kind:'visit',occurred_on:on,note,created_at:t,clinic_name:'假動物醫院'});
 meta.state.health_records.push(hr('h1','2026-11-01','假回診一'),hr('h2','2026-11-20','假回診二'),hr('h3','2026-11-29','假回診三'));
 const ob=(id,on,k,s)=>({id,pet_id:d.id,kind:k,status:s,occurred_at:on+'T03:00:00.000Z',occurred_on:on,utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t});
 meta.state.health_observations.push(ob('o1','2026-11-30','water','usual'),ob('o2','2026-11-28','stool','soft'));
 meta.state.medications.push({id:'m1',pet_id:d.id,name:'假藥一號',dose:'半顆',instructions:'',reminder_time:'08:00',start_on:'2026-11-24',active:true,created_at:t});
 meta.state.pets.push({id:'c100-cat',name:'彩虹假貓咪咪',species:'cat',joined_on:'2015-01-01',fund_target_minor:0,profile_details:{stopped_on:'2026-10-01',emergency:{chip:'900000000000002'}}});
 saveGuest();meta.tab='home';render()}"""
def text(p):return p.locator('#care-handoff-text').input_value()
def close(p):p.evaluate("close&&close()");p.wait_for_timeout(100)
def layout(p,tag):
    r=p.evaluate("""()=>{const m=document.querySelector('.modal')||document.getElementById('screen');
      const small=[...m.querySelectorAll('button:not([hidden]),a.button')].filter(e=>e.offsetParent&&!e.disabled&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.trim().slice(0,14));
      const cut=[...m.querySelectorAll('button,label,summary,a.button')].filter(e=>e.offsetParent&&!e.closest('.pd-ic,[data-ic]')&&e.textContent.trim().length>2&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!=='visible').map(e=>e.textContent.trim().slice(0,14));
      return {over:document.documentElement.scrollWidth>innerWidth,small,cut}}""")
    ok(not r['over'] and not r['cut'],f'{tag}: 390px, no sideways scroll, no clipped text {r["cut"][:4]}')
    ok(not r['small'],f'{tag}: buttons at least 44px tall {r["small"][:5]}')
PIX="""async()=>{const r=await fetch(meta.cardUrl),b=await r.blob(),bm=await createImageBitmap(b),c=document.createElement('canvas');c.width=bm.width;c.height=bm.height;const x=c.getContext('2d');x.drawImage(bm,0,0);
 const d=x.getImageData(0,0,c.width,c.height).data,seen=new Set();let dark=0;for(let i=0;i<d.length;i+=4*97){seen.add(d[i]>>4<<8|d[i+1]>>4<<4|d[i+2]>>4);if(d[i]+d[i+1]+d[i+2]<200)dark++}
 const head=Array.from(new Uint8Array(await b.slice(0,24).arrayBuffer()));return {type:b.type,w:bm.width,h:bm.height,colors:seen.size,dark,head}}"""
def png_ok(info,w,h):
    sig=bytes(info['head'][:8])==b'\x89PNG\r\n\x1a\n';iw,ih=struct.unpack('>II',bytes(info['head'][16:24]))
    return sig and info['type']=='image/png' and (iw,ih)==(w,h)==(info['w'],info['h']) and info['colors']>=4 and info['dark']>20
for dark in (False,True):
    T='dark' if dark else 'light'
    with sync_playwright() as pw:
        b,p,errs=boot(pw,dark)
        # 061 vet pack date range
        p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(300);v=text(p)
        ok(all(x in v for x in ['假回診一','假回診二','假回診三']),f'{T} 061 no range: the last health records are listed')
        layout(p,f'{T} 061 vet pack sheet')
        p.locator('.modal details.batch-more summary').first.click();p.fill('#vet-from','2026-11-15');p.fill('#vet-to','2026-11-25')
        p.locator('[data-action=vetSummaryFilter]').click();p.wait_for_timeout(300);v=text(p)
        ok('假回診二' in v and '假回診一' not in v and '假回診三' not in v and '【健康紀錄（11/15 ～ 11/25）】' in v and '（11/15–11/25）' in v,f'{T} 061 11/15～11/25 keeps only 11/20; records and observations both say the range')
        p.fill('#vet-from','2026-11-26');p.fill('#vet-to','2026-11-20');p.locator('[data-action=vetSummaryFilter]').click();p.wait_for_timeout(250)
        msg=p.evaluate("document.getElementById('toast')?.textContent||''")
        ok('開始日期不可晚於結束日期' in msg and '假回診二' in text(p),f'{T} 061 a reversed range is refused with a message and the preview stays {msg!r}')
        p.fill('#vet-from','2026-12-05');p.fill('#vet-to','');p.locator('[data-action=vetSummaryFilter]').click();p.wait_for_timeout(250)
        ok('今天或之前' in p.evaluate("document.getElementById('toast')?.textContent||''"),f'{T} 061 a future start date is refused')
        # 062 unrecorded days: observations say how many days have records and that no record is not normal
        close(p);p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(300);v=text(p)
        ok('7 天中 1 天有記錄' in v and '沒有記錄：食慾、尿尿、嘔吐、精神' in v and '沒有記錄不代表正常' in v,f'{T} 062 observation days: 1 of 7 recorded, the unrecorded kinds are named, no record ≠ normal')
        ok('未記錄（沒有紀錄不代表沒有活動）' in v and '尚無體重紀錄' in v,f'{T} 062 activity and weight say 未記錄 instead of 0')
        med=[l for l in v.split('\n') if '假藥一號' in l][0]
        notes.append(med)
        print(f'note {T} 062 finding handed to the owner (not asserted, so a fix will not break this test): {med!r}')
        # 063 who is named: no account, email or internal id in the text; the printable copy says it was compiled from the owner's records
        ok(not any(x in v for x in ['@','local-','owner_id','recorded_by','guest']),f'{T} 063 the shared text names no account, email or internal id')
        # 064 privacy toggles on the handoff card: chip and the emergency contact can be left out
        close(p);p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(300);v=text(p)
        ok('900000000000001' in v and '0900-000-000' in v,f'{T} 064 handoff card starts with the chip and backup contact you filled in')
        p.locator('.modal details.share-options summary').click();p.wait_for_timeout(100)
        labels=p.evaluate("[...document.querySelectorAll('[data-share-part]')].map(c=>c.closest('label')?.textContent.trim())")
        ok(any('晶片號碼（敏感資訊）' in (x or '') for x in labels),f'{T} 064 the chip toggle is labelled 敏感資訊 {labels}')
        p.locator('[data-share-part=chip]').uncheck();p.wait_for_timeout(150)
        p.locator('label:has-text("緊急聯絡人") [data-share-part]').uncheck();p.wait_for_timeout(150);v=text(p)
        ok('900000000000001' not in v and '0900-000-000' not in v and '假藥一號' in v,f'{T} 064 unticking 晶片 and 緊急聯絡人 removes both; other sections stay')
        layout(p,f'{T} 064 handoff sheet with options open')
        # 065 text preview: a manual edit is kept; changing the sections afterwards asks first and locks sharing
        box=p.locator('#care-handoff-text');box.fill(v+'\n假的手寫補充');p.locator('[data-share-part=chip]').check();p.wait_for_timeout(200)
        st=p.evaluate("({warn:!!document.querySelector('[data-share-warning]'),locked:document.querySelector('[data-action=shareCareText]').disabled,kept:document.getElementById('care-handoff-text').value.includes('假的手寫補充')})")
        ok(st=={'warn':True,'locked':True,'kept':True},f'{T} 065 after a manual edit, changing sections warns, locks 分享 and keeps the edit {st}')
        p.evaluate("handleAction('keepShareEdits')");p.wait_for_timeout(150)
        st=p.evaluate("({locked:document.querySelector('[data-action=shareCareText]').disabled,kept:document.getElementById('care-handoff-text').value.includes('假的手寫補充')})")
        ok(st=={'locked':False,'kept':True},f'{T} 065 「保留手動修改」 unlocks sharing with the edit kept {st}')
        # 068 cancelled sharing: AbortError → nothing copied, no error, sheet still open; other failures fall back to copy
        p.evaluate("()=>{navigator.share=async()=>{throw new DOMException('cancel','AbortError')};window.__copied=null}")
        p.locator('[data-action=shareCareText]').click();p.wait_for_timeout(250)
        st=p.evaluate("({copied:window.__copied,open:!!document.getElementById('care-handoff-text'),toast:document.getElementById('toast')?.textContent||''})")
        ok(st['copied'] is None and st['open'] and '失敗' not in st['toast'] and '錯誤' not in st['toast'],f'{T} 068 cancelling the share sheet copies nothing and shows no error {st}')
        p.evaluate("()=>{navigator.share=async()=>{throw new Error('假的分享失敗')};window.__copied=null}")
        p.locator('[data-action=shareCareText]').click();p.wait_for_timeout(250)
        st=p.evaluate("({t:document.getElementById('toast')?.textContent||'',kept:document.getElementById('care-handoff-text').value.includes('假的手寫補充')})")
        ok('分享未完成' in st['t'] and '複製' in st['t'] and st['kept'],f'{T} 068 a failed share says so, offers copy／download, and keeps the edited text {st}')
        # 063/067 printable document of a long text: everything is in it, wraps at 390px, names the source
        long='\n'.join(f'第 {i} 行 假的長篇照護說明，'+'很長的字'*20 for i in range(1,201))
        box.fill(long);p.evaluate("handleAction('prepareCareDocument')");p.wait_for_timeout(200)
        href=p.locator('[data-care-document] a[download]').get_attribute('href')
        doc=p.evaluate("async u=>await (await fetch(u)).text()",href)
        ok('第 1 行' in doc and '第 200 行' in doc and 'white-space:pre-wrap' in doc and 'overflow-wrap:anywhere' in doc and '@page{size:A4' in doc,f'{T} 067 the printable file holds all 200 lines and wraps long lines (A4)')
        ok('由飼主記錄整理' in doc,f'{T} 063 the printable copy says it was compiled from the owner\'s own records')
        q=b.new_page(viewport={'width':390,'height':844});q.set_content(doc.lstrip('﻿'));over=q.evaluate("document.documentElement.scrollWidth>innerWidth");q.close()
        ok(not over,f'{T} 067 the printable file has no sideways scroll at 390px')
        # 066 PNG content: emergency card and lost poster are real PNGs of the right size with drawn content
        close(p);p.evaluate("handleAction('emergencyCard')");p.wait_for_function("!!document.querySelector('.card-preview')",timeout=10000)
        info=p.evaluate(PIX);ok(png_ok(info,1080,680),f'{T} 066 emergency card is a 1080×680 PNG with drawn text {dict((k,info[k]) for k in ("type","w","h","colors","dark"))}')
        layout(p,f'{T} 066 emergency card preview')
        # 069 lost poster preview: says it is not uploaded or saved; the typed place and phone are stored nowhere
        close(p);p.evaluate("handleAction('lostPoster')");p.wait_for_timeout(200);f=p.locator('form[data-form=lostPoster]')
        ok('不會保存' in p.locator('.modal').last.inner_text(),f'{T} 069 the form says the details are not saved')
        f.locator('[name=lost_place]').fill('假公園東側入口');f.locator('[name=lost_phone]').fill('abc');f.locator('button[type=submit]').click();p.wait_for_timeout(250)
        t=p.evaluate("document.getElementById('toast')?.textContent||''")
        ok(t.startswith('操作失敗：') and '電話' in t and '未能儲存' not in t,f'{T} 069 fix: a bad phone says 操作失敗, not 未能儲存 — the poster saves nothing ({t})')
        f.locator('[name=lost_phone]').fill('0911-111-111');f.locator('button[type=submit]').click()
        p.wait_for_function("!!document.querySelector('.card-preview')",timeout=10000);info=p.evaluate(PIX);pv=p.locator('.modal').last.inner_text()
        ok(info['type']=='image/png' and info['colors']>=4 and info['dark']>20,f'{T} 066 lost poster PNG has drawn content {info["w"]}×{info["h"]}')
        ok('不會上傳' in pv and '不會保存' in pv,f'{T} 069 preview says the image is made on this phone, not uploaded, phone not saved')
        notes.append(pv.split('\n')[-1])
        stored=p.evaluate("JSON.stringify(window.__store)+JSON.stringify(meta.state)")
        ok('假公園東側入口' not in stored and '0911-111-111' not in stored,f'{T} 069 the typed place and phone are stored nowhere (localStorage or records)')
        layout(p,f'{T} 069 lost poster preview')
        # 068 card share cancelled vs failed
        p.evaluate("()=>{meta.cardFile=meta.cardFile||new File([new Blob(['x'])],'x.png',{type:'image/png'});navigator.share=async()=>{throw new DOMException('cancel','AbortError')}}")
        r=p.evaluate("cardShare().then(()=>'ok',e=>e.message)")
        ok(r=='ok',f'{T} 068 cancelling the picture share is quiet ({r})')
        p.evaluate("()=>{navigator.share=async()=>{throw new Error('x')}}");r=p.evaluate("cardShare().then(()=>'ok',e=>e.message)")
        ok('下載 PNG' in r,f'{T} 068 a failed picture share points to 下載 PNG ({r})')
        # 070 rainbow cat: no lost poster entry, and the action itself refuses; the emergency info stays viewable
        close(p);p.evaluate("changePet('c100-cat')");entry={}
        for tb in ['home','health','diary','activity','fund','memories']:
            p.evaluate(f"meta.tab='{tb}';render()");p.wait_for_timeout(150)
            entry[tb]=p.locator('#screen [data-action=emergencySheet], #screen [data-action=lostPoster]').count()
        ok(not any(entry.values()),f'{T} 070 rainbow cat: no 緊急／走失 or lost poster entry on any tab {entry}')
        r=p.evaluate("(async()=>{try{await handleAction('lostPoster');return document.querySelector('form[data-form=lostPoster]')?'opened':'none'}catch(e){return e.message}})()")
        ok(r!='opened',f'{T} 070 rainbow cat: the lost poster action itself refuses ({r})')
        close(p);p.evaluate("emergencySheet()");p.wait_for_timeout(150)
        notes.append('070 sheet opened by code still lists the poster button: '+str(p.locator('.modal [data-action=lostPoster]').count()))
        close(p);p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(250);v=text(p) if p.locator('#care-handoff-text').count() else ''
        ok('假藥一號' not in v and '假犬阿福' not in v,f'{T} 070 rainbow cat\'s handoff text has none of the dog\'s data')
        ok(not errs,f'{T} no page errors {errs[:2]}')
        b.close()
print('notes:',notes[:3])
print('C100 handoff:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
