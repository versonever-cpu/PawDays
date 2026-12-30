"""The generators that own the end of app.js, and the shared fixture contract, must refuse a broken tail.
Runs the real sync scripts (--check and write mode) on changed copies of app.js, in a temporary folder. No browser.

  python3 tests/test_generated_block_sync.py                  all cases
  python3 tests/test_generated_block_sync.py --list           case ids
  python3 tests/test_generated_block_sync.py --flip CASE_ID   self-test: turns one expectation around, so it must FAIL
"""
import argparse
import hashlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests' / 'fixtures'))
from generated_block_contract import tail_errors

REAL = (ROOT / 'app.js').read_text(encoding='utf-8')
SYNCS = ['claude_round18', 'temporary_sitter', 'vet_full_report']
R18_END = '/* END GENERATED CLAUDE ROUND 18 */'


def block(name, source):
    begin, end = f'/* BEGIN GENERATED {name} — edit features/{source} */', f'/* END GENERATED {name} */'
    assert REAL.count(begin) == REAL.count(end) == 1, name
    return begin, end, REAL[REAL.index(begin):REAL.index(end) + len(end)] + '\n'


R17B, R17E, r17 = block('CLAUDE ROUND 17', 'claude-round17.js')
R18B, R18E, r18 = block('CLAUDE ROUND 18', 'claude-round18.js')
R30B, R30E, r30 = block('CLAUDE ROUND 30', 'claude-round30.js')
SITB, SITE, sitter = block('PD-103 TEMPORARY SITTER', 'temporary-sitter.js')
VETB, VETE, vet = block('VET FULL REPORT', 'vet-full-report.js')


def swap(old, new, app=REAL):
    assert app.count(old) == 1, old
    return app.replace(old, new)


def made_up(name, source):
    return f'/* BEGIN GENERATED {name} — edit features/{source} */\n/* fake */\n/* END GENERATED {name} */\n'


GOOD = {'both-blocks': REAL}
BAD = {
    'unknown-name-missing-source': REAL + made_up('INVALID', 'no-such-file.js'),
    'unknown-name-real-source': REAL + made_up('INVALID', 'vet-full-report.js'),
    'unknown-name-between-blocks': swap(VETB, made_up('INVALID', 'vet-full-report.js') + VETB),
    'vet-source-missing': swap(VETB, VETB.replace('vet-full-report.js', 'no-such-file.js')),
    'vet-source-of-sitter': swap(VETB, VETB.replace('vet-full-report.js', 'temporary-sitter.js')),
    'sitter-source-missing': swap(SITB, SITB.replace('temporary-sitter.js', 'no-such-file.js')),
    'sitter-source-of-vet': swap(SITB, SITB.replace('temporary-sitter.js', 'vet-full-report.js')),
    'round30-source-of-round29': swap(R30B, R30B.replace('claude-round30.js', 'claude-round29.js')),
    'begin-without-source': swap(VETB, '/* BEGIN GENERATED VET FULL REPORT */'),
    'vet-twice': REAL + vet,
    'sitter-twice': REAL + sitter,
    'both-twice': REAL + sitter + vet,
    'vet-copy-before-round17': swap(R17B, vet + R17B),
    'round18-twice': REAL + r18,
    'vet-before-sitter': swap(vet, '').replace(SITB, vet + SITB),
    'round30-after-vet': swap(r30, '') + r30,
    'vet-end-name-wrong': swap(VETE, '/* END GENERATED INVALID */'),
    'sitter-end-name-wrong': swap(SITE, '/* END GENERATED INVALID */'),
    'end-names-swapped': swap(VETE, '/* TMP */').replace(SITE, VETE).replace('/* TMP */', SITE),
    'vet-end-missing': swap(VETE, ''),
    'vet-begin-missing': swap(VETB, ''),
    'sitter-end-missing': swap(SITE, ''),
    'sitter-begin-missing': swap(SITB, ''),
    'vet-inside-sitter': swap(vet, '').replace(SITE, vet + SITE),
    'code-after-last-block': REAL + 'junk\n',
    'code-between-blocks': swap(VETB, 'junk\n' + VETB),
    'code-before-sitter': swap(SITB, 'junk\n' + SITB),
}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]


def sync(name, app, *args):
    """Return (exit code, app.js untouched, first line of the message)."""
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        (t / 'features').symlink_to(ROOT / 'features')
        (t / 'app.js').write_text(app, encoding='utf-8')
        r = subprocess.run(['node', str(ROOT / 'scripts' / f'sync_{name}.cjs'), *args], cwd=t, capture_output=True, text=True)
        same = (t / 'app.js').read_text(encoding='utf-8') == app
    text = (r.stdout + r.stderr).splitlines()
    said = next((x for x in text if x.startswith(('Error:', 'PASS'))), text[0] if text else '')
    return r.returncode, same, said


def all_cases():
    for kind, group in (('accept', GOOD), ('reject', BAD)):
        for name, app in group.items():
            yield f'fixture/{name}', kind, app, None
            for s in SYNCS:
                yield f'{s}/check/{name}', kind, app, (s, '--check')
                yield f'{s}/write/{name}', kind, app, (s,)
    # A generator may be missing one block, but only the generator that owns it complains, and only it may add it.
    for name, app, owner in (('no-vet', swap(vet, ''), 'vet_full_report'), ('no-sitter', swap(sitter, ''), 'temporary_sitter')):
        yield f'fixture/{name}', 'accept', app, None
        for s in SYNCS:
            yield f'{s}/check/{name}', 'reject' if s == owner else 'accept', app, (s, '--check')


def run(case):
    _, _, app, call = case
    if call is None:
        errors = tail_errors(app, R18_END)
        return ('reject' if errors else 'accept'), '; '.join(errors)[:140]
    code, same, said = sync(call[0], app, *call[1:])
    got = ('reject' if code else 'accept') if same else 'wrote'  # none of these cases may change the file
    return got, f'exit={code} app.js={"unchanged" if same else "WRITTEN"} {said[:140]}'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--list', action='store_true')
    p.add_argument('--flip', metavar='CASE_ID')
    a = p.parse_args()
    cases = list(all_cases())
    ids = [c[0] for c in cases]
    assert len(ids) == len(set(ids))
    if a.list:
        print('\n'.join(ids))
        return
    if a.flip and a.flip not in ids:
        sys.exit(f'unknown case: {a.flip}')
    failed = 0
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(run, cases))
    for (cid, want, app, _), (got, detail) in zip(cases, results):
        if cid == a.flip:
            want = {'accept': 'reject', 'reject': 'accept'}[want]
            print(f'SELF-TEST {cid}: expectation turned around, now {want}')
        ok = got == want
        failed += not ok
        print('PASS' if ok else 'FAIL', cid, f'want={want} got={got} input={sha(app)}', detail)
    if failed:
        sys.exit(f'{failed} of {len(cases)} checks failed')
    print(f'PASS generated block sync: {len(cases)} checks')


main()
