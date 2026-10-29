import { createRequire } from 'node:module';
const api = createRequire(import.meta.url)('../features/health-cues.js');
const check = (name, ok, detail='') => { if (!ok) { console.error('FAIL', name, detail); process.exitCode = 1; } else console.log('ok  ', name); };
const today = '2026-10-29';
const obs = (day, kind, status, event_count=null) => ({occurred_on:day, kind, status, event_count});
const settings = api.defaults();

const refused = [obs('2026-10-28','appetite','refused'), obs('2026-10-29','appetite','refused')];
const appetite = api.evaluate({today, observations:refused, weights:[]}, settings);
check('two refused days cue', appetite.some(c=>c.id==='appetite' && c.title.includes('2')));
check('unobserved is not 沒吃', api.evaluate({today, observations:[obs('2026-10-27','appetite','unobserved'),obs('2026-10-28','appetite','unknown'),obs('2026-10-29','appetite','unobserved')], weights:[]}, settings).every(c=>c.id!=='appetite'));
check('a gap breaks the streak', api.appetiteStreak([obs('2026-10-27','appetite','refused'), obs('2026-10-29','appetite','refused')], today).days===1);
check('eating today clears the streak', api.appetiteStreak([obs('2026-10-28','appetite','refused'), obs('2026-10-29','appetite','finished')], today).days===0);
check('today still blank keeps yesterday streak', api.appetiteStreak([obs('2026-10-27','appetite','refused'), obs('2026-10-28','appetite','refused')], today).days===2);

const toilet = [];
for (let day=20; day<=26; day++) toilet.push(obs('2026-10-'+String(day).padStart(2,'0'),'stool','formed',4), obs('2026-10-'+String(day).padStart(2,'0'),'urine','usual',2));
for (const day of ['2026-10-27','2026-10-28','2026-10-29']) toilet.push(obs(day,'stool','formed',1));
const drop = api.evaluate({today, observations:toilet, weights:[]}, settings);
check('toilet drop reaches 50 percent', drop.some(c=>c.id==='toilet' && c.body.includes('不是診斷')));
const quiet = toilet.filter(r=>r.occurred_on<='2026-10-26');
check('missing recent days are not treated as zero', api.evaluate({today, observations:quiet, weights:[]}, settings).every(c=>c.id!=='toilet'));
check('unobserved toilet rows are ignored', api.evaluate({today, observations:[...quiet, obs('2026-10-29','urine','unobserved'), obs('2026-10-28','stool','unknown')], weights:[]}, settings).every(c=>c.id!=='toilet'));

const weights = [{occurred_on:'2026-10-01', weight_kg:5}, {occurred_on:'2026-10-10', weight_kg:5.2}, {occurred_on:'2026-10-20', weight_kg:4.8}, {occurred_on:'2026-10-29', weight_kg:4.4}];
const weightCue = api.evaluate({today, observations:[], weights}, settings).find(c=>c.id==='weight');
check('weight uses median baseline and default 10 percent', Boolean(weightCue) && weightCue.body.includes('10%') && weightCue.body.includes('不是健康判斷'));
const close = [{occurred_on:'2026-10-01', weight_kg:5}, {occurred_on:'2026-10-29', weight_kg:4.6}];
check('9 percent stays under the default', api.evaluate({today, observations:[], weights:close}, settings).every(c=>c.id!=='weight'));
const strict = api.normalize(JSON.stringify({...settings, weight:{enabled:true, percent:20}}));
check('owner can raise the weight threshold', api.evaluate({today, observations:[], weights}, strict).every(c=>c.id!=='weight'));
check('one weight is not a baseline', api.weightBaseline([{occurred_on:today, weight_kg:4}])===null);

const rendered = api.render('home', {today, settingsRaw:null, hiddenRaw:null, observations:refused, weights});
check('home copy states the medical boundary', rendered.includes('不是診斷') && rendered.includes('不會建議劑量') && !rendered.includes('診斷為') && !rendered.includes('生病') && !rendered.includes('應立即'));
const hidden = api.dismiss(null, today, 'weight');
const mixed = api.render('home', {today, settingsRaw:null, hiddenRaw:JSON.stringify(hidden), observations:refused, weights});
check('dismiss hides only that cue today', mixed.includes('data-health-cue="appetite"') && !mixed.includes('data-health-cue="weight"'));
check('bad threshold is rejected', (()=>{try{api.parseSettings({enabled:'on', appetite_on:'on', appetite_days:'0', toilet_on:'on', toilet_drop:'50', weight_on:'on', weight_percent:'10'});return false}catch(e){return e.message.includes('1 到 7')}})());
check('master switch off removes home cues', api.render('home', {today, settingsRaw:JSON.stringify({enabled:false}), hiddenRaw:null, observations:refused, weights})==='');

if (process.exitCode) process.exit(process.exitCode);
console.log('PASS health cue logic');
