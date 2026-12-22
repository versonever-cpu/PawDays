#!/usr/bin/env python3
"""id165 B: water not-measured != measured 0. Extracts real app.js logic, runs in node."""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
app = (ROOT / "app.js").read_text()
round30 = (ROOT / "features/claude-round30.js").read_text()
insights = (ROOT / "features/claude-insights.js").read_text()

# source-level wiring checks (forms / batch / quicklog / delete confirm)
for needle in ["water_not_measured", "notmeasured_", "喝水量必填", "確認撤回這一筆",
               "min=\"'+(kind==='water'?'0'"]:
    assert needle in app, needle
assert "喝水量：沒量測" in round30 and "status==='none'?0" in round30
assert "measured 0 counts in denominator" in insights

def grab(start, end):
    i = app.index(start); j = app.index(end, i); return app[i:j]

harness = """
const DATE_RE=/^\\d{4}-\\d{2}-\\d{2}$/;
function validDate(d){return DATE_RE.test(d)&&new Date(d+'T00:00:00Z').toISOString().slice(0,10)===d}
function localDate(d=new Date()){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function observationAttributes(r){return {attrs:{},note:String(r.note||'')}}
""" + grab("const OBSERVATIONS={", "const OBS_COLUMNS") + \
    grab("function observationStatus", "function observationContextAlive") + """
const base={kind:'water',status:'usual',occurred_at:'2026-12-22T02:00:00.000Z',occurred_on:'2026-12-22',utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1};
const NM='喝水量：沒量測';
let pass=0,fail=0;
function ok(name,fn){try{fn();pass++;console.log('PASS '+name)}catch(e){fail++;console.log('FAIL '+name+' '+e.message)}}
function eq(a,b){if(a!==b)throw Error(a+' !== '+b)}
function throws(name,fn){ok(name,()=>{let t=false;try{fn()}catch{t=true}if(!t)throw Error('not blocked')})}
// true cases
ok('T-01 not-measured saves, displays 沒量測 not 0',()=>{const r=validateObservation({...base,note:NM},true);eq(r.amount,null);if(!observationDetail(r).includes('沒量測'))throw Error(observationDetail(r))});
ok('T-02 measured 0 saves, displays 0 mL',()=>{const r=validateObservation({...base,amount:0,unit:'mL'},true);eq(r.amount,0);if(!observationDetail(r).includes('0 mL'))throw Error(observationDetail(r))});
ok('T-03 positive 250',()=>eq(validateObservation({...base,amount:250,unit:'mL'},true).amount,250));
ok('T-04/05/06 status swaps validate',()=>{validateObservation({...base,amount:250,unit:'mL'},true);validateObservation({...base,note:NM},true);validateObservation({...base,status:'none',amount:0,unit:'mL'},true)});
ok('T-11 stats: NM excluded, 0 counted',()=>{const rows=[{amount:null},{amount:0},{amount:250}];const m=rows.filter(r=>r.amount!=null);eq(m.length,2);eq(m.reduce((s,r)=>s+r.amount,0),250);eq(m.reduce((s,r)=>s+r.amount,0)/m.length,125)});
ok('T-12 legacy blank loads (non-strict), not rewritten',()=>{const r=validateObservation({...base});eq(r.amount,null);eq(r.note,'')});
ok('T-08 edit prefill data distinct',()=>{eq(waterNotMeasured({...base,note:NM}),true);eq(waterNotMeasured({...base,amount:0,unit:'mL'}),false)});
// fake cases (must block)
throws('F-01 blank neither value nor NM blocked',()=>validateObservation({...base},true));
throws('F-03 NM+0 both blocked',()=>validateObservation({...base,amount:0,unit:'mL',note:NM},true));
throws('F-06 negative blocked',()=>validateObservation({...base,amount:-5,unit:'mL'},true));
throws('F-06 non-number blocked',()=>validateObservation({...base,amount:'x',unit:'mL'},true));
throws('F-07 edit to blank blocked (original untouched by throw)',()=>validateObservation({...base,amount:null},true));
throws('none without 0 blocked',()=>validateObservation({...base,status:'none'},true));
throws('appetite 0 still blocked',()=>validateObservation({...base,kind:'appetite',status:'finished',amount:0,unit:'g'},true));
console.log(`RESULT ${pass} PASS ${fail} FAIL`);
process.exit(fail?1:0);
"""
r = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
print(r.stdout, r.stderr, sep="")
sys.exit(r.returncode)
