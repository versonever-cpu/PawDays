"""C200 batch 25 (093-095): health lists showed raw ISO dates, and every observation said 「(UTC+08:00)」 even in the phone's
own zone (English: "(UTC+8:00 AM)"). Dates now read 11/30（一） / Mon, Nov 30; a zone appears only when it differs from this
device. Display only. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
SM="[...document.querySelectorAll('#screen .entry-text small, #screen li[data-since] small')].map(n=>n.textContent)"
EN="localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()"
ZH="localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()"
ABROAD="(()=>{const o=meta.state.health_observations.find(x=>x.occurred_on==='2026-11-28');meta.state.health_observations.push({...structuredClone(o),id:'c200-abroad',occurred_on:'2026-11-27',utc_offset_minutes:540});saveGuest();render()})()"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    stored=p.evaluate("JSON.stringify(meta.state.health_observations)")
    p.evaluate("document.querySelector('.tabbar [data-tab=health]').click()");p.wait_for_timeout(400)
    s=p.evaluate(SM)
    ok('11/30（一）11:00 · 本機記錄' in s,f'{tag} 093 zh observation line, no zone: {s}')
    ok('11/29（日）· 假動物醫院' in s,f'{tag} 094 zh visit date: {s}')
    ok(not any('2026-11' in x or 'UTC' in x for x in s),f'{tag} 093 no ISO date or zone left')
    p.evaluate(ABROAD);p.wait_for_timeout(300);s=p.evaluate(SM)
    ok('11/27（五）12:00 (UTC+09:00) · 本機記錄' in s,f'{tag} 095 other zone kept: {s}')
    ok(p.evaluate("JSON.stringify(meta.state.health_observations.filter(x=>x.id!=='c200-abroad'))")==stored,f'{tag} 093 stored records untouched')
    h.layout(p,f'{tag} health')
    p.evaluate(EN);p.wait_for_timeout(400);s=p.evaluate(SM)
    ok('Mon, Nov 30, 11:00 AM · Logged on this device' in s,f'{tag} 093 English line: {s}')
    ok('Fri, Nov 27, 12:00 PM (UTC+09:00) · Logged on this device' in s,f'{tag} 095 English other zone: {s}')
    ok('Sun, Nov 29 · 假動物醫院' in s and not any('AM)' in x or '2026-11' in x for x in s),f'{tag} 094 English visit date, no "UTC+8:00 AM"')
    p.evaluate("render();render()");p.wait_for_timeout(300)
    ok(p.evaluate(SM)==s,f'{tag} 093 stable after re-render')
    h.layout(p,f'{tag} health English')
    p.evaluate(ZH);p.wait_for_timeout(400)
    ok('11/30（一）11:00 · 本機記錄' in p.evaluate(SM),f'{tag} 093 back to Chinese')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 25:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
