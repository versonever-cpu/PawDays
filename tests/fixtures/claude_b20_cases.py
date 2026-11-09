"""Claude batch 20 (2026-11-07): owner feedback round — lost-poster photos, per-day vet observations, theme contrast in all
20 light/dark × accent × surface combinations, appearance preview and field helpers. Fake data only. See docs/CLAUDE_BATCH20_FEEDBACK_20261107.md."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            modal=lambda: page.locator('.modal');ev=lambda js,*a: page.evaluate(js,*a)
            today=ev("localDate()");add=lambda d,n: ev("([d,n])=>addDays(d,n)",[d,n])
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料小米');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            def submit(form): form.locator('button[type=submit]').last.click()
            def tall(loc):
                for i in range(loc.count()):
                    b=loc.nth(i).bounding_box();assert b and b['height']>=44 and b['width']>=44,(loc.nth(i).inner_text(),b)
            # ---- fake diary through the form (no duplicate date picks added)
            ev("handleAction('addDiary')");f=modal().locator('form[data-form=diary]')
            assert f.locator('[data-b20-date]').count()==0,'diary already has its own 今天／昨天 picks; no duplicates'
            f.locator('[name=occurred_on]').fill(add(today,-1))
            f.locator('[data-b19-pick=mood][data-value=calm]').click();f.locator('[name=note]').fill('假日記：昨天在家睡午覺');submit(f)
            page.wait_for_function("meta.state.diary_entries.some(r=>r.note==='假日記：昨天在家睡午覺')")
            assert ev("meta.state.diary_entries.find(r=>r.note==='假日記：昨天在家睡午覺').occurred_on")==add(today,-1)
            # ---- F7 vet pack per-day lines: fake observations entered through the observation form
            import sys;sys.path.insert(0,str(ROOT/'tests'));from observation_ui import open_observation
            ev("meta.tab='health';render()")
            def observe(kind,status,day,count=None,attr=None):
                open_observation(page,kind);f=page.locator('form[data-form=observation]')
                f.locator('input[name=status][value='+status+']').check()
                f.locator('[name=occurred_on]').fill(day)
                if count is not None:f.locator('[name=event_count]').fill(str(count))
                if attr:f.locator('[name='+attr[0]+']').select_option(attr[1])
                n=ev("meta.state.health_observations.length");f.locator('button[type=submit]').click();page.wait_for_function(f"meta.state.health_observations.length>{n}")
                ev("close()") if page.locator('.modal').count() else None
                if page.locator('[data-action=discardDraft]').count():page.locator('[data-action=discardDraft]').click()
            observe('stool','liquid',today,2,('stool_color','棕色'))
            observe('stool','soft',add(today,-2),1)
            observe('urine','less',add(today,-1),1)
            ev("handleAction('vetSummary')");page.wait_for_selector('#care-handoff-text')
            text=page.locator('#care-handoff-text').input_value()
            wd=lambda d: ev("d=>'週'+WEEKDAY_LABELS[isoWeekday(d)-1]+' '+shortMd(d)",d)
            assert '• 便便（7 天中 2 天有記錄，共 3 次）' in text,text
            assert wd(today)+'（水狀）2 次、棕色' in text,text
            assert wd(add(today,-2))+'（偏軟）1 次' in text,text
            assert wd(add(today,-1))+'（比平常少）1 次' in text,text
            assert '便便：' not in text and '沒有記錄不代表正常' in text and '和平常不同的天數' in text
            # F8 / F9 quick picks
            w=modal().locator('[data-b20-vet=word]');assert w.count()>=8;tall(w)
            modal().locator('[data-b20-vet=word][data-value=嘔吐]').click();modal().locator('[data-b20-vet=word][data-value=嘔吐]').click()
            modal().locator('[data-b20-vet=word][data-value=拉肚子]').click()
            t=page.locator('#care-handoff-text').input_value();assert '• 主要狀況：嘔吐、拉肚子\n' in t,t
            modal().locator('[data-b20-vet=since][data-value="3"]').click()
            t=page.locator('#care-handoff-text').input_value();assert '• 從什麼時候開始：'+wd(add(today,-3))+' 起，約 3 天' in t,t
            # F10 range picks rebuild the pack
            modal().locator('details.batch-more summary').click();modal().locator('[data-b20-vet=range][data-value="14"]').click()
            page.wait_for_function("document.querySelector('#care-handoff-text')?.value.includes('最近 14 天')")
            assert page.locator('#vet-from').input_value()==add(today,-13)
            ev("close()")
            # ---- F1–F6 lost poster with photos (fake PNGs made in the page; never stored)
            png=ev("""(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.fillStyle='#c84';x.fillRect(0,0,64,64);return c.toDataURL('image/png').split(',')[1]})()""")
            import base64;raw=base64.b64decode(png)
            ev("""(u)=>{const p=currentPet();meta.state.media_assets.push({id:'fake-album-1',pet_id:p.id,created_at:new Date().toISOString(),object_path:'local:fake'});meta.photoUrls=meta.photoUrls||{};meta.photoUrls['fake-album-1']='data:image/png;base64,'+u}""",png)
            ev("currentPet().profile_details={...(currentPet().profile_details||{}),emergency:{contact_phone:'0912000000',chip:'900000000000001'}};handleAction('lostPoster')")
            f=modal().locator('form[data-form=lostPoster]');box=f.locator('[data-b20-poster]');assert box.count()==1
            assert f.locator('[data-b20-main]').count()==3;tall(f.locator('[data-b20-main]'));tall(f.locator('[data-b20-color]'))
            assert f.locator('[data-b20-main=avatar]').get_attribute('aria-pressed')=='true'
            f.locator('[data-b20-main=album]').click();assert f.locator('[data-b20-album=fake-album-1]').count()==1
            f.locator('[data-b20-album=fake-album-1]').click();assert f.locator('[data-b20-album=fake-album-1]').get_attribute('aria-pressed')=='true'
            f.locator('[data-b20-album-done]').click();assert '已選相簿照片' in f.inner_text()
            f.locator('[data-b20-feat-file]').set_input_files([{'name':'ear.png','mimeType':'image/png','buffer':raw},{'name':'tail.png','mimeType':'image/png','buffer':raw}])
            assert f.locator('.b20-feat').count()==2
            f.locator('[data-b20-caption="0"]').fill('右耳有缺口');f.locator('[data-b20-caption="1"]').fill('尾巴尖白色')
            f.locator('[data-b20-feat-album]').click();f.locator('[data-b20-album=fake-album-1]').click();f.locator('[data-b20-album-done]').click()
            assert f.locator('.b20-feat').count()==3
            f.locator('[data-b20-remove="2"]').click();assert f.locator('.b20-feat').count()==2
            f.locator('[data-b20-color=blue]').click();assert f.locator('[data-b20-color=blue]').get_attribute('aria-pressed')=='true'
            f.locator('[data-b20-word="有戴項圈"]').click();f.locator('[data-b20-word="怕生，請勿追趕"]').click();f.locator('[data-b20-word="有戴項圈"]').click()
            assert f.locator('[name=lost_features]').input_value()=='有戴項圈、怕生，請勿追趕'
            f.locator('[data-b20-chip]').uncheck()
            # F16 contact-name picks, F13 single-line counter
            names=f.locator('[data-b20-names] [data-b20-name]');assert names.count()==2;tall(names)
            names.first.click();assert f.locator('[name=lost_name]').input_value()=='主人'
            f.locator('[name=lost_place]').fill('假資料');assert f.locator('[data-b20-count]').first.inner_text()=='3 / 60'
            lab=f.locator('label[for=field-lost_place]');assert lab.get_attribute('data-b20-req')=='必填' and lab.inner_text()=='最後出現地點'
            assert '必填' in lab.evaluate("l=>getComputedStyle(l,'::after').content")
            # F14 phone tidy
            ph=f.locator('[name=lost_phone]');ph.fill('0923456789');ph.blur();assert ph.input_value()=='0923-456-789',ph.input_value()
            ph.fill('0223456789');ph.blur();assert ph.input_value()=='02-2345-6789',ph.input_value()
            ph.fill('0912-000-111');ph.blur();assert ph.input_value()=='0912-000-111'
            f.locator('[name=lost_place]').fill('假資料公園東門')
            submit(f);page.wait_for_selector('.modal img.card-preview',timeout=15000)
            h=ev("new Promise(r=>{const i=new Image();i.onload=()=>r([i.naturalWidth,i.naturalHeight]);i.src=document.querySelector('.modal img.card-preview').src})")
            assert h[0]==1080 and 1440<h[1]<=2200,h
            assert ev("meta.cardFile.name")=='pawdays-lost-'+today+'.png'
            dump=ev("JSON.stringify(window.__store||{})+JSON.stringify(meta.state)+JSON.stringify({...localStorage})")
            assert '假資料公園東門' not in dump and '右耳有缺口' not in dump and '0912-000-111' not in dump,'poster inputs and captions are never stored'
            ev("close()")
            # ---- F11 / F12 appearance preview and stronger contrast
            ev("handleAction('appearance')");f=modal().locator('form[data-form=appearance]')
            before=ev("[document.documentElement.dataset.theme,document.documentElement.dataset.accent]")
            f.locator('[name=appearance_mode]').select_option('dark');f.locator('[name=appearance_accent][value=plum]').check()
            assert ev("[document.documentElement.dataset.theme,document.documentElement.dataset.accent]")==['dark','plum'],'previews at once'
            assert modal().locator('[data-b20-sample]').count()==1
            ev("close()");assert ev("[document.documentElement.dataset.theme,document.documentElement.dataset.accent]")==before,'closing restores'
            ev("handleAction('appearance')");f=modal().locator('form[data-form=appearance]');f.locator('[data-b20-contrast]').check()
            assert ev("document.documentElement.dataset.contrast")=='high';submit(f);f.wait_for(state='detached')
            assert ev("document.documentElement.dataset.contrast")=='high' and ev("localStorage.getItem('pawdays-contrast:'+appearanceScope())")=='high'
            ev("handleAction('appearance')");f=modal().locator('form[data-form=appearance]');assert f.locator('[data-b20-contrast]').is_checked()
            f.locator('[data-b20-contrast]').uncheck();submit(f);f.wait_for(state='detached');assert ev("document.documentElement.dataset.contrast") is None
            # ---- B1–B4 contrast in every light/dark × accent × surface combination (fake records on screen)
            ev((ROOT/'tests'/'fixtures'/'contrast_audit.js').read_text())
            combos=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
            views=['tab:home','tab:health','tab:diary','tab:fund','addDiary','addHealth','fundExpense','petProfile']
            problems=[]
            def setlook(m,a,s,hi=False):ev("([m,a,s,hi])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));if(hi)localStorage.setItem('pawdays-contrast:'+appearanceScope(),'high');else localStorage.removeItem('pawdays-contrast:'+appearanceScope());applyAppearance()}",[m,a,s,hi])
            # WebKit can report a field border mid-transition right after a theme switch (seen as ratio 1.13 in CI on 11/09 and 11/10).
            # A finding only counts if it is still there once the styles have settled; a real contrast problem never goes away.
            def settled(target):
                found=ev('__audit('+target+')')
                for _ in range(5):
                    if not found:break
                    page.wait_for_timeout(200);found=ev('__audit('+target+')')
                return found
            for (m,a,s) in combos:
                setlook(m,a,s)
                for v in views:
                    if page.locator('.modal').count():ev("close()")
                    ev(f"meta.tab='{v[4:]}';render()") if v.startswith('tab:') else ev(f"handleAction('{v}',currentPet().id)")
                    page.wait_for_timeout(30)
                    problems+=[(m,a,s,v,p) for p in settled("document.querySelector('.modal')||document.body")]
                # B2: pet-card buttons have a 3:1 outline against both ends of the card gradient
                if page.locator('.modal').count():ev("close()")
                ev("meta.tab='home';render()");page.wait_for_timeout(30)
                r=ev("""(()=>{const b=document.querySelector('.pet-overview .hero [data-action=petProfile]'),h=b.closest('.hero');const cs=getComputedStyle(b);const edge=__audit.toString().length&&cs.borderTopColor;
                  const P=s=>{const k=String(s).match(/color\\(srgb ([^)]+)\\)/);if(k){const p=k[1].split(/[ \\/]+/).filter(Boolean).map(Number);return [p[0]*255,p[1]*255,p[2]*255]}return String(s).match(/[\\d.]+/g).slice(0,3).map(Number)};
                  const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
                  const stops=(getComputedStyle(h).backgroundImage.match(/rgba?\\([^)]+\\)|color\\(srgb [^)]+\\)/g)||[]).map(P);
                  return Math.min(...stops.map(s=>{const a=L(P(edge)),b2=L(s);return (Math.max(a,b2)+.05)/(Math.min(a,b2)+.05)}))})()""")
                assert r>=3,(m,a,s,r)
            for (m,a,s) in [('light','clay','soft'),('dark','tide','black')]:
                setlook(m,a,s,True);ev("meta.tab='health';render()");page.wait_for_timeout(30)
                problems+=[(m,a,s,'high-contrast',p) for p in settled("document.body")]
            if page.locator('.modal').count():ev("close()")
            assert not problems,problems[:12]
            setlook('light','forest','soft')
            assert not ev("document.documentElement.scrollWidth>innerWidth+1")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS batch 20: lost-poster photos/colours/words/chip toggle, per-day vet observations and quick picks, appearance preview and stronger contrast, field helpers, and contrast in all 20 theme combinations with fake data')
