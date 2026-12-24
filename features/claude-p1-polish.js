/* ===== P1 polish (2026-12-23, F1): 「＋記一筆」 no longer covers row buttons on other pages; expense sign note =====
   P1-1  The floating 「＋記一筆」 sits over the last 56px + 16px on the right of the page. While scrolling, every small button that
         lives in that column (a row's ✏️, a section's right-hand link, the fund week list's ✏️, the health filter chips and history view switch) is
         level with it at some point and can't be tapped. PR #95 already keeps the health-record ✏️ and the observation history
         clear; these rules do the same for the remaining pages and leave those two to #95 (identical result if both land).
   P1-1b The medicine name keeps at least 130px next to the cleared ✏️ at 100% and at 125% zoom (c200_batch30, board
         #7852): the row is sized by its own width, hiding the decorative 💊 tile, then moving the ✏️ under the name.
   P1-3  Fund amounts show 「−」 for money spent from the fund and 「＋」 for money added. That is intended; one short line under
         the ledger heading says so, in Chinese and English. */
(()=>{const s=document.createElement('style');s.dataset.p1FabClear='';s.textContent=
 'html[data-pd-fab] #screen .entry:has(>.entry-end>button):not(:has(>.entry-end>[data-action=editHealth])):not(.observation-history .entry){flex-wrap:wrap;row-gap:6px}'+
 'html[data-pd-fab] #screen .entry:has(>.entry-end>button):not(:has(>.entry-end>[data-action=editHealth])):not(.observation-history .entry)>.entry-text{flex:1 1 0;min-width:min(60%,9em)}'+
 'html[data-pd-fab] #screen .entry>.entry-end:has(>button):not(:has(>[data-action=editHealth])):not(.observation-history .entry-end){margin-left:auto;margin-right:44px}'+
 'html[data-pd-fab] #screen .entry>button.pd-edit{margin-right:44px}'+
 /* The medicine row also has a 44px 💊 tile; with the ✏️ kept clear of 「＋記一筆」 its text fell to 98px at 320. On narrow
    screens the decorative tile steps aside so the name keeps at least 130px; the ✏️ clearance and the 44px buttons stay. */
 /* Sized by the row itself (container query), not the screen, so page zoom and text enlarging get the same result:
    row content < 286px: the 💊 tile steps aside; < 230px: the name takes the whole first line and the ✏️ moves to its own
    line on the left, away from 「＋記一筆」. The name always keeps >= 130px; the ✏️ and buttons stay 44px. */
 'html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit){container:pdmed/inline-size}'+
 '@container pdmed (max-width:285px){html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit)>.entry-emoji{display:none!important}html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit)>.entry-text{grid-column:1/3;grid-row:1}html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit)>button.pd-edit{grid-column:3;grid-row:1}}'+
 '@container pdmed (max-width:229px){html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit)>.entry-text{grid-column:1/-1}html[data-pd-fab] #screen .entry.medicate:has(>button.pd-edit)>button.pd-edit{grid-column:1/-1;grid-row:2;justify-self:start;margin-right:0}}'+
 'html[data-pd-fab] #screen .section-row>button,html[data-pd-fab] #screen .section-row>.pd-row-links,html[data-pd-fab] #screen .pd-stats>.pd-stats-link{margin-right:44px}'+
 'html[data-pd-fab] #screen .fw-record>div:has(>[data-action=fundWeekCommand]){padding-right:44px}'+
 'html[data-pd-fab] #screen .pd-hk,html[data-pd-fab] #screen .segmented:has(>[data-action=observationHistoryMode]){margin-right:56px}'+
 '#screen [data-p1-sign]{margin:2px 0 8px}';
 document.head.append(s)})();
function p1SignNote(s){if(meta.tab!=='fund'||!s||s.querySelector('[data-p1-sign]'))return;
 const first=s.querySelector('.entry:has([data-action=editFund])');if(!first||!s.querySelector('.money-neg'))return;
 const p=document.createElement('p');p.className='caption';p.dataset.p1Sign='';
 p.textContent=uiCopy('「−」是從基金花掉的支出，「＋」是存進基金的錢；只是記帳，不會動到真的錢。','“−” is money spent from the fund and “+” is money added to it. This is a log only; no real money moves.');
 first.before(p)}
{const base=render;render=function(...a){const r=base.apply(this,a);try{p1SignNote(document.getElementById('screen'))}catch(e){/* note only */}return r}}
