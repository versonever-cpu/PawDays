"""Verify the five handoff cases through the production module with synthetic guest data."""
import copy
import json
import os
from pathlib import Path
import re
import shutil
import sys
import traceback

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ALPHA = "00000000-0000-4000-8000-000000000001"
BRAVO = "00000000-0000-4000-8000-000000000002"
STORE = "pawdays-v2-guest"
PET_DATE = "2026-06-20"
JOINED = "2024-02-11"
TODAY = "2026-12-06"
INITIAL = {
    "pets": [
        {"id": ALPHA, "name": "QA Alpha", "species": "cat", "joined_on": JOINED,
         "profile_details": {"stopped_on": PET_DATE, "memo": "alpha"}},
        {"id": BRAVO, "name": "QA Bravo", "species": "dog", "joined_on": JOINED,
         "profile_details": {"stopped_on": None, "memo": "bravo"}},
    ],
    "diary_entries": [{"id": "diary", "pet_id": ALPHA, "occurred_on": "2025-05-01", "note": "original"}],
    "health_records": [{"id": "weight", "pet_id": BRAVO, "kind": "weight",
                        "occurred_on": "2026-12-05", "weight_kg": 4.3, "note": "original"}],
    "walk_sessions": [{"id": "walk", "pet_id": BRAVO, "activity_type": "walk",
                       "started_at": "2026-11-29T03:00:00Z", "duration_seconds": 900}],
}


def boot(browser, english, width, bravo_date=None):
    page = browser.new_page(viewport={"width": width, "height": 844}, timezone_id="Asia/Taipei",
                            service_workers="block")
    page.clock.set_fixed_time("2026-12-06T12:00:00+08:00")

    def assets(route):
        name = route.request.url.split("?", 1)[0].removeprefix("http://127.0.0.1:8765/")
        if name == "config.js":
            route.fulfill(content_type="text/javascript", body="window.PAWDAYS_CONFIG={};")
        elif name in {"index.html", "app.js", "style.css", "backup.js", "manifest.webmanifest"}:
            route.fulfill(path=ROOT / name)
        else:
            route.abort()

    page.route("**/*", assets)
    state = copy.deepcopy(INITIAL)
    state["pets"][1]["profile_details"]["stopped_on"] = bravo_date
    page.add_init_script(f"localStorage.setItem('{STORE}',{json.dumps(json.dumps({'state': state, 'currentPet': ALPHA}))});"
                         + ("localStorage.setItem('pawdays-locale:[\"guest\",null]','en');" if english else ""))
    page.goto("http://127.0.0.1:8765/index.html")
    expect(page.locator("#screen")).to_contain_text("QA Alpha")
    return page


def tables(page):
    return page.evaluate('''(key) => Object.fromEntries(Object.entries(
        JSON.parse(localStorage.getItem(key)).state).filter(([, rows]) => rows.length))
    ''', STORE)


def choose(page, name):
    page.locator("#screen .heading [data-action=pets]").click()
    page.locator(".modal .pet-card", has_text=name).locator("[data-action=choosePet]").click()
    expect(page.locator(".modal")).to_have_count(0)


def tab(page, name):
    page.locator(f'.tabbar [data-tab="{name}"]').click()


def close(page):
    page.keyboard.press("Escape")
    expect(page.locator(".modal")).to_have_count(0)


def r251(page, english):
    choose(page, "QA Bravo")
    tab(page, "health")
    group = page.get_by_role("group", name="Record analysis" if english else "紀錄分析")
    button = group.locator("[data-action=activityPeriod]")
    expect(button).to_contain_text("2026-11-30")
    expect(button).to_contain_text(TODAY)
    button.focus()
    page.keyboard.press("Enter")
    form = page.locator('form[data-form="activityPeriod"]')
    expect(form.locator('[name="period_from"]')).to_have_value("2026-11-30")
    expect(form.locator('[name="period_to"]')).to_have_value(TODAY)
    expect(page.locator("[data-activity-report-rows]")).to_contain_text(
        re.compile("no activity records", re.I) if english else "所選期間沒有活動紀錄")
    page.locator('[data-action="activityPeriodRange"][data-id="30"]').click()
    expect(form.locator('[name="period_from"]')).to_have_value("2026-11-07")
    expect(page.locator(".activity-period-total")).to_contain_text(re.compile(r"^1\b"))
    close(page)
    expect(button).to_be_focused()


