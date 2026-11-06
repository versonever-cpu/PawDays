"""PD-16 share-draft editing, privacy, real text files and asynchronous result guards."""
from pathlib import Path
import json
import re
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def run_share_review_cases(pw, root):
    root=Path(root)
    source=(root/'features/share-review.js').read_text().rstrip()
    begin,end='/* SHARE_REVIEW_GENERATED_BEGIN */','/* SHARE_REVIEW_GENERATED_END */'
    app=(root/'app.js').read_text()
    assert app.count(begin)==app.count(end)==1
    assert app[app.index(begin):app.index(end)+len(end)]==begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysShareReview.install();\n"+end
    with document_test_page(pw,root) as (page,_):
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.evaluate("""()=>{meta.state.pets=[{id:'sr-a',name:'假審閱毛孩',species:'cat',joined_on:'2024-01-01'},{id:'sr-b',name:'另一隻假毛孩',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='sr-a';meta.tab='health';saveGuest();render();window.__srOriginal=JSON.stringify(meta.state);window.__srStored=localStorage.getItem(STORE_KEY);window.__srRevoked=[];const revoke=URL.revokeObjectURL.bind(URL);URL.revokeObjectURL=url=>{__srRevoked.push(url);revoke(url)};window.__srCopy=[];window.__srShares=[];}""")
        text='【基本資料】\n毛孩：假審閱毛孩🐾\n晶片號碼：900123456789012\n\n【這次的狀況】\nPRIVATE PHONE 0912000000\n<script>window.__srInjected=1</script>\n\n【用藥】\n假藥名：由飼主輸入'
        def show(value=text):
            page.evaluate("value=>shareTextModal('假分享內容',value,'偽資料審閱')",value)
            expect(page.locator('[data-share-review]')).to_be_visible()
            page.locator('.sr-tools>summary').click()
        def tool(key):return page.locator(f'[data-sr-action="{key}"]')
        def value():return page.locator('#care-handoff-text').input_value()
        def fill(value):page.locator('#care-handoff-text').fill(value)
        def status():return page.locator('[data-sr-status]')
        def select(needle):page.locator('#care-handoff-text').evaluate('(n,s)=>{n.focus();const at=n.value.indexOf(s);if(at<0)throw Error("missing selection");n.setSelectionRange(at,at+s.length)}',needle)
        def downloaded(key='txt'):
            tool(key).click()
            link=page.locator('[data-sr-download]');expect(link).to_be_visible()
            with page.expect_download() as task:link.click()
            return Path(task.value.path()).read_bytes(),link.get_attribute('href')

        show()
        expect(page.locator('[data-sr-origin]')).to_contain_text('2026')
        assert not page.evaluate('sheetHasUnsavedChanges(document.querySelector(".modal"))')
        expect(page.locator('[data-sr-count]')).to_contain_text(str(len(text))+' 字元')
        page.locator('[data-sr-preview]>summary').click()
        assert page.locator('[data-sr-preview-text]').text_content()==text
        assert page.evaluate('window.__srInjected||0')==0
        expect(tool('undo')).to_be_disabled();expect(tool('redo')).to_be_disabled()
        fill(text+'\n手動甲');fill(text+'\n手動乙')
        tool('undo').click();assert value()==text+'\n手動甲'
        tool('redo').click();assert value()==text+'\n手動乙'
        tool('restore').click();assert value()==text
        tool('undo').click();assert value()==text+'\n手動乙'
        tool('undo').click();fill(text+'\n新分支');expect(tool('redo')).to_be_disabled()
        select('PRIVATE PHONE 0912000000');tool('redact').click()
        assert '[已隱藏]' in value() and '0912000000' not in value() and '🐾' in value()
        tool('undo').click();assert '0912000000' in value()
        tool('redo').click();assert '0912000000' not in value()
        page.locator('#care-handoff-text').evaluate('(n)=>n.setSelectionRange(0,0)')
        before=value();tool('redact').click();expect(page.locator('[data-sr-error]')).to_contain_text('先在文字框選取')
        assert value()==before
        print('ok share review: literal read-only preview, Unicode counts, reversible editing and exact selected redaction',flush=True)

        find=page.locator('[data-sr-find]')
        find.fill('🐾');expect(page.locator('[data-sr-find-status]')).to_contain_text('找到 1 處')
        tool('find-next').click()
        assert page.locator('#care-handoff-text').evaluate('n=>n.value.slice(n.selectionStart,n.selectionEnd)')=='🐾'
        find.fill('not present');expect(tool('find-next')).to_be_disabled()
        page.locator('[data-sr-paragraph]').select_option(label='【用藥】')
        tool('section').click()
        selected_text=page.locator('#care-handoff-text').evaluate('n=>n.value.slice(n.selectionStart,n.selectionEnd)')
        assert '假藥名' in selected_text and 'PRIVATE PHONE' not in selected_text
        raw,_=downloaded('txt-selection');assert raw.decode('utf-8-sig')==selected_text
        expect(page.locator('[data-sr-download]')).to_have_attribute('download', re.compile(r'_selection\.txt$'))
        assert page.locator('[data-sr-file-preview] pre').text_content()==selected_text
        select('假審閱毛孩');tool('redact').click()
        raw,_=downloaded('json');draft=json.loads(raw)
        assert draft['schema']=='pawdays-share-text' and draft['text']==value()
        assert '假審閱毛孩' not in raw.decode('utf-8')
        assert set(draft)=={'schema','version','title','generated_at','draft_version_at','notice','text'}
        assert json.loads(page.locator('[data-sr-file-preview] pre').text_content())==draft
        print('ok share review: exact search, current section selection, excerpt TXT, portable JSON draft and exact prepared-file preview',flush=True)

        search_text='【章】\nA needle x\n\nB needle y\n'
        show(search_text)
        find.fill('needle');expect(page.locator('[data-sr-find-status]')).to_contain_text('找到 2 處')
        tool('find-next').click();first=page.locator('#care-handoff-text').evaluate('n=>n.selectionStart')
        tool('find-prev').click();last=page.locator('#care-handoff-text').evaluate('n=>n.selectionStart');assert last>first
        tool('find-next').click();assert page.locator('#care-handoff-text').evaluate('n=>n.selectionStart')==first
        line=page.locator('[data-sr-line]');line.fill('２');tool('line').click()
        assert page.locator('#care-handoff-text').evaluate('n=>n.value.slice(n.selectionStart,n.selectionEnd)')=='A needle x\n'
        for bad in ['0','1.5','999999']:
            line.fill(bad);tool('line').click();expect(line).to_have_attribute('aria-invalid','true')
            assert line.input_value()==bad and value()==search_text
        line.fill('4');tool('line').click();expect(line).not_to_have_attribute('aria-invalid','true')
        assert page.locator('#care-handoff-text').evaluate('n=>n.value.slice(n.selectionStart,n.selectionEnd)')=='B needle y\n'
        assert not page.evaluate('sheetHasUnsavedChanges(document.querySelector(".modal"))')
        spaced='【章】\n\n\n\n原文  不改字\n\n\n尾段'
        show(spaced);tool('normalize').click();assert value()=='【章】\n\n原文  不改字\n\n尾段'
        tool('undo').click();assert value()==spaced
        tool('redo').click();assert value()=='【章】\n\n原文  不改字\n\n尾段'
        show(text)
        print('ok share review: literal next/previous wrap, full-width line selection and validation, reversible blank-line cleanup',flush=True)

        raw,url=downloaded();assert raw.startswith(b'\xef\xbb\xbf') and raw.decode('utf-8-sig')==value()
        fill(value()+'\n檔案需更新');expect(page.locator('[data-sr-download]')).to_have_count(0)
        assert page.evaluate('(u)=>__srRevoked.includes(u)',url)
        page.locator('.share-options>summary').click()
        page.locator('[data-share-part=chip]').uncheck()
        expect(page.locator('[data-share-warning]')).to_be_visible()
        expect(tool('txt')).to_be_disabled();expect(tool('undo')).to_be_disabled()
        page.locator('[data-action=applyShareFilter]').click()
        assert '900123456789012' not in value()
        expect(tool('undo')).to_be_disabled();expect(tool('redo')).to_be_disabled()
        raw,_=downloaded();assert '900123456789012' not in raw.decode('utf-8-sig')
        print('ok share review: genuine UTF-8 TXT download, edited links revoked, filters reset history without resurrecting excluded data',flush=True)

        page.locator('[data-action=prepareCareDocument]').click()
        html_link=page.locator('[data-care-document] a[download]');expect(html_link).to_be_visible()
        html_url=html_link.get_attribute('href')
        page.locator('#care-handoff-text').evaluate("n=>n.value+=' silent programmatic change'")
        downloads=[];page.on('download',lambda d:downloads.append(d))
        html_link.click()
        expect(page.locator('[data-care-document] a')).to_have_count(0)
        expect(page.locator('[data-sr-error]')).to_contain_text('重新準備列印文件')
        assert not downloads and page.evaluate('(u)=>__srRevoked.includes(u)',html_url)
        print('ok share review: stale printable link is blocked even when another script edits without an input event',flush=True)

        page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{__srCopy.push(text)}}});undefined")
        select('假分享' if '假分享' in value() else '假審閱毛孩')
        expected=page.locator('#care-handoff-text').evaluate('n=>n.value.slice(n.selectionStart,n.selectionEnd)')
        tool('copy-selection').click();expect(status()).to_contain_text('選取文字已複製')
        assert page.evaluate('__srCopy.at(-1)')==expected
        page.evaluate("navigator.clipboard.writeText=async()=>{throw new DOMException('synthetic denied','NotAllowedError')};undefined")
        page.locator('[data-action=copyCareHandoff]').click();expect(status()).to_contain_text('尚未複製')
        assert page.evaluate('__srCopy.length')==1
        page.evaluate("Object.defineProperty(navigator,'share',{configurable:true,writable:true,value:async payload=>{__srShares.push(payload)}});undefined")
        page.locator('[data-action=shareCareText]').click();expect(status()).to_contain_text('流程已結束')
        assert page.evaluate('__srShares.at(-1).text')==value()
        assert '假審閱毛孩' not in page.evaluate('__srShares.at(-1).title')
        page.evaluate("navigator.share=async()=>{throw new DOMException('synthetic cancelled','AbortError')};undefined")
        page.locator('[data-action=shareCareText]').click();expect(status()).to_contain_text('已取消分享')
        page.evaluate("navigator.share=async()=>{throw new DOMException('synthetic failure','DataError')};undefined")
        page.locator('[data-action=shareCareText]').click();expect(status()).to_contain_text('分享未完成')
        page.evaluate('navigator.share=undefined;undefined')
        page.locator('[data-action=shareCareText]').click();expect(status()).to_contain_text('沒有系統分享')
        assert page.evaluate('__srCopy.length')==1
        print('ok share review: copy failures are truthful; success/cancel/failure/unsupported native sharing never silently copies',flush=True)

        page.evaluate("navigator.share=()=>{window.__srShareCalls=(window.__srShareCalls||0)+1;return new Promise(resolve=>{window.__srResolveShare=resolve})};undefined")
        page.locator('[data-action=shareCareText]').click();expect(status()).to_contain_text('正在開啟')
        page.evaluate("void handleAction('shareCareText')")
        assert page.evaluate('__srShareCalls')==1
        fill(value()+'\n等候時修改')
        page.evaluate('__srResolveShare()')
        expect(status()).to_contain_text('文字已更新')
        page.evaluate("navigator.clipboard.writeText=()=>new Promise(resolve=>{window.__srResolveCopy=resolve});undefined")
        page.locator('[data-action=copyCareHandoff]').click()
        expect(status()).to_contain_text('正在複製')
        page.locator('[data-share-part="1"]').uncheck()
        expect(page.locator('[data-share-warning]')).to_be_visible()
        page.evaluate('__srResolveCopy()')
        expect(status()).to_contain_text('分享項目已更新')
        expect(page.locator('[data-action=copyCareHandoff]')).to_be_disabled()
        page.locator('[data-action=keepShareEdits]').click()
        page.locator('[data-action=copyCareHandoff]').click()
        expect(status()).to_contain_text('正在複製')
        show('【新視窗】\n另一份假文字')
        page.evaluate('__srResolveCopy()')
        assert status().inner_text()==''
        assert not page.locator('#toast').evaluate("n=>n.classList.contains('show')")
        print('ok share review: duplicate actions, edits during pending share and late clipboard results cannot update another draft',flush=True)

        large='【長文】\n'+('中文🐾 <script>不執行</script>\n'*600)
        show(large)
        page.locator('[data-sr-preview]>summary').click()
        assert page.locator('[data-sr-preview-text]').text_content()==large
        raw,_=downloaded();assert raw.decode('utf-8-sig')==large
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
        expect(page.locator('[data-sr-download]')).to_have_count(0)
        for width in (320,390,430):
            page.set_viewport_size({'width':width,'height':844})
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        page.add_style_tag(content='html{font-size:200%}')
        assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        assert all(h>=43.9 for h in page.locator('[data-share-review] button:visible,[data-share-review] summary:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
        assert page.evaluate('JSON.stringify(meta.state)===__srOriginal && localStorage.getItem(STORE_KEY)===__srStored')
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
        show('【English draft】\nOriginal owner wording')
        expect(tool('txt')).to_have_text('Prepare TXT download')
        page.evaluate("navigator.share=()=>new Promise(resolve=>{window.__srResolveShare=resolve});undefined")
        page.locator('[data-action=shareCareText]').click()
        page.evaluate("meta.currentPet='sr-b';render()")
        expect(page.locator('[data-share-review]')).to_have_count(0)
        page.evaluate('__srResolveShare()')
        expect(page.locator('[data-share-review]')).to_have_count(0)
        page.evaluate("meta.currentPet='sr-a';localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
        for action in ['vetSummary','careHandoff']:
            page.evaluate('(key)=>handleAction(key)',action)
            expect(page.locator('[data-share-review]')).to_have_count(1)
            page.locator('.sr-tools>summary').click()
            raw,_=downloaded();assert raw.decode('utf-8-sig')==value()
        assert page.evaluate('JSON.stringify(meta.state)===__srOriginal')
        assert not errors,errors
        print('PASS share review: drafts, privacy history, real files, failure states, mobile/English, isolation and unchanged source records',flush=True)
