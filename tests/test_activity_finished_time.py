"""Logging an activity afterwards: it must not end in the future, also right after midnight. Fake data, guest mode.
Two pets: a copy saved as it is, by day and after midnight, stays with its own pet. PAWDAYS_BROWSER=webkit runs in WebKit."""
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
    # two pets: save the copy with the real buttons and no changes; only the pet on screen gets one more entry
    p.evaluate("()=>{document.querySelector('.modal')&&close();handleAction('addPet')}"); p.locator('[name=name]').fill('假狗乙'); p.locator('form[data-form=pet] button:not([type=button])').click(); p.locator('.modal').wait_for(state='detached')
    first, second = p.evaluate("meta.state.pets.map(x=>x.id)"); engine = os.environ.get('PAWDAYS_BROWSER') or 'chromium'
    state = lambda: p.evaluate("()=>JSON.parse(JSON.stringify(meta.state))"); rows = lambda s, pet: [w for w in s['walk_sessions'] if w['pet_id'] == pet]
    p.evaluate("id=>changePet(id)", second); opened(); p.locator('[name=minutes]').fill('75'); submit(); p.locator('.modal').wait_for(state='detached')
    p.evaluate("id=>{meta.state.walk_sessions.find(w=>w.pet_id===id).duration_seconds=5400;saveGuest()}", first)
    for clock, pet, other, minutes, start, span in (
            ('2026-11-06T15:00:00+08:00', first, second, '90', ('2026-11-06', '13:30'), ['2026-11-06T05:30:00.000Z', '2026-11-06T07:00:00.000Z', 5400]),
            ('2026-11-06T15:10:00+08:00', second, first, '75', ('2026-11-06', '13:55'), ['2026-11-06T05:55:00.000Z', '2026-11-06T07:10:00.000Z', 4500]),
            ('2026-11-07T00:30:00+08:00', first, second, '90', ('2026-11-06', '23:00'), ['2026-11-06T15:00:00.000Z', '2026-11-06T16:30:00.000Z', 5400]),
            ('2026-11-07T00:40:00+08:00', second, first, '75', ('2026-11-06', '23:25'), ['2026-11-06T15:25:00.000Z', '2026-11-06T16:40:00.000Z', 4500])):
        p.clock.set_fixed_time(clock); p.evaluate("id=>changePet(id)", pet); before = state(); source = next(w['id'] for w in rows(before, pet) if w['duration_seconds'] == int(minutes) * 60)
        # an entry of the other pet cannot be copied from here
        refused = p.evaluate("async id=>{try{await activityRepeat(id);return ''}catch(e){return e.message}}", rows(before, other)[0]['id']); assert '不屬於目前毛孩' in refused, refused
        p.evaluate("id=>handleAction('activityEdit',id)", source); p.locator('.modal [data-action=activityRepeat]').click(); f = p.locator('form[data-form=activityManual]'); f.wait_for()
        assert when(p) == start and f.locator('[name=minutes]').input_value() == minutes, (clock, when(p))
        f.locator('button[type=submit], button:not([type])').first.click(); f.wait_for(state='detached'); after = state()
        known = {w['id'] for w in before['walk_sessions']}; new = [w for w in after['walk_sessions'] if w['id'] not in known]
        assert len(new) == 1 and new[0]['pet_id'] == pet and [new[0]['started_at'], new[0]['ended_at'], new[0]['duration_seconds']] == span, (clock, new)
        assert [w for w in after['walk_sessions'] if w['id'] in known] == before['walk_sessions'], 'the earlier entries are unchanged'
        assert rows(after, other) == rows(before, other) and {k: v for k, v in after.items() if k != 'walk_sessions' and isinstance(v, list)} == {k: v for k, v in before.items() if k != 'walk_sessions' and isinstance(v, list)}, 'nothing else changes'
        p.reload(); p.wait_for_function("meta.state.pets.length===2"); assert state()['walk_sessions'] == after['walk_sessions'], 'the same after a reload'
        print(f"PASS {engine} {clock} direct save: pet {'A' if pet == first else 'B'} +1 {span}, pet {'B' if pet == first else 'A'} +0, {len(known)} earlier entries unchanged, same after reload")
    assert not errors, errors
print('PASS activity logged afterwards: ends now or earlier, also across midnight')
