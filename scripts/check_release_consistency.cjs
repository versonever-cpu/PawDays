#!/usr/bin/env node
/* PD-23-07: the version a person sees, the offline cache, the published file set and (when given)
   the commit being tested must all agree. Offline; no deployment, no network.
   Usage: node scripts/check_release_consistency.cjs [--expect-sha <40-hex>] */
'use strict';
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'..'),read=f=>fs.readFileSync(path.join(ROOT,f),'utf8');
const errors=[];
const app=read('app.js'),sw=read('sw.js'),html=read('index.html'),netlify=read('netlify.toml');
const appCache=(app.match(/const OFFLINE_SHELL_CACHE='([^']+)'/)||[])[1],swCache=(sw.match(/const SHELL_CACHE='([^']+)'/)||[])[1];
if(!appCache||!swCache)errors.push('cache name not found in app.js or sw.js');
else if(appCache!==swCache)errors.push(`app.js shows ${appCache} but sw.js caches ${swCache}`);
const version=(appCache||'').replace(/^pawdays-app-shell-/,'');
if(!/^v\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?$/.test(version))errors.push(`version "${version}" is not vX.Y.Z[-label]`);
if(!/function appVersion\(\)/.test(app)||!/data-app-version/.test(app))errors.push('settings sheet no longer shows the app version');
// every shell asset the worker caches must be one of the published files, and vice versa for the page's own assets
const shell=[...sw.matchAll(/'\.\/([\w./-]+)'/g)].map(m=>m[1]).filter(f=>f&&f!=='');
const published=['index.html','app.js','backup.js','sw.js','style.css','config.js','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png'];
for(const f of shell)if(!published.includes(f))errors.push(`sw.js caches ${f}, which is not published`);
for(const f of ['style.css','app.js','backup.js','config.js','manifest.webmanifest'])if(!html.includes(f))errors.push(`index.html does not load ${f}`);
if(!/publish\s*=\s*"dist"/.test(netlify))errors.push('netlify.toml no longer publishes the dist allow-list');
const i=process.argv.indexOf('--expect-sha');
if(i>0){
  const want=process.argv[i+1]||'';let head='';try{head=execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT}).toString().trim()}catch{}
  if(!/^[0-9a-f]{40}$/.test(want))errors.push('--expect-sha needs a full 40-character commit SHA');
  else if(head!==want)errors.push(`checked-out commit ${head||'(unknown)'} is not the expected ${want}`);
}
if(errors.length){console.error('Release consistency FAILED:\n - '+errors.join('\n - '));process.exit(1)}
console.log(`Release consistency passed: version ${version}, worker cache matches, ${shell.length} cached shell files are all published`);
