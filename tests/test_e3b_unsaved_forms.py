"""E3b: every form asks before unsaved input is dropped; only searches and filters do not. Fake data, 390 and 320 px, zh and en,
Chromium (default) or PAWDAYS_BROWSER=webkit. PAWDAYS_ROOT can point at another copy of the app; PAWDAYS_SHOTS saves screenshots there.
 1 every form name in app.js (and a form nobody has written yet) is protected, except the listed searches and filters;
 2 each real form: just opened closes at once; changed asks; 'keep editing' keeps the input; changed back closes; 'discard' leaves;
 3 saving closes without asking; Escape asks too; a tap on the backdrop never drops input; focus lands on 'keep editing';
 4 buttons inside a form that lead away from it ask first, and go there only after 'discard';
 5 a form that redraws its own sheet keeps asking."""
from pathlib import Path
import os, re, sys
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1]);SHOTS=os.environ.get('PAWDAYS_SHOTS')
HELP=(Path(__file__).resolve().parent/'test_e3_ui_copy_contrast.py').read_text(encoding='utf-8').split('def shot(')[0]
E3={'__file__':__file__};exec(compile(HELP,'e3-helpers','exec'),E3);E3['ROOT']=ROOT;boot0,EN=E3['boot'],E3['EN']
APP=(ROOT/'app.js').read_text(encoding='utf-8')
FREE={'recordSearch','r18Search','fcFilter','observationTrends','customHistory','customDay','activityPeriod','fundPeriod'}
NAMES=sorted(set(re.findall(r'''data-form=\\?["']([A-Za-z0-9]+)\\?["' ]''',APP))-{'fc'}|{'fcEntry','fcEdit','fcReference','fcSplit','fcGoal','fcDefault','fcReview','fcExchange','docAdd','docEdit','medication','medicationEdit','aFormAddedLater'})
# form: the taps that open it (action, or [action, id]); @x is filled in from the seeded records
U=lambda c,i:c*8+'-0000-4000-8000-'+str(i).zfill(12)
OPEN={'supply':['supplyAdd'],'diary':['addDiary'],'diaryEdit':[['editDiary',U('d',0)]],'health':['addHealth'],'healthEdit':[['editHealth',U('a',1)]],'medication':['addMedication'],'medicationEdit':[['editMedication',U('b',1)]],
 'observationBatch':[['observationGroup','diet']],'observation':[['editObservation',U('7',0)]],'activityManual':['addActivity'],'activityEdit':[['activityEdit',U('c',1)]],'fund':['fundExpense'],'fundCategoryAdd':['fundCategoryManage'],
 'fcEntry':['fcOpen','fcEntry'],'fcReference':['fcOpen','fcReference'],'fcSplit':['fcOpen','fcSplit'],'fcGoal':['fcOpen','fcGoal'],'fcDefault':['fcOpen','fcDefault'],'fcExchange':['fcOpen','fcExchange'],'fcReview':[['editFund',U('f',2)]],
 'ftAdd':['ftManage'],'insightBudget':['insightBudget'],'insightGoal':['insightGoal'],'quickAmounts':['quickAmounts'],'careProfile':['careProfile'],'lostPoster':['lostPoster'],'vetQuestions':['vetQuestions'],
 'pdRoutineCopy':['js:pdRoutineCopy("'+U('8',0)+'")'],'routine':['addRoutine'],'routineDone':[['routineBackfill',U('8',0)]],'homeLaunch':['homeLayout'],'trackerSettings':['trackerSettings'],'dailyReminder':['dailyReminder'],
 'pet':['addPet'],'petEdit':[['petProfile',U('1',1)]],'petGroup':['petGroupEdit'],'quickWeight':['quickWeight'],'weightAxis':['weightAxis'],'docAdd':['petDocuments','docAdd'],
 'r17Contact':['r17ContactEdit'],'r17Mile':['r17Miles'],'r17Breath':['r17Breath'],'r17Add':['r17Trip'],'r17Item':['r17Trip','r17ItemEdit'],'r17Goal':['r17Goal'],'r17Heat':['r17Heat'],'r17Target':['r17Target'],'r17Episode':['r17Episode'],'r17Hold':['r17Hold'],
 'r18Add':['r18Pals'],'r18Shift':['r18Days'],'r18Units':['r18Units'],'r18TimerCustom':['r18Timer'],'r22Claim':['r22New'],'r24Route':['r24New'],'r25Case':['r25Start'],'r26Bundle':['r26Cal'],'r28Ch':[['r28Edit','new']],'r29Prefs':['r29Sheet'],
 'appearance':['appearance'],'locale':['language'],'retention':['retentionSettings'],'verifyBackup':['verifyBackup'],'customDefinition':['customDefine'],
 'recordSearch':['recordSearch'],'r18Search':['r18Search'],'fcFilter':['fcOpen'],'observationTrends':['observationTrends'],'activityPeriod':['activityPeriod'],'fundPeriod':['fundPeriod'],'customHistory':['customHistory'],'customDay':['customTrackers'],
 'restoreGuest':['js:for(const k in meta.state)if(Array.isArray(meta.state[k]))meta.state[k]=[]','restoreGuest']}  # last: it needs an empty trial
