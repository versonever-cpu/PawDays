#!/usr/bin/env node
/* PD-01-06: release scope lock. Scans only the files that are published (netlify dist allow-list).
   Always fails on: placeholder or "coming soon" wording, lorem/demo filler, TODO/FIXME, debugger,
   console.log, a button whose data-action has no handler, a data-action control hidden from everyone.
   With --release it also fails on every "尚未開通" (not yet available) notice, because the checklist says a
   release must not ship unfinished features behind notices. In development those notices are honest and
   expected, so they are only counted. Offline. Usage: node scripts/check_release_scope.cjs [--release] */
'use strict';
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),release=process.argv.includes('--release');
const FILES=['index.html','app.js','backup.js','sw.js','style.css','manifest.webmanifest'];
const errors=[],notices=[];
const HARD=[[/即將推出|敬請期待|coming soon/i,'"coming soon" wording'],[/lorem ipsum/i,'lorem filler'],[/\b(TODO|FIXME|XXX)\b/,'TODO/FIXME left in shipped code'],
  [/\bdebugger\s*;/,'debugger statement'],[/console\.log\(/,'console.log in shipped code'],[/假資料|範例資料|示範資料/,'fake/sample data wording']];
const src={};for(const f of FILES)src[f]=fs.readFileSync(path.join(ROOT,f),'utf8');
for(const f of FILES){
  src[f].split('\n').forEach((line,i)=>{
    for(const [re,why] of HARD)if(re.test(line))errors.push(`${f}:${i+1} ${why}: ${line.trim().slice(0,90)}`);
    for(const m of line.matchAll(/[^'"`<>]{0,24}尚未開通[^'"`<>]{0,16}/g))notices.push(`${f}:${i+1} ${m[0].trim()}`);
  });
}
// every static data-action value must be handled somewhere in app.js
const app=src['app.js'];
const actions=new Set();for(const f of ['index.html','app.js'])for(const m of src[f].matchAll(/data-action="([A-Za-z]+)"/g))actions.add(m[1]);
for(const a of actions)if(!new RegExp(`(action|id|kind)\\s*===\\s*'${a}'|'${a}'\\s*[,\\]]|\\b${a}\\s*:`).test(app))errors.push(`data-action="${a}" has no handler in app.js`);
// a control that is permanently hidden is a hidden entry, not a finished feature
for(const f of ['index.html','app.js'])for(const m of src[f].matchAll(/<(button|a)\b[^>]*data-action="([A-Za-z]+)"[^>]*>/g)){
  const tag=m[0];if(/\shidden(\s|>|=)/.test(tag)||/style="[^"]*display\s*:\s*none/.test(tag))errors.push(`${f}: data-action="${m[2]}" is rendered hidden`);
}
if(release)for(const n of notices)errors.push('not yet available at release: '+n);
try{require('child_process').execFileSync(process.execPath,[path.join(__dirname,'sync_onboarding.cjs'),'--check'],{stdio:'inherit'})}catch(error){errors.push('onboarding copy diverges from features/onboarding.js')}
if(errors.length){console.error('Release scope FAILED:\n - '+errors.slice(0,40).join('\n - ')+(errors.length>40?`\n - … ${errors.length-40} more`:''));process.exit(1)}
console.log(`Release scope passed (${release?'release':'development'} mode): ${actions.size} actions all handled, no placeholders; ${notices.length} "尚未開通" notices must be resolved before release`);
