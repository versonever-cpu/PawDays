// Independent, credential-free contract test. Run: node tests/test_control_accessibility_audit.cjs
const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const src=fs.readFileSync('tests/fixtures/control_accessibility_audit.js','utf8');
const sandbox={window:{}};
vm.runInNewContext(src,sandbox,{filename:'control_accessibility_audit.js',timeout:5000});
const {metrics,inspect}=sandbox.window.PawDaysControlAudit;
const rgb=metrics.toRgb;
const near=(actual,expected)=>assert.ok(Math.abs(actual-expected)<0.03,`Expected ${expected}, got ${actual}`);
near(metrics.contrast(rgb('rgb(0,0,0)'),rgb('rgb(255,255,255)')),21);
near(metrics.contrast(rgb('rgb(255,255,255)'),rgb('rgb(255,255,255)')),1);
near(metrics.contrast(rgb('rgb(119,119,119)'),rgb('rgb(255,255,255)')),4.478);
assert.ok(metrics.contrast(rgb('rgb(175,175,175)'),rgb('rgb(255,255,255)'))<3,'Faint borders must fail WCAG 1.4.11');
assert.ok(metrics.contrast(rgb('rgb(65,107,84)'),rgb('rgb(255,253,250)'))>=3,'The standard accent outline clears 3:1');
assert.ok(metrics.contrast(rgb('rgb(192,228,203)'),rgb('rgb(58,75,64)'))>=3,'Dark forest borders clear 3:1');
assert.ok(metrics.contrast(rgb('rgb(246,210,196)'),rgb('rgb(42,34,28)'))>=3,'Warm dark borders clear 3:1');
assert.equal(metrics.toRgb('color(srgb 1 0.5 0)')[0],255);
assert.equal(metrics.toRgb('rgb(12 34 56)')[1],34);
assert.equal(metrics.toRgb('rgba(100, 200, 10, 0.5)')[3],0.5);
assert.equal(metrics.toRgb('rgb(100 200 10 / 50%)')[3],0.5);
assert.equal(metrics.toRgb('rgba(100 200 10 / 0%)')[3],0);
assert.equal(metrics.toRgb('not-a-color'),null);
assert.equal(metrics.composite([255,0,0,0.5],[0,0,255,1])[0],127.5);
assert.throws(()=>inspect({document:{}}),/document is required/i);
// Exercise the real DOM inspector's three text-identified patterns. Readable text
// alone does not exempt an ordinary faint button, and faint text never qualifies.
const baseStyle={display:'block',visibility:'visible',opacity:'1',backgroundColor:'rgb(255,255,255)',color:'rgb(0,0,0)',borderTopWidth:'0px',borderTopColor:'rgb(255,255,255)',boxShadow:'none',textDecorationLine:'none',fontSize:'16px',fontWeight:'400'};
function auditButton({pattern='',faintText=false,faintTrack=false}={}){
  const body={nodeType:1,style:{...baseStyle},parentElement:null};
  const track=['segment','panel'].includes(pattern)?{nodeType:1,style:{...baseStyle,borderTopWidth:'1.5px',borderTopColor:faintTrack?'rgb(220,220,220)':'rgb(0,0,0)'},parentElement:body}:null;
  const el={nodeType:1,tagName:'BUTTON',id:'',className:'',style:{...baseStyle,color:faintText?'rgb(180,180,180)':'rgb(0,0,0)',textDecorationLine:pattern==='link'?'underline':'none'},parentElement:track||body,textContent:'Open records',innerText:'Open records',disabled:false,childNodes:[{nodeType:3,textContent:'Open records'}],
    getBoundingClientRect:()=>({width:100,height:44}),
    getAttribute:()=>null,
    matches:selector=>selector==='button,[role="button"],summary',
    closest:selector=>selector==='.tabbar'&&pattern==='tab'?body:selector==='.segmented,.cl-panel'?track:null};
  body.querySelectorAll=selector=>selector==='*'||selector.startsWith('button,')?[el]:[];
  sandbox.window.getComputedStyle=node=>node.style;
  return inspect({document:{body,querySelectorAll:body.querySelectorAll},scope:body}).issues.map(issue=>issue.kind);
}
assert.ok(auditButton().includes('nontext-contrast'),'A plain faint button still requires a visible boundary or fill');
for(const pattern of ['link','tab','segment','panel']){
  assert.equal(auditButton({pattern}).length,0,`Readable ${pattern} pattern qualifies`);
  const failures=auditButton({pattern,faintText:true});
  assert.ok(failures.includes('nontext-contrast')&&failures.includes('text-contrast'),`Faint text cannot qualify as ${pattern}`);
}
assert.ok(auditButton({pattern:'segment',faintTrack:true}).includes('nontext-contrast'),'A segmented track needs its own 3:1 boundary');
assert.ok(auditButton({pattern:'panel',faintTrack:true}).includes('nontext-contrast'),'A grouped tool panel needs its own 3:1 boundary');
console.log('PASS strict WCAG colour math, transparency, parsing, and document fail-closed');
