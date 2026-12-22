#!/usr/bin/env node
// PreToolUse hook (Bash): blocks a git push that would reach main or develop, any force push, and any push whose
// target cannot be read from the command itself. It adds to the deny rules in settings.json, which match only by text.
// Exit 0 = no opinion, exit 2 = blocked (the reason goes to Claude).
// It guards against mistakes, not intent: a push hidden in a script file, a git alias or an API call is not seen.
'use strict';
const path = require('path');
const { execFileSync } = require('child_process');

const PROTECTED = new Set(['main', 'develop']);
const SHELLS = new Set(['bash', 'sh', 'zsh', 'dash', 'ksh', 'eval']);
const PRINTERS = new Set(['echo', 'printf', 'grep', 'rg', 'cat', 'sed', 'awk']);
const GLOBAL_WITH_VALUE = new Set(['-C', '-c', '--git-dir', '--work-tree', '--namespace', '--exec-path', '--config-env', '--super-prefix', '--attr-source']);
const PUSH_WITH_VALUE = new Set(['-o', '--push-option', '--receive-pack', '--exec', '--repo']);

// Splits a command line into segments of words. `text` is the word without quotes; `dynamic` marks words that the
// shell would still change (variables, substitutions, globs, braces). Substitutions come back as nested commands.
function parse(src) {
  const segments = [], nested = [], heredocs = [];
  let words = [], cur = null, dropNext = false, i = 0;
  const word = () => (cur ||= { text: '', dynamic: false });
  const endWord = () => {
    if (cur) { if (dropNext) dropNext = false; else words.push(cur); }
    cur = null;
  };
  const endSegment = () => {
    endWord(); dropNext = false;
    if (words.length) segments.push(words);
    words = [];
  };
  const substitution = () => { // at "$(": returns the inside and moves past the closing bracket
    let depth = 1, j = i + 2, quote = '';
    for (; j < src.length && depth; j++) {
      const c = src[j];
      if (c === '\\' && quote !== "'") { j++; continue; }
      if (quote) { if (c === quote) quote = ''; continue; }
      if (c === '"' || c === "'") quote = c;
      else if (c === '(') depth++;
      else if (c === ')') depth--;
    }
    nested.push(src.slice(i + 2, depth ? j : j - 1));
    i = j;
  };
  const backtick = () => {
    let j = i + 1;
    while (j < src.length && src[j] !== '`') j += src[j] === '\\' ? 2 : 1;
    nested.push(src.slice(i + 1, j));
    i = j + 1;
  };
  while (i < src.length) {
    const c = src[i], next = src[i + 1];
    if (c === '\\') {
      if (next === '\n') { i += 2; continue; }
      word().text += next ?? ''; i += 2;
    } else if (c === "'" || (c === '$' && next === "'")) {
      const ansi = c === '$';
      if (ansi) i++;
      const end = src.indexOf("'", i + 1), stop = end < 0 ? src.length : end, body = src.slice(i + 1, stop);
      word().text += body;
      if (ansi && body.includes('\\')) cur.dynamic = true;
      i = stop + 1;
    } else if (c === '"') {
      word(); i++;
      while (i < src.length && src[i] !== '"') {
        if (src[i] === '\\') { if (src[i + 1] !== '\n') cur.text += src[i + 1] ?? ''; i += 2; }
        else if (src[i] === '$' && src[i + 1] === '(') { cur.dynamic = true; substitution(); }
        else if (src[i] === '`') { cur.dynamic = true; backtick(); }
        else { if (src[i] === '$') cur.dynamic = true; cur.text += src[i++]; }
      }
      i++;
    } else if (c === '$' && next === '(') { word().dynamic = true; substitution(); }
    else if (c === '`') { word().dynamic = true; backtick(); }
    else if (c === '#' && !cur) { while (i < src.length && src[i] !== '\n') i++; }
    else if (c === '\n') {
      endSegment(); i++;
      for (const doc of heredocs.splice(0)) {
        const from = i;
        let to = src.length;
        while (i < src.length) {
          const nl = src.indexOf('\n', i), lineEnd = nl < 0 ? src.length : nl;
          const line = src.slice(i, lineEnd);
          if ((doc.tabs ? line.replace(/^\t+/, '') : line) === doc.end) { to = i; i = lineEnd + 1; break; }
          i = lineEnd + 1;
        }
        if (doc.owner.some(w => SHELLS.has(path.basename(w.text)))) nested.push(src.slice(from, to));
      }
    } else if (c === '<' || c === '>' || (c === '&' && next === '>')) {
      if (cur && /^\d+$/.test(cur.text)) cur = null; else endWord();
      if (src.startsWith('<<', i) && src[i + 2] !== '<') {
        i += 2;
        const tabs = src[i] === '-';
        const m = /^-?[ \t]*(?:'([^']*)'|"([^"]*)"|\\?([^\s;&|<>()]+))/.exec(src.slice(i));
        if (m) { heredocs.push({ end: m[1] ?? m[2] ?? m[3], tabs, owner: words }); i += m[0].length; }
      } else {
        while ('<>&|'.includes(src[i] || ' ')) i++;
        if (src[i] === '-') i++; else dropNext = true;
      }
    } else if (';&|()'.includes(c)) { endSegment(); i++; }
    else if (/\s/.test(c)) { endWord(); i++; }
    else {
      if ('$*?[{'.includes(c) || (c === '~' && !cur)) word().dynamic = true;
      word().text += c;
      i++;
    }
  }
  endSegment();
  return { segments, nested };
}

