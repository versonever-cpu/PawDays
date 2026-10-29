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
    page.locator("form[data-form=pet] button").click()

    cases = [
      '=HYPERLINK("https://invalid.example")', "+SUM(1,2)",
      "-10+20", "@SUM(A1:A2)", " \t=1+1", "\n@SUM(1)",
      "\ufeff=1+1", "\x00=1+1"
    ]
    for value in cases:
        encoded = page.evaluate("(value) => csvSafeCell(value)", value)
        assert encoded.startswith('"\\''), (repr(value), repr(encoded))
        assert encoded.endswith('"'), (repr(value), repr(encoded))
    assert page.evaluate("(value) => csvSafeCell(value)", '可讀中文\n有"引號"') == '"可讀中文\n有""引號"""'

    assert page.evaluate("""() => {
      try {
        csvGenerate('diary_entries', [CSV_SCHEMAS.diary_entries.map(()=>'X'.repeat(2*1024*1024))]);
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
