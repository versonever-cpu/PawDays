// R45b jsdom check: confirm/cancel markup and copy, lifted from app.js (fake pet only).
import {readFileSync} from 'node:fs';import {JSDOM} from 'jsdom';
const src=readFileSync(process.argv[2]||new URL('../app.js',import.meta.url),'utf8');
const pick=name=>{const i=src.indexOf('function '+name+'(');if(i<0)throw Error('missing '+name);let d=0,j=src.indexOf('{',i);for(let k=j;k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'&&--d===0)return src.slice(i,k+1)}};
let pass=0,fail=0;const ok=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
const FORBID=['堅強','振作','節哀','復活','revive','resurrect','be strong'];
for(const lang of ['zh','en']){
 const dom=new JSDOM('<form data-form="petEdit"><input name="stopped_on" value="2026-10-01"><button type="button" data-action="clearRainbowDate">x</button><button type="submit">s</button></form>');
 const {document}=dom.window;
 const env=`const document=dom.window.document;const uiCopy=(a,b)=>lang==='zh'?a:b;const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');const petFace=p=>'<span>🐶</span>';`;
 const f=new Function('dom','lang',env+pick('rainbowCopy')+pick('rainbowAsk')+'return {rainbowCopy,rainbowAsk}')(dom,lang);
 for(const kind of ['set','cancel']){
  const c=f.rainbowCopy(kind,'假<b>');const all=Object.values(c).join(' ').toLowerCase();
  ok(!FORBID.some(w=>all.includes(w)),`${lang} ${kind} copy avoids forbidden words`);
  const form=document.querySelector('form');f.rainbowAsk(form,{name:'假<b>'},kind,kind==='cancel');
  const box=form.querySelector('[data-rainbow-confirm]');
  ok(box&&box.getAttribute('role')==='alertdialog'&&box.dataset.kind===kind,`${lang} ${kind} alertdialog`);
  ok(!box.querySelector('b')&&box.textContent.includes('假<b>'),`${lang} ${kind} name escaped`);
  ok(box.querySelectorAll('[data-action=rainbowConfirm],[data-action=rainbowRethink]').length===2,`${lang} ${kind} two buttons`);
  ok(document.activeElement===box.querySelector('h4'),`${lang} ${kind} focus on question`);
  ok((box.dataset.clear==='1')===(kind==='cancel'),`${lang} ${kind} clear flag`);
  f.rainbowAsk(form,{name:'x'},kind);ok(form.querySelectorAll('[data-rainbow-confirm]').length===1,`${lang} ${kind} single dialog`);
 }
 const c=f.rainbowCopy('set','假小白');
 ok(lang==='zh'?c.setBody==='之後新增的紀錄會收在紀念紀錄裡，不算進基金。'&&c.thanks==='謝謝你一直這麼用心照顧 假小白。'&&c.stay==='假小白 的紀錄都好好留著，想念的時候隨時可以回來看看。'&&c.ok==='確認'&&c.rethink==='再想想':/fund/.test(c.setBody)&&c.ok==='Confirm',`${lang} exact copy`);
}
console.log(`R45b jsdom copy: ${pass} passed, ${fail} failed`);process.exit(fail?1:0);