SAVES=[('supply',"f=>{f.elements.name.value='Saved food';f.elements.days.value='30'}"),('diary',"f=>{f.elements.note.value='Saved words'}"),('r17Contact',"f=>{f.elements.name.value='Vet';f.elements.phone.value='021234567'}"),('petEdit',"f=>{f.elements.name.value='Mochi B'}")]
LEAVE=[('r17Contact','[data-action=r17Contacts]'),('r22Claim','[data-action=r22Back]'),('r17Item','[data-action=r17ItemBack]'),('r17Mile','[data-action=r18Exps]'),('r17Breath','[data-action=r17Episode]'),('r17Target','[data-action=r17Hold]'),('r17Goal','[data-action=r18Leave]'),
 ('dailyReminder','[data-action=dailyMissing]'),('petEdit','[data-action=avatarMenu]'),('diaryEdit','[data-cp-copy]'),('trackerSettings','[data-action=customTrackers]'),('insightGoal','[data-action=r17Goal]'),('observation','[data-action=observationDelete]'),('routine','[data-pd-act=routineCopy],[data-action=routineCopy]'),('activityEdit','[data-action=activityRepeat]')]
OPEN_LEAVE={'routine':[['editRoutine',U('8',0)]]}
fails=[]
def ok(c,msg):
    print(('PASS ' if c else 'FAIL ')+msg,flush=True)
    if not c:fails.append(msg)
LIB=r"""()=>{const sleep=ms=>new Promise(r=>setTimeout(r,ms)),M=()=>document.querySelector('.modal');
 window.T={M,sleep,warn:()=>M()?.querySelector('[data-draft-warning]'),
 async open(name,steps){try{close()}catch{};for(const s of steps){if(s.startsWith?.('js:')){(0,eval)(s.slice(3));continue}const [a,i]=Array.isArray(s)?s:[s,''];let id=i;if(a==='r17ItemEdit')id=M().querySelector('[data-action=r17ItemEdit]').dataset.id;try{await handleAction(a,id||undefined)}catch(e){return 'error: '+e.message}await sleep(30)}await sleep(60);return T.form(name)?'':'not opened'},
 form:n=>M()?.querySelector('form[data-form="'+n+'"]'),
 field(f){const l=[...f.elements].filter(e=>!e.disabled&&!e.readOnly&&!e.closest('[hidden]')&&!e.hasAttribute('data-calc-expr')),q=s=>l.find(e=>e.matches(s));return q('textarea,input:not([type]),input[type=text]')||q('input[type=number],input[type=tel],input[type=password],input[type=search]')||q('input[type=checkbox]')||l.find(e=>e.type==='radio'&&!e.checked)||q('input[type=date],input[type=time]')||l.find(e=>e.matches('select')&&e.options.length>1)||q('input[type=file]')},
 set(e,v){e.focus();if(['checkbox','radio'].includes(e.type))e.checked=v;else if(e.type==='file'){const d=new DataTransfer();if(v)d.items.add(new File(['x'],'fake.zip'));e.files=d.files}else e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))},
 get:e=>['checkbox','radio'].includes(e.type)?e.checked:e.type==='file'?e.files.length:e.value,
 other(e){return ['checkbox','radio'].includes(e.type)?!e.checked:e.type==='file'?1:e.type==='date'?'2026-12-01':e.type==='time'?'03:33':e.matches('select')?[...e.options].find(o=>!o.selected).value:'7'},
 async change(n){const e=T.field(T.form(n));if(!e)return null;const old=T.get(e),group=e.type==='radio'&&[...T.form(n).elements].find(x=>x.name===e.name&&x.checked);T.set(e,T.other(e));await sleep(20);return {e,now:T.get(e),undo:()=>group?T.set(group,true):T.set(e,e.type==='file'?0:old)}},
 async x(){M().querySelector('.close').click();await sleep(20)}}}"""
