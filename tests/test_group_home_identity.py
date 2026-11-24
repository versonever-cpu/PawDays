"""PD-24-01 guest pet groups: home strip and identity isolation (fake data only).
Home shows how many pets a group action targets and each member's own pending count (aggregated view only,
no group reminder is created); running group timer is visible; deleting a pet through the real deletion
flow drops it from groups; signing into a cloud account hides guest groups and timers and refuses every
group action; returning to guest shows them again; toasts name the pets that received the records."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(HTML);p.add_style_tag(content=CSS)
    p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
    p.add_script_tag(content=JS);ev=p.evaluate
    ev("""()=>{const t=localDate();meta.state.pets=[{id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';
     meta.state.medications.push({id:'m2',pet_id:'p2',name:'小黑的藥',instructions:'',reminder_time:'08:00',active:true,dose_times:['08:00','20:00']});
     saveGuest();meta.tab='home';render()}""")
    def act(a,i='g1',slot=None):
        return ev("async([a,i,s])=>{try{await handleAction(a,i,s);return ''}catch(e){return String(e.message||e)}}",[a,i,slot])
    assert p.locator('.home-groups').count()==0
    ev("()=>{savePetGroups({groups:[{id:'g1',name:'家裡的貓',members:['p1','p2']}],batches:[]});render()}")
    strip=p.locator('.home-groups');assert strip.count()==1
    txt=strip.inner_text();assert '家裡的貓（2 隻）' in txt and '為 2 隻各記一筆' in txt and '不會另外建立提醒' in txt,txt
    assert '小黑 待辦' in txt and '大橘 今日待辦完成' in txt,txt
    assert ev("()=>meta.currentPet")=='p1' and ev("()=>todayTasks().length")==0
    print('ok   home group strip: target count, per-member pending counts, current pet unchanged')
    before=ev("()=>JSON.stringify(meta.state)")
    ev("()=>render()");assert ev("()=>JSON.stringify(meta.state)")==before
    print('ok   aggregated view creates no tasks, reminders or records')
    p.locator('.home-groups [data-action=petGroupRecord]').click();assert '將為 2 隻各記一筆：大橘、小黑' in p.locator('.modal').inner_text()
    p.locator('[data-action=petGroupDiary]').click();f=p.locator('form[data-form=petGroupDiary]');f.locator('[name=note]').fill('首頁進入')
    f.locator('button[type=submit]').click();p.wait_for_timeout(200)
    assert '已為 大橘、小黑 各記一筆' in ev("()=>document.getElementById('toast').textContent")
    print('ok   home entry opens the group record flow; toast names exactly which pets received a record')
    act('petGroupWalk');assert act('groupWalkStart')=='';ev("()=>{close();render()}")
    assert p.locator('.home-groups [data-action=petGroupWalk] [data-group-timer=g1]').count()==1
    print('ok   running group timer is visible on home')
    # Cloud account: nothing from guest groups is visible or usable.
    ev("()=>{meta.mode='cloud';meta.user={id:'u1',email:'a@example.invalid'};meta.cloudStatus='ready';render()}")
    assert p.locator('.home-groups').count()==0 and ev("()=>readGroupWalk('g1')") is None
    for a in ['petGroupRecord','petGroupEdit','petGroupDelete','petGroupWalk','groupWalkSave','groupWalkCancel','confirmGroupWalkCancel','groupObsKind']:
        assert '尚未開通' in act(a,'g1','stool'),a
    assert ev("()=>__store[PET_GROUP_KEY]")  # guest groups untouched, not migrated
    assert not any(k.startswith('pawdays-group-activity:["cloud"') for k in ev("()=>Object.keys(__store)"))
    print('ok   cloud account sees no guest group/timer, every group action refused, nothing copied to the account')
    ev("()=>{meta.mode='guest';meta.user=null;render()}")
    assert p.locator('.home-groups [data-group-timer=g1]').count()==1
    p.locator('.home-groups [data-action=petGroupWalk]').click()
    p.locator('.modal [data-action=groupWalkCancel]').click()
    assert p.locator('.home-groups [data-group-timer=g1]').count()==1
    p.locator('.modal [data-action=confirmGroupWalkCancel]').click()
    assert p.locator('.home-groups [data-group-timer=g1]').count()==0
    print('ok   back in guest mode the same groups and timer return')
    # Real pet deletion flow drops the pet from the group; group stays but cannot record.
    ev("()=>{close();openModal('editPet','p2')}");p.locator('[data-action=deletePetStart]').click()
    f=p.locator('form[data-form=petDelete]');f.locator('[name=confirm_name]').fill('小黑');f.locator('button[type=submit]').click();p.wait_for_timeout(300)
    assert ev("()=>meta.state.pets.map(x=>x.id)")==['p1'] and ev("()=>readPetGroups().groups[0].members")==['p1']
    ev("()=>{close();meta.tab='home';render()}");assert p.locator('.home-groups').count()==0
    assert '至少要有兩隻' in act('petGroupRecord')
    ev("()=>{close();openModal('pets')}");assert p.locator('[data-pet-group=g1] [data-action=petGroupRecord]').is_disabled()
    print('ok   deleted pet leaves the group; under-filled group is hidden from home and cannot record')
    assert not errors,errors
    b.close()
print('PASS group home and identity')
