"""PawDays cloud two-account end-to-end test (PD-21-02, PD-13, PD-23-05) — real logins, real API, real Storage.

NOT run in CI. Needs two throwaway email/password test accounts on the project in config.js:
  PAWDAYS_E2E_ACCOUNTS=/path/to/accounts.json  python3 tests/manual/cloud_two_account_e2e.py
accounts.json = {"a":{"email":...,"password":...},"b":{"email":...,"password":...}} — keep it outside the repo.
Only the publishable key from config.js is used (no service key). Every row and file it creates belongs to the two
test accounts and is deleted at the end; it never reads or writes other users' data. Prints a JSON report.
"""
import json, os, re, secrets, hashlib, sys, urllib.request, urllib.error, datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
cfg = (ROOT / 'config.js').read_text()
URL = re.search(r'"supabaseUrl":\s*"([^"]+)"', cfg)[1]
KEY = re.search(r'"supabasePublishableKey":\s*"([^"]+)"', cfg)[1]
ACC = json.load(open(os.environ['PAWDAYS_E2E_ACCOUNTS']))
BUCKET = 'pawdays-private'
results = []

def http(method, path, token=None, body=None, headers=None, raw=None):
    h = {'apikey': KEY, **({'Authorization': 'Bearer ' + token} if token else {}), **(headers or {})}
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if body is not None and raw is None: h.setdefault('Content-Type', 'application/json')
    req = urllib.request.Request(URL + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read(); return r.status, (json.loads(txt) if txt and r.headers.get('Content-Type', '').startswith('application/json') else txt)
    except urllib.error.HTTPError as e:
        txt = e.read()
        try: return e.code, json.loads(txt)
        except Exception: return e.code, txt[:300]

def check(name, ok, detail=''):
    results.append({'check': name, 'pass': bool(ok), 'detail': detail if not ok else ''})
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)[:300]), flush=True)

def login(k):
    s, j = http('POST', '/auth/v1/token?grant_type=password', body=ACC[k])
    assert s == 200, (k, s, j); return j['access_token'], j['user']['id']

def rest(method, table, token, query='', body=None, prefer='return=representation'):
    return http(method, f'/rest/v1/{table}{query}', token, body, {'Prefer': prefer})

def rows(table, token, query):
    s, j = rest('GET', table, token, query); return j if s == 200 and isinstance(j, list) else None

