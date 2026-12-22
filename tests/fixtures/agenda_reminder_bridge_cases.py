"""Real guest agenda/reminder controls, downloaded ICS and restore source ownership.

No cloud calls or real accounts. Direct contract commands are limited to adverse
source mutations / archive fixtures; the first follow-up and link use the UI.
"""
import hashlib
import json
import os
from pathlib import Path

from playwright.sync_api import expect

from fixtures.document_browser_cases import document_test_page
from fixtures.tracking_review_cases import seed_tracking


def _unfold_ics(raw):
    text = raw.decode("utf-8")
    assert text.endswith("\r\n")
    assert "\n" not in text.replace("\r\n", ""), "ICS must use CRLF"
    lines = text[:-2].split("\r\n")
    assert all(len(line.encode("utf-8")) <= 75 for line in lines), lines
    logical = []
    for line in lines:
        if line.startswith((" ", "\t")):
            assert logical
            logical[-1] += line[1:]
        else:
            logical.append(line)
    return logical


def run_agenda_reminder_bridge_cases(pw, root):
    root = Path(root)
    with document_test_page(pw, root) as (p, site):
        app_hash = hashlib.sha256((site / "app.js").read_bytes()).hexdigest()
        assert b"data-agenda-calendar-download" in (site / "app.js").read_bytes()
        errors, downloads = [], []
        p.on("pageerror", lambda error: errors.append(str(error)))
        p.on("download", lambda download: downloads.append(download))
        # document_test_page first opens before yielding. Reload with our listener
        # already attached so continuation/bootstrap errors cannot be missed.
        p.reload(wait_until="domcontentloaded")
        p.wait_for_selector("[data-action=addPet]")
        assert not errors, ("bootstrap", errors)
        seed_tracking(p)
        assert p.evaluate("localDate()") == "2026-11-09"
        p.evaluate("""()=>{
          meta.state.health_records=[];meta.state.health_observations=[];
          meta.state.media_assets=[];meta.currentPet='wb-a';meta.tab='health';
          window.__abrHealth=JSON.stringify(meta.state.health_records);
          window.__abrOp=0;saveGuest();render();
        }""")
        pane = p.locator("[data-visit-agenda]")
        action = lambda key: pane.locator('[data-va-action="' + key + '"]')
        field = lambda key: pane.locator('[data-va-field="' + key + '"]')
        p.locator("[data-action=visitAgendaOpen]").click()
        action("new").click()
        field("reason").fill("FAKE reminder bridge acceptance")
        field("when").fill("2026-11-10T09:30")
        action("add-followup").click()
        fid = pane.locator("[data-va-followup]").get_attribute("data-va-followup")
        label = "原文 follow-up 😀 " + "主人核對的事項" * 12
        private_note = "PRIVATE FAKE NOTES; keep owner text, no treatment inferred"
        field("flabel-" + fid).fill(label)
        field("fwhen-" + fid).fill("2026-11-10T23:15")
        field("fnote-" + fid).fill(private_note)
        action("save").click()
        expect(pane.locator("[data-va-status]")).to_contain_text("Saved on this device")
        pane.locator('[data-va-action=link-reminder][data-va-id="' + fid + '"]').click()
        action("reminder-confirm").click()
        expect(pane.locator("[data-va-status]")).to_contain_text("Saved on this device")
        agenda_id, rid = p.evaluate("""()=>{const a=currentPet().profile_details.visit_agenda.agendas[0];
          return [a.id,a.followups[0].reminder_id]}""")

        def visit_rows():
            return p.evaluate("upcomingVisits().filter(r=>r._agenda_followup)")

        def health_unchanged():
            assert p.evaluate("JSON.stringify(meta.state.health_records)===__abrHealth")

        def tab(name):
            p.evaluate("close()")
            p.locator('.tabbar [data-tab="' + name + '"]').click()

        def open_calendar():
            tab("health")
            card = p.locator('[data-agenda-reminder="' + rid + '"]')
            expect(card).to_be_visible()
            card.locator("[data-action=agendaReminderCalendar]").click()
            expect(p.locator("[data-agenda-include-note]")).not_to_be_checked()

        def prepare():
            p.locator("[data-action=agendaReminderPrepare]").click()
            link = p.locator("[data-agenda-calendar-download]")
            expect(link).to_be_visible()
            return link

        def download_ics(link):
            with p.expect_download() as task:
                link.click()
            assert task.value.suggested_filename == "pawdays-follow-up.ics"
            return Path(task.value.path()).read_bytes()

        def revoked(url):
            return p.evaluate("async url=>{try{await fetch(url);return false}catch{return true}}", url)

        def mutate_agenda(status="planned", followup="pending", offset=480, injection=False):
            p.evaluate("""v=>{const pet=currentPet(),VA=PawDaysVisitAgenda,doc=pet.profile_details.visit_agenda;
              const a=JSON.parse(JSON.stringify(doc.agendas[0]));a.status=v.status;
              a.followups[0].state=v.followup;a.followups[0].utc_offset_minutes=v.offset;
              if(v.injection){a.followups[0].label='OWNER;comma,slash\\\\中文😀'.repeat(5)+'\\r\\nBEGIN:VEVENT\\r\\nSUMMARY:INJECTED';
                a.followups[0].note='PRIVATE;comma,slash\\\\中文😀'.repeat(8)+'\\r\\nEND:VEVENT\\r\\nBEGIN:VALARM';}
              const ctx={mode:'guest',user_id:null,pet_id:pet.id,pets:meta.state.pets,
                records:{health_records:meta.state.health_records,health_observations:meta.state.health_observations},documents:[]};
              pet.profile_details={...pet.profile_details,visit_agenda:VA.apply(doc,ctx,
                {op_id:'abr-edit-'+(++__abrOp),base:doc.revision,kind:'save',id:a.id,values:a},new Date().toISOString())};saveGuest();
            }""", {"status": status, "followup": followup, "offset": offset, "injection": injection})

        assert len(visit_rows()) == 1
        assert visit_rows()[0]["next_visit_at"] == "2026-11-10T15:15:00.000Z"
        health_unchanged()
        for name in ("home", "health"):
            tab(name)
            card = p.locator('[data-agenda-reminder="' + rid + '"]')
            expect(card).to_be_visible()
            expect(card.locator("[data-no-translate]")).to_have_text(label)
        open_calendar()
        raw = download_ics(prepare())
        lines = _unfold_ics(raw)
        assert "UID:" + rid + "@pawdays.local" in lines
        assert "DTSTART:20261110T151500Z" in lines
        assert sum(line == "BEGIN:VEVENT" for line in lines) == 1
        assert not any(line.startswith("DESCRIPTION:") for line in lines)
        assert private_note.encode() not in raw
        assert "SUMMARY:" + label in lines

        p.locator("[data-agenda-include-note]").check()
        link = prepare()
        private_raw = download_ics(link)
        assert any(line.startswith("DESCRIPTION:PRIVATE FAKE NOTES") for line in _unfold_ics(private_raw))
        old_url = link.get_attribute("href")
        p.locator("[data-agenda-include-note]").uncheck()
        expect(p.locator("[data-agenda-calendar-download]")).to_have_count(0)
        assert revoked(old_url), "Removing notes must invalidate the prepared private file"
        public_raw = download_ics(prepare())
        assert not any(line.startswith("DESCRIPTION:") for line in _unfold_ics(public_raw))
        print("PASS agenda bridge: normal follow-up/link UI, actual home/health cards, no fabricated health row, genuine ICS and note-toggle privacy", flush=True)

        # The contract allows owner text with CRLF. The exported text must escape it,
        # and physical UTF-8 lines must remain <=75 octets without splitting codepoints.
        p.evaluate("close()")
        mutate_agenda(offset=-300, injection=True)
        assert p.evaluate("currentPet().profile_details.visit_agenda.agendas[0].followups[0].label.includes(String.fromCharCode(13,10))")
        p.evaluate("render()")
        open_calendar()
        p.locator("[data-agenda-include-note]").check()
        raw = download_ics(prepare())
        lines = _unfold_ics(raw)
        assert "UID:" + rid + "@pawdays.local" in lines
        assert "DTSTART:20261111T041500Z" in lines
        assert sum(line == "BEGIN:VEVENT" for line in lines) == 1
        assert sum(line == "END:VEVENT" for line in lines) == 1
        assert not any(line.startswith("BEGIN:VALARM") or line == "SUMMARY:INJECTED" for line in lines)
        assert any("\\nBEGIN:VEVENT\\nSUMMARY:INJECTED" in line for line in lines)
        assert any("\\;comma\\,slash" in line for line in lines)

        # Each state change occurs after preparation; exercise the stale link itself.
        for status, followup in (("planned", "done"), ("cancelled", "pending")):
            p.evaluate("close()")
            mutate_agenda()
            p.evaluate("render()")
            open_calendar()
            link = prepare()
            old_url = link.get_attribute("href")
            mutate_agenda(status=status, followup=followup)
            before = len(downloads)
            link.click()
            p.wait_for_timeout(100)
            assert len(downloads) == before, (status, followup, "stale link downloaded")
            assert revoked(old_url)
            assert visit_rows() == []
            for name in ("home", "health"):
                tab(name)
                expect(p.locator("[data-agenda-reminder]")).to_have_count(0)
            health_unchanged()

        mutate_agenda(status="completed")
        p.evaluate("render()")
        assert len(visit_rows()) == 1, "Completed visit can still have pending follow-ups"
        open_calendar()
        link = prepare()
        old_url = link.get_attribute("href")
        p.evaluate("""()=>{const p=currentPet(),VA=PawDaysVisitAgenda,d=p.profile_details.visit_agenda;
          const ctx={mode:'guest',user_id:null,pet_id:p.id,pets:meta.state.pets};p.profile_details={...p.profile_details,
          visit_agenda:VA.apply(d,ctx,{op_id:'abr-archive',base:d.revision,kind:'archive',id:d.agendas[0].id,values:null},new Date().toISOString())};saveGuest()}""")
        before = len(downloads)
        link.click()
        p.wait_for_timeout(100)
        assert len(downloads) == before and revoked(old_url)
        assert visit_rows() == []
        for name in ("home", "health"):
            tab(name)
            expect(p.locator("[data-agenda-reminder]")).to_have_count(0)
        health_unchanged()

        # Reuse an unarchived copy as a fresh synthetic source to check A→B→A scope.
        p.evaluate("""()=>{const p=currentPet(),d=JSON.parse(JSON.stringify(p.profile_details.visit_agenda));
          d.agendas[0].status='planned';d.agendas[0].archived_at='';p.profile_details={...p.profile_details,visit_agenda:d};saveGuest();close();render()}""")
        open_calendar()
        old_url = prepare().get_attribute("href")
        b_cards = p.evaluate("()=>{meta.currentPet='wb-b';render();const count=document.querySelectorAll('[data-agenda-reminder]').length;meta.currentPet='wb-a';render();return count}")
        assert b_cards == 0
        expect(p.locator("[data-agenda-calendar-download]")).to_have_count(0)
        assert revoked(old_url)
        health_unchanged()
        print("PASS agenda bridge: UTF-8 folding/CRLF injection, signed UTC offset, stable UID, done/cancel/archive and A→B→A revoke old links", flush=True)

        # Real originals and a real full ZIP: inspect the archive, then mutate only
        # cloned archive manifests to exercise each new domain's ownership bridge.
        p.evaluate("""async()=>{
          close();const pdf=new TextEncoder().encode('%PDF-1.4\\nFAKE bridge source\\n%%EOF');
          const docs=['a','b'].map(x=>({id:'abr-doc-'+x,pet_id:'wb-'+x,category:'checkup',title:'FAKE document '+x,
            doc_date:'2026-11-01',note:'',mime_type:'application/pdf',size_bytes:pdf.length,file_name:'fake-'+x+'.pdf',created_at:'2026-11-01T00:00:00.000Z'}));
          saveDocs(docs);await docPutMany(docs.map(d=>({id:d.id,mime:d.mime_type,bytes:pdf})));
          const canvas=document.createElement('canvas');canvas.width=2;canvas.height=2;const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));
          meta.state.media_assets=[];for(const x of ['a','b']){const id='abr-photo-'+x;await idbPut(id,blob);meta.state.media_assets.push({id,pet_id:'wb-'+x,diary_id:null,object_path:'local:'+id,mime_type:'image/png',size_bytes:blob.size,created_at:'2026-11-01T00:00:00.000Z'});}
          meta.state.health_records=['a','b'].map(x=>({id:'abr-health-'+x,pet_id:'wb-'+x,kind:'checkup',occurred_on:'2026-11-01',note:'FAKE history '+x}));
          // The shared seed intentionally contains ambiguous/invalid medication
          // dates for unrelated review tools. This archive uses two valid sources.
          const originalMed=meta.state.medications.find(m=>m.id==='wb-med-a');
          meta.state.medications=[{...originalMed,id:'wb-med-a',pet_id:'wb-a',start_on:'2026-11-01',end_on:null},
            {...originalMed,id:'foreign-med',pet_id:'wb-b',start_on:'2026-11-01',end_on:null}];
          const pet=currentPet(),VA=PawDaysVisitAgenda,TC=PawDaysTemporaryCare,now=new Date().toISOString();
          const ctx={mode:'guest',user_id:null,pet_id:pet.id,pets:meta.state.pets,records:{health_records:meta.state.health_records,health_observations:[]},documents:docs,assets:meta.state.media_assets,medications:meta.state.medications};
          let doc=pet.profile_details.visit_agenda,a=JSON.parse(JSON.stringify(doc.agendas[0]));
          a.source_refs=[VA.capture(ctx,'health_records','abr-health-a',now)];a.previous_visit=VA.capture(ctx,'health_records','abr-health-a',now);
          a.document_refs=[VA.captureDocument(ctx,'abr-doc-a',now)];a.chart_snapshots=[VA.chartSnapshot(ctx,'2026-11-01','2026-11-01','abr-chart',now)];
          doc=VA.apply(doc,ctx,{op_id:'abr-source-references',base:doc.revision,kind:'save',id:a.id,values:a},now);
          const plan={id:'abr-plan',anchor_pet_id:pet.id,title:'FAKE retained handover',start:'2026-11-09T09:00',end:'2026-11-11T18:00',utc_offset_minutes:480,
            pet_ids:[pet.id],caregiver:{name:'FAKE sitter',phone:'',responsibility:'Owner entered'},
            pet_snapshots:[TC.capturePet(ctx,pet.id,{diet:'Original diet',habits:'Original habit',notes:'Original note',contact_name:'',contact_phone:'',chip:'',source_as_of:'2026-11-01'},now)],
            packing:[],document_refs:[TC.captureDocument(ctx,'abr-doc-a',pet.id,now)],arrangements:[{id:'abr-task',pet_id:pet.id,when:'2026-11-10T09:00',utc_offset_minutes:480,
              kind:'medication',title:'Owner text',instructions:'Explicit owner instructions only',source_date:'2026-11-01',medication_id:'wb-med-a',active:true,result:null}],versions:[],imports:[],status:'active',closure:null};
          let care=TC.apply(TC.empty(),ctx,{op_id:'abr-plan-save',base:0,kind:'save',id:plan.id,values:plan},now);
          care=TC.apply(care,ctx,{op_id:'abr-result',base:care.revision,kind:'result',id:plan.id,values:{arrangement_id:'abr-task',result:{state:'unknown',actual_at:'',utc_offset_minutes:null,note:'Original result',photo_ids:['abr-photo-a'],source:'owner_local',recorded_at:now}}},now);
          care=TC.apply(care,ctx,{op_id:'abr-deliver',base:care.revision,kind:'deliver',id:plan.id,values:{version_id:'abr-version',privacy:{contacts:false,chip:false,notes:false,medication:false}}},now);
          pet.profile_details={...pet.profile_details,visit_agenda:doc,temporary_care:care};saveGuest();render();
        }""")
        p.locator("#account-btn").click()
        p.locator("[data-action=exportFull]").click()
        backup_link = p.locator(".backup-save-link")
        expect(backup_link).to_be_visible()
        with p.expect_download() as task:
            backup_link.click()
        archive_path = site / "agenda-bridge-full.zip"
        archive_path.write_bytes(Path(task.value.path()).read_bytes())
        archive_bytes = archive_path.read_bytes()
        assert archive_bytes.startswith(b"PK")
        archive_result = p.evaluate("""bytes=>{
          const original=PawDaysBackup.readZip(Uint8Array.from(bytes));inspectGuestArchive(original);
          const mutate=(fn)=>{const files=new Map(original),manifest=JSON.parse(new TextDecoder().decode(files.get('records.json'))),p=manifest.tables.pets.find(p=>p.id==='wb-a');
            fn(p.profile_details);files.set('records.json',new TextEncoder().encode(JSON.stringify(manifest)));return files};
          const cases={agenda_source:p=>p.visit_agenda.agendas[0].source_refs[0].id='abr-health-b',
            agenda_previous:p=>p.visit_agenda.agendas[0].previous_visit.id='abr-health-b',
            agenda_chart:p=>p.visit_agenda.agendas[0].chart_snapshots[0].source_ids[0]='abr-health-b',
            agenda_document:p=>p.visit_agenda.agendas[0].document_refs[0].id='abr-doc-b',
            care_document:p=>p.temporary_care.plans[0].document_refs[0].id='abr-doc-b',
            care_photo:p=>p.temporary_care.plans[0].arrangements[0].result.photo_ids=['abr-photo-b'],
            care_medication:p=>p.temporary_care.plans[0].arrangements[0].medication_id='foreign-med',
            care_avatar:p=>p.temporary_care.plans[0].pet_snapshots[0].avatar_media_id='abr-photo-b',
            delivered_photo:p=>p.temporary_care.plans[0].versions[0].arrangements[0].result.photo_ids=['abr-photo-b'],
            delivered_document:p=>p.temporary_care.plans[0].versions[0].document_refs[0].id='abr-doc-b'};
          const rejected={};for(const [key,fn]of Object.entries(cases)){try{inspectGuestArchive(mutate(fn));rejected[key]=false}catch(e){rejected[key]=/another pet/.test(e.message)}}
          const missing=inspectGuestArchive(mutate(p=>{const a=p.visit_agenda.agendas[0];a.source_refs[0].id='missing-health';a.previous_visit.id='missing-health';a.chart_snapshots[0].source_ids=['missing-health'];a.document_refs[0].id='missing-document';
            const plan=p.temporary_care.plans[0];for(const v of [plan,...plan.versions]){v.document_refs[0].id='missing-document';v.pet_snapshots[0].avatar_media_id='missing-photo';v.arrangements[0].medication_id='missing-medication';v.arrangements[0].result.photo_ids=['missing-photo'];}}));
          const p=missing.data.pets.find(p=>p.id==='wb-a'),va=p.profile_details.visit_agenda,tc=p.profile_details.temporary_care;
          return {rejected,agenda:PawDaysVisitAgenda.report(va,va.agendas[0].id,['records','documents','previous_visit','charts']),
            care:PawDaysTemporaryCare.report(tc,'abr-plan',{contacts:false,chip:false,notes:true,medication:true},'abr-version')};
        }""", list(archive_bytes))
        assert all(archive_result["rejected"].values()), archive_result["rejected"]
        assert len(archive_result["rejected"]) == 10
        assert archive_result["agenda"]["source_refs"][0]["note"] == "FAKE history a"
        assert archive_result["care"]["pets"][0]["diet"] == "Original diet"
        assert archive_result["care"]["arrangements"][0]["result"]["note"] == "Original result"
        assert not errors, errors
        print("PASS agenda bridge: actual full ZIP and inspectGuestArchive reject ten cross-pet source variants; missing historical sources retain readable frozen snapshots. app=" + app_hash, flush=True)


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        run_agenda_reminder_bridge_cases(pw, Path(__file__).resolve().parents[2])
