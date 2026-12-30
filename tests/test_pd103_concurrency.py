#!/usr/bin/env python3
"""PD-103 並發：真 PostgreSQL、兩條獨立連線（PGlite 只有單連線，驗不了鎖）。
本機臨時叢集，只走 unix socket，跑完即刪；假資料；永不連正式庫。
可用 PAWDAYS_PG_BIN 指定 PostgreSQL 執行檔目錄。找不到 PostgreSQL 時直接失敗，不會假裝通過。"""
import glob, hashlib, os, pathlib, shutil, subprocess, sys, tempfile, threading, time, uuid
ROOT = pathlib.Path(__file__).resolve().parent.parent
found = [os.environ['PAWDAYS_PG_BIN']] if os.environ.get('PAWDAYS_PG_BIN') else sorted(glob.glob('/usr/lib/postgresql/*/bin'))[-1:]
if not found or not (pathlib.Path(found[0]) / 'initdb').exists():
    sys.exit('FAIL 找不到 PostgreSQL（initdb）；未執行並發測試')
BIN = pathlib.Path(found[0])
tmp = pathlib.Path(tempfile.mkdtemp(prefix='pd103pg', dir='/tmp'))
root = os.geteuid() == 0
if root: shutil.chown(tmp, 'nobody')
def pg(*a, **k):
    cmd = (['setpriv', '--reuid=nobody', '--clear-groups'] if root else []) + [str(x) for x in a]
    return subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, cwd=tmp, **k)
def psql(sql, user=None, ok=True):
    pre = f"set role authenticated; select set_config('request.jwt.claim.sub','{user}',false) \\g /dev/null\n" if user else ''
    r = subprocess.run([str(BIN/'psql'), '-h', str(tmp), '-U', 'postgres', '-d', 'postgres', '-qAt', '-v', 'ON_ERROR_STOP=1', '-v', 'VERBOSITY=verbose'],
                       input=pre + sql, text=True, capture_output=True)
    if ok and r.returncode: raise AssertionError(r.stderr[:600])
    return r.stdout.strip() if ok else r
class Bg:
    """另一條連線在背景執行；沒做完就代表它在等鎖。"""
    def __init__(s, sql, user): s.r = None; s.t = threading.Thread(target=lambda: setattr(s, 'r', psql(sql, user, ok=False))); s.t.start()
    def waiting(s): time.sleep(.6); return s.t.is_alive()
    def done(s): s.t.join(20); assert s.r is not None, '逾時'; return s.r
