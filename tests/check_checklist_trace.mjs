// 只讀 docs/COMPLETE_LAUNCH_CHECKLIST.md 與 .json。
// 引用到的 docs/、tests/ 路徑只檢查檔案是否存在，不讀內容、不改清單勾選。
import {existsSync, readFileSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const FILE_RE = /(?:docs|tests)\/[A-Za-z0-9_./-]+\.(?:md|py|mjs|cjs|js|sql|sh|json)/g;
const LINK_RE = /\[[^\]]*\]\(([^)\s]+)\)/g;
const ID_RE = /PD-\d{2}-\d{2}/g;
const REQUIRED_PHRASES = {
  'PD-01-01': ['release_required=true', '分批開發不代表分批公開上架'],
  'PD-01-02': ['任務 ID', '互相對應'],
  'PD-23-07': ['證據可追溯'],
  'PD-24-02': ['自動診斷', '自動劑量', '廣告追蹤', '技術型輸入'],
  'PD-24-03': ['已觀察', '推論', '未確認', '操作中斷']
};

function normalizeNewlines(text) {
  return String(text).replace(/\r\n/g, '\n');
}

function safeRepoPath(raw) {
  if (!raw) return null;
  let value = String(raw).trim().replace(/[），。、；]+$/u, '');
  if (!value || /^https?:/i.test(value)) return null;
  value = value.split('#')[0].split('?')[0].trim();
  if (value.startsWith('./')) value = value.slice(2);
  if (/^[A-Za-z0-9_.-]+\.md$/.test(value)) value = `docs/${value}`;
  if (!/^(docs|tests)\/[A-Za-z0-9_./-]+\.(?:md|py|mjs|cjs|js|sql|sh|json)$/.test(value)) return null;
  if (value.split('/').some(segment => segment === '' || segment === '.' || segment === '..')) {
    return {unsafe: value};
  }
  return {path: value};
}

function collectPaths(text, bucket, unsafe) {
  for (const match of String(text).match(FILE_RE) || []) {
    const found = safeRepoPath(match);
    if (!found) continue;
    if (found.unsafe) unsafe.push(found.unsafe);
    else bucket.add(found.path);
  }
  for (const match of String(text).matchAll(LINK_RE)) {
    const found = safeRepoPath(match[1]);
    if (!found) continue;
    if (found.unsafe) unsafe.push(found.unsafe);
    else bucket.add(found.path);
  }
}

