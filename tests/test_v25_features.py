"""V2.5 end-to-end (guest mode, real service worker + IndexedDB, iPhone-sized viewport):
pet avatar, health profile, medication schedule, on-device iPhone calendar files, vet visits,
activities (walk/play), vet prep pack, care handoff card, toast placement and ZIP backup round trip.
Standard library + Playwright only (same dependencies as CI)."""
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import base64, io, json, os, re, shutil, struct, tempfile, zipfile, zlib
from playwright.sync_api import sync_playwright, expect


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()

ROOT = Path(__file__).resolve().parents[1]
TPE = timezone(timedelta(hours=8))
TODAY = datetime.now(TPE).date()
REQUESTS = []

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        REQUESTS.append(self.path)
        return super().do_GET()
    def end_headers(self):
        if self.path.split('?')[0].rsplit('/', 1)[-1] in ('', 'index.html', 'app.js', 'config.js', 'sw.js'):
            self.send_header('Cache-Control', 'no-cache, max-age=0, must-revalidate')
        super().end_headers()

def png(width, height):
    """Minimal RGB PNG (stdlib only): a two-colour image so cropping is visible."""
    line = b'\x00' + b''.join(bytes((200, 120, 90) if x < width // 2 else (60, 140, 200)) for x in range(width))
    rows = line * height
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')

def unfold(ics):
    return ics.replace('\r\n ', '')

def events(ics):
    return re.findall(r'BEGIN:VEVENT\r\n(.*?)END:VEVENT', unfold(ics), re.S)

def prop(ev, name):
    m = re.search(r'^' + name + r'[;:](.*)$', ev, re.M)
    return m.group(1).strip() if m else None

def expand(dtstart, rrule):
    """Small RFC 5545 expander for the rules PawDays emits (DAILY/WEEKLY, INTERVAL, BYDAY, COUNT/UNTIL)."""
    if not rrule:
        return [dtstart]
    r = dict(part.split('=') for part in rrule.split(';'))
    interval = int(r.get('INTERVAL', 1))
    until = datetime.strptime(r['UNTIL'], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc) if 'UNTIL' in r else None
    count = int(r['COUNT']) if 'COUNT' in r else None
    days = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU']
    out, cur = [], dtstart
    for _ in range(4000):
        ok = True
        if r['FREQ'] == 'WEEKLY' and 'BYDAY' in r:
            ok = days[cur.weekday()] in r['BYDAY'].split(',') and ((cur.date() - dtstart.date()).days // 7) % interval == 0
        if ok:
            if until and cur > until: break
            out.append(cur)
            if count and len(out) >= count: break
        cur += timedelta(days=interval if r['FREQ'] == 'DAILY' else 1)
        if until and cur > until + timedelta(days=7): break
    return out

def dtstart_of(ev):
    raw = prop(ev, 'DTSTART')
    assert raw.startswith('TZID=Asia/Taipei:'), raw
    return datetime.strptime(raw.split(':', 1)[1], '%Y%m%dT%H%M%S').replace(tzinfo=TPE)

with tempfile.TemporaryDirectory() as td:
    site = Path(td)
    for name in ['index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'manifest.webmanifest']:
        shutil.copy(ROOT / name, site / name)
    (site / 'icons').mkdir()
    for name in ('icon-192.png', 'icon-512.png', 'apple-touch-icon.png'):
        shutil.copy(ROOT / 'icons' / name, site / 'icons' / name)
    (site / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    photo = site / 'dog.png'
    photo.write_bytes(png(800, 600))
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(site)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            webkit = os.environ.get('PAWDAYS_BROWSER') == 'webkit'
            browser = pw.webkit.launch() if webkit else pw.chromium.launch(
                executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'), args=['--no-sandbox'])
            ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', service_workers='allow', accept_downloads=True)
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            state = lambda: page.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")||"{}").state')
            toast = lambda: page.locator('#toast').inner_text()
            def submit(form):
                page.locator(f'form[data-form={form}] button:not([type=button])').last.click()

            page.goto(url)
            page.wait_for_function('navigator.serviceWorker?.controller!==null', timeout=20000)
            page.reload()
            page.wait_for_function('navigator.serviceWorker?.controller!==null', timeout=20000)

            # --- create a dog; toast must be styled, above the tab bar, then disappear ---
            page.locator('[data-action=addPet]').click()
            page.locator('form[data-form=pet] [name=species]').select_option('cat')
            assert page.locator('[name=breed]').get_attribute('list') is None
            page.locator('form[data-form=pet] [name=species]').select_option('dog')
            page.locator('form[data-form=pet] [name=name]').fill('小黑')
            page.locator('form[data-form=pet] button:not([type=button])').click()
            page.wait_for_function("document.getElementById('toast').classList.contains('show')&&getComputedStyle(document.getElementById('toast')).visibility==='visible'")
            geo = page.evaluate("""() => {const t=document.getElementById('toast'),s=getComputedStyle(t),tab=document.querySelector('.tabbar').getBoundingClientRect(),r=t.getBoundingClientRect();
              return {cls:t.className,pos:s.position,vis:s.visibility,bg:s.backgroundColor,bottom:r.bottom,tabTop:tab.top,inside:r.left>=0&&r.right<=innerWidth}}""")
            assert 'toast' in geo['cls'] and geo['pos'] == 'fixed' and geo['vis'] == 'visible' and geo['bg'] != 'rgba(0, 0, 0, 0)', geo
            assert geo['bottom'] <= geo['tabTop'] and geo['inside'], geo
            page.wait_for_function("getComputedStyle(document.getElementById('toast')).visibility==='hidden'", timeout=6000)
            assert page.locator('.tabbar [data-tab=diary]').inner_text().strip().endswith('活動')  # 11/24 D: 回憶·活動

            # --- health profile + care notes on the pet ---
            page.locator('[data-action=pets]').first.click()
            page.locator('[data-action=editPet]').first.click()
            form = page.locator('form[data-form=petEdit]')
            form.locator('[name=breed]').fill('米克斯')
            if form.locator('details:has([name=sex])').get_attribute('open') is None:form.locator('details:has([name=sex]) summary').click()
            form.locator('[name=sex]').select_option('male')
            form.locator('[name=neutered]').select_option('yes')
            form.locator('[name=microchip_no]').fill('900123456789012')
            form.locator('[name=allergies]').fill('雞肉')
            form.locator('[name=care_notes]').fill('早晚各半碗乾糧，怕打雷')
            submit('petEdit')
            page.wait_for_function("document.getElementById('toast').textContent.includes('毛孩檔案已更新')")
            pet = state()['pets'][0]
            assert pet['sex'] == 'male' and pet['neutered'] is True and pet['microchip_no'] == '900123456789012' and pet['care_notes'].startswith('早晚'), pet
            page.locator('[data-action=pets]').first.click()
            page.locator('[data-action=editPet]').first.click()
            assert page.locator('form[data-form=petEdit] details:has([name=sex])').get_attribute('open') is not None  # filled → opens itself
            chip = page.locator('form[data-form=petEdit] [name=microchip_no]')
            chip.fill('12AB')
            assert chip.evaluate('e => e.validity.patternMismatch')  # the phone blocks it before saving
            page.locator('[data-action=close]').first.click()
            page.locator('[data-action=discardDraft]').click()
            assert state()['pets'][0]['microchip_no'] == '900123456789012'

            # --- avatar: pick from phone, square-cropped, survives reload, remove / pick from album ---
            page.locator('.hero [data-action=avatarMenu]').click()
            page.locator('form[data-avatar-source=library] [name=photo]').set_input_files(str(photo))
            page.locator('[data-action=avatarCropSave]').wait_for()
            assert not state()['media_assets']  # Picking a photo alone does not persist it.
            page.locator('[data-action=avatarCropSave]').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('大頭照已更新')", timeout=15000)
            page.locator('.hero img.pet-photo').wait_for()
            size = page.evaluate("(() => {const i=document.querySelector('.hero img.pet-photo');return [i.naturalWidth,i.naturalHeight]})()")
            assert size == [640, 640], size
            s = state()
            avatar_id = s['pets'][0]['avatar_media_id']
            media = [m for m in s['media_assets'] if m['id'] == avatar_id]
            assert media and media[0]['diary_id'] is None and media[0]['mime_type'] == 'image/jpeg' and media[0]['pet_id'] == s['pets'][0]['id'], s['media_assets']
            page.locator('[data-action=pets]').first.click()
            assert page.locator('.pet-card img.pet-photo').count() == 1
            page.locator('[data-action=close]').first.click()
            page.reload()
            page.locator('.hero img.pet-photo').wait_for(timeout=10000)
            page.locator('.hero [data-action=avatarMenu]').click()
            page.locator('[data-action=avatarRemove]').click()
            page.wait_for_function("!document.querySelector('.hero img.pet-photo')")
            assert state()['pets'][0]['avatar_media_id'] is None and len(state()['media_assets']) == 2
            page.locator('.hero [data-action=avatarMenu]').click()
            page.locator(f'[data-action=avatarPick][data-id="{avatar_id}"]').click()
            page.locator('[data-action=avatarCropSave]').click()
            page.locator('.hero img.pet-photo').wait_for()
            avatar_id = state()['pets'][0]['avatar_media_id']

            # --- medication: every 2 days, two times, ends in 10 days, two alarms ---
            page.locator('.tabbar [data-tab=health]').click()
            page.locator('[data-action=addMedication]').click()
            f = page.locator('form[data-form=medication]')
            f.locator('[name=name]').fill('心臟藥')
            f.locator('[name=dose]').fill('1 顆')
            f.locator('[name=reminder_time]').fill('20:00')
            f.locator('[name=time2]').fill('08:00')
            assert f.locator('[data-show-for=every_n_days]').is_hidden()
            f.locator('[name=repeat_kind]').select_option('weekly')
            assert f.locator('[data-show-for=weekly]').is_visible()
            submit('medication')
            page.wait_for_function("document.getElementById('toast').textContent.includes('請至少選一個星期')")
            f.locator('[name=repeat_kind]').select_option('every_n_days')
            assert f.locator('[data-show-for=every_n_days]').is_visible() and f.locator('[data-show-for=weekly]').is_hidden()
            f.locator('[name=repeat_interval]').fill('2')
            end_day = (TODAY + timedelta(days=10)).isoformat()
            f.locator('[name=end_on]').fill(end_day)
            f.locator('[name=alarm]').select_option('0,10')
            submit('medication')
            page.wait_for_function("document.getElementById('toast').textContent.includes('用藥已保存')")
            med = state()['medications'][0]
            assert med['dose_times'] == ['08:00', '20:00'] and med['reminder_time'] == '08:00' and med['repeat_kind'] == 'every_n_days' and med['repeat_interval'] == 2, med
            assert med['alarm_offsets'] == [0, 10] and med['start_on'] == TODAY.isoformat() and med['end_on'] == end_day, med
            body = page.locator('#screen').inner_text()
            assert '每 2 天 08:00、20:00' in body and '1 顆' in body, body

            # Each time has its own record; one dose must not mark the whole day as complete.
            slots = page.locator(f'[data-action=dose][data-id="{med["id"]}"]')
            assert slots.count() == 2
            page.locator(f'[data-action=dose][data-id="{med["id"]}"][data-slot="08:00"]').click()
            page.wait_for_function("document.querySelectorAll('[data-action=dose].done').length===1")
            logs = state()['medication_logs']
            assert len(logs) == 1 and logs[0]['dose_time'] == '08:00', logs
            page.locator('.tabbar [data-tab=home]').click()
            assert '今日待辦 1 / 2' in page.locator('.today-overview').inner_text()
            page.locator('.tabbar [data-tab=health]').click()
            page.locator(f'[data-action=dose][data-id="{med["id"]}"][data-slot="20:00"]').click()
            page.wait_for_function("document.querySelectorAll('[data-action=dose].done').length===2")
            assert sorted(l['dose_time'] for l in state()['medication_logs']) == ['08:00', '20:00']
            page.locator('[data-collapse-key="med:'+med['id']+'"] summary').click()
            page.locator(f'[data-action=dose][data-id="{med["id"]}"][data-slot="08:00"]').click()
            page.wait_for_function("document.querySelectorAll('[data-action=dose].done').length===1")
            assert [l['dose_time'] for l in state()['medication_logs']] == ['20:00']
            page.reload()
            page.locator('.tabbar [data-tab=health]').click()
            assert not page.locator('[data-action=dose][data-slot="20:00"]').is_visible()
            page.locator('[data-collapse-key="med:'+med['id']+'"] summary').click()
            assert '20:00 已吃藥' in page.locator(f'[data-action=dose][data-slot="20:00"]').inner_text() and page.locator(f'[data-action=dose][data-slot="20:00"]').get_attribute('aria-pressed')=='true'
            page.evaluate("""med => {const key='pawdays-v2-guest',d=JSON.parse(localStorage.getItem(key));
              d.state.medication_logs.push({id:'legacy-daily-log',pet_id:med.pet_id,medication_id:med.id,dose_on:med.start_on,status:'taken'});
              localStorage.setItem(key,JSON.stringify(d))}""", med)
            page.reload()
            page.locator('.tabbar [data-tab=health]').click()
            assert '未對應時段' in page.locator('#screen').inner_text()
            assert page.locator('[data-action=dose].done').count() == 1  # Legacy daily log is not every dose.

            # --- calendar: generated by the service worker on the device, never sent to the server ---
            page.locator('[data-action=medCalendar]').first.click()
            link = page.locator('a.calendar-go')
            link.wait_for(timeout=10000)
            sheet = page.locator('.modal').inner_text()
            assert '2 個時間會顯示「全部加入」' in sheet and '準時＋提前 10 分鐘' in sheet, sheet
            href = link.get_attribute('href')
            assert re.fullmatch(r'./pawdays-calendar\.ics\?key=[a-f0-9-]{36}', href) and 'download' not in (link.get_attribute('download') or '')
            before = len(REQUESTS)
            got = page.evaluate("async h => {const r=await fetch(h);return {status:r.status,type:r.headers.get('content-type'),disp:r.headers.get('content-disposition'),cache:r.headers.get('cache-control'),body:await r.text()}}", href)
            assert got['status'] == 200 and got['type'].startswith('text/calendar') and got['disp'].startswith('inline') and got['cache'] == 'no-store', got
            assert not any('pawdays-calendar' in p for p in REQUESTS[before:]), REQUESTS[before:]
            ics = got['body']
            assert '\n' not in ics.replace('\r\n', '') and all(len(l.encode()) <= 75 for l in ics.split('\r\n'))
            evs = events(ics)
            assert len(evs) == 2, ics
            for ev in evs:
                assert '小黑｜心臟藥 1 顆' in prop(ev, 'SUMMARY')
                rule = prop(ev, 'RRULE')
                assert rule.startswith('FREQ=DAILY;INTERVAL=2;UNTIL=') and rule.endswith('T155959Z'), rule
                occ = expand(dtstart_of(ev), rule)
                assert len(occ) == 6 and occ[0].date() == TODAY and occ[-1].date() == TODAY + timedelta(days=10), occ
                assert re.findall(r'TRIGGER:(\S+)', ev) == ['PT0S', '-PT10M'] and ev.count('X-WR-ALARMUID') == 2, ev
            assert sorted(dtstart_of(e).strftime('%H:%M') for e in evs) == ['08:00', '20:00']
            page.locator('[data-action=close]').first.click()
            expired = page.evaluate("async h => (await fetch(h)).status", href)
            assert expired == 400, expired  # Closing the sheet revokes the private in-memory draft.
            bad = page.evaluate("async () => {const r=await fetch('./pawdays-calendar.ics?d=%40%40');return [r.status,r.headers.get('content-type'),await r.text()]}")
            assert bad[0] == 400 and bad[1].startswith('text/html') and '連結已失效' in bad[2], bad

            # weekly (Mon/Thu) starting on a day that is neither: first event moves to the first selected weekday
            page.locator('[data-action=addMedication]').click()
            f = page.locator('form[data-form=medication]')
            f.locator('[name=name]').fill('關節保健')
            f.locator('[name=reminder_time]').fill('09:15')
            f.locator('[name=repeat_kind]').select_option('weekly')
            f.locator('.chip:has(input[value="1"])').click()
            f.locator('.chip:has(input[value="4"])').click()
            start = TODAY + timedelta(days=(1 - TODAY.weekday()) % 7)  # a Tuesday
            f.locator('[name=start_on]').fill(start.isoformat())
            submit('medication')
            page.wait_for_function("document.getElementById('toast').textContent.includes('用藥已保存')")
            med2 = [m for m in state()['medications'] if m['name'] == '關節保健'][0]
            assert med2['weekdays'] == [1, 4], med2
            page.locator(f'[data-action=medCalendar][data-id="{med2["id"]}"]').click()
            href2 = page.locator('a.calendar-go').get_attribute('href')
            ev2 = events(page.evaluate("async h => (await fetch(h)).text()", href2))[0]
            assert prop(ev2, 'RRULE') == 'FREQ=WEEKLY;BYDAY=MO,TH' and dtstart_of(ev2).date() == start + timedelta(days=2), ev2
            page.locator('[data-action=close]').first.click()

            # --- vet visit with next appointment + clinic phone ---
            page.locator('[data-action=addHealth]').click()
            h = page.locator('form[data-form=health]')
            h.locator('[name=kind]').select_option('visit')
            h.locator('[name=note]').fill('心臟回診，聽診正常')
            h.locator('[name=weight_kg]').fill('8.2')
            h.locator('summary').click()
            visit_day = TODAY + timedelta(days=5)
            h.locator('[name=next_visit_date]').fill(visit_day.isoformat())
            submit('health')
            page.wait_for_function("document.getElementById('toast').textContent.includes('同時填寫日期和時間')")
            h.locator('[name=next_visit_time]').fill('14:30')
            h.locator('[name=clinic_name]').fill('好朋友動物醫院')
            h.locator('[name=clinic_phone]').fill('07-123 4567')
            submit('health')
            page.wait_for_function("document.getElementById('toast').textContent.includes('已保存')")
            card = page.locator('#screen .visit-card').first
            assert '14:30' in card.inner_text() and '好朋友動物醫院' in card.inner_text()
            assert card.locator('a[href="tel:071234567"]').count() == 1
            page.locator('.tabbar [data-tab=home]').click()
            assert page.locator('#screen .visit-card').count() == 1 and page.locator('.today-overview [data-action=dose]').count() == 2
            page.locator('#screen [data-action=calendarVisit]').click()
            vev = events(page.evaluate("async h => (await fetch(h)).text()", page.locator('a.calendar-go').get_attribute('href')))[0]
            assert dtstart_of(vev) == datetime.combine(visit_day, datetime.min.time()).replace(hour=14, minute=30, tzinfo=TPE), vev
            assert re.findall(r'TRIGGER:(\S+)', vev) == ['-P1D', '-PT2H'] and prop(vev, 'LOCATION') == '好朋友動物醫院' and prop(vev, 'RRULE') is None, vev
            page.locator('[data-action=close]').first.click()

            # --- activities: dog defaults to walk; play; manual entry; legacy rows read as walk ---
            pd_nav(page,'walk')
            assert page.locator('.segmented .on').inner_text().strip().endswith('散步')
            page.locator('.segmented [data-id=play]').click()
            page.locator('[data-action=walkToggle]').click()
            assert page.locator('.segmented [data-id=walk]').is_disabled()
            page.wait_for_timeout(1300)
            page.locator('[data-action=walkSave]').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('玩耍紀錄已保存')")
            page.locator('[data-action=addActivity]').click()
            m = page.locator('form[data-form=activityManual]')
            m.locator('[name=activity_type]').select_option('walk')
            m.locator('[name=start_time]').fill('00:00')
            m.locator('[name=minutes]').fill('30')
            m.locator('[name=note]').fill('公園一圈')
            submit('activityManual')
            page.wait_for_function("document.getElementById('toast').textContent.includes('散步紀錄已補登')")
            # a V2.4 row (no activity_type) must still read as a walk
            page.evaluate("""() => {const key='pawdays-v2-guest',d=JSON.parse(localStorage.getItem(key));d.state.walk_sessions.push({id:'legacy-walk',pet_id:d.state.pets[0].id,started_at:'2026-01-01T01:00:00.000Z',ended_at:'2026-01-01T01:10:00.000Z',duration_seconds:600,created_at:'2026-01-01T01:10:00.000Z'});localStorage.setItem(key,JSON.stringify(d))}""")
            page.reload()
            pd_nav(page,'walk')
            rows = page.locator('#screen .entry').all_inner_texts()
            assert any('玩耍' in r for r in rows) and any('散步（補登）' in r and '公園一圈' in r for r in rows) and any(r.startswith('🌳') or '散步' in r for r in rows if '2026/1/1' in r), rows
            kinds = sorted((w.get('activity_type'), w.get('entry_mode')) for w in state()['walk_sessions'] if w['id'] != 'legacy-walk')
            assert kinds == [('play', 'timer'), ('walk', 'manual')], kinds
            assert '30 分' in page.locator('.grid2').inner_text() or '31 分' in page.locator('.grid2').inner_text()

            # --- vet prep pack & care handoff pull everything together ---
            page.locator('.tabbar [data-tab=health]').click()
            page.locator('#screen [data-action=vetSummary]').last.click()
            pack = page.locator('#care-handoff-text').input_value()
            for needle in ['【看診準備包】', '狗・米克斯・公・已結紮', '晶片號碼：900123456789012', '過敏／不能吃：雞肉', '下次回診', '8.2 kg', '心臟藥｜1 顆｜每 2 天 08:00、20:00', '近 7 天已記吃藥 1/2 次', '【想問獸醫的問題】']:
                assert needle in pack, (needle, pack)
            page.locator('[data-action=shareCareText]').click()
            page.wait_for_function("/已複製|長按選取/.test(document.getElementById('toast').textContent)")
            page.locator('[data-action=close]').first.click()
            page.locator('#screen [data-action=careHandoff]').click()
            handoff = page.locator('#care-handoff-text').input_value()
            for needle in ['【毛孩照護交接卡】', '早晚各半碗乾糧，怕打雷', '好朋友動物醫院 07-123 4567', '心臟藥｜1 顆', '關節保健', '【緊急聯絡人】']:
                assert needle in handoff, (needle, handoff)
            page.locator('[data-action=close]').first.click()

            # a cat defaults to play
            page.locator('.tabbar [data-tab=home]').click()
            page.locator('[data-action=pets]').first.click()
            page.locator('.modal [data-action=addPet]').click()
            page.locator('form[data-form=pet] [name=name]').fill('咪咪')
            page.locator('form[data-form=pet] [name=species]').select_option('cat')
            page.locator('form[data-form=pet] button:not([type=button])').click()
            pd_nav(page,'walk')
            assert page.locator('.segmented .on').inner_text().strip().endswith('玩耍')
            page.locator('.tabbar [data-tab=home]').click()
            page.locator('[data-action=pets]').first.click()
            page.locator('.pet-card:has-text("小黑") [data-action=choosePet]').click()
            assert page.locator('.hero h2').inner_text() == '小黑'

            # --- full ZIP backup carries avatar + V2.5 fields; restore into an empty phone ---
            page.locator('#account-btn').click()
            page.locator('.modal [data-action=exportFull]').click()
            page.locator('a.backup-save-link').wait_for(timeout=15000)
            with page.expect_download() as dl:
                page.locator('a.backup-save-link').click()
            archive = Path(dl.value.path()).read_bytes()
            records = json.loads(zipfile.ZipFile(io.BytesIO(archive)).read('records.json'))
            saved_pet = [p for p in records['tables']['pets'] if p['name'] == '小黑'][0]
            assert saved_pet['avatar_media_id'] == avatar_id and saved_pet['care_notes'].startswith('早晚')
            page.locator('[data-action=close]').first.click()

            # tampered backup: avatar pointing at a photo that is not this pet's -> refused, nothing changed
            other = [p for p in records['tables']['pets'] if p['name'] == '咪咪'][0]
            bad_records = json.loads(json.dumps(records))
            [p for p in bad_records['tables']['pets'] if p['id'] == other['id']][0]['avatar_media_id'] = avatar_id
            # rebuild with PawDays' own ZIP writer (the reader only accepts PawDays-made archives)
            src = zipfile.ZipFile(io.BytesIO(archive))
            files = [{'name': n, 'b64': base64.b64encode(json.dumps(bad_records).encode() if n == 'records.json' else src.read(n)).decode()} for n in src.namelist()]
            rebuilt = page.evaluate("""async files => {const entries=files.map(f=>({name:f.name,data:Uint8Array.from(atob(f.b64),c=>c.charCodeAt(0))}));
              const blob=window.PawDaysBackup.zip(entries);const bytes=new Uint8Array(await blob.arrayBuffer());let s='';for(const b of bytes)s+=String.fromCharCode(b);return btoa(s)}""", files)
            tampered = site / 'tampered.zip'; tampered.write_bytes(base64.b64decode(rebuilt))
            page.locator('#account-btn').click()
            page.locator('.modal [data-action=verifyBackup]').click()
            page.locator('form[data-form=verifyBackup] [name=archive]').set_input_files(str(tampered))
            page.locator('form[data-form=verifyBackup] button[type=submit]').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('檢查失敗')")
            # WebKit can update text before the toast's visibility transition is applied.
            expect(page.locator('#toast')).to_be_visible()
            assert '大頭照與照片紀錄不一致' in toast(), toast()
            page.locator('[data-action=close]').first.click()

            good = site / 'good.zip'; good.write_bytes(archive)
            ctx2 = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
            p2 = ctx2.new_page()
            p2.on('pageerror', lambda e: errors.append('restore page: ' + str(e)))
            p2.goto(url)
            p2.locator('#account-btn').click()
            p2.locator('.modal [data-action=restoreGuest]').click()
            p2.locator('form[data-form=restoreGuest] [name=archive]').set_input_files(str(good))
            p2.locator('form[data-form=restoreGuest] [name=accept]').check()
            p2.locator('form[data-form=restoreGuest] button[type=submit]').click()
            p2.wait_for_function("document.getElementById('toast').textContent.includes('已還原')", timeout=15000)
            p2.locator('.hero img.pet-photo').wait_for(timeout=10000)
            restored = p2.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state')
            assert restored['pets'][0]['breed'] == '米克斯'
            assert [l['dose_time'] for l in restored['medication_logs'] if l.get('dose_time')] == ['20:00']
            assert any(l['id']=='legacy-daily-log' and 'dose_time' not in l for l in restored['medication_logs'])
            assert [m['dose_times'] for m in restored['medications'] if m['name'] == '心臟藥'] == [['08:00', '20:00']]
            assert any(h.get('clinic_name') == '好朋友動物醫院' for h in restored['health_records'])
            ctx2.close()
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
print('PASS: V2.5 avatar, profile, medication schedule, on-device calendar, vet visit, activities, prep pack, handoff, toast, backup')

