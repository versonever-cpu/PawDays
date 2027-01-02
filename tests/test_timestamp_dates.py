"""A stored timestamp must be shown on the owner's own day. In Taiwan anything saved before 08:00 used to get the day before
(the UTC day); west of Greenwich an evening record got the day after. Fake data, guest mode; the cloud reads are stubbed."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from fixtures.document_browser_cases import document_test_page
from fixtures.record_photo_cases import pd_nav

# zone, the moment everything is saved, that moment's local day, the day the old code showed
CASES = [('Asia/Taipei', '2026-12-30T22:30:00.000Z', '2026-12-31', '2026-12-30'),
         ('America/Los_Angeles', '2026-12-31T05:30:00.000Z', '2026-12-30', '2026-12-31')]


def run(pw, zone, at, day, wrong):
    with document_test_page(pw, ROOT, zone) as (p, _):
        errors = []; p.on('pageerror', lambda e: errors.append(str(e))); p.clock.set_fixed_time(at)
        assert p.evaluate('localDate()') == day, 'the test clock must be in the zone under test'
        p.locator('[data-action=addPet]').click(); p.locator('[name=name]').fill('假狗日期'); p.locator('form[data-form=pet] button:not([type=button])').click()
        p.evaluate("""async at=>{const id=currentPet().id,c=document.createElement('canvas');c.width=c.height=4;const blob=await new Promise(r=>c.toBlob(r,'image/png'));
          await idbPut('td-photo',blob);await idbPut('td-photo2',blob);meta.state.media_assets=[{id:'td-photo',pet_id:id,diary_id:null,object_path:'local:td-photo',mime_type:'image/png',size_bytes:blob.size,file_name:'fake.png',created_at:at}];meta.state.media_assets.push({...meta.state.media_assets[0],id:'td-photo2',object_path:'local:td-photo2'});
          meta.state.medications=[{id:'td-med',pet_id:id,name:'假保健品',dose:'一顆',instructions:'',active:true,created_at:at}];
          meta.state.health_records=[{id:'td-health',pet_id:id,kind:'checkup',occurred_on:localDate(),note:'假健檢',created_at:at}];saveGuest();render()}""", at)
        # record search: the medicine is found on its own day and not on the neighbouring one
        pd_nav(p, 'diary'); p.locator('[data-action=recordSearch]').click(); p.locator('[name=search_type]').select_option('medication')
        def found(d):
            p.locator('[name=search_from]').fill(d); p.locator('[name=search_to]').fill(d); p.locator('form[data-form=recordSearch] button[type=submit]').click()
            return p.locator('#record-search-results .entry').count()
        assert found(day) == 1, ('medicine missing on its own day', zone)
        assert found(wrong) == 0, ('medicine found on the wrong day', zone)
        # photos of a record: the picker and the side-by-side comparison
        p.evaluate("close();meta.tab='health';render()"); p.locator('[data-action=rpOpen]').first.click(); p.locator('[data-rp-field=table]').select_option('health_records'); p.locator('[data-rp-field=record]').select_option('td-health')
        pick = p.locator('label:has([data-rp-pick="td-photo"])'); expect(pick).to_contain_text(day); expect(pick).not_to_contain_text(wrong)
        for n in ('td-photo', 'td-photo2'): p.locator(f'[data-rp-pick="{n}"]').check()
        p.locator('[data-action=rpCompare]').click(); expect(p.locator('.rp-compare figcaption')).to_have_text([day, day])
        # a record without its own date (older or imported data) is listed under the owner's day it was saved
        p.evaluate("at=>{close();meta.state.health_records.push({id:'td-undated-record',pet_id:currentPet().id,kind:'checkup',note:'沒有日期的假健檢',created_at:at});saveGuest();meta.tab='health';render()}", at)
        p.locator('[data-action=rpOpen]').first.click(); p.locator('[data-rp-field=table]').select_option('health_records')
        option = p.locator('[data-rp-field=record] option[value="td-undated-record"]').text_content(); assert day in option and wrong not in option, ('record list', zone, option)
        p.evaluate('close()')
        # invites, archive deletion day
        for lang, label in (('zh-Hant', '建立於 '), ('en', 'Created ')):
            text = p.evaluate("([at,lang])=>{const key='pawdays-locale:'+appearanceScope(),old=localStorage.getItem(key);if(lang==='en')localStorage.setItem(key,lang);const html=b18InviteList('p',[{id:'i',created_at:at,expires_at:new Date(Date.parse(at)+864e5).toISOString()}]);if(old===null)localStorage.removeItem(key);else localStorage.setItem(key,old);return html}", [at, lang])
            assert label + day in text and wrong not in text, text
        text = p.evaluate("""async at=>{retentionOwnsPet=()=>true;getClient=async()=>({});retentionArchiveRows=async()=>[{source_table:'health_records',id:'a',record_on:'2026-01-05',row_data:{kind:'checkup'},purge_after:at}];
          await retentionArchiveSheet();return document.querySelector('.retention-archive-list').innerText}""", at); assert day in text and wrong not in text, text
        # documents: an undated file sorts by the owner's day it was added; the dated file sits on the day the old code used
        for flip in (False, True):  # both input orders, so each side of the comparison is exercised
            p.evaluate("""async([at,wrong,late,flip])=>{close();const doc=(id,date,t)=>({id,pet_id:currentPet().id,category:DOC_TYPES[0][0],title:id,doc_date:date,note:'',mime_type:'application/pdf',size_bytes:9,file_name:id+'.pdf',created_at:new Date(t).toISOString()}),t=Date.parse(at);
              const docs=[doc('td-undated','',t),doc('td-dated',wrong,t+(late?36e5:-36e5))];saveDocs(flip?docs.reverse():docs);await docPutMany(['td-undated','td-dated'].map(id=>({id,mime:'application/pdf',bytes:new TextEncoder().encode('%PDF-1.4\\n')})))}""", [at, wrong, day > wrong, flip])
            assert p.evaluate('petDocs(currentPet().id).map(d=>d.id)') == (['td-undated', 'td-dated'] if day > wrong else ['td-dated', 'td-undated']), ('document list', zone)
            p.evaluate("handleAction('petDocuments')"); p.locator('[data-docb-entry]').click(); pane = p.locator('[data-document-browser]')
            newest = ['td-undated', 'td-dated'] if day > wrong else ['td-dated', 'td-undated']
            for order, want in (('newest', newest), ('oldest', newest[::-1])):
                pane.locator('[data-docb-filter=order]').select_option(order); got = pane.locator('article[data-docb-id]').evaluate_all('n=>n.map(x=>x.dataset.docbId)'); assert got == want, (zone, order, got)
        # the lost poster's album names each photo by its day
        p.evaluate("close();meta.photoUrls={...meta.photoUrls,'td-photo':'data:image/gif;base64,R0lGODlhAQABAAAAACw='};handleAction('lostPoster')"); p.locator('[data-b20-main=album]').click()
        name = p.locator('[data-b20-album="td-photo"]').get_attribute('aria-label'); assert name == '照片 ' + day, name
        assert not errors, errors
    print(f'PASS timestamp days: {zone}')


with sync_playwright() as pw:
    for case in CASES: run(pw, *case)
