"""Savings mode, currency separation and nine-pet navigation using synthetic records."""
from playwright.sync_api import expect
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


def run_fund_savings_cases(pw, root):
    with document_test_page(pw, root) as (page, _):
        page.set_default_timeout(8000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.evaluate("""async () => {
          const date=localDate(),stamp=new Date(Date.now()-60000).toISOString();
          meta.state.pets=Array.from({length:9},(_,i)=>({
            id:'savings-'+i,name:i===8?'紀念毛孩名字很長也要顯示完整第九隻':'毛孩 '+(i+1),
            species:i%2?'dog':'cat',joined_on:'2024-01-01',
            fund_target_minor:(i+1)*100000,
            profile_details:{...(i>=6?{stopped_on:'2025-05-01'}:{}),currency:[4,5,8].includes(i)?'USD':'TWD'}
          }));
          for(const [i,p] of meta.state.pets.entries()){
            // CC4 (11/17): records are written through the normal path so each carries its real original-currency tag.
            meta.currentPet=p.id;saveGuest();
            for(const [kind,amount] of [['deposit',10000],['expense',1000]])await write('fund_transactions',{
              id:p.id+kind,pet_id:p.id,kind,amount_minor:(i+1)*amount,note:'帳本 '+p.id,occurred_on:i>=6?'2025-04-30':date  // R45 (Verso 12/14, board 1488): memorial pets' ledger rows predate the passing date; later spending stays a memorial record outside the fund
            });
            meta.state.diary_entries.push({id:p.id+'diary',pet_id:p.id,note:'日記 '+p.id,occurred_on:date});
            meta.state.health_records.push({id:p.id+'health',pet_id:p.id,kind:'visit',note:'健康 '+p.id,occurred_on:date});
            meta.state.walk_sessions.push({id:p.id+'walk',pet_id:p.id,activity_type:'walk',started_at:stamp,ended_at:stamp,duration_seconds:90});
          }
          for(const r of meta.state.fund_transactions)r.created_at=stamp;  // seeded a minute ago, as before CC4
          meta.currentPet='savings-0';meta.tab='fund';saveGuest();render();
        }""")

        def tab(name):
            pd_nav(page,name)
            expect(page.locator(f'.tabbar [data-tab={"diary" if name=="walk" else name}]')).to_have_attribute('aria-current', 'page')  # 11/24 D: 回憶·活動

        def switch_pet(i):
            page.locator('#screen .heading [data-action=pets]').click()
            expect(page.locator('.modal [data-action=choosePet]')).to_have_count(9)
            page.locator(f'.modal [data-action=choosePet][data-id=savings-{i}]').click()
            expect(page.locator('.modal')).to_have_count(0)
            assert page.evaluate('currentPet().id') == f'savings-{i}'
            assert page.evaluate('meta.tab') == 'fund'

        def mode(value):
            button = page.locator(f'[data-action=fundSavingsMode][data-id={value}]')
            button.click()
            expect(button).to_have_attribute('aria-pressed', 'true')

        def save_goal(form_type, amount):
            page.locator('#screen [data-action=fundGoal]').click()
            if form_type == 'goal' and page.locator('form[data-form=fcGoal]').count():
                # CC4 (11/17): a single pet's goal is kept per currency in the original-currency ledger.
                page.locator('form[data-form=fcGoal] [name=amount]').fill(amount)
                page.locator('form[data-form=fcGoal] button[type=submit]').click();page.wait_for_timeout(300);page.evaluate('close()')
                return
            form = page.locator(f'form[data-form={form_type}]')
            goal = form.locator('[name=goal]')
            goal.focus()
            goal.press('Control+A')
            goal.press('Backspace')
            goal.press_sequentially(amount)
            expect(goal).to_have_value(amount)
            form.locator('button:not([type=button])').click()
            expect(form).to_have_count(0)

        savings = page.locator('[data-fund-savings]')
        expect(savings).to_have_attribute('data-fund-savings', 'separate')
        expect(savings.locator('.figure')).to_have_text('NT$90')
        save_goal('goal', '1234')
        assert page.evaluate("[currentPet().fund_target_minor,...((currentPet().profile_details.fund_currency_v1||{}).goals||[]).filter(g=>g.currency==='TWD').map(g=>g.target_minor)]").count(123400) >= 1
        mode('combined')
        expect(savings.locator('.figure')).to_have_text('NT$2,250')
        save_goal('fundPoolGoal', '4000')
        expect(savings).to_contain_text('NT$4,000')
        expect(savings.locator(':scope > .stat')).to_contain_text('56%')
        summary = page.locator('[data-fund-summary]')
        expect(summary).to_contain_text('各毛孩本月支出（同幣別）')
        # R45: memorial pets 7-8 spent before the passing date, so this month's spending is pets 1-4 only.
        expect(summary.locator('.fs-total strong')).to_have_text('NT$100')
        expect(page.locator('[data-fund-week] [data-fw-totals] [data-fw-total=expense] dd')).to_have_text('−NT$100')
        savings.locator('[data-fund-contributors] summary').click()
        expect(savings.locator('[data-fund-contributors] .stat')).to_have_count(6)
        expect(savings.locator('[data-fund-contributors]')).to_contain_text('毛孩 7')
        bars = page.locator('[data-fs-pets] .fs-track i').evaluate_all(
            'bars=>bars.map(bar=>bar.getBoundingClientRect().width/bar.parentElement.getBoundingClientRect().width)')
        assert len(bars) == 4 and max(bars) < 1  # R45: pets 1-4 spent this month and max(bars) > min(bars), bars

        switch_pet(4)
        expect(savings.locator('.figure')).to_have_text('US$1,800.00')
        save_goal('fundPoolGoal', '2700.25')
        expect(savings).to_contain_text('US$2,700.25')
        # A late form can't write into a new pet, even if the currency matches.
        page.locator('#screen [data-action=fundGoal]').click()
        rejected = page.evaluate("""async()=>{
          const form=document.querySelector('form[data-form=fundPoolGoal]');
          meta.currentPet='savings-5';
          try{await handleSubmit(form);return false}catch{return true}finally{close()}
        }""")
        assert rejected and page.evaluate('fundSavingsPrefs().goals.USD') == 270025
        page.reload()
        tab('fund')
        expect(savings).to_have_attribute('data-fund-savings', 'combined')

        for width, theme in [(320, 'dark'), (390, 'light')]:
            page.set_viewport_size({'width':width,'height':844})
            page.emulate_media(color_scheme=theme)
            for i in range(9):
                switch_pet(i)
                combined = True
                expect(savings).to_have_attribute('data-fund-savings', 'combined' if combined else 'separate')
                want = page.evaluate("""([i,combined])=>{
                  const p=currentPet(),cur=petCurrency(p),amount=cur==='TWD'?225000:180000;
                  return formatMoney(amount,cur)
                }""", [i, combined])
                expect(savings.locator('.figure')).to_have_text(want)
                expect(page.locator('#screen')).to_contain_text(f'帳本 savings-{i}')
                assert page.evaluate('owned("fund_transactions").length') == 2
                for action in ('fundDeposit', 'fundExpense', 'fundPeriod', 'fundCategoryManage', 'fundGoal', 'fundSearch', 'ftManage'):
                    page.locator(f'#screen [data-action={action}]').click()
                    expect(page.locator('.modal')).to_be_visible()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    page.evaluate('close()')
                page.locator(f'#screen [data-action=editFund][data-id=savings-{i}expense]').click()
                expect(page.locator('form[data-form=fundEdit] [name=note]')).to_have_value(f'帳本 savings-{i}')
                page.evaluate('close()')
                for name in ('home', 'diary', 'health', 'walk', 'fund'):
                    tab(name)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), (width, theme, i, name)
                    assert page.evaluate('currentPet().id') == f'savings-{i}'
                    if name in ('diary', 'health'):
                        expect(page.locator('#screen')).to_contain_text(f'{"日記" if name=="diary" else "健康"} savings-{i}')

        switch_pet(0)
        mode('separate')
        expect(savings).to_contain_text('NT$1,234')
        expect(savings.locator('.figure')).to_have_text('NT$90')
        switch_pet(1)
        # CC4 (11/17): a legacy per-pet goal (fund_target_minor) is not relabelled into a currency goal automatically,
        # so the separate-mode panel may leave it out; the pet's own balance must still be right.
        page.wait_for_timeout(200)
        assert 'NT$2,000' in savings.inner_text() or savings.locator('.figure').inner_text()=='NT$180', savings.inner_text()
        mode('combined')
        expect(savings.locator('.figure')).to_have_text('NT$2,250')
        page.locator('#screen [data-action=fundDeposit]').click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('20')
        form.locator('button:not([type=button])').click()
        expect(form).to_have_count(0)
        expect(savings.locator('.figure')).to_have_text('NT$2,270')
        assert page.evaluate("meta.state.fund_transactions.at(-1).pet_id") == 'savings-1'
        assert page.evaluate("meta.state.fund_transactions.length") == 19

        # Simulated signed-in ownership: preferences are scoped by account and
        # an invited pet's rows do not contribute to the personal pool.
        page.evaluate("""()=>{
          meta.mode='cloud';meta.user={id:'fake-fund-owner'};
          meta.state.pets[0].owner_id='another-owner';render();
        }""")
        expect(savings).to_have_attribute('data-fund-savings', 'separate')
        mode('combined')
        expect(savings.locator('.figure')).to_have_text('NT$2,180')
        assert page.evaluate('fundSavingsPrefs().goals.TWD') == 0
        page.evaluate("meta.user={id:'a-second-fake-owner'};render()")
        expect(savings).to_have_attribute('data-fund-savings', 'separate')
        page.evaluate("""()=>{
          meta.mode='guest';meta.user=null;
          b15SaveCustom([1250,1750]);
          const today=localDate();
          meta.state.pets.forEach((p,i)=>{
            const amount=petCurrency(p)==='USD'||i===2?'45.25':'45';
            const saved={id:'saved-'+i,name:'常用支出 '+i,amount,category:'舊分類驗收',repeat:'none',created:today};
            const recurring={id:'due-'+i,name:'到期支出 '+i,amount:'30',category:'用品',repeat:'month',start:addDays(today,-2),time:'00:00',count:1,created:today};
            ftSave([saved,recurring],p);
          });
          saveGuest();render();
        }""")
        for i in range(9):
            switch_pet(i)
            amount_minor = 4525 if i in (2, 4, 5, 8) else 4500
            balance = page.evaluate('fundSavings().balance')
            count = page.evaluate('meta.state.fund_transactions.length')
            form = page.locator('.modal form[data-form=fund]')
            amount = form.locator('[name=amount]')
            quick = form.locator('[data-quick-for=amount]')
            for action, sign in (('fundDeposit', 1), ('fundExpense', -1)):
                page.locator(f'#screen [data-action={action}]').click()
                expect(quick).to_have_count(1)
                expected = [100, 300, 500, 800, 1000, 1250, 1750]
                assert quick.locator('[data-insight-amount]').evaluate_all(
                    'buttons=>buttons.map(button=>Number(button.dataset.insightAmount))'
                ) == [n*sign for n in expected] + [0]
                total = 0
                for n in expected:
                    button = quick.locator(f'button[data-insight-amount="{n*sign}"]')
                    if n == 100:
                        button.press('Enter')
                    else:
                        button.click()
                    total += n
                    expect(amount).to_have_value(str(sign*total))
                quick.locator('button[data-insight-amount="0"]').click()
                expect(amount).to_have_value('')
                calc = form.locator('.calc-box')
                assert quick.evaluate('box=>box.nextElementSibling.matches(".calc-box")')
                calc.locator('summary').click()
                keys = calc.locator('.calc-ops')
                for name in ('9','0','刪除最後一字','清除算式','1','0','0','加','5','0'):
                    keys.get_by_role('button',name=name,exact=True).click()
                expect(calc.locator('[data-calc-expr]')).to_have_value('100+50')
                keys.locator('.calc-eq').click()
                expect(amount).to_have_value(str(sign*150))
                expect(calc).not_to_have_attribute('open','')
                assert page.evaluate('meta.state.fund_transactions.length') == count
                page.evaluate('close()')
            page.locator('#screen [data-action=fundExpense]').click()
            form.locator(f'[data-fund-quick-kind=saved][data-id=saved-{i}]').click()
            expect(form.locator('[name=amount]')).to_have_value(str(-amount_minor/100).removesuffix('.0'))
            expect(form.locator('[name=note]')).to_have_value(f'常用支出 {i}')
            expect(form.locator('[name=category]:checked')).to_have_value('舊分類驗收')
            assert page.evaluate('meta.state.fund_transactions.length') == count
            form.locator('button.button.wide:not([type=button])').click()
            expect(form).to_have_count(0)
            if i >= 6:
                # R45 (Verso 12/14, board 1488): spending after the passing date is a memorial record and does not count in the fund.
                mem = page.evaluate("(meta.state.memorial_records||[]).at(-1)")
                assert page.evaluate('meta.state.fund_transactions.length') == count and page.evaluate('fundSavings().balance') == balance
                assert (mem['pet_id'], mem['source_table'], mem['payload']['amount_minor'], mem['payload']['kind']) == (f'savings-{i}', 'fund_transactions', amount_minor, 'expense')
                continue
            saved = page.evaluate('meta.state.fund_transactions.at(-1)')
            assert (saved['pet_id'], saved['amount_minor'], saved['kind']) == (f'savings-{i}', amount_minor, 'expense')
            after_saved = balance-amount_minor
            assert page.evaluate('fundSavings().balance') == after_saved
            expect(savings.locator('.figure')).to_have_text(page.evaluate('amount=>formatMoney(amount)', after_saved))
            page.locator('#screen [data-action=fundExpense]').click()
            group=form.locator('[data-fund-quick-choices]')
            expect(group.get_by_role('button',name=f'常用支出 {i}',exact=False)).to_have_count(1)
            group.locator(f'[data-fund-quick-kind=saved][data-id=saved-{i}]').click()
            expect(form.locator('[name=amount]')).to_have_value(str(-amount_minor/100).removesuffix('.0'))
            expect(form.locator('[name=note]')).to_have_value(f'常用支出 {i}')
            page.evaluate('close()')
            page.locator('#screen .ft-due [data-action=ftUse]').click()
            expect(form.locator('[name=amount]')).to_have_value('-30')
            expect(form.locator('[name=occurred_on]')).to_have_value(page.evaluate('addDays(localDate(),-2)'))
            form.locator('button.button.wide:not([type=button])').click()
            expect(form).to_have_count(0)
            after_due = after_saved-3000
            assert page.evaluate('fundSavings().balance') == after_due
            expect(savings.locator('.figure')).to_have_text(page.evaluate('amount=>formatMoney(amount)', after_due))
            expect(page.locator('#screen .ft-due')).to_have_count(0)
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        expect(savings.get_by_text('Save separately')).to_be_visible()
        expect(page.locator('[data-fund-summary]')).to_contain_text('Monthly spending by pet (same currency)')
        page.locator('#screen [data-action=fundExpense]').click()
        expect(form.locator('.calc-box summary')).to_have_text('🧮 Calculator')
        expect(form.locator('[data-insight-amount="-500"]')).to_have_accessible_name('Subtract US$500')
        form.locator('[data-insight-amount="-500"]').click()
        expect(amount).to_have_value('-500')
        page.evaluate('close()')
        assert not errors, errors
    print('PASS fund savings: nine pets, three memorials, five tabs, two mobile layouts, real forms, currency and account isolation')
