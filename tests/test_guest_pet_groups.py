"""PD-24-01 guest-mode pet groups (fake data only).
Create/edit/delete groups, limits, one-row-per-member diary, fund even split with cent remainder or all-on-first
(no default), batch idempotency, membership change refusal, rollback on storage failure, deleted pets drop out,
medication never offered, cloud mode not offered."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
SEED="""()=>{meta.state.pets=[{id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'},{id:'p3',name:'阿白',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();render()}"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(HTML);p.add_style_tag(content=CSS)
    p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.__lsFail)throw Error('quota');__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
    p.add_script_tag(content=JS);ev=p.evaluate;ev(SEED)
    toast=lambda:ev("()=>document.getElementById('toast')?.textContent||''")
    groups=lambda:ev("()=>readPetGroups().groups")
    def submit(form):
        # CC4 (11/17): shared expenses need the owner's currency confirmation (covered by fund_original_currency_cases); tick it here.
        if form.locator('[name=fc_group_confirm]').count() and not form.locator('[name=fc_group_confirm]').is_checked():form.locator('[name=fc_group_confirm]').check()
        form.locator('button[type=submit]').click();p.wait_for_timeout(250)
        err=form.locator('[data-form-error]')
        return (err.inner_text() if err.count() else '')+'|'+toast()
    def open_pets():
        ev("()=>{close();openModal('pets')}")
    open_pets()
    assert '寵物群組' in p.locator('.modal').inner_text()
    p.locator('[data-action=petGroupEdit]:not([data-id])').click()
    f=p.locator('form[data-form=petGroup]');f.locator('[name=group_name]').fill('家裡的貓')
    f.locator('input[name=member][value=p1]').check()
    msg=submit(f);assert '2～10' in msg and groups()==[],msg
    f.locator('input[name=member][value=p2]').check();submit(f)
    g=groups();assert len(g)==1 and g[0]['name']=='家裡的貓' and g[0]['members']==['p1','p2'],g
    gid=g[0]['id']
    assert ev("()=>TABLES.every(t=>!meta.state[t].some(r=>JSON.stringify(r).includes('家裡的貓')))") and 'pet_groups' not in ev("()=>Object.keys(meta.state)")
    print('ok   create group needs 2+ members; stored separately from records')
    open_pets();p.locator('[data-action=petGroupEdit]:not([data-id])').click()
    f=p.locator('form[data-form=petGroup]');f.locator('[name=group_name]').fill('家裡的貓')
    f.locator('input[name=member][value=p1]').check();f.locator('input[name=member][value=p3]').check()
    assert '同名' in submit(f) and len(groups())==1
    print('ok   duplicate group name rejected')
    # Diary for every member, one row each, in member order.
    ev(f"()=>{{close();handleAction('petGroupRecord','{gid}')}}");p.wait_for_timeout(100)
    text=p.locator('.modal').inner_text();assert '將為 2 隻各記一筆' in text and '大橘、小黑' in text and '用藥' in text and 'medication' not in p.locator('.modal').inner_html()
    p.locator('[data-action=petGroupDiary]').click()
    f=p.locator('form[data-form=petGroupDiary]');f.locator('[name=note]').fill('一起曬太陽')
    batch=f.locator('[name=batch_id]').input_value()
    msg=submit(f);assert '各記一筆' in msg or '一次保存' in msg,msg  # CC4 (11/17) saves a same-currency batch in one go
    rows=ev("()=>meta.state.diary_entries.filter(r=>r.note==='一起曬太陽').map(r=>r.pet_id)")
    assert rows==['p1','p2'],rows
    print('ok   shared diary writes one entry per member, nothing for non-members')
    # Re-submitting the same batch id (e.g. replayed form) is refused.
    ev(f"()=>{{close();handleAction('petGroupDiary','{gid}')}}");p.wait_for_timeout(100)
    f=p.locator('form[data-form=petGroupDiary]');f.locator('[name=batch_id]').evaluate("(e,v)=>e.value=v",batch);f.locator('[name=note]').fill('一起曬太陽')
    msg=submit(f);assert '已經保存過' in msg and ev("()=>meta.state.diary_entries.length")==2,msg
    print('ok   same batch id cannot be saved twice')
    # Membership change after opening the form.
    ev(f"()=>{{close();handleAction('petGroupDiary','{gid}')}}");p.wait_for_timeout(100)
    f=p.locator('form[data-form=petGroupDiary]');f.locator('[name=note]').fill('新的一天')
    ev(f"()=>{{const d=readPetGroups();d.groups[0].members=['p1','p2','p3'];savePetGroups(d)}}")
    msg=submit(f);assert '成員已變動' in msg and ev("()=>meta.state.diary_entries.length")==2,msg
    print('ok   membership changed after opening -> refuse, nothing written')
    # Fund: 3 members, NT$1000 even -> 333.34 / 333.33 / 333.33; split has no default.
    ev(f"()=>{{close();handleAction('petGroupFund','{gid}')}}");p.wait_for_timeout(100)
    f=p.locator('form[data-form=petGroupFund]')
    assert f.locator('[name=split]:checked').count()==0
    amt=f.locator('[name=amount]')
    assert amt.get_attribute('type')=='number' and amt.get_attribute('inputmode')=='numeric' and amt.get_attribute('data-native-keypad')=='1' and amt.get_attribute('enterkeyhint')=='done'
    amt.click();assert amt.evaluate("e=>document.activeElement===e") and p.locator('.modal .numpad').count()==0
    print('ok   shared-expense amount uses the native iPhone number keyboard (no keypad appended below the form)')
    for bad in ['1e3','12.5','0x10']:
        amt.evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",bad);f.locator('input[name=split][value=even]').check()
        msg=submit(f);assert ev("()=>meta.state.fund_transactions.length")==0,(bad,msg)
    f.locator('input[name=split]').evaluate_all("els=>els.forEach(e=>e.checked=false)")
    print('ok   shared-expense amount rejects scientific, decimal and hex input')
    f.locator('[name=amount]').evaluate("(e)=>{e.value='1000';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    msg=submit(f);assert ev("()=>meta.state.fund_transactions.length")==0,msg
    f.locator('input[name=split][value=even]').check();p.wait_for_timeout(50)
    prev=f.locator('[data-group-fund-preview]').inner_text();assert '333.34' in prev and prev.count('333.33')==2,prev
    msg=submit(f);assert '各記一筆' in msg or '一次保存' in msg,msg  # CC4 (11/17) saves a same-currency batch in one go
    fund=ev("()=>meta.state.fund_transactions.map(r=>[r.pet_id,r.amount_minor,r.note])")
    assert [x[:2] for x in fund]==[['p1',33334],['p2',33333],['p3',33333]] and sum(x[1] for x in fund)==100000,fund
    assert all('群組「家裡的貓」共同支出' in x[2] for x in fund)
    print('ok   even split: cents add up exactly, remainder to first member, note names the group')
    ev(f"()=>{{close();handleAction('petGroupFund','{gid}')}}");p.wait_for_timeout(100)
    f=p.locator('form[data-form=petGroupFund]')
    f.locator('[name=amount]').evaluate("(e)=>{e.value='500';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    f.locator('input[name=split][value=first]').check();submit(f)
    fund=ev("()=>meta.state.fund_transactions.slice(3).map(r=>[r.pet_id,r.amount_minor])");assert fund==[['p1',50000]],fund
    print('ok   all-on-first writes a single expense for the first member only')
    # Long notes: never silently truncated (fundNote slices at 300 characters).
    def long_fund(note):
        ev(f"()=>{{close();handleAction('petGroupFund','{gid}')}}");p.wait_for_timeout(100)
        f=p.locator('form[data-form=petGroupFund]')
        f.locator('[name=amount]').evaluate("(e)=>{e.value='999999999';e.dispatchEvent(new Event('input',{bubbles:true}))}")
        f.locator('input[name=split][value=first]').check();f.locator('input[name=category]').first.check(force=True)
        f.locator('[name=note]').evaluate("(e,v)=>e.value=v",note)
        return f,submit(f)
    n0=ev("()=>meta.state.fund_transactions.length")
    f,msg=long_fund('長'*260)
    assert ('備註太長' in msg or '過長' in msg) and ev("()=>meta.state.fund_transactions.length")==n0 and f.locator('[name=note]').input_value()=='長'*260,msg
    f,msg=long_fund('滿'*200)
    saved=ev("()=>meta.state.fund_transactions.at(-1).note");assert saved.endswith('滿'*200) and len(saved)<=300,saved
    print('ok   over-long shared-expense note rejected with input kept; 200-character note saved in full')
    # Storage failure: nothing half-written.
    ev(f"()=>{{close();handleAction('petGroupDiary','{gid}')}}");p.wait_for_timeout(100)
    f=p.locator('form[data-form=petGroupDiary]');f.locator('[name=note]').fill('會失敗')
    ev("()=>{window.__lsFail=true}");msg=submit(f);ev("()=>{window.__lsFail=false}")
    assert '全部未寫入' in msg and not ev("()=>meta.state.diary_entries.some(r=>r.note==='會失敗')"),msg
    print('ok   storage failure rolls back the whole batch')
    # Deleted pet drops out of the group, records of others kept; delete group keeps records.
    ev("()=>{meta.state.pets=meta.state.pets.filter(x=>x.id!=='p3');saveGuest()}")
    assert groups()[0]['members']==['p1','p2']
    open_pets();p.locator(f'[data-pet-group="{gid}"] [data-action=petGroupEdit]').click()
    p.locator('[data-action=petGroupDelete]').click();p.wait_for_timeout(150)
    assert groups()==[] and '紀錄都保留' in toast() and ev("()=>meta.state.diary_entries.length")==2 and ev("()=>meta.state.fund_transactions.length")==5
    print('ok   removed pet leaves group; deleting group keeps every record')
    ev("()=>{const d=readPetGroups();for(let i=0;i<20;i++)d.groups.push({id:'g'+i,name:'群組'+i,members:['p1','p2']});savePetGroups(d)}")
    open_pets();assert p.locator('.modal [data-action=petGroupEdit]:not([data-id])').count()==0 and '最多 20 個群組' in p.locator('.modal').inner_text()
    print('ok   20-group limit enforced in the UI')
    ev("()=>{meta.mode='cloud';meta.user={id:'u1'};close();openModal('pets')}")
    # Launch scope id186: the cloud group entry is hidden at launch; with the flag off the notice returns.
    assert p.locator('.modal [data-action=petGroupEdit],.modal [data-action=petGroupRecord]').count()==0 and '寵物群組' not in p.locator('.modal').inner_text()
    ev("()=>{LAUNCH_HIDE.cloudGroups=false;close();openModal('pets')}")
    assert p.locator('.modal [data-action=petGroupEdit],.modal [data-action=petGroupRecord]').count()==0 and '尚未開通' in p.locator('.modal').inner_text()
    ev("()=>{LAUNCH_HIDE.cloudGroups=true}")
    print('ok   cloud mode hides group controls (entry hidden at launch, notice when shown)')
    assert not errors,errors
    b.close()
print('PASS guest pet groups')
