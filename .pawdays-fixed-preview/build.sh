#!/bin/sh
set -eu
# PawDays fixed private preview (PR #32): guest-only build of develop f43ac95.
# Review branch merged up to develop f43ac95 in PR #283; old layered review
# patches and sha256 pins targeted the 2026-12-11 baseline and are not applied.
# Guest isolation: empty guest config, noindex/CSP, _headers and robots.txt.
test "${CONTEXT:-}" = deploy-preview
test "${HEAD:-}" = review/pawdays-unified
rm -rf dist
mkdir -p dist/icons
for f in app.js backup.js index.html manifest.webmanifest style.css sw.js; do cp "$f" dist/; done
for f in apple-touch-icon.png icon-192.png icon-512.png; do cp "icons/$f" dist/icons/; done
for f in config.js _headers preview-build.json robots.txt; do cp ".pawdays-fixed-preview/$f" dist/; done
python3 -c "import pathlib,re; p=pathlib.Path('dist/index.html'); s=p.read_text(); s=re.sub(r'<title>.*?</title>','<title>PawDays｜整合訪客預覽</title>',s,count=1); meta='<meta name=\"robots\" content=\"noindex,nofollow,noarchive\">\n<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'\">\n'; s=s.replace('<head>','<head>\n'+meta,1) if 'noindex' not in s else s; p.write_text(s)"
grep -q "window.PAWDAYS_CONFIG = {};" dist/config.js
grep -q "noindex" dist/index.html
grep -q "f43ac95" dist/preview-build.json
if grep -Eq "supabase[.]co|accounts[.]google[.]com" dist/config.js; then echo "guest config must stay empty" >&2; exit 1; fi
echo "PawDays fixed preview built from develop f43ac95 (guest-only)"
