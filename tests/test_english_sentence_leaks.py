"""English screens must not show whole Chinese sentences: medicine times, reminders, tasks, visits, profile, care backfill."""
import re
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from fixtures.document_browser_cases import document_test_page

SEED = """()=>{const d=n=>addDays(localDate(),n),at='2026-10-01T00:00:00.000Z',med=(id,x)=>({id,pet_id:'p',name:id,dose:'1',instructions:'',active:true,created_at:at,...x}),care=(id,next)=>({id,pet_id:'p',kind:'flea',title:id,repeat_unit:'day',repeat_every:30,next_due_on:d(next),last_done_on:d(next-30),active:true,created_at:at});
 meta.state.pets=[{id:'p',name:'Momo',species:'dog',birthday:'2022-01-01',joined_on:'2024-01-01'}];meta.currentPet='p';meta.state.medications=[med('Supplement',{start_on:d(-5)}),med('Weekly',{start_on:d(-14),reminder_time:'09:00'}),med('Drops',{start_on:d(-1),reminder_time:'08:00'})];
 meta.state.care_routines=[care('Late',-10),care('Soon',3),care('Bath',-1),care('Tick',0)];localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');saveGuest();render()}"""

with sync_playwright() as pw, document_test_page(pw, ROOT) as (p, _):
    errors = []; p.on('pageerror', lambda e: errors.append(str(e))); p.evaluate(SEED)

    def check(where, box, *wanted):
        p.wait_for_function("([s,w])=>{const t=document.querySelector(s)?.innerText||'';return w.every(x=>t.includes(x))}", arg=[box, list(wanted)], timeout=5000)
        left = [l for l in p.locator(box).first.inner_text().split('\n') if re.search('[\u4e00-\u9fff]', l)]
        assert not left, (where, left)

    def sheet(action, *wanted, arg=''):
        p.evaluate("([a,i])=>handleAction(a,i)", [action, arg]); check(action, '.modal', *wanted); p.evaluate('close()')
    p.evaluate("meta.tab='home';render()"); check('home', '#screen [data-action=todayTasks]', ' tasks (', ' more)')
    p.evaluate("meta.tab='health';render()"); check('health', '#screen')
    sheet('medReminders', 'Pick a medication', 'Every day, no time set', '(ongoing)')
    sheet('visitOverview', 'Overdue since ', 'Due Nov 9, 2026 (in 3 days)')
    sheet('petProfile', 'Not filled in yet: profile photo', 'You can skip any of these', arg='p')
    sheet('routineBackfill', 'The next date counts from the day it was done (every 30 days)', arg='Late')
    assert not errors, errors
print('PASS English screens: no Chinese sentences left in six places')
