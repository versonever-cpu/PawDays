"""PD-11-08: voice UI, actual WAV files, real IndexedDB, races and media cleanup.
Synthetic local records/audio only. Invoked by the existing Chromium/WebKit CI entry.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import io
import math
import os
import shutil
import struct
import tempfile
import wave
from playwright.sync_api import expect


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def make_wav(path, seconds=3, tone=True):
    rate = 8000
    n = int(seconds * rate)
    data = b''.join(struct.pack('<h', int(10000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(n)) if tone else bytes(n * 2)
    path.write_bytes(b'RIFF'+struct.pack('<I',36+len(data))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate*2,2,16)+b'data'+struct.pack('<I',len(data))+data)


def run_voice_studio_cases(pw, root):
    root = Path(root)
    source = (root/'features/voice-studio.js').read_text().rstrip()
    begin, end = '/* VOICE_STUDIO_GENERATED_BEGIN */', '/* VOICE_STUDIO_GENERATED_END */'
    app = (root/'app.js').read_text()
    assert app.count(begin) == app.count(end) == 1
    assert app[app.index(begin):app.index(end)+len(end)] == begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysVoiceStudio.install();\n"+end
    webkit = os.environ.get('PAWDAYS_BROWSER') == 'webkit'
    with tempfile.TemporaryDirectory() as td:
        site = Path(td)
        for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
            shutil.copy(root/name, site/name)
        shutil.copytree(root/'icons', site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        for name, duration in [('fake-voice.wav',3),('second-voice.wav',6),('short.wav',0.2),('long.wav',121)]:
            make_wav(site/name, duration, tone=duration<10)
        make_wav(site/'same-duration-replacement.wav',2,tone=False)
        (site/'broken.wav').write_bytes(b'not an audio file')
        server = ThreadingHTTPServer(('127.0.0.1',0), partial(Quiet,directory=td))
        Thread(target=server.serve_forever,daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch() if webkit else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
        context = browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',accept_downloads=True,service_workers='block')
        context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        page = context.new_page()
        errors = []
        context.on('page',lambda p:p.on('pageerror',lambda e:errors.append(str(e))))
        page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            page.goto(origin,wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            page.evaluate("""()=>{meta.state.pets=[{id:'voice-pet-a',name:'假啾啾',species:'cat',joined_on:'2024-01-01'},{id:'voice-pet-b',name:'假汪汪',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='voice-pet-a';meta.mode='guest';meta.user=null;saveGuest();render();window.__voiceOriginalRecords=JSON.stringify(meta.state);window.__voiceURLsRevoked=[];const revoke=URL.revokeObjectURL.bind(URL);URL.revokeObjectURL=u=>{__voiceURLsRevoked.push(u);revoke(u)}}""")

            def pane(p=page):
                return p.locator('[data-voice-studio]')

            def editor(p=page):
                p.evaluate("handleAction('voiceRecord')")
                expect(p.locator('[data-voice-editor]')).to_be_visible()

            def upload(p=page, name='fake-voice.wav'):
                p.locator('[data-voice-file]').set_input_files(str(site/name))
                expect(p.locator('form[data-form=voiceSave]')).to_be_visible()

            def ranges(p=page, start='0.5', end='2.5'):
                f=p.locator('form[data-form=voiceSave]')
                f.locator('[name=voice_end_exact]').fill(end)
                f.locator('[name=voice_start_exact]').fill(start)

            def submit(p=page):
                p.locator('form[data-form=voiceSave] button[type=submit]').click()

            def saved(p=page):
                expect(p.locator('[data-voice-manage] .voice-row')).to_have_count(1)

            def audio_hash(p=page):
                return p.evaluate("voiceList().then(async rows=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(rows[0]).arrayBuffer()))).map(x=>x.toString(16).padStart(2,'0')).join(''))")

            def downloaded(p=page):
                a=p.locator('[data-vs-download]')
                expect(a).to_be_visible()
                with p.expect_download() as event:
                    a.click()
                item=event.value
                return Path(item.path()).read_bytes(),item.suggested_filename

            def assert_wav(raw, seconds):
                with wave.open(io.BytesIO(raw)) as w:
                    assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==22050
                    assert abs(w.getnframes()/w.getframerate()-seconds)<0.002,(w.getparams(),seconds)

            editor();upload()
            f=page.locator('form[data-form=voiceSave]')
            assert f.locator('[data-vs-wave-path]').get_attribute('d').count('M')==72
            ranges()
            expect(f.locator('[data-voice-cut]')).to_contain_text('2.0 秒')
            assert f.locator('[name=start]').input_value()=='0.5'
            assert f.locator('[name=start]').get_attribute('aria-valuetext')=='0.5 秒'
            f.locator('[name=voice_start_exact]').fill('9')
            submit()
            expect(pane().locator('[data-vs-error]')).to_contain_text('0.5～10 秒')
            assert f.locator('[name=voice_start_exact]').input_value()=='9'
            assert f.locator('[name=voice_start_exact]').get_attribute('aria-invalid')=='true'
            assert page.evaluate('voiceList().then(l=>l.length)')==0
            f.locator('[name=voice_start_exact]').fill('0.5')
            f.locator('[name=voice_name]').fill('')
            submit()
            expect(pane().locator('[data-vs-error]')).to_contain_text('20 字')
            assert f.locator('[name=voice_name]').get_attribute('aria-invalid')=='true'
            assert f.locator('[name=voice_start_exact]').get_attribute('aria-invalid') is None
            f.locator('[name=voice_name]').fill('假的聲音/錄音:*?')
            assert f.locator('[name=voice_start_exact]').input_value()=='0.5',f.locator('[name=voice_start_exact]').input_value()
            assert f.locator('[name=voice_end_exact]').input_value()=='2.5',f.locator('[name=voice_end_exact]').input_value()
            pane().locator('[data-voice-studio-action=download-draft]').click()
            raw, filename=downloaded()
            assert_wav(raw,2)
            assert filename.startswith('pawdays-voice-') and filename.endswith('.wav') and not any(c in filename for c in '/\\:*?"<>|')
            url=pane().locator('[data-vs-download]').get_attribute('href')
            f.locator('[name=voice_name]').fill('假啾啾原音')
            assert pane().locator('[data-vs-download]').count()==0
            assert page.evaluate('(u)=>__voiceURLsRevoked.includes(u)',url)
            page.locator('.modal .close').click()
            expect(page.locator('[data-action=keepDraft]')).to_be_visible()
            page.locator('[data-action=keepDraft]').click()
            assert f.locator('[name=voice_name]').input_value()=='假啾啾原音'
            assert f.locator('[name=voice_start_exact]').input_value()=='0.5'
            print('ok voice studio: waveform, exact range validation, labelled fields and real draft WAV',flush=True)

            # Failed replacements keep the previous audio and entered trim; retrying the same file works.
            for name, message in [('broken.wav','無法讀取'),('short.wav','0.5～120 秒'),('long.wav','0.5～120 秒')]:
                page.locator('[data-voice-file]').set_input_files(str(site/name))
                expect(pane().locator('[data-vs-error]')).to_contain_text(message)
                expect(f).to_be_visible()
                assert f.locator('[name=voice_start_exact]').input_value()=='0.5'
                assert f.locator('[name=voice_end_exact]').input_value()=='2.5'
                assert f.locator('[name=voice_name]').input_value()=='假啾啾原音'
                assert f.locator('button[type=submit]').is_enabled()
            page.evaluate("""()=>{const f=new File([new Uint8Array(8*1024*1024+1)],'large.wav',{type:'audio/wav'}),dt=new DataTransfer();dt.items.add(f);const n=document.querySelector('[data-voice-file]');n.files=dt.files;n.dispatchEvent(new Event('change',{bubbles:true}))}""")
            expect(pane().locator('[data-vs-error]')).to_contain_text('8 MB')
            assert f.locator('[name=voice_name]').input_value()=='假啾啾原音'
            upload();ranges()
            print('ok voice studio: corrupt, oversized, too short and too long files preserve draft and recover',flush=True)

            # Decode completion order is independent of selection order, and closing invalidates pending audio.
            page.evaluate('window.__originalVoiceDecode=voiceDecode;window.__voiceDecodeJobs=[];voiceDecode=bytes=>new Promise((resolve,reject)=>__voiceDecodeJobs.push({bytes,resolve,reject}));undefined')
            page.locator('[data-voice-file]').set_input_files(str(site/'second-voice.wav'))
            page.wait_for_function('__voiceDecodeJobs.length===1')
            page.locator('[data-voice-file]').set_input_files(str(site/'fake-voice.wav'))
            page.wait_for_function('__voiceDecodeJobs.length===2')
            page.evaluate('async()=>{const j=__voiceDecodeJobs[1];j.resolve(await __originalVoiceDecode(j.bytes))}')
            expect(f).to_be_visible()
            page.evaluate('async()=>{const j=__voiceDecodeJobs[0];j.resolve(await __originalVoiceDecode(j.bytes))}')
            assert f.locator('[name=end]').get_attribute('max')=='3'
            page.evaluate('voiceDecode=__originalVoiceDecode;undefined')
            ranges()
            page.evaluate('window.__voiceDecodeJobs=[];voiceDecode=bytes=>new Promise((resolve,reject)=>__voiceDecodeJobs.push({bytes,resolve,reject}));undefined')
            page.locator('[data-voice-file]').set_input_files(str(site/'second-voice.wav'))
            page.wait_for_function('__voiceDecodeJobs.length===1')
            pane().locator('[data-vs-cancel-load]').click()
            expect(f).to_be_visible()
            page.evaluate('async()=>{const j=__voiceDecodeJobs[0];j.resolve(await __originalVoiceDecode(j.bytes))}')
            assert f.locator('[name=end]').get_attribute('max')=='3'
            page.evaluate("window.__voiceLoadTimeout=setTimeout;window.setTimeout=(fn,ms,...args)=>{if(ms===15000){window.__voiceLoadWatchdog=fn;return __voiceLoadTimeout(()=>{},60000)}return __voiceLoadTimeout(fn,ms,...args)};undefined")
            page.locator('[data-voice-file]').set_input_files(str(site/'second-voice.wav'))
            page.wait_for_function('__voiceDecodeJobs.length===2')
            page.evaluate('__voiceLoadWatchdog();window.setTimeout=__voiceLoadTimeout;undefined')
            expect(pane().locator('[data-vs-error]')).to_contain_text('讀取時間過長')
            expect(f).to_be_visible()
            page.evaluate('async()=>{const j=__voiceDecodeJobs[1];j.resolve(await __originalVoiceDecode(j.bytes));voiceDecode=__originalVoiceDecode}')
            assert f.locator('[name=end]').get_attribute('max')=='3'
            assert f.locator('button[type=submit]').is_enabled()
            ranges()
            f.locator('[name=voice_end_exact]').fill('２，５')
            f.locator('[name=voice_start_exact]').fill('０．５')
            expect(f.locator('[data-voice-cut]')).to_contain_text('2.0 秒')
            ranges()
            # Repeated preview toggles instead of layering sources; slider changes stop it.
            preview=f.locator('[data-action=voicePreview]')
            preview.click();expect(preview).to_have_attribute('aria-pressed','true')
            preview.click();expect(preview).to_have_attribute('aria-pressed','false')
            preview.click();expect(preview).to_have_attribute('aria-pressed','true')
            f.locator('[name=end]').evaluate("n=>{n.value='2';n.dispatchEvent(new Event('input',{bubbles:true}))}")
            expect(preview).to_have_attribute('aria-pressed','false')
            ranges()
            page.evaluate("""()=>{const ctx=voiceCtx();window.__voiceResume=ctx.resume.bind(ctx);window.__voiceSource=ctx.createBufferSource.bind(ctx);window.__voiceSourceCount=0;ctx.resume=()=>new Promise(resolve=>window.__releasePreviewResume=resolve);ctx.createBufferSource=()=>{__voiceSourceCount++;return __voiceSource()}}""")
            preview.click();expect(preview).to_have_attribute('aria-busy','true')
            preview.click();expect(preview).to_have_attribute('aria-pressed','false')
            page.evaluate('__releasePreviewResume();undefined')
            page.evaluate('()=>new Promise(requestAnimationFrame)')
            assert page.evaluate('__voiceSourceCount')==0
            assert preview.get_attribute('aria-busy') is None
            page.evaluate('voiceCtx().resume=__voiceResume;voiceCtx().createBufferSource=__voiceSource;undefined')
            print('ok voice studio: last selected decode wins; preview toggles and stops on trim changes',flush=True)

            # Quota failure never writes a partial row and leaves a genuine download escape hatch.
            page.evaluate("""()=>{window.__voiceSetItem=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='pawdays-voice-present')throw new DOMException('synthetic marker quota','QuotaExceededError');return __voiceSetItem.call(this,k,v)}}""")
            submit()
            expect(pane().locator('[data-vs-error]')).to_contain_text('保存狀態')
            assert page.evaluate('voiceList().then(l=>l.length)')==0 and f.locator('[name=voice_name]').input_value()=='假啾啾原音'
            page.evaluate('Storage.prototype.setItem=__voiceSetItem;undefined')
            page.evaluate("""()=>{window.__voicePut=IDBObjectStore.prototype.put;window.__voiceQuota=true;IDBObjectStore.prototype.put=function(...a){if(this.name==='clips'&&__voiceQuota)throw new DOMException('synthetic full storage','QuotaExceededError');return __voicePut.apply(this,a)}}""")
            submit()
            expect(pane().locator('[data-vs-error]')).to_contain_text('儲存空間不足')
            assert page.evaluate('voiceList().then(l=>l.length)')==0
            assert f.locator('[name=voice_name]').input_value()=='假啾啾原音'
            assert f.locator('button[type=submit]').is_enabled()
            pane().locator('[data-voice-studio-action=download-draft]').click();raw,_=downloaded();assert_wav(raw,2)
            page.evaluate('window.__voiceQuota=false;IDBObjectStore.prototype.put=__voicePut;undefined')
            submit();saved()
            assert page.evaluate('voiceList().then(l=>l[0].bytes instanceof Uint8Array&&!l[0].blob)')
            original_hash=audio_hash()
            pane().locator('[data-voice-studio-action=rename]').click()
            rename_form=page.locator('form[data-form=voiceStudioRename]')
            rename_form.locator('[name=voice_name]').fill('')
            rename_form.locator('button[type=submit]').click()
            expect(pane().locator('[data-vs-error]')).to_contain_text('20 字')
            rename_form.locator('[name=voice_name]').fill('改名不改聲音')
            rename_form.locator('button[type=submit]').click();saved()
            assert audio_hash()==original_hash
            assert page.evaluate('voiceList().then(l=>l[0].name)')=='改名不改聲音'
            pane().locator('[data-voice-studio-action=download]').click();raw,_=downloaded();assert_wav(raw,2)
            assert not page.evaluate('voicePrefs().play_on_open')
            # Isolate pending-play timing from WebKit's unavailable native audio pipeline: use real
            # audio elements without a src and a deferred play promise. WAV/Web Audio are tested above.
            page.evaluate("""()=>{window.__voicePendingNativePlay=HTMLMediaElement.prototype.play;window.__voicePendingNativeAudio=window.Audio;window.Audio=function(){return new __voicePendingNativeAudio()};window.__voicePlayRequests=0;HTMLMediaElement.prototype.play=function(){__voicePlayRequests++;return new Promise((resolve,reject)=>{window.__finishVoicePlay=resolve;window.__rejectVoicePlay=reject})}}""")
            play=pane().locator('[data-action=voicePlay]')
            play.click();expect(play).to_have_attribute('aria-busy','true')
            play.click();expect(play).to_have_attribute('aria-pressed','false')
            page.evaluate('__finishVoicePlay();undefined');page.evaluate('()=>new Promise(requestAnimationFrame)')
            playback=page.evaluate('({requests:__voicePlayRequests,stopped:meta.voiceAudio==null,pressed:document.querySelector("[data-action=voicePlay]")?.getAttribute("aria-pressed")})')
            assert playback=={'requests':1,'stopped':True,'pressed':'false'},playback
            assert pane().locator('[data-vs-error]').is_hidden()
            play.click();expect(play).to_have_attribute('aria-busy','true')
            page.evaluate("meta.voiceAudio.dispatchEvent(new Event('error'));__rejectVoicePlay(new DOMException('synthetic unsupported audio','NotSupportedError'));undefined")
            expect(pane().locator('[data-vs-error]')).to_contain_text('synthetic unsupported audio')
            assert page.evaluate('meta.voiceAudio==null')
            page.evaluate('HTMLMediaElement.prototype.play=__voicePendingNativePlay;undefined')
            print('ok voice studio: quota rollback/retry, byte storage, rename without re-encoding and saved WAV',flush=True)

            # Opening playback can also be cancelled while play() is still pending; no false error is shown.
            page.evaluate("""()=>{window.__voiceOpeningPrefs=voicePrefs();HTMLMediaElement.prototype.play=function(){return new Promise(resolve=>window.__finishOpeningPlay=resolve)};close();voiceList().then(rows=>{b11Write(voicePrefsKey(),{launch_id:rows[0].id,play_on_open:true});window.__voiceOpeningTask=voiceSplash()})}""")
            page.locator('[data-voice-splash]').wait_for()
            opening=page.locator('[data-voice-splash] [data-action=voiceSplashPlay]')
            opening.click()
            expect(page.locator('[data-voice-splash-state]')).to_contain_text('已停止播放')
            page.evaluate('__finishOpeningPlay();undefined');page.evaluate('()=>new Promise(requestAnimationFrame)')
            opening.click();expect(opening).to_have_attribute('aria-busy','true')
            opening.click();expect(opening).to_have_attribute('aria-pressed','false')
            page.evaluate('__finishOpeningPlay();undefined');page.evaluate('()=>new Promise(requestAnimationFrame)')
            page.locator('[data-voice-splash] [data-action=close]').click()
            page.evaluate('async()=>{await __voiceOpeningTask;b11Write(voicePrefsKey(),__voiceOpeningPrefs);HTMLMediaElement.prototype.play=__voicePendingNativePlay;window.Audio=__voicePendingNativeAudio}')
            page.evaluate("handleAction('voiceManage')");saved()
            print('ok voice studio: pending preview, saved playback and opening playback cancel without overlapping or false errors',flush=True)

            # Replacing audio with the same duration still needs a discard decision; fields alone cannot detect it.
            old_hash=audio_hash()
            existing_id=page.evaluate('voiceList().then(l=>l[0].id)')
            page.evaluate('(id)=>handleAction("voiceEdit",id)',existing_id)
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            upload(name='same-duration-replacement.wav')
            page.locator('.modal .close').click()
            expect(page.locator('[data-action=keepDraft]')).to_be_visible()
            page.locator('[data-action=keepDraft]').click()
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            page.locator('.modal .close').click()
            page.locator('[data-action=discardDraft]').click()
            expect(page.locator('.modal')).to_have_count(0)
            assert audio_hash()==old_hash
            page.evaluate("handleAction('voiceManage')");saved()
            print('ok voice studio: close protects unsaved audio even when replacement duration and name are unchanged',flush=True)

            # A legacy Blob row is seeded in Chromium (modern WebKit itself cannot write Blob rows).
            if not webkit:
                page.evaluate("voiceList().then(async l=>{const c=l[0];c.blob=voiceClipBlob(c);delete c.bytes;await voiceTx('readwrite',st=>voiceReq(st.put(c)))})")
                page.evaluate("handleAction('voiceManage')");saved()
                pane().locator('[data-voice-studio-action=rename]').click()
                page.locator('form[data-form=voiceStudioRename] [name=voice_name]').fill('舊音檔保留原音')
                page.locator('form[data-form=voiceStudioRename] button[type=submit]').click();saved()
                assert audio_hash()==original_hash and page.evaluate('voiceList().then(l=>l[0].bytes instanceof Uint8Array&&!l[0].blob)')
                print('ok voice studio: legacy Blob renamed to byte storage without changing audio',flush=True)

            # Preserve other account rows while enforcing the one-clip limit atomically in two tabs.
            page.evaluate("voiceList().then(l=>voiceTx('readwrite',st=>voiceReq(st.put({...l[0],id:'other-account-voice',scope:JSON.stringify(['cloud','other-synthetic-account']),name:'其他帳號不可顯示'}))))")
            page.evaluate("handleAction('voiceManage')");saved()
            assert '其他帳號不可顯示' not in pane().inner_text()
            delete=pane().locator('[data-action=voiceDelete]');delete.click();assert page.evaluate('voiceList().then(l=>l.length)')==1
            delete.click();expect(page.locator('[data-voice-manage] [data-action=voiceRecord]')).to_be_visible()
            assert page.evaluate("voiceTx('readonly',st=>voiceReq(st.get('other-account-voice'))).then(c=>!!c)")
            second=context.new_page();second.goto(origin,wait_until='domcontentloaded');second.wait_for_function('meta.state.pets.length===2')
            editor();upload();editor(second);upload(second)
            page.locator('[name=voice_name]').fill('第一分頁')
            second.locator('[name=voice_name]').fill('第二分頁')
            has_locks=page.evaluate('!!navigator.locks?.request')
            if has_locks:
                page.evaluate("navigator.locks.request('pawdays-voice-write:'+b11Scope(),()=>new Promise(r=>window.__releaseVoiceLock=r));undefined")
                page.wait_for_function("typeof __releaseVoiceLock==='function'")
            page.evaluate("document.querySelector('form[data-form=voiceSave]').requestSubmit()")
            second.evaluate("document.querySelector('form[data-form=voiceSave]').requestSubmit()")
            if has_locks:page.evaluate('__releaseVoiceLock()')
            page.wait_for_function('voiceList().then(l=>l.length===1)')
            # Either window may win. The losing form remains available for download.
            winner=page.evaluate('voiceList().then(l=>l[0].name)')
            good,bad=(page,second) if winner=='第一分頁' else (second,page)
            saved(good)
            expect(pane(bad).locator('[data-vs-error]')).to_contain_text('免費 1 段上限')
            assert bad.locator('[name=voice_name]').input_value() in ('第一分頁','第二分頁')
            assert bad.locator('form[data-form=voiceSave] button[type=submit]').is_enabled()
            print('ok voice studio: real two-tab IndexedDB capacity check preserves the losing draft and other accounts',flush=True)

            # Two open editors cannot silently overwrite each other.
            clip_id=page.evaluate('voiceList().then(l=>l[0].id)')
            page.evaluate('(id)=>handleAction("voiceEdit",id)',clip_id)
            second.evaluate('(id)=>handleAction("voiceEdit",id)',clip_id)
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            expect(second.locator('form[data-form=voiceSave]')).to_be_visible()
            page.locator('[name=voice_name]').fill('新版本')
            second.locator('[name=voice_name]').fill('舊視窗不可覆蓋')
            submit();saved()
            new_hash=audio_hash()
            submit(second)
            expect(pane(second).locator('[data-vs-error]')).to_contain_text('其他視窗修改或刪除')
            assert second.locator('[name=voice_name]').input_value()=='舊視窗不可覆蓋'
            assert page.evaluate('voiceList().then(l=>l[0].name)')=='新版本' and audio_hash()==new_hash
            pane(second).locator('[data-voice-studio-action=download-draft]').click();raw,_=downloaded(second);assert_wav(raw,3)
            second.close()
            page.bring_to_front()
            page.wait_for_function("document.visibilityState==='visible'")
            print('ok voice studio: stale editor conflict keeps its audio and never overwrites the new revision',flush=True)

            # Claude batch 12's deleted-pet cleanup remains effective through the new manager.
            page.evaluate("voiceList().then(async l=>{const row={...l[0],id:'deleted-pet-voice',pet_id:'pet-already-deleted'};await voiceTx('readwrite',st=>voiceReq(st.put(row)));b11Write(voicePrefsKey(),{launch_id:row.id,play_on_open:true})})")
            page.evaluate("handleAction('voiceManage')");saved()
            assert page.evaluate("voiceTx('readonly',st=>voiceReq(st.get('deleted-pet-voice'))).then(c=>!c)")
            assert not page.evaluate('voicePrefs().play_on_open')
            assert page.evaluate("voiceTx('readonly',st=>voiceReq(st.get('other-account-voice'))).then(c=>!!c)")
            print('ok voice studio: deleted-pet clips and stale opening selection cleaned without touching another account',flush=True)

            # Permission and recorder adapters exercise late grants and platform failures on both engines.
            # Chromium's genuine fake-device MediaRecorder path is also exercised by Claude batch 11.
            page.evaluate("""async()=>{
              window.__nativeMediaRecorder=window.MediaRecorder;window.__nativeMediaDevicesDescriptor=Object.getOwnPropertyDescriptor(navigator,'mediaDevices');
              Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{}});
              window.__fakeVoiceSample=await (await fetch('fake-voice.wav')).arrayBuffer();window.__permissionCalls=0;
              window.__streamFactory=()=>{const track={readyState:'live',stops:0,stop(){this.readyState='ended';this.stops++}};window.__lastVoiceTrack=track;return {getTracks:()=>[track]}};
              window.__RecorderAdapter=class {constructor(stream){this.stream=stream;this.state='inactive';this.mimeType='audio/wav'}start(){this.state='recording'}stop(){if(this.state==='inactive')return;this.state='inactive';queueMicrotask(()=>{this.ondataavailable?.({data:new Blob([__fakeVoiceSample],{type:'audio/wav'})});this.onstop?.()})}};
              window.MediaRecorder=__RecorderAdapter;
            }""")
            editor()
            page.evaluate("navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('synthetic denied','NotAllowedError')};undefined")
            pane().locator('[data-action=voiceRecStart]').click()
            expect(pane().locator('[data-vs-error]')).to_contain_text('沒有麥克風權限')
            assert pane().locator('[data-action=voiceRecStart]').is_enabled()
            upload()
            page.evaluate("navigator.mediaDevices.getUserMedia=()=>{__permissionCalls++;return new Promise(resolve=>{window.__grantVoiceStream=()=>resolve(__streamFactory())})};undefined")
            pane().locator('[data-voice-studio-action=record-again]').click()
            expect(pane().locator('[data-action=voiceRecStart]')).to_be_disabled()
            page.evaluate("handleAction('voiceRecStart')")
            assert page.evaluate('__permissionCalls')==1
            pane().locator('[data-vs-cancel]:visible').click()
            page.evaluate('__grantVoiceStream()')
            page.wait_for_function("__lastVoiceTrack.readyState==='ended'")
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            assert pane().locator('[data-action=voiceRecStop]').count()==0 and page.evaluate('meta.voiceRec==null')
            print('ok voice studio: denied microphone recovers through files; duplicate permission requests and late grants are cancelled',flush=True)

            editor()
            page.evaluate("navigator.mediaDevices.getUserMedia=async()=>__streamFactory();window.MediaRecorder=class{constructor(){throw new DOMException('synthetic busy','NotReadableError')}};undefined")
            pane().locator('[data-action=voiceRecStart]').click()
            expect(pane().locator('[data-vs-error]')).to_contain_text('麥克風無法開始')
            assert page.evaluate("__lastVoiceTrack.readyState==='ended'")
            assert pane().locator('[data-action=voiceRecStart]').is_enabled()
            page.evaluate("window.MediaRecorder=__RecorderAdapter;window.__voiceSetTimeout=setTimeout;window.setTimeout=(fn,ms,...args)=>{if(ms===10000){window.__automaticVoiceStop=fn;return __voiceSetTimeout(()=>{},60000)}return __voiceSetTimeout(fn,ms,...args)};undefined")
            page.evaluate("navigator.mediaDevices.getUserMedia=async()=>__streamFactory();undefined")
            pane().locator('[data-action=voiceRecStart]').click()
            try:
                expect(pane().locator('[data-action=voiceRecStop]')).to_be_visible()
            except AssertionError:
                print(page.evaluate("({visible:document.visibilityState,adapter:window.MediaRecorder===__RecorderAdapter,track:__lastVoiceTrack.readyState,media:navigator.mediaDevices.getUserMedia.toString(),error:document.querySelector('[data-vs-error]')?.textContent,recorder:meta.voiceRec?.recorder?.state})"),flush=True)
                raise
            page.evaluate('__automaticVoiceStop();window.setTimeout=__voiceSetTimeout;undefined')
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            assert page.evaluate("__lastVoiceTrack.readyState==='ended'&&meta.voiceRec==null")
            pane().locator('[data-voice-studio-action=record-again]').click()
            expect(pane().locator('[data-action=voiceRecStop]')).to_be_visible()
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
            assert page.evaluate("__lastVoiceTrack.readyState==='ended'&&meta.voiceRec==null")
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            assert pane().locator('[data-action=voiceRecStop]').count()==0
            print('ok voice studio: recorder-constructor failure releases tracks; automatic stop and page-hide cleanup recover controls',flush=True)

            # Closing or switching pets while the browser is asking permission cannot recreate a recorder.
            for switching in (False,True):
                editor()
                page.evaluate("navigator.mediaDevices.getUserMedia=()=>new Promise(resolve=>{window.__grantVoiceStream=()=>resolve(__streamFactory())});undefined")
                pane().locator('[data-action=voiceRecStart]').click()
                if switching:page.evaluate("meta.currentPet='voice-pet-b';render()")
                else:page.evaluate('close()')
                expect(page.locator('[data-voice-editor]')).to_have_count(0)
                page.evaluate('__grantVoiceStream()')
                page.wait_for_function("__lastVoiceTrack.readyState==='ended'&&meta.voiceRec==null")
                assert page.locator('[data-voice-editor]').count()==0
                page.evaluate("meta.currentPet='voice-pet-a';render()")
            print('ok voice studio: late permission after close/pet switch stops every acquired track and cannot reopen the editor',flush=True)

            # Pending audio decoding also cannot open or update another pet's view.
            editor()
            page.evaluate('window.__voiceDecodeJobs=[];voiceDecode=bytes=>new Promise((resolve,reject)=>__voiceDecodeJobs.push({bytes,resolve,reject}));undefined')
            page.locator('[data-voice-file]').set_input_files(str(site/'fake-voice.wav'))
            page.wait_for_function('__voiceDecodeJobs.length===1')
            page.evaluate("meta.currentPet='voice-pet-b';render()")
            expect(page.locator('[data-voice-editor]')).to_have_count(0)
            page.evaluate('async()=>{const j=__voiceDecodeJobs[0];j.resolve(await __originalVoiceDecode(j.bytes));voiceDecode=__originalVoiceDecode}')
            assert page.locator('[data-voice-editor]').count()==0
            page.evaluate("meta.currentPet='voice-pet-a';render()")
            page.evaluate('(id)=>handleAction("voiceEdit",id)',clip_id)
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            pending_hash=audio_hash()
            page.locator('[name=voice_name]').fill('不可寫入下一個帳號')
            page.evaluate('window.__voiceNativeDb=voiceDb;voiceDb=()=>new Promise(resolve=>{window.__releaseVoiceDb=async()=>resolve(await __voiceNativeDb())});undefined')
            page.evaluate("document.querySelector('form[data-form=voiceSave]').requestSubmit()")
            page.wait_for_function("typeof __releaseVoiceDb==='function'")
            page.evaluate("meta.mode='cloud';meta.user={id:'synthetic-new-account'};render()")
            expect(page.locator('[data-voice-editor]')).to_have_count(0)
            page.evaluate('async()=>{await __releaseVoiceDb();voiceDb=__voiceNativeDb}')
            page.evaluate("meta.mode='guest';meta.user=null;meta.currentPet='voice-pet-a';render()")
            assert page.evaluate('voiceList().then(l=>l.length)')==1
            assert page.evaluate('voiceList().then(l=>l[0].name)')=='新版本' and audio_hash()==pending_hash
            print('ok voice studio: delayed decode and database-open response cannot write or display another account/pet',flush=True)

            # Download links are revoked when context changes, and playback failure releases its URL.
            page.evaluate("handleAction('voiceManage')");saved()
            pane().locator('[data-voice-studio-action=download]').click()
            old_url=pane().locator('[data-vs-download]').get_attribute('href')
            page.evaluate("meta.currentPet='voice-pet-b'")
            pane().locator('[data-vs-download]').click()
            expect(page.locator('[data-voice-studio]')).to_have_count(0)
            assert page.evaluate('(u)=>__voiceURLsRevoked.includes(u)',old_url)
            page.evaluate("meta.currentPet='voice-pet-a';render();handleAction('voiceManage')");saved()
            page.evaluate("window.__voiceNativePlay=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){return Promise.reject(new DOMException('synthetic autoplay restriction','NotAllowedError'))};undefined")
            count=page.evaluate('__voiceURLsRevoked.length')
            pane().locator('[data-action=voicePlay]').click()
            expect(pane().locator('[data-vs-error]')).to_contain_text('synthetic autoplay restriction')
            assert page.evaluate('meta.voiceAudio==null&&__voiceURLsRevoked.length')>count
            page.evaluate('HTMLMediaElement.prototype.play=__voiceNativePlay;undefined')
            print('ok voice studio: stale download prevented; failed playback releases the object URL and remains retryable',flush=True)

            for width in (320,390,430):
                page.set_viewport_size({'width':width,'height':844})
                assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1'),width
                heights=pane().locator('button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)')
                assert all(h>=43.9 for h in heights),heights
            pane().locator('[data-action=voiceEdit]').click()
            expect(page.locator('form[data-form=voiceSave]')).to_be_visible()
            pane().evaluate("n=>n.style.fontSize='200%'")
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            start=page.locator('[name=start]');start.focus();start.press('ArrowRight')
            assert float(page.locator('[name=voice_start_exact]').input_value())>0
            pane().locator('[data-voice-studio-action=reset]').click()
            assert page.locator('[name=voice_start_exact]').input_value()=='0'
            page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');handleAction('voiceManage')");saved()
            expect(pane().locator('[data-voice-studio-action=rename]')).to_have_text('Rename')
            expect(pane().locator('[data-voice-studio-action=download]')).to_have_text('Prepare WAV download')
            page.evaluate("window.MediaRecorder=__nativeMediaRecorder;if(__nativeMediaDevicesDescriptor)Object.defineProperty(navigator,'mediaDevices',__nativeMediaDevicesDescriptor);else delete navigator.mediaDevices;undefined")
            print('ok voice studio: phone widths, 44px controls, 200% text, keyboard trimming, reset and English',flush=True)

            assert page.evaluate('JSON.stringify(meta.state)===__voiceOriginalRecords')
            assert not errors,errors
        finally:
            browser.close()
            server.shutdown()
            server.server_close()
    print('PASS voice studio: real files, IndexedDB atomicity, retained drafts and unchanged pet records',flush=True)
