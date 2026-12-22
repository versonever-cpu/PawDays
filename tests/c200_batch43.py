"""C200 batch 43 (126): the 8px rule (Boss 12/01「所有按鈕欄位不可以黏在一起」) reaches the sheets opened from every tile on the five
tabs and from Claude's insight sheets: date/time quick chips under each field, amount/goal chips, 期間回顧 switches, home
order ↑↓, 自訂項目 rows, 計時 presets, 技能 chips, 出門清單 rows, and 「更新趨勢」 over 近 7／30 天. voice-studio.js
(GPT's) is reported on the workboard, not changed here. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS=re.search(r'GAPS="""(.*?)"""',(ROOT/'tests/c200_batch42.py').read_text(),re.S).group(1)
SKIP={'voiceManage'}
ACTS=['insightWeight','insightOverview','insightActivityHours','insightActivityWeeks','insightFundYear','insightFundTop','insightBudget','insightGoal','healthYear','r17Tools','r17Contacts','r17Moods','r17Recap','todayTasks','mcTodayLog','mcAllPets','homeLayout','vetSummary','careHandoff','quickWeight']
with sync_playwright() as pw:
  for en,w in ((0,390),(0,320),(1,390)):
    b,p,errs=h.boot(pw,False);L=('en' if en else 'zh')+f' {w}';p.set_viewport_size({'width':w,'height':844})
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    seen=0
    for tab in ('home','diary','health','walk','fund'):
      p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(250)
      acts=p.evaluate("[...new Set([...document.querySelectorAll('#screen .cl-tile[data-action],#screen .pd-tile[data-action]')].map(b=>b.dataset.action))]")
      for a in acts:
        if a in SKIP:continue
        p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(100)
        p.evaluate("a=>{document.querySelectorAll('#screen details').forEach(d=>d.open=true);document.querySelector('#screen [data-action=\"'+a+'\"]')?.click()}",a);p.wait_for_timeout(400)
        if not p.query_selector('.modal'):continue
        seen+=1;g=p.evaluate(GAPS);ok(not g,f'{L} {tab} tile {a} no stuck controls {g[:3]}');h.close(p)
    for a in ACTS:
      p.evaluate("meta.tab='health';render()");p.wait_for_timeout(100);p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(400)
      if not p.query_selector('.modal'):continue
      seen+=1;g=p.evaluate(GAPS);ok(not g,f'{L} sheet {a} no stuck controls {g[:3]}');h.close(p)
    ok(seen>=40,f'{L} sheets checked {seen}')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 43:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
