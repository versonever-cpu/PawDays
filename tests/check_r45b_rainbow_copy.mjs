// R45b copy check (Node only, no packages): zh/en confirm, thank-you and cancel copy lifted from app.js.
// The dialog markup, focus and buttons are covered in tests/test_r45b_rainbow_confirm.py (Chromium).
import {readFileSync} from 'node:fs';
const src=readFileSync(process.argv[2]||new URL('../app.js',import.meta.url),'utf8');
const pick=name=>{const i=src.indexOf('function '+name+'(');if(i<0)throw Error('missing '+name);let d=0;for(let k=src.indexOf('{',i);k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'&&--d===0)return src.slice(i,k+1)}};
let pass=0,fail=0;const ok=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
const FORBID=['堅強','振作','節哀','復活','revive','resurrect','be strong','move on'];
const EXPECT={zh:{setBody:'之後新增的紀錄會收在紀念紀錄裡，不算進基金。',ok:'確認',rethink:'再想想',thanks:'謝謝你一直這麼用心照顧 假小白。',stay:'假小白 的紀錄都好好留著，想念的時候隨時可以回來看看。'},
 en:{setBody:'New entries will be kept in Memorial Records and will not count toward the fund.',ok:'Confirm',rethink:'Not yet',thanks:'Thank you for taking such loving care of 假小白.',stay:'The records for 假小白 are all kept safe here — come back and look through them whenever you miss them.'}};
for(const lang of ['zh','en']){
 const rainbowCopy=new Function('lang','const uiCopy=(a,b)=>lang==="zh"?a:b;'+pick('rainbowCopy')+'return rainbowCopy')(lang);
 for(const kind of ['set','cancel']){const all=Object.values(rainbowCopy(kind,'假小白')).join(' ').toLowerCase();ok(!FORBID.some(w=>all.includes(w)),`${lang} ${kind} avoids forbidden words`)}
 const c=rainbowCopy('set','假小白');for(const [k,v] of Object.entries(EXPECT[lang]))ok(c[k]===v,`${lang} ${k}: ${c[k]}`);
 ok(rainbowCopy('set','Gus').stay.includes('The records for Gus')||lang==='zh','en avoids the possessive boundary');
}
ok(src.includes("data-action=\"clearRainbowDate\">'+esc(uiCopy('取消彩虹毛孩設定','Remove from memorial mode'))"),'cancel label');
ok(/rainbowAsk\(form,pet,'cancel',true\)/.test(src),'cancel button asks again');
console.log(`R45b copy: ${pass} passed, ${fail} failed`);process.exit(fail?1:0);
