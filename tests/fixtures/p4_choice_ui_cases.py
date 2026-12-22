"""P4-A: fifteen choice-tracker capabilities via real local controls and canonical IndexedDB."""
from pathlib import Path
import csv, hashlib, io, json, os
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def run_p4_choice_ui_cases(pw, root):
    root = Path(root)
    begin, end = '/* TRACKER_CHOICE_UI_GENERATED_BEGIN */', '/* TRACKER_CHOICE_UI_GENERATED_END */'
    source = (root / 'features/tracker-choice-ui.js').read_text().rstrip()
    app = (root / 'app.js').read_text()
    assert app.count(begin) == app.count(end) == 1
    assert app[app.index(begin):app.index(end)+len(end)] == begin+'\n'+source+'\n'+end
    with document_test_page(pw, root) as (p, site):
        p.clock.set_fixed_time('2026-11-11T12:00:00+08:00')
        p.set_default_timeout(8000)
        errors = []
        p.on('pageerror', lambda error: errors.append(str(error)))
        p.locator('[data-action=addPet]').click()
        p.locator('form[data-form=pet] [name=name]').fill('Mochi choice')
        p.locator('form[data-form=pet] button[type=submit]').click()
        p.wait_for_function('meta.state.pets.length===1')
        p.evaluate("""()=>{
          window.__choicePet=currentPet().id;
          meta.state.pets.push({id:'choice-other',name:'Biscuit choice',species:'dog',joined_on:'2024-01-01'});
          saveGuest();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render();
          window.__choiceOps=[];
          for(const type of ['click','input','change'])document.addEventListener(type,e=>{
            const n=e.target.closest?.('input,select,textarea,button,a');if(!n?.closest('.modal'))return;
            __choiceOps.push({event:type,field:n.name||'',action:n.dataset.action||'',download:n.hasAttribute('data-custom-download')});
          },true);
        }""")
        p.evaluate("meta.tab='health';render()")  # owner 11/24: observation tools are on the health page only
        p.locator('#screen [data-action=trackerSettings]').click()
        p.locator('.modal [data-action=customTrackers]').click()
        expect(p.locator('.custom-definition-list')).to_have_count(1)

        def data():
            return p.evaluate('async()=>{await refreshCustomTrackers();return CT.pet(readCustomTrackers(),__choicePet)}')

        def manager():
            p.evaluate('async()=>{close();await customManager()}')
            expect(p.locator('.custom-definition-list')).to_have_count(1)

        def definition():
            manager()
            p.locator(f'[data-action=customEditDefinition][data-id="{tracker}"]').click()
            return p.locator('form[data-form=customDefinition]')

        def save_definition(form):
            form.locator('button[type=submit]').click()
            expect(p.locator('.custom-definition-list')).to_have_count(1)

        def record():
            manager()
            p.locator(f'[data-action=customRecord][data-id="{tracker}"]').click()
            return p.locator('form[data-form=customRecord]')

        def save_record(form):
            form.locator('button[type=submit]').click()
            expect(p.locator('#custom-history-results')).to_be_visible()

        def edit_record(record_id):
            p.evaluate('async()=>{close();await customHistoryModal()}')
            p.locator(f'[data-action=customEditRecord][data-id="{record_id}"]').click()
            return p.locator('form[data-form=customRecord]')

        p.locator('[data-action=customDefine]').click()
        form = p.locator('form[data-form=customDefinition]')
        form.locator('[name=custom_name]').fill('Mood choice')
        form.locator('[name=custom_kind]').select_option('choice')
        expect(form.locator('[data-custom-number]')).to_be_hidden()
        expect(form.locator('[data-choice-row]')).to_have_count(1)
        form.locator('[data-choice-label]').fill('Bright')
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_contain_text('2–20')
        for label in ['Ordinary', '=1+1']:
            form.locator('[data-action=customChoiceAdd]').click()
            form.locator('[data-choice-label]').last.fill(label)
        save_definition(form)
        tracker = data()['definitions'][0]['id']
        first = data()['definitions'][0]['versions'][-1]
        ids = {option['label']: option['id'] for option in first['options']}
        form = record()
        expect(form.locator('[data-choice-value] input[type=radio]')).to_have_count(3)
        form.locator(f'[name=custom_value][value="{ids["Ordinary"]}"]').check()
        form.locator('[name=occurred_on]').fill('2026-11-10')
        form.locator('[name=event_time]').fill('10:20')
        form.locator('[name=custom_note]').fill('Original note')
        save_record(form)
        original = data()['records'][0]
        assert original['value'] == {'option_id': ids['Ordinary'], 'label': 'Ordinary'}
        assert original['definition_version'] == 1

        form = definition()
        ordinary = form.locator(f'[data-choice-row="{ids["Ordinary"]}"]')
        ordinary.locator('[data-choice-label]').fill('數值')
        ordinary.locator('[data-action=customChoiceUp]').click()
        form.locator(f'[data-choice-row="{ids["Ordinary"]}"] [data-action=customChoiceDown]').click()
        save_definition(form)
        assert data()['records'][0] == original
        assert data()['definitions'][0]['versions'][-1]['options'][1]['id'] == ids['Ordinary']
        form = record()
        before_time = form.locator('[name=event_time]').input_value()
        form.locator('[data-action=customSameLast]').click()
        expect(form.locator(f'[name=custom_value][value="{ids["Ordinary"]}"]')).to_be_checked()
        assert form.locator('[name=event_time]').input_value() == before_time
        save_record(form)
        assert data()['records'][-1]['value']['label'] == '數值'
        expect(p.locator('#custom-history-results')).to_contain_text('數值')
        assert not p.locator('#custom-history-results').get_by_text('Number', exact=True).count()

        form = definition()
        used = form.locator(f'[data-choice-row="{ids["Ordinary"]}"]')
        expect(used.locator('[data-action=customChoiceRemoveAsk]')).to_be_disabled()
        used.locator('[data-action=customChoiceToggle]').click()
        save_definition(form)
        expect(p.locator('.custom-definition-list')).to_have_count(1)
        p.evaluate('async()=>{close();await customHistoryModal()}')
        expect(p.locator('#custom-history-results')).to_contain_text('Ordinary (inactive)')
        form = record()
        assert not form.locator(f'[name=custom_value][value="{ids["Ordinary"]}"]').count()
        form.locator(f'[name=custom_value][value="{ids["=1+1"]}"]').check()
        save_record(form)

        form = edit_record(original['id'])
        expect(form.locator('[name=custom_rebind]')).not_to_be_checked()
        form.locator('[name=custom_note]').fill('Edited using the original version')
        save_record(form)
        saved = next(row for row in data()['records'] if row['id'] == original['id'])
        assert saved['definition_version'] == 1 and saved['value']['label'] == 'Ordinary'
        form = edit_record(original['id'])
        form.locator('[name=custom_rebind]').check()
        form.locator(f'[name=custom_value][value="{ids["Bright"]}"]').check()
        expect(form.locator('[data-choice-rebind-warning]')).to_contain_text('Ordinary')
        expect(form.locator('[name=custom_rebind_confirm]')).not_to_be_checked()
        form.locator('button[type=submit]').click()
        assert next(row for row in data()['records'] if row['id'] == original['id']) == saved
        form.locator('[name=custom_rebind_confirm]').check()
        save_record(form)
        rebound = next(row for row in data()['records'] if row['id'] == original['id'])
        assert rebound['definition_version'] == 3 and rebound['value']['label'] == 'Bright'
        assert rebound['created_at'] == original['created_at'] and rebound['id'] == original['id']

        form = definition()
        form.locator('[data-action=customChoiceAdd]').click()
        form.locator('[data-choice-label]').last.fill('Temporary')
        temporary = form.locator('[data-choice-row]').last.get_attribute('data-choice-row')
        row = form.locator(f'[data-choice-row="{temporary}"]')
        row.locator('[data-action=customChoiceRemoveAsk]').click()
        row.locator('[data-action=customChoiceRemoveKeep]').click()
        row.locator('[data-action=customChoiceRemoveAsk]').click()
        row.locator('[data-action=customChoiceRemoveNow]').click()
        assert not form.locator(f'[data-choice-row="{temporary}"]').count()
        for label in ['Alpha', 'Beta', 'Gamma']:
            form.locator('[data-action=customChoiceAdd]').click()
            form.locator('[data-choice-label]').last.fill(label)
        used = form.locator(f'[data-choice-row="{ids["Ordinary"]}"]')
        used.locator('[data-action=customChoiceToggle]').click()
        used.locator('[data-action=customChoiceToggle]').click()
        save_definition(form)
        latest = data()['definitions'][0]['versions'][-1]
        alpha = next(option['id'] for option in latest['options'] if option['label'] == 'Alpha')
        form = record()
        expect(form.locator('[data-choice-value] select')).to_be_visible()
        form.locator('[data-choice-value] select').select_option(alpha)
        form.locator('[name=custom_note]').fill('Unsaved draft remains here')
        form.locator('[data-action=customChoiceManage]').click()
        form.locator('[data-action=customChoiceManageKeep]').click()
        expect(form.locator('[name=custom_note]')).to_have_value('Unsaved draft remains here')
        form.locator('[data-action=customChoiceManage]').click()
        form.locator('[data-action=customChoiceManageNow]').click()
        expect(p.locator('form[data-form=customDefinition]')).to_be_visible()
        assert len(data()['records']) == 3
        form = p.locator('form[data-form=customDefinition]')
        form.locator('[data-choice-label]').last.fill('ＢＲＩＧＨＴ')
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_contain_text('unique')
        expect(form.locator('[data-choice-label]').last).to_have_value('ＢＲＩＧＨＴ')
        assert data()['definitions'][0]['versions'][-1] == latest
        form.locator('[data-choice-label]').last.fill('Gamma')
        form.locator('[name=custom_kind]').select_option('number')
        expect(form.locator('[data-choice-editor]')).to_be_hidden()
        expect(form.locator('[data-custom-number]')).to_be_visible()
        form.locator('[name=custom_kind]').select_option('choice')
        save_definition(form)

        manager()
        p.locator('[data-action=customExport][data-id=csv]').click()
        with p.expect_download() as task:
            p.locator('[data-custom-download]').click()
        rows = list(csv.DictReader(io.StringIO(Path(task.value.path()).read_text(encoding='utf-8-sig'))))
        assert len(rows) == 3 and all(row['選項編號'] for row in rows)
        assert any(row['數值或內容'] == "'=1+1" for row in rows)
        assert any(row['數值或內容'] == '數值' for row in rows)

        form = record()
        form.locator('[data-choice-value] select').select_option(alpha)
        form.locator('[name=custom_note]').fill('Keep this unchanged on a stale source')
        before = data()
        p.evaluate("()=>{meta.currentPet='choice-other';saveGuest();render()}")
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_have_text('The account or pet changed. Please reopen.')
        assert data() == before
        assert p.evaluate("CT.pet(readCustomTrackers(),'choice-other').records.length") == 0
        p.evaluate('()=>{close();meta.currentPet=__choicePet;saveGuest();render()}')

        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes = [('light', accent, 'soft') for accent in ['forest','blue','plum','clay','tide']]+[('dark',accent,surface) for surface in ['soft','black','warm'] for accent in ['forest','blue','plum','clay','tide']]
        scenes = []
        for scene in ['manager', 'record']:
            if scene == 'manager':
                form = definition()
            else:
                form = record()
            for theme in themes:
                p.evaluate("([mode,accent,surface])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent,surface}));applyAppearance()}", list(theme))
                findings = p.evaluate("PawDaysControlAudit.inspect({scope:document.querySelector('.modal')}).issues.filter(i=>i.kind!=='possible-duplicate-action')")
                assert not findings, (scene, theme, findings)
            for width in [320,390,430]:
                p.set_viewport_size({'width':width,'height':844})
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            p.set_viewport_size({'width':390,'height':844})
            p.add_style_tag(content='html{font-size:200%!important}')
            assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            p.add_style_tag(content='html{font-size:100%!important}')
            bad = p.locator('.modal').evaluate("""n=>{const out=[],walk=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);while(walk.nextNode()){const t=walk.currentNode,e=t.parentElement;if(e&&!e.closest('[data-no-translate],script,style')&&e.getClientRects().length&&/[㐀-鿿]/.test(t.textContent))out.push(t.textContent)}return out}""")
            assert not bad, ('Untranslated choice UI', bad)
            scenes.append(scene)
        events = p.evaluate('__choiceOps')
        fields = {e['field'] for e in events if e['event'] in ['input','change']}
        actions = {e['action'] for e in events if e['event']=='click' and e['action']}
        assert {'custom_name','custom_kind','choice_label_0','choice_label_1','custom_value','custom_note','occurred_on','event_time','custom_rebind','custom_rebind_confirm'} <= fields
        assert {'customChoiceAdd','customChoiceUp','customChoiceDown','customChoiceToggle','customChoiceRemoveAsk','customChoiceRemoveKeep','customChoiceRemoveNow','customChoiceManage','customChoiceManageKeep','customChoiceManageNow','customSameLast'} <= actions
        assert not errors, errors
        print('P4_CHOICE_UI_EVIDENCE '+json.dumps({'engine':os.environ.get('PAWDAYS_BROWSER','chromium'),'app_sha256':hashlib.sha256((site/'app.js').read_bytes()).hexdigest(),'field_keys':sorted(fields),'action_keys':sorted(actions),'events':len(events),'scenes':scenes,'themes':20,'capabilities':15}), flush=True)
        print('PASS P4 choice UI: fifteen capabilities, canonical transactions, stable/history labels, explicit rebind, real CSV, stale-pet refusal, every new action/field and twenty themes', flush=True)
