"""Logging an activity afterwards: it must not end in the future, also right after midnight. Fake data, guest mode."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from fixtures.document_browser_cases import document_test_page

def when(p):
    f = p.locator('form[data-form=activityManual]')
    return f.locator('[name=occurred_on]').input_value(), f.locator('[name=start_time]').input_value()


with sync_playwright() as pw, document_test_page(pw, ROOT) as (p, _):
    errors = []; p.on('pageerror', lambda e: errors.append(str(e)))
    p.clock.set_fixed_time('2026-11-06T00:05:30+08:00')
    p.locator('[data-action=addPet]').click(); p.locator('[name=name]').fill('假狗散步'); p.locator('form[data-form=pet] button:not([type=button])').click()
    walks = lambda: p.evaluate("meta.state.walk_sessions.map(w=>[w.started_at,w.ended_at,w.duration_seconds])")
    opened = lambda: p.evaluate("handleAction('addActivity')")
    submit = lambda: p.locator('form[data-form=activityManual]').evaluate('f=>f.requestSubmit()')
    opened(); assert when(p) == ('2026-11-05', '23:45'), when(p)
    p.locator('[data-action=pickMinutes][data-id="45"]').click(); assert when(p) == ('2026-11-05', '23:20'), when(p)
    p.locator('[name=minutes]').fill(''); assert when(p) == ('2026-11-05', '23:20'), 'an empty value keeps the last time'
    p.locator('[name=minutes]').fill('10'); assert when(p) == ('2026-11-05', '23:55'), when(p)
    submit(); p.locator('.modal').wait_for(state='detached')
    assert walks() == [['2026-11-05T15:55:00.000Z', '2026-11-05T16:05:00.000Z', 600]], walks()
    # a time the owner chose is kept, and an activity that would end later than now is refused with a reason
    p.clock.set_fixed_time('2026-11-06T12:00:00+08:00'); opened(); assert when(p) == ('2026-11-06', '11:40'), when(p)
    p.locator('[name=start_time]').fill('11:50'); p.locator('[name=minutes]').fill('30'); assert when(p) == ('2026-11-06', '11:50'), when(p)
    submit(); p.wait_for_function("document.body.innerText.includes('結束時間不可晚於現在')"); assert len(walks()) == 1 and p.locator('.modal').count()
    p.locator('[data-b19-for=start_time] [data-b19-value=ago0]').click(); assert when(p) == ('2026-11-06', '11:30'), when(p)
    submit(); p.locator('.modal').wait_for(state='detached'); assert walks()[-1][1] == '2026-11-06T04:00:00.000Z', walks()
    # 今天再記一筆: the start follows the minutes of the copied entry, so it can be saved as it is, also right after midnight
    p.evaluate("()=>{meta.state.walk_sessions[0].duration_seconds=5400;saveGuest()}"); again = lambda: p.evaluate("()=>{handleAction('activityEdit',meta.state.walk_sessions[0].id);handleAction('activityRepeat',meta.state.walk_sessions[0].id)}")
    again(); assert p.locator('form[data-form=activityManual] [name=minutes]').input_value() == '90' and when(p) == ('2026-11-06', '10:30'), when(p)
    p.clock.set_fixed_time('2026-11-07T00:30:00+08:00'); p.evaluate('()=>close()'); again(); assert when(p) == ('2026-11-06', '23:00'), when(p)
    count = len(walks()); submit(); p.locator('.modal').wait_for(state='detached'); assert len(walks()) == count + 1 and ['2026-11-06T15:00:00.000Z', '2026-11-06T16:30:00.000Z', 5400] in walks(), walks()
    p.evaluate("()=>{meta.state.walk_sessions[0].duration_seconds=600;saveGuest()}"); p.clock.set_fixed_time('2026-11-06T12:00:00+08:00')
    # the edit sheet has the same rule
    p.evaluate("handleAction('activityEdit',meta.state.walk_sessions[0].id)"); f = p.locator('form[data-form=activityEdit]')
    f.locator('[name=occurred_on]').fill('2026-11-06'); f.locator('[name=start_time]').fill('11:55'); f.locator('[name=minutes]').fill('20'); before = walks()
    f.evaluate('f=>f.requestSubmit()'); p.wait_for_timeout(400); assert walks() == before and f.count()
    f.locator('[name=minutes]').fill('5'); f.evaluate('f=>f.requestSubmit()'); f.wait_for(state='detached')
    assert ['2026-11-06T03:55:00.000Z', '2026-11-06T04:00:00.000Z', 300] in walks(), walks()
    assert not errors, errors
print('PASS activity logged afterwards: ends now or earlier, also across midnight')
