"""Naming contract for the generated blocks that may follow a Claude round in app.js.

1. A block is
       /* BEGIN GENERATED <NAME> — edit features/<file>.js */
       ...
       /* END GENERATED <NAME> */
   and both markers carry exactly the same <NAME>. Any other end name is an error.
2. A <NAME> belongs to one source file: round N to features/claude-roundN.js, every other block to the file listed in
   scripts/generated_blocks.json. An unknown <NAME>, or a known one with another file, is an error even when the markers
   match. The file exists. Blocks do not nest or overlap, and a <NAME> is used once.
3. After the block of round N only later rounds may follow, in ascending order. Blocks that are not a Claude
   round (such as VET FULL REPORT) come after the last round, because they wrap the final functions, in the order of
   scripts/generated_blocks.json.
4. Only white space may stand between the blocks and after the last one.
scripts/generated_blocks.cjs applies the same rules for the sync scripts.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KNOWN = json.loads((ROOT / 'scripts' / 'generated_blocks.json').read_text(encoding='utf-8'))['blocks']
MARKER = re.compile(r'/\* (BEGIN|END) GENERATED ([^*\n]*?)(?: — edit (features/[\w.-]+\.js))? \*/')
ROUND = re.compile(r'CLAUDE ROUND (\d+)')


def tail_errors(app, own_end):
    """Return what breaks the contract in the part of app.js after own_end. An empty list means it holds."""
    if app.count(own_end) != 1:
        return [f'{own_end} appears {app.count(own_end)} times, expected once']
    own = MARKER.fullmatch(own_end)
    if not own or own.group(1) != 'END':
        return [f'{own_end} is not an end marker']
    last, other, names, opened, errors = int(ROUND.fullmatch(own.group(2)).group(1)), -1, {own.group(2)}, None, []
    known = [name for name, _ in KNOWN]
    tail = app[app.index(own_end) + len(own_end):]
    at = 0
    for m in MARKER.finditer(tail):
        kind, name, source = m.groups()
        if opened is None and tail[at:m.start()].strip():
            errors.append(f'code outside a generated block before {m.group(0)}')
        if kind == 'BEGIN':
            if opened is not None:
                errors.append(f'{name} begins before {opened} ends')
            if name in names:
                errors.append(f'{name} is used twice')
            names.add(name)
            number = ROUND.fullmatch(name)
            if not number and name not in known:
                errors.append(f'{name} is not a known block')
            else:
                expected = f'features/claude-round{number.group(1)}.js' if number else KNOWN[known.index(name)][1]
                if source != expected:
                    errors.append(f'{name} must name {expected}, not {source}')
                elif not (ROOT / source).is_file():
                    errors.append(f'{source} does not exist')
                if number:
                    if other >= 0 or int(number.group(1)) <= last:
                        errors.append(f'{name} is out of order')
                    last = int(number.group(1))
                else:
                    if known.index(name) <= other:
                        errors.append(f'{name} is out of order')
                    other = max(other, known.index(name))
            opened = name
        else:
            if source or opened != name:
                errors.append(f'END {name} does not match BEGIN {opened}')
            opened = None
        at = m.end()
    if opened is not None:
        errors.append(f'{opened} has no end marker')
    elif tail[at:].strip():
        errors.append('code after the last generated block')
    return errors


def check_tail(app, own_end):
    errors = tail_errors(app, own_end)
    assert not errors, 'generated block contract: ' + '; '.join(errors)
