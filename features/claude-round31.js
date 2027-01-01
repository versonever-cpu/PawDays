/* 2026-12-23 桌面快速紀錄入口＋表單訊息整理。
   1. index.html#quick=<item> opens one existing form for the current pet; it never saves by itself. The hash stays on this
      device and is removed at once, so a reload does not reopen the form. Used by the manifest shortcuts (long-press the
      icon) and by the native widget's buttons.
   2. careErrorText: the visit agenda, handover, lab report and record photo tools throw fixed English sentences from
      their validators; the Chinese UI shows the Chinese one. */
const QUICK_LINKS={log:'fab',weight:'quickWeight',abnormal:'abnormal',diary:'addDiary',expense:'fundExpense'};
function takeQuickLink(){
 const m=/^#quick=([a-z]{1,20})$/.exec(location.hash||'');if(!m)return null;
 history.replaceState(null,'',location.pathname+location.search);return Object.hasOwn(QUICK_LINKS,m[1])?m[1]:null}
async function openQuickLink(key){
 if(!key)return false;
 try{await bootCloud}catch{}
 const pet=currentPet(),sheet=document.querySelector('.modal');
 if(sheet){if(sheetHasUnsavedChanges(sheet)||['temporaryCare','visitAgenda','labReports'].some(k=>sheet.querySelector('[data-'+k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase())+']'))){toast(uiCopy('目前的內容還沒儲存，請先存好再用快速紀錄','Save what is open first, then use quick log'));return false}close()}
 if(!pet){toast(uiCopy('先建立毛孩檔案，就能快速紀錄','Add a pet first to use quick log'));return false}
 if(isMemorialPet(pet)){toast(uiCopy('紀念模式不開啟快速紀錄','Quick log is off in memorial mode'));return false}
 await pdAct(QUICK_LINKS[key]);return true}
window.addEventListener('hashchange',()=>openQuickLink(takeQuickLink()));
{const key=takeQuickLink();if(key)setTimeout(()=>openQuickLink(key),0)}
/* native shell only: the widget opens pawdays://quick/<item>. Absent in every browser. */
function openNativeQuickLink(url){const m=/^pawdays:\/\/quick\/([a-z]{1,20})$/.exec(String(url||''));return openQuickLink(m&&Object.hasOwn(QUICK_LINKS,m[1])?m[1]:null)}
{const app=window.Capacitor?.Plugins?.App;if(app){app.addListener?.('appUrlOpen',e=>openNativeQuickLink(e?.url));app.getLaunchUrl?.().then(e=>openNativeQuickLink(e?.url)).catch(()=>{})}}

