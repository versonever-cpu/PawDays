"""The eleven round fixtures (18, 19, 21-29) must reject a wrong or mismatched end marker in app.js.
Runs the block checks of each fixture itself on changed copies of app.js, and the same cases through
scripts/generated_blocks.cjs, which the sync scripts use: both must give the same answer. No browser."""
import ast
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests' / 'fixtures'))
REAL = (ROOT / 'app.js').read_text(encoding='utf-8')
VET_BEGIN = '/* BEGIN GENERATED VET FULL REPORT — edit features/vet-full-report.js */'
VET_END = '/* END GENERATED VET FULL REPORT */'
SIT_BEGIN = '/* BEGIN GENERATED PD-103 TEMPORARY SITTER — edit features/temporary-sitter.js */'
SIT_END = '/* END GENERATED PD-103 TEMPORARY SITTER */'
R30_BEGIN = '/* BEGIN GENERATED CLAUDE ROUND 30 — edit features/claude-round30.js */'
R30_END = '/* END GENERATED CLAUDE ROUND 30 */'


def block_checks(number):
    """The fixture's own statements that check the tail, taken from the file and compiled as they are."""
    path = ROOT / 'tests' / 'fixtures' / f'claude_round{number}_cases.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    names = {}
    for s in tree.body:
        if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name) and s.targets[0].id in ('_start', '_end'):
            names[s.targets[0].id] = ast.literal_eval(s.value)
    keep = [s for s in tree.body
            if (isinstance(s, ast.ImportFrom) and s.module == 'generated_block_contract')
            or (isinstance(s, ast.Expr) and ast.unparse(s) == 'check_tail(_app, _end)')
            or (isinstance(s, ast.Assert) and '_app.index(_start)' in ast.unparse(s) and '_src' not in ast.unparse(s))]
    assert len(keep) == 3 and len(names) == 2, f'round {number}: block checks not found'
    return compile(ast.Module(body=keep, type_ignores=[]), str(path), 'exec'), names


def verdict(code, names, app):
    try:
        exec(code, dict(names, _app=app))
    except AssertionError:
        return 'reject'
    return 'accept'


def swap(old, new):
    assert REAL.count(old) == 1, old
    return REAL.replace(old, new)


r30 = REAL[REAL.index(R30_BEGIN):REAL.index(R30_END) + len(R30_END)]
vet = REAL[REAL.index(VET_BEGIN):REAL.index(VET_END) + len(VET_END)]
sit = REAL[REAL.index(SIT_BEGIN):REAL.index(SIT_END) + len(SIT_END)]
CASES = {
    'correct names': (REAL, 'accept'),
    'no vet block': (REAL.replace(vet, ''), 'accept'),
    'no sitter block': (REAL.replace(sit, ''), 'accept'),
    'neither block, a round is last': (REAL.replace(vet, '').replace(sit, ''), 'accept'),
    'wrong end name INVALID': (swap(VET_END, '/* END GENERATED INVALID */'), 'reject'),
    'wrong begin name': (swap(VET_BEGIN, VET_BEGIN.replace('VET FULL REPORT', 'INVALID')), 'reject'),
    'end names of round 30 and vet swapped': (
        swap(VET_END, '/* TMP */').replace(R30_END, VET_END).replace('/* TMP */', R30_END), 'reject'),
    'round 30 closed as round 31': (swap(R30_END, '/* END GENERATED CLAUDE ROUND 31 */'), 'reject'),
    'end marker missing': (swap(VET_END, ''), 'reject'),
    'begin marker missing': (swap(VET_BEGIN, ''), 'reject'),
    'code after the last block': (REAL + 'junk', 'reject'),
    'code between two blocks': (swap(VET_BEGIN, 'junk\n' + VET_BEGIN), 'reject'),
    'block used twice': (REAL + vet + '\n', 'reject'),
    'round 30 after the vet block': (REAL.replace(r30, '') + r30 + '\n', 'reject'),
    'source file does not exist': (swap(VET_BEGIN, VET_BEGIN.replace('vet-full-report.js', 'no-such-file.js')), 'reject'),
    'vet begin and end renamed together': (swap(VET_BEGIN, VET_BEGIN.replace('VET FULL REPORT', 'SOMETHING ELSE')).replace(VET_END, '/* END GENERATED SOMETHING ELSE */'), 'reject'),
    'sitter begin and end renamed together': (swap(SIT_BEGIN, SIT_BEGIN.replace('PD-103 TEMPORARY SITTER', 'SOMETHING ELSE')).replace(SIT_END, '/* END GENERATED SOMETHING ELSE */'), 'reject'),
    'vet block names the sitter file': (swap(VET_BEGIN, VET_BEGIN.replace('vet-full-report.js', 'temporary-sitter.js')), 'reject'),
    'sitter block names the vet file': (swap(SIT_BEGIN, SIT_BEGIN.replace('temporary-sitter.js', 'vet-full-report.js')), 'reject'),
    'round 30 names the file of round 31': (swap(R30_BEGIN, R30_BEGIN.replace('claude-round30.js', 'claude-round31.js')), 'reject'),
    'sitter block before the vet block': (REAL.replace(sit, '').replace(vet, sit + '\n' + vet), 'reject'),
}
RUN = "const {tailErrors}=require(process.argv[1]),fs=require('fs');console.log(JSON.stringify(process.argv.slice(3).map(f=>tailErrors(fs.readFileSync(f,'utf8'),process.argv[2]).length?'reject':'accept')))"


