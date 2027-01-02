"""The eleven round fixtures (18, 19, 21-29) must reject a wrong or mismatched end marker in app.js.
Runs the block checks of each fixture itself on changed copies of app.js, and the same cases through
scripts/generated_blocks.cjs, which the sync scripts use: both must give the same answer. No browser."""
import ast
import json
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
assert not failed, f'{failed} of {checked} checks failed'
print(f'PASS generated block contract: {checked} checks, 11 fixtures and the sync script')
