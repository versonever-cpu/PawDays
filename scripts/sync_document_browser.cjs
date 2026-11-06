#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),file=path.join(root,'app.js');
const begin='/* DOCUMENT_BROWSER_GENERATED_BEGIN */',end='/* DOCUMENT_BROWSER_GENERATED_END */';
const source=fs.readFileSync(path.join(root,'features/document-browser.js'),'utf8').trimEnd();
const block=begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysDocumentBrowser.install();\n"+end;
const app=fs.readFileSync(file,'utf8'),a=app.indexOf(begin),b=app.indexOf(end);
if(app.split(begin).length>2||app.split(end).length>2||(a<0)!==(b<0)||a>=0&&b<a)throw Error('Invalid document browser markers');
if(process.argv.includes('--check')){
  if(a<0||app.slice(a,b+end.length)!==block)throw Error('Run node scripts/sync_document_browser.cjs');
  console.log('PASS document browser embedded copy matches its source');
}else fs.writeFileSync(file,a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length));