const CARE_ERROR_ZH={
 'Enter valid text within the field limit.':'有必填的欄位還空著，或內容太長、含有無法儲存的字元。',
 'Enter text within the field limit.':'有必填的欄位還空著，或內容太長。',
 'Enter both date and time.':'請把日期和時間都填好。',
 'Choose a valid date.':'日期不正確，請重新選。',
 'Enter the report date and time.':'請填報告的日期和時間。',
 'Start date must not follow the end date.':'開始日期不能晚於結束日期。',
 'The return time must follow the handover time.':'返回時間要晚於交接時間。',
 'The closure time cannot precede handover.':'結案時間不能早於交接時間。',
 'Choose a finite handover period of up to 93 days.':'交接期間最長 93 天，請調整返回時間。',
 'Every arrangement must be inside the handover period.':'每項安排的時間都要在交接期間內。',
 'Enter an exact nonnegative quantity with at most three decimals.':'數量請填 0 以上的數字，小數最多三位。',
 'Enter an exact nonnegative estimate.':'預估費用請填 0 以上的數字，不要加逗號或單位。',
 'The estimate exceeds exact storage limits.':'預估費用太大，請確認金額。',
 'Medication arrangements need the owner-entered instructions and source date.':'用藥安排要填指示內容和指示來源日期。',
 'Choose a plan.':'請先保存這份計畫。',
 'Save this plan first.':'請先保存這份計畫。',
 'Save this arrangement before reporting.':'請先保存計畫，再填寫這項安排的回報。',
 'Save a delivered version first.':'請先保存一份交付版本。',
 'Choose a saved delivered version.':'請選一份已保存的交付版本。',
 'Choose an arrangement type.':'請選安排的種類。',
 'Choose done, skipped or unknown.':'請選「已完成」「略過」或「不確定」。',
 'Choose the packed state.':'請確認用品是否已打包。',
 'Choose distinct pets.':'同一隻毛孩被選了兩次。',
 'Choose distinct pets including the plan owner.':'請把目前的毛孩也選進來，而且不要重複。',
 'Choose a JSON report file up to 200 KB.':'請選 200 KB 以內的 JSON 回報檔。',
 'Unsupported local report file.':'這個檔案不是可用的回報檔。',
 'The local report file is too large.':'這個回報檔太大。',
 'This report belongs to a different plan.':'這份回報屬於另一份計畫。',
 'The chosen file changed. Preview it again.':'選取的檔案變了，請重新預覽。',
 'Preview this report again.':'請重新預覽這份回報。',
 'The inputs changed. Prepare these documents again.':'內容有變動，請重新準備文件。',
 'A delivered arrangement must be kept; disable it instead.':'已交付的安排不能移除，可以改成「不再有效」。',
 'A reported arrangement cannot be removed.':'已有回報的安排不能移除。',
 'Archived plans are read-only.':'已封存的計畫只能看。',
 'This plan is no longer editable.':'這份計畫已不能修改。',
 'Up to 20 delivered versions are supported.':'最多保存 20 份交付版本。',
 'Choose an agenda.':'請先保存這份議程。',
 'Choose a saved clinic.':'請選一間已保存的診所。',
 'Choose a saved health visit.':'請選一筆已保存的就醫紀錄。',
 'Choose the answer source.':'請選這個答覆是誰說的。',
 'An answer needs its recorded time.':'有填答覆時，也要填答覆的日期和時間。',
 'Choose an ordered chart period of at most 366 days.':'圖表期間最長 366 天，開始日要早於結束日。',
 'Complete this visit before archiving it.':'請先把這次看診標成完成，再封存。',
 'Use Archive to freeze a completed agenda.':'要保留已完成的議程，請用「封存」。',
 'Archived agendas are read-only.':'已封存的議程只能看。',
 'This follow-up is no longer editable.':'這項後續已不能修改。',
 'Up to 30 follow-ups are supported.':'後續事項最多 30 項。',
 'Up to 30 questions are supported.':'問題最多 30 個。',
 'This clinic is used by an agenda. Keep its original contact identity.':'這間診所已用在議程裡，不能移除。',
 'Confirm whether to link the reminder.':'請確認要不要連結提醒。',
 'Enter at least one result.':'請至少填一項檢驗結果。',
 'Choose the result status.':'請選這項結果的狀態。',
 'Copy the decimal as printed, without exponents or separators.':'數值請照報告上的數字填，不要加逗號或次方。',
 'Keep numeric qualifiers separate from the decimal.':'「<」「>」請填在旁邊的欄位，數值欄只填數字。',
 'A qualitative result cannot contain a numeric value.':'選了文字結果，就不能再填數值。',
 'An unmeasured result must not contain a value.':'標成未測的項目不能填數值。',
 'Choose whether this parameter is active.':'請選這個檢驗項目是否使用中。',
 'This parameter name is already used.':'這個檢驗項目名稱已經用過了。',
 'A template needs at least one parameter.':'範本至少要有一個檢驗項目。',
 'A template parameter is inactive. Edit the parameter catalog first.':'範本裡有停用的檢驗項目，請先到項目清單調整。',
 'Choose a saved template.':'請選一份已保存的範本。',
 'Choose a saved report revision.':'請選一份已保存的報告。',
 'Choose two different reports.':'請選兩份不同的報告。',
 'Choose one original report to replace.':'請選一份要取代的原報告。',
 'This original report is missing or already replaced.':'原報告找不到，或已經被取代。',
 'Choose an existing PDF document.':'請選一份已存的 PDF 文件。',
 'Confirm that you manually checked the selected PDF.':'請勾選確認已自己核對過這份 PDF。',
 'The source PDF metadata changed. Select it again.':'這份 PDF 的資料變了，請重新選。',
 'Select explicit result rows and sharing sections.':'請選要分享的結果和內容。',
 'A record can have up to 3 photos.':'一筆紀錄最多 3 張照片。',
 'Choose between 1 and 3 photos.':'請選 1 到 3 張照片。',
 'Attach between 1 and 3 photos to each record.':'一筆紀錄可附 1 到 3 張照片。',
 'Photo captions can contain up to 120 characters.':'照片說明最多 120 字。',
 'This photo is already attached to the record.':'這張照片已經附在這筆紀錄上。',
 'The replacement photo is already attached.':'要換上的照片已經附在這筆紀錄上。',
 'This photo is unavailable for the selected pet.':'這張照片不屬於目前的毛孩，無法使用。',
 'This attachment no longer exists.':'這張附件已經不在了。',
 'This record is missing or belongs to another pet.':'這筆紀錄找不到，或屬於另一隻毛孩。'};
function careErrorText(e){
 const m=String(e?.message||e||'');if(currentLocale()==='en'||!/^[\x20-\x7e]+$/.test(m)||!/^[A-Z][a-z]/.test(m))return m;
 if(Object.hasOwn(CARE_ERROR_ZH,m))return CARE_ERROR_ZH[m];
 if(/changed|Reopen|confirmed/.test(m))return '內容已在別處更新，這次沒有儲存。請關閉後重新打開再試。';
 if(/limit|exceed|too large|exhausted/i.test(m))return '數量或內容超過這台裝置能存的上限，這次沒有儲存。';
 if(/guest|local mode/.test(m))return '這項功能目前只能在本機模式使用。';
 if(/no longer accessible|missing|removed|another pet|wrong pet|not accessible/.test(m))return '來源資料已移除，或屬於另一隻毛孩，這次沒有儲存。';
 return '資料檢查沒有通過，這次沒有儲存。請檢查內容後再試。'}