def script_verdicts(own_end, apps):
    with tempfile.TemporaryDirectory() as td:
        files = []
        for i, app in enumerate(apps):
            files.append(Path(td) / f'{i}.js')
            files[-1].write_text(app, encoding='utf-8')
        return json.loads(subprocess.check_output(['node', '-e', RUN, str(ROOT / 'scripts' / 'generated_blocks.cjs'), own_end, *map(str, files)], text=True))


failed = checked = 0
for number in [18, 19, *range(21, 30)]:
    code, names = block_checks(number)
    cases = dict(CASES)
    cases['own end marker missing'] = (REAL.replace(names['_end'], ''), 'reject')
    script = script_verdicts(names['_end'], [app for app, _ in cases.values()])
    for (name, (app, expected)), by_script in zip(cases.items(), script):
        for who, got in (('fixture', verdict(code, names, app)), ('script', by_script)):
            checked += 1
            failed += got != expected
            print('PASS' if got == expected else 'FAIL', f'round{number}', who, name, got)

# The two sync scripts themselves, run on a copy: they must put a missing block back in its place, and must refuse
# a wrong app.js, with and without --check, without writing to it.
SYNC = {'vet': 'sync_vet_full_report.cjs', 'sitter': 'sync_temporary_sitter.cjs'}
reversed_blocks = REAL.replace(sit, '').replace(vet, sit + '\n' + vet)
NO_VET, NO_SIT = REAL.replace(vet + '\n', ''), REAL.replace(sit + '\n', '')
NEITHER = NO_VET.replace(sit + '\n', '')
RESTORE = {'vet block missing, sitter present': (NO_VET, ['vet']), 'sitter block missing': (NO_SIT, ['sitter']),
           'both missing, vet first': (NEITHER, ['vet', 'sitter']), 'both missing, sitter first': (NEITHER, ['sitter', 'vet']),
           'vet block out of date': (swap(VET_END, '// old\n' + VET_END), ['vet']), 'sitter block out of date': (swap(SIT_END, '// old\n' + SIT_END), ['sitter'])}
REFUSE = {'vet block twice': REAL + vet + '\n', 'sitter block twice': REAL + sit + '\n', 'sitter before vet': reversed_blocks,
          'vet before round 30': REAL.replace(vet + '\n', '').replace(r30, vet + '\n' + r30), 'sitter block missing its end': swap(SIT_END, ''),
          'vet block missing its begin': swap(VET_BEGIN, ''), 'code between two blocks': swap(SIT_BEGIN, 'junk\n' + SIT_BEGIN),
          'code after the last block': REAL + 'junk', 'vet block at the very start': vet + '\n' + NO_VET}


def report(ok, name, got=''):
    global failed, checked
    checked += 1
    failed += not ok
    print('PASS' if ok else 'FAIL', 'sync script', name, got)


with tempfile.TemporaryDirectory() as td:
    for part in ('scripts', 'features'):
        shutil.copytree(ROOT / part, Path(td) / part)
    app_file = Path(td) / 'app.js'

    def sync(which, *flags):
        return subprocess.run(['node', f'scripts/{SYNC[which]}', *flags], cwd=td, capture_output=True, text=True).returncode
    for which in SYNC:
        app_file.write_text(REAL, encoding='utf-8')
        report(sync(which, '--check') == 0 and sync(which) == 0 and app_file.read_text(encoding='utf-8') == REAL, f'{which}: a correct app.js passes and stays the same')
    for name, (app, order) in RESTORE.items():
        app_file.write_text(app, encoding='utf-8')
        report(sync(order[0], '--check') != 0, name + ': --check refuses')
        codes = [sync(which) for which in order]
        report(codes == [0] * len(order) and app_file.read_text(encoding='utf-8') == REAL, name + ': restored in its place', codes)
        codes = [sync(which, *flags) for which in SYNC for flags in (['--check'], [])]
        report(codes == [0] * 4 and app_file.read_text(encoding='utf-8') == REAL, name + ': a second sync changes nothing', codes)
    for name, app in REFUSE.items():
        for which in SYNC:
            for flags in (['--check'], []):
                app_file.write_text(app, encoding='utf-8')
                code = sync(which, *flags)
                report(code != 0 and app_file.read_text(encoding='utf-8') == app, f'{name}: {which} {"--check" if flags else "sync"} refuses, app.js untouched', code)
assert not failed, f'{failed} of {checked} checks failed'
print(f'PASS generated block contract: {checked} checks, 11 fixtures, the shared rules and the sync scripts')
