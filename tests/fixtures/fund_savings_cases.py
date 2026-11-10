"""Savings mode, currency separation and nine-pet navigation using synthetic records."""
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def run_fund_savings_cases(pw, root):
    with document_test_page(pw, root) as (page, _):
        page.set_default_timeout(8000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.evaluate("""() => {
          const date=localDate(),stamp=new Date().toISOString();
          meta.state.pets=Array.from({length:9},(_,i)=>({
            id:'savings-'+i,name:i===8?'紀念毛孩名字很長也要顯示完整第九隻':'毛孩 '+(i+1),
            species:i%2?'dog':'cat',joined_on:'2024-01-01',
            fund_target_minor:(i+1)*100000,
            profile_details:{...(i>=6?{stopped_on:'2025-05-01'}:{}),currency:[4,5,8].includes(i)?'USD':'TWD'}
          }));
          for(const [i,p] of meta.state.pets.entries()){
            for(const [kind,amount] of [['deposit',10000],['expense',1000]])meta.state.fund_transactions.push({
              id:p.id+kind,pet_id:p.id,kind,amount_minor:(i+1)*amount,note:'帳本 '+p.id,occurred_on:date,created_at:stamp
            });
            meta.state.diary_entries.push({id:p.id+'diary',pet_id:p.id,note:'日記 '+p.id,occurred_on:date});
            meta.state.health_records.push({id:p.id+'health',pet_id:p.id,kind:'visit',note:'健康 '+p.id,occurred_on:date});
            meta.state.walk_sessions.push({id:p.id+'walk',pet_id:p.id,activity_type:'walk',started_at:stamp,ended_at:stamp,duration_seconds:90});
          }
          meta.currentPet='savings-0';meta.tab='fund';saveGuest();render();
        }""")

        def tab(name):
            page.locator(f'.tabbar [data-tab={name}]').click()
            expect(page.locator(f'.tabbar [data-tab={name}]')).to_have_attribute('aria-current', 'page')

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
            form = page.locator(f'form[data-form={form_type}]')
            form.locator('[name=goal]').fill(amount)
            form.locator('button:not([type=button])').click()
            expect(form).to_have_count(0)

        savings = page.locator('[data-fund-savings]')
        expect(savings).to_have_attribute('data-fund-savings', 'separate')
        expect(savings.locator('.figure')).to_have_text('NT$90')
        save_goal('goal', '1234')
        assert page.evaluate('currentPet().fund_target_minor') == 123400
        mode('combined')
        expect(savings.locator('.figure')).to_have_text('NT$900')
        save_goal('fundPoolGoal', '2000')
        expect(savings).to_contain_text('NT$2,000')
        expect(savings.locator('.stat')).to_contain_text('45%')
        expect(page.locator('[data-fund-summary]')).to_contain_text('各毛孩本月支出')
        bars = page.locator('[data-fs-pets] .fs-track i').evaluate_all(
            'bars=>bars.map(bar=>bar.getBoundingClientRect().width/bar.parentElement.getBoundingClientRect().width)')
        assert len(bars) == 6 and max(bars) < 1 and max(bars) > min(bars), bars

        switch_pet(4)
        expect(savings.locator('.figure')).to_have_text('US$990.00')
        save_goal('fundPoolGoal', '1700.25')
        expect(savings).to_contain_text('US$1,700.25')
        # A late form can't write into a new pet, even if the currency matches.
        page.locator('#screen [data-action=fundGoal]').click()
        rejected = page.evaluate("""async()=>{
          const form=document.querySelector('form[data-form=fundPoolGoal]');
          meta.currentPet='savings-5';
          try{await handleSubmit(form);return false}catch{return true}finally{close()}
        }""")
        assert rejected and page.evaluate('fundSavingsPrefs().goals.USD') == 170025
        page.reload()
        tab('fund')
        expect(savings).to_have_attribute('data-fund-savings', 'combined')

        for width, theme in [(320, 'dark'), (390, 'light')]:
            page.set_viewport_size({'width':width,'height':844})
            page.emulate_media(color_scheme=theme)
            for i in range(9):
                switch_pet(i)
                combined = i < 6
                expect(savings).to_have_attribute('data-fund-savings', 'combined' if combined else 'separate')
                want = page.evaluate("""([i,combined])=>{
                  const p=currentPet(),cur=petCurrency(p),amount=combined?(i<4?90000:99000):(i+1)*9000;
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
        expect(savings).to_contain_text('NT$2,000')
        mode('combined')
        expect(savings.locator('.figure')).to_have_text('NT$900')
        page.locator('#screen [data-action=fundDeposit]').click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('20')
        form.locator('button:not([type=button])').click()
        expect(form).to_have_count(0)
        expect(savings.locator('.figure')).to_have_text('NT$920')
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
        expect(savings.locator('.figure')).to_have_text('NT$830')
        assert page.evaluate('fundSavingsPrefs().goals.TWD') == 0
        page.evaluate("meta.user={id:'a-second-fake-owner'};render()")
        expect(savings).to_have_attribute('data-fund-savings', 'separate')
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        expect(savings.get_by_text('Save separately')).to_be_visible()
        expect(page.locator('[data-fund-summary]')).to_contain_text('Monthly spending by pet')
        assert not errors, errors
    print('PASS fund savings: nine pets, three memorials, five tabs, two mobile layouts, real forms, currency and account isolation')
