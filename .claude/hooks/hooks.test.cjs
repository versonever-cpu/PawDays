// Run: node --test .claude/hooks/hooks.test.cjs
// Uses temporary repositories with a local bare remote. Nothing is pushed anywhere.
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync, execFileSync } = require('child_process');

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pawdays-hooks-'));
test.after(() => fs.rmSync(tmp, { recursive: true, force: true }));
const sh = (cwd, ...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', ...a], { cwd, stdio: 'pipe', encoding: 'utf8' });
const hook = (file, input, env = {}) => spawnSync(process.execPath, [path.join(__dirname, file)], { input: typeof input === 'string' ? input : JSON.stringify(input), encoding: 'utf8', env: { ...process.env, TMPDIR: tmp, ...env } });

function repo(name, branch) {
  const remote = path.join(tmp, name + '.git'), dir = path.join(tmp, name);
  execFileSync('git', ['init', '-q', '--bare', remote]);
  execFileSync('git', ['init', '-q', '-b', 'develop', dir]);
  fs.mkdirSync(path.join(dir, 'scripts'));
  for (const f of ['app.js', 'config.js', 'backup.js', 'sw.js', 'offline-queue.js']) fs.writeFileSync(path.join(dir, f), 'let a = 1;\n');
  for (const f of ['check_secrets_and_deps', 'check_release_scope', 'check_release_consistency']) fs.writeFileSync(path.join(dir, 'scripts', f + '.cjs'), 'process.exit(0)\n');
  sh(dir, 'add', '-A'); sh(dir, 'commit', '-qm', 'base');
  sh(dir, 'remote', 'add', 'origin', remote); sh(dir, 'push', '-q', '-u', 'origin', 'develop');
  if (branch) sh(dir, 'checkout', '-q', '--no-track', '-b', branch);
  return dir;
}

test('push guard', async t => {
  const mine = repo('mine', 'claude/work'), dev = repo('dev');
  const run = (command, cwd = mine) => hook('guard-push.cjs', { tool_name: 'Bash', tool_input: { command }, cwd });
  const blocked = [
    'git -C . push origin HEAD:main', 'git push origin claude/work --force', 'git push origin +HEAD:claude/work',
    'git push origin main', 'git push origin develop', 'git push origin HEAD:refs/heads/develop', 'git push origin :main',
    'git push origin --delete develop', 'git push -uf origin claude/work', 'git push --force-with-lease origin claude/work',
    'git push --forc origin claude/work', 'git push origin claude/work main', 'git push --mirror origin', 'git push --all', 'git push origin :',
    'git -c push.default=matching push', 'git --git-dir=.git push origin HEAD:main', 'git --git-dir=/x/.git push',
    'B=main; git push origin $B', 'git push origin "$(echo main)"', 'git push origin {main,x}', "git push origin 'refs/heads/*'",
    'echo ok && git push origin main', 'cd /tmp; git push origin "main"', "git pu'sh' origin ma\\in", 'git push \\\n origin main',
    'bash -c "git push origin main"', "eval 'git push origin main'", 'env A=1 git push origin main', '/usr/bin/git push origin main',
    'echo $(git push origin main)', 'echo "`git push origin main`"', 'echo main | xargs git push origin', 'if true; then git push origin main; fi',
    "bash <<'E'\ngit push origin main\nE", 'git push origin main 2>&1 | tail -1', 'git push --dry-run origin HEAD:develop',
    'git push --repo=origin main', 'git checkout develop && git push', 'timeout 9 git push origin main', "git push origin $'main'",
  ];
  for (const c of blocked) await t.test('blocks: ' + JSON.stringify(c), () => { const r = run(c); assert.equal(r.status, 2, r.stderr); assert.match(r.stderr, /已擋下/); });
  const allowed = [
    'git push -u origin claude/work', 'git push origin HEAD', 'git push', 'git push origin HEAD:claude/other', 'git push -q origin claude/work 2>&1 | grep -i error',
    'git push origin claude/main', 'git push origin claude/develop-fix', 'git push --dry-run origin claude/work', 'git push origin --delete claude/old',
    'git push --follow-tags origin claude/work', 'git push origin HEAD~1:claude/work', 'cd . && git push origin claude/work > /tmp/log',
    'git status', 'git log main..develop', 'git fetch origin main', 'git checkout develop', 'git merge origin/main', 'git stash push -m main',
    'git commit -m "git push origin main"', 'echo "git push origin main"', "grep -r 'git push --force' .", "cat > /tmp/x <<'E'\ngit push origin main\nE\ngit status",
    'ls # git push origin main', 'npm run push main',
  ];
  for (const c of allowed) await t.test('allows: ' + JSON.stringify(c), () => { const r = run(c); assert.equal(r.status, 0, r.stderr); });
  await t.test('blocks a bare push while on develop', () => { for (const c of ['git push', 'git push origin HEAD', 'git push origin']) assert.equal(run(c, dev).status, 2, c); });
  await t.test('blocks a bare push from another folder that is on develop', () => assert.equal(run(`git -C ${dev} push`).status, 2));
  await t.test('blocks when the input cannot be read', () => assert.equal(hook('guard-push.cjs', 'not json').status, 2));
});

test('finish check', async t => {
  let n = 0;
  const stop = (dir, o = {}) => { const r = hook('stop-check.cjs', { session_id: 's', cwd: dir, stop_hook_active: false, ...o }, { CLAUDE_PROJECT_DIR: dir }); assert.equal(r.status, 0, r.stderr); return r.stdout ? JSON.parse(r.stdout) : null; };
  const fresh = () => repo('stop' + n++, 'claude/x');
  const write = (dir, f, s) => fs.writeFileSync(path.join(dir, f), s);
  const FAIL = "console.error('scope problem');process.exit(1)\n";

  await t.test('silent with no change, or only a document changed', () => { const d = fresh(); write(d, 'scripts/check_release_scope.cjs', FAIL); sh(d, 'commit', '-qam', 'x'); sh(d, 'push', '-q', 'origin', 'claude/x'); assert.equal(stop(d), null); write(d, 'notes.md', 'x'); assert.equal(stop(d), null); });
  await t.test('passes a good change', () => { const d = fresh(); write(d, 'app.js', 'let b = 2;\n'); assert.equal(stop(d), null); });
  await t.test('sends back a syntax error, then passes once fixed', () => { const d = fresh(); write(d, 'app.js', 'let = ;\n'); const r = stop(d); assert.equal(r.decision, 'block'); assert.match(r.reason, /app\.js/); write(d, 'app.js', 'let c = 3;\n'); assert.equal(stop(d, { stop_hook_active: true }), null); });
  await t.test('sees a new file and a commit that was not pushed', () => { const d = fresh(); write(d, 'new.js', 'let = ;\n'); assert.equal(stop(d).decision, 'block'); sh(d, 'add', '-A'); sh(d, 'commit', '-qm', 'x'); assert.equal(stop(d).decision, 'block'); });
  await t.test('sends back a failing repository check', () => { const d = fresh(); write(d, 'scripts/check_release_scope.cjs', FAIL); const r = stop(d); assert.equal(r.decision, 'block'); assert.match(r.reason, /scope problem/); });
  await t.test('lets go with a warning when nothing changed after the refusal', () => { const d = fresh(); write(d, 'app.js', 'let = ;\n'); assert.equal(stop(d).decision, 'block'); const r = stop(d, { stop_hook_active: true }); assert.equal(r.decision, undefined); assert.match(r.systemMessage, /沒有通過/); });
  await t.test('lets go after three refusals in a row, and starts over next turn', () => { const d = fresh(); for (let i = 0; i < 3; i++) { write(d, 'app.js', `let x${i} = ;\n`); assert.equal(stop(d, { stop_hook_active: i > 0 }).decision, 'block'); } write(d, 'app.js', 'let x9 = ;\n'); assert.match(stop(d, { stop_hook_active: true }).systemMessage, /連續退回 3 次/); assert.equal(stop(d).decision, 'block'); });
  await t.test('a missing or crashing checker is broken, not passed', () => { const d = fresh(); fs.rmSync(path.join(d, 'scripts/check_release_scope.cjs')); assert.match(stop(d).reason, /檢查工具壞掉[\s\S]*找不到/); const e = fresh(); write(e, 'scripts/check_release_scope.cjs', "require('./nope')\n"); assert.match(stop(e).reason, /檢查工具壞掉/); });
  await t.test('never runs a sync script that would write files', () => { const d = fresh(); write(d, 'scripts/sync_x.cjs', "require('fs').writeFileSync('oops','x')\n"); assert.match(stop(d).reason, /sync_x/); assert.ok(!fs.existsSync(path.join(d, 'oops'))); });
  await t.test('outside a repository it warns instead of passing silently', () => { const d = path.join(tmp, 'plain'); fs.mkdirSync(d); assert.match(stop(d).systemMessage, /不算通過/); });
});

test('the commands in settings.json', async t => {
  const settings = JSON.parse(fs.readFileSync(path.join(__dirname, '../settings.json'), 'utf8'));
  const run = (event, project, input, env = {}) => spawnSync('/bin/sh', ['-c', settings.hooks[event][0].hooks[0].command], { input: JSON.stringify(input), encoding: 'utf8', env: { ...process.env, TMPDIR: tmp, CLAUDE_PROJECT_DIR: project, ...env } });
  const bash = command => ({ tool_name: 'Bash', tool_input: { command }, cwd: tmp });
  const project = path.resolve(__dirname, '../..');
  await t.test('run the hook files', () => { assert.equal(run('PreToolUse', project, bash('git push origin main')).status, 2); assert.equal(run('PreToolUse', project, bash('git push origin claude/x')).status, 0); });
  const old = repo('old', 'claude/old');
  await t.test('on a branch without the files: other commands work, pushes do not', () => { assert.equal(run('PreToolUse', old, bash('git checkout claude/x')).status, 0); assert.equal(run('PreToolUse', old, bash('git push origin claude/x')).status, 2); });
  await t.test('on a branch without the files: the finish check says it did not run', () => assert.match(JSON.parse(run('Stop', old, {}).stdout).systemMessage, /沒有檢查，不算通過/));
  await t.test('without node: other commands work, pushes do not', () => {
    const bin = path.join(tmp, 'bin'); fs.mkdirSync(bin); fs.symlinkSync('/bin/cat', path.join(bin, 'cat'));
    assert.equal(run('PreToolUse', project, bash('ls'), { PATH: bin }).status, 0); assert.equal(run('PreToolUse', project, bash('git push origin claude/x'), { PATH: bin }).status, 2);
  });
  await t.test('once develop has the guard, an old branch uses that copy', () => {
    const d = repo('old2'); fs.mkdirSync(path.join(d, '.claude/hooks'), { recursive: true }); fs.copyFileSync(path.join(__dirname, 'guard-push.cjs'), path.join(d, '.claude/hooks/guard-push.cjs'));
    sh(d, 'add', '-A'); sh(d, 'commit', '-qm', 'guard'); sh(d, 'push', '-q', 'origin', 'develop'); sh(d, 'checkout', '-q', '-b', 'claude/before', 'HEAD~1');
    assert.equal(run('PreToolUse', d, bash('git push origin claude/before')).status, 0); assert.equal(run('PreToolUse', d, bash('git push origin main')).status, 2);
  });
});
