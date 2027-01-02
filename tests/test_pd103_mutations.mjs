// PD-103 假案檢查：故意改壞 SQL（加 --ui 則改壞畫面層）的每一種版本，測試都必須失敗；沒失敗代表測試沒有抓到漏洞。
import {execFile} from 'node:child_process';
import {availableParallelism} from 'node:os';
import {readFileSync} from 'node:fs';
const src=readFileSync(new URL('./fixtures/pd103_db.mjs',import.meta.url),'utf8');
const names=[...src.matchAll(/^ ?'([a-z0-9-]+)':\[|,'([a-z0-9-]+)':\[/gm)].map(m=>m[1]||m[2]);
if(names.length<11)throw Error('mutations not found: '+names);
const ui=process.argv.includes('--ui');if(ui){const py=readFileSync(new URL('./test_pd103_sitter_ui.py',import.meta.url),'utf8');names.length=0;names.push(...[...py.matchAll(/^ '(ui-[a-z-]+)':/gm)].map(m=>m[1]));if(names.length<9)throw Error('ui mutations not found')}
const run=n=>new Promise(done=>execFile(ui?'python3':process.execPath,[ui?'tests/test_pd103_sitter_ui.py':'tests/check_pd103_pglite.mjs'],{env:{...process.env,...(ui?{PD103_UI_MUTATE:n,PD103_VIEW:'390-zh'}:{PD103_MUTATE:n})},maxBuffer:1e8},(err,stdout,stderr)=>{
 const caught=Boolean(err)&&!/mutation must apply/.test(stderr)&&/AssertionError|Missing expected rejection|TimeoutError/.test(stderr);
 const last=(stdout.trim().split('\n').pop()||'').slice(0,40);console.log((caught?'PASS 擋下 ':'FAIL 沒擋下 ')+n+(caught?'（'+(ui?(stderr.trim().split('\n').pop()||'').slice(0,60):'最後通過：'+last)+'）':' '+stderr.slice(-300)));done(caught)}));
const queue=[...names];let bad=0;
await Promise.all(Array.from({length:Math.min(4,availableParallelism())},async()=>{while(queue.length)if(!await run(queue.shift()))bad++}));
if(bad)process.exit(1);console.log('PASS '+names.length+' 種假案全部被測試擋下');
