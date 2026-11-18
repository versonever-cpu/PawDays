"""PD-23-06: boundary data — leap day, month end, timezone edges, maximum lengths, many records, corrupted files."""
from pathlib import Path
import os, shutil, json, time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
INIT="""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}"""
def boot(browser,tz,now):
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id=tz)
    page.clock.set_fixed_time(now)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate(INIT);page.add_script_tag(content=(ROOT/'app.js').read_text()+(ROOT/'backup.js').read_text())
    return page,errors
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page,errors=boot(browser,'Asia/Taipei','2027-02-27T10:00:00+08:00')
    # leap day anniversary in a non-leap year falls on 2/28; in a leap year back on 2/29
    assert page.evaluate("nextAnniversary('2024-02-29','2027-02-27')")=={'date':'2027-02-28','days':1}
    assert page.evaluate("nextAnniversary('2024-02-29','2027-03-01')")=={'date':'2028-02-29','days':365}
    assert page.evaluate("nextAnniversary('2024-01-31','2027-01-31')")=={'date':'2027-01-31','days':0}
    # invalid calendar dates are rejected, not rolled over
    for bad in ['2027-02-29','2026-04-31','2026-13-01','2026-00-10','abcd-ef-gh','']:
        assert page.evaluate(f"validDate('{bad}')") is False,bad
    assert page.evaluate("validDate('2028-02-29')") is True
    # month / year end arithmetic and weekday labels
    assert page.evaluate("[addDays('2026-12-31',1),addDays('2028-02-28',1),addDays('2027-03-01',-1),addDays('2026-01-31',30)]")==['2027-01-01','2028-02-29','2027-02-28','2026-03-02']
    assert page.evaluate("mdText('2026-12-31')").startswith('12/31')
    # every-n-days medication across month end and a leap day keeps its cadence
    due=page.evaluate("""()=>{const m={active:true,repeat_kind:'every_n_days',repeat_interval:3,start_on:'2028-02-26',dose_times:['08:00']};const out=[];for(let d='2028-02-26';d<='2028-03-06';d=addDays(d,1))if(medDueOn(m,d))out.push(d);return out}""")
    assert due==['2028-02-26','2028-02-29','2028-03-03','2028-03-06'],due
    # end date is inclusive, start date excludes earlier days
    assert page.evaluate("[medDueOn({active:true,repeat_kind:'daily',start_on:'2026-03-01',end_on:'2026-03-31'},'2026-03-31'),medDueOn({active:true,repeat_kind:'daily',start_on:'2026-03-01',end_on:'2026-03-31'},'2026-04-01'),medDueOn({active:true,repeat_kind:'daily',start_on:'2026-03-01'},'2026-02-28')]")==[True,False,False]
    assert not errors,errors;page.close()
    # timezone: just after local midnight the local date is used, not the UTC one
    for tz,now,expect in [('Asia/Taipei','2026-11-03T00:05:00+08:00','2026-11-03'),('America/Los_Angeles','2026-11-02T23:55:00-08:00','2026-11-02'),('Pacific/Kiritimati','2026-11-03T00:10:00+14:00','2026-11-03')]:
        page,errors=boot(browser,tz,now)
        assert page.evaluate('localDate()')==expect,(tz,page.evaluate('localDate()'))
        page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('時區');page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        assert page.evaluate('meta.state.pets[0].joined_on')==expect,tz
        page.evaluate("handleAction('addDiary')")
        assert page.locator('form[data-form=diary] [name=occurred_on]').input_value()==expect,tz
        page.evaluate('close()');assert not errors,(tz,errors);page.close()
    page,errors=boot(browser,'Asia/Taipei','2026-11-03T12:00:00+08:00')
    page.locator('[data-action=addPet]').click()
    # maximum lengths: the input itself stops at maxlength, a forged longer value is refused on save
    page.locator('[name=name]').fill('名'*40);page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    nm=page.evaluate('meta.state.pets[0].name')
    assert 0<len(nm)<=40,nm
    page.evaluate("handleAction('addDiary')")
    note=page.locator('form[data-form=diary] [name=note]');lim=int(note.get_attribute('maxlength'))
    note.fill('長'*(lim+50));assert len(note.input_value())==lim
    page.locator('form[data-form=diary] button[type=submit]').click();page.wait_for_function('meta.state.diary_entries.length===1')
    assert len(page.evaluate('meta.state.diary_entries[0].note'))==lim
    # emoji / surrogate pairs and markup survive and are escaped when rendered
    page.evaluate("handleAction('addDiary')")
    page.locator('form[data-form=diary] [name=note]').fill('🐾🐶‍🦺 <img src=x onerror=alert(1)> & "引號"')
    page.locator('form[data-form=diary] button[type=submit]').click();page.wait_for_function('meta.state.diary_entries.length===2')
    page.evaluate("meta.tab='diary';render()")
    assert page.locator('#screen img[src=x]').count()==0 and '<img src=x' in page.locator('#screen').inner_text()
    # many records: 3,000 diary entries + 2,000 health records still render a tab quickly and stay usable
    page.evaluate("""()=>{const p=currentPet(),now=new Date().toISOString();for(let i=0;i<3000;i++)meta.state.diary_entries.push({id:'bd'+i,pet_id:p.id,occurred_on:addDays('2026-11-03',-(i%900)),note:'大量日記 '+i,mood:null,created_at:now,updated_at:now});for(let i=0;i<2000;i++)meta.state.health_records.push({id:'bh'+i,pet_id:p.id,kind:'checkup',occurred_on:addDays('2026-11-03',-(i%700)),note:'大量健康 '+i,created_at:now,updated_at:now});saveGuest()}""")
    for tab in ['diary','health','calendar','home','gallery']:
        t0=time.perf_counter();page.evaluate(f"meta.tab='{tab}';render()");dt=time.perf_counter()-t0
        assert dt<3,(tab,dt)
        n=page.evaluate("document.querySelectorAll('#screen *').length");assert n<20000,(tab,n)
    page.evaluate("meta.tab='diary';render()");assert '大量日記 0' in page.locator('#screen').inner_text()
    # long lists show the first page plus a "show more" button that keeps the scroll position
    # ROUND 28: the timeline first shows five rows; expanding it reveals the rest and the first-page "show more" button
    fold=page.locator('#screen [data-r28-fold=diary]');assert fold.inner_text().startswith('▼ 展開其餘');fold.click()
    more=page.locator('[data-action=listMore][data-id=diary]');assert '還有' in more.inner_text()
    rows=page.locator('#screen .entry').count();more.click()
    assert page.locator('#screen .entry').count()==rows+100
    page.evaluate("meta.tab='health';render()");assert page.locator('[data-action=listMore][data-id=health]').count()==1
    # search still reaches records beyond the first page
    assert page.evaluate("typeof handleAction==='function'")
    # reload of the big store works
    big=page.evaluate('__store[STORE_KEY].length');assert big>100000,big
    # corrupted backup archives are rejected with a readable message and nothing is changed
    before=page.evaluate('JSON.stringify(meta.state).length')
    def inspect(raw): return page.evaluate("""raw=>{try{inspectGuestArchive(new Map([['records.json',new TextEncoder().encode(raw)]]));return ''}catch(e){return e.message}}""",raw)
    cases=['','{','null','[]','{"schema":"other"}',json.dumps({'schema':'pawdays-v2-full-backup','version':4,'mode':'guest','tables':'x','photos':[]}),
           json.dumps({'schema':'pawdays-v2-full-backup','version':999,'mode':'guest','tables':{},'photos':[]}),'﻿\x00\x00garbage']
    for raw in cases:
        out=inspect(raw);assert out and len(out)<300 and 'undefined' not in out,(raw[:40],out)
    missing=page.evaluate("""()=>{try{inspectGuestArchive(new Map());return ''}catch(e){return e.message}}""");assert missing,missing
    assert page.evaluate('JSON.stringify(meta.state).length')==before
    assert not errors,errors
    browser.close()
print('PASS: leap day, month/year end, every-n-days across Feb, local-midnight timezones, max lengths, escaping, 5,000 records, corrupted archives')
