// Unit tests for supabase/functions/delete-account/plan.mjs (no network).
import assert from 'node:assert/strict';
import { planRemoval, chunks, corsHeaders, validUserId, CONFIRM_PHRASE } from '../supabase/functions/delete-account/plan.mjs';
const uid='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', other='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
// own pet photos (incl. one a family member uploaded under their prefix) + own prefix files
const own=[`${uid}/p1/a.jpg`,`${other}/p1/fam.jpg`,'local:x',null];
const prefix=[`${uid}/p1/a.jpg`,`${uid}/p1/orphan.png`,`${uid}/p9/shared-upload.jpg`,`${other}/p1/never.jpg`];
const kept=[`${uid}/p9/shared-upload.jpg`];
const plan=planRemoval(uid,own,prefix,kept);
assert.deepEqual(plan,[`${other}/p1/fam.jpg`,`${uid}/p1/a.jpg`,`${uid}/p1/orphan.png`].sort());
assert.ok(!plan.includes(`${uid}/p9/shared-upload.jpg`),'photo still in another owner album is kept');
assert.ok(!plan.includes(`${other}/p1/never.jpg`),'prefix list never reaches another user folder');
assert.throws(()=>planRemoval('../etc',[],[],[]));
assert.deepEqual(chunks([1,2,3,4,5],2),[[1,2],[3,4],[5]]);
assert.equal(corsHeaders('https://x.example','')['Access-Control-Allow-Origin'],'*');
assert.equal(corsHeaders('https://evil.example','https://pawdays.netlify.app')['Access-Control-Allow-Origin'],'https://pawdays.netlify.app');
assert.ok(validUserId(uid)&&!validUserId('x'));
assert.equal(CONFIRM_PHRASE,'DELETE_MY_ACCOUNT');
console.log('PASS delete-account plan: own files, orphans, shared uploads kept, chunks, CORS');
