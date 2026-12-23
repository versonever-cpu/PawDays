"""Group walk/play timer sheet: one state at a time, and English copy that never rewrites names (fake data only).
Before: a paused group walk said 計時中 and 已暫停 together, and the English app kept the title, buttons and time prefix in Chinese.
Two fake pets whose names, and the group's, are words the English layer would translate. 390/320, Chinese/English, taps through the page."""
from pathlib import Path
import os,re,shutil,sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
A,B,G='散步','暫停<b>&','活動類型'  # dictionary words and markup on purpose
bad=[];engine='webkit' if os.environ.get('PAWDAYS_BROWSER')=='webkit' else 'chromium'
OUTSIDE="""()=>{const w=document.createTreeWalker(document.querySelector('.modal'),NodeFilter.SHOW_TEXT);let n,o=[];while(n=w.nextNode())if(!n.parentElement.closest('[data-no-translate]'))o.push(n.nodeValue);return o.join('|')}"""
SMALL="()=>[...document.querySelectorAll('.modal button')].map(b=>[b.textContent,b.getBoundingClientRect()]).filter(([,r])=>r.height<44||r.left<0||r.right>innerWidth).map(([t,r])=>[t,r.height,r.right])"
with sync_playwright() as pw:
    b=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for width in (390,320):
        for en in (False,True):
            tag=f'{engine} {width} {"en" if en else "zh"}'
            def ok(cond,label,got=''):
                print('PASS' if cond else 'FAIL',tag,label,'' if cond else str(got)[:260])
                if not cond:bad.append(label)
            p=b.new_page(viewport={'width':width,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_content(HTML);p.add_style_tag(content=CSS)
            p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
            p.add_script_tag(content=JS)
            p.evaluate("""([a,b,g,l])=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);meta.state.pets=[{id:'p1',name:a,species:'dog',joined_on:'2024-01-01'},{id:'p2',name:b,species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();
              savePetGroups({groups:[{id:'g1',name:g,members:['p1','p2']}],batches:[]});meta.tab='home';render()}""",[A,B,G,'en' if en else 'zh-TW'])
            m=p.locator('.modal');text=lambda:m.inner_text()
            act=lambda a:(p.locator(f'.modal [data-action={a}]').click(),p.wait_for_timeout(250))
            title=lambda:p.locator('.modal h3').first.text_content()
            state=lambda:[x for x in (('Timer running','Paused') if en else ('計時中','已暫停')) if x in text()]
            draft=lambda:p.evaluate("()=>readGroupWalk('g1')")
            def english(where):
                left=re.findall('[\u3400-\u9fff]+',p.evaluate(OUTSIDE)) if en else []
                ok(not left,f'{where}: nothing outside the names is in Chinese',left)
            def names(where):
                t=text();ok(f'{A}{", " if en else "、"}{B}' in t and title().endswith(G),f'{where}: pet and group names are shown as typed',[title(),t])
                ok(p.evaluate("()=>{const s=document.querySelector('.modal'),i=s.getAttribute('aria-labelledby');return i?document.getElementById(i).textContent:s.getAttribute('aria-label')}")==title(),f'{where}: the dialog is announced with the same title')
            def fits(where):
                r=p.evaluate(SMALL);wide=p.evaluate("()=>{const s=document.querySelector('.modal');return s.scrollWidth-s.clientWidth}");ok(not r and wide<=1,f'{where}: buttons are 44px tall and nothing runs off the side',[r,wide])
            def words(where,*want):ok(all(w in text() for w in want),f'{where}: expected words',[want,text()])
            for kind,zh,eng in (('walk','共同散步','Group walk'),('play','共同玩耍','Group play'),('other','共同其他活動','Group activity')):
                p.locator('#screen [data-action=petGroupRecord]').click();p.wait_for_timeout(250);act('petGroupWalk')
                if kind=='walk':
                    words('ready',*(('one entry for each of 2 pets','Start timer','Group walk: ') if en else ('將為 2 隻各記一筆','開始計時','共同散步：')));english('ready');names('ready');fits('ready')
                p.locator(f'.modal input[name=group_walk_type][value={kind}]').check(force=True);act('groupWalkStart')
                ok(title()==(eng+': ' if en else zh+'：')+G,f'{kind}: title',title())
                ok(state()==[('Timer running' if en else '計時中')],f'{kind}: running shows one state',state())
                if kind=='walk':
                    words('running',*(('Pause','Finish and save','Cancel this timer','Started at ') if en else ('暫停','結束並保存','取消這次計時','開始於 ')))
                    if en:ok(re.search(r'Started at \d{1,2}:\d\d\s(AM|PM)',text()),'running: start time reads in English',text())
                    english('running');names('running');fits('running')
                p.wait_for_timeout(1200);act('groupWalkPause');s=draft()
                ok(state()==[('Paused' if en else '已暫停')],f'{kind}: paused shows one state',state())
                ok(s['run_since'] is None and s['accum']>=1 and p.locator('.modal [data-action=groupWalkResume]').count()==1 and p.locator('.modal [data-action=groupWalkPause]').count()==0,f'{kind}: paused offers only resume',s)
                english(kind+' paused')
                if kind=='walk':
                    names('paused');fits('paused');words('paused','Resume' if en else '繼續')
                    t=p.locator('.modal [data-group-timer]').inner_text();p.wait_for_timeout(1700);ok(p.locator('.modal [data-group-timer]').inner_text()==t,'paused: the clock stands still')
                act('groupWalkResume');ok(state()==[('Timer running' if en else '計時中')] and draft()['accum']==s['accum'] and draft()['run_since'],f'{kind}: resume goes back to one running state',state())
                if kind=='play':
                    act('groupWalkSave');rows=p.evaluate("()=>meta.state.walk_sessions.map(r=>[r.pet_id,r.activity_type,r.duration_seconds])")
                    ok(sorted(r[0] for r in rows)==['p1','p2'] and all(r[1]=='play' and r[2]>=1 for r in rows) and draft() is None,'finishing still saves one entry per pet',rows)
                else:
                    n=p.evaluate("()=>meta.state.walk_sessions.length");act('groupWalkCancel');english(kind+' cancel question')
                    p.locator('.modal [data-keep-walk]').click();p.wait_for_timeout(250);ok(state()==[('Timer running' if en else '計時中')] and draft(),f'{kind}: keeping the timer returns to it')
                    act('groupWalkCancel');act('confirmGroupWalkCancel');ok(draft() is None and p.evaluate("()=>meta.state.walk_sessions.length")==n,f'{kind}: cancelling saves nothing')
            p.evaluate("()=>{localStorage.setItem(groupWalkKey('g1'),'{bad');handleAction('petGroupWalk','g1')}");p.wait_for_timeout(250)
            words('unreadable timer','Cancel this timer' if en else '取消這次計時');english('unreadable timer');ok(title().endswith(G),'unreadable timer: group name kept',title())
            ok(not errors,'no page errors',errors);p.close()
    b.close()
print('group timer copy',engine,'FAIL '+str(len(bad)) if bad else 'PASS');sys.exit(bool(bad))
