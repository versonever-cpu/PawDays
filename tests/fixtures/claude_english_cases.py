"""Claude English-native layer (2026-11-07), fake local data only, Chromium or WebKit.
Checks: generated block in sync; English UI has no Chinese copy on the main tabs and common sheets;
en-US dates / 12-hour times; stored data and typed text never change; switching back restores Chinese;
alert/confirm and canvas text go through the same translator."""
from pathlib import Path
import os, re, shutil, tempfile, json
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
_start = '/* BEGIN GENERATED CLAUDE ENGLISH NATIVE — edit features/english-native.js */'
_end = '/* END GENERATED CLAUDE ENGLISH NATIVE */'
_app = (ROOT / 'app.js').read_text()
_src = (ROOT / 'features' / 'english-native-strings.js').read_text().rstrip() + '\n' + (ROOT / 'features' / 'english-native.js').read_text().rstrip()
assert _app.count(_start) == 1 and _app.count(_end) == 1, 'English-native markers missing'
assert _app[_app.index(_start):_app.index(_end) + len(_end)] == _start + '\n' + _src + '\n' + _end, 'Run node scripts/sync_english_native.cjs before testing'
print('PASS English-native block in app.js matches features/english-native.js')

CJK = re.compile(r'[㐀-鿿]')
PET = '小橘<&'          # Chinese user data must survive untouched
NOTE = '今天很開心'      # equals a UI phrase on purpose: typed text must not be translated in the editor

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
td = tempfile.TemporaryDirectory(); t = Path(td.name)
for f in ['style.css', 'app.js', 'backup.js', 'sw.js', 'manifest.webmanifest']: shutil.copy(ROOT / f, t / f)
(t / 'index.html').write_text((ROOT / 'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>'))
(t / 'icons').mkdir()
for f in ['icon-192.png', 'icon-512.png', 'apple-touch-icon.png']: shutil.copy(ROOT / 'icons' / f, t / 'icons' / f)
(t / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(t))); Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='America/New_York', locale='en-US')
    # Install a native-share adapter before app startup so the real English wrapper is exercised.
    page.add_init_script("window.__englishNativeShares=[];Object.defineProperty(navigator,'share',{configurable:true,writable:true,value:async data=>{__englishNativeShares.push(data)}})")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    dialogs = []
    accept_dialogs = []  # push True to accept the next dialog instead of dismissing it
    page.on('dialog', lambda d: (dialogs.append(d.message), d.accept() if accept_dialogs and accept_dialogs.pop() else d.dismiss()))
    page.goto(url)
    page.wait_for_function("typeof meta==='object'&&typeof PawDaysEnglishNative==='object'")
    ev = page.evaluate
    zh_tab = ev("document.querySelector('.tabbar [data-tab=health] small')?.textContent||''")
    ev("""([pet,note])=>{const p={id:'11111111-1111-4111-8111-111111111111',name:pet,species:'cat',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',fund_target_minor:1000000,profile_details:{},created_at:'2024-01-01T00:00:00Z'};
      const s=meta.state;s.pets=[p];
      s.diary_entries.push({id:'dddddddd-0000-4000-8000-000000000001',pet_id:p.id,occurred_on:'2026-11-04',mood:'happy',note:note,created_at:'2026-11-04T03:00:00Z'});
      s.health_records.push({id:'aaaaaaaa-0000-4000-8000-000000000001',pet_id:p.id,kind:'vet',occurred_on:'2026-10-20',note:'假健康',created_at:'2026-10-20T03:00:00Z'});
      s.medications.push({id:'bbbbbbbb-0000-4000-8000-000000000001',pet_id:p.id,name:'假保健品',instructions:'飯後',reminder_time:'20:30',active:true,created_at:'2026-10-01T00:00:00Z'});
      s.fund_transactions.push({id:'ffffffff-0000-4000-8000-000000000001',pet_id:p.id,kind:'deposit',amount_minor:1234500,occurred_on:'2026-11-03',note:'存款',created_at:'2026-11-03T03:00:00Z'});
      s.walk_sessions.push({id:'cccccccc-0000-4000-8000-000000000001',pet_id:p.id,started_at:'2026-11-04T13:00:00Z',ended_at:'2026-11-04T13:30:00Z',duration_seconds:1800,activity_type:'walk',created_at:'2026-11-04T13:30:00Z'});
      saveGuest();meta.currentPet=p.id;meta.tab='home';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}""", [PET, NOTE])
    before = ev('JSON.stringify(meta.state)')
    user_data = [PET, NOTE, '假健康', '假保健品', '飯後', '存款']

    def visible_text():
        return ev("""()=>[document.querySelector('.topbar'),document.querySelector('#screen'),document.querySelector('.tabbar'),document.querySelector('#overlay'),...document.querySelectorAll('dialog[open]')]
          .filter(Boolean).map(r=>{const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);const out=[];let n;while((n=w.nextNode())){const el=n.parentElement;if(!el||el.closest('script,style,textarea,.locale-choices span')||!el.getClientRects().length)continue;out.push(n.nodeValue)}
          for(const el of r.querySelectorAll('[aria-label],[placeholder],[title]'))for(const a of ['aria-label','placeholder','title']){const v=el.getAttribute(a);if(v)out.push(v)}return out.join('\\n')}).join('\\n')""")

    def no_chinese(where):
        text = visible_text()
        for d in user_data:
            text = text.replace(d, '')
        left = [l for l in text.split('\n') if CJK.search(l)]
        if os.environ.get('EN_COLLECT'):
            print('MISS', where, left)
            return
        assert not left, f'{where}: Chinese UI copy left in English mode: {left[:6]}'

    for tab in ['home', 'diary', 'health', 'walk', 'fund']:
        ev("t=>{close();meta.tab=t;render()}", tab)
        no_chinese('tab ' + tab)
    for action in ['account', 'pets', 'addHealth', 'addMedication', 'fundExpense', 'emergencySheet', 'vetSummary', 'careHandoff']:
        ev("a=>{close();meta.tab='home';render();return handleAction(a)}", action)
        page.wait_for_timeout(80)
        no_chinese('sheet ' + action)
    print('PASS English UI: five tabs and eight common sheets have no Chinese copy (user data excluded)')

    ev('close()')
    page.locator('.tabbar #account-btn').click()
    page.locator('.modal [data-action=premium]').click()
    plan = page.locator('.modal').filter(has=page.locator('[data-pd-plan-table]'))
    assert plan.get_by_text('NT$120/mo · NT$1,290/yr', exact=True).is_visible()
    assert plan.get_by_role('cell', name='Up to 5 per pet', exact=True).is_visible()
    assert 'Payments are currently unavailable' in plan.locator('[data-pd-plan-soon]').inner_text()
    assert not re.search(r'lifetime|one.time purchase|founding member', plan.inner_text(), re.I)
    no_chinese('My plan')
    assert ev('JSON.stringify(meta.state)')==before
    print('PASS English plan: current prices, five people per pet and payments unavailable, with no record changes')

    ev("()=>{close();return handleAction('emergencySheet')}")
    empty_emergency = page.locator('.modal .card-note').first
    assert 'if your pet goes missing or needs urgent care' in empty_emergency.inner_text()
    fill_chip = page.locator('.modal [data-pd-fill=emergency]')
    assert fill_chip.inner_text().strip()=='Add microchip number ›'
    fill_chip.click()
    page.wait_for_function("document.activeElement?.name==='microchip_no'")
    assert ev('JSON.stringify(meta.state)')==before
    copies = [
        ('📱 資料只存在這支手機；清除瀏覽器資料會一起不見，記得定期備份',
         '📱 Your records are stored in this browser. Clearing site data removes them. Back up regularly.'),
        ('照片只存在這支手機的瀏覽器裡，清除網站資料會一起不見；做「完整備份（ZIP）」就能連照片一起存下來。',
         'These photos are stored in this browser. A full ZIP backup includes them. Clearing site data removes them from the browser.'),
        ('雲端登入暫時無法使用，可以先用本機試用。',
         'Cloud sign-in is temporarily unavailable. You can use the on-device trial in the meantime.'),
    ]
    for source, expected in copies:
        assert ev('source=>PawDaysEnglishNative.translate(source)',source)==expected
    print('PASS English backup and sign-in copy, emergency wording and focus on the microchip field without altering records')

    ev('close()')
    page.locator('#pd-fab').click()
    page.locator('.modal [data-pd-act=abnormal]').click()
    choices = page.locator('.modal [data-pd-act=abnPick]')
    assert choices.count()==7
    no_chinese('English abnormal quick log')
    page.locator('.modal [data-pd-act=abnPick][data-pd-id=liquid]').click()
    page.wait_for_function("document.querySelector('.modal input[name=st_stool][value=liquid]')?.checked===true")
    assert ev('JSON.stringify(meta.state)')==before
    ev('close()')
    page.locator('.tabbar [data-tab=health]').click()
    more_health = page.locator('#screen [data-pd-tier=health]')
    assert more_health.inner_text().startswith('More tools (') and more_health.get_attribute('aria-expanded')=='false'
    more_health.click()
    assert more_health.inner_text()=='Show fewer' and more_health.get_attribute('aria-expanded')=='true'
    more_health.click()
    page.locator('#screen [data-action=addRoutine]').filter(visible=True).first.click()
    routine = page.locator('form[data-form=routine]')
    title = routine.locator('[name=title]')
    assert title.input_value()=='', 'new routine starts with no item chosen, so no title yet'
    presets = {
        'deworm': 'Deworming', 'heartworm': 'Heartworm prevention', 'flea': 'Flea & tick prevention',
        'vaccine': 'Combo vaccine', 'rabies': 'Rabies vaccine', 'checkup': 'Checkup',
        'dental': 'Tooth brushing / dental care', 'bath': 'Bath', 'brush': 'Brushing', 'nail': 'Nail trim',
        'custom': '',
    }
    for preset, expected in presets.items():
        routine.locator(f'[data-action=routinePreset][data-id={preset}]').click()
        assert title.input_value()==expected, (preset, title.input_value())
    assert ev('JSON.stringify(meta.state)')==before
    ev('close()')
    print('PASS English routine presets prefill editable titles without changing stored records')

    # Dates, times, money read the way a US user expects.
    ev("close();meta.tab='fund';render()")
    fund = visible_text()
    assert 'NT$12,345' in fund, fund[:400]
    ev("close();meta.tab='health';render()")
    health = visible_text()
    assert re.search(r'\b8:30 PM\b', health), 'medication time not shown in 12-hour format'
    assert not re.search(r'\b20:30\b', health), [l for l in health.split('\n') if '20:30' in l]
    tr = lambda s: ev('s=>PawDaysEnglishNative.translate(s)', s)
    assert tr('最近一次就醫：2026-10-20') == 'Last vet visit: Oct 20, 2026'
    assert tr('下次 11/12（四）（還有 7 天）· 每 3 個月 · 上次 8/12（三）') == 'Next Thu, Nov 12 (in 7 days) · every 3 months · last Wed, Aug 12'
    assert tr('1 項') == '1 item' and tr('3 項') == '3 items'
    assert tr('2026/11/5 下午3:20') == 'Nov 5, 2026, 3:20 PM'
    assert tr(PET + ' 的文件') == PET + '’s documents', tr(PET + ' 的文件')
    assert tr('會刪除「' + PET + '」以及下列所有紀錄與這台裝置上的照片：').startswith('This deletes “' + PET + '”')
    # Mixed lines (English already present around Chinese pieces) read fully in English.
    for zh, en in [('Status breakdown: 吃完 8 筆', 'Status breakdown: Finished it (8)'),
                   ('• Fake supplement | Test | Every day 8:00 AM · Thu, Nov 5 起至 Thu, Nov 5 | After meals | 近 7 天有吃 1/2 次',
                    '• Fake supplement | Test | Every day 8:00 AM · from Thu, Nov 5 to Thu, Nov 5 | After meals | given 1 of 2 doses in the last 7 days'),
                   ('已帶入上次: Poop (Well formed). 時間仍是這次, 請核對後儲存.', 'Filled in from last time: Poop (Well formed). The time stays as this entry’s — check it, then save.'),
                   ('上次 1 kg（1000 g） · 11/5', 'Last: 1 kg (1,000 g) · Nov 5'), ('已存入 US$12.50', 'Added US$12.50'), ('金額 US$', 'Amount (US$)'),
                   ('群組「Pals」共同支出 NT$300・Food', 'Group “Pals” shared expense NT$300 · Food')]:
        assert tr(zh) == en, (zh, tr(zh))
    print('PASS en-US formats: Oct 20, 2026 · Thu, Nov 12 · 8:30 PM · NT$12,345 · singular/plural · pet names kept')

    # Exercise the conditional medication fields that a label-only scan never opens.
    ev("close();handleAction('addMedication')")
    med_form=page.locator('form[data-form=medication]')
    med_form.locator('[name=name]').fill('Synthetic schedule input')
    for mode in ['every_n_days','weekly','once','cycle']:
        med_form.locator('[name=repeat_kind]').select_option(mode)
        if mode=='every_n_days':med_form.locator('[name=repeat_interval]').fill('3')
        elif mode=='weekly':
            for day in med_form.locator('[name=weekday]').all():day.check();day.uncheck()
        elif mode=='cycle':
            med_form.locator('[name=cycle_days]').fill('3');med_form.locator('[name=cycle_times]').fill('4')
            for index,time in enumerate(['08:30','09:00','20:30','21:00']):
                med_form.locator(f'[name=cycle_day_{index}]').select_option(str(index%3))
                med_form.locator(f'[name=cycle_time_{index}]').fill(time)
            assert med_form.locator('[name=cycle_day_3]').get_attribute('aria-label')=='Day for dose 4'
            assert med_form.locator('[name=cycle_time_3]').get_attribute('aria-label')=='Time for dose 4'
        no_chinese('conditional medication fields '+mode)
    ev('close()')
    assert ev('JSON.stringify(meta.state)')==before
    assert tr('未能儲存：Enter weight in steps of 0.01 kg (10 g).')=='Could not save: Enter weight in steps of 0.01 kg (10 g).'
    assert tr('Last 7 days · 散步 1 次 · 玩耍 2 次 · 其他活動 1 次')=='Last 7 days · 1 walk · 2 play sessions · 1 other activity'
    assert tr('下次 11/5（四）（今天）· 每年')=='Next Thu, Nov 5 (today) · Every year'
    print('PASS conditional English fields: all weekday toggles, explicit cycle days/times, dynamic labels and unmodified records')

    # Audit Unicode-ID shortcuts through actual clicks; app-generated defaults must be English.
    ev("window.__englishShortcutDiary=JSON.stringify(meta.state.diary_entries);meta.state.diary_entries.push({id:'dddddddd-0000-4000-8000-000000000099',pet_id:currentPet().id,occurred_on:'2026-01-01',mood:'calm',note:'美容／護理｜梳毛\\nLegacy synthetic note',created_at:'2026-01-01T00:00:00Z'});close();meta.tab='health';render()")
    assert 'Brushing' in page.locator('#screen .grooming .desc').inner_text(),'legacy Chinese grooming notes must remain discoverable'
    for index,(zh,en) in enumerate([('洗澡','Bath'),('剪指甲','Nail trim'),('刷牙','Toothbrushing'),('梳毛','Brushing')]):
        page.locator('#screen [data-action=groomingMenu]').click()
        page.locator('[data-action=groomingDiary][data-id='+json.dumps(zh,ensure_ascii=False)+']').click()
        form=page.locator('form[data-form=diary]')
        assert form.locator('[name=note]').input_value()=='Grooming / care | '+en+'\n'
        if index==0:
            form.locator('[name=note]').fill('Grooming / care | Bath\nSynthetic grooming entry')
            prior=ev('meta.state.diary_entries.length')
            form.locator('button[type=submit]').click()
            page.wait_for_function('n=>meta.state.diary_entries.length===n+1',arg=prior)
            page.wait_for_function("!meta.busy && !document.querySelector('form[data-saving=true]')")
            ev("meta.tab='health';render()")
            assert 'Bath' in page.locator('#screen .grooming .desc').inner_text(),'new English notes must still appear as the latest grooming record'
        else:ev('close()')
    page.locator('#screen [data-action=recordRecommendations]').click()
    page.locator('.modal [data-action=moodDiary]').click()
    assert page.locator('form[data-form=diary] [name=note]').input_value()=='Mood / sleep | \n'
    ev("close();meta.state.diary_entries=JSON.parse(__englishShortcutDiary);saveGuest();render()")
    assert ev('JSON.stringify(meta.state)')==before
    print('PASS English shortcuts: four Unicode-ID grooming buttons, mood prefill, real saved English note and latest-record recognition')

    # Stored data and typed text never change.
    ev("close();meta.tab='diary';render();handleAction('addDiary')")
    page.wait_for_selector('#overlay textarea')
    page.locator('#overlay textarea').first.fill(NOTE)
    page.wait_for_timeout(120)
    note_value = ev("document.querySelector('#overlay textarea')?.value ?? null")
    assert note_value == NOTE, f'typed note changed in the editor: {note_value!r}'
    assert ev('JSON.stringify(meta.state)') == before, 'English layer changed stored data'
    print('PASS stored data unchanged; typed text in editors is not translated')

    # alert/confirm and canvas text use the same translator.
    ev("confirm('這個動作無法復原。')")
    assert dialogs and dialogs[-1] == 'This can’t be undone.', dialogs
    drawn = ev("""()=>{const c=document.createElement('canvas').getContext('2d');c.font='16px sans-serif';
      const w1=c.measureText('走失協尋海報').width,w2=c.measureText('Lost pet poster').width;return Math.abs(w1-w2)<0.5}""")
    assert drawn, 'canvas text is not translated before drawing'
    print('PASS confirm() and canvas text are shown in English')

    # Notes the app fills in on its own are saved in English while the app is in English (owner request 11/07).
    def submit_sheet():
        page.locator('#overlay form button[type=submit], #overlay form button.button.wide').last.click()
        page.wait_for_timeout(250)
    ev("close();meta.tab='diary';render();handleAction('addDiary')")
    page.wait_for_selector('#overlay textarea')
    page.select_option('#overlay select[name=mood]', 'happy')
    page.locator('#overlay input[name=occurred_on]').fill('2026-11-05')
    submit_sheet()
    new_diary = ev("JSON.stringify(meta.state.diary_entries.filter(r=>r.occurred_on==='2026-11-05').map(r=>r.note))")
    assert new_diary == '["Happy"]', new_diary
    ev("close();meta.tab='health';render();handleAction('addHealth')")
    page.wait_for_selector('#overlay select[name=kind]')
    page.select_option('#overlay select[name=kind]', 'visit')
    submit_sheet()
    assert ev("meta.state.health_records.at(-1).note") == 'Vet visit', ev("meta.state.health_records.at(-1)")
    # An older Chinese default opens in English for editing; the record itself is untouched until saved.
    ev("close();handleAction('editDiary','dddddddd-0000-4000-8000-000000000001')")
    page.wait_for_selector('#overlay textarea')
    assert ev("document.querySelector('#overlay textarea').value") == 'Happy'
    # Notes saved earlier with the older '… Moment' wording still read back in Chinese.
    assert ev("['Happiness Moment','Sleepy Moment','📷 Photo Memory','今天很開心'].map(noteForLocale).join('|')") == 'Happy|Tired|📷 Memory|Happy'
    ev("(()=>{const d=document.createElement('p');d.id='legacy-note';d.textContent='Happiness Moment';document.querySelector('#screen').append(d)})()")
    page.wait_for_timeout(60)
    assert ev("document.querySelector('#legacy-note').textContent") == 'Happy', 'older Moment notes should read as the one-word default'
    ev("document.querySelector('#legacy-note').remove()")
    assert ev("meta.state.diary_entries[0].note") == NOTE
    print('PASS English mode saves English default notes (Happy, Vet visit); old Chinese defaults edit in English')

    # US dollars: one currency per pet, cents allowed, never converted; always labelled US$.
    ev("close();meta.state.pets.push({id:'22222222-2222-4222-8222-222222222222',name:'Mochi',species:'dog',joined_on:'2025-01-01',fund_target_minor:50000,profile_details:{},created_at:'2025-01-01T00:00:00Z'});saveGuest();meta.currentPet='22222222-2222-4222-8222-222222222222';meta.tab='fund';render();handleAction('fundGoal')")
    # CC4 (11/17): in guest mode the pet's default currency is set in the original-currency ledger; logged amounts keep their own currency.
    def set_default(cur):
        ev("close();meta.tab='fund';render()");page.locator('#screen [data-action=fcOpen]').click();page.wait_for_selector('[data-fc-sheet]')
        page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click();page.wait_for_selector('form[data-form=fcDefault]')
        page.select_option('form[data-form=fcDefault] select[name=currency]', cur);page.locator('form[data-form=fcDefault] button[type=submit]').click();page.wait_for_timeout(250)
    ev("close()");set_default('USD')
    assert ev("currentPet().profile_details.currency") == 'USD'
    ev("close();handleAction('fundExpense')")
    page.wait_for_selector('#overlay input[name=amount]')
    assert ev("document.querySelector('#overlay input[name=amount]').step") == '0.01'
    page.locator('#overlay input[name=amount]').fill('12.5')
    submit_sheet()
    assert ev("meta.state.fund_transactions.filter(r=>r.pet_id===currentPet().id).map(r=>r.amount_minor)") == [1250]
    ev("close();meta.tab='fund';render()")
    fund_usd = visible_text()
    assert 'US$12.50' in fund_usd and 'NT$' not in fund_usd and not re.search(r'(?<!US)\$\d', fund_usd), [l for l in fund_usd.split('\n') if '$' in l]
    no_chinese('tab fund (USD)')
    ev("close();handleAction('fundGoal')");page.wait_for_selector('#overlay select[name=currency]')
    no_chinese('sheet savings goal by currency')
    set_default('TWD')
    assert ev("currentPet().profile_details.currency") == 'TWD' and ev("meta.state.fund_transactions.filter(r=>r.pet_id===currentPet().id).map(r=>[r.amount_minor,r.record_currency])") == [[1250,'USD']], 'changing the default never converts or relabels a logged amount'
    set_default('USD')
    assert ev("currentPet().profile_details.currency") == 'USD'
    ev("close();meta.currentPet='11111111-1111-4111-8111-111111111111';meta.tab='fund';render()")
    # CC4: this pet's seeded deposit has no original-currency tag, so it is listed as a legacy record and not added to totals.
    assert ev("petCurrency(currentPet())")=='TWD' and 'US$' not in visible_text(), 'the other pet keeps NT$'
    ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.currentPet='22222222-2222-4222-8222-222222222222';render()")
    page.wait_for_timeout(50)
    assert 'US$12.50' in visible_text()
    ev("meta.tab='diary';meta.currentPet='11111111-1111-4111-8111-111111111111';render()")
    page.wait_for_timeout(50)
    zh_diary = visible_text()
    assert '今天很開心' in zh_diary and 'Happy' not in zh_diary, 'English default should read in Chinese in zh mode'
    ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='home';render()")
    print('PASS US dollars per pet: US$12.50 in both languages, cents kept, currency change confirms without converting, NT$ pets unchanged')
    # The rest of this file compares against the data before these added records.
    ev("""()=>{const keep=new Set(['dddddddd-0000-4000-8000-000000000001']);const s=meta.state;
      s.diary_entries=s.diary_entries.filter(r=>keep.has(r.id));s.health_records=s.health_records.filter(r=>r.id==='aaaaaaaa-0000-4000-8000-000000000001');
      s.fund_transactions=s.fund_transactions.filter(r=>r.id==='ffffffff-0000-4000-8000-000000000001');s.pets=s.pets.filter(p=>p.id==='11111111-1111-4111-8111-111111111111');meta.currentPet=s.pets[0].id;saveGuest();close();render()}""")
    before = ev('JSON.stringify(meta.state)')

    # User-edited sharing text and exact previews must survive the English wrapper unchanged.
    ev("shareTextModal('分享文字','Generated English draft','Review the draft')")
    page.locator('#care-handoff-text').fill('今天很開心\n就醫\n原文 🐾')
    page.locator('.sr-tools>summary').click()
    page.locator('[data-sr-preview]>summary').click()
    assert page.locator('[data-sr-preview-text]').text_content()=='今天很開心\n就醫\n原文 🐾'
    page.locator('[data-action=shareCareText]').click()
    page.wait_for_function('__englishNativeShares.length===1')
    assert ev('__englishNativeShares[0].text')=='今天很開心\n就醫\n原文 🐾','English must never rewrite an edited draft during native sharing'
    ev('close()')
    assert ev('JSON.stringify(meta.state)')==before
    print('PASS English sharing: literal editable text, preview and native-share payload, stored records unchanged')

    # A finished offline check cannot replace a newer sheet or a different account context.
    ev("window.__offlineCheckOriginal=checkOfflineShell;window.__offlineJobs=[];checkOfflineShell=()=>new Promise(resolve=>__offlineJobs.push(resolve));undefined")
    ev("window.__offlineRun=handleAction('offlineCheck');undefined")
    page.wait_for_function('__offlineJobs.length===1')
    ev("async()=>{await handleAction('petProfile',currentPet().id);window.__offlineNewSheet=document.querySelector('.modal')}")
    ev("async()=>{__offlineJobs[0](Array.from({length:4},(_,i)=>['Synthetic public check '+i,true,'']));await __offlineRun}")
    assert ev("document.querySelector('.modal')===__offlineNewSheet"),'a late offline check must not replace the current sheet'
    ev("window.__offlineRun=handleAction('offlineCheck');undefined")
    page.wait_for_function('__offlineJobs.length===2')
    ev("window.__offlinePriorUser=meta.user;window.__offlinePriorMode=meta.mode;window.__offlineScopeSheet=document.querySelector('.modal');meta.mode='cloud';meta.user={id:'synthetic-other-context'};undefined")
    ev("async()=>{__offlineJobs[1](Array.from({length:4},(_,i)=>['Synthetic public check '+i,true,'']));await __offlineRun}")
    assert ev("document.querySelector('.modal')===__offlineScopeSheet"),'a completed check from another context cannot show a new result'
    ev("meta.mode=__offlinePriorMode;meta.user=__offlinePriorUser;window.__offlineRun=handleAction('offlineCheck');undefined")
    page.wait_for_function('__offlineJobs.length===3')
    ev("async()=>{__offlineJobs[2](Array.from({length:4},(_,i)=>['Synthetic public check '+i,true,'']));await __offlineRun;checkOfflineShell=__offlineCheckOriginal}")
    assert 'Synthetic public check 3' in page.locator('.modal').inner_text()
    no_chinese('completed offline-check result')
    ev("checkOfflineShell=()=>new Promise((resolve,reject)=>{window.__offlineReject=reject});window.__offlineRun=handleAction('offlineCheck');undefined")
    ev("async()=>{await handleAction('petProfile',currentPet().id);window.__offlineErrorSheet=document.querySelector('.modal')}")
    ev("async()=>{__offlineReject(Error('Synthetic late failure'));await __offlineRun;checkOfflineShell=__offlineCheckOriginal}")
    assert ev("document.querySelector('.modal')===__offlineErrorSheet"),'a late failure must not affect the newer view'
    ev('close()')
    assert ev('JSON.stringify(meta.state)')==before
    print('PASS offline check: late completion preserves newer views and account scope; current results remain English')

    # Switching back restores Chinese everywhere, including static chrome.
    ev("close();localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.tab='home';render()")
    page.wait_for_timeout(50)
    assert ev("document.querySelector('.tabbar [data-tab=health] small')?.textContent||''") == zh_tab
    text = visible_text()
    assert CJK.search(text) and 'Account and data safety' not in text and 'Care fund' not in text, text[:300]
    ev("confirm('這個動作無法復原。')")
    assert dialogs[-1] == '這個動作無法復原。'
    assert ev('JSON.stringify(meta.state)') == before
    print('PASS switching back to 繁體中文 restores every translated node; data still unchanged')
    assert not errors, errors
    browser.close()
srv.shutdown(); td.cleanup()
print('PASS Claude English-native layer')
