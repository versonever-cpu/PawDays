# Dot｜固定版本發版關卡複驗與缺陷修補草案

- DOT-RV-20261130-04｜D｜PD-23-07／PD-01-06｜基準 `12548a21fae87651e565fac00f608e36751f2a29`，以 Git blob 核對 19 檔完全相符；本機 Node 24.22.3，沒有用 Git checkout 冒充該 SHA。無 App／R30／測試檔鎖，未改任何其他代理的工作。
- 已實測：`node --check` 的 app、backup、sw、config 全過；Node 的雲端分頁、郵件冷卻、影像格式、英文給藥與無障礙規則五支現有測試全過。這些是離線測試，不代表已在真雲端測過。
- `node scripts/check_release_scope.cjs` 實際 exit 1，只有 app.js:18650 的「即將推出」；`--release` 同樣 exit 1，另有原交接的 26 處「尚未開通」提示。保留現有安全／付費防護，不認領 Claude 的 R30 或生成區。
- `node scripts/check_release_consistency.cjs` 原版及本版離線乾跑：基準的 Netlify staging 確實只有十個公開資產，但在隔離 fixture 移掉複製 backup.js 的指令後，**原版仍 exit 0**。主因：檢查的是程式自己寫死的清單，而不是 Netlify 實際設定的複製來源與目的地。原輸出 13 也含重複參照；候選工具按不同參照計為 9。這是驗收工具問題，不是目前候選已漏上傳 backup.js。
- 下方修補草案只認得目前純 `mkdir`＋`cp` 的 staging 語法，遇到未知語法寧可要求重新查證，不執行 TOML 裡的命令。已跑基準、漏複製、額外文件、目標目錄錯誤、來源遺失、未知 build 指令、publish 目錄不符、假 SHA 共 8 案；預期結果全符合，亦通過 `git apply --check`。尚未導入執行檔，因程式提交可能觸發具費用的 Netlify 預覽，未驗證可免觸發或零額外費用。下一輪先查既有免費執行設定、最新 SHA／鎖與重複修補，再決定套用方式。
- 本輪不觸發任何 CI、部署、付款或正式資料操作。Chromium 執行檔缺失；目前無可用本機 WebKit，因此未做同版雙引擎或 iPhone 實機驗收。此紀錄不改任何上市清單完成狀態。
- GPT/C 未確認恢復前均不派急件、不喚醒、不解鎖。互審保留在板上，沒有指定人立刻接領。Dot 原一次性續接已更新內容，仍為 11/30 07:41 台灣時間，沒有並行新排程。

## 修補草案（尚未套用）

以下只適用原始腳本 blob `09325a17c0b69d1ba1d653c3129dfa397c0ce2ac`；套用後需重跑原腳本與上述負例。

```diff
--- a/scripts/check_release_consistency.cjs
+++ b/scripts/check_release_consistency.cjs
@@ -14,11 +14,32 @@
 if(!/^v\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?$/.test(version))errors.push(`version "${version}" is not vX.Y.Z[-label]`);
 if(!/function appVersion\(\)/.test(app)||!/data-app-version/.test(app))errors.push('settings sheet no longer shows the app version');
 // every shell asset the worker caches must be one of the published files, and vice versa for the page's own assets
-const shell=[...sw.matchAll(/'\.\/([\w./-]+)'/g)].map(m=>m[1]).filter(f=>f&&f!=='');
+const shell=new Set([...sw.matchAll(/'\.\/([\w./-]+)'/g)].map(m=>m[1]));
 const published=['index.html','app.js','backup.js','sw.js','style.css','config.js','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png'];
-for(const f of shell)if(!published.includes(f))errors.push(`sw.js caches ${f}, which is not published`);
 for(const f of ['style.css','app.js','backup.js','config.js','manifest.webmanifest'])if(!html.includes(f))errors.push(`index.html does not load ${f}`);
-if(!/publish\s*=\s*"dist"/.test(netlify))errors.push('netlify.toml no longer publishes the dist allow-list');
+const buildToml=(netlify.match(/^\[build\][ \t]*\r?\n([\s\S]*?)(?=^\s*\[|$\s*(?![\s\S]))/m)||[])[1]||'';
+if(!/^\s*publish\s*=\s*"dist"\s*(?:#.*)?$/m.test(buildToml))errors.push('netlify.toml no longer publishes dist from [build]');
+const command=(buildToml.match(/^\s*command\s*=\s*"([^"\n]+)"\s*(?:#.*)?$/m)||[])[1];
+const commands=command?command.trim().split(/\s*&&\s*/):[];
+const staged=new Set();
+if(!/^mkdir +-p +dist\/icons$/.test((commands.shift()||'').replace(/ +/g,' ')))errors.push('cannot verify the expected dist/icons staging command');
+for(const part of commands){
+  const tokens=part.trim().split(/ +/);
+  const dest=tokens.pop();
+  if(tokens.shift()!=='cp'||!tokens.length||!['dist/','dist/icons/'].includes(dest)||tokens.some(f=>!/^(?:icons\/)?[a-zA-Z0-9._-]+$/.test(f))){
+    errors.push('cannot verify Netlify copy: '+part);
+    continue;
+  }
+  for(const f of tokens){
+    const target=dest.slice('dist/'.length)+path.posix.basename(f);
+    if(staged.has(target)||f!==target)errors.push(`unexpected or duplicate Netlify source ${f} for ${target}`);
+    if(published.includes(f)&&!fs.statSync(path.join(ROOT,f),{throwIfNoEntry:false})?.isFile())errors.push(`Netlify source ${f} is missing or is not a file`);
+    staged.add(target);
+  }
+}
+for(const f of published)if(!staged.has(f))errors.push(`Netlify command does not publish ${f}`);
+for(const f of staged)if(!published.includes(f))errors.push(`Netlify command publishes unexpected ${f}`);
+for(const f of shell)if(!staged.has(f))errors.push(`sw.js caches ${f}, which is not published`);
 const i=process.argv.indexOf('--expect-sha');
 if(i>0){
   const want=process.argv[i+1]||'';let head='';try{head=execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT}).toString().trim()}catch{}
@@ -26,4 +47,4 @@
   else if(head!==want)errors.push(`checked-out commit ${head||'(unknown)'} is not the expected ${want}`);
 }
 if(errors.length){console.error('Release consistency FAILED:\n - '+errors.join('\n - '));process.exit(1)}
-console.log(`Release consistency passed: version ${version}, worker cache matches, ${shell.length} cached shell files are all published`);
+console.log(`Release consistency passed: version ${version}, worker cache matches, ${shell.size} distinct shell references are all in the Netlify allow-list`);
```
