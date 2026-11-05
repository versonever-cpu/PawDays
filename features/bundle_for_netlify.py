#!/usr/bin/env python3
"""Publish the same ten browser files. Prepend fund and vet-export sources into dist/app.js."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
SOURCES = ('features/fund-ledger.js', 'features/fund-templates.js', 'features/visit-pack-export.js')


def main():
    (DIST / 'icons').mkdir(parents=True, exist_ok=True)
    parts = [ (ROOT / name).read_text(encoding='utf-8') for name in SOURCES ]
    app = (ROOT / 'app.js').read_text(encoding='utf-8')
    (DIST / 'app.js').write_text('\n'.join(parts) + '\n' + app, encoding='utf-8')
    for name in ('index.html', 'backup.js', 'sw.js', 'style.css', 'config.js', 'manifest.webmanifest'):
        (DIST / name).write_text((ROOT / name).read_text(encoding='utf-8'), encoding='utf-8')
    for name in ('icon-192.png', 'icon-512.png', 'apple-touch-icon.png'):
        (DIST / 'icons' / name).write_bytes((ROOT / 'icons' / name).read_bytes())


if __name__ == '__main__':
    main()
