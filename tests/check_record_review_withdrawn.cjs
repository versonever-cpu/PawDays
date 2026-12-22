#!/usr/bin/env node
'use strict';
// H25: a withdrawn daily observation must stay out of the record review and its CSV,
// and come back once it is restored. Synthetic local records only.
const assert=require('assert'),path=require('path');
const obs=(id,note,extra={})=>({id,pet_id:'pet-a',kind:'vomit',status:'happened',occurred_on:'2026-12-09',occurred_at:'2026-12-09T09:00:00+08:00',utc_offset_minutes:480,note,revision:1,...extra});
global.meta={mode:'guest',busy:false,user:null,state:{medications:[],health_records:[],medication_logs:[],walk_sessions:[],fund_transactions:[],diary_entries:[],
 health_observations:[obs('obs-active','仍在的觀察'),obs('obs-withdrawn','已撤回的觀察',{withdrawn_at:'2026-12-10T01:00:00.000Z'}),obs('obs-other-pet','別隻',{pet_id:'pet-b'})]}};
global.currentPet=()=>({id:'pet-a',name:'假毛孩'});
const RR=require(path.join(__dirname,'..','features','record-review.js'));
const count=()=>RR.snapshot().rows.filter(r=>r.type==='observations');
let rows=count();
assert.deepStrictEqual(rows.map(r=>r.key),['observations:obs-active:0'],'withdrawn observation leaked into the record review');
const csv=RR.csv(rows,{});
assert.ok(!csv.includes('已撤回的觀察'),'withdrawn observation leaked into the review CSV');
meta.state.health_observations[1]={...meta.state.health_observations[1],withdrawn_at:null,revision:3};
rows=count();
assert.deepStrictEqual(rows.map(r=>r.key).sort(),['observations:obs-active:0','observations:obs-withdrawn:0'],'restored observation did not return to the record review');
console.log('PASS record review excludes withdrawn observations and shows them again after restore');
