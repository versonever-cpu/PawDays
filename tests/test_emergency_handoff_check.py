"""Emergency / lost-pet / care-handoff completeness check (4K, S-line isolated scope).
Fake data only. 390px and 320px, zh-TW. Covers: symbol-only phone/chip rejection,
lost-poster phone digit count and contact-name prefill, chip fallback between the
profile microchip and the emergency chip (card, poster, handoff), handoff clinic /
backup-contact fill from emergency info, long allergy text on the emergency card,
and no lost-poster button for a memorial pet in the emergency sheet.
"""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
fails = []

def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c:
        fails.append(msg)

SEED = """() => { const d = currentPet();
  d.allergies = '假過敏一、假過敏二、假過敏三、假過敏四、假過敏五、假過敏六、假過敏七、假過敏八、假過敏九、假過敏十、假過敏十一、假過敏十二';
  d.profile_details = {...(d.profile_details || {}),
    emergency: {chip: '900000000000001', clinic: '假動物醫院', clinic_phone: '02-0000-0000',
                contact_name: '假媽媽', contact_phone: '0900-000-000'}};
  meta.state.pets.push({id: 'eh-cat', name: '彩虹假貓', species: 'cat', joined_on: '2015-01-01',
    fund_target_minor: 0, profile_details: {stopped_on: '2026-10-01', emergency: {chip: '900000000000002'}}});
  saveGuest(); render(); }"""