TA, A = login('a'); TB, B = login('b')
check('two real accounts sign in with password', A != B)
today = datetime.date.today().isoformat()
pet = secrets.token_hex(16); pet = f'{pet[:8]}-{pet[8:12]}-4{pet[13:16]}-a{pet[17:20]}-{pet[20:32]}'
uid = lambda: (lambda h: f'{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}')(secrets.token_hex(16))
diary, med = uid(), uid()
created_paths = []
try:
    # ---------- A creates fake data through the real API ----------
    s, j = rest('POST', 'pets', TA, body={'id': pet, 'owner_id': A, 'name': 'E2E假資料阿福', 'species': 'dog', 'joined_on': '2025-01-01'})
    check('A creates a pet', s == 201, (s, j))
    seeds = {
        'diary_entries': {'id': diary, 'pet_id': pet, 'owner_id': A, 'occurred_on': today, 'note': 'E2E 假資料日記'},
        'health_records': {'pet_id': pet, 'owner_id': A, 'kind': 'other', 'occurred_on': today, 'note': 'E2E 假資料'},
        'medications': {'id': med, 'pet_id': pet, 'owner_id': A, 'name': 'E2E假資料藥'},
        'fund_transactions': {'pet_id': pet, 'owner_id': A, 'kind': 'expense', 'amount_minor': 12000, 'note': 'E2E 假資料', 'occurred_on': today},
        'walk_sessions': {'pet_id': pet, 'owner_id': A, 'started_at': today + 'T01:00:00Z', 'ended_at': today + 'T01:10:00Z', 'duration_seconds': 600},
        'care_routines': {'pet_id': pet, 'owner_id': A, 'kind': 'bath', 'title': 'E2E 洗澡', 'repeat_unit': 'week', 'repeat_every': 1, 'next_due_on': today},
    }
    for t, b in seeds.items():
        s, j = rest('POST', t, TA, body=b); check(f'A writes {t}', s == 201, (s, j))
    s, j = rest('POST', 'medication_logs', TA, body={'pet_id': pet, 'owner_id': A, 'medication_id': med, 'dose_on': today, 'status': 'taken'})
    check('A writes medication_logs', s == 201, (s, j))
    pathA = f'{A}/{pet}/e2e-a.jpg'
    s, j = http('POST', f'/storage/v1/object/{BUCKET}/{pathA}', TA, raw=b'\xff\xd8\xff\xe0E2E-fake-jpeg', headers={'Content-Type': 'image/jpeg'})
    check('A uploads a private photo', s == 200, (s, j)); created_paths.append((pathA, 'A'))
    s, j = rest('POST', 'media_assets', TA, body={'pet_id': pet, 'owner_id': A, 'diary_id': diary, 'object_path': pathA, 'mime_type': 'image/jpeg', 'size_bytes': 16})
    check('A writes media_assets', s == 201, (s, j))
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}', TA)
    check('A reads back own photo', s == 200, s)

    # ---------- Isolation: B (not a member) and anonymous see nothing, change nothing ----------
    tables = ['pets', 'diary_entries', 'health_records', 'medications', 'medication_logs', 'fund_transactions', 'walk_sessions', 'media_assets', 'care_routines']
    for t in tables:
        col = 'id' if t == 'pets' else 'pet_id'
        r = rows(t, TB, f'?select=*&{col}=eq.{pet}'); check(f'B cannot read A {t}', r == [], r)
        r = rows(t, None, f'?select=*&{col}=eq.{pet}'); check(f'anonymous cannot read A {t}', r in ([], None), r)
    s, j = rest('PATCH', 'fund_transactions', TB, f'?pet_id=eq.{pet}', {'amount_minor': 1}); check('B cannot edit A fund record', s in (200, 204) and not j, (s, j))
    s, j = rest('DELETE', 'diary_entries', TB, f'?id=eq.{diary}'); check('B cannot delete A diary', s in (200, 204) and not j, (s, j))
    s, j = rest('POST', 'diary_entries', TB, body={'pet_id': pet, 'owner_id': A, 'occurred_on': today, 'note': 'B forged'}); check('B cannot write into A pet', s >= 400, (s, j))
    s, j = rest('POST', 'pets', TB, body={'owner_id': A, 'name': 'forged', 'species': 'cat', 'joined_on': '2025-01-01'}); check('B cannot create a pet owned by A', s >= 400, (s, j))
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}', TB); check('B cannot download A photo (guessed path)', s >= 400, s)
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}', None); check('anonymous cannot download A photo', s >= 400, s)
    s, _ = http('GET', f'/storage/v1/object/public/{BUCKET}/{pathA}', None); check('bucket is not public', s >= 400, s)
    s, j = http('POST', f'/storage/v1/object/list/{BUCKET}', TB, {'prefix': f'{A}/{pet}/', 'limit': 50}); check('B listing A folder returns nothing', s == 200 and j == [] or s >= 400, (s, j))
    s, j = http('POST', f'/storage/v1/object/{BUCKET}/{A}/{pet}/forged.jpg', TB, raw=b'x', headers={'Content-Type': 'image/jpeg'}); check('B cannot upload into A folder', s >= 400, (s, j))
    s, j = http('POST', '/rest/v1/rpc/pawdays_pet_role', TB, {'target_pet': pet}); check('B has no role on A pet', s == 200 and j is None, (s, j))

    # ---------- Invite → accept (read-only member) ----------
    def invite():
        code = secrets.token_urlsafe(24)
        s, j = rest('POST', 'pet_invites', TA, body={'pet_id': pet, 'code_hash': hashlib.sha256(code.encode()).hexdigest(),
                                                     'expires_at': (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).isoformat()})
        assert s == 201, (s, j); return code
    code = invite()
    s, j = http('POST', '/rest/v1/rpc/pawdays_accept_invite', TA, {'invite_code': code, 'member_name': 'A'}); check('owner cannot accept own invite', s >= 400, (s, j))
    s, j = http('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': code, 'member_name': 'E2E 家人B'}); check('B accepts invite', s == 200 and j == pet, (s, j))
    s, j = http('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': code, 'member_name': 'again'}); check('used invite cannot be reused', s >= 400, (s, j))
    s, j = http('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': secrets.token_urlsafe(24), 'member_name': 'x'}); check('made-up invite code is rejected', s >= 400, (s, j))
    r = rows('pets', TB, f'?select=id,name&id=eq.{pet}'); check('member B now sees the shared pet', r and r[0]['id'] == pet, r)
    r = rows('diary_entries', TB, f'?select=id&pet_id=eq.{pet}'); check('member B can read shared diary', r and len(r) == 1, r)
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}', TB); check('member B can view the shared photo', s == 200, s)
    s, j = rest('POST', 'diary_entries', TB, body={'pet_id': pet, 'owner_id': A, 'recorded_by': B, 'occurred_on': today, 'note': 'no permission yet'}); check('member without diary permission cannot write', s >= 400, (s, j))
    s, j = rest('PATCH', 'pets', TB, f'?id=eq.{pet}', {'name': 'renamed by member'}); check('member cannot rename the pet', s in (200, 204) and not j, (s, j))
    s, j = rest('PATCH', 'pet_members', TB, f'?pet_id=eq.{pet}&member_id=eq.{B}', {'can_diary': True}); check('member cannot grant itself permissions', (s in (200, 204) and not j) or s >= 400, (s, j))

    # ---------- Owner grants diary + dose; member writes; dose race ----------
    s, j = rest('PATCH', 'pet_members', TA, f'?pet_id=eq.{pet}&member_id=eq.{B}', {'can_diary': True, 'can_dose': True}); check('owner grants diary and dose permission', s == 200 and j and j[0]['can_diary'], (s, j))
    bdiary = uid()
    s, j = rest('POST', 'diary_entries', TB, body={'id': bdiary, 'pet_id': pet, 'owner_id': A, 'recorded_by': B, 'occurred_on': today, 'note': 'E2E 家人寫的日記'}); check('member with permission writes diary (owned by pet owner, recorded by member)', s == 201, (s, j))
    r = rows('diary_entries', TA, f'?select=id,recorded_by&id=eq.{bdiary}'); check('owner sees member entry with recorder', r and r[0]['recorded_by'] == B, r)
    pathB = f'{B}/{pet}/e2e-b.jpg'
    s, j = http('POST', f'/storage/v1/object/{BUCKET}/{pathB}', TB, raw=b'\xff\xd8\xff\xe0E2E-member', headers={'Content-Type': 'image/jpeg'}); check('member uploads a photo to the shared pet', s == 200, (s, j)); created_paths.append((pathB, 'B'))
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathB}', TA); check('owner can view member photo', s == 200, s)
    s1, _ = rest('POST', 'medication_logs', TA, body={'pet_id': pet, 'owner_id': A, 'medication_id': med, 'dose_on': today, 'dose_time': '20:00', 'status': 'taken'})
    s2, j2 = rest('POST', 'medication_logs', TB, body={'pet_id': pet, 'owner_id': A, 'recorded_by': B, 'medication_id': med, 'dose_on': today, 'dose_time': '20:00', 'status': 'taken'})
    check('same dose recorded twice is refused, not duplicated', s1 == 201 and s2 == 409, (s1, s2, j2))
    r = rows('medication_logs', TA, f'?select=id&medication_id=eq.{med}&dose_on=eq.{today}&dose_time=eq.20:00:00'); check('exactly one record for that dose', r is not None and len(r) == 1, r)

    # ---------- Revoke: member loses access, records stay with owner ----------
    s, j = rest('DELETE', 'pet_members', TA, f'?pet_id=eq.{pet}&member_id=eq.{B}'); check('owner removes member', s == 200 and j, (s, j))
    check('removed member no longer sees the pet', rows('pets', TB, f'?select=id&id=eq.{pet}') == [])
    check('removed member no longer sees diary', rows('diary_entries', TB, f'?select=id&pet_id=eq.{pet}') == [])
    # Storage permission is checked by the server; Supabase's CDN may still hand a removed member a photo they had
    # already opened (cache is per person, see docs). A cache-busting query asks the server itself.
    cb = lambda: '?nocache=' + secrets.token_hex(4)
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}{cb()}', TB); check('removed member cannot view owner photo (server check)', s >= 400, s)
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathB}{cb()}', TB); check('removed member cannot view the photo they uploaded to the pet (server check)', s >= 400, s)
    s, _ = http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{pathA}', TB); results.append({'check': 'info: removed member, same URL already opened (CDN cache)', 'pass': True, 'detail': s}); print('INFO removed member, previously opened URL:', s)
    s, j = rest('POST', 'diary_entries', TB, body={'pet_id': pet, 'owner_id': A, 'recorded_by': B, 'occurred_on': today, 'note': 'after revoke'}); check('removed member cannot write', s >= 400, (s, j))
    r = rows('diary_entries', TA, f'?select=id&id=eq.{bdiary}'); check("member's earlier entry stays with the owner", r and len(r) == 1, r)

    # ---------- Member leaves on their own ----------
    code = invite(); s, j = http('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': code, 'member_name': 'B'}); check('B re-joins with a new invite', s == 200, (s, j))
    s, j = rest('DELETE', 'pet_members', TB, f'?pet_id=eq.{pet}&member_id=eq.{B}'); check('member can leave the pet', s == 200 and j, (s, j))
    check('after leaving, pet is gone for B', rows('pets', TB, f'?select=id&id=eq.{pet}') == [])

    # ---------- Ownership transfer ----------
    code = invite(); http('POST', '/rest/v1/rpc/pawdays_accept_invite', TB, {'invite_code': code, 'member_name': 'B'})
    s, j = http('POST', '/rest/v1/rpc/pawdays_transfer_pet', TB, {'target_pet': pet, 'new_owner': B}); check('member cannot transfer the pet', s >= 400, (s, j))
    s, j = http('POST', '/rest/v1/rpc/pawdays_transfer_pet', TA, {'target_pet': pet, 'new_owner': B}); check('owner transfers pet to member', s in (200, 204), (s, j))
    r = rows('pets', TB, f'?select=id,owner_id&id=eq.{pet}'); check('B is the new owner', r and r[0]['owner_id'] == B, r)
    r = rows('fund_transactions', TB, f'?select=owner_id&pet_id=eq.{pet}'); check('records moved to the new owner', r and all(x['owner_id'] == B for x in r), r)
    s, j = http('POST', '/rest/v1/rpc/pawdays_pet_role', TA, {'target_pet': pet}); results.append({'check': 'info: former owner role after transfer', 'pass': True, 'detail': j}); print('INFO former owner role after transfer:', j)
    s, j = rest('PATCH', 'pets', TA, f'?id=eq.{pet}', {'name': 'old owner edit'}); check('former owner can no longer rename', s in (200, 204) and not j, (s, j))
