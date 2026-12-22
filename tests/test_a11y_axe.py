"""axe-core accessibility scan (guest mode, fake data). Fails on any violation (baseline 0 since 11/28);
set A11Y_REPORT_ONLY=1 to only write the report. A11Y_SHOTS=<dir> saves one screenshot per tab/theme.
Scans the 5 tabs (首頁／健康／回憶·活動／基金／設定) plus an armed delete (待確認刪除) at 390px in light and dark.
Needs: npm install (axe-core in node_modules), Python Playwright + Chromium.
Running: python tests/test_a11y_axe.py [out_dir]   (default out_dir: tests/a11y_report, git-ignored)"""
from pathlib import Path
import json, os, shutil, sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
AXE = ROOT / 'node_modules' / 'axe-core' / 'axe.min.js'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'tests' / 'a11y_report'
# Reuse the fake two-pet seed from the button sweep without running that test.
_src = (ROOT / 'tests' / 'sweep_all_buttons.py').read_text()
_ns = {'__file__': str(ROOT / 'tests' / 'sweep_all_buttons.py')}
exec(_src.split('SKIP_ACTIONS=')[0].split('with sync_playwright')[0], _ns)
SEED = _ns['SEED']
TABS = [('home', '首頁'), ('health', '健康'), ('diary', '回憶·活動'), ('fund', '基金'), ('settings', '設定'), ('armed', '待確認刪除')]
MOCK = """()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={};window.open=()=>null}"""


def scan(page, tab):
    page.evaluate("""()=>{document.querySelectorAll('dialog').forEach(d=>{try{d.close()}catch{}d.remove()});document.querySelectorAll('.modal').forEach(m=>m.remove())}""")
    if tab == 'settings':
        page.locator('#account-btn').click()
    elif tab == 'armed':  # 11/28: a record sheet with its delete button armed (待確認刪除)
        page.evaluate("()=>{meta.tab='health';render();const h=owned('health_records')[0];handleAction('editHealth',h.id)}")
        page.wait_for_timeout(300)
        page.locator('.modal [data-action=recordDelete]').click()
        page.wait_for_timeout(300)
        if not page.locator('.modal .pd-armed').count():
            raise RuntimeError('delete button did not arm')
    else:
        page.locator(f'.tabbar [data-tab={tab}]').first.click()
    page.wait_for_timeout(250)
    return page.evaluate("""async()=>{const r=await axe.run(document,{resultTypes:['violations']});
      return r.violations.map(v=>({id:v.id,impact:v.impact,help:v.help,url:v.helpUrl,nodes:v.nodes.map(n=>n.target.join(' ')).slice(0,200),count:v.nodes.length}))}""")


def main():
    if not AXE.exists():
        raise SystemExit('FAIL: node_modules/axe-core missing. Run npm ci before testing.')
    report_only = os.environ.get('A11Y_REPORT_ONLY') == '1'
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome') or None, args=['--no-sandbox'])
        for theme in ('light', 'dark'):
            ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', color_scheme=theme)
            page = ctx.new_page()
            page.clock.set_fixed_time('2026-11-05T21:00:00+08:00')
            page.on('dialog', lambda d: d.dismiss())
            page.set_content((ROOT / 'index.html').read_text())
            page.add_style_tag(content=(ROOT / 'style.css').read_text())
            page.evaluate(MOCK)
            for js in ('backup.js', 'app.js'):
                page.add_script_tag(content=(ROOT / js).read_text())
            page.evaluate(SEED)
            page.evaluate("(t)=>{document.documentElement.dataset.theme=t;document.documentElement.style.colorScheme=t}", theme)
            page.add_script_tag(path=str(AXE))
            for tab, label in TABS:
                try:
                    v = scan(page, tab)
                    state = page.evaluate("""()=>({bg:getComputedStyle(document.body).backgroundColor,theme:document.documentElement.dataset.theme||'',modal:!!document.querySelector('.modal'),h1:[...document.querySelectorAll('h1')].map(h=>h.textContent.trim())})""")
                    if os.environ.get('A11Y_SHOTS'):
                        d = Path(os.environ['A11Y_SHOTS']); d.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(d / f'{tab}_{theme}.png'))
                    print(f'{label}/{theme}: bg={state["bg"]} theme={state["theme"]} modal={state["modal"]} h1={state["h1"]}')
                except Exception as e:  # Record the failed scan and continue through the remaining views.
                    v = [{'id': 'scan-error', 'impact': 'n/a', 'help': str(e)[:200], 'url': '', 'nodes': [], 'count': 0}]
                results.append({'tab': label, 'theme': theme, 'violations': v})
                page.evaluate("(t)=>{document.documentElement.dataset.theme=t}", theme)
            ctx.close()
        browser.close()
    (OUT / 'axe_results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1))
    rules = {}
    for r in results:
        for v in r['violations']:
            e = rules.setdefault(v['id'], {'impact': v['impact'], 'help': v['help'], 'url': v['url'], 'total': 0, 'where': {}, 'examples': []})
            e['total'] += v['count']
            e['where'][f"{r['tab']}/{r['theme']}"] = v['count']
            for n in v['nodes']:
                if n not in e['examples'] and len(e['examples']) < 5: e['examples'].append(n)
    order = {'critical': 0, 'serious': 1, 'moderate': 2, 'minor': 3}
    mode = '僅報告' if report_only else '驗收模式'
    lines = [f'# axe-core 無障礙掃描（{mode}）', '', '390 寬、訪客模式假資料，5 個分頁＋待確認刪除 × 淺色／深色。', '',
             f"共 {len(rules)} 條規則、{sum(e['total'] for e in rules.values())} 個節點違規。", '',
             '| 規則 | 嚴重度 | 節點數 | 出現位置 | 說明 |', '|---|---|---|---|---|']
    for k, e in sorted(rules.items(), key=lambda kv: (order.get(kv[1]['impact'], 9), -kv[1]['total'])):
        where = '、'.join(f'{w}:{c}' for w, c in e['where'].items())
        lines.append(f"| [{k}]({e['url']}) | {e['impact']} | {e['total']} | {where} | {e['help']} |")
    lines += ['', '## 範例選擇器', '']
    for k, e in rules.items():
        lines.append(f"- **{k}**: " + '；'.join(f'`{x}`' for x in e['examples']))
    (OUT / 'AXE_REPORT.md').write_text('\n'.join(lines) + '\n')
    total = sum(e['total'] for e in rules.values())
    print(f"axe: {len(rules)} rules, {total} nodes -> {OUT/'AXE_REPORT.md'}")
    if rules and not report_only:
        raise SystemExit('FAIL axe: ' + ', '.join(f"{k}×{e['total']}" if e['total'] else k for k, e in rules.items()))
    print('REPORT-ONLY axe findings recorded' if rules else 'PASS axe 0 violations')


if __name__ == '__main__':
    main()