CYCLE=r"""async ([name,steps,free])=>{const bad=[],err=await T.open(name,steps);if(err)return [err];
 T.M().querySelector('.close').focus();await T.x();if(T.M())bad.push('asked although nothing changed');
 await T.open(name,steps);let c=await T.change(name);if(!c)return bad.concat('no field to change');
 await T.x();if(free){if(T.M())bad.push('a search or filter asked');return bad}
 if(!T.M())return bad.concat('input lost without asking');if(!T.warn())return bad.concat('no message');
 if(!document.activeElement.matches('[data-action=keepDraft]'))bad.push('focus not on keep editing');
 if(document.documentElement.scrollWidth>innerWidth)bad.push('sideways scroll');
 T.M().querySelector('[data-action=keepDraft]').click();await T.sleep(20);if(T.warn()||!c.e.isConnected||T.get(c.e)!==c.now)bad.push('keep editing lost the input');
 c.undo();await T.sleep(20);await T.x();if(T.M()){bad.push('asked after changing back');T.M().querySelector('[data-action=discardDraft]')?.click();await T.sleep(20)}
 try{close()}catch{};await T.open(name,steps);await T.change(name);await T.x();T.M()?.querySelector('[data-action=discardDraft]')?.click();await T.sleep(30);if(T.M())bad.push('discard did not leave');return bad}"""
def boot(b,w,en=False):
    pg,errs=boot0(b,w);pg.set_default_timeout(120000);pg.evaluate(LIB)
    if en:pg.evaluate(EN);pg.wait_for_timeout(200)
    return pg,errs
def rule(b,w):
    pg,errs=boot(b,w)
    bad=pg.evaluate(r"""async ([names,free])=>{const bad=[];for(const n of names){modal('x','<form data-form="new"><input name="any"></form>');T.M().querySelector('form').dataset.form=n;const e=document.querySelector('.modal input[name=any]');e.focus();e.value='typed';e.dispatchEvent(new Event('input',{bubbles:true}));await T.x();if(!!T.warn()===free.includes(n))bad.push(n);close()}return bad}""",[NAMES,sorted(FREE)])
    ok(len(NAMES)>90 and FREE<=set(NAMES) and not bad,f'{w} 1 all {len(NAMES)} form names in the code: {len(NAMES)-len(FREE)} ask, only the {len(FREE)} searches and filters do not {bad[:8]}')
def cycle(b,w):
    for en in (False,True):
        lang='en' if en else 'zh';pg,errs=boot(b,w,en);bad={}
        pg.evaluate("([n,s])=>T.open(n,s).then(()=>T.change(n)).then(()=>T.x())",['supply',OPEN['supply']]);txt=pg.evaluate("T.warn()?.innerText||''")
        ok(('還有未儲存的修改' in txt and '繼續編輯' in txt and '放棄修改' in txt) if not en else ('Keep editing' in txt and not re.search(r'[\u4e00-\u9fff]',txt)),f'{w} {lang} 2 food stock message reads {txt.split()[:8]}')
        if SHOTS:pg.screenshot(path=str(Path(SHOTS)/f'supply-{lang}-{w}.png'))
        for name,steps in OPEN.items():
            r=pg.evaluate(CYCLE,[name,steps,name in FREE])
            if r:bad[name]=r
        for k,v in bad.items():print('   ',k,v)
        ok(not bad,f'{w} {lang} 2 {len(OPEN)} real forms: closes when unchanged, asks when changed, keeps, undoes and discards {list(bad)[:8]}')
        ok(not errs,f'{w} {lang} 2 no page errors {errs[:2]}')
