// Contrast audit used by tests/fixtures/claude_b20_cases.py: returns visible text under WCAG 4.5:1 (3:1 large)
// and buttons / fields whose fill, border or inset outline barely differs from what is behind them.
// Injected into the page: returns contrast problems for visible text and controls.
window.__audit=function(scope){
 const parse=s=>{const k=String(s).match(/color\(srgb ([^)]+)\)/);if(k){const p=k[1].split(/[ \/]+/).filter(Boolean).map(Number);return [p[0]*255,p[1]*255,p[2]*255,p.length>3?p[3]:1]}const m=String(s).match(/rgba?\(([^)]+)\)/);if(!m)return null;const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [p[0],p[1],p[2],p.length>3?p[3]:1]};
 const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const blend=(top,bot)=>{const a=top[3];return [top[0]*a+bot[0]*(1-a),top[1]*a+bot[1]*(1-a),top[2]*a+bot[2]*(1-a),1]};
 const grads=s=>{if(!s||s==='none')return null;const m=s.match(/rgba?\([^)]+\)|color\(srgb [^)]+\)/g);return m?m.map(parse):null};
 // returns list of candidate opaque background colours behind el (inclusive)
 function bgs(el){const layers=[];let e=el;while(e&&e.nodeType===1){const cs=getComputedStyle(e);const g=grads(cs.backgroundImage);if(g){layers.push({g});break}const c=parse(cs.backgroundColor);if(c&&c[3]>0){layers.push({c});if(c[3]>=.99)break}e=e.parentElement}
  let base=[[255,255,255,1]];if(!e||e.nodeType!==1){const b=parse(getComputedStyle(document.body).backgroundColor);if(b&&b[3]>0)base=[b]}
  const last=layers[layers.length-1];if(last&&last.g){base=last.g.map(c=>c[3]<1?blend(c,[255,255,255,1]):c);layers.pop()}else if(last&&last.c&&last.c[3]>=.99){base=[last.c];layers.pop()}
  for(let i=layers.length-1;i>=0;i--)base=base.map(b=>blend(layers[i].c,b));return base}
 const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return false;let x=e;while(x&&x.nodeType===1){const cs=getComputedStyle(x);if(cs.visibility==='hidden'||cs.display==='none'||Number(cs.opacity)<.99)return false;x=x.parentElement}return true};
 const out=[],root=scope||document.body;
 const label=e=>(e.tagName.toLowerCase()+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/).join('.'):'')+(e.dataset.action?'[action='+e.dataset.action+']':'')).slice(0,90);
 root.querySelectorAll('*').forEach(e=>{
  if(e.closest('svg,canvas,img,[aria-hidden=true],.b19-synced,option,.tabbar,.avatar'))return;
  const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().replace(/[\p{Extended_Pictographic}️‍\s]/gu,'').length);
  const ctl=e.matches('button,.mini-button,.button,[role=button],a.button,select,input:not([type=hidden]):not([type=radio]):not([type=checkbox]),textarea');
  if(!own&&!ctl)return;if(!vis(e))return;if(e.disabled)return;
  const cs=getComputedStyle(e),under=bgs(e.parentElement||e),self=bgs(e);
  if(own){const col=parse(cs.color);const fs=parseFloat(cs.fontSize),bold=Number(cs.fontWeight)>=700,large=fs>=24||(bold&&fs>=18.66),need=large?3:4.5;
   const worst=Math.min(...self.map(b=>ratio(blend(col,b),b)));if(worst<need)out.push({kind:'text',el:label(e),text:e.textContent.trim().slice(0,24),ratio:+worst.toFixed(2),need})}
  if(ctl&&!e.matches('input,select,textarea')){const ownBg=parse(cs.backgroundColor);const bw=parseFloat(cs.borderTopWidth)||0,bc=parse(cs.borderTopColor);
   const fill=ownBg&&ownBg[3]>0?Math.min(...under.map(u=>ratio(blend(ownBg,u),u))):1;const sh=/inset/.test(cs.boxShadow)?parse(cs.boxShadow):null;const edgeC=bw>=1&&bc&&bc[3]>0?bc:sh;const edge=edgeC?Math.min(...under.map(u=>ratio(blend(edgeC,u),u))):1;
   const best=Math.max(fill,edge);if(best<1.35&&!(ownBg&&ownBg[3]===0&&bw<1))out.push({kind:'control',el:label(e),text:e.textContent.trim().slice(0,24),ratio:+best.toFixed(2),need:1.35})}
  if(e.matches('input:not([type=hidden]):not([type=radio]):not([type=checkbox]),select,textarea')){const bw=parseFloat(cs.borderTopWidth)||0,bc=parse(cs.borderTopColor),ownBg=parse(cs.backgroundColor);
   const edge=bw>=1&&bc?Math.min(...under.map(u=>ratio(blend(bc,u),u))):1,fill=ownBg&&ownBg[3]>0?Math.min(...under.map(u=>ratio(blend(ownBg,u),u))):1;if(Math.max(edge,fill)<1.6)out.push({kind:'field',el:label(e),text:e.name||'',ratio:+Math.max(edge,fill).toFixed(2),need:1.6})}
 });return out};
