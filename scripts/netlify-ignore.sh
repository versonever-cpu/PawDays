#!/usr/bin/env bash
# Netlify "ignore" check. Exit 0 = skip this build/deploy, exit 1 = build and deploy.
# Only the nine published browser files (plus netlify.toml, which sets their headers)
# can change the live site; docs, tests, scripts and .claude/ changes never need a deploy.
SITE_PATHS="index.html app.js backup.js style.css config.js manifest.webmanifest icons netlify.toml"

# A manual "Deploy site" / retry rebuilds the same commit: always allow it.
if [ -z "$CACHED_COMMIT_REF" ] || [ "$CACHED_COMMIT_REF" = "$COMMIT_REF" ]; then
  echo "netlify-ignore: no previous build to compare or same commit; building."
  exit 1
fi

# Any git error (e.g. previous commit not in a shallow clone) exits non-zero -> build (safe default).
git diff --quiet "$CACHED_COMMIT_REF" "$COMMIT_REF" -- $SITE_PATHS
status=$?
if [ $status -eq 0 ]; then
  echo "netlify-ignore: no published site files changed since $CACHED_COMMIT_REF; skipping deploy."
  exit 0
fi
echo "netlify-ignore: site files changed (or compare failed, status $status); building."
exit 1
