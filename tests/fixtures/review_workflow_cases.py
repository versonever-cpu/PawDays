"""Ten incremental record-review actions; synthetic records and real local downloads."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
import json
import os
import shutil
import tempfile
from playwright.sync_api import expect
from fixtures.record_review_cases import Quiet, SEED


def run_review_workflow_cases(pw, root):
    root = Path(root)
    with tempfile.TemporaryDirectory() as td:
        site = Path(td)
        for name in ['app.js', 'backup.js', 'style.css', 'sw.js', 'offline-queue.js', 'manifest.webmanifest']:
            shutil.copy(root/name, site/name)
        shutil.copytree(root/'icons', site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=td))
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
        context = browser.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Taipei', service_workers='block', accept_downloads=True)
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
        page = context.new_page()
        page.clock.set_fixed_time('2026-11-06T12:00:00+08:00')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(origin, wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            page.evaluate(SEED)
            page.evaluate(r"""()=>{
              meta.state.diary_entries=[];
              for(let i=0;i<51;i++)meta.state.diary_entries.push({id:'flow-'+String(i).padStart(2,'0'),pet_id:meta.currentPet,occurred_on:'2026-11-0'+(1+i%5),created_at:'2026-11-01T00:00:'+String(i).padStart(2,'0')+'Z',note:(i%2?'APPLE ':'BANANA ')+i+(i===0?'\n'+('完整文字'.repeat(100))+'<script>window.__workflowXss=1</script>':'')});
              meta.state.diary_entries.push({id:'foreign-flow',pet_id:'review-pet-b',occurred_on:'2026-11-05',note:'FOREIGN PRIVATE'});
              saveGuest();render();window.__workflowOriginal=JSON.stringify(meta.state);window.__workflowStored=localStorage.getItem(STORE_KEY);
            }""")
            page.locator('[data-record-review-entry]').click()
            pane = page.locator('[data-record-review-root]')

            def action(name):
                return pane.locator(f'[data-review-action="{name}"]')

            def apply_dates(start, end):
                pane.locator('[name=review_from]').fill(start)
                pane.locator('[name=review_to]').fill(end)
                pane.locator('[data-record-review-filters] button[type=submit]').click()

            def count():
                return pane.locator('[data-review-item]').count()

            def keys():
                return pane.locator('[data-review-row]').evaluate_all('ns=>ns.map(n=>n.dataset.reviewRow)')

            def query(value):
                pane.locator('[data-review-query]').fill(value)

            def selected(n):
                expect(pane.locator('[data-review-selection]')).to_contain_text(f'勾選 {n} 筆')

            for flag, secret in [('names','藥名預設不分享'),('clinic','院所預設不分享'),('recorder','照顧測試者')]:
                query(secret)
                assert count() == 0
                pane.locator(f'[data-review-privacy={flag}]').check()
                assert count() > 0
                pane.locator(f'[data-review-privacy={flag}]').uncheck()
                assert count() == 0
            query('')
            for node in pane.locator('[name=review_source]').all():
                node.set_checked(node.get_attribute('value') == 'diary')
            apply_dates('2026-11-01', '2026-11-05')
            selected(51)
            assert count() == 20
            newest = keys()
            assert newest[0] == 'diary:flow-49:0'
            pane.locator('[data-review-order]').select_option('oldest')
            assert keys()[0] == 'diary:flow-00:0'
            pane.locator('[data-review-order]').select_option('newest')
            assert keys() == newest
            print('ok review workflow: deterministic new/old date order retains all same-day records', flush=True)

            query('apple')
            assert count() == 0  # Hidden notes cannot reveal which records match.
            pane.locator('[data-review-privacy=notes]').check()
            assert count() == 20
            expect(pane.locator('[data-review-matches]')).to_contain_text('25 筆')
            query('ＡＰＰＬＥ')
            expect(pane.locator('[data-review-matches]')).to_contain_text('25 筆')
            query('FOREIGN PRIVATE')
            assert count() == 0
            query('<script>')
            assert count() == 1
            pane.locator('[data-review-detail] summary').click()
            assert '完整文字'*100 in pane.locator('[data-review-detail]').inner_text()
            assert page.evaluate('window.__workflowXss||0') == 0
            page.evaluate("""()=>{const n=document.querySelector('[data-review-query]');window.__composingQuery=n;n.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}));n.value='完整文字';n.dispatchEvent(new InputEvent('input',{bubbles:true,isComposing:true}));}""")
            assert page.evaluate("__composingQuery===document.querySelector('[data-review-query]')")
            page.evaluate("__composingQuery.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true,data:'完整文字'}))")
            assert count() == 1
            query('apple')
            pane.locator('[data-review-privacy=notes]').uncheck()
            assert count() == 0
            pane.locator('[data-review-privacy=notes]').check()
            print('ok review workflow: NFKC search obeys every privacy toggle; full details are escaped and untruncated', flush=True)

            query('')
            action('select-none').click()
            selected(0)
            action('select-page').click()
            selected(20)
            pane.locator('[data-review-action=page][data-review-delta="1"]').click()
            assert count() == 20
            action('select-page').click()
            selected(40)
            action('clear-page').click()
            selected(20)
            pane.locator('[data-review-only-selected]').check()
            assert count() == 20
            pane.locator('[data-review-item]').first.click()
            assert count() == 19
            selected(19)
            action('clear-page').click()
            assert count() == 0
            selected(0)
            expect(action('select-page')).to_be_disabled()
            pane.locator('[data-review-only-selected]').uncheck()
            query('apple')
            action('invert-results').click()
            selected(25)
            action('invert-results').click()
            selected(0)
            action('select-page').click()
            selected(20)
            query('banana')
            selected(20)  # Searching does not silently discard hidden selections.
            action('invert-results').click()
            selected(46)
            print('ok review workflow: page selection/clear, selected-only collapse and invert apply exactly to visible results', flush=True)

            pane.locator('[data-review-export=json]').click()
            link = pane.locator('[data-review-download][download$=".json"]')
            expect(link).to_be_visible()
            with page.expect_download() as dl:
                link.click()
            exported = json.loads(Path(dl.value.path()).read_text())
            assert len(exported['records']) == 46
            assert sum('APPLE' in r['note'] for r in exported['records']) == 20
            assert sum('BANANA' in r['note'] for r in exported['records']) == 26
            assert all('FOREIGN' not in r['note'] for r in exported['records'])
            action('clear-page').click()
            expect(link).to_have_count(0)
            print('ok review workflow: actual JSON download includes hidden selections by contract; changes revoke ready link', flush=True)

            pane.locator('[data-review-range=today]').click()
            assert pane.locator('[name=review_from]').input_value() == '2026-11-06'
            assert pane.locator('[name=review_to]').input_value() == '2026-11-06'
            assert pane.locator('[data-review-query]').input_value() == ''
            pane.locator('[data-review-range=month]').click()
            assert pane.locator('[name=review_from]').input_value() == '2026-11-01'
            assert pane.locator('[name=review_to]').input_value() == '2026-11-06'
            expect(pane.locator('[data-review-direction="1"]')).to_be_disabled()
            apply_dates('2024-03-01','2024-03-01')
            pane.locator('[data-review-direction="-1"]').click()
            assert pane.locator('[name=review_from]').input_value() == '2024-02-29'
            pane.locator('[data-review-direction="1"]').click()
            assert pane.locator('[name=review_to]').input_value() == '2024-03-01'
            apply_dates('2026-01-01','2026-01-07')
            pane.locator('[data-review-direction="-1"]').click()
            assert pane.locator('[name=review_from]').input_value() == '2025-12-25'
            assert pane.locator('[name=review_to]').input_value() == '2025-12-31'
            apply_dates('1990-01-01','1990-01-07')
            expect(pane.locator('[data-review-direction="-1"]')).to_be_disabled()
            apply_dates('1990-01-03','1990-01-09')
            expect(pane.locator('[data-review-direction="-1"]')).to_be_disabled()
            print('ok review workflow: today/month and equal-length navigation handle leap day, year boundary and future/lower bounds', flush=True)

            apply_dates('2026-11-01','2026-11-05')
            pane.locator('[data-review-order]').select_option('oldest')
            for width in (320,390,430):
                page.set_viewport_size({'width':width,'height':844})
                assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            page.add_style_tag(content='html{font-size:200%}')
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            assert all(h>=43.9 for h in pane.locator('button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
            assert page.evaluate('JSON.stringify(meta.state)===__workflowOriginal && localStorage.getItem(STORE_KEY)===__workflowStored')
            # A changed source cannot be selected/exported through a stale preview.
            page.evaluate("meta.state.diary_entries[0].note+=' changed elsewhere'")
            action('invert-results').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('紀錄已變更')
            page.evaluate("meta.state.diary_entries[0].note=meta.state.diary_entries[0].note.replace(' changed elsewhere','')")
            page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');PawDaysRecordReview.open()")
            expect(pane.locator('[data-review-query]')).to_have_attribute('placeholder','Date, item or allowed notes')
            expect(action('select-page')).to_have_text('Select this page')
            page.evaluate("meta.currentPet='review-pet-b';render()")
            expect(pane).to_have_count(0)
            assert not errors, errors
            print('PASS review workflow: ten new operations, real files, privacy/isolation, mobile and unchanged stored records', flush=True)
        finally:
            context.close()
            browser.close()
            server.shutdown()
            server.server_close()
