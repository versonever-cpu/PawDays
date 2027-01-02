'use strict';
const fs=require('node:fs');
const paths=['features/lab-reports.js','features/lab-reports-ui.js','features/lab-reports-backup.js'];
const source=paths.map(path=>fs.readFileSync(path,'utf8').trimEnd()).join('\n');
const start='/* LAB_REPORTS_GENERATED_BEGIN */',end='/* LAB_REPORTS_GENERATED_END */';
const anchor='/* BEGIN GENERATED CLAUDE ROUND 17 — edit features/claude-round17.js */';
const app=fs.readFileSync('app.js','utf8'),a=app.indexOf(start),b=app.indexOf(end),at=app.indexOf(anchor);
if(at<0||app.split(anchor).length!==2)throw Error('Expected one existing Claude round17 anchor');
if((a<0)!==(b<0)||app.split(start).length>2||app.split(end).length>2||a>=0&&(b<a||b>at))throw Error('Invalid lab-report generated block order');
const block=start+'\n'+source+'\nwindow.PawDaysLabReportsUI.install();\n'+end;
const next=a<0?app.slice(0,at)+block+'\n\n'+app.slice(at):app.slice(0,a)+block+app.slice(b+end.length);
if(process.argv.includes('--check')){
 if(next!==app)throw Error('Run scripts/sync_lab_reports.cjs');
 console.log('PASS lab-report browser copy matches its canonical sources');
}else fs.writeFileSync('app.js',next);
