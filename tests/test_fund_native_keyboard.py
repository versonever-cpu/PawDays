"""iPhone fund entry: native number input on tap, not a keypad below the form.

Chromium/WebKit verify DOM behavior and focus, not the physical iPhone keyboard.
Only synthetic guest data are used.
"""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = (pw.webkit.launch() if os.getenv("PAWDAYS_BROWSER") == "webkit"
        else pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome"), args=["--no-sandbox"]))
    page = browser.new_page(viewport={"width":390,"height":844}, timezone_id="Asia/Taipei", is_mobile=True, has_touch=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_content((ROOT / "index.html").read_text())
    page.add_style_tag(content=(ROOT / "style.css").read_text())
    page.evaluate("""() => {
        window.__store={};window.PAWDAYS_CONFIG={};
        Object.defineProperty(window,'localStorage',{value:{
          getItem:k=>__store[k]??null,
          setItem:(k,v)=>__store[k]=v,
          removeItem:k=>delete __store[k]
        }});
    }""")
    page.add_script_tag(content=(ROOT / "app.js").read_text())
    page.locator("[data-action=addPet]").click()
    page.locator("form[data-form=pet] [name=name]").fill("金額測試貓")
    page.locator("form[data-form=pet] button:not([type=button])").last.click()
    page.locator(".tabbar [data-tab=fund]").click()

    def type_amount(field,value):
        # WebKit can clear a prefilled number when Playwright replaces it with fill().
        field.focus()
        field.press("Control+A")
        field.press("Backspace")
        field.press_sequentially(value)
        expect(field).to_have_value(value)

    def verify_native(form_name, amount_name="amount"):
        sheet = page.locator(".modal")
        amount = page.locator(f"form[data-form={form_name}] [name={amount_name}]")
        assert amount.get_attribute("type") == "number"
        assert amount.get_attribute("inputmode") == "numeric"
        assert amount.get_attribute("data-native-keypad") == "1"
        assert amount.get_attribute("enterkeyhint") == "done"
        assert sheet.locator(".numpad").count() == 0, "No off-screen keypad in fund"
        amount.tap()
        assert amount.evaluate("(el) => document.activeElement===el")
        assert amount.get_attribute("inputmode") != "none"
        return amount

    page.locator("#screen [data-action=fundExpense]").click()
    amount = verify_native("fund")
    type_amount(amount,"1e3")
    page.locator("form[data-form=fund] button:not([type=button])").last.click()
    expect(page.locator("form[data-form=fund] [data-form-error]")).to_contain_text("整數")
    assert page.evaluate("meta.state.fund_transactions.length") == 0
    type_amount(amount,"369")
    page.locator("form[data-form=fund] button:not([type=button])").last.click()
    page.locator("form[data-form=fund]").wait_for(state="detached")
    rows = page.evaluate("meta.state.fund_transactions")
    assert len(rows) == 1 and rows[0]["amount_minor"] == 36900, rows

    page.locator("#screen [data-action=fundDeposit]").click()
    amount = verify_native("fund")
    type_amount(amount,"1000")
    page.locator("form[data-form=fund] button:not([type=button])").last.click()
    page.locator("form[data-form=fund]").wait_for(state="detached")
    rows = page.evaluate("meta.state.fund_transactions")
    assert len(rows) == 2
    assert sum(r["amount_minor"] if r["kind"]=="deposit" else -r["amount_minor"] for r in rows)==63100, rows

    expense_id = [r["id"] for r in rows if r["kind"] == "expense"][0]
    page.locator(f'[data-action=editFund][data-id="{expense_id}"]').click()
    amount = verify_native("fundEdit")
    assert amount.input_value() == "-369"
    type_amount(amount,"370")
    page.locator("form[data-form=fundEdit] button[type=submit]").click()
    page.locator("form[data-form=fundEdit]").wait_for(state="detached")
    assert page.evaluate("(rid)=>meta.state.fund_transactions.find(r=>r.id===rid).amount_minor", expense_id)==37000

    page.locator("#screen [data-action=fundGoal]").click()
    if page.locator("form[data-form=fcGoal]").count():
        # Since CC4 (11/17) the guest savings goal lives in the original-currency ledger, one goal per currency.
        amount = page.locator("form[data-form=fcGoal] [name=amount]")
        assert amount.get_attribute("inputmode") == "numeric" and amount.get_attribute("data-native-keypad") == "1" and amount.get_attribute("enterkeyhint") == "done"
        assert page.locator(".modal .numpad").count() == 0
        amount.tap();assert amount.evaluate("(el) => document.activeElement===el")
        type_amount(amount,"20000");page.locator("form[data-form=fcGoal] button[type=submit]").click();page.wait_for_timeout(400)
        assert [g["target_minor"] for g in page.evaluate("currentPet().profile_details.fund_currency_v1.goals") if g["currency"]=="TWD"]==[2000000]
        page.evaluate("close()")
    else:
        amount = verify_native("goal","goal")
        type_amount(amount,"20000")
        page.locator("form[data-form=goal] button:not([type=button])").last.click()
        page.locator("form[data-form=goal]").wait_for(state="detached")
        assert page.evaluate("currentPet().fund_target_minor") == 2000000

    # Group splits already produce exact cents; editing only the note must not
    # block saving, round the amount, or touch another member's share.
    page.evaluate("""async () => {
        const p=currentPet();  // written through the normal path so the CC4 original-currency tag and its metadata are real
        await write('fund_transactions',{id:'split-cents',pet_id:p.id,kind:'expense',amount_minor:33334,note:'分類：用品\\n群組共同支出',occurred_on:localDate()});
        await write('fund_transactions',{id:'split-subunit',pet_id:p.id,kind:'expense',amount_minor:33,note:'分類：用品\\n小額分攤',occurred_on:localDate()});
        render();
    }""")
    for rid, original in [('split-cents',33334),('split-subunit',33)]:
        page.locator(f'[data-action=editFund][data-id="{rid}"]').click()
        f = page.locator('form[data-form=fundEdit]')
        amount = f.locator('[name=amount]')
        assert amount.get_attribute('inputmode') == 'decimal', 'Existing cents need a native decimal key'
        assert amount.get_attribute('data-native-keypad') == '1'
        assert amount.get_attribute('step') == '0.01'
        expect(amount).to_have_value(str(-original / 100))
        assert page.locator('.modal .numpad').count() == 0
        amount.tap()
        assert amount.evaluate('(el)=>document.activeElement===el')
        f.locator('[name=note]').fill('只更新備註，保留分攤金額')
        f.locator('button[type=submit]').click()
        f.wait_for(state='detached')
        assert page.evaluate('(id)=>meta.state.fund_transactions.find(r=>r.id===id).amount_minor',rid)==original
    assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='split-cents').amount_minor")==33334
    # Decimal edits use integer cents, including values prone to float rounding.
    page.locator('[data-action=editFund][data-id="split-subunit"]').click()
    f = page.locator('form[data-form=fundEdit]')
    type_amount(f.locator('[name=amount]'),'1e3')
    f.locator('button[type=submit]').click()
    expect(f.locator('[data-form-error]')).to_contain_text('科學記號')
    assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='split-subunit').amount_minor")==33
    type_amount(f.locator('[name=amount]'),'1.15')
    f.locator('button[type=submit]').click()
    f.wait_for(state='detached')
    assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='split-subunit').amount_minor")==115
    assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='split-cents').amount_minor")==33334
    assert page.evaluate("""() => {
        const row={amount_minor:33};
        const good=[['0.01',1],['0.29',29],['1.15',115],['333.34',33334],['999999999',99999999900]];
        const bad=['1e3','0x10','1.234','-1','0','999999999.01'];
        return good.every(([value,minor])=>fundEditAmountMinor(value,row)===minor) &&
          bad.every(value=>{try{fundEditAmountMinor(value,row);return false;}catch{return true;}});
    }""")

    page.evaluate("handleAction('observation','appetite')")
    qty = page.locator("form[data-form=observation] [name=amount]")
    qty.click()
    assert qty.get_attribute("type") == "text"
    assert qty.get_attribute("inputmode") == "decimal"
    assert page.locator(".modal .numpad").count() == 0
    assert not errors, errors
    browser.close()
print("PASS fund native numeric focus, guest save/edit/goal and custom keypad isolation")
