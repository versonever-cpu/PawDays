"""C200 batch 34 (111): Chinese sheet captions still read 「2026-11-24 ～ 2026-11-30」 (本週回顧, 健康評估, 活動期間) and
「最近一次就醫：2026-11-29」. They now read 「11/24 ～ 11/30」 and 「最近一次就醫：11/29（日）」; shared text bodies keep their
wording. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CAP="[...document.querySelectorAll('.modal :is(p.caption,caption,label):not(:has(select,textarea))')].map(n=>n.textContent)"
WANT={'weeklyReview':'假犬阿福 · 11/24 ～ 11/30（最近 7 天）','activityPeriod':'假犬阿福 · 11/24 ～ 11/30','healthAssessment':'11/24 ～ 11/30（按事件原日期）','visitOverview':'最近一次就醫：11/29（日）'}
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for a,w in WANT.items():
      p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(400)
      c=p.evaluate(CAP)
      ok(w in c and not any(re.search(r'\d{4}-\d\d-\d\d',x) for x in c),f'{tag} 111 {a}: {[x for x in c if "～" in x or "就醫" in x][:3]}')
      h.layout(p,f'{tag} {a}');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 34:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