def r252(page, english):
    choose(page, "QA Bravo")
    before = tables(page)
    page.locator("#screen [data-action=petProfile]").click()
    form = page.locator('form[data-form="petEdit"]')
    date = form.locator('[name="stopped_on"]')
    save = form.locator('button[type="submit"]')
    date.fill("2024-02-10")
    save.click()
    alert = form.locator('[data-form-error][role="alert"]')
    expect(alert).to_contain_text(JOINED)
    expect(alert).to_contain_text("cannot be before" if english else "不能早於")
    expect(date).to_have_attribute("aria-invalid", "true")
    range_hint = form.locator("[data-rainbow-range]")
    expect(date).to_have_attribute("min", JOINED)
    expect(date).to_have_attribute("max", TODAY)
    expect(range_hint).to_contain_text("Allowed dates" if english else "可選範圍")
    assert alert.get_attribute("id") in date.get_attribute("aria-describedby").split()
    date.fill("2026-12-07")
    expect(alert).to_contain_text(TODAY)
    expect(alert).to_contain_text(re.compile("cannot be (after|later than)") if english else "不能晚於")
    expect(page.locator("#toast.show", has_text="cannot be before" if english else "不能早於")).to_have_count(0)
    assert tables(page) == before
    date.fill(JOINED)
    expect(alert).to_have_count(0)
    assert date.get_attribute("aria-invalid") is None
    assert date.get_attribute("aria-describedby") == range_hint.get_attribute("id")
    assert tables(page) == before
    save.click()
    expect(form).to_have_count(0)
    after = tables(page)
    assert after["pets"][0] == before["pets"][0]
    assert after["pets"][1]["profile_details"]["stopped_on"] == JOINED
    assert {k: v for k, v in after.items() if k != "pets"} == {k: v for k, v in before.items() if k != "pets"}


def r253(page, english):
    before = tables(page)
    restore = page.locator(".memorial-home [data-action=restoreMemorialMode]")
    prefix = "Restore normal mode" if english else "恢復一般模式"
    expect(restore).to_have_text(prefix)
    expect(restore).to_have_accessible_name(re.compile("^" + prefix + ".*QA Alpha"))
    restore.click()
    undo = page.locator('#screen [data-action="undoMemorialRestore"]')
    expect(undo).to_have_accessible_name(re.compile("QA Alpha"))
    expected = copy.deepcopy(before)
    expected["pets"][0]["profile_details"]["stopped_on"] = None
    assert tables(page) == expected
    choose(page, "QA Bravo")
    expect(undo).to_have_count(0)
    expect(restore).to_have_accessible_name(re.compile("^" + prefix + ".*QA Bravo"))
    assert tables(page) == expected
    restore.click()
    expect(undo).to_have_accessible_name(re.compile("QA Bravo"))
    expected["pets"][1]["profile_details"]["stopped_on"] = None
    assert tables(page) == expected
    choose(page, "QA Alpha")
    expect(undo).to_have_accessible_name(re.compile("QA Alpha"))
    undo.click()
    expect(restore).to_have_accessible_name(re.compile("^" + prefix + ".*QA Alpha"))
    expected["pets"][0]["profile_details"]["stopped_on"] = PET_DATE
    assert tables(page) == expected
    choose(page, "QA Bravo")
    undo.click()
    expect(restore).to_have_accessible_name(re.compile("^" + prefix + ".*QA Bravo"))
    assert tables(page) == before


def weight_form(page):
    choose(page, "QA Bravo")
    tab(page, "health")
    page.locator("#screen .weight-card [data-action=quickWeight], #screen [data-action=r17Hold]").first.click()
    page.locator(".modal .pd-wtools [data-action=r17Hold]").click()
    return page.locator('form[data-form="r17Hold"]')


