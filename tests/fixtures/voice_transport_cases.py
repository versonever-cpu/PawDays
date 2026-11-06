"""PD-11-08: trim nudges, repeat preview and saved-clip transport.
Real local WAV/Web Audio/IndexedDB; explicit media adapter for deterministic timing and failure cases.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
import io
import os
import shutil
import tempfile
import wave
from playwright.sync_api import expect
from fixtures.voice_studio_cases import Quiet, make_wav


def run_voice_transport_cases(pw, root):
    root=Path(root)
    webkit=os.environ.get('PAWDAYS_BROWSER')=='webkit'
    with tempfile.TemporaryDirectory() as td:
        site=Path(td)
        for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
            shutil.copy(root/name,site/name)
        shutil.copytree(root/'icons',site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        source=site/'synthetic-twelve.wav';make_wav(source,12)
        data=source.read_bytes();source.write_bytes(data[:44]+bytes(2*8000*2)+data[44+2*8000*2:])
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=td));Thread(target=server.serve_forever,daemon=True).start()
        origin=f'http://127.0.0.1:{server.server_port}/'
        browser=pw.webkit.launch() if webkit else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
        context=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',service_workers='block',accept_downloads=True)
        context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            page.goto(origin,wait_until='domcontentloaded');page.wait_for_selector('[data-action=addPet]')
            page.evaluate("""()=>{meta.state.pets=[{id:'transport-pet',name:'假聲音毛孩',species:'dog',joined_on:'2024-01-01'},{id:'transport-other',name:'另一隻假毛孩',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='transport-pet';saveGuest();render();window.__originalTransportState=JSON.stringify(meta.state);window.__transportRevoked=[];const revoke=URL.revokeObjectURL.bind(URL);URL.revokeObjectURL=u=>{__transportRevoked.push(u);revoke(u)}}""")
            page.evaluate("handleAction('voiceRecord')")
            page.locator('[data-voice-file]').set_input_files(str(source))
            f=page.locator('form[data-form=voiceSave]');expect(f).to_be_visible()
            pane=page.locator('[data-voice-studio]')
            pane.locator('.vs-fine summary').click()

            def nudge(kind,delta):
                return pane.locator(f'[data-vs-nudge="{kind}"][data-vs-delta="{delta}"]')

            def selected():
                return [float(f.locator('[name=voice_start_exact]').input_value()),float(f.locator('[name=voice_end_exact]').input_value())]

            def ranges(start,end):
                f.locator('[name=voice_end_exact]').fill(str(end));f.locator('[name=voice_start_exact]').fill(str(start))

            def download():
                pane.locator('[data-voice-studio-action=download-draft]').click()
                link=pane.locator('[data-vs-download]');expect(link).to_be_visible()
                with page.expect_download() as event:link.click()
                return Path(event.value.path()).read_bytes()

            assert selected()==[0,10]
            expect(nudge('start',-1)).to_be_disabled();expect(nudge('end',1)).to_be_disabled();expect(nudge('span',-1)).to_be_disabled()
            nudge('span',1).click();assert selected()==[0.1,10.1]
            nudge('start',1).click();assert selected()==[0.2,10.1]
            nudge('end',1).click();assert selected()==[0.2,10.2]
            expect(nudge('end',1)).to_be_disabled()
            pane.locator('[data-vs-edge=last]').click();assert selected()==[2,12]
            expect(nudge('span',1)).to_be_disabled();expect(nudge('end',1)).to_be_disabled()
            pane.locator('[data-vs-edge=first]').click();assert selected()==[0,10]
            first=download();old_url=pane.locator('[data-vs-download]').get_attribute('href')
            pane.locator('[data-vs-edge=last]').click()
            assert pane.locator('[data-vs-download]').count()==0
            assert page.evaluate('(u)=>__transportRevoked.includes(u)',old_url)
            last=download()
            for raw in [first,last]:
                with wave.open(io.BytesIO(raw)) as w:
                    assert w.getframerate()==22050 and w.getnchannels()==1 and abs(w.getnframes()/w.getframerate()-10)<0.002
            with wave.open(io.BytesIO(first)) as w:assert not any(w.readframes(500))
            with wave.open(io.BytesIO(last)) as w:assert any(w.readframes(500))
            ranges(0,0.5)
            expect(nudge('start',1)).to_be_disabled();expect(nudge('end',-1)).to_be_disabled()
            for _ in range(10):nudge('span',1).click()
            assert selected()==[1,1.5]
            f.locator('[name=voice_start_exact]').fill('99')
            expect(nudge('span',1)).to_be_disabled()
            pane.locator('[data-vs-edge=first]').click();assert selected()==[0,10]
            print('ok voice transport: bounded 0.1s nudges, fixed-length shifts, first/last selection and actual WAV regions',flush=True)

            ranges(0.5,2.5)
            page.evaluate("""()=>{const ctx=voiceCtx(),create=ctx.createBufferSource.bind(ctx);window.__transportSources=[];window.__transportStops=0;ctx.createBufferSource=()=>{const s=create();__transportSources.push(s);const stop=s.stop.bind(s);s.stop=(...args)=>{__transportStops++;return stop(...args)};return s}}""")
            repeat=pane.locator('[data-vs-repeat]');expect(repeat).to_have_attribute('aria-pressed','false')
            repeat.click();expect(repeat).to_have_attribute('aria-pressed','true')
            page.evaluate('window.__transportPreviewStart=voiceCtx().currentTime')
            preview=f.locator('[data-action=voicePreview]');preview.click();expect(preview).to_have_attribute('aria-pressed','true')
            page.wait_for_function('voiceCtx().currentTime>__transportPreviewStart+2.2')
            assert page.evaluate('__transportSources.at(-1).loop&&__transportSources.at(-1).loopStart===0.5&&__transportSources.at(-1).loopEnd===2.5')
            expect(preview).to_have_attribute('aria-pressed','true')
            meter=pane.locator('[data-vs-preview-progress] progress')
            assert meter.evaluate('n=>n.value>=0&&n.value<=n.max&&n.max===2')
            repeat.click();expect(preview).to_have_attribute('aria-pressed','false')
            assert page.evaluate('__transportStops')>=1 and meter.evaluate('n=>n.value')==0
            preview.click();expect(preview).to_have_attribute('aria-pressed','true')
            assert not page.evaluate('__transportSources.at(-1).loop')
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
            expect(preview).to_have_attribute('aria-pressed','false')
            assert meter.evaluate('n=>n.value')==0
            pane.locator('[data-vs-edge=last]').click()
            f.locator('button[type=submit]').click()
            expect(page.locator('[data-voice-manage] .voice-row')).to_have_count(1)
            original_hash=page.evaluate("voiceList().then(async l=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(l[0]).arrayBuffer()))).join(','))")
            print('ok voice transport: actual looping Web Audio, real progress and stop/page-hide cleanup without saved-audio changes',flush=True)

            # The transport adapter provides deterministic time/error events without relying on a physical audio sink.
            page.evaluate("""()=>{
              window.__transportNativeAudio=Audio;window.__transportAudioCount=0;window.__transportSeekError=false;window.__transportDelay=false;
              window.Audio=class extends EventTarget{
                constructor(url){super();this.src=url;this.duration=10;this.readyState=1;this.paused=true;this._time=0;this.playCalls=0;window.__transportAudio=this;__transportAudioCount++}
                get currentTime(){return this._time}
                set currentTime(v){if(__transportSeekError)throw new DOMException('synthetic seek failure','InvalidStateError');this._time=v;this.dispatchEvent(new Event('timeupdate'))}
                play(){this.paused=false;this.playCalls++;this.dispatchEvent(new Event('playing'));return __transportDelay?new Promise((resolve,reject)=>{window.__transportResume=resolve;window.__transportResumeReject=reject}):Promise.resolve()}
                pause(){this.paused=true;this.dispatchEvent(new Event('pause'))}
              }
            }""")
            play=pane.locator('[data-action=voicePlay]');pause=pane.locator('[data-vs-pause]');seek=pane.locator('[data-vs-seek]');time=pane.locator('[data-vs-play-time]')
            expect(pause).to_be_disabled();expect(seek).to_be_disabled()
            play.click();expect(pause).to_be_enabled();expect(seek).to_be_enabled()
            assert play.get_attribute('aria-label').startswith('停止播放 ')
            page.evaluate('__transportAudio.currentTime=2.4')
            expect(time).to_contain_text('2.4 / 10.0')
            seek.evaluate("n=>{n.value='4.6';n.dispatchEvent(new Event('input',{bubbles:true}))}")
            assert page.evaluate('__transportAudio.currentTime')==4.6
            pause.click();expect(pause).to_have_text('繼續播放')
            assert page.evaluate('__transportAudio.paused&&__transportAudio.currentTime===4.6')
            seek.focus();seek.press('ArrowRight')
            assert abs(page.evaluate('__transportAudio.currentTime')-4.7)<0.001
            pause.click();expect(pause).to_have_text('暫停播放')
            assert page.evaluate('!__transportAudio.paused&&__transportAudioCount===1&&__transportAudio.playCalls===2')
            page.evaluate('__transportAudio.duration=NaN;__transportAudio.dispatchEvent(new Event("durationchange"))')
            expect(seek).to_be_disabled();assert 'NaN' not in pane.inner_text()
            page.evaluate('__transportAudio.duration=10;__transportAudio.dispatchEvent(new Event("durationchange"))')
            expect(seek).to_be_enabled()
            page.evaluate('window.__transportSeekError=true')
            seek.evaluate("n=>{n.value='6';n.dispatchEvent(new Event('input',{bubbles:true}))}")
            expect(pane.locator('[data-vs-error]')).to_contain_text('無法移動播放位置')
            assert abs(page.evaluate('__transportAudio.currentTime')-4.7)<0.001
            page.evaluate('window.__transportSeekError=false')
            seek.evaluate("n=>{n.value='5';n.dispatchEvent(new Event('input',{bubbles:true}))}")
            expect(pane.locator('[data-vs-error]')).to_be_hidden()
            pause.click();page.evaluate('window.__transportDelay=true');pause.click()
            expect(pause).to_be_disabled();expect(seek).to_be_disabled()
            play.click();expect(pause).to_be_disabled();expect(time).to_contain_text('0.0 / 10.0')
            assert play.get_attribute('aria-label').startswith('播放 ')
            page.evaluate("__transportResumeReject(new DOMException('cancelled resume','AbortError'));window.__transportDelay=false")
            page.evaluate('()=>new Promise(requestAnimationFrame)')
            assert page.evaluate('meta.voiceAudio==null') and pane.locator('[data-vs-error]').is_hidden()
            play.click();expect(pause).to_be_enabled()
            page.evaluate('__transportAudio.dispatchEvent(new Event("ended"))')
            expect(pause).to_be_disabled();expect(seek).to_be_disabled()
            expect(time).to_contain_text('0.0 / 10.0')
            assert page.evaluate('meta.voiceAudio==null')
            play.click();expect(pause).to_be_enabled();pause.click()
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
            expect(pause).to_be_disabled();expect(seek).to_be_disabled()
            assert page.evaluate('meta.voiceAudio==null')
            play.click();expect(pause).to_be_enabled()
            page.evaluate("window.__oldTransportAudio=__transportAudio;meta.currentPet='transport-other';render()")
            expect(page.locator('.modal')).to_have_count(0)
            assert page.evaluate('meta.voiceAudio==null')
            page.evaluate("meta.currentPet='transport-pet';render();handleAction('voiceManage')")
            expect(page.locator('.voice-row')).to_have_count(1)
            page.evaluate('__oldTransportAudio.currentTime=9;__oldTransportAudio.dispatchEvent(new Event("playing"))')
            expect(pause).to_be_disabled();expect(time).to_contain_text('0.0 / 10.0')
            page.evaluate('window.Audio=__transportNativeAudio;undefined')
            print('ok voice transport: progress, pause/resume, keyboard seek, unsupported timing, failed seek and pending-resume cancellation',flush=True)

            if not webkit:
                play.click();expect(pause).to_be_enabled()
                page.wait_for_function('meta.voiceAudio&&meta.voiceAudio.currentTime>0.2')
                pause.click();expect(pause).to_have_text('繼續播放')
                seek.evaluate("n=>{n.value='3.2';n.dispatchEvent(new Event('input',{bubbles:true}))}")
                assert abs(page.evaluate('meta.voiceAudio.currentTime')-3.2)<0.02
                pause.click();page.wait_for_function('meta.voiceAudio&&meta.voiceAudio.currentTime>3.3')
                play.click();expect(pause).to_be_disabled()
                print('ok voice transport: real Chromium HTMLAudioElement time, pause, seek and resume',flush=True)

            pane.locator('[data-action=voiceEdit]').click();expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            repeat=pane.locator('[data-vs-repeat]');repeat.click()
            page.locator('.modal .close').click()
            expect(page.locator('.modal')).to_have_count(0)
            assert page.locator('[data-action=keepDraft]').count()==0,'preview setting alone is not an unsaved audio edit'
            page.evaluate("handleAction('voiceManage')")
            expect(page.locator('.voice-row')).to_have_count(1)
            for width in (320,390,430):
                page.set_viewport_size({'width':width,'height':844})
                assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            pane.locator('[data-action=voiceEdit]').click();expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            pane.locator('.vs-fine summary').click()
            pane.evaluate("n=>n.style.fontSize='200%'")
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            assert all(h>=43.9 for h in pane.locator('button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
            page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');handleAction('voiceManage')")
            expect(pane.locator('[data-vs-pause]')).to_have_text('Pause playback')
            pane.locator('[data-action=voiceEdit]').click();expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            expect(pane.locator('[data-vs-repeat]')).to_have_text('Repeat preview: off')
            final_hash=page.evaluate("voiceList().then(async l=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(l[0]).arrayBuffer()))).join(','))")
            assert final_hash==original_hash
            assert page.evaluate('JSON.stringify(meta.state)===__originalTransportState')
            assert not errors,errors
            print('ok voice transport: repeat preference does not dirty audio; phone layout, enlarged text, English and original data preserved',flush=True)
        finally:
            browser.close();server.shutdown();server.server_close()
    print('PASS voice transport: precision trim, repeat preview, playback controls and unchanged original data',flush=True)
