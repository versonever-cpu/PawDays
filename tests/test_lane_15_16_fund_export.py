"""Fund ledger lane (PD-15) and vet-pack CSV/PDF (PD-16-06).

Loads features/*.js before app.js. Fake guest data only.
PD-15-07 templates do not post until the owner confirms, and they are TWD only.
"""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def boot(page):
    page.set_content((ROOT/'index.html').read_text())
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    for name in ('features/fund-ledger.js','features/fund-templates.js','features/visit-pack-export.js','app.js'):
        page.add_script_tag(content=(ROOT/name).read_text())

with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    boot(page)
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('記帳貓');page.locator('form[data-form=pet] button').click()
    page.locator('.tabbar [data-tab=fund]').click()
    assert page.locator('.tabbar [data-tab=fund].selected').count()==1
    role=page.locator('[data-fund-role]').inner_text()
    assert '不保管資金' in role and '不提供轉帳' in role
    assert page.locator('[data-action=fundTransfer]').count()==0
    assert '記帳貓' in page.locator('[data-fund-pet]').inner_text()
    recurring=page.locator('[data-fund-recurring]').inner_text()
    assert '不會自動入帳' in recurring and '新台幣' in recurring and '尚未定案' not in recurring
    assert page.locator('.fund-month').count()==0

    def expense(amount,cat,note='',date=None,attribution=None,currency=None):
        page.locator('#screen [data-action=fundExpense]').click();form=page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill(str(amount))
        if cat:form.locator('.fund-cats label:has([value="'+cat+'"])').click()
        if note:form.locator('[name=note]').fill(note)
        if date:form.locator('[name=occurred_on]').fill(date)
        if attribution:form.locator('[name=attribution][value="'+attribution+'"]').check()
        if currency:form.locator('[name=currency]').select_option(currency)
        form.locator('button[type=submit]').click();form.wait_for(state='detached')

    expense(3000,'醫療','回診')
    expense(1000,'飼料零食')
    expense(500,'醫療',date='2026-09-15')
    parts=sorted(page.evaluate("""()=>meta.state.fund_transactions.filter(r=>r.kind==='expense').map(r=>{const p=PawDaysFundLedger.parseNote(r.note);return p.category+'|'+p.note})"""))
    assert parts==['醫療|','醫療|回診','飼料零食|'],parts
    month=page.locator('.fund-month').inner_text()
    assert 'NT$4,000' in month and '比上月多 NT$3,500' in month and '醫療' in month and '飼料零食' in month, month
    screen=page.locator('#screen').inner_text()
    assert '分類：' not in screen and '⟦' not in screen and '醫療 · 回診' in screen
    rows=page.evaluate("""()=>meta.state.fund_transactions.map(r=>({id:r.id,amount:r.amount_minor,...PawDaysFundLedger.parseNote(r.note)}))""")
    rid=[r for r in rows if r['category']=='飼料零食'][0]
    assert rid['amount']==100000
    page.locator('[data-action=editFund][data-id="'+rid['id']+'"]').click()
    assert page.locator('.fund-cats input[value=飼料零食]').is_checked()
    assert page.locator('[name=ledger_pet]').input_value()==page.evaluate('currentPet().id')
    assert page.locator('[name=attribution][value=pet]').is_checked()
    page.locator('.fund-cats label:has([value=用品])').click()
    page.locator('form[data-form=fundEdit] button[type=submit]').click()
    page.locator('form[data-form=fundEdit]').wait_for(state='detached')
    edited=page.evaluate("""id=>{const row=meta.state.fund_transactions.find(r=>r.id===id);return {amount:row.amount_minor,...PawDaysFundLedger.parseNote(row.note)}}""",rid['id'])
    assert edited['category']=='用品' and edited['note']=='' and edited['amount']==100000
    page.locator('#screen [data-action=fundDeposit]').click()
    assert page.locator('.fund-cats').count()==0
    assert page.locator('[name=attribution][value=pet]').is_checked()
    page.locator('form[data-form=fund] [name=amount]').fill('2000')
    page.locator('form[data-form=fund] button[type=submit]').click()
    page.locator('form[data-form=fund]').wait_for(state='detached')
    raw=page.evaluate("""()=>meta.state.fund_transactions.find(r=>r.kind==='deposit').note""")
    assert raw.startswith('存入\n⟦v1;') and '分類：' not in raw
    assert any(e['title']=='醫療 · 回診' for e in page.evaluate("memoryEvents('2026-10-29')"))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    page.evaluate("""()=>{
      const usd='分類：用品\\n⟦v1;ccy=USD;attr=pet;sub=100⟧';
      const books=PawDaysFundLedger.balances([{kind:'expense',amount_minor:10000,note:'看診費'},{kind:'expense',amount_minor:1000,note:usd}]);
      if(books.map(b=>b.currency).join()!=='TWD,USD'||books[0].net!==-10000||books[1].net!==-1000)throw Error(JSON.stringify(books));
      try{PawDaysFundLedger.buildRecord({kind:'expense',amount:'10',category:'用品',note:'',occurred_on:'2026-10-29',ledger_pet:currentPet().id,attribution:'pet',currency:'USD',fx_rate:'32.5'},{pets:meta.state.pets,today:'2026-10-29',currentId:currentPet().id});throw Error('partial fx should fail')}catch(e){if(!String(e.message).includes('換算'))throw e}
    }""")

    page.locator('#screen [data-action=fundExpense]').click()
    assert page.locator('[name=ledger_pet]').input_value()==page.evaluate('currentPet().id')
    assert page.locator('[name=attribution][value=pet]').is_checked()
    assert not page.locator('[name=attribution][value=home]').is_checked()
    page.locator('[name=attribution][value=home]').check()
    page.locator('[name=amount]').fill('50')
    page.locator('form[data-form=fund] button[type=submit]').click()
    page.locator('form[data-form=fund]').wait_for(state='detached')
    home=page.evaluate("""()=>{const row=meta.state.fund_transactions.at(-1);return {pet:row.pet_id,current:currentPet().id,...PawDaysFundLedger.parseNote(row.note)}}""")
    assert home['attribution']=='home' and home['pet']==home['current']
    assert '家庭共同' in page.locator('#screen').inner_text()
    before=page.locator('.figure').inner_text()
    expense(10,'用品',currency='USD')
    assert page.locator('.figure').inner_text()==before
    foreign=page.locator('[data-fund-foreign]').inner_text()
    assert 'USD' in foreign and '沒有相加' in foreign
    usd=page.evaluate("""()=>meta.state.fund_transactions.find(r=>PawDaysFundLedger.parseNote(r.note).currency==='USD').id""")
    page.locator('[data-action=editFund][data-id="'+usd+'"]').click()
    page.locator('details.batch-more summary').click()
    page.locator('[name=fx_rate]').fill('32.5')
    page.locator('form[data-form=fundEdit] button[type=submit]').click()
    assert '換算' in page.locator('[data-form-error]').inner_text()
    page.locator('[name=fx_source]').fill('台灣銀行')
    page.locator('[name=fx_asof]').fill('2026-10-01')
    page.locator('[name=fx_round]').select_option('half-up')
    page.locator('form[data-form=fundEdit] button[type=submit]').click()
    page.locator('form[data-form=fundEdit]').wait_for(state='detached')
    assert page.locator('.figure').inner_text()==before
    fx=page.evaluate("""id=>meta.state.fund_transactions.find(r=>r.id===id).note""",usd)
    assert '台灣銀行' in fx and '2026-10-01' in fx and 'half-up' in fx
    assert '未併入餘額' in page.locator('#screen').inner_text()

    expense(80,'美容')
    kept=page.evaluate("""()=>meta.state.fund_transactions.find(r=>PawDaysFundLedger.parseNote(r.note).category==='美容').note""")
    page.locator('[data-action=fundCategories]').click()
    page.locator('form[data-form=fundCatalog] input[name=use][value=美容]').uncheck()
    page.locator('[name=new_label]').fill('交通')
    page.locator('form[data-form=fundCatalog] button[type=submit]').click()
    page.locator('form[data-form=fundCatalog]').wait_for(state='detached')
    assert page.evaluate("""()=>meta.state.fund_transactions.find(r=>PawDaysFundLedger.parseNote(r.note).category==='美容').note""")==kept
    page.locator('#screen [data-action=fundExpense]').click()
    assert page.locator('.fund-cats input[value=美容]').count()==0
    assert page.locator('.fund-cats input[value=交通]').count()==1
    page.locator('.modal [data-action=close]').click()
    if page.locator('[data-action=discardDraft]').count():page.locator('[data-action=discardDraft]').click()
    expense(15,'交通','客運')
    traffic=page.evaluate("""()=>meta.state.fund_transactions.find(r=>PawDaysFundLedger.parseNote(r.note).category==='交通').note""")
    page.locator('[data-action=fundCategories]').click()
    page.locator('form[data-form=fundCatalog] input[name^=label_]').fill('車費')
    page.locator('form[data-form=fundCatalog] button[type=submit]').click()
    page.locator('form[data-form=fundCatalog]').wait_for(state='detached')
    assert page.evaluate("""note=>meta.state.fund_transactions.some(r=>r.note===note)""",traffic)
    page.locator('#screen [data-action=fundExpense]').click()
    assert page.locator('.fund-cats input[value=車費]').count()==1
    assert page.locator('.fund-cats input[value=交通]').count()==0
    page.locator('.modal [data-action=close]').click()
    if page.locator('[data-action=discardDraft]').count():page.locator('[data-action=discardDraft]').click()

    page.evaluate("""()=>{meta.state.pets.push({id:'pet-b',name:'另一隻',species:'dog',joined_on:'2026-01-01'})}""")
    page.locator('#screen [data-action=fundExpense]').click()
    assert page.locator('option[value=pet-b]').count()==1
    page.locator('[name=ledger_pet]').select_option('pet-b')
    page.locator('[name=amount]').fill('8')
    page.locator('[name=note]').fill('只記在另一隻')
    page.locator('form[data-form=fund] button[type=submit]').click()
    page.locator('form[data-form=fund]').wait_for(state='detached')
    assert '只記在另一隻' not in page.locator('#screen').inner_text()
    page.evaluate("""()=>{meta.currentPet='pet-b';meta.tab='fund';render()}""")
    assert '只記在另一隻' in page.locator('#screen').inner_text()
    page.evaluate("""()=>{meta.currentPet=meta.state.pets[0].id;meta.tab='fund';render()}""")

    page.evaluate("""()=>{const id=currentPet().id;meta.state.fund_transactions=Array.from({length:9},(_,i)=>({id:'pg'+i,pet_id:id,kind:'expense',amount_minor:100,occurred_on:'2026-10-'+String(i+1).padStart(2,'0'),note:'分類：用品\\n⟦v1;ccy=TWD;attr=pet;sub=100⟧'}));meta.fundPage=1;meta.tab='fund';render()}""")
    assert page.locator('[data-fund-page="1"]').count()==1
    assert page.locator('#screen [data-action=editFund]').count()==8
    figure=page.locator('.figure').inner_text()
    page.locator('[data-action=fundPage][data-id=next]').click()
    assert page.locator('[data-fund-page="2"]').count()==1
    assert page.locator('#screen [data-action=editFund]').count()==1
    assert page.locator('.figure').inner_text()==figure
    assert '不提供轉帳' in page.locator('#screen').inner_text()
    page.locator('[data-action=fundPage][data-id=prev]').click()
    assert page.locator('[data-fund-page="1"]').count()==1

    page.locator('.tabbar [data-tab=health]').click()
    page.locator('[data-action=vetSummary]').click()
    assert 'LINE' in page.locator('[data-action=shareCareText]').inner_text()
    assert page.locator('[data-action=copyCareHandoff]').count()==1
    assert page.locator('[data-action=prepareCareDocument]').count()==1
    long=('完整看診備註\n')*40
    page.locator('#care-handoff-text').fill('【這次的狀況】\n'+long+'<script>alert(1)</script>\n-5')
    page.evaluate('globalThis.__pawdaysSuppressPrint=true')
    page.locator('[data-action=exportVetPdf]').click()
    html=page.evaluate('document.querySelector(".modal")._vetPrintHtml')
    assert '<script>' not in html and '&lt;script&gt;alert(1)&lt;/script&gt;' in html
    assert html.count('完整看診備註')==40 and '@media print' in html and '@page' in html and 'PingFang TC' in html and '沒有截斷' in html
    page.locator('[data-action=exportVetCsv]').first.click()
    csv=page.evaluate("""async()=>{const a=document.querySelector('[data-vet-csv]');const buf=new Uint8Array(await (await fetch(a.href)).arrayBuffer());const text=new TextDecoder('utf-8',{ignoreBOM:true}).decode(buf);return {bom:buf[0]===239&&buf[1]===187&&buf[2]===191,text,name:a.download}}""")
    assert csv['bom'] is True, csv['bom']
    assert csv['text'].count('完整看診備註')==40, csv['text'].count('完整看診備註')
    assert '<script>alert(1)</script>' in csv['text'] and "'-5" in csv['text'] and '看診包' in csv['name']
    assert csv['text'].startswith('\ufeff"段落","內容"')
    page.evaluate("""()=>{meta.state.pets.push({id:'other',name:'第三隻',species:'cat',joined_on:localDate()});meta.currentPet='other'}""")
    blocked=page.evaluate("handleAction('exportVetCsv').then(()=>'',e=>e.message)")
    assert '毛孩已切換' in blocked
    page.evaluate("""()=>{meta.currentPet=meta.state.pets[0].id;close();meta.tab='fund';render()}""")

    for width in (320,390,430):
        page.set_viewport_size({'width':width,'height':844})
        page.evaluate("meta.tab='fund';render()")
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
        page.locator('#screen [data-action=fundExpense]').click()
        assert page.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),width
        short=page.locator('.modal button:visible,.modal summary:visible').evaluate_all('ns=>ns.filter(n=>n.getBoundingClientRect().height<44).map(n=>n.textContent.trim())')
        assert not short,(width,short)
        page.evaluate('close()')
        page.locator('.tabbar [data-tab=health]').click()
        page.locator('[data-action=vetSummary]').click()
        assert page.locator('[data-action=shareCareText]').is_visible()
        assert page.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),width
        page.evaluate('close()')
    page.set_viewport_size({'width':390,'height':844})
    page.evaluate("""()=>{
      const feb=PawDaysFundTemplates.addPeriod('2026-01-31','month',1);
      const leap=PawDaysFundTemplates.addPeriod('2024-02-29','year',1);
      if(feb!=='2026-02-28'||leap!=='2025-02-28')throw Error(feb+' '+leap);
      meta.currentPet=meta.state.pets[0].id;meta.tab='fund';render();
    }""")
    before_count=page.evaluate('meta.state.fund_transactions.length')
    before_figure=page.locator('.figure').inner_text()
    page.locator('[data-action=fundTemplateEdit]:not([data-id])').click()
    form=page.locator('form[data-form=fundTemplate]')
    form.locator('[name=name]').fill('每月飼料')
    form.locator('[name=amount]').fill('1500')
    form.locator('.fund-cats label:has([value=飼料零食])').click()
    form.locator('[name=group]').select_option('home')
    assert form.locator('[name=currency]').count()==0
    form.locator('button[type=submit]').click()
    form.wait_for(state='detached')
    assert page.evaluate('meta.state.fund_transactions.length')==before_count
    assert page.locator('.figure').inner_text()==before_figure
    assert '待記 2026-10-29' in page.locator('[data-fund-template-due]').inner_text()
    assert '家庭共同' in page.locator('[data-fund-template]').inner_text()
    page.locator('[data-action=fundTemplateQueue]').click()
    assert page.evaluate('meta.state.fund_transactions.length')==before_count
    page.locator('[data-action=fundTemplatePost]').click()
    posting=page.locator('form[data-form=fundTemplatePost]')
    assert posting.locator('[name=currency]').count()==0
    assert posting.locator('[name=amount]').input_value()=='1500'
    assert posting.locator('[name=attribution][value=home]').is_checked()
    assert posting.locator('[name=ledger_pet]').input_value()==page.evaluate('currentPet().id')
    posting.locator('button[type=submit]').click()
    posting.wait_for(state='detached')
    posted=page.evaluate("""()=>{const row=meta.state.fund_transactions.at(-1);return {count:meta.state.fund_transactions.length,amount:row.amount_minor,...PawDaysFundLedger.parseNote(row.note)}}""")
    assert posted['count']==before_count+1 and posted['amount']==150000 and posted['currency']=='TWD' and posted['category']=='飼料零食' and posted['attribution']=='home'
    assert '2026-11-29' in page.locator('[data-fund-template-due]').inner_text()
    page.locator('[data-action=fundTemplateSkip]').click()
    assert '2026-12-29' in page.locator('[data-fund-template-due]').inner_text()
    assert page.evaluate('meta.state.fund_transactions.length')==before_count+1
    page.locator('[data-action=fundTemplatePause]').click()
    assert page.locator('[data-action=fundTemplatePost]').count()==0
    assert '已暫停' in page.locator('[data-fund-template-due]').inner_text()
    page.locator('[data-fund-template] [data-action=fundTemplateEdit]').click()
    page.locator('[data-action=fundTemplateDelete]').click()
    page.locator('form[data-form=fundTemplateDelete] button[type=submit]').click()
    page.locator('form[data-form=fundTemplateDelete]').wait_for(state='detached')
    assert page.locator('[data-fund-template]').count()==0
    assert page.evaluate("""()=>meta.state.fund_transactions.some(r=>PawDaysFundLedger.parseNote(r.note).category==='飼料零食'&&r.amount_minor===150000)""")
    page.set_viewport_size({'width':320,'height':844})
    page.evaluate("meta.tab='fund';render()")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert not errors,errors
    browser.close()
print('PASS lane 15/16: fund page, pet default, categories, currency, CSV BOM and print HTML')
