# Browser cloud-flow E2E against the real Supabase project (test accounts + fake data only).
# Usage: python3 tests/cloud/test_browser_login_flow.py <dir containing e2e_accounts.json> [app root]
# The account file is never committed. Passwords/tokens are never printed.
# Login note: the app signs in via email OTP / Google, which cannot be completed headlessly.
# This test obtains a session with the password grant and injects it the way supabase-js
# persists it after a successful sign-in, then drives everything after sign-in through the UI.
import json, sys, os, uuid, struct, zlib, tempfile, threading, functools, socketserver, http.server, pathlib, requests
from playwright.sync_api import sync_playwright

S = sys.argv[1]
ROOT = sys.argv[2] if len(sys.argv) > 2 else str(pathlib.Path(__file__).resolve().parents[2])
URL = "https://hxcupkvuadxtdhmfrhbh.supabase.co"; KEY = "sb_publishable_9C_c4m7ppq8eDuZQcEBN4Q_nIDBW_yG"
BUCKET = "pawdays-private"; SKEY = "sb-hxcupkvuadxtdhmfrhbh-auth-token"
acc = json.load(open(S + "/e2e_accounts.json"))
TAG = uuid.uuid4().hex[:6]
GUEST_PET = "本機貓E2E" + TAG; CLOUD_PET = "E2E雲端狗" + TAG; HEALTH_NOTE = "E2E雲端健康紀錄" + TAG; DIARY_NOTE = "E2E雲端日記" + TAG
res = []
def chk(name, ok, detail=""):
    res.append((name, bool(ok), detail)); print(("PASS " if ok else "FAIL ") + name + (" | " + detail if detail else ""), flush=True)

def session(a):
    r = requests.post(URL + "/auth/v1/token?grant_type=password", headers={"apikey": KEY}, json={"email": a["email"], "password": a["password"]}, timeout=20)
    if r.status_code != 200: print("LOGIN_FAIL", r.status_code); sys.exit(2)
    return r.json()
H = lambda t, extra={}: {"apikey": KEY, "Authorization": "Bearer " + t, "Content-Type": "application/json", **extra}
REP = {"Prefer": "return=representation"}
def rows(tok, q):
    r = requests.get(f"{URL}/rest/v1/{q}", headers=H(tok), timeout=20); return r.json() if r.status_code == 200 else None

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{port}/"

def png():
    raw = b"\x00\xff\x00\x00"; c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(raw)) + c(b"IEND", b"")
tmpd = tempfile.mkdtemp(); photo = os.path.join(tmpd, "e2e.png"); open(photo, "wb").write(png())

sa = session(acc["a"]); sb = session(acc["b"]); ta, ua = sa["access_token"], sa["user"]["id"]; tb, ub = sb["access_token"], sb["user"]["id"]
pid = None; b_pets = []
def wait_cloud(pg, ms=20000):
    try: pg.wait_for_function("()=>!document.body.innerText.includes('正在檢查雲端紀錄')", timeout=ms)
    except Exception: pass
    pg.wait_for_timeout(800)
def text(pg): return pg.locator("body").inner_text()
def close_modal(pg):
    if pg.locator(".modal [data-action=close]").count(): pg.locator(".modal [data-action=close]").first.click(); pg.wait_for_timeout(300)
    if pg.locator("[data-action=discardDraft]").count(): pg.locator("[data-action=discardDraft]").first.click()

