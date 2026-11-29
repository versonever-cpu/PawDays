#!/bin/sh
set -eu
test "${CONTEXT:-}" = "deploy-preview"
mkdir -p dist/icons
cp index.html app.js backup.js sw.js style.css manifest.webmanifest dist/
cp icons/icon-192.png icons/icon-512.png icons/apple-touch-icon.png dist/icons/
git apply --check --directory=dist .pawdays-preview/r3-display.patch
git apply --directory=dist .pawdays-preview/r3-display.patch
cp .pawdays-preview/config.js .pawdays-preview/_headers .pawdays-preview/preview-build.json dist/
(cd dist && sha256sum -c ../.pawdays-preview/r3-sha256.txt)
