"""QA: water edit - cancel-button (✕) retry, two rounds different amounts.

Water kind=water status=less amount=340mL, form[data-form=observation]
whitelist. Round1 amount->777, press sheet close button
(.modal-top [data-action=close] ✕, not Esc, not backdrop): unsaved
warning, ✕ again warning kept single, discardDraft closes. Reopen 340
proving unsaved, round2 amount->888, ✕ again same. Changed amounts
never saved. Distinct from water edit-Esc-retry (Esc route) and
edit-outside-retry (backdrop route). Baseline
14da2fd6f727c0d43f18afae537049c3e4371e3e Chromium 390/320.
WebKit/cloud/real NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
RESULTS=[]; CLOCK='2026-12-24T07:26:00+08:00'; ORIG_NOTE='QA原始備註飲水編輯關閉取消二次'
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health(page):
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def run(pw,width):
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=b.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA飲水編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("observationForm('water')"); form=page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=less]').check(); form.locator('[name=amount]').fill('340'); form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click(); page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1"); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))"); rec=json.loads(orig)
    assert rec['kind']=='water' and rec['status']=='less' and rec['amount']==340 and ORIG_NOTE in (rec.get('note') or ''),orig
    store_before=page.evaluate("JSON.stringify(__store)"); assert ORIG_NOTE in health(page)
    outcomes=[]
    for attempt,new_amount in ((1,'777'),(2,'888')):
        page.locator('[data-action=editObservation]').first.click(); page.wait_for_timeout(200)
        form=page.locator('form[data-form=observation]'); assert form.count()==1
        assert form.locator('[name=amount]').input_value()=='340','reopen original amount'
        form.locator('[name=amount]').fill(new_amount)
        # cancel via sheet close button ✕ (not Esc, not backdrop)
        page.locator('.modal-top [data-action=close]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count()==1,'✕ must not silently close dirty edit'
        warning=page.locator('[data-draft-warning]'); assert warning.count()==1,'discard warning expected after ✕'
        assert '還有未儲存的修改' in warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")==orig
        if attempt==1: page.screenshot(path=str(HERE/'evidence'/f'water-edit-cancel-retry-{width}.png'))
        # ✕ again while warning shown: single warning kept
        page.locator('.modal-top [data-action=close]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count()==1
        assert page.locator('[data-draft-warning]').count()==1,'warning must stay single'
        outcomes.append((1,1))
        page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count()==0
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
    assert ORIG_NOTE in health(page)
    store=json.loads(store_before); page.close()
    page=b.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time(CLOCK)
    page.on('pageerror',lambda e:errors.append(str(e))); load(page,store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")==orig
    assert ORIG_NOTE in health(page); assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
    b.close()
    RESULTS.append(f'PASS width={width} water less 340mL edit amount->777 cancel-button(✕), reopen 340, amount->888 ✕ again outcomes={outcomes}, warning+discardDraft, changes not saved, record kept, storage byte-identical, reload unchanged; FINDING ✕ on dirty edit shows unsaved warning both rounds, ✕ again keeps single warning, discardDraft required')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA water edit cancel-button retry\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium widths 390/320 Asia/Taipei clock 2026-12-24T07:26+08:00\nwater less 340mL round1 777 round2 888 cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop), distinct from edit-Esc-retry and edit-outside-retry\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN\nCloud/real: NOT_RUN\n')
print('PASS water edit cancel retry')
