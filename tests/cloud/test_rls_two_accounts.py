# Usage: python tests/cloud/test_rls_two_accounts.py <dir containing e2e_accounts.json>  (account file is never committed)
import json, sys, uuid, datetime, requests, struct, zlib
S=sys.argv[1]; URL="https://hxcupkvuadxtdhmfrhbh.supabase.co"; KEY="sb_publishable_9C_c4m7ppq8eDuZQcEBN4Q_nIDBW_yG"
acc=json.load(open(S+"/e2e_accounts.json")); BUCKET="pawdays-private"
res=[]
def chk(name, ok, detail=""): res.append((name, bool(ok), detail)); print(("PASS " if ok else "FAIL ")+name+(" | "+detail if detail else ""))
def login(a):
    r=requests.post(URL+"/auth/v1/token?grant_type=password",headers={"apikey":KEY},json={"email":a["email"],"password":a["password"]},timeout=20)
    if r.status_code!=200: print("LOGIN_FAIL", a["email"].split("@")[0], r.status_code, r.json().get("error_code") or r.json().get("msg")); sys.exit(2)
    j=r.json(); return j["access_token"], j["user"]["id"]
ta,ua=login(acc["a"]); tb,ub=login(acc["b"])
chk("兩個測試帳號都能登入、user id 不同", ua!=ub)
H=lambda t,extra={}: {"apikey":KEY,"Authorization":"Bearer "+t,"Content-Type":"application/json",**extra}
REP={"Prefer":"return=representation"}
pid=str(uuid.uuid4()); hid=str(uuid.uuid4()); mid=str(uuid.uuid4()); path=f"{ua}/{pid}/{mid}.png"
def png():
    raw=b"\x00\xff\x00\x00"; c=lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+c(b"IHDR",struct.pack(">IIBBBBB",1,1,8,2,0,0,0))+c(b"IDAT",zlib.compress(raw))+c(b"IEND",b"")
