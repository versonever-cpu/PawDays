#!/usr/bin/env python3
"""PD-01-02: requirement traceability. Links each checklist task ID to the code, tests, SQL drafts
and docs that mention it, and fails when:
  - code/tests cite an ID that is not in the checklist (typo or removed task);
  - (reported as GAP, not failing) an item marked partially implemented has no evidence file and no test/code citing it;
  - an item marked done (已驗收完成) has no test citing it.
Writes docs/REQUIREMENT_TRACE.md with --write. Offline; reads git-tracked files only."""
from pathlib import Path
import json, re, subprocess, sys
ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'docs/COMPLETE_LAUNCH_CHECKLIST.json').read_text(encoding='utf-8'))
items = []
def walk(o):
    if isinstance(o, dict):
        if str(o.get('id', '')).startswith('PD-') and 'status' in o: items.append(o)
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(data)
ids = {i['id']: i for i in items}
try:
    files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
except Exception:
    files = [str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts]
files = [f for f in files if f and re.search(r'\.(js|cjs|mjs|py|sql|sh|yml|md|html|css)$', f)
         and not f.startswith(('tests/pg16/', 'node_modules/')) and f not in ('docs/COMPLETE_LAUNCH_CHECKLIST.md', 'docs/REQUIREMENT_TRACE.md')]
ID_RE = re.compile(r'PD-(\d\d)-(\d\d)')
cites, unknown = {}, []
for f in files:
    p = ROOT / f
    if not p.is_file(): continue
    try: text = p.read_text(encoding='utf-8')
    except Exception: continue
    for n, line in enumerate(text.split('\n'), 1):
        for m in ID_RE.finditer(line):
            pid = m.group(0)
            if pid in ids: cites.setdefault(pid, set()).add(f)
            elif not f.startswith('docs/'): unknown.append(f'{f}:{n} cites {pid}, which is not in the checklist')
def kind(f):
    return 'test' if f.startswith('tests/') else 'code' if f.endswith(('.js', '.cjs', '.html', '.css')) and not f.startswith('docs/') else 'sql' if f.endswith('.sql') else 'script' if f.startswith('scripts/') else 'doc'
EVID = re.compile(r'(?<![\w/.-])((?:docs|tests|scripts|supabase/patches|features)/[\w./\-一-鿿]+?\.(?:md|py|mjs|cjs|sql|js|json))')
errors, rows, gaps = list(unknown), [], []
for pid, it in sorted(ids.items()):
    ev = {e for s in it.get('evidence', []) for e in EVID.findall(s) if (ROOT / e).exists()}
    linked = cites.get(pid, set()) | ev
    tests = sorted(f for f in linked if kind(f) == 'test' or f.startswith('scripts/check'))
    st = it['status']
    concrete = {f for f in linked if kind(f) != 'doc'} | ev  # a doc that merely lists IDs is not evidence
    if st in ('已有部分實作／待完整驗收', '已驗收完成') and not concrete:
        gaps.append(pid)
    if st == '已驗收完成' and not tests:
        errors.append(f'{pid} is marked done but no test cites it')
    rows.append((pid, it['title'], st, tests, sorted(f for f in linked if f not in tests)))
if '--write' in sys.argv:
    out = ['# 需求追蹤表（自動產生）', '',
           '由 `python3 scripts/trace_requirements.py --write` 產生；請勿手改。每列列出提到該任務 ID 的測試與其他檔案（程式、SQL、文件）。', '',
           '| 任務 | 名稱 | 狀態 | 測試／檢查 | 其他關聯檔案 |', '|---|---|---|---|---|']
    if gaps:
        out[4:4] = ['**證據缺口（狀態寫部分實作，但沒有證據檔，也沒有程式／測試提到它）：** ' + '、'.join(gaps), '']
    for pid, title, st, tests, other in rows:
        out.append(f"| {pid} | {title} | {st} | {'<br>'.join(tests) or '—'} | {'<br>'.join(other[:6]) + (' …' if len(other) > 6 else '') or '—'} |")
    (ROOT / 'docs/REQUIREMENT_TRACE.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
for g in gaps: print('GAP', g, 'is marked partially implemented but has no evidence file or citing code/test')
for e in errors: print('FAIL', e)
traced = sum(1 for r in rows if r[3] or r[4])
print(f'{len(rows)} tasks, {traced} traced to files, {sum(1 for r in rows if r[3])} with tests, {len(gaps)} evidence gaps, {len(errors)} errors')
sys.exit(1 if errors else 0)
