/* Ensure private photo uploads reject MIME labels inconsistent with bytes. */
const fs=require('node:fs'),assert=require('node:assert/strict');
const src=fs.readFileSync('app.js','utf8');
const from=src.indexOf('async function verifyImageHeader(file){');
const to=src.indexOf('async function savePhoto(',from);
assert.ok(from>=0&&to>from);
const verify=new Function(src.slice(from,to)+';return verifyImageHeader')();
const img=(mime,a)=>new Blob([Uint8Array.from(a)],{type:mime});
(async()=>{
 await verify(img('image/png',[137,80,78,71,13,10,26,10,0,0,0,0]));
 await verify(img('image/jpeg',[255,216,255,0,0,0]));
 await verify(img('image/webp',[82,73,70,70,0,0,0,0,87,69,66,80]));
 await assert.rejects(verify(img('image/png',[60,115,99,114,105,112,116,62,0,0,0,0])),/格式不符/);
 await assert.rejects(verify(img('image/jpeg',[137,80,78,71,13,10,26,10])),/格式不符/);
 console.log('PASS image format signatures and disguised file rejection');
})().catch(e=>{console.error(e);process.exitCode=1});
