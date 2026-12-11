#!/bin/sh
set -eu
test "${CONTEXT:-}" = deploy-preview
test "${HEAD:-}" = review/pawdays-unified
rm -rf dist
mkdir -p dist/icons
for f in app.js backup.js index.html manifest.webmanifest style.css sw.js; do cp "$f" dist/; done
for f in apple-touch-icon.png icon-192.png icon-512.png; do cp "icons/$f" dist/icons/; done
for f in config.js _headers preview-build.json robots.txt; do cp ".pawdays-fixed-preview/$f" dist/; done
for f in app.js.patch index.html.patch style.css.patch; do
 git apply --check --directory=dist ".pawdays-fixed-preview/$f"
 git apply --directory=dist ".pawdays-fixed-preview/$f"
done
git apply --check --directory=dist ".pawdays-fixed-preview/work-order-ab.patch"
git apply --directory=dist ".pawdays-fixed-preview/work-order-ab.patch"
git apply --check --directory=dist ".pawdays-fixed-preview/review-20261208-1110.patch"
git apply --directory=dist ".pawdays-fixed-preview/review-20261208-1110.patch"
cp .pawdays-fixed-preview/review-20261208-1110.json dist/preview-build.json
git apply --check --directory=dist ".pawdays-fixed-preview/review-20261208-1236.patch"
git apply --directory=dist ".pawdays-fixed-preview/review-20261208-1236.patch"
cp .pawdays-fixed-preview/review-20261208-1236.json dist/preview-build.json
git apply --check --directory=dist ".pawdays-fixed-preview/review-20261209-h34-h36-h18.patch"
git apply --directory=dist ".pawdays-fixed-preview/review-20261209-h34-h36-h18.patch"
cp .pawdays-fixed-preview/review-20261209-h34-h36-h18.json dist/preview-build.json
git apply --check --directory=dist ".pawdays-fixed-preview/review-20261211-h25.patch"
git apply --directory=dist ".pawdays-fixed-preview/review-20261211-h25.patch"
cp .pawdays-fixed-preview/review-20261211-h25.json dist/preview-build.json
(cd dist && sha256sum -c ../.pawdays-fixed-preview/sha256.txt && test "$(find . -type f | wc -l)" -eq "$(wc -l < ../.pawdays-fixed-preview/sha256.txt)")
