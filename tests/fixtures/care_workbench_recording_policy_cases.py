"""Actual HTTP Permissions-Policy and native Chromium MediaRecorder with a synthetic device."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from fixtures.voice_studio_cases import Quiet,make_wav
from fixtures.care_workbench_cases import seed
from playwright.sync_api import expect
import io,os,re,shutil,tempfile,tomllib,wave


def run_recording_policy_cases(pw,root):
    root=Path(root)
    config=tomllib.loads((root/'netlify.toml').read_text())
    headers=next(row['values'] for row in config['headers'] if row['for']=='/*')
    policy=headers['Permissions-Policy']
    if os.environ.get('PAWDAYS_BROWSER')=='webkit':
        assert policy=='camera=(), microphone=(self), geolocation=()'
        print('PASS recording policy contract in WebKit run; native synthetic capture is Chromium-only',flush=True)
        return
    with tempfile.TemporaryDirectory() as td:
        site=Path(td)
        for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
            shutil.copy(root/name,site/name)
        shutil.copytree(root/'icons',site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        make_wav(site/'synthetic-mic.wav',seconds=3)

        class Handler(Quiet):
            def end_headers(self):
                current=re.sub(r'microphone=\([^)]*\)','microphone=()',policy) if 'deny=1' in self.path else policy
                self.send_header('Permissions-Policy',current)
                super().end_headers()

        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=td))
        Thread(target=server.serve_forever,daemon=True).start()
        origin=f'http://127.0.0.1:{server.server_port}/'
        browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture='+str(site/'synthetic-mic.wav'),'--autoplay-policy=no-user-gesture-required'])
        context=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',service_workers='block',accept_downloads=True,permissions=['microphone'])
        context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        try:
            denied=context.new_page();denied.goto(origin+'?deny=1',wait_until='domcontentloaded')
            assert denied.evaluate("(document.permissionsPolicy||document.featurePolicy).allowsFeature('microphone')") is False
            result=denied.evaluate("async()=>{try{const s=await navigator.mediaDevices.getUserMedia({audio:true});s.getTracks().forEach(t=>t.stop());return 'unexpected grant'}catch(e){return e.name}}")
            assert result=='NotAllowedError',result
            denied.close();print('PASS old microphone=() policy blocks even a permitted synthetic device',flush=True)
            assert policy=='camera=(), microphone=(self), geolocation=()'
            p=context.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto(origin,wait_until='domcontentloaded');p.wait_for_selector('[data-action=addPet]');seed(p)
            assert p.evaluate("()=>{const p=document.permissionsPolicy||document.featurePolicy;return p.allowsFeature('microphone')&&!p.allowsFeature('microphone','https://other.invalid')&&!p.allowsFeature('camera')&&!p.allowsFeature('geolocation')}")
            p.evaluate("()=>{const native=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=async(...args)=>{const stream=await native(...args);window.__policyStream=stream;return stream}}")
            p.evaluate("handleAction('editPet',currentPet().id)");p.locator('.modal [data-action=voiceManage]').click();p.locator('[data-action=voiceRecord]').click()  # owner 11/24: voices open from the pet profile
            p.locator('[data-action=voiceRecStart]').click();expect(p.locator('[data-action=voiceRecStop]')).to_be_visible()
            p.wait_for_timeout(1500);p.locator('[data-action=voiceRecStop]').click()
            form=p.locator('form[data-form=voiceSave]');expect(form).to_be_visible()
            assert p.evaluate('meta.voiceRec==null && __policyStream.getTracks().every(t=>t.readyState==="ended")')
            form.locator('[name=voice_name]').fill('Policy mic clip')
            p.locator('[data-voice-studio-action=download-draft]').click()
            with p.expect_download() as task:p.locator('[data-vs-download]').click()
            raw=Path(task.value.path()).read_bytes()
            with wave.open(io.BytesIO(raw)) as wav:
                assert wav.getnframes()/wav.getframerate()>=0.5 and wav.getnchannels()==1
            form.locator('button[type=submit]').click();expect(p.locator('[data-voice-manage] .voice-row')).to_have_count(1)
            assert p.evaluate('voiceList().then(l=>l.length===1 && l[0].name==="Policy mic clip")')
            assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal')
            assert not errors,errors
            print('PASS native synthetic recording through real HTTP self policy: start/stop, tracks ended, WAV download, name/save; camera/location/foreign origins denied',flush=True)
        finally:
            context.close();browser.close();server.shutdown();server.server_close()
