"""Microphone interruption recovery: explicit adapter on both engines, real Chromium capture."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
import os
import shutil
import tempfile
from playwright.sync_api import expect
from fixtures.voice_studio_cases import Quiet, make_wav


def run_voice_interrupt_cases(pw, root):
    root = Path(root)
    webkit = os.environ.get('PAWDAYS_BROWSER') == 'webkit'
    with tempfile.TemporaryDirectory() as td:
        site = Path(td)
        for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
            shutil.copy(root/name, site/name)
        shutil.copytree(root/'icons', site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        audio = site/'interruption-synthetic.wav'
        make_wav(audio, 3)
        server = ThreadingHTTPServer(('127.0.0.1',0), partial(Quiet, directory=td))
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch() if webkit else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
        context = browser.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Taipei', service_workers='block')
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(origin, wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            page.evaluate("""()=>{meta.state.pets=[{id:'interrupt-a',name:'假錄音毛孩',species:'dog',joined_on:'2024-01-01'},{id:'interrupt-b',name:'另一隻假毛孩',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='interrupt-a';saveGuest();render();window.__interruptState=JSON.stringify(meta.state)}""")
            page.evaluate("handleAction('voiceRecord')")
            page.locator('[data-voice-file]').set_input_files(str(audio))
            pane = page.locator('[data-voice-studio]')
            form = page.locator('form[data-form=voiceSave]')
            expect(form).to_be_visible()
            page.locator('[name=voice_name]').fill('中斷前的假錄音')
            form.locator('button[type=submit]').click()
            expect(page.locator('[data-voice-manage]')).to_be_visible()
            page.evaluate("window.__interruptId=null;window.__interruptHash=null")
            page.evaluate("voiceList().then(async l=>{__interruptId=l[0].id;__interruptHash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(l[0]).arrayBuffer()))).join(',')})")
            page.evaluate("handleAction('voiceEdit',__interruptId)")
            expect(form).to_be_visible()
            page.locator('[name=voice_name]').fill('未保存名稱仍保留')
            page.locator('[data-voice-file]').set_input_files({'name':'empty.wav','mimeType':'audio/wav','buffer':b''})
            expect(pane.locator('[data-vs-error]')).to_contain_text('非空白')
            page.locator('[data-voice-file]').set_input_files(str(audio))
            expect(form).to_be_visible()
            expect(pane.locator('[data-vs-error]')).to_be_hidden()
            print('ok voice interruption: valid replacement clears old errors and retains the entered name', flush=True)

            page.evaluate("""async()=>{
              window.__nativeRecorder=window.MediaRecorder;window.__mediaDescriptor=Object.getOwnPropertyDescriptor(navigator,'mediaDevices');window.__nativeDevices=navigator.mediaDevices;
              window.__interruptSample=await (await fetch('interruption-synthetic.wav')).arrayBuffer();
              window.__newTrack=()=>{const t=new EventTarget();t.readyState='live';t.stops=0;t.stop=()=>{t.readyState='ended';t.stops++};return t};
              Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:async()=>{window.__interruptTrack=__newTrack();return {getTracks:()=>[__interruptTrack]}}}});
              window.MediaRecorder=class{constructor(stream){this.stream=stream;this.state='inactive';this.mimeType='audio/wav';window.__interruptRecorder=this}start(){this.state='recording'}stop(){if(this.state==='inactive')return;this.state='inactive';queueMicrotask(()=>{this.ondataavailable?.({data:new Blob([__interruptSample],{type:'audio/wav'})});this.onstop?.()})}};
            }""")

            def record():
                pane.locator('[data-voice-studio-action=record-again]:visible').click()
                page.wait_for_function("meta.voiceRec?.recorder?.state==='recording'")

            record()
            page.evaluate("__interruptRecorder.state='inactive';__interruptRecorder.onstop()")
            expect(form).to_be_visible()
            expect(pane.locator('[data-vs-error]')).to_contain_text('意外停止')
            assert page.locator('[name=voice_name]').input_value() == '未保存名稱仍保留'
            assert page.locator('[name=voice_end_exact]').input_value() == '3'
            assert page.evaluate('meta.voiceRec===null && __interruptTrack.readyState===\'ended\'')

            record()
            page.evaluate("window.__oldInterruptRecorder=__interruptRecorder;__interruptTrack.dispatchEvent(new Event('ended'))")
            expect(form).to_be_visible()
            expect(pane.locator('[data-vs-error]')).to_contain_text('麥克風已中斷')
            assert page.evaluate('meta.voiceRec===null && __interruptTrack.stops>0')
            record()
            page.evaluate('__oldInterruptRecorder.onstop()')
            assert page.evaluate("meta.voiceRec?.recorder===__interruptRecorder && __interruptRecorder.state==='recording'")
            expect(pane.locator('[data-vs-error]')).to_be_hidden()
            page.evaluate('__interruptRecorder.onerror()')
            expect(form).to_be_visible()
            expect(pane.locator('[data-vs-error]')).to_contain_text('錄音中斷')
            record()
            pane.locator('[data-action=voiceRecStop]').click()
            expect(form).to_be_visible()
            expect(pane.locator('[data-vs-error]')).to_be_hidden()
            assert page.evaluate("voiceList().then(async l=>__interruptHash===Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(l[0]).arrayBuffer()))).join(','))")
            print('ok voice interruption: spontaneous recorder stop, ended track, recorder error and stale callbacks recover without overwriting saved audio', flush=True)

            page.evaluate("window.MediaRecorder=__nativeRecorder;if(__mediaDescriptor)Object.defineProperty(navigator,'mediaDevices',__mediaDescriptor);else{delete navigator.mediaDevices;}")
            if not webkit:
                record()
                page.wait_for_timeout(900)
                pane.locator('[data-action=voiceRecStop]').click()
                expect(form).to_be_visible(timeout=15000)
                expect(pane.locator('[data-vs-error]')).to_be_hidden()
                duration = float(page.locator('[name=voice_end_exact]').input_value())
                assert 0.5 <= duration <= 10, duration
                assert page.evaluate('meta.voiceRec===null')
                print('ok voice interruption: genuine Chromium fake-device MediaRecorder produces decodable audio; stop releases capture', flush=True)
            assert page.evaluate('JSON.stringify(meta.state)===__interruptState')
            assert page.evaluate("voiceList().then(async l=>__interruptHash===Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await voiceClipBlob(l[0]).arrayBuffer()))).join(','))")
            assert not errors, errors
            print('PASS voice interruption: recovered controls, old audio/name retained and original records unchanged', flush=True)
        finally:
            context.close()
            browser.close()
            server.shutdown()
            server.server_close()
