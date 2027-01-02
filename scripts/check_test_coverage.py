#!/usr/bin/env python3
"""PD-23-03: every test file actually runs. Each tests/test_* and tests/check_* file must be run by CI
(.github/workflows/ci.yml directly, through a glob, or through an npm script CI calls); a test that runs nowhere
fails. Reports which browser tests also run on WebKit (Safari engine) and which run only locally.
All of these are emulated browsers or PGlite: none is real-iPhone evidence (that stays in PD-23-04).
--write produces docs/TEST_MATRIX.md. Offline."""
from pathlib import Path
import fnmatch, json, re, sys
ROOT = Path(__file__).resolve().parents[1]
ci = (ROOT / '.github/workflows/ci.yml').read_text(encoding='utf-8')
local = (ROOT / 'tests/run_all_local.sh').read_text(encoding='utf-8')
pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
npm_used = ' '.join(v for k, v in pkg.get('scripts', {}).items() if re.search(r'npm run ' + re.escape(k) + r'\b', ci))
tests = sorted(p.name for p in (ROOT / 'tests').iterdir() if p.is_file() and re.match(r'(test|check)_.*\.(py|mjs|cjs|js)$', p.name))
GLOB = re.compile(r'tests/([\w*?\[\].-]+\*[\w*?\[\].-]*)')
def runs_in(text, name):
    stem = name.rsplit('.', 1)[0]
    if re.search(r'(?<![\w])' + re.escape(name) + r'(?![\w])', text): return True
    # names inside "for t in a b c; do python tests/$t.py" loops
    for m in re.finditer(r'for \w+ in ([^;]+);\s*do[^\n]*tests/\$\w+\.(\w+)', text):
        if name.endswith('.' + m.group(2)) and stem in m.group(1).replace('\\\n', ' ').split(): return True
    return any(fnmatch.fnmatch(name, g) for g in GLOB.findall(text))
def webkit(text, name):
    stem = name.rsplit('.', 1)[0]
    for line in text.split('\n'):
        if 'webkit' in line.lower() and (stem + '.py' in line or re.search(r'(?<![\w])' + re.escape(stem) + r'(?![\w])', line)): return True
    # loops whose body sets PAWDAYS_BROWSER=webkit
    for m in re.finditer(r'for \w+ in ([^;]+);\s*do\s*PAWDAYS_BROWSER=webkit', text):
        if stem in m.group(1).split(): return True
    return False
rows, errors, local_only = [], [], []
for t in tests:
    in_ci = runs_in(ci, t) or runs_in(npm_used, t)
    in_local = runs_in(local, t)
    wk = t.endswith('.py') and webkit(ci, t)
    kind = 'PGlite 資料庫' if 'pglite' in t else '瀏覽器' if t.endswith('.py') and t.startswith('test_') else '靜態／Node'
    rows.append((t, kind, in_ci, wk, in_local))
    if not in_ci and not in_local: errors.append(f'{t} is not run by CI or the local runner')
    elif not in_ci: local_only.append(t)
if '--write' in sys.argv:
    y = lambda b: '✅' if b else '—'
    out = ['# 測試覆蓋矩陣（自動產生，PD-23-03）', '',
           '由 `python3 scripts/check_test_coverage.py --write` 產生；請勿手改。',
           '「Chromium／WebKit」都是電腦上的模擬瀏覽器，**不是 iPhone 實機證據**；實機驗收另列於 PD-23-04。PGlite 是本機模擬資料庫，不是正式 Supabase。', '',
           f'共 {len(rows)} 個測試檔；CI 執行 {sum(r[2] for r in rows)} 個，其中 {sum(r[3] for r in rows)} 個也在 WebKit（Safari 引擎）執行；只在本機執行 {len(local_only)} 個。', '',
           '| 測試 | 類型 | CI | CI WebKit | 本機腳本 |', '|---|---|---|---|---|']
    out += [f'| {t} | {k} | {y(c)} | {y(w) if k == "瀏覽器" else "不適用"} | {y(l)} |' for t, k, c, w, l in rows]
    (ROOT / 'docs/TEST_MATRIX.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
for t in local_only: print('LOCAL-ONLY', t, 'runs in tests/run_all_local.sh but not in CI')
for e in errors: print('FAIL', e)
print(f'{len(rows)} test files: {sum(r[2] for r in rows)} in CI, {sum(r[3] for r in rows)} also on WebKit, {len(local_only)} local only, {len(errors)} not run anywhere')
sys.exit(1 if errors else 0)
