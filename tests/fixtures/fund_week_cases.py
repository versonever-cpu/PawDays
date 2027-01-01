"""Weekly fund activity, quick amounts, pet scope and phone layout with guest fixtures."""
import csv
import io
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from fixtures.document_browser_cases import document_test_page


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()


def run_fund_week_cases(pw, root):
    with document_test_page(pw, root) as (page, _):
        page.set_default_timeout(8000)
        page.clock.set_fixed_time('2026-11-06T13:00:00+08:00')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))

        def add_pet(name, species):
            page.locator('.modal [data-action=addPet], #screen [data-action=addPet]').click()
            form = page.locator('form[data-form=pet]')
            form.locator('[name=name]').fill(name)
            form.locator('[name=species]').select_option(species)
            form.locator('button[type=submit]').click()
            expect(form).to_have_count(0)
            return page.evaluate('currentPet().id')

        a = add_pet('假貓阿果', 'cat')
        page.locator('#screen .heading [data-action=pets]').click()
        b = add_pet('假狗小松', 'dog')
        page.evaluate(r"""async([a,b])=>{
          meta.state.pets.push({id:'week-mem',name:'假紀念毛孩',species:'cat',joined_on:'2024-01-01',profile_details:{stopped_on:'2025-05-01'}},
            {id:'week-usd',name:'假美元長名字毛孩',species:'cat',joined_on:'2024-01-01',profile_details:{currency:'USD'}});
          const add=(id,pet_id,kind,occurred_on,amount_minor,note)=>meta.state.fund_transactions.push({
            id,pet_id,kind,occurred_on,amount_minor,note,created_at:occurred_on+'T04:00:00Z'});
          // CC4 (11/17): real records carry their original currency; write them through the normal path, then keep the seeded times.
          const put=async(id,pet_id,kind,occurred_on,amount_minor,note)=>{const was=meta.currentPet;meta.currentPet=pet_id;await write('fund_transactions',{id,pet_id,kind,occurred_on,amount_minor,note});meta.currentPet=was;
            const r=meta.state.fund_transactions.find(x=>x.id===id);if(r)r.created_at=occurred_on+'T04:00:00Z'};
          await put('previous',a,'deposit','2026-10-30',10000,'前一週存入');
          await put('previous-month',a,'expense','2026-10-13',3000,'分類：醫療\n上月支出');
          await put('sunday',a,'expense','2026-11-01',1250,'分類：醫療\n週日看診');
          await put('older-b',b,'expense','2026-11-04',30000,'分類：用品\n新玩具');
          await put('today-b',b,'expense','2026-11-06',15025,'分類：醫療\n=HYPERLINK("fake")');
          await put('today-mem','week-mem','expense','2026-11-06',7300,'未分類支出');
          await put('today-usd','week-usd','deposit','2026-11-06',12345,'美元分開');
          add('future',a,'deposit','2026-11-07',99999900,'未來日期');
          add('foreign','other-account-pet','deposit','2026-11-06',99999900,'帳外資料');
          for(const id of [a,b]){
            meta.state.diary_entries.push({id:id+'-journal',pet_id:id,occurred_on:localDate(),note:'日記 '+id,mood:'happy'});
            meta.state.health_records.push({id:id+'-health',pet_id:id,occurred_on:localDate(),note:'健康 '+id,kind:'visit'});
            meta.state.walk_sessions.push({id:id+'-walk',pet_id:id,started_at:new Date().toISOString(),ended_at:new Date().toISOString(),duration_seconds:360,activity_type:'walk'});
          }
          changePet(a);saveGuest();
        }""", [a, b])
        page.locator('.tabbar [data-tab=fund]').click()
        week = page.locator('[data-fund-week]')
        main_month = page.locator('[data-fund-summary]')
        expect(week.locator('h3')).to_have_text('本週總覽')
        expect(main_month.locator('h3')).to_contain_text('本月統計')
        assert page.evaluate("""() => {
          const w=document.querySelector('[data-fund-week]'), m=document.querySelector('[data-fund-summary]');
          const entry=document.querySelector('[data-fund-entry-actions]'), more=document.querySelector('button[data-action=fundWeekCommand]');
          const ledger=[...document.querySelectorAll('#screen .section-row')].find(e=>e.textContent.includes('基金流水帳'));
          const after=(a,b)=>Boolean(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING);
          return after(entry,w)&&after(w,ledger)&&after(ledger,m)&&!!more&&!m.querySelector('[data-ft]')&&m.querySelectorAll('.fs-total [data-fs-vs]').length===1&&m.querySelectorAll('[data-fm-cat]').length===1;
        }""")
        # R45 (Verso 12/14, board 1488): week-mem passed on 2025-05-01, so its 11/06 spending is a memorial record outside the fund.
        assert page.evaluate("(meta.state.memorial_records||[]).filter(r=>r.pet_id==='week-mem'&&r.source_table==='fund_transactions'&&r.payload.amount_minor===7300).length")==1
        assert not page.evaluate("meta.state.fund_transactions.some(r=>r.id==='today-mem'||r.pet_id==='week-mem')")
        expect(week.locator('[data-fw-range]')).to_contain_text('今天 1 筆')
        expect(week.locator('[data-fw-pet-scope]')).to_have_text('同幣別毛孩')
        expect(week.locator('[data-fw-group]')).to_have_count(2)
        expect(week.locator('[data-fw-group="week-mem"]')).to_have_count(0)
        for excluded in ('future', 'foreign', 'today-usd'):
            expect(week.locator(f'[data-fw-record="{excluded}"]')).to_have_count(0)

        def metrics(deposit, expense, net):
            for key, amount in zip(('deposit', 'expense', 'net'), (deposit, expense, net)):
                expect(week.locator(f'[data-fw-totals] [data-fw-total={key}] dd')).to_have_text(amount)

        def control(key):
            return week.locator(f'[data-fw-control={key}]')

        def command(key):
            return week.locator(f'[data-action=fundWeekCommand][data-id="{key}"]')

        def ids():
            return week.locator('[data-fw-record]').evaluate_all('rs=>rs.map(r=>r.dataset.fwRecord)')

        def close():
            page.locator('.modal [data-action=close]').click()

        def open_filters():
            tools = week.locator('[data-fw-tools]')
            if tools.get_attribute('open') is None:
                tools.locator('summary').click()

        metrics('NT$0', '−NT$462.75', '−NT$462.75')
        expect(week.locator('[data-fw-comparison]')).to_contain_text('−NT$562.75')
        week.locator('[data-fw-categories] summary').click()
        expect(week.locator('[data-fw-categories] li').first).to_contain_text('−NT$300')
        expect(week.locator('[data-fw-categories] li')).to_have_count(2)
        open_filters()
        command('previous').click()
        expect(week.locator('h3')).to_have_text('每週總覽')
        assert ids() == ['previous']
        command('next').click()
        assert len(ids()) == 3
        control('anchor').fill('2026-11-07')
        assert control('anchor').evaluate('e=>e.validity.rangeOverflow')
        expect(week.locator('[data-fw-range]')).to_contain_text('2026-11-01')
        control('anchor').fill('2026-10-30')
        expect(week.locator('[data-fw-range]')).to_contain_text('2026-10-25')
        assert ids() == ['previous']
        command('current').click()
        expect(week.locator('[data-fw-range]')).to_contain_text('2026-11-01')
        control('days').select_option('today')
        assert set(ids()) == {'today-b'}
        control('pet').select_option(b)
        assert ids() == ['today-b']
        expect(week.locator('[data-fw-pet-scope]')).to_have_text('只看 假狗小松')
        expect(week.locator('[data-fw-range]')).to_contain_text('今天 1 筆')
        control('kind').select_option('deposit')
        expect(week.locator('[data-fw-empty]')).to_contain_text('沒有符合')
        control('kind').select_option('expense')
        control('days').select_option('week')
        control('category').select_option('c:用品')
        assert ids() == ['older-b']
        control('query').fill('新玩')
        assert ids() == ['older-b']
        control('query').fill('不存在')
        expect(week.locator('[data-fw-empty]')).to_be_visible()
        expect(control('query')).to_be_focused()
        command('reset').click()
        assert len(ids()) == 3
        control('group').select_option('day')
        assert week.locator('[data-fw-group]').evaluate_all('ns=>ns.map(n=>n.dataset.fwGroup)') == ['2026-11-06','2026-11-04','2026-11-01']
        control('order').select_option('old')
        assert week.locator('[data-fw-group]').evaluate_all('ns=>ns.map(n=>n.dataset.fwGroup)') == ['2026-11-01','2026-11-04','2026-11-06']
        control('pet').select_option(b)
        control('kind').select_option('expense')
        with page.expect_download() as download:
            command('csv').click()
        file = download.value
        assert file.suggested_filename == 'PawDays_fund_2026-11-01.csv'
        records = list(csv.DictReader(io.StringIO(Path(file.path()).read_text(encoding='utf-8-sig'))))
        assert [row['amount'] for row in records] == ['-300', '-150.25'], [(row['amount'],row.get('currency'),row.get('original_minor')) for row in records]
        # CC4 (11/17): seeded legacy rows carry no original-currency tag, so the CSV must not claim one for them.
        assert all(row['pet'] == '假狗小松' and row['currency'] in ('TWD','','unknown','未知') for row in records), [row['currency'] for row in records]
        assert records[1]['note'].startswith("'=HYPERLINK")
        command('period').click()
        expect(page.locator('form[data-form=fundPeriod] [name=period_from]')).to_have_value('2026-11-01')
        expect(page.locator('form[data-form=fundPeriod] [name=period_to]')).to_have_value('2026-11-06')
        expect(page.locator('.modal')).to_contain_text('假貓阿果')
        close()
        # CC4 (11/17) validates every stored row on each write, so the synthetic other-account row (already shown to stay out of
        # every view above) is removed before the first edit; a real guest store never holds another account's rows.
        page.evaluate("meta.state.fund_transactions=meta.state.fund_transactions.filter(r=>r.id!=='foreign');saveGuest();render()")
        week.locator('[data-fw-group="2026-11-06"] summary').click()
        command('edit|today-b').click()
        assert page.evaluate('currentPet().id') == b
        form = page.locator('form[data-form=fundEdit]')
        expect(form.locator('[name=amount]')).to_have_value('-150.25')
        form.locator('[name=note]').fill('調整後的假支出')
        form.locator('button[type=submit]').click()
        expect(form).to_have_count(0)
        assert page.evaluate("fundParts(meta.state.fund_transactions.find(r=>r.id==='today-b')).note") == '調整後的假支出'
        expect(week.locator('[data-fw-tools]')).not_to_have_attribute('open','')
        assert week.locator('[data-fw-group]').first.get_attribute('data-fw-group') == b

        # Open the real deposit form. Spaces, comma variants, undo, invalid input and a real signed save.
        page.locator('[data-fund-entry-actions] [data-action=fundDeposit]').click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=note]').fill('測試空白鍵')
        form.locator('[name=amount]').fill('12')
        form.locator('[data-quick-custom]').click()
        field = form.locator('[name=quick_amounts]')
        expect(field).to_have_attribute('inputmode','text')
        field.fill('330 550，１２００、2500　4200')
        field.press('Enter')
        expect(field).to_have_count(0)
        expect(form.locator('[name=amount]')).to_have_value('12')
        expect(form.locator('[name=note]')).to_have_value('測試空白鍵')
        form.locator('[data-insight-amount="330"]').click()
        expect(form.locator('[name=amount]')).to_have_value('342')
        form.locator('[data-quick-custom]').click()
        field.fill('1 2 3 4 5 6')
        form.locator('[data-quick-save]').click()
        expect(field).to_be_visible()
        assert field.evaluate('e=>e.validationMessage')
        field.fill('invalid, 55')
        form.locator('[data-quick-save]').click()
        expect(field).to_be_visible()
        form.locator('[data-quick-cancel]').click()
        expect(form.locator('[data-insight-amount="550"]')).to_be_visible()
        form.locator('button[type=submit], button:not([type])').last.click()
        expect(form).to_have_count(0)
        assert page.evaluate("meta.state.fund_transactions.some(r=>r.kind==='deposit'&&r.amount_minor===34200&&r.note==='測試空白鍵')")
        page.locator('[data-action=quickAmounts]').click()
        form = page.locator('form[data-form=quickAmounts]')
        expect(form.locator('[name=quick_amounts]')).to_have_value('330, 550, 1200, 2500, 4200')
        form.locator('[name=quick_amounts]').fill('560 880')
        form.locator('button[type=submit]').click()
        expect(form).to_have_count(0)
        page.locator('[data-fund-entry-actions] [data-action=fundExpense]').click()
        form = page.locator('form[data-form=fund]')
        form.locator('[data-insight-amount="-560"]').click()
        expect(form.locator('[name=amount]')).to_have_value('-560')
        form.locator('[name=note]').fill('支出快捷驗證')
        form.locator('button[type=submit], button:not([type])').last.click()
        expect(form).to_have_count(0)
        assert page.evaluate("meta.state.fund_transactions.some(r=>r.kind==='expense'&&r.amount_minor===56000&&fundParts(r).note==='支出快捷驗證')")
        page.locator('[data-action=quickAmounts]').click()
        form = page.locator('form[data-form=quickAmounts]')
        form.locator('[name=quick_amounts]').fill(' ')
        form.locator('button[type=submit]').click()
        expect(form).to_have_count(0)
        assert page.evaluate('b15Custom().length') == 0

        # Change the pet using the actual chooser. English, local Monday start, scope isolation and layout.
        page.locator('#screen .heading [data-action=pets]').click()
        page.locator('.modal [data-action=choosePet][data-id=week-usd]').click()
        expect(week.locator('[data-fw-range]')).to_contain_text('USD')
        expect(week.locator('[data-fw-pet-scope]')).to_have_text('只看 假美元長名字毛孩')
        metrics('+US$123.45','US$0.00','+US$123.45')
        assert ids() == ['today-usd']
        page.locator('#screen .heading [data-action=pets]').click()
        page.locator(f'.modal [data-action=choosePet][data-id="{a}"]').click()
        page.evaluate("""()=>{
          localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');
          localStorage.setItem(dpKey(),JSON.stringify({week:'mon'}));render();
        }""")
        expect(week.locator('h3')).to_have_text('This week at a glance')
        expect(week.locator('[data-fw-range]')).to_contain_text('2026-11-02')
        expect(week.locator('[data-fw-pet-scope]')).to_have_text('Pets in this currency')
        expect(main_month.locator('h3')).to_contain_text('Monthly statistics')
        assert 'sunday' not in ids()
        open_filters()
        expect(week.locator('[data-fw-tools] summary')).to_have_text('Dates and filters')
        expect(control('query')).to_have_accessible_name('Search this week’s notes')
        expect(control('anchor')).to_have_accessible_name('Jump to the week of a date')
        page.set_viewport_size({'width':320,'height':760})
        assert page.locator('#screen').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        page.set_viewport_size({'width':390,'height':844})
        shots = os.environ.get('PAWDAYS_FUND_WEEK_SCREENSHOTS')
        for theme in ('light','dark'):
            page.evaluate("(mode)=>{const prefs=appearancePrefs();localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({...prefs,mode}));render()}",theme)
            for name in ('home','diary','health','walk','fund'):
                pd_nav(page,name)
                expect(page.locator(f'.tabbar [data-tab={"diary" if name=="walk" else name}]')).to_have_attribute('aria-current','page')  # 11/24 D: 回憶·活動
                assert page.locator('#screen').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                assert page.evaluate('currentPet().id') == a
                if name=='fund' and week.locator('[data-fw-tools]').get_attribute('open') is not None:
                    week.locator('[data-fw-tools] summary').click()
                if shots:
                    Path(shots).mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(Path(shots)/f'{theme}-{name}.png'),animations='disabled')
        assert not errors,errors
        print('PASS weekly fund: 15 actions and reports, two real pet forms, signed transactions, date/currency/pet scope, CSV, two themes and five tabs')


if __name__ == '__main__':
    with sync_playwright() as playwright:
        run_fund_week_cases(playwright, Path(__file__).resolve().parents[2])
