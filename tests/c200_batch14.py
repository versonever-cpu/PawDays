"""C200 batch 14 (069-072): 緊急與走失 — 「撥打」 tel: links for the saved clinic and contact phones, and a distinct icon per row
(they were five identical 🆘). Fake data only. 390/320px, light/dark, Chinese and English. Simulated in Chromium; no call is placed."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
INFO="[...document.querySelectorAll('.modal .entry')].map(e=>[e.dataset.pdEm||'',e.querySelector('.pd-ic')?.dataset.ic||'',e.querySelector('a[href^=\"tel:\"]')?.getAttribute('href')||''])"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      p.evaluate("handleAction('emergencySheet')");p.wait_for_timeout(400)
      info=p.evaluate(INFO)
      ok(info==[['chip','id',''],['clinic','hospital',''],['clinic_phone','phone','tel:0200000000'],['contact_name','heart',''],['contact_phone','phone','tel:0900000000']],f'{tag} 069/070 icons and tel links {info}')
      lab=p.evaluate("[...document.querySelectorAll('.modal a.pd-tel')].map(a=>a.textContent+'|'+a.getAttribute('aria-label'))")
      ok(lab==['撥打|撥打醫院電話 02-0000-0000','撥打|撥打聯絡人電話 0900-000-000'],f'{tag} 069 labels {lab}')
      sz=p.evaluate("[...document.querySelectorAll('.modal a.pd-tel')].map(a=>{const r=a.getBoundingClientRect();return r.width>=44&&r.height>=44})")
      ok(sz==[True,True],f'{tag} 069 44px targets')
      h.layout(p,f'{tag} 070 sheet');h.close(p)
      # 071 reopening does not duplicate; odd phone text and allergy row
      p.evaluate("(()=>{const pet=currentPet();pet.profile_details.emergency.clinic_phone='(02) 1234-5678 #9';pet.profile_details.emergency.contact_phone='--';pet.allergies='假過敏';saveGuest();render()})()")
      for _ in range(2):
        p.evaluate("handleAction('emergencySheet')");p.wait_for_timeout(300)
        info=p.evaluate(INFO)
      ok(p.locator('.modal a.pd-tel').count()==1 and info[2][2]=='tel:0212345678#9',f'{tag} 071 one link, cleaned number; junk number gets no link {info}')
      ok(any(x[1]=='warn' for x in info),f'{tag} 071 allergy row keeps its warning icon')
      h.close(p)
      # 072 English
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.evaluate("handleAction('emergencySheet')");p.wait_for_timeout(300)
      lab=p.evaluate("[...document.querySelectorAll('.modal a.pd-tel')].map(a=>a.textContent+'|'+a.getAttribute('aria-label'))")
      ok(lab==['Call|Call Clinic phone (02) 1234-5678 #9'],f'{tag} 072 English {lab}')
      ok([x[1] for x in p.evaluate(INFO)][:5]==['id','hospital','phone','heart','phone'],f'{tag} 072 English icons')
      h.layout(p,f'{tag} 072 English sheet');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 14:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