try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"], proxy={"server": os.environ.get("HTTPS_PROXY", "http://127.0.0.1:3128"), "bypass": "127.0.0.1,localhost"})
        ctx = br.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True, timezone_id="Asia/Taipei")
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        reqs = []; pg.on("request", lambda r: reqs.append(r.url))
        # 1. guest trial data
        pg.goto(BASE); pg.wait_for_timeout(1200)
        pg.locator("[data-action=addPet]").first.click(); pg.locator("[name=name]").fill(GUEST_PET); pg.locator("[name=species]").select_option("cat")
        pg.locator("form[data-form=pet] button:not([type=button])").click(); pg.wait_for_timeout(500)
        chk("本機試用：建立假毛孩", GUEST_PET in text(pg))
        # 2. sign in A
        pg.evaluate("([k,v])=>localStorage.setItem(k,v)", [SKEY, json.dumps(sa)]); pg.reload(); wait_cloud(pg)
        t = text(pg)
        chk("登入 A 後進入雲端模式（不再顯示本機提示）", "資料只存在這支手機" not in t and "正在檢查雲端紀錄" not in t)
        chk("登入 A 後畫面不顯示本機試用毛孩", GUEST_PET not in t)
        chk("本機試用資料沒有被偷偷上傳到 A 的雲端", rows(ta, f"pets?select=id&name=eq.{GUEST_PET}") == [])
        chk("本機試用資料仍留在這台裝置", pg.evaluate("(n)=>Object.keys(localStorage).some(k=>String(localStorage.getItem(k)).includes(n))", GUEST_PET))
        # 3. create cloud pet + health record via UI
        pg.locator("[data-action=addPet]").first.click(); pg.locator("[name=name]").fill(CLOUD_PET); pg.locator("[name=species]").select_option("dog")
        pg.locator("form[data-form=pet] button:not([type=button])").click(); pg.wait_for_timeout(2500)
        r = rows(ta, f"pets?select=id,owner_id&name=eq.{CLOUD_PET}")
        chk("UI 新增的毛孩寫進 A 的雲端", bool(r) and len(r) == 1 and r[0]["owner_id"] == ua, str(r and len(r)))
        if r: pid = r[0]["id"]
        pg.locator(".tabbar [data-tab=health]").first.click(); pg.wait_for_timeout(300)
        pg.locator("[data-action=addHealth]").first.click(); pg.locator("[name=note]").fill(HEALTH_NOTE)
        pg.locator("form[data-form=health] button:not([type=button])").click(); pg.wait_for_timeout(2500)
        chk("UI 新增的健康紀錄寫進雲端", bool(pid) and len(rows(ta, f"health_records?select=id&pet_id=eq.{pid}") or []) == 1)
        # 4. diary with private photo
        pg.locator(".tabbar [data-tab=diary]").first.click(); pg.wait_for_timeout(300)
        if pg.locator("#screen [data-pd-side=diary]").count(): pg.locator("#screen [data-pd-side=diary]").first.click()
        pg.locator("[data-action=addDiary]").first.click(); pg.locator("form[data-form=diary] [name=note]").fill(DIARY_NOTE)
        pg.locator("form[data-form=diary] input[type=file][name=photo]").first.set_input_files(photo)
        pg.locator("form[data-form=diary] button[type=submit], form[data-form=diary] button:not([type=button])").last.click(); pg.wait_for_timeout(5000)
        media = rows(ta, f"media_assets?select=id,object_path&pet_id=eq.{pid}") if pid else None
        chk("日記照片上傳到私人照片庫並建立紀錄", bool(media), str(media and len(media)))
        obj = media[0]["object_path"] if media else "__none__"
        # 5. reload -> persisted, photo via signed URL
        pg.reload(); wait_cloud(pg); pg.wait_for_timeout(1500)
        chk("重新整理後雲端毛孩仍在", CLOUD_PET in text(pg))
        pg.locator(".tabbar [data-tab=health]").first.click(); pg.wait_for_timeout(600)
        chk("重新整理後健康紀錄仍在", HEALTH_NOTE in text(pg))
        pg.locator(".tabbar [data-tab=diary]").first.click(); pg.wait_for_timeout(300)
        if pg.locator("#screen [data-pd-side=diary]").count(): pg.locator("#screen [data-pd-side=diary]").first.click()
        if pg.locator("#screen .memory-nav [data-tab=gallery]").count(): pg.locator("#screen .memory-nav [data-tab=gallery]").first.click()
        else: chk("相簿入口存在", False, "memory-nav gallery 找不到")
        pg.wait_for_timeout(4000)
        signed = [u for u in reqs if "/storage/v1/object/sign/" in u and obj.split("/")[-1] in u]
        loaded = pg.evaluate("()=>[...document.images].filter(i=>i.src.includes('/storage/v1/object/sign/')&&i.complete&&i.naturalWidth>0).length")
        chk("A 的私人照片以簽名網址顯示並載入", len(signed) > 0 and loaded > 0, f"req={len(signed)} img={loaded}")
        # 6. v42 profile_details via edit pet
        pg.locator(".tabbar [data-tab=home]").first.click(); pg.wait_for_timeout(400)
        if not pg.locator("[data-action=editPet]").count():
            pg.locator("[data-action=pets]").first.click(); pg.wait_for_timeout(400)
        pg.locator("[data-action=editPet]").first.click(); pg.wait_for_timeout(500)
        em = pg.locator("form[data-form] [name=em_chip]")
        if em.count():
            pg.locator("summary", has_text="緊急資訊").first.click()
            em.fill("E2E" + TAG); pg.locator("form[data-form] [name=em_clinic]").fill("E2E假醫院")
            pg.locator("form[data-form] [name=em_chip]").evaluate("e=>e.form.requestSubmit()"); pg.wait_for_timeout(2500)
            pd = rows(ta, f"pets?select=profile_details&id=eq.{pid}")
            e = (pd or [{}])[0].get("profile_details") or {}
            chk("v42：緊急資訊（profile_details）存進雲端", (e.get("emergency") or {}).get("chip") == "E2E" + TAG, json.dumps((e.get("emergency") or {}), ensure_ascii=False)[:60])
        else:
            chk("v42：雲端編輯毛孩表單有緊急資訊欄位", False, "em_chip 欄位不存在（profileSchema 可能未偵測到）")
        close_modal(pg)
        # 7. family invite via UI
        link = None
        try:
            close_modal(pg); pg.locator("#account-btn").click(); pg.wait_for_timeout(400)
            pg.locator(".modal [data-action=family]").first.click(); pg.wait_for_timeout(800)
            pg.locator("[data-action=familyInvite]").first.click(); pg.wait_for_timeout(2000)
            link = pg.locator("[data-invite-link]").input_value()
        except Exception as ex: link = None; inv_err = str(ex)[:80]
        chk("A 從 UI 建立家人邀請連結", bool(link and "#join=" in link), "" if link else "邀請按鈕或連結找不到")
        close_modal(pg)
        # 8. sign out
        pg.locator("#account-btn").click(); pg.wait_for_timeout(400)
        pg.locator(".modal [data-action=logout]").first.click(); pg.wait_for_timeout(400)
        pg.locator("[data-action=confirmLogout]").first.click(); pg.wait_for_timeout(2500)
        t = text(pg)
        chk("登出後畫面清掉 A 的毛孩與紀錄", CLOUD_PET not in t and HEALTH_NOTE not in t)
        chk("登出後回到本機資料（本機試用毛孩回來）", GUEST_PET in t and "資料只存在這支手機" in t)
        chk("登出後清掉 Supabase 登入狀態", pg.evaluate("(k)=>localStorage.getItem(k)", SKEY) is None)
        mark = len(reqs)
        # 9. sign in B on same device
        pg.evaluate("([k,v])=>localStorage.setItem(k,v)", [SKEY, json.dumps(sb)])
        pg.goto(BASE); pg.reload(); wait_cloud(pg); pg.wait_for_timeout(1500)
        t = text(pg)
        chk("B 登入後看不到 A 的毛孩與紀錄", CLOUD_PET not in t and HEALTH_NOTE not in t and DIARY_NOTE not in t)
        chk("B 登入後看不到本機試用毛孩", GUEST_PET not in t)
        leak = [u for u in reqs[mark:] if obj in u or (obj.split("/")[-1] in u and "storage" in u)]
        chk("切換到 B 後沒有再請求 A 的照片", leak == [], str(len(leak)))
        chk("B 用 API 也讀不到 A 的照片紀錄", rows(tb, f"media_assets?select=id&pet_id=eq.{pid}") == [])
        # 10. B joins via invite link
        if link:
            code = link.split("#join=")[1]
            pg.goto(BASE + "#join=" + code); pg.reload(); wait_cloud(pg); pg.wait_for_timeout(1500)
            if pg.locator("form[data-form=familyJoin]").count():
                pg.locator("form[data-form=familyJoin] [name=display_name]").fill("E2E家人")
                pg.locator("form[data-form=familyJoin] button[type=submit], form[data-form=familyJoin] button:not([type=button])").first.click(); pg.wait_for_timeout(3500)
            mem = rows(tb, f"pet_members?select=pet_id,member_id&pet_id=eq.{pid}")
            chk("B 從邀請連結加入 A 的毛孩", bool(mem) and mem[0]["member_id"] == ub, str(mem and len(mem)))
            chk("B 加入後畫面看得到共享毛孩", CLOUD_PET in text(pg))
            r = requests.post(URL + "/rest/v1/health_records", headers=H(tb, REP), json={"pet_id": pid, "owner_id": ua, "kind": "other", "occurred_on": "2026-11-28", "note": "E2E 家人預設不能新增"}, timeout=20)
            chk("家人預設只能看：B 不能替共享毛孩新增健康紀錄", r.status_code in (400, 401, 403, 409), str(r.status_code))
            # quota: shared pet counts toward B's 2-pet limit
            r1 = requests.post(URL + "/rest/v1/pets", headers=H(tb, REP), json={"owner_id": ub, "name": "E2E-B自己的貓" + TAG, "species": "cat", "joined_on": "2026-11-28"}, timeout=20)
            if r1.status_code == 201: b_pets.append(r1.json()[0]["id"])
            r2 = requests.post(URL + "/rest/v1/pets", headers=H(tb, REP), json={"owner_id": ub, "name": "E2E-B第二隻" + TAG, "species": "cat", "joined_on": "2026-11-28"}, timeout=20)
            if r2.status_code == 201: b_pets.append(r2.json()[0]["id"])
            chk("額度：B 有 1 隻共享＋1 隻自己的，第 3 隻被擋", r1.status_code == 201 and r2.status_code != 201, f"{r1.status_code}/{r2.status_code}")
        chk("整段流程沒有頁面錯誤", errs == [], "; ".join(errs)[:120])
        br.close()