img=png(); today=datetime.date.today().isoformat()
created=[]
try:
    r=requests.post(URL+"/rest/v1/pets",headers=H(ta,REP),json={"id":pid,"owner_id":ua,"name":"E2E假毛孩","species":"cat","joined_on":today},timeout=20)
    chk("A 新增假毛孩", r.status_code==201, str(r.status_code)); created.append("pet")
    r=requests.post(URL+"/rest/v1/health_records",headers=H(ta,REP),json={"id":hid,"pet_id":pid,"owner_id":ua,"kind":"other","occurred_on":today,"note":"E2E 假紀錄"},timeout=20)
    chk("A 新增假健康紀錄", r.status_code==201, str(r.status_code))
    r=requests.post(f"{URL}/storage/v1/object/{BUCKET}/{path}",headers={"apikey":KEY,"Authorization":"Bearer "+ta,"Content-Type":"image/png","x-upsert":"false"},data=img,timeout=20)
    chk("A 上傳假照片到私人 bucket", r.status_code in (200,201), str(r.status_code)); created.append("obj")
    r=requests.post(URL+"/rest/v1/media_assets",headers=H(ta,REP),json={"id":mid,"pet_id":pid,"owner_id":ua,"object_path":path,"mime_type":"image/png","size_bytes":len(img)},timeout=20)
    chk("A 新增照片紀錄", r.status_code==201, str(r.status_code))
    # A reads own
    for t,q in [("pets",f"id=eq.{pid}"),("health_records",f"id=eq.{hid}"),("media_assets",f"id=eq.{mid}")]:
        r=requests.get(f"{URL}/rest/v1/{t}?select=id&{q}",headers=H(ta),timeout=20); chk(f"A 讀得到自己的 {t}", r.status_code==200 and len(r.json())==1)
    r=requests.post(f"{URL}/storage/v1/object/sign/{BUCKET}/{path}",headers=H(ta),json={"expiresIn":60},timeout=20)
    su=r.json().get("signedURL") if r.status_code==200 else None
    ok=bool(su) and requests.get(URL+"/storage/v1"+su,timeout=20).content==img
    chk("A 用簽名網址取回自己的照片（內容一致）", ok, str(r.status_code))
    # B attacks
    for t,q in [("pets",f"id=eq.{pid}"),("health_records",f"id=eq.{hid}"),("media_assets",f"id=eq.{mid}")]:
        r=requests.get(f"{URL}/rest/v1/{t}?select=*&{q}",headers=H(tb),timeout=20); chk(f"B 讀不到 A 的 {t}", r.status_code==200 and r.json()==[], f"{r.status_code} n={len(r.json()) if r.status_code==200 else '-'}")
        r=requests.patch(f"{URL}/rest/v1/{t}?{q}",headers=H(tb,REP),json={"name":"hacked"} if t=="pets" else ({"note":"hacked"} if t=="health_records" else {"mime_type":"image/jpeg"}),timeout=20)
        chk(f"B 改不了 A 的 {t}", r.status_code in (200,204,401,403) and (r.status_code!=200 or r.json()==[]), str(r.status_code))
        r=requests.delete(f"{URL}/rest/v1/{t}?{q}",headers=H(tb,REP),timeout=20)
        chk(f"B 刪不了 A 的 {t}", r.status_code in (200,204,401,403) and (r.status_code!=200 or r.json()==[]), str(r.status_code))
    r=requests.post(URL+"/rest/v1/health_records",headers=H(tb,REP),json={"pet_id":pid,"owner_id":ua,"kind":"other","occurred_on":today,"note":"E2E 冒名"},timeout=20)
    chk("B 不能冒用 A 的 owner_id 新增紀錄", r.status_code in (401,403,409,400), str(r.status_code))
    r=requests.post(f"{URL}/storage/v1/object/list/{BUCKET}",headers=H(tb),json={"prefix":f"{ua}/{pid}/","limit":100},timeout=20)
    chk("B 列不出 A 的照片資料夾", r.status_code==200 and r.json()==[] or r.status_code in (400,403,404), f"{r.status_code}")
    r=requests.post(f"{URL}/storage/v1/object/sign/{BUCKET}/{path}",headers=H(tb),json={"expiresIn":60},timeout=20)
    chk("B 拿不到 A 照片的簽名網址", r.status_code!=200 or not r.json().get("signedURL"), str(r.status_code))
    r=requests.get(f"{URL}/storage/v1/object/authenticated/{BUCKET}/{path}",headers={"apikey":KEY,"Authorization":"Bearer "+tb},timeout=20)
    chk("B 直接下載 A 的照片被拒", r.status_code!=200 or r.content!=img, str(r.status_code))
    r=requests.get(f"{URL}/storage/v1/object/public/{BUCKET}/{path}",timeout=20)
    chk("未登入公開網址下載被拒（bucket 私人）", r.status_code!=200 or r.content!=img, str(r.status_code))
    r=requests.delete(f"{URL}/storage/v1/object/{BUCKET}",headers=H(tb),json={"prefixes":[path]},timeout=20)
    still=requests.get(f"{URL}/storage/v1/object/authenticated/{BUCKET}/{path}",headers={"apikey":KEY,"Authorization":"Bearer "+ta},timeout=20)
    chk("B 刪不掉 A 的照片檔", still.status_code==200 and still.content==img, f"del={r.status_code}")
    r=requests.get(f"{URL}/rest/v1/pets?select=name&id=eq.{pid}",headers=H(ta),timeout=20)
    chk("A 的毛孩名稱未被 B 改動", r.json()==[{"name":"E2E假毛孩"}])
    r=requests.get(f"{URL}/rest/v1/pets?select=id",headers=H("x"),timeout=20) if False else requests.get(f"{URL}/rest/v1/pets?select=id",headers={"apikey":KEY},timeout=20)
    chk("未登入讀 pets 拿不到資料", r.status_code!=200 or r.json()==[], str(r.status_code))
finally:
    if "obj" in created:
        r=requests.delete(f"{URL}/storage/v1/object/{BUCKET}",headers=H(ta),json={"prefixes":[path]},timeout=20); chk("清理：A 刪除測試照片檔", r.status_code==200 and len(r.json())==1, str(r.status_code))
    if "pet" in created:
        r=requests.delete(f"{URL}/rest/v1/pets?id=eq.{pid}",headers=H(ta,REP),timeout=20); chk("清理：A 刪除測試毛孩（連帶紀錄）", r.status_code==200 and len(r.json())==1, str(r.status_code))
        for t,q in [("health_records",f"id=eq.{hid}"),("media_assets",f"id=eq.{mid}")]:
            r=requests.get(f"{URL}/rest/v1/{t}?select=id&{q}",headers=H(ta),timeout=20); chk(f"清理後 {t} 不留殘餘", r.json()==[])
json.dump([{"name":n,"ok":o,"detail":d} for n,o,d in res],open(S+"/cloud_e2e/result.json","w"),ensure_ascii=False,indent=1)
print(f"TOTAL {sum(o for _,o,_ in res)}/{len(res)}")