for width in (390, 320):
    T = f'{width}px'
    with sync_playwright() as pw:
        b = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else \
            pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),
                               args=['--no-sandbox'])
        p = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        p.clock.set_fixed_time('2026-11-30T19:00:00+08:00')
        errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.set_content((ROOT / 'index.html').read_text())
        p.add_style_tag(content=(ROOT / 'style.css').read_text())
        p.evaluate("""() => { window.__store = {};
          Object.defineProperty(window, 'localStorage', {value: {
            getItem: k => __store[k] ?? null, setItem: (k, v) => __store[k] = String(v),
            removeItem: k => delete __store[k], key: i => Object.keys(__store)[i] ?? null,
            get length() { return Object.keys(__store).length }}});
          window.PAWDAYS_CONFIG = {}; }""")
        p.add_script_tag(content=(ROOT / 'app.js').read_text())
        p.locator('[data-action=addPet]').click()
        p.locator('[name=name]').fill('假犬阿福')
        p.locator('form[data-form=pet] button:not([type=button])').click()
        p.wait_for_function('meta.state.pets.length === 1')
        p.evaluate(SEED)
        p.wait_for_timeout(150)

        r = p.evaluate("""async () => {
          const out = {};
          const t = fn => { try { fn(); return 'OK' } catch (e) { return 'ERR' } };
          out.symbolPhone = t(() => validateEmergency({contact_phone: '------'}));
          out.symbolClinicPhone = t(() => validateEmergency({clinic_phone: '++++'}));
          out.symbolChip = t(() => validateEmergency({chip: '---'}));
          out.goodEmergency = t(() => validateEmergency({chip: '900-1', contact_phone: '0900-000-000'}));
          out.lostSymbolPhone = t(() => lostPosterValues({lost_on: '2026-11-30', lost_place: '假公園', lost_phone: '------'}));
          out.lostShortDigits = t(() => lostPosterValues({lost_on: '2026-11-30', lost_place: '假公園', lost_phone: '09-12'}));
          out.lostGoodPhone = t(() => lostPosterValues({lost_on: '2026-11-30', lost_place: '假公園', lost_phone: '0900-000-000'}));
          await handleAction('lostPoster'); await new Promise(r => setTimeout(r, 200));
          out.prefillPhone = document.querySelector('[name=lost_phone]')?.value;
          out.prefillName = document.querySelector('[name=lost_name]')?.value;
          out.lostOver = document.documentElement.scrollWidth > innerWidth;
          close && close();
          await handleAction('careHandoff'); await new Promise(r => setTimeout(r, 300));
          out.handoff = document.querySelector('#care-handoff-text')?.value || '';
          out.handoffOver = document.documentElement.scrollWidth > innerWidth;
          close && close();
          // chip only in profile microchip_no: emergency card and poster must still show it
          const d = currentPet();
          d.microchip_no = '111111111111111';
          d.profile_details = {...d.profile_details, emergency: {...d.profile_details.emergency, chip: ''}};
          window.__drawn = [];
          const of = CanvasRenderingContext2D.prototype.fillText;
          CanvasRenderingContext2D.prototype.fillText = function (txt, x, y) { __drawn.push(String(txt)); return of.call(this, txt, x, y) };
          await handleAction('emergencyCard'); await new Promise(r => setTimeout(r, 600));
          out.cardDrawn = [...__drawn]; __drawn = [];
          close && close();
          await handleAction('lostPoster'); await new Promise(r => setTimeout(r, 200));
          document.querySelector('[name=lost_place]').value = '假公園';
          document.querySelector('form[data-form=lostPoster]').requestSubmit();
          await new Promise(r => setTimeout(r, 800));
          CanvasRenderingContext2D.prototype.fillText = of;
          out.posterDrawn = [...__drawn];
          out.posterOver = document.documentElement.scrollWidth > innerWidth;
          close && close();
          // clinic pairing: visit clinic and emergency clinic never cross-fill
          d.profile_details = {...d.profile_details, emergency: {...d.profile_details.emergency,
            clinic: '乙假醫院', clinic_phone: '02-1111-1111'}};
          meta.state.health_records.push({id: 'eh-visit', pet_id: d.id, kind: 'visit',
            occurred_on: '2026-11-29', clinic_name: '甲假醫院', clinic_phone: '', note: '假看診'});
          await handleAction('careHandoff'); await new Promise(r => setTimeout(r, 300));
          out.cellA = document.querySelector('#care-handoff-text')?.value || '';
          close && close();
          const visit = meta.state.health_records.find(h => h.id === 'eh-visit');
          visit.clinic_name = ''; visit.clinic_phone = '02-2222-2222';
          await handleAction('careHandoff'); await new Promise(r => setTimeout(r, 300));
          out.cellB = document.querySelector('#care-handoff-text')?.value || '';
          close && close();
          // profile microchip only: poster chip toggle must appear and work
          await handleAction('lostPoster'); await new Promise(r => setTimeout(r, 200));
          const chipToggle = document.querySelector('[data-b20-chip]');
          out.chipToggle = !!chipToggle;
          if (chipToggle && chipToggle.checked) chipToggle.click();
          document.querySelector('[name=lost_place]').value = '假公園';
          window.__drawn = [];
          CanvasRenderingContext2D.prototype.fillText = function (txt, x, y) { __drawn.push(String(txt)); return of.call(this, txt, x, y) };
          document.querySelector('form[data-form=lostPoster]').requestSubmit();
          await new Promise(r => setTimeout(r, 800));
          CanvasRenderingContext2D.prototype.fillText = of;
          out.posterNoChip = [...__drawn];
          close && close();
          // memorial pet: emergency sheet has no lost-poster button
          meta.currentPet = 'eh-cat'; render();
          await handleAction('emergencySheet'); await new Promise(r => setTimeout(r, 200));
          out.memorialPosterBtn = document.querySelectorAll('.modal [data-action=lostPoster]').length;
          out.sheetOver = document.documentElement.scrollWidth > innerWidth;
          return out; }""")

        ok(r['symbolPhone'] == 'ERR' and r['symbolClinicPhone'] == 'ERR',
           f"{T} symbol-only emergency phones are rejected")
        ok(r['symbolChip'] == 'ERR' and r['goodEmergency'] == 'OK',
           f"{T} symbol-only chip rejected, normal emergency info accepted")
        ok(r['lostSymbolPhone'] == 'ERR' and r['lostShortDigits'] == 'ERR' and r['lostGoodPhone'] == 'OK',
           f"{T} lost-poster phone needs at least 6 digits")
        ok(r['prefillPhone'] == '0900-000-000' and r['prefillName'] == '假媽媽',
           f"{T} lost-poster form prefills contact phone and name {r['prefillName']!r}")
        ok('900000000000001' in r['handoff'] and '假媽媽 0900-000-000' in r['handoff']
           and '假動物醫院 02-0000-0000' in r['handoff'],
           f"{T} handoff card carries chip, backup contact and clinic from emergency info")
        ok('111111111111111' in r['cardDrawn'],
           f"{T} emergency card falls back to the profile microchip {r['cardDrawn']}")
        ok(any('假過敏十一' in x or '假過敏十二' in x for x in r['cardDrawn']),
           f"{T} long allergy text reaches the third line on the emergency card")
        ok(any('111111111111111' in x for x in r['posterDrawn']),
           f"{T} lost poster falls back to the profile microchip {r['posterDrawn']}")
        ok('甲假醫院 （電話未填）' in r['cellA'] and '緊急資訊：乙假醫院 02-1111-1111' in r['cellA']
           and '甲假醫院 02-1111-1111' not in r['cellA'],
           f"{T} cell A: visit clinic name only, emergency clinic listed separately {r['cellA']!r}")
        ok('（診所名稱未填） 02-2222-2222' in r['cellB'] and '緊急資訊：乙假醫院 02-1111-1111' in r['cellB']
           and '乙假醫院 02-2222-2222' not in r['cellB'],
           f"{T} cell B: visit clinic phone only, no cross-pairing {r['cellB']!r}")
        ok(r['chipToggle'] and not any('111111111111111' in x for x in r['posterNoChip']),
           f"{T} cell 3: profile-only microchip shows poster toggle and can be hidden {r['posterNoChip']}")
        ok(r['memorialPosterBtn'] == 0,
           f"{T} memorial pet emergency sheet has no lost-poster button")
        ok(not any([r['lostOver'], r['handoffOver'], r['posterOver'], r['sheetOver']]),
           f"{T} no sideways scroll on lost form, handoff, poster, emergency sheet")
        ok(not errs, f"{T} no page errors {errs}")
        b.close()

print('emergency/handoff check:', 'FAIL ' + str(len(fails)) if fails else 'PASS')
raise SystemExit(1 if fails else 0)