finally:
    if pid:
        lst = requests.post(f"{URL}/storage/v1/object/list/{BUCKET}", headers=H(ta), json={"prefix": f"{ua}/{pid}/", "limit": 100}, timeout=20)
        names = [f"{ua}/{pid}/" + o["name"] for o in (lst.json() if lst.status_code == 200 else []) if o.get("id")]
        media = rows(ta, f"media_assets?select=object_path&pet_id=eq.{pid}") or []
        paths = sorted(set(names + [m["object_path"] for m in media]))
        if paths:
            r = requests.delete(f"{URL}/storage/v1/object/{BUCKET}", headers=H(ta), json={"prefixes": paths}, timeout=20); chk("清理：刪除測試照片檔", r.status_code == 200, f"{r.status_code} n={len(paths)}")
        r = requests.delete(f"{URL}/rest/v1/pets?id=eq.{pid}", headers=H(ta, REP), timeout=20); chk("清理：刪除 A 的測試毛孩（連帶紀錄）", r.status_code == 200, str(r.status_code))
    for bid in b_pets: requests.delete(f"{URL}/rest/v1/pets?id=eq.{bid}", headers=H(tb, REP), timeout=20)
    left = {f"{k}:{t}": len(rows(tok, f"{t}?select=*") or []) for k, tok in (("a", ta), ("b", tb)) for t in ("pets", "pet_members", "pet_invites", "media_assets")}
    chk("清理後兩個帳號沒有殘留", all(v == 0 for v in left.values()), json.dumps(left))
    os.makedirs(S + "/cloud_e2e", exist_ok=True)
    json.dump([{"name": n, "ok": o, "detail": d} for n, o, d in res], open(S + "/cloud_e2e/browser_result.json", "w"), ensure_ascii=False, indent=1)
    srv.shutdown()
print(f"TOTAL {sum(o for _, o, _ in res)}/{len(res)}")
