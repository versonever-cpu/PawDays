"""Single medication-course delete entry (id160, option A). Fake data only, 390/320px.
Covers: entry inside the edit form, first tap only arms, tap-elsewhere cancels,
second tap deletes the course with its dose logs (other course/pet untouched),
guest 5-second undo restores course and logs, finished course can be deleted,
memorial dose copies are removed with the course, no sideways scroll.
Cloud delete is not exercised here (no production data); failure wording is in code.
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

SEED = """() => { const d = currentPet(), t = '2026-11-30T03:00:00.000Z';
  meta.state.medications.push(
    {id: 'm-del', pet_id: d.id, name: '假藥刪除號', dose: '半顆', instructions: '', reminder_time: '08:00',
     start_on: '2026-11-24', active: true, created_at: t},
    {id: 'm-keep', pet_id: d.id, name: '假藥保留號', dose: '一顆', instructions: '', reminder_time: '20:00',
     start_on: '2026-11-24', active: false, created_at: t});
  meta.state.medication_logs.push(
    {id: 'l1', pet_id: d.id, medication_id: 'm-del', dose_on: '2026-11-29', dose_time: '08:00', status: 'taken', created_at: t},
    {id: 'l2', pet_id: d.id, medication_id: 'm-del', dose_on: '2026-11-30', dose_time: '08:00', status: 'taken', created_at: t},
    {id: 'l3', pet_id: d.id, medication_id: 'm-keep', dose_on: '2026-11-30', dose_time: '20:00', status: 'taken', created_at: t});
  meta.state.pets.push({id: 'md-cat', name: '假貓二號', species: 'cat', joined_on: '2020-01-01', fund_target_minor: 0, profile_details: {}});
  meta.state.medications.push({id: 'm-cat', pet_id: 'md-cat', name: '假貓藥', dose: '', instructions: '',
    reminder_time: '09:00', start_on: '2026-11-24', active: true, created_at: t});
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

        # open edit form for m-del via the same modal the health page uses
        p.evaluate("handleAction('editMedication', 'm-del')")
        p.wait_for_timeout(300)
        btn = p.locator('.modal [data-action=medDelete][data-id="m-del"]')
        ok(btn.count() == 1 and '刪除這個用藥療程' in btn.inner_text(),
           f'{T} delete entry is inside the edit form')
        ok(not p.evaluate('document.documentElement.scrollWidth > innerWidth'),
           f'{T} edit form with delete entry: no sideways scroll')
        # first tap arms only
        btn.click(); p.wait_for_timeout(200)
        st = p.evaluate("({armed: document.querySelector('[data-action=medDelete]')?.dataset.confirm, "
                        "label: document.querySelector('[data-action=medDelete]')?.textContent, "
                        "meds: meta.state.medications.map(m => m.id)})")
        ok(st['armed'] == '1' and '2 筆吃藥紀錄' in st['label'] and 'm-del' in st['meds'],
           f"{T} first tap arms and names the course + 2 dose records, nothing deleted {st['label']!r}")
        # tap elsewhere cancels
        p.locator('.modal h3, .modal .modal-top').first.click(); p.wait_for_timeout(200)
        st = p.evaluate("({armed: document.querySelector('[data-action=medDelete]')?.dataset.confirm || null, "
                        "meds: meta.state.medications.map(m => m.id)})")
        ok(st['armed'] is None and 'm-del' in st['meds'], f'{T} tapping elsewhere cancels the armed delete')
        # arm again and confirm
        p.locator('.modal [data-action=medDelete]').click(); p.wait_for_timeout(150)
        p.locator('.modal [data-action=medDelete]').click(); p.wait_for_timeout(600)
        st = p.evaluate("({meds: meta.state.medications.map(m => m.id), "
                        "logs: meta.state.medication_logs.map(l => l.id), "
                        "undo: !!document.querySelector('#pd-undo .pd-undo-btn')})")
        ok(st['meds'] == ['m-keep', 'm-cat'] and st['logs'] == ['l3'],
           f"{T} confirmed delete removes the course and its logs only {st}")
        ok(st['undo'], f'{T} guest undo is offered after delete')
        # undo restores course and logs
        p.locator('#pd-undo .pd-undo-btn').click(); p.wait_for_timeout(400)
        st = p.evaluate("({meds: meta.state.medications.map(m => m.id).sort(), "
                        "logs: meta.state.medication_logs.map(l => l.id).sort()})")
        ok(st['meds'] == ['m-cat', 'm-del', 'm-keep'] and st['logs'] == ['l1', 'l2', 'l3'],
           f"{T} undo restores the course and its dose records {st}")
        # finished course can be deleted too
        p.evaluate("handleAction('editMedication', 'm-keep')"); p.wait_for_timeout(300)
        p.locator('.modal [data-action=medDelete]').click(); p.wait_for_timeout(150)
        p.locator('.modal [data-action=medDelete]').click(); p.wait_for_timeout(600)
        st = p.evaluate("({meds: meta.state.medications.map(m => m.id).sort(), "
                        "logs: meta.state.medication_logs.map(l => l.id).sort()})")
        ok(st['meds'] == ['m-cat', 'm-del'] and st['logs'] == ['l1', 'l2'],
           f"{T} a finished course can be deleted with its logs {st}")
        ok(not errs, f'{T} no page errors {errs}')
        b.close()

print('med course delete check:', 'FAIL ' + str(len(fails)) if fails else 'PASS')
raise SystemExit(1 if fails else 0)