def save(b,w):
    pg,errs=boot(b,w);bad=[]
    for name,fill in SAVES:
        r=pg.evaluate("async ([n,s,f])=>{await T.open(n,s);const form=T.form(n),b=JSON.stringify([meta.state,window.__store]);T.field(form).focus();(0,eval)('('+f+')')(form);for(const e of form.elements)if(e.name)e.dispatchEvent(new Event('input',{bubbles:true}));if(!sheetHasUnsavedChanges(T.M()))return 'not seen as changed';form.requestSubmit();await T.sleep(500);if(T.warn())return 'asked while saving';if(JSON.stringify([meta.state,window.__store])===b)return 'not saved: '+(T.M()?.querySelector('[data-form-error]')?.innerText||'');if(T.M()){await T.x();if(T.M())return 'asked after saving'}return ''}",[name,OPEN[name],fill])
        if r:bad.append((name,r))
    ok(not bad,f'{w} 3 saving {len(SAVES)} forms never asks {bad}')
    pg.evaluate("([n,s])=>T.open(n,s)",['supply',OPEN['supply']]);pg.locator('.modal [name=name]').fill('Kibble')
    pg.evaluate("document.querySelector('.modal-backdrop').click()");ok(pg.locator('.modal [name=name]').input_value()=='Kibble',f'{w} 3 a tap on the backdrop keeps the input')
    pg.locator('.modal [name=name]').press('Escape');pg.wait_for_timeout(100)
    if not pg.evaluate("!!T.warn()"):pg.keyboard.press('Escape');pg.wait_for_timeout(100)  # the first Escape only leaves the text field
    ok(pg.evaluate("!!T.warn()&&document.activeElement.dataset.action==='keepDraft'"),f'{w} 3 Escape asks, focus on keep editing')
    pg.keyboard.press('Enter');pg.wait_for_timeout(100);ok(pg.evaluate("!T.warn()") and pg.locator('.modal [name=name]').input_value()=='Kibble',f'{w} 3 Enter keeps editing with the input still there')
    pg.evaluate("T.x()");pg.locator('.modal [data-action=discardDraft]').click();pg.wait_for_timeout(100)
    ok(pg.evaluate("!T.M()&&!JSON.stringify(meta.state.pets).includes('Kibble')&&!document.querySelector('.app-layout').inert"),f'{w} 3 discard leaves; neither pet gained the item')
    pg.evaluate("p=>{meta.currentPet=p;render()}",U('2',2));ok(not pg.evaluate("([n,s])=>T.open(n,s).then(()=>T.form(n).elements.name.value)",['supply',OPEN['supply']]),f'{w} 3 the other pet starts with an empty form')
    pg.evaluate("p=>{close();meta.currentPet=p;render()}",U('1',1));ok(not errs,f'{w} 3 no page errors {errs[:2]}')
def leave(b,w):
    pg,errs=boot(b,w);bad=[]
    for name,sel in LEAVE:
        r=pg.evaluate("async ([n,s,q])=>{const er=await T.open(n,s);if(er)return er;let b=T.M().querySelector(q);if(!b)return 'no button';const c=await T.change(n),m=T.M();b=m.querySelector(q);b.click();await T.sleep(80);if(T.M()!==m||!T.warn())return 'left without asking';T.M().querySelector('[data-action=keepDraft]').click();await T.sleep(20);if(T.get(c.e)!==c.now||!c.e.isConnected)return 'input lost';b.click();await T.sleep(20);T.M().querySelector('[data-action=discardDraft]').click();await T.sleep(150);if(T.M()===m&&T.form(n)?.contains(c.e)&&!/observationDelete/.test(q))return 'discard did not go on';return T.warn()?'asked twice':''}",[name,OPEN_LEAVE.get(name,OPEN[name]),sel])
        if r:bad.append((name,sel,r))
    ok(not bad,f'{w} 4 {len(LEAVE)} buttons that lead away ask first {bad[:6]}');ok(not errs,f'{w} 4 no page errors {errs[:2]}')
def redraw(b,w):
    pg,errs=boot(b,w)
    r=pg.evaluate(r"""async()=>{const body=v=>'<form data-form="aFormAddedLater" data-id="1"><input name="any" value="'+v+'"><button type="button" data-action="r17Tools">← Back</button></form>';
     modal('x',body(''));let e=T.M().querySelector('[name=any]');T.set(e,'typed');modal('x',body('typed'));const m=T.M();await T.x();if(!T.warn())return 'a redrawn form forgot the change';
     T.M().querySelector('[data-action=keepDraft]').click();await T.sleep(20);m.querySelector('[data-action=r17Tools]').click();await T.sleep(50);if(!T.warn())return 'back did not ask';
     T.M().querySelector('[data-action=discardDraft]').click();await T.sleep(100);return T.warn()||T.M()===m?'discard asked again':''}""")
    ok(not r,f'{w} 5 a form that redraws itself still asks once, and discard goes on {r}');ok(not errs,f'{w} 5 no page errors {errs[:2]}')
with sync_playwright() as pw:
    engine=os.environ.get('PAWDAYS_BROWSER','chromium');browser=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(args=['--no-sandbox'])
    for width in (390,320):
        for part in (rule,cycle,save,leave,redraw):
            try:part(browser,width)
            except Exception as e:ok(False,f'{width} {part.__name__} stopped: {str(e)[:300]}')
    browser.close()
print('E3b unsaved forms',engine+':','FAIL '+str(len(fails)) if fails else 'PASS');sys.exit(1 if fails else 0)