finally:
    # ---------- Cleanup: whoever owns the pet deletes files and the pet ----------
    for tok in (TB, TA):
        s, j = http('POST', f'/storage/v1/object/list/{BUCKET}', tok, {'prefix': f'{A}/{pet}/', 'limit': 100})
        for who in (A, B):
            s, j = http('POST', f'/storage/v1/object/list/{BUCKET}', tok, {'prefix': f'{who}/{pet}/', 'limit': 100})
            names = [f'{who}/{pet}/' + o['name'] for o in (j if isinstance(j, list) else [])]
            if names: http('DELETE', f'/storage/v1/object/{BUCKET}', tok, {'prefixes': names})
        rest('DELETE', 'pets', tok, f'?id=eq.{pet}')
    left = [t for t in ['pets', 'diary_entries', 'fund_transactions', 'medication_logs'] for tok in (TA, TB) if rows(t, tok, f'?select=id&{"id" if t == "pets" else "pet_id"}=eq.{pet}')]
    check('cleanup: no test rows left visible to either account', not left, left)
    left_files = [p for p, _ in created_paths for tok in (TA, TB) if http('GET', f'/storage/v1/object/authenticated/{BUCKET}/{p}?nocache={secrets.token_hex(4)}', tok)[0] == 200]
    check('cleanup: no test photos left', not left_files, left_files)
    fails = [r for r in results if not r['pass']]
    print(json.dumps({'passed': sum(r['pass'] for r in results), 'failed': len(fails), 'failures': fails}, ensure_ascii=False))
    sys.exit(1 if fails else 0)
