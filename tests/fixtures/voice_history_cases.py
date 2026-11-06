"""Voice trim undo/redo and fractional-source boundaries with real WAV exports."""
from pathlib import Path
import io
import wave
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.voice_studio_cases import make_wav


def run_voice_history_cases(pw,root):
    with document_test_page(pw,root) as (page,site):
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        make_wav(site/'history.wav',3);make_wav(site/'fraction.wav',0.56);make_wav(site/'long.wav',12)
        page.evaluate("()=>{meta.state.pets=[{id:'history-a',name:'假歷史毛孩',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='history-a';saveGuest();render();window.__historyState=JSON.stringify(meta.state)}")
        page.evaluate("handleAction('voiceRecord')")
        page.locator('[data-voice-file]').set_input_files(str(site/'history.wav'))
        pane=page.locator('[data-voice-studio]');form=page.locator('[data-form=voiceSave]');expect(form).to_be_visible()
        undo=pane.locator('[data-vs-history=undo]');redo=pane.locator('[data-vs-history=redo]')
        expect(undo).to_be_disabled();expect(redo).to_be_disabled()
        pane.locator('.vs-fine summary').click()
        def nudge(kind,delta):return pane.locator(f'[data-vs-nudge={kind}][data-vs-delta="{delta}"]')
        def times():return [float(form.locator(f'[name=voice_{side}_exact]').input_value()) for side in ['start','end']]
        nudge('end',-1).click();assert times()==[0,2.9]
        nudge('start',1).click();assert times()==[0.1,2.9]
        undo.click();assert times()==[0,2.9]
        redo.click();assert times()==[0.1,2.9]
        undo.click();nudge('end',-1).click();assert times()==[0,2.8]
        expect(redo).to_be_disabled()
        form.locator('[name=voice_start_exact]').fill('0.55')
        expect(pane.locator('[data-vs-error]')).to_be_visible()
        undo.click();assert times()==[0,2.9];expect(pane.locator('[data-vs-error]')).to_be_hidden()
        page.locator('[name=voice_name]').fill('保留名稱')
        for _ in range(12):
            nudge('start',1).click();nudge('start',-1).click()
        for _ in range(20):undo.click()
        expect(undo).to_be_disabled();expect(redo).to_be_enabled()
        assert page.locator('[name=voice_name]').input_value()=='保留名稱'
        page.locator('[data-voice-file]').set_input_files(str(site/'long.wav'));expect(form).to_be_visible()
        expect(undo).to_be_disabled();expect(redo).to_be_disabled()
        pane.locator('[data-vs-edge=last]').click();assert times()==[2,12]
        undo.click();assert times()==[0,10]
        page.locator('[data-voice-file]').set_input_files(str(site/'fraction.wav'));expect(form).to_be_visible()
        assert times()==[0,0.5]
        expect(undo).to_be_disabled();expect(redo).to_be_disabled()
        form.locator('[name=voice_end_exact]').fill('0.6')
        expect(pane.locator('[data-vs-error]')).to_be_visible()
        pane.locator('[data-voice-studio-action=download-draft]').click()
        expect(pane.locator('[data-vs-download]')).to_have_count(0)
        form.locator('[name=voice_end_exact]').fill('0.5')
        pane.locator('[data-voice-studio-action=download-draft]').click()
        link=pane.locator('[data-vs-download]');expect(link).to_be_visible()
        with page.expect_download() as task:link.click()
        data=Path(task.value.path()).read_bytes()
        with wave.open(io.BytesIO(data)) as wav:
            assert wav.getnframes()==11025 and wav.getframerate()==22050
        form.locator('button[type=submit]').click()
        expect(page.locator('[data-voice-manage]')).to_be_visible()
        assert page.evaluate('voiceList().then(l=>l.length===1&&l[0].duration===0.5)')
        page.evaluate("voiceList().then(l=>handleAction('voiceEdit',l[0].id))")
        expect(form).to_be_visible()
        assert times()==[0,0.5]
        expect(pane.locator('[data-vs-error]')).to_be_hidden()
        assert page.evaluate('JSON.stringify(meta.state)===__historyState')
        assert not errors,errors
        print('PASS voice history: undo/redo branching and cap, new-source reset, real half-second WAV and original records preserved',flush=True)
