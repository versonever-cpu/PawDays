'use strict';
const fs=require('node:fs'),manifest=JSON.parse(fs.readFileSync('features/continuation-manifest.json','utf8'));
if(manifest.version!==1||!Array.isArray(manifest.sources)||new Set(manifest.sources.map(s=>s.path)).size!==manifest.sources.length)throw Error('Invalid continuation manifest');
const source=manifest.sources.map(s=>{if(!/^features\/[a-z-]+\.js$/.test(s.path)||s.install&&!/^PawDays[A-Za-z]+$/.test(s.install))throw Error('Invalid continuation source');return fs.readFileSync(s.path,'utf8').trimEnd()+(s.install?'\nwindow.'+s.install+'.install();':'')}).join('\n');
const start='/* CONTINUATION_GENERATED_BEGIN */',end='/* CONTINUATION_GENERATED_END */',app=fs.readFileSync('app.js','utf8'),a=app.indexOf(start),b=app.indexOf(end),block=start+'\n'+source+'\nif(typeof currentPet===\'function\'&&currentPet())render();\n'+end;
if((a<0)!==(b<0)||app.split(start).length>2||app.split(end).length>2)throw Error('Invalid continuation generated markers');
const next=a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length);
if(process.argv.includes('--check')){if(next!==app)throw Error('Run scripts/sync_continuation.cjs');console.log('PASS continuation sources match browser delivery');}else fs.writeFileSync('app.js',next);
