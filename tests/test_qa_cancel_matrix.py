"""QA cancel matrix: 108 edit/delete cancel scenarios merged from the QA PRs #98-#205 (tests only, fake data, guest mode).
Every scenario runs at 390 and 320 wide; PAWDAYS_BROWSER=webkit runs WebKit. QA_ONLY=117,131 runs only those PRs.
Each scenario's steps and checks are the original PR's, unchanged; shared steps live in tests/qa_cancel/harness.py.
Exit 1 if any scenario fails."""
import os, sys, importlib, pkgutil, traceback, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright
import qa_cancel
from qa_cancel.harness import ENGINE
only = {int(x) for x in os.environ.get('QA_ONLY', '').split(',') if x.strip()}
scenarios = []
for m in pkgutil.iter_modules(qa_cancel.__path__):
    if m.name.startswith('qa_'):
        scenarios += importlib.import_module('qa_cancel.' + m.name).SCENARIOS
scenarios.sort()
if only: scenarios = [s for s in scenarios if s[0] in only]
passed, failed = [], []
with sync_playwright() as pw:
    for n, name, build in scenarios:
        run = build(); t = time.time()
        for w in (390, 320):
            try:
                run(pw, w); passed.append((n, w))
            except Exception as e:
                msg = (str(e) or type(e).__name__).strip().splitlines()[0][:300]
                failed.append((n, name, w, msg)); print(f'FAIL #{n} {name} {w}: {msg}')
        print(f'done #{n} {name} ({time.time()-t:.0f}s)', flush=True)
print(f'qa cancel matrix ({ENGINE}): {len(scenarios)} scenarios, {len(passed)} width-runs passed, {len(failed)} failed')
sys.exit(1 if failed else 0)