function currentPushTarget(dir) {
  const git = (...a) => execFileSync('git', ['-C', dir, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], timeout: 5000 }).trim();
  const names = [git('symbolic-ref', '--short', 'HEAD')];
  try { names.push(git('rev-parse', '--symbolic-full-name', '@{push}').replace(/^refs\/remotes\/[^/]+\//, '')); } catch { /* no upstream yet */ }
  try { if (git('config', '--get', 'push.default') === 'matching') names.push('develop'); } catch { /* not set */ }
  return names;
}

const branchOf = ref => ref.replace(/^refs\/heads\/|^heads\//, '');

// Returns the reason this push is refused, or ''.
function judgePush(globals, args, ctx) {
  if (ctx.viaXargs) return 'xargs 會補上看不到的推送目標';
  let dir = ctx.dir;
  for (let i = 0; i < globals.length; i++) {
    const g = globals[i];
    if (g.text === '-C') { const d = globals[++i]; dir = !d || d.dynamic || dir === null ? null : path.resolve(dir, d.text); }
    else if (/^--(git-dir|work-tree)/.test(g.text)) dir = null;
    else if (g.text === '-c' && /^(remote\.|push\.|alias\.)/i.test(globals[i + 1]?.text || '')) return '用 -c 臨時改了推送設定，看不出會推到哪裡';
  }
  const positional = [];
  let onlyPositional = false, repoOption = false;
  for (let i = 0; i < args.length; i++) {
    const a = args[i], t = a.text;
    if (a.dynamic) return `「${t || '$(…)'}」要執行時才知道內容。請把遠端和分支名稱直接寫出來`;
    if (onlyPositional || !t.startsWith('-')) { positional.push(t); continue; }
    if (t === '--') { onlyPositional = true; continue; }
    // git accepts any unambiguous shortening of a long option, so compare by prefix.
    const long = t.split('=')[0];
    if (long.startsWith('--f') && '--force-with-lease'.startsWith(long) || long.startsWith('--force') || /^-[a-zA-Z0-9]*f/.test(t) && !/^-o/.test(t)) return '不可強制推送（force）';
    if (long.length > 3 && '--mirror'.startsWith(long)) return '--mirror 會覆寫遠端所有分支';
    if (long.length > 3 && ('--all'.startsWith(long) || '--branches'.startsWith(long))) return `${t} 會連 main 和 develop 一起推`;
    if (long.length > 4 && '--prune'.startsWith(long)) return '--prune 會刪除遠端分支';
    if (long === '--repo') repoOption = true;
    if (PUSH_WITH_VALUE.has(t)) i++;
  }
  const refs = repoOption ? positional : positional.slice(1);
  let implicit = refs.length === 0;
  for (const ref of refs) {
    if (ref.startsWith('+')) return `「${ref}」開頭的 + 等於強制推送`;
    if (ref.includes('*')) return `「${ref}」會一次推送多個分支`;
    if (ref === ':') return '「:」會推送所有同名分支';
    const colon = ref.lastIndexOf(':');
    const target = branchOf(colon < 0 ? ref : ref.slice(colon + 1));
    if (PROTECTED.has(target)) return `目標是 ${target}`;
    if (target === 'HEAD' || target === '@') implicit = true;
  }
  if (implicit) {
    if (ctx.switchesToProtected) return '同一行指令先切到 main 或 develop 再推送';
    if (dir === null) return '看不出是哪個目錄的目前分支。請把分支名稱直接寫出來';
    let names;
    try { names = currentPushTarget(dir); } catch { return '讀不到目前分支。請把分支名稱直接寫出來'; }
    const hit = names.map(branchOf).find(n => PROTECTED.has(n));
    if (hit) return `目前分支會推到 ${hit}`;
  }
  return '';
}

function judge(command, cwd, depth = 0) {
  if (depth > 5) return '指令包太多層，看不出會推到哪裡';
  const { segments, nested } = parse(command);
  const ctx = { dir: cwd, switchesToProtected: false, viaXargs: false };
  for (const words of segments) {
    const first = path.basename(words[0].text);
    if (first === 'cd' || first === 'pushd') {
      const d = words.find((w, k) => k && !w.text.startsWith('-'));
      ctx.dir = !d || d.dynamic || ctx.dir === null ? null : path.resolve(ctx.dir, d.text);
      continue;
    }
    // bash -c "…", eval "…": read the quoted text as a command too.
    if (words.some(w => SHELLS.has(path.basename(w.text)))) {
      const inner = words.some(w => w.text === 'eval') ? [words.slice(1).map(w => w.text).join(' ')] : words.filter(w => /\s/.test(w.text)).map(w => w.text);
      for (const text of inner) { const why = judge(text, ctx.dir, depth + 1); if (why) return why; }
    }
    if (PRINTERS.has(first)) continue;
    const at = words.findIndex(w => /^git(\.exe)?$/.test(path.basename(w.text)));
    if (at < 0) continue;
    let k = at + 1;
    while (k < words.length && words[k].text.startsWith('-')) k += GLOBAL_WITH_VALUE.has(words[k].text) ? 2 : 1;
    const sub = words[k]?.text, rest = words.slice(k + 1);
    if ((sub === 'checkout' || sub === 'switch') && rest.some(w => PROTECTED.has(w.text))) ctx.switchesToProtected = true;
    if (sub !== 'push' && sub !== 'send-pack') continue;
    const why = judgePush(words.slice(at + 1, k), rest, { ...ctx, viaXargs: words.slice(0, at).some(w => path.basename(w.text) === 'xargs') });
    if (why) return why;
  }
  for (const text of nested) { const why = judge(text, ctx.dir, depth + 1); if (why) return why; }
  return '';
}

if (require.main === module) {
  let why;
  try {
    const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));
    why = judge(String(input.tool_input?.command ?? ''), input.cwd || process.cwd());
  } catch (e) {
    why = `推送檢查本身出錯（${e.message}），先擋下`;
  }
  if (why) {
    console.error(`已擋下這次 git push：${why}。\nmain 和 develop 只能經 PR 合併。請推到自己的 claude/ 分支，例如：git push -u origin claude/分支名稱\n不要改用其他寫法繞過；真的需要時請問 Verso。`);
    process.exit(2);
  }
}
module.exports = { judge, parse };
