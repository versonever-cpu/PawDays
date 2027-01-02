"""C200 batch 26 (096-098): the English pet list said 「🌈 紀念模式 · Together (4292 days)」; insight sheets, 今日紀錄, 那年今日 and
the recap showed ISO dates (2026-11-30). They now read 「🌈 In memory · 4,292 days together」 and 11/30（一） / Mon, Nov 30.
Display only. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
EN="localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()"
def sheet(p,a,sel):
  p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(300);t=p.evaluate(f"document.querySelector('{sel}')?.textContent");return t
WANT={0:{'insightOverview':'第一筆紀錄 11/1（日），最近一筆 11/29（日）。','mcTodayLog':'假犬阿福・11/30（一）。','r17OnDay':'假犬阿福・今天 11/30（一）','r17Recap':'假犬阿福・11/1 ～ 11/30'},
      1:{'insightOverview':'First record Sun, Nov 1, latest Sun, Nov 29.','mcTodayLog':'假犬阿福 · Mon, Nov 30.','r17OnDay':'假犬阿福 · today is Mon, Nov 30','r17Recap':'假犬阿福 · Nov 1 to Nov 30'}}
SEL={'insightOverview':'.modal p.caption','mcTodayLog':'.modal p.smallprint','r17OnDay':'.modal p.caption','r17Recap':'[data-r17-recap-range]'}
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      L=tag+(' en' if en else ' zh')
      if en:p.evaluate(EN);p.wait_for_timeout(300)
      for a,w in WANT[en].items():
        t=sheet(p,a,SEL[a]);ok(bool(t) and t.startswith(w) and '2026-' not in t,f'{L} 097/098 {a}: {t!r}');h.close(p)
      p.evaluate("handleAction('insightHealthKind','visit')");p.wait_for_timeout(300)
      sm=p.evaluate("[...document.querySelectorAll('.modal .entry-text small')].map(n=>n.textContent)")
      ok(sm[:1]==[('Sun, Nov 29' if en else '11/29（日）')],f'{L} 097 visit list dates {sm}')
      h.layout(p,f'{L} visit sheet');h.close(p)
      p.evaluate("handleAction('pets')");p.wait_for_timeout(300)
      pm=p.evaluate("[...document.querySelectorAll('.modal .pet-meta small')].map(n=>n.textContent)")
      ok(pm[1]==('🌈 In memory · 4,292 days together' if en else '🌈 紀念模式 · 相伴 4292 天'),f'{L} 096 memorial pet line {pm}')
      h.layout(p,f'{L} pets sheet');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 26:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
