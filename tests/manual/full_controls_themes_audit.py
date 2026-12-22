"""Run actual English field/button operations plus 20 theme scans at every collected UI state.
Dedicated feature fixtures cover file, recording and data-* controls outside the two-level walker.
Usage: --out english.json --theme-out themes.json --max 0; PAWDAYS_BROWSER=webkit.
This wrapper preserves the original audit and never changes product data except synthetic inputs.
"""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys

ROOT=Path(__file__).resolve().parents[2]
THEME_OUT=sys.argv[sys.argv.index('--theme-out')+1] if '--theme-out' in sys.argv else '/tmp/pawdays-full-themes.json'
SCAN=r"""(()=>{
 window.__auditPendingActions=0;
 // A real click may await IndexedDB before opening its sheet. Finish that
 // action before the walker resets a different scene; never force past overlays.
 for(const key of ['handleAction','handleSubmit']){const original=window[key];window[key]=async function(...args){window.__auditPendingActions++;try{return await original.apply(this,args)}finally{window.__auditPendingActions--}}}
 const themes=[...['forest','blue','plum','clay','tide'].map(a=>['light',a,'soft']),...['soft','black','warm'].flatMap(s=>['forest','blue','plum','clay','tide'].map(a=>['dark',a,s]))];
 const report=window.__fullThemeReport={states:0,scans:0,statistics:{controls:0,fields:0,text:0},themes:{},issues:{},duplicates:{}};
 const record=(theme,issue,where)=>{const bag=issue.kind==='possible-duplicate-action'?report.duplicates:report.issues,key=JSON.stringify([theme,issue.kind,issue.element,issue.text,issue.name||'']);let row=bag[key];if(!row)bag[key]=row={theme,issue,occurrences:0,locations:[]};row.occurrences++;if(row.locations.length<8&&!row.locations.includes(where))row.locations.push(where);if(issue.ratio!=null&&issue.ratio<row.issue.ratio)row.issue=issue;};
 window.__fullThemeScan=where=>{
  report.states++;const key='pawdays-appearance:'+appearanceScope(),before=localStorage.getItem(key);
  try{for(const [mode,accent,surface] of themes){const theme=[mode,accent,surface].join('/');localStorage.setItem(key,JSON.stringify({mode,accent,surface}));applyAppearance();
   const active=document.querySelector('dialog[open]')||document.querySelector('.modal');const scopes=active?[active]:['#screen','.topbar','.tabbar'].map(s=>document.querySelector(s)).filter(Boolean);
   let count=0;for(const scope of scopes){const audit=PawDaysControlAudit.inspect({scope});for(const [k,n] of Object.entries(audit.statistics))report.statistics[k]+=n;for(const issue of audit.issues){record(theme,issue,where);if(issue.kind!=='possible-duplicate-action')count++;}}
   report.scans++;const t=report.themes[theme]||(report.themes[theme]={scans:0,issues:0});t.scans++;t.issues+=count;
  }}finally{if(before===null)localStorage.removeItem(key);else localStorage.setItem(key,before);applyAppearance()}
 };
})();"""

base=ROOT/'tests/manual/english_coverage_audit.py'
source=base.read_text()
# Twenty-theme scans and concurrent engine suites can exceed legacy 1s action
# deadlines on different fields. Keep genuine input/value assertions and a
# bounded five-second actionability deadline for every short operation.
assert 'timeout=1000' in source
source=re.sub(r'\btimeout=(1000|1200|1500|2500)\b','timeout=5000',source)
assert source.count('    page.set_default_timeout(2500)')==1
source=source.replace('    page.set_default_timeout(2500)','    page.set_default_timeout(5000)\n    page.set_default_navigation_timeout(15000)')
assert source.count('            node.click(timeout=5000)')==1
source=source.replace('            node.click(timeout=5000)','            node.click(timeout=5000)\n            page.wait_for_function("window.__auditPendingActions===0",timeout=15000)')
assert source.count('                submit.first.click(timeout=5000)')==1
source=source.replace('                submit.first.click(timeout=5000)','                submit.first.click(timeout=5000)\n                page.wait_for_function("window.__auditPendingActions===0",timeout=15000)')
assert source.count('    page.evaluate(SEED)')==1
source=source.replace('    page.evaluate(SEED)',"    page.add_script_tag(content=(ROOT/'tests/fixtures/control_accessibility_audit.js').read_text())\n    page.evaluate(SEED)\n    page.evaluate(SCAN)")
source=source.replace(" const cjk=/", " window.__fullThemeScan(where);const cjk=/")
assert 'window.__fullThemeScan(where)' in source
source=source.replace('    def collect(where):','    theme_counter=[0]\n    def save_themes():\n        report=page.evaluate("window.__fullThemeReport")\n        report["snapshot"]=SNAPSHOT\n        Path(THEME_OUT).write_text(json.dumps(report,ensure_ascii=False,indent=1))\n    def collect(where):')
source=source.replace('    def reset(tab, pet):','        theme_counter[0]+=1\n        if theme_counter[0]%30==0:\n            save_themes()\n            print("theme progress:",theme_counter[0],"states",flush=True)\n\n    def reset(tab, pet):')
source=source.replace('    browser.close()','    save_themes()\n    browser.close()')
SNAPSHOT={'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),'app_sha256':hashlib.sha256((ROOT/'app.js').read_bytes()).hexdigest(),'style_sha256':hashlib.sha256((ROOT/'style.css').read_bytes()).hexdigest(),'engine':os.environ.get('PAWDAYS_BROWSER','chromium'),'notice':'All collected reachable states through two sheet levels; synthetic user data only. Duplicate candidates require manual review; no physical-device or real-account claim.'}
exec(compile(source,str(base),'exec'),{'__file__':str(base),'__name__':'__main__','SCAN':SCAN,'THEME_OUT':THEME_OUT,'SNAPSHOT':SNAPSHOT})
report=json.loads(Path(THEME_OUT).read_text())
print('theme audit:',report['states'],'states;',report['scans'],'scans;',len(report['issues']),'issue signatures;',len(report['duplicates']),'duplicate candidates (manual review)',flush=True)
if '--max' in sys.argv and report['issues']:
    raise SystemExit('Theme accessibility issues remain; see '+THEME_OUT)
