# v43 cloud check (test accounts + fake data only, cleans up after itself).
# Usage: python tests/cloud/test_family_quota.py <dir containing e2e_accounts.json>
import json, sys, uuid, datetime, hashlib, secrets, requests
S=sys.argv[1]; URL="https://hxcupkvuadxtdhmfrhbh.supabase.co"; KEY="sb_publishable_9C_c4m7ppq8eDuZQcEBN4Q_nIDBW_yG"
acc=json.load(open(S+"/e2e_accounts.json")); res=[]
def chk(n, ok, d=""): res.append(ok); print(("PASS " if ok else "FAIL ")+n+(" | "+d if d else ""))
def login(a):
    r=requests.post(URL+"/auth/v1/token?grant_type=password",headers={"apikey":KEY},json={"email":a["email"],"password":a["password"]},timeout=20)
    if r.status_code!=200: print("LOGIN_FAIL", r.status_code); sys.exit(2)
    j=r.json(); return j["access_token"], j["user"]["id"]
ta,ua=login(acc["a"]); tb,ub=login(acc["b"])
H=lambda t,x={}: {"apikey":KEY,"Authorization":"Bearer "+t,"Content-Type":"application/json",**x}
REP={"Prefer":"return=representation"}; today=datetime.date.today().isoformat()
def get(t,tbl,q): r=requests.get(f"{URL}/rest/v1/{tbl}?{q}",headers=H(t),timeout=20); return r.json() if r.status_code==200 else []
def newpet(t,u,pid,name): return requests.post(URL+"/rest/v1/pets",headers=H(t,REP),json={"id":pid,"owner_id":u,"name":name,"species":"dog","joined_on":today},timeout=20)
base_b=len(get(tb,"pets","select=id&owner_id=eq."+ub))+len(get(tb,"pet_members","select=pet_id&member_id=eq."+ub))
chk("B 帳號一開始沒有任何毛孩（含共享），測試才準確", base_b==0, str(base_b))
if base_b: sys.exit(1)
pa=str(uuid.uuid4()); pb=str(uuid.uuid4()); pb2=str(uuid.uuid4())
try:
    chk("A 新增假毛孩", newpet(ta,ua,pa,"E2E家人測試狗").status_code==201)
    code=secrets.token_urlsafe(24); h=hashlib.sha256(code.encode()).hexdigest()
    r=requests.post(URL+"/rest/v1/pet_invites",headers=H(ta,REP),json={"pet_id":pa,"owner_id":ua,"code_hash":h,"expires_at":(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).isoformat()},timeout=20)
    chk("A 建立邀請", r.status_code==201, str(r.status_code))
    r=requests.post(URL+"/rest/v1/rpc/pawdays_accept_invite",headers=H(tb),json={"invite_code":code,"member_name":"測試家人"},timeout=20)
    chk("B 接受邀請", r.status_code==200 and r.json()==pa, str(r.status_code))
    chk("B 看得到共享毛孩", len(get(tb,"pets","select=id&id=eq."+pa))==1)
    ev=get(ta,"pet_member_events","select=kind,member_id&pet_id=eq."+pa)
    chk("A 看得到「加入」異動紀錄", any(e["kind"]=="joined" and e["member_id"]==ub for e in ev), str(len(ev)))
    chk("B 不能直接寫異動紀錄", requests.post(URL+"/rest/v1/pet_member_events",headers=H(tb),json={"pet_id":pa,"owner_id":ua,"member_id":ub,"kind":"joined"},timeout=20).status_code in (401,403))
    chk("B 不能呼叫 pawdays_pet_count", requests.post(URL+"/rest/v1/rpc/pawdays_pet_count",headers=H(tb),json={"u":ub},timeout=20).status_code in (401,403,404))
    chk("B（已有 1 隻共享）可以再建 1 隻自己的", newpet(tb,ub,pb,"E2E B的狗").status_code==201)
    r=newpet(tb,ub,pb2,"E2E 第三隻")
    chk("B 第 3 隻（自己的＋共享）被拒絕", r.status_code>=400 and "pet quota" in r.text, str(r.status_code))
finally:
    requests.delete(f"{URL}/rest/v1/pets?id=in.({pb},{pb2})",headers=H(tb),timeout=20)
    requests.delete(f"{URL}/rest/v1/pet_members?pet_id=eq.{pa}&member_id=eq.{ub}",headers=H(tb),timeout=20)
    ev=get(ta,"pet_member_events","select=kind&pet_id=eq."+pa)
    chk("B 退出後 A 看到「退出」紀錄", any(e["kind"]=="left" for e in ev))
    r=requests.delete(f"{URL}/rest/v1/pets?id=eq.{pa}",headers=H(ta,REP),timeout=20)
    chk("清理：A 刪除測試毛孩（邀請、異動紀錄連帶刪除）", r.status_code==200 and len(r.json())==1)
    left=len(get(tb,"pets","select=id&owner_id=eq."+ub))+len(get(ta,"pets","select=id&id=eq."+pa))
    chk("清理後沒有殘留", left==0, str(left))
print(f"TOTAL {sum(res)}/{len(res)}")
