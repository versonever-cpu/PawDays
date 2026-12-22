#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),file=path.join(root,'app.js');
const start='/* VOICE_STUDIO_GENERATED_BEGIN */',end='/* VOICE_STUDIO_GENERATED_END */';
const source=fs.readFileSync(path.join(root,'features/voice-studio.js'),'utf8').trimEnd();
const block=start+'\n'+source+"\nif(typeof document!=='undefined')PawDaysVoiceStudio.install();\n"+end;
const app=fs.readFileSync(file,'utf8'),a=app.indexOf(start),b=app.indexOf(end);
if(app.split(start).length>2||app.split(end).length>2||(a<0)!==(b<0)||a>=0&&b<a)throw Error('Invalid voice studio markers');
if(process.argv.includes('--check')){
  if(a<0||app.slice(a,b+end.length)!==block)throw Error('Run node scripts/sync_voice_studio.cjs');
  console.log('PASS voice studio embedded copy matches its source');
}else fs.writeFileSync(file,a<0?app.trimEnd()+'\n\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length));
