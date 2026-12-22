from observation_ui import open_observation
"""PD-05/20/23: real download, ZIP file picker, reload and strict legacy/new schema restore."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,shutil,tempfile,zipfile,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as td:
    temp=Path(td)
    for name in ['index.html','app.js','style.css','backup.js','sw.js','manifest.webmanifest']:shutil.copy(ROOT/name,temp/name)
    (temp/'app.js').write_text((ROOT/'app.js').read_text()+"""
window.__testInspect=inspectGuestArchive;
window.__testOversizedExport=async()=>{
 meta.state.health_observations=Array.from({length:1200},(_,i)=>({...meta.state.health_observations[0],id:'size-'+i,note:'x'.repeat(2000)}));
 try{await exportPhotosAndRecords();return {rejected:false}}
 catch(e){return {rejected:e.message.includes('2 MB'),prepared:Boolean(meta.preparedBackup)}}
};
""");shutil.copytree(ROOT/'icons',temp/'icons');(temp/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(temp)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
      with sync_playwright() as pw:
        browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        c1=browser.new_context(accept_downloads=True,timezone_id='Asia/Taipei');p1=c1.new_page()
        url=f'http://127.0.0.1:{server.server_port}/index.html';p1.goto(url)
        p1.locator('[data-action=addPet]').click();p1.locator('[name=name]').fill('備份測試狗');p1.locator('form[data-form=pet] button:not([type=button])').click()
        for kind,status in [('appetite','refused'),('water','unobserved'),('stool','none'),('urine','unknown'),('vomit','happened'),('energy','usual')]:
            open_observation(p1,kind);p1.locator('[name=status][value='+status+']').check()
            if kind=='vomit':p1.locator('[name=event_count]').fill('2')
            p1.locator('form[data-form=observation] button[type=submit]').click()
        snapshot=p1.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state.health_observations')
        p1.reload();assert p1.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state.health_observations')==snapshot
        p1.locator('#account-btn').click();p1.locator('[data-action=exportFull]').click();p1.locator('.backup-save-link').wait_for()
        with p1.expect_download() as download:p1.locator('.backup-save-link').click()
        path=temp/'observations.zip';download.value.save_as(str(path))
        with zipfile.ZipFile(path) as z:manifest=json.loads(z.read('records.json'))
        assert manifest['version']==8 and manifest['tables']['care_routines']==[] and manifest['tables']['health_observations']==snapshot
        assert manifest['preferences']['app']['home_layout']['show']['quick'] is True
        c2=browser.new_context(timezone_id='America/New_York');p2=c2.new_page();p2.goto(url)
        p2.locator('#account-btn').click();p2.locator('[data-action=restoreGuest]').click()
        form=p2.locator('form[data-form=restoreGuest]');form.locator('[name=archive]').set_input_files(str(path));form.locator('[name=accept]').check();form.locator('button[type=submit]').click()
        form.locator('[data-restore-review]').wait_for()
        preference_choice=form.locator('[name=restore_preferences]')
        assert not preference_choice.is_checked()
        preference_choice.check();form.locator('button[type=submit]').click()
        p2.locator('.hero h2').wait_for()
        assert p2.locator('#screen > .daily-observations').is_visible()
        assert p2.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state.health_observations')==snapshot
        p2.reload();assert p2.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state.health_observations')==snapshot
        p2.locator('.tabbar [data-tab=health]').click()
        assert p2.locator('.observation-history .entry').count()==6
        # Legacy backups predate this table: accepted without inferring normal events.
        checks=p2.evaluate("""(m)=>{
         const inspect=x=>window.__testInspect(new Map([['records.json',new TextEncoder().encode(JSON.stringify(x))]]));
         const original=structuredClone(m),legacy=structuredClone(m);legacy.version=1;delete legacy.preferences;delete legacy.tables.health_observations;
         const old=inspect(legacy);const rejected=[];
         for(const mutate of [
          m=>delete m.tables.health_observations,
          m=>m.tables.health_observations[0].unit='mL',
          m=>m.tables.health_observations[0].amount=-1,
          m=>m.tables.health_observations[0].pet_id='unrelated-pet',
          m=>m.tables.health_observations[0].recorded_by='cloud-owner',
          m=>m.tables.health_observations[0].utc_offset_minutes=999,
          m=>m.tables.health_observations[0].occurred_on='2026-02-30',
          m=>m.tables.health_observations[0].status='diagnosis',
          m=>m.tables.future_data=[{id:'new-record'}]
         ]){const m=structuredClone(original);mutate(m);try{inspect(m);rejected.push(false)}catch{rejected.push(true)}}
         return {old:old.data.health_observations.length,rejected};
        }""",manifest)
        assert checks['old']==0 and all(checks['rejected']),checks
        assert p2.evaluate('JSON.parse(localStorage.getItem("pawdays-v2-guest")).state.health_observations')==snapshot # Inspect never mutates live state.
        oversized=p2.evaluate('window.__testOversizedExport()');assert oversized['rejected'] and not oversized['prepared'],oversized
        browser.close()
    finally:server.shutdown();server.server_close()
print('PASS: observation ZIP v8 download/picker/reload across zones, portable home preferences, v1 compatibility and malformed archive rejection')
