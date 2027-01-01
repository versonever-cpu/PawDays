"""Memorial home extras: circular home avatar, words for the pet (add / empty / too long / two-tap delete /
show all / survives profile edit and backup validation), daily comfort line from the pet that rotates and
contains no medical wording, family members read-only, old cloud schema read-only. Fake guest data only."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-05T21:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('小白');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # circular avatar on the normal home
    radius=page.evaluate("getComputedStyle(document.querySelector('.pet-overview .hero .avatar')).borderRadius")
    assert radius=='50%' or radius.startswith('44'),radius
    badge=page.evaluate("(()=>{const a=document.querySelector('.pet-overview .hero .avatar').getBoundingClientRect(),b=document.querySelector('.pet-overview .hero .avatar-edit').getBoundingClientRect();return {ov:getComputedStyle(document.querySelector('.pet-overview .hero .avatar')).overflow,inside:b.right>a.left&&b.bottom>a.top}})()")
    assert badge['ov']=='visible' and badge['inside'],badge
    print('ok   home avatar is round, camera badge not clipped')
    # no memorial UI before a rainbow date
    assert page.locator('.memorial-words').count()==0 and page.locator('.memorial-comfort').count()==0
    page.evaluate("""()=>{const p=currentPet();p.joined_on='2016-01-01';p.profile_details={color:'#416b54',stopped_on:'2026-10-01'};saveGuest();meta.tab='home';render()}""")
    assert page.locator('.memorial-words').count()==1 and page.locator('.memorial-comfort').count()==1
    first=page.locator('[data-memorial-comfort]').inner_text()
    page.locator('[data-action=memorialComfortNext]').click()
    second=page.locator('[data-memorial-comfort]').inner_text()
    assert first!=second and second.startswith('「'),(first,second)
    allc=page.evaluate("MEMORIAL_COMFORT.join('')")
    for bad in ['藥','劑量','診斷','治療','醫','病']:
        assert bad not in allc,bad
    assert page.evaluate("MEMORIAL_COMFORT.length")>=20
    print('ok   comfort line from the pet, rotates, no medical wording')
    form=page.locator('form[data-form=memorialWord]')
    # empty submit is blocked (required + server-side check)
    r=page.evaluate("(()=>{const f=document.querySelector('form[data-form=memorialWord]');f.elements.text.value='   ';return handleSubmit(f).then(()=>'saved',e=>e.message)})()")
    assert '請先寫下' in r,r
    r=page.evaluate("(()=>{const f=document.querySelector('form[data-form=memorialWord]');f.elements.text.removeAttribute('maxlength');f.elements.text.value='想'.repeat(501);return handleSubmit(f).then(()=>'saved',e=>e.message)})()")
    assert '最多 500' in r,r
    for i,t in enumerate(['今天經過公園，好想你。','謝謝你陪我十年。\n下輩子還要當家人。','<b>不是粗體</b>','第四則']):
        page.locator('form[data-form=memorialWord] textarea').fill(t)
        page.locator('form[data-form=memorialWord] button[type=submit]').click()
        page.wait_for_function(f"memorialWords(currentPet()).length==={i+1}")
    words=page.evaluate("memorialWords(currentPet())")
    assert words[1]['text']=='謝謝你陪我十年。\n下輩子還要當家人。' and all(w['on']=='2026-11-05' for w in words),words
    assert page.locator('.memorial-word').count()==3 and '看全部 4 則' in page.locator('.memorial-words').inner_text()
    assert page.locator('.memorial-word b').count()==0,'escaped'
    # after a save the whole page is redrawn and its height is an estimate for a moment; the button moves when the real height comes in, so tap once it has been still for 0.3 s
    page.evaluate("async()=>{const k=()=>{const b=document.querySelector('[data-action=memorialWordsAll]');b.scrollIntoView({block:'nearest'});return b.getBoundingClientRect().top+' '+document.getElementById('screen').scrollHeight};for(let last='',same=0,i=0;same<6&&i<100;i++){const n=k();same=n===last?same+1:0;last=n;await new Promise(r=>setTimeout(r,50))}}")
    page.locator('[data-action=memorialWordsAll]').click();assert page.locator('.memorial-word').count()==4
    print('ok   add words: empty/too long refused, line breaks kept, html escaped, show all')
    # two-tap delete
    target=words[0]['id']
    page.locator(f'[data-action=memorialWordDelete][data-id="{target}"]').click()
    assert page.locator(f'[data-action=memorialWordDelete][data-id="{target}"]').inner_text()=='再按一次刪除'
    assert len(page.evaluate("memorialWords(currentPet())"))==4
    page.locator(f'[data-action=memorialWordDelete][data-id="{target}"]').click()
    page.wait_for_function("memorialWords(currentPet()).length===3")
    print('ok   delete needs a second tap')
    # survives a profile edit and backup validation
    pid=page.evaluate('currentPet().id')
    page.evaluate(f"handleAction('petProfile','{pid}')")
    page.locator('form[data-form=petEdit] [name=profile_memo]').fill('備忘')
    page.locator('form[data-form=petEdit] button[type=submit]').first.click();page.wait_for_timeout(200)
    assert len(page.evaluate("memorialWords(currentPet())"))==3 and page.evaluate("currentPet().profile_details.memo")=='備忘'
    bad=page.evaluate("(()=>{try{validateMemorialWords([{id:'x',text:'',on:'2026-11-05'}]);return 'ok'}catch(e){return e.message}})()")
    assert '格式不正確' in bad
    assert page.evaluate("(()=>{try{validateMemorialWords(memorialWords(currentPet()));return 'ok'}catch(e){return e.message}})()")=='ok'
    print('ok   words kept through profile edit; backup validator rejects bad rows')
    # family member and old cloud schema are read-only
    ro=page.evaluate("""(()=>{const p=currentPet();meta.mode='cloud';meta.user={id:'member-b'};meta.sharing={available:true,rows:[]};p.owner_id='owner-a';meta.profileSchema=true;
      const shared=memorialWordsSection(p);delete p.owner_id;meta.user={id:'owner-a'};p.owner_id='owner-a';meta.profileSchema=false;const old=memorialWordsSection(p);
      meta.profileSchema=true;const ok=memorialWordsSection(p);meta.mode='guest';meta.user=null;delete p.owner_id;return {shared,old,ok}})()""")
    assert 'memorialWord"' not in ro['shared'] and '主照顧者' in ro['shared'],ro['shared'][:200]
    assert 'memorialWord"' not in ro['old'] and '版本較舊' in ro['old']
    assert 'data-form="memorialWord"' in ro['ok']
    print('ok   family members and old cloud schema are read-only')
    page.evaluate("meta.tab='walk';render()")
    assert page.locator('[data-memorial-walk]').count()==1 and page.locator('[data-action=walkToggle]').count()==0
    assert page.locator('[data-action=addActivity]').count()==1
    print('ok   memorial walk tab: no start button, backfill still available')
    # normal pet: no words section
    page.evaluate("""()=>{meta.state.pets.push({id:'p2',name:'阿黃',species:'dog',joined_on:'2025-01-01',fund_target_minor:0});saveGuest();changePet('p2');meta.tab='home';render()}""")
    assert page.locator('.memorial-words').count()==0
    page.evaluate("meta.tab='walk';render()");assert page.locator('[data-action=walkToggle]').count()==1
    assert not errors,errors
    browser.close()
print('PASS memorial words and comfort, round avatar')
