#!/usr/bin/env node
// Stop hook: when program files changed, runs the quick checks before Claude may finish.
// A failure goes back to Claude. A checker that is missing, crashes or times out is reported as broken, never
// as a pass. To avoid a loop, Claude is let go when nothing changed since the last refusal, or after MAX_BLOCKS
// refusals in a row; the user then sees a warning that the checks did NOT pass. The full test suites are not run here.
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const crypto = require('crypto');
const { spawnSync } = require('child_process');

const MAX_BLOCKS = 3;
const TIMEOUT_MS = 15000;      // for one check
const BUDGET_MS = 60000;       // for all checks together; the hook timeout in settings.json is longer
const CORE_JS = ['app.js', 'config.js', 'backup.js', 'sw.js', 'offline-queue.js'];
const REPO_CHECKS = ['check_secrets_and_deps.cjs', 'check_release_scope.cjs', 'check_release_consistency.cjs'];
const PROGRAM = /\.(?:[cm]?js|css|html|json|webmanifest|py|sh|sql|toml|ya?ml)$/i;

function git(root, ...args) {
  const r = spawnSync('git', ['-C', root, ...args], { encoding: 'utf8', timeout: 10000, maxBuffer: 1 << 26 });
  if (r.status !== 0) throw new Error(`git ${args[0]} 失敗：${(r.stderr || r.error?.message || '').trim()}`);
  return r.stdout;
}

// Uncommitted files, plus files in commits that no remote branch has yet.
function changedFiles(root) {
  const files = new Set();
  const status = git(root, 'status', '--porcelain', '-z', '-uall').split('\0');
  for (let i = 0; i < status.length; i++) {
    if (!status[i]) continue;
    files.add(status[i].slice(3));
    if (/^[RC]|^.[RC]/.test(status[i])) i++; // the next entry is the old name
  }
  if (git(root, 'for-each-ref', '--count=1', 'refs/remotes').trim()) {
    for (const f of git(root, 'log', '--format=', '--name-only', '-z', 'HEAD', '--not', '--remotes').split(/[\0\n]/)) if (f) files.add(f);
  }
  return [...files].filter(f => PROGRAM.test(f)).sort();
}

function fingerprint(root, files) {
  const h = crypto.createHash('sha256');
  for (const f of files) {
    h.update(f + '\0');
    try { h.update(fs.readFileSync(path.join(root, f))); } catch { h.update('gone'); }
  }
  return h.digest('hex');
}

function runChecks(root, files) {
  const failed = [], broken = [], deadline = Date.now() + BUDGET_MS;
  const run = (label, args) => {
    const left = Math.min(TIMEOUT_MS, deadline - Date.now());
    if (left <= 0) return broken.push(`${label}：總時間超過 ${BUDGET_MS / 1000} 秒，沒有執行`);
    const r = spawnSync(process.execPath, args, { cwd: root, encoding: 'utf8', timeout: left, maxBuffer: 1 << 26 });
    if (r.error || r.signal) return broken.push(`${label}：${r.error?.code === 'ETIMEDOUT' ? '逾時' : r.error?.message || r.signal}`);
    if (r.status === 0) return;
    const out = `${r.stderr}\n${r.stdout}`.trim();
    // An uncaught crash inside the checker is a broken tool, not a finding. A SyntaxError from node --check is a finding.
    const crashed = args[0] !== '--check' && /Cannot find module|\b(?:SyntaxError|ReferenceError|TypeError)\b|ENOENT/.test(out);
    (crashed ? broken : failed).push(`${label}：\n${out.slice(0, 1200) || `結束碼 ${r.status}`}`);
  };
  for (const f of new Set([...CORE_JS, ...files.filter(f => /\.[cm]?js$/.test(f))])) {
    if (fs.existsSync(path.join(root, f))) run(`語法檢查 ${f}`, ['--check', f]);
    else if (CORE_JS.includes(f)) failed.push(`語法檢查 ${f}：檔案不見了`);
  }
  const scripts = path.join(root, 'scripts');
  const syncs = fs.existsSync(scripts) ? fs.readdirSync(scripts).filter(f => /^sync_.*\.cjs$/.test(f)).sort() : [];
  for (const f of REPO_CHECKS) {
    if (fs.existsSync(path.join(scripts, f))) run(f, [`scripts/${f}`]);
    else broken.push(`${f}：找不到檢查工具`);
  }
  for (const f of syncs) {
    // Without --check support the script would rewrite files, so never run such a script here.
    if (fs.readFileSync(path.join(scripts, f), 'utf8').includes('--check')) run(`${f} --check`, [`scripts/${f}`, '--check']);
    else broken.push(`${f}：不支援 --check，沒有執行`);
  }
  return { failed, broken };
}

function main() {
  const input = JSON.parse(fs.readFileSync(0, 'utf8'));
  const project = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd();
  const common = dir => { try { return fs.realpathSync(path.resolve(dir, git(dir, 'rev-parse', '--git-common-dir').trim())); } catch { return null; } };
  // A worktree of this repository is checked in place; anywhere else, check the project itself.
  const here = input.cwd && common(input.cwd) && common(input.cwd) === common(project) ? input.cwd : project;
  const root = git(here, 'rev-parse', '--show-toplevel').trim();

  const stateFile = path.join(os.tmpdir(), `pawdays-stop-check-${crypto.createHash('sha256').update(`${input.session_id}\0${root}`).digest('hex').slice(0, 24)}.json`);
  let state = {};
  try { state = JSON.parse(fs.readFileSync(stateFile, 'utf8')); } catch { /* first run */ }
  if (!input.stop_hook_active) { state.blocks = 0; state.refused = ''; }
  const save = () => fs.writeFileSync(stateFile, JSON.stringify(state), { mode: 0o600 });

  const files = changedFiles(root);
  if (!files.length) return;
  const print = fingerprint(root, files);
  if (state.passed === print) return;

  const { failed, broken } = runChecks(root, files);
  if (!failed.length && !broken.length) {
    Object.assign(state, { passed: print, blocks: 0, refused: '' });
    save();
    return;
  }
  const text = [
    failed.length ? `【沒通過】\n${failed.join('\n')}` : '',
    broken.length ? `【檢查工具壞掉，結果未知，不算通過】\n${broken.join('\n')}` : '',
  ].filter(Boolean).join('\n\n').slice(0, 6000);
  if (state.refused === print || (state.blocks || 0) >= MAX_BLOCKS) {
    const why = state.refused === print ? '退回後檔案沒有再變動' : `已連續退回 ${MAX_BLOCKS} 次`;
    process.stdout.write(JSON.stringify({ systemMessage: `⚠️ 收工檢查沒有通過，${why}，先放行以免卡住。這不代表檢查通過。\n${text}` }));
    return;
  }
  state.blocks = (state.blocks || 0) + 1;
  state.refused = print;
  save();
  // JSON instead of exit 2: Claude Code ignores exit 2 on Stop when stderr holds "No such file" (hooks reference).
  process.stdout.write(JSON.stringify({ decision: 'block', reason: `收工檢查沒有通過，請先修正再結束。\n${text}\n\n不可停用或跳過檢查。若是檢查工具壞掉、不是你的改動造成，或你修不了，請在回覆中明白告訴 Verso 哪一項沒有通過。` }));
}

try { main(); } catch (e) {
  process.stdout.write(JSON.stringify({ systemMessage: `⚠️ 收工檢查沒有執行成功，結果未知，不算通過：${e.message}` }));
}
