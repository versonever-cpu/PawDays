/* Independent development-only accessibility & duplicate-control audit.
   Inject with page.add_script_tag(...). Never included in Netlify app shell.
   WCAG 2.2 AA: 1.4.3 text 4.5:1 (large 3:1); 1.4.11 UI boundaries 3:1.
   44px is PawDays' own mobile target, stricter than WCAG 2.2 AA 24 CSS px. */
(function(root){
  'use strict';
  const toRgb = str => {
    const s=String(str||'');
    const color=s.match(/color\(srgb\s+([^)]+)\)/i);
    if(color){
      const p=color[1].split(/[\s/]+/).filter(Boolean).map(Number);
      return p.length>=3&&p.slice(0,3).every(Number.isFinite)
        ? [...p.slice(0,3).map(v=>Math.max(0,Math.min(255,v*255))),Number.isFinite(p[3])?p[3]:1] : null;
    }
    const rgb=s.match(/rgba?\(\s*([^)]+)\)/i);
    if(!rgb)return null;
    const parts=rgb[1].split(/[\s,/]+/).filter(Boolean);
    const p=parts.map(Number);
    if(parts.length<3||!p.slice(0,3).every(Number.isFinite))return null;
    const a=parts[3]===undefined?1:parts[3].endsWith('%')?parseFloat(parts[3])/100:Number(parts[3]);
    return [...p.slice(0,3),Number.isFinite(a)?Math.max(0,Math.min(1,a)):1];
  };
  function composite(top,bottom){
    const a=Math.max(0,Math.min(1,top[3]??1));
    return [top[0]*a+bottom[0]*(1-a),top[1]*a+bottom[1]*(1-a),top[2]*a+bottom[2]*(1-a),1];
  }
  function luminance(c){
    const f=x=>{const v=x/255;return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4;};
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2]);
  }
  function contrast(a,b){
    const x=luminance(a),y=luminance(b);
    return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);
  }
  const metrics=Object.freeze({toRgb,composite,luminance,contrast});
  function inspect(options={}){
    const doc=options.document||root.document;
    if(!doc||typeof doc.querySelectorAll!=='function')throw Error('A document is required');
    const target=options.scope||doc.body;
    const issues=[],statistics={controls:0,fields:0,text:0};
    const add=(kind,el,extra={})=>issues.push({
      kind,element:describe(el),
      text:(el.getAttribute?.('aria-label')||el.innerText||el.getAttribute?.('placeholder')||'').trim().slice(0,48),
      ...extra
    });
    function describe(el){
      const id=el.id?'#'+el.id:'';
      const cls=typeof el.className==='string'&&el.className.trim()
        ?'.'+el.className.trim().split(/\s+/).slice(0,3).join('.'):'';
      const action=el.getAttribute?.('data-action');
      return (el.tagName.toLowerCase()+id+cls+(action?'[data-action="'+action+'"]':'')).slice(0,160);
    }
    function visible(el){
      const rect=el.getBoundingClientRect();
      if(rect.width<2||rect.height<2)return false;
      for(let n=el;n&&n.nodeType===1;n=n.parentElement){
        const css=root.getComputedStyle(n);
        if(n.inert||css.display==='none'||css.visibility==='hidden'||Number(css.opacity)<0.99)return false;
      }
      return true;
    }
    function background(el){
      const layers=[];
      for(let n=el;n&&n.nodeType===1;n=n.parentElement){
        const css=root.getComputedStyle(n),c=toRgb(css.backgroundColor);
        if(c){layers.push(c);if(c[3]>=0.999)break;}
      }
      let out=[255,255,255,1];
      for(let i=layers.length-1;i>=0;i--)out=composite(layers[i],out);
      return out;
    }
    // WCAG 1.4.11 (Understanding): a control identified by its own readable text needs no 3:1 boundary.
    // The labelled links, tabs and grouped controls still require 4.5:1 text.
    // Segments, tool cells and care profile disclosures require a >=3:1 outer frame.
    // Everything else keeps the 3:1 rule.
    function textIdentified(el,css,parent,label){
      if(!label.replace(/[^\p{L}\p{N}]/gu,''))return false;
      const ink=toRgb(css.color),own=toRgb(css.backgroundColor),base=own?composite(own,parent):parent;
      if(!ink||contrast(composite(ink,base),base)<4.5)return false;
      if((parseFloat(css.borderTopWidth)||0)===0&&css.textDecorationLine.includes('underline'))return true;
      if(el.closest('.tabbar'))return true;
      const disclosure=el.matches('summary')&&el.parentElement?.matches('details.cp-sec');
      if(disclosure){
        const marker=root.getComputedStyle(el,'::after'),color=toRgb(marker.color);
        if(!marker.content.includes('▾')||!color||contrast(composite(color,base),base)<3)return false;
      }
      /* 11/24 v2: 回憶 日記／相簿／月曆 and 體重 7 天／30 天／全部 use the same framed track as .segmented; batch 2 adds 首頁 近期動態 本週健康｜回憶 (.pd-seg) */
      const track=disclosure?el.parentElement:(el.closest('.segmented,.cl-panel')||el.closest('.memory-nav,.weight-ranges,.pd-seg'));
      if(track&&track!==el){
        const t=root.getComputedStyle(track),edge=toRgb(t.borderTopColor),outside=background(track.parentElement);
        return (parseFloat(t.borderTopWidth)||0)>=1&&!!edge&&contrast(composite(edge,outside),outside)>=3;
      }
      return false;
    }
    const controls=Array.from(target.querySelectorAll('button,[role="button"],a[href],input,select,textarea,summary'));
    const duplicates=new Map();
    for(const el of controls){
      if(!visible(el)||el.disabled||el.getAttribute('aria-hidden')==='true')continue;
      const type=(el.getAttribute('type')||'').toLowerCase();
      if(type==='hidden')continue;
      statistics.controls++;
      const css=root.getComputedStyle(el),rect=el.getBoundingClientRect();
      const isField=el.matches('input,select,textarea');
      const isButton=el.matches('button,[role="button"],summary');
      const label=(el.getAttribute('aria-label')||el.labels&&Array.from(el.labels).map(n=>n.textContent).join(' ')||el.getAttribute('aria-labelledby')&&el.getAttribute('aria-labelledby').split(/\s+/).map(id=>doc.getElementById?.(id)?.textContent||'').join(' ')||el.textContent||el.getAttribute('title')||'').trim();
      if(isButton&&!label)add('unlabelled-control',el);
      if(isField){
        statistics.fields++;
        if(!label&&!(el.getAttribute('aria-labelledby')||'').trim())
          add('unlabelled-field',el,{name:el.getAttribute('name')||''});
        const borderWidth=parseFloat(css.borderTopWidth)||0;
        const border=toRgb(css.borderTopColor),parent=background(el.parentElement);
        const fill=toRgb(css.backgroundColor);
        const edge=borderWidth>=1&&border?contrast(composite(border,parent),parent):1;
        const surface=fill?contrast(composite(fill,parent),parent):1;
        if(Math.max(edge,surface)<3)add('nontext-contrast',el,{ratio:+Math.max(edge,surface).toFixed(2),required:3});
      } else if(isButton){
        const borderWidth=parseFloat(css.borderTopWidth)||0;
        const border=toRgb(css.borderTopColor),parent=background(el.parentElement);
        const fill=toRgb(css.backgroundColor);
        const edge=borderWidth>=1&&border?contrast(composite(border,parent),parent):1;
        const surface=fill?contrast(composite(fill,parent),parent):1;
        if(Math.max(edge,surface)<3&&!css.boxShadow.includes('inset')&&!textIdentified(el,css,parent,label))
          add('nontext-contrast',el,{ratio:+Math.max(edge,surface).toFixed(2),required:3});
      }
      if((isButton||isField)&&type!=='radio'&&type!=='checkbox'&&(rect.height<44||rect.width<44))
        add('touch-target',el,{width:+rect.width.toFixed(1),height:+rect.height.toFixed(1),required:44});
      if(isButton){
        const action=el.getAttribute('data-action')||'';
        const key=action+'|'+label.replace(/\s+/g,' ').toLowerCase();
        // Only matching explicit actions inside the SAME form/modal are plausible duplicates.
        // Identical list-row labels can refer to entirely different records.
        if(action&&label){
          const form=el.closest('form')||el.closest('.modal');
          if(!form)continue;
          if(!duplicates.has(form))duplicates.set(form,new Map());
          const map=duplicates.get(form);map.set(key,[...(map.get(key)||[]),el]);
        }
      }
    }
    for(const [,entries] of duplicates)
      for(const [key,list] of entries)if(list.length>1)
        add('possible-duplicate-action',list[0],{count:list.length,key});
    // Computed text colour contrast, excluding SVG/icon-only and hidden descendants.
    for(const el of target.querySelectorAll('*')){
      if(!visible(el)||el.closest('svg,[aria-hidden="true"]'))continue;
      // Emoji artwork can inherit a CSS color that is never painted on-screen.
      // Audit readable characters, not the nominal colour of a colour emoji glyph.
      if(!Array.from(el.childNodes).some(n=>n.nodeType===3
        &&n.textContent.trim().replace(/[\p{Extended_Pictographic}\uFE0F\u200D\s]/gu,'')))continue;
      statistics.text++;
      const css=root.getComputedStyle(el),color=toRgb(css.color);
      if(!color)continue;
      const bg=background(el),actual=composite(color,bg);
      const font=parseFloat(css.fontSize)||16;
      const weight=parseInt(css.fontWeight,10)||400;
      const large=font>=24||(font>=18.66&&weight>=700);
      const required=large?3:4.5,ratio=contrast(actual,bg);
      if(ratio<required)add('text-contrast',el,{ratio:+ratio.toFixed(2),required});
    }
    return {statistics,issues};
  }
  root.PawDaysControlAudit=Object.freeze({inspect,metrics});
})(typeof window!=='undefined'?window:globalThis);