function taskSections(markdown) {
  const marks = [];
  const re = /^- \[([ xX])\] \*\*(PD-\d{2}-\d{2})｜(.+?)\*\*[^\n]*$/gm;
  let match;
  while ((match = re.exec(markdown))) {
    marks.push({
      checked: match[1].toLowerCase() === 'x',
      id: match[2],
      title: match[3].trim(),
      index: match.index
    });
  }
  return marks.map((mark, index) => {
    const from = mark.index;
    const nextTask = index + 1 < marks.length ? marks[index + 1].index : markdown.length;
    const nextHeading = markdown.slice(from + 1).search(/\n## /);
    const headingAt = nextHeading >= 0 ? from + 1 + nextHeading : markdown.length;
    return {...mark, body: markdown.slice(from, Math.min(nextTask, headingAt))};
  });
}

function field(body, name) {
  const match = body.match(new RegExp(`${name}：([^\\n]+)`));
  return match ? match[1].trim() : '';
}

function analyze({markdown, jsonText, fileExists}) {
  const errors = [];
  const gaps = [];
  const md = normalizeNewlines(markdown);
  let data;
  try {
    data = JSON.parse(jsonText);
  } catch (error) {
    return {errors: [`JSON 無法解析：${error.message}`], gaps, summary: emptySummary()};
  }
  if (!data || typeof data !== 'object' || !Array.isArray(data.sections)) {
    return {errors: ['JSON 缺少 sections 陣列'], gaps, summary: emptySummary()};
  }

  const header = md.match(/版本：([0-9.]+)｜日期：(\d{4}-\d{2}-\d{2})｜(\d+) 個模組｜(\d+) 項任務/);
  if (!header) errors.push('Markdown 開頭找不到版本、日期、模組數與任務數');
  else {
    if (header[1] !== String(data.version)) errors.push(`版本不一致：Markdown ${header[1]}，JSON ${data.version}`);
    if (header[2] !== String(data.date)) errors.push(`日期不一致：Markdown ${header[2]}，JSON ${data.date}`);
    if (Number(header[3]) !== data.sections.length) errors.push(`模組數不一致：Markdown ${header[3]}，JSON ${data.sections.length}`);
    if (Number(header[4]) !== Number(data.task_count)) errors.push(`任務數不一致：Markdown ${header[4]}，JSON ${data.task_count}`);
  }
  if (!String(data.scope_change || '').includes('禁止項')) errors.push('JSON scope_change 缺少「禁止項」');
  if (!md.includes('禁止項不納入實作')) errors.push('Markdown 缺少「禁止項不納入實作」');
  if (!md.includes('不把參考產品所有行為推定為已驗證')) errors.push('Markdown 缺少「不把參考產品所有行為推定為已驗證」');

  const headings = [...md.matchAll(/^## (\d{2})｜(.+)$/gm)].map(item => ({code: item[1], title: item[2].trim()}));
  if (headings.length !== data.sections.length) errors.push(`模組標題數量不一致：Markdown ${headings.length}，JSON ${data.sections.length}`);
  data.sections.forEach((section, index) => {
    const heading = headings[index];
    if (!heading || heading.code !== section.code || heading.title !== section.title) {
      errors.push(`模組標題不一致：Markdown ${heading ? `${heading.code}｜${heading.title}` : '（無）'}，JSON ${section.code}｜${section.title}`);
    }
  });

  const statusValues = new Set(Array.isArray(data.status_values) ? data.status_values : []);
  if (!statusValues.size) errors.push('JSON 缺少 status_values');
  const sections = taskSections(md);
  const mdById = new Map();
  for (const section of sections) {
    if (mdById.has(section.id)) errors.push(`Markdown 任務 ID 重複：${section.id}`);
    mdById.set(section.id, section);
  }
  const tasks = data.sections.flatMap(section => (section.tasks || []).map(task => ({...task, sectionCode: section.code, sectionTitle: section.title})));
  const jsonIds = tasks.map(task => task.id);
  const jsonById = new Map();
  for (const task of tasks) {
    if (jsonById.has(task.id)) errors.push(`JSON 任務 ID 重複：${task.id}`);
    jsonById.set(task.id, task);
  }
  if (jsonIds.length !== Number(data.task_count)) errors.push(`JSON task_count ${data.task_count} 與實際任務 ${jsonIds.length} 不同`);
  const onlyMd = [...mdById.keys()].filter(id => !jsonById.has(id));
  const onlyJson = [...jsonById.keys()].filter(id => !mdById.has(id));
  if (onlyMd.length) errors.push(`只出現在 Markdown 的任務：${onlyMd.join('、')}`);
  if (onlyJson.length) errors.push(`只出現在 JSON 的任務：${onlyJson.join('、')}`);

  const knownIds = new Set(jsonIds);
  const unsafe = [];
  for (const task of tasks) {
    const block = mdById.get(task.id);
    for (const key of ['id', 'module', 'title', 'acceptance_criteria', 'status', 'release_required', 'sequence', 'dependencies', 'owner', 'evidence', 'notes']) {
      if (!Object.hasOwn(task, key)) errors.push(`${task.id}：JSON 缺少欄位 ${key}`);
    }
    if (!/^PD-\d{2}-\d{2}$/.test(task.id || '')) errors.push(`任務 ID 格式不正確：${task.id}`);
    else if (task.id.slice(3, 5) !== task.sectionCode) errors.push(`${task.id}：不在模組 ${task.sectionCode}`);
    if (task.module !== task.sectionTitle) errors.push(`${task.id}：module「${task.module}」與模組標題「${task.sectionTitle}」不同`);
    if (!statusValues.has(task.status)) errors.push(`${task.id}：狀態不在 status_values 內（${task.status}）`);
    if (typeof task.release_required !== 'boolean') errors.push(`${task.id}：release_required 不是布林值`);
    if (!Array.isArray(task.dependencies) || !Array.isArray(task.evidence)) errors.push(`${task.id}：dependencies 或 evidence 不是陣列`);
    for (const dependency of task.dependencies || []) {
      if (!knownIds.has(dependency)) errors.push(`${task.id}：依賴不存在的任務 ${dependency}`);
    }
    for (const phrase of REQUIRED_PHRASES[task.id] || []) {
      if (!String(task.acceptance_criteria || '').includes(phrase)) errors.push(`${task.id}：驗收文字缺少「${phrase}」`);
    }
    if (!block) continue;
    const status = field(block.body, '狀態').replace(/；.*/, '');
    const required = field(block.body, '推出前必要').replace(/；.*/, '');
    const sequence = (block.body.match(/開發順序：(\d+)/) || [])[1];
    const acceptance = (block.body.match(/驗收：([^\n]+)/) || [])[1]?.trim();
    const dependencyLine = (block.body.match(/依賴：([^\n]+)/) || [])[1] || '';
    const dependencyIds = dependencyLine.match(ID_RE) || [];
    if (status !== task.status) errors.push(`${task.id}：狀態不一致（Markdown ${status || '（無）'}，JSON ${task.status}）`);
    if ((required === '是') !== task.release_required) errors.push(`${task.id}：推出前必要不一致（Markdown ${required || '（無）'}，JSON ${task.release_required}）`);
    if (Number(sequence) !== task.sequence) errors.push(`${task.id}：開發順序不一致（Markdown ${sequence || '（無）'}，JSON ${task.sequence}）`);
    if (acceptance !== task.acceptance_criteria) errors.push(`${task.id}：驗收文字不一致`);
    if (block.title !== task.title) errors.push(`${task.id}：標題不一致（Markdown ${block.title}，JSON ${task.title}）`);
    if (dependencyIds.join() !== (task.dependencies || []).join()) errors.push(`${task.id}：依賴清單不一致`);
    const completed = block.checked || task.status === '已驗收完成';
    if (block.checked !== (task.status === '已驗收完成')) errors.push(`${task.id}：勾選與「已驗收完成」不一致`);

    const mdRefs = new Set();
    const jsonRefs = new Set();
    collectPaths(block.body, mdRefs, unsafe);
    for (const item of task.evidence || []) {
      if (typeof item !== 'string') errors.push(`${task.id}：evidence 含非文字項目`);
      else collectPaths(item, jsonRefs, unsafe);
    }
    const union = new Set([...mdRefs, ...jsonRefs]);
    const docs = [...union].filter(item => item.startsWith('docs/'));
    const tests = [...union].filter(item => item.startsWith('tests/'));
    if (completed && (!docs.length || !tests.length)) errors.push(`${task.id}：已勾選或已驗收完成，但缺少文件或測試連結`);
    for (const ref of union) {
      if (fileExists && !fileExists(ref)) errors.push(`${task.id}：引用的檔案不存在：${ref}`);
    }
    const jsonOnly = [...jsonRefs].filter(item => !mdRefs.has(item));
    const mdOnly = [...mdRefs].filter(item => !jsonRefs.has(item));
    if (!docs.length || !tests.length || jsonOnly.length || mdOnly.length) {
      gaps.push({id: task.id, missingDoc: !docs.length, missingTest: !tests.length, jsonOnly, mdOnly});
    }
  }
  for (const ref of [...new Set(unsafe)]) errors.push(`不安全的引用路徑：${ref}`);

  const docOnly = gaps.filter(gap => !gap.missingDoc && gap.missingTest).length;
  const testOnly = gaps.filter(gap => gap.missingDoc && !gap.missingTest).length;
  const neither = gaps.filter(gap => gap.missingDoc && gap.missingTest).length;
  const summary = {
    tasks: tasks.length,
    both: tasks.length - docOnly - testOnly - neither,
    docOnly,
    testOnly,
    neither,
    mismatch: gaps.filter(gap => gap.jsonOnly.length || gap.mdOnly.length).length,
    errors: errors.length
  };
  return {errors, gaps, summary};
}

function emptySummary() {
  return {tasks: 0, both: 0, docOnly: 0, testOnly: 0, neither: 0, mismatch: 0, errors: 1};
}

function formatReport(result, {strict}) {
  const lines = [];
  const summary = result.summary;
  lines.push(`任務 ${summary.tasks}｜同時有文件與測試 ${summary.both}｜只有文件 ${summary.docOnly}｜只有測試 ${summary.testOnly}｜兩者都沒有 ${summary.neither}｜Markdown／JSON 引用不一致 ${summary.mismatch}｜結構錯誤 ${summary.errors}`);
  const names = {
    neither: result.gaps.filter(gap => gap.missingDoc && gap.missingTest).map(gap => gap.id),
    docOnly: result.gaps.filter(gap => !gap.missingDoc && gap.missingTest).map(gap => gap.id),
    testOnly: result.gaps.filter(gap => gap.missingDoc && !gap.missingTest).map(gap => gap.id)
  };
  if (names.neither.length) lines.push(`兩者都沒有：${names.neither.join('、')}`);
  if (names.docOnly.length) lines.push(`只有文件：${names.docOnly.join('、')}`);
  if (names.testOnly.length) lines.push(`只有測試：${names.testOnly.join('、')}`);
  for (const gap of result.gaps.filter(item => item.jsonOnly.length || item.mdOnly.length)) {
    const parts = [];
    if (gap.jsonOnly.length) parts.push(`JSON 多出 ${gap.jsonOnly.join('、')}`);
    if (gap.mdOnly.length) parts.push(`Markdown 多出 ${gap.mdOnly.join('、')}`);
    lines.push(`${gap.id}：${parts.join('；')}`);
  }
  for (const error of result.errors) lines.push(`錯誤：${error}`);
  if (result.errors.length) lines.push('結果：失敗');
  else if (strict && result.gaps.length) lines.push('結果：失敗（--strict 把連結缺漏視為失敗）');
  else if (result.gaps.length) lines.push('結果：結構通過；連結缺漏已列出。預設不失敗，也不代表這些任務已驗收。');
  else lines.push('結果：通過');
  return lines.join('\n');
}

function exitCode(result, strict) {
  if (result.errors.length) return 1;
  if (strict && result.gaps.length) return 1;
  return 0;
}

function runSelfTest() {
  const failures = [];
  const baseTask = {
    id: 'PD-01-01',
    module: '產品範圍與完成定義',
    title: '完整功能推出原則',
    acceptance_criteria: 'release_required=true 項目完成後才推出；分批開發不代表分批公開上架。任務 ID 可互相對應。',
    status: '待開發／待驗收',
    release_required: true,
    sequence: 1,
    dependencies: [],
    owner: '待指派',
    evidence: ['docs/A.md', 'tests/a.py'],
    notes: ''
  };
  const json = {
    version: '1.5',
    date: '2026-10-29',
    task_count: 1,
    scope_change: '禁止項保留排除',
    status_values: ['待開發／待驗收', '已驗收完成'],
    sections: [{code: '01', title: '產品範圍與完成定義', sequence: 1, tasks: [baseTask]}]
  };
  const markdown = `# 測試
版本：1.5｜日期：2026-10-29｜1 個模組｜1 項任務
禁止項不納入實作
不把參考產品所有行為推定為已驗證
## 01｜產品範圍與完成定義
- [ ] **PD-01-01｜完整功能推出原則**
  - 狀態：待開發／待驗收；推出前必要：是；開發順序：1。
  - 驗收：release_required=true 項目完成後才推出；分批開發不代表分批公開上架。任務 ID 可互相對應。
  - 負責人／證據：[說明](A.md)、tests/a.py
`;
  const exists = ref => ref === 'docs/A.md' || ref === 'tests/a.py';
  const ok = analyze({markdown, jsonText: JSON.stringify(json), fileExists: exists});
  if (ok.errors.length || ok.gaps.length) failures.push(`完整範例應通過，卻得到 ${JSON.stringify({errors: ok.errors, gaps: ok.gaps})}`);

  const missing = analyze({
    markdown: markdown.replace('tests/a.py', ''),
    jsonText: JSON.stringify({...json, sections: [{...json.sections[0], tasks: [{...baseTask, evidence: ['docs/A.md']}]}]}),
    fileExists: exists
  });
  if (missing.errors.length || !missing.gaps.some(gap => gap.id === 'PD-01-01' && gap.missingTest)) failures.push('缺少測試連結時應列入缺漏且不當成結構錯誤');

  const dangling = analyze({markdown, jsonText: JSON.stringify(json), fileExists: () => false});
  if (!dangling.errors.some(error => error.includes('引用的檔案不存在'))) failures.push('不存在的引用應為結構錯誤');

  const onlyJson = analyze({markdown: markdown.replace('PD-01-01', 'PD-01-09'), jsonText: JSON.stringify(json), fileExists: exists});
  if (!onlyJson.errors.some(error => error.includes('只出現在 JSON'))) failures.push('只存在於 JSON 的 ID 應為結構錯誤');

  const checked = markdown.replace('- [ ] **PD-01-01', '- [x] **PD-01-01').replace('tests/a.py', '');
  const checkedResult = analyze({
    markdown: checked,
    jsonText: JSON.stringify({...json, sections: [{...json.sections[0], tasks: [{...baseTask, status: '已驗收完成', evidence: ['docs/A.md']}]}]}),
    fileExists: exists
  });
  if (!checkedResult.errors.some(error => error.includes('缺少文件或測試連結'))) failures.push('已勾選但缺少測試連結應為結構錯誤');

  const unsafe = analyze({
    markdown,
    jsonText: JSON.stringify({...json, sections: [{...json.sections[0], tasks: [{...baseTask, evidence: ['docs/../../secret.md', 'docs/A.md', 'tests/a.py']}]}]}),
    fileExists: exists
  });
  if (!unsafe.errors.some(error => error.includes('不安全的引用路徑'))) failures.push('跳出清單目錄的路徑應被拒絕');
  if (unsafe.errors.some(error => error.includes('secret.md') && error.includes('引用的檔案不存在'))) failures.push('不安全路徑不應拿去檢查檔案系統');
  return failures;
}

function main() {
  const args = process.argv.slice(2);
  const known = new Set(['--strict', '--self-test']);
  const unknown = args.filter(arg => !known.has(arg));
  if (unknown.length) {
    console.error(`不認識的參數：${unknown.join('、')}`);
    process.exit(1);
  }
  const failures = runSelfTest();
  if (failures.length) {
    console.error(failures.map(item => `自測失敗：${item}`).join('\n'));
    process.exit(1);
  }
  if (args.includes('--self-test') && !args.includes('--strict')) {
    console.log('自測：通過');
    return;
  }
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const markdown = readFileSync(path.join(root, 'docs/COMPLETE_LAUNCH_CHECKLIST.md'), 'utf8');
  const jsonText = readFileSync(path.join(root, 'docs/COMPLETE_LAUNCH_CHECKLIST.json'), 'utf8');
  const result = analyze({
    markdown,
    jsonText,
    fileExists: ref => existsSync(path.join(root, ref))
  });
  const strict = args.includes('--strict');
  console.log(formatReport(result, {strict}));
  process.exitCode = exitCode(result, strict);
}

main();