def r254(page, english):
    form = weight_form(page)
    form.locator('[data-r26-mode="direct"]').click()
    field = form.locator('[name="r26_kg"]')
    preview = form.locator("[data-r26-direct-conversion]")
    expect(preview).to_contain_text("Enter a weight" if english else "輸入體重後")
    hint = preview.inner_text()
    expect(field).to_have_accessible_description(hint)
    field.fill("4.50")
    expect(preview).to_contain_text("4.50 kg")
    expect(preview).to_contain_text("4500 g")
    field.fill("")
    expect(preview).to_have_text(hint)
    expect(field).to_have_accessible_description(hint)
    assert len(tables(page)["health_records"]) == 1
    form.locator('button[type="submit"]').click()
    expect(form.locator('[data-form-error]')).to_be_visible()
    assert len(tables(page)["health_records"]) == 1
    field.fill("4.50")
    form.locator('button[type="submit"]').click()
    expect(form).to_have_count(0)
    saved = tables(page)["health_records"][-1]
    assert (saved["pet_id"], saved["weight_kg"]) == (BRAVO, 4.5)


def r255(page, english):
    form = weight_form(page)
    direct = form.locator('[data-r26-mode="direct"]')
    hold = form.locator('[data-r26-mode="hold"]')
    from_scale = "On the scale" if english else "直接秤"
    holding = "Holding them" if english else "抱著秤"
    direct.click()
    expect(direct).to_have_attribute("aria-pressed", "true")
    expect(hold).to_have_attribute("aria-pressed", "false")
    expect(form.get_by_role("group", name=from_scale, exact=True)).to_be_visible()
    expect(form.get_by_role("group", name=holding, exact=True)).to_have_count(0)
    assert {"r26_kg", "total", "self"}.intersection(
        form.evaluate("(f) => [...new FormData(f).keys()]")) == {"r26_kg"}
    hold.focus()
    page.keyboard.press("Tab")
    expect(form.locator('[name="r26_kg"]')).to_be_focused()
    page.keyboard.press("Tab")
    expect(form.locator('[name="occurred_on"]')).to_be_focused()

    hold.click()
    expect(direct).to_have_attribute("aria-pressed", "false")
    expect(hold).to_have_attribute("aria-pressed", "true")
    expect(form.get_by_role("group", name=holding, exact=True)).to_be_visible()
    expect(form.get_by_role("group", name=from_scale, exact=True)).to_have_count(0)
    assert {"r26_kg", "total", "self"}.intersection(
        form.evaluate("(f) => [...new FormData(f).keys()]")) == {"total", "self"}
    hold.focus()
    for name in ("total", "self", "occurred_on"):
        page.keyboard.press("Tab")
        expect(form.locator(f'[name="{name}"]')).to_be_focused()
    form.locator('[name="total"]').fill("75.50")
    form.locator('[name="self"]').fill("76")
    form.locator('button[type="submit"]').click()
    expect(form.locator('[data-form-error]')).to_be_visible()
    assert len(tables(page)["health_records"]) == 1
    form.locator('[name="self"]').fill("71")
    expect(form.locator("[data-r17-hold]")).to_contain_text("4.50")
    form.locator('button[type="submit"]').click()
    expect(form).to_have_count(0)
    saved = tables(page)["health_records"][-1]
    assert (saved["pet_id"], saved["weight_kg"]) == (BRAVO, 4.5)
    assert all(raw not in json.dumps(saved) for raw in ("75.50", '"total"', '"self"', '"71"'))


if __name__ == "__main__":
    cases = [r251, r252, r253, r254, r255]
    selected = set(sys.argv[1:])
    failures = []
    engine = os.environ.get("PAWDAYS_BROWSER", "chromium")
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if engine == "webkit" else pw.chromium.launch(
            executable_path=shutil.which("chromium"), args=["--no-sandbox"])
        for case in cases:
            if selected and case.__name__ not in selected:
                continue
            for english, width in [(False, 390), (True, 320)]:
                label = f"{case.__name__.upper()} {engine} {'en' if english else 'zh-TW'} {width}px"
                page = boot(browser, english, width, "2026-08-09" if case is r253 else None)
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                try:
                    case(page, english)
                    assert not errors, errors
                    print(f"PASS {label}", flush=True)
                except Exception:
                    failures.append(label)
                    print(f"FAIL {label}", flush=True)
                    traceback.print_exc()
                finally:
                    page.context.close()
        browser.close()
    sys.exit(bool(failures))
