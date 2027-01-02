#!/bin/sh
set -eux
# PawDays fixed private preview (PR #32): guest-only build from develop 80527033.
# Review branch is merged up to develop 80527033 in PR #286, so no app-source
# patches are applied (the previous sha256 pins targeted the 2026-12-11 build
# and were retired). Guest isolation = empty config.js + noindex + _headers.
test "${CONTEXT:-}" = deploy-preview
test "${HEAD:-}" = review/pawdays-unified
rm -rf dist
mkdir -p dist/icons
for f in app.js backup.js index.html manifest.webmanifest style.css sw.js; do cp "$f" "dist/$f"; done
for f in apple-touch-icon.png icon-192.png icon-512.png; do cp "icons/$f" "dist/icons/$f"; done
for f in config.js _headers preview-build.json robots.txt; do cp ".pawdays-fixed-preview/$f" "dist/$f"; done
python3 -c "import pathlib,re; p=pathlib.Path('dist/index.html'); s=p.read_text(); s=re.sub(r'<title>[^<]*</title>', '<title>PawDays 固定預覽（訪客）</title>', s, count=1); s=s if 'noindex' in s else s.replace('<head>', '<head>\n<meta name=\"robots\" content=\"noindex,nofollow,noarchive\">', 1); p.write_text(s)"
grep -q "window.PAWDAYS_CONFIG={};" dist/config.js
grep -q "noindex" dist/index.html
grep -q "80527033" dist/preview-build.json
if grep -Eqi "supabase|googleapis|accounts\.google" dist/config.js; then echo "guest config must stay empty" >&2; exit 1; fi
echo "guest-only preview built from develop 80527033"
