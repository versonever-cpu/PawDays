#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),file=path.join(root,'app.js');
const manifest=JSON.parse(fs.readFileSync(path.join(root,'features/care-workbench-manifest.json'),'utf8'));
if(manifest.version!==1||!Array.isArray(manifest.sources)||!manifest.sources.length||new Set(manifest.sources).size!==manifest.sources.length)throw Error('Invalid workbench manifest');
const source=manifest.sources.map(name=>{if(!/^features\/care-workbench(?:-[a-z]+)?\.js$/.test(name))throw Error('Invalid source path');return fs.readFileSync(path.join(root,name),'utf8').trimEnd()}).join('\n');
const begin='/* CARE_WORKBENCH_GENERATED_BEGIN */',end='/* CARE_WORKBENCH_GENERATED_END */';
const block=begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysWorkbench.install();\n"+end;
const app=fs.readFileSync(file,'utf8'),a=app.indexOf(begin),b=app.indexOf(end);
if(app.split(begin).length>2||app.split(end).length>2||(a<0)!==(b<0)||a>=0&&b<a)throw Error('Invalid workbench markers');
if(process.argv.includes('--check')){if(a<0||app.slice(a,b+end.length)!==block)throw Error('Run scripts/sync_care_workbench.cjs');console.log('PASS workbench matches all canonical modules');}
else fs.writeFileSync(file,a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length));
