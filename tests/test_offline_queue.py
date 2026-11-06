"""PD-20-02 draft: offline-queue.js with *real* IndexedDB — survives reload, account isolation,
fixed op ids on retry, ordered flush, conflicts block only the same record, nothing silently dropped."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,shutil,tempfile
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
A='aaaaaaaa-0000-4000-8000-00000000000a';B='bbbbbbbb-0000-4000-8000-00000000000b'
R1='11111111-0000-4000-8000-000000000001';R2='11111111-0000-4000-8000-000000000002';R3='11111111-0000-4000-8000-000000000003'
class Q(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
with tempfile.TemporaryDirectory() as td:
 t=Path(td);shutil.copy(ROOT/'offline-queue.js',t/'offline-queue.js')
 (t/'index.html').write_text('<!doctype html><meta charset="utf-8"><script src="offline-queue.js"></script>',encoding='utf-8')
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Q,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{srv.server_address[1]}/index.html'
 with sync_playwright() as pw:
  b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
  ctx=b.new_context();p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);ev=p.evaluate
  Qs='window.PawDaysOfflineQueue'
  def rejects(js):
   return ev(f"async()=>{{try{{await ({js});return null}}catch(e){{return String(e.message)}}}}")
  # Validation
  assert rejects(f"{Qs}.enqueue('not-a-uuid',{{table:'diary_entries',op:'insert',row:{{id:'{R1}'}}}})")
  assert '不支援' in rejects(f"{Qs}.enqueue('{A}',{{table:'pets',op:'insert',row:{{id:'{R1}'}}}})")
  assert '固定的紀錄 ID' in rejects(f"{Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row:{{note:'x'}}}})")
  assert '最後看到' in rejects(f"{Qs}.enqueue('{A}',{{table:'diary_entries',op:'update',row:{{id:'{R1}'}}}})")
  assert '帳號欄位' in rejects(f"{Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row:{{id:'{R1}',owner_id:'{B}'}}}})")
  print('ok   invalid operations rejected before storage')
  # UTF-8 bytes, not JavaScript UTF-16 characters: Chinese text can exceed the actual 20 KB cap.
  assert '過大' in rejects(f"{Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row:{{id:'{R1}',note:'貓'.repeat(7000)}}}})")
  assert '過大' in rejects(f"{Qs}.enqueue('{A}',{{table:'diary_entries',op:'update',row:{{id:'{R1}',note:'ok'}},base:{{id:'{R1}',note:'貓'.repeat(7000)}}}})")
  assert '無法安全序列化' in rejects(f"(()=>{{const row={{id:'{R1}'}};row.self=row;return {Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row}})}})()")
  assert '有效的帳號' in rejects(f"{Qs}.enqueue('bad-owner',{{table:'diary_entries',op:'insert',row:{{id:'{R1}'}}}})")
  assert ev(f"async()=>(await {Qs}.list('{A}')).length")==0
  within=ev(f"async()=>{Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row:{{id:'{R1}',note:'貓'.repeat(6000)}}}})")
  assert ev(f"async()=>(await {Qs}.list('{A}')).length")==1
  assert ev(f"async()=>{Qs}.discard('{A}','{within}')") is True
  assert ev(f"async()=>(await {Qs}.list('{A}')).length")==0
  print('ok   UTF-8 bounds, malformed snapshot, account checks, valid Chinese entry')

  ids=ev(f"""async()=>[await {Qs}.enqueue('{A}',{{table:'diary_entries',op:'insert',row:{{id:'{R1}',note:'一'}}}}),
   await {Qs}.enqueue('{A}',{{table:'diary_entries',op:'update',row:{{id:'{R1}',note:'二'}},base:{{id:'{R1}',note:'一'}}}}),
   await {Qs}.enqueue('{A}',{{table:'health_observations',op:'insert',row:{{id:'{R2}',kind:'stool'}}}}),
   await {Qs}.enqueue('{B}',{{table:'diary_entries',op:'insert',row:{{id:'{R3}',note:'B的'}}}})]""")
  assert len(set(ids))==4
  p.reload();ev=p.evaluate
  la=ev(f"async()=>(await {Qs}.list('{A}')).map(o=>[o.op_id,o.table,o.state])");lb=ev(f"async()=>(await {Qs}.list('{B}')).map(o=>o.op_id)")
  assert [x[0] for x in la]==ids[:3] and lb==[ids[3]],(la,lb)
  print('ok   queue survives reload, keeps order, isolated per account')
  # Network failure: stop at first op, keep everything, same op id on retry.
  ev("window.__sent=[];window.__mode='down';window.__send=async(o)=>{__sent.push(o.op_id);if(__mode==='down')throw Error('offline');if(__mode==='conflictR1'&&o.row.id==='"+R1+"'&&o.op==='insert')return {status:'conflict',reason:'id_exists'};return {status:'applied'}};0")
  r=ev(f"async()=>{Qs}.flush('{A}',__send,()=>true)")
  assert r['stopped']=='network' and r['remaining']==3 and ev('__sent')==[ids[0]],r
  att=ev(f"async()=>(await {Qs}.list('{A}'))[0]")
  assert att['attempts']==1 and att['last_error']=='offline' and att['op_id']==ids[0]
  ev("__sent=[];__mode='down'");ev(f"async()=>{Qs}.flush('{A}',__send,()=>true)")
  assert ev('__sent')==[ids[0]],'retry reuses the same op id'
  print('ok   offline flush stops in place; retries reuse the original op id')
  # Account switched mid-flush: stop immediately.
  ev("__sent=[];__mode='up'")
  r=ev(f"async()=>{Qs}.flush('{A}',__send,()=>false)")
  assert r['stopped']=='account_changed' and ev('__sent')==[] and r['remaining']==3
  print('ok   flush refuses to send when the logged-in account changed')
  # Conflict on R1 insert blocks the later R1 update but not the R2 observation.
  ev("__sent=[];__mode='conflictR1'")
  r=ev(f"async()=>{Qs}.flush('{A}',__send,()=>true)")
  assert r['conflicts']==1 and r['blocked']==1 and r['applied']==1 and r['remaining']==2,r
  assert ev('__sent')==[ids[0],ids[2]],ev('__sent')
  c=ev(f"async()=>{Qs}.count('{A}')");assert c=={'pending':1,'conflict':1,'total':2},c
  print('ok   conflict keeps the op, blocks only later ops on the same record')
  # Bad server response stops without losing data.
  ev("__sent=[];window.__send2=async()=>({weird:true});0")
  assert ev(f"async()=>{Qs}.discard('{A}','{ids[0]}')") is True
  r=ev(f"async()=>{Qs}.flush('{A}',__send2,()=>true)");assert r['stopped']=='bad_response' and r['remaining']==1,r
  print('ok   user discard removes only that op; malformed response keeps data')
  # B untouched throughout; explicit clear only affects B.
  assert ev(f"async()=>(await {Qs}.list('{B}')).length")==1
  ev(f"async()=>{Qs}.clearAccount('{B}')")
  assert ev(f"async()=>(await {Qs}.list('{B}')).length")==0 and ev(f"async()=>(await {Qs}.list('{A}')).length")==1
  print('ok   clearing one account never touches another')
  assert not errors,errors
  b.close()
 srv.shutdown()
print('PASS offline queue draft: persistent, per-account, fixed op ids, ordered flush with conflict isolation')