def denied(r): assert r.returncode and '42501' in r.stderr, (r.stdout, r.stderr[:400])
try:
    pg(BIN/'initdb', '-D', tmp/'d', '-U', 'postgres', '-A', 'trust', '-E', 'UTF8', '--locale=C.UTF-8')
    pg(BIN/'pg_ctl', '-D', tmp/'d', '-w', '-l', tmp/'log', '-o', f"-k {tmp} -c listen_addresses='' -c fsync=off", 'start')
    src = (ROOT/'tests/fixtures/pd103_db.mjs').read_text()
    stubs = src.split('await db.exec(`', 1)[1].split('`);', 1)[0].replace('\\$', '$')
    names = [x.strip("'") for x in src.split('for(const p of [', 1)[1].split(']', 1)[0].split(',')]
    psql(stubs)
    psql((ROOT/'supabase/001_init.sql').read_text())
    for n in names + ['pd103-temporary-sitter-approval-required']: psql((ROOT/f'supabase/patches/{n}.sql').read_text())
    O, S, P, M = (str(uuid.uuid4()) for _ in range(4))
    psql(f"""insert into auth.users(id) values('{O}'),('{S}');
      insert into public.pets(id,owner_id,name,species,joined_on) values('{P}','{O}','假狗','dog','2025-01-01');
      insert into public.medications(id,pet_id,owner_id,name,dose_times) values('{M}','{P}','{O}','假藥','{{08:00}}');""")
    n = 0
    def grant(days=1):
        global n; n += 1; code = str(n) * 28; code = code[:28]
        g = psql(f"select public.pawdays_sitter_invite('{P}','{hashlib.sha256(code.encode()).hexdigest()}',{days})->>'id';", O)
        psql(f"select public.pawdays_sitter_accept('{code}');", S); return g
    check = lambda op=None: f"select public.pawdays_sitter_check('{P}','{op or uuid.uuid4()}','feed','假裝置')->>'id';"
    events = lambda g, k: int(psql(f"select count(*) from public.pet_sitter_events where grant_id='{g}' and kind='{k}';"))
    hold = lambda sql, user, sec=2: Bg(f"begin; {sql} select pg_sleep({sec}); commit;", user)

    g = grant(); a = hold(f"select public.pawdays_sitter_revoke('{g}');", O); time.sleep(.5)
    b = Bg(check(), S); assert b.waiting(), '勾選應等撤銷的鎖'; assert a.done().returncode == 0; denied(b.done()); assert events(g, 'feed') == 0
    print('PASS 撤銷先取得鎖：同時送出的勾選等到撤銷完成後被拒絕，零寫入')

    g = grant(); a = hold(check(), S); time.sleep(.5)
    b = Bg(f"select public.pawdays_sitter_revoke('{g}');", O); assert b.waiting(), '撤銷應等勾選的鎖'
    assert a.done().returncode == 0 and b.done().returncode == 0; assert events(g, 'feed') == 1; denied(psql(check(), S, ok=False)); assert events(g, 'feed') == 1
    print('PASS 勾選先取得鎖：留下剛好 1 筆，撤銷隨後完成，再勾就拒絕')

    g = grant()
    # 等鎖等到過期：把到期時間設成 1.5 秒後，另一條連線握鎖 3 秒
    psql(f"update public.pet_sitter_grants set starts_at=clock_timestamp()-interval '24 hours'+interval '1.5 seconds', ends_at=clock_timestamp()+interval '1.6 seconds' where id='{g}';")
    a = Bg(f"begin; select 1 from public.pet_sitter_grants where id='{g}' for update; select pg_sleep(3); commit;", None); time.sleep(.3)
    b = Bg(check(), S); assert b.waiting(); denied(b.done()); a.done(); assert events(g, 'feed') == 0
    print('PASS 等鎖期間到期：拿到鎖後重新看伺服器時間，拒絕且零寫入')

    g = grant(); op = uuid.uuid4(); rs = [Bg(check(op), S) for _ in range(8)]; ids = {r.done().stdout.strip() for r in rs}
    assert len(ids) == 1 and '' not in ids and events(g, 'feed') == 1, ids
    print('PASS 同一次操作 8 條連線同時重送：只有 1 筆')

    day = psql("select (now() at time zone 'UTC')::date;"); med = f"select public.pawdays_sitter_check('{P}',gen_random_uuid(),'medication_given','假裝置','{M}','{day}','08:00')->>'status';"
    bs = [Bg(med, S) for _ in range(7)]; rs = [b.done().stdout.strip() for b in bs]
    assert rs.count('saved') == 1 and rs.count('already_recorded') == 6, rs
    assert psql(f"select count(*) from public.medication_logs where medication_id='{M}';") == '1'
    print('PASS 同一劑多方同時回報：1 筆成功，其餘先提醒已記過')

    code = 'z' * 28; psql(f"select public.pawdays_sitter_invite('{P}','{hashlib.sha256(code.encode()).hexdigest()}',1);", O)
    bs = [Bg(f"select public.pawdays_sitter_accept('{code}');", S) for _ in range(6)]; assert sum(b.done().returncode == 0 for b in bs) == 1
    print('PASS 同一邀請碼 6 條連線同時使用：只有 1 次成功')
    # v54 草稿：打開收費（只在這個臨時叢集），免費 1 次在同時送出時也只會成功 1 次
    psql((ROOT/'supabase/drafts/v54-paid-feature-uses-DRAFT.sql').read_text())
    psql("create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select true $$;")
    F, P2, P3 = (str(uuid.uuid4()) for _ in range(3)); people = [str(uuid.uuid4()) for _ in range(6)]; codes = [c * 28 for c in 'abcdef']
    psql(f"insert into auth.users(id) values('{F}')," + ','.join(f"('{u}')" for u in people) + f"; insert into public.pets(id,owner_id,name,species,joined_on) values('{P2}','{F}','假狗二','dog','2025-01-01'),('{P3}','{F}','假狗三','dog','2025-01-01');")
    for i, c in enumerate(codes): psql(f"select public.pawdays_sitter_invite('{(P2, P3)[i % 2]}','{hashlib.sha256(c.encode()).hexdigest()}',3);", F)
    bs = [Bg(f"select public.pawdays_sitter_accept('{c}');", u) for c, u in zip(codes, people)]; rs = [b.done() for b in bs]
    assert sum(r.returncode == 0 for r in rs) == 1 and all('owner cannot add sitter' in r.stderr for r in rs if r.returncode), [r.stderr[:200] for r in rs]
    assert psql(f"select count(*) from public.pet_sitter_grants where owner_id='{F}' and accepted_at is not null;") == '1'
    print('PASS v54：6 人同時接受 6 張免費邀請（兩隻毛孩），只有 1 人成功')
    bs = [Bg(f"select public.pawdays_use_vet_report('{P2}','2026-12-01','2026-12-{10 + i}');", F) for i in range(6)]; rs = [b.done() for b in bs]
    assert sum(r.returncode == 0 for r in rs) == 1 and all('free use finished' in r.stderr for r in rs if r.returncode), [r.stderr[:200] for r in rs]
    print('PASS v54：6 條連線同時輸出不同期間的報告，只有 1 份成功')
    print('PASS PD-103 真 PostgreSQL 並發 6/6＋v54 2/2（' + psql('show server_version;') + '，本機臨時叢集）')
finally:
    subprocess.run((['setpriv', '--reuid=nobody', '--clear-groups'] if root else []) + [str(BIN/'pg_ctl'), '-D', str(tmp/'d'), '-m', 'immediate', 'stop'], capture_output=True, cwd='/')
    shutil.rmtree(tmp, ignore_errors=True)
