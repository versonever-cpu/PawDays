"""Adversarial CSV export guardrails: formula prefixes, stale preview, scope and size limits.

Only synthetic guest records; no real accounts or Supabase requests.
Run: python3 tests/test_csv_export_guardrails.py
"""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    if os.environ.get("PAWDAYS_BROWSER") == "webkit":
        browser = pw.webkit.launch()
    else:
        browser = pw.chromium.launch(
            executable_path=shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome"),
            args=["--no-sandbox"],
        )
    page = browser.new_page(viewport={"width":390,"height":844},timezone_id="Asia/Taipei")
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_content((ROOT / "index.html").read_text())
    page.add_style_tag(content=(ROOT / "style.css").read_text())
    page.evaluate("""() => {
      window.PAWDAYS_CONFIG={};window.__store={};
      Object.defineProperty(window,'localStorage',{value:{
        getItem:k=>window.__store[k]??null,
        setItem:(k,v)=>window.__store[k]=v,
        removeItem:k=>delete window.__store[k]
      }});
    }""")
    page.add_script_tag(content=(ROOT / "app.js").read_text())
    page.locator("[data-action=addPet]").click()
    page.locator("[name=name]").fill("CSV 邊界測試")
    page.locator("form[data-form=pet] button:not([type=button])").click()

    # Preserve raw notes while exposing category/brand as independent, portable columns.
    # Other pets must not leak into either CSV table; derived formula text stays inert.
    fields = page.evaluate("""() => {
      const pet=currentPet();
      meta.state.pets.push({...pet,id:'csv-other-pet',name:'別隻毛孩'});
      meta.state.fund_transactions.push(
        {id:'csv-fund',pet_id:pet.id,kind:'expense',occurred_on:'2026-10-30',
         amount_minor:12345,note:'分類：醫療\\n=SUM(1,2)'},
        {id:'csv-fund-other',pet_id:'csv-other-pet',kind:'expense',
         occurred_on:'2026-10-30',amount_minor:999,note:'不應外洩'}
      );
      meta.state.health_observations.push(
        {id:'csv-obs',pet_id:pet.id,kind:'appetite',status:'finished',
         occurred_on:'2026-10-30',occurred_at:'2026-10-30T10:30:00+08:00',
         utc_offset_minutes:480,food_type:'乾糧',amount:50,unit:'g',
         event_count:null,note:'品牌：皇家\\n=HYPERLINK("https://invalid.example")'},
        {id:'csv-obs-other',pet_id:'csv-other-pet',kind:'appetite',
         status:'finished',note:'不應外洩',food_type:'秘密品牌'}
      );
      const fundRows=csvRowsForTable('fund_transactions');
      const obsRows=csvRowsForTable('health_observations');
      const funds=Object.fromEntries(CSV_SCHEMAS.fund_transactions.map((k,i)=>[k,fundRows[0][i]]));
      const obs=Object.fromEntries(CSV_SCHEMAS.health_observations.map((k,i)=>[k,obsRows[0][i]]));
      return {fundCount:fundRows.length,obsCount:obsRows.length,funds,obs,
        fundCsv:csvGenerate('fund_transactions',fundRows),
        obsCsv:csvGenerate('health_observations',obsRows),
        rawFundNote:meta.state.fund_transactions[0].note,
        rawObsNote:meta.state.health_observations[0].note
      };
    }""")
    assert fields['fundCount'] == 1 and fields['obsCount'] == 1, fields
    assert fields['funds']['category'] == '醫療', fields
    assert fields['funds']['memo'] == '=SUM(1,2)', fields
    assert fields['funds']['note'] == '分類：醫療' + chr(10) + '=SUM(1,2)', fields
    assert fields['funds']['note'] == fields['rawFundNote'], fields
    assert fields['obs']['food_brand'] == '皇家', fields
    assert fields['obs']['note_text'] == '=HYPERLINK("https://invalid.example")', fields
    assert fields['obs']['note'] == fields['rawObsNote'], fields
    assert "'=SUM(1,2)" in fields['fundCsv'], fields
    assert "'=HYPERLINK" in fields['obsCsv'], fields
    assert '不應外洩' not in fields['fundCsv'] + fields['obsCsv'], fields

    cases = [
      '=1+1', "+SUM(1,2)",
      "-10+20", "@SUM(A1:A2)", " \t=1+1", "\n@SUM(1)",
      "\ufeff=1+1", "\t=2+2"
    ]
    for value in cases:
        encoded = page.evaluate("(value) => csvSafeCell(value)", value)
        assert encoded[:2] == chr(34) + chr(39), (repr(value), repr(encoded))
        assert encoded.endswith('"'), (repr(value), repr(encoded))
    assert page.evaluate("(value) => csvSafeCell(value)", '可讀中文\n有"引號"') == '"可讀中文\n有""引號"""'

    assert page.evaluate("""() => {
      try {
        csvGenerate('diary_entries', [CSV_SCHEMAS.diary_entries.map((k,i)=>i===0?'X'.repeat(2*1024*1024):'')]);
        return false;
      } catch(e) {return e.message.includes('超過 2 MB');}
    }""")

    page.evaluate("""() => {
      const pet=currentPet();
      meta.state.diary_entries.push({
        id:'csv-edit-test',pet_id:pet.id,occurred_on:'2026-10-30',
        mood:'calm',note:'修改前'
      });
      render();
    }""")
    page.locator("#account-btn").click()
    page.locator("[data-action=csvExport]").click()
    page.locator(".modal [data-csv-table]").select_option("diary_entries")
    page.locator(".modal [data-action=csvReview]").click()
    assert page.evaluate("checkedCsvSheet().table") == "diary_entries"

    page.evaluate("""() => {
      meta.state.diary_entries.find(r=>r.id==='csv-edit-test').note='修改後';
    }""")
    assert page.evaluate("""() => {
      try {checkedCsvSheet();return false;}
      catch(e) {return e.message.includes('已變更');}
    }""")

    page.locator(".modal [data-action=csvReview]").click()
    assert page.evaluate("checkedCsvSheet().table") == "diary_entries"
    page.evaluate("""() => {
      meta.mode='cloud';meta.user={id:'different-test-user'};
      meta.cloudStatus='ready';
    }""")
    assert page.evaluate("""() => {
      try {checkedCsvSheet();return false;}
      catch(e) {return e.message.includes('帳號或毛孩');}
    }""")
    assert not errors, errors
    browser.close()
print("PASS: CSV formula, escaping, size ceiling, stale edit and account change rejected")
