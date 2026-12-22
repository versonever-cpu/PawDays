#!/usr/bin/env bash
# PawDays: reinstall Claude Code plugins and skills after a cloud environment rebuild.
# Pinned versions only. Free, official sources. No curl|bash. Safe to run more than once.
# Usage: bash .claude/setup.sh [--with-chrome-devtools]
set -euo pipefail

PLUGINS_REPO=https://github.com/anthropics/claude-plugins-official
PLUGINS_SHA=03ee161f621d745fa84a4b88e935cebdbf446fd3
HYPERFRAMES_REPO=https://github.com/heygen-com/hyperframes
HYPERFRAMES_TAG=v0.10.46
CHROME_DEVTOOLS_MCP=chrome-devtools-mcp@1.16.0

VENDOR="${HOME}/.claude/vendor"
mkdir -p "${VENDOR}" "${HOME}/.claude/skills"

if ! command -v claude >/dev/null 2>&1; then
  echo "setup.sh: claude CLI not found; skipping." >&2
  exit 0
fi

# 1) Official plugin marketplace at a pinned commit, then hookify and claude-md-management.
MP="${VENDOR}/claude-plugins-official"
if [ ! -d "${MP}/.git" ]; then
  git clone --quiet --filter=blob:none --no-checkout "${PLUGINS_REPO}" "${MP}"
fi
git -C "${MP}" fetch --quiet origin "${PLUGINS_SHA}"
git -C "${MP}" checkout --quiet --force --detach "${PLUGINS_SHA}"
[ "$(git -C "${MP}" rev-parse HEAD)" = "${PLUGINS_SHA}" ] || { echo "setup.sh: plugin marketplace is not at ${PLUGINS_SHA}" >&2; exit 1; }
claude plugin marketplace add "${MP}" >/dev/null 2>&1 || true
claude plugin install hookify@claude-plugins-official >/dev/null
claude plugin install claude-md-management@claude-plugins-official >/dev/null

# 2) HyperFrames agent skills from the pinned release tag.
HF="${VENDOR}/hyperframes"
if [ ! -d "${HF}/.git" ]; then
  git clone --quiet --depth 1 --branch "${HYPERFRAMES_TAG}" "${HYPERFRAMES_REPO}" "${HF}"
fi
# An existing checkout may be on another version or edited: always reset it to the pinned tag.
git -C "${HF}" fetch --quiet --depth 1 origin "refs/tags/${HYPERFRAMES_TAG}:refs/tags/${HYPERFRAMES_TAG}"
git -C "${HF}" checkout --quiet --force --detach "refs/tags/${HYPERFRAMES_TAG}"
missing=""
for s in hyperframes hyperframes-cli hyperframes-registry media-use reverse-any-video style-sampling; do
  if [ -f "${HF}/skills/${s}/SKILL.md" ]; then
    rm -rf "${HOME}/.claude/skills/${s}"
    cp -R "${HF}/skills/${s}" "${HOME}/.claude/skills/"
  else
    missing="${missing} ${s}"
  fi
done
if [ -n "${missing}" ]; then
  echo "setup.sh: HyperFrames ${HYPERFRAMES_TAG} is missing skills:${missing}" >&2
  exit 1
fi

# 3) chrome-devtools-mcp is off by default (its tool list costs about 9k tokens).
#    Turn it on only for performance checks.
if [ "${1:-}" = "--with-chrome-devtools" ]; then
  CHROME_BIN=$(ls /opt/pw-browsers/chromium-*/chrome-linux64/chrome 2>/dev/null | head -1 || true)
  claude mcp remove -s user chrome-devtools >/dev/null 2>&1 || true
  claude mcp add -s user chrome-devtools -- npx -y "${CHROME_DEVTOOLS_MCP}" \
    --headless --isolated --no-usage-statistics --no-performance-crux \
    ${CHROME_BIN:+--executablePath "${CHROME_BIN}"} --chromeArg=--no-sandbox >/dev/null
  echo "setup.sh: chrome-devtools MCP enabled. Remove with: claude mcp remove -s user chrome-devtools"
fi

echo "setup.sh: done (hookify, claude-md-management, HyperFrames skills ${HYPERFRAMES_TAG})."
