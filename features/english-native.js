/* Claude English-native layer (11/07). Synced into app.js by scripts/sync_english_native.cjs.
   Active only when currentLocale()==='en'. Translates the Traditional Chinese UI copy that is still
   hard-coded in app.js into natural US English at display time, and shows dates, times and amounts
   the way a US reader expects (Nov 5, 2026 · 8:00 PM · NT$3,000).
   Never touched: stored data, form values, user-typed textareas, the language picker autonyms, or any
   string that is already English (GPT's uiCopy/LOCALES copy stays authoritative).
   Switching back to another language restores every node this layer changed. */
const PawDaysEnglishNative=(()=>{
 const CJK=/[\u3400-\u9fff]/,NEED0=/[\u3400-\u9fff\uff01-\uff5e\u3001-\u3011]/,TIME24=/(?:^|\s)(?:[01]?\d|2[0-3]):[0-5]\d(?![\d:])(?!\s?[AP]M)/;
 // English copy that still carries a 24-hour clock ("20:30 Pending dose"); a bare stopwatch "12:05" is left alone.
 const NEED={test:s=>NEED0.test(s)||(TIME24.test(s)&&/[A-Za-z]{2}/.test(s))};
 const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
 const MONTH=['January','February','March','April','May','June','July','August','September','October','November','December'];
 const WD={'日':'Sun','一':'Mon','二':'Tue','三':'Wed','四':'Thu','五':'Fri','六':'Sat'};
 const isoDate=(y,m,d)=>MON[+m-1]?MON[+m-1]+' '+(+d)+', '+y:y+'-'+m+'-'+d;
 const md=(m,d)=>MON[+m-1]?MON[+m-1]+' '+(+d):m+'/'+d;
 const t12=(h,m)=>{h=+h;if(h>23)return h+':'+m;return ((h%12)||12)+':'+m+' '+(h<12?'AM':'PM')};
 /* Exact copy. Keys are the Chinese core text (emoji / symbols / pet-name prefixes are kept as-is
    around the translation). Tokens in keys: # number · @ ISO date · % M/D（weekday） · $ pet name · « » quoted item.
    Values: {0} number · {s0} plural "s" · {@0} date · {%0} weekday date · {$0} pet name · {«0} quoted item ·
    {md0} month/day from numbers 0 and 1. */
 const D={
 // Found by actual field entry: schedule variants, custom fields and validation feedback.
 '每年':'Every year','下次':'Next','補登':'Past entry','星期幾':'Weekdays',
 '每 # 天 # 次':'{1} dose{s1} every {0} day{s0}',
 '第 # 天 #:#':'Day {0} at {1}:{2}','第 # 天':'Day {0}','第 # 次':'Dose {0}',
 '第 # 次在第幾天':'Day for dose {0}','第 # 次的時間':'Time for dose {0}',
 '每幾天、共幾次':'Days in cycle and total doses',
 '例如 1 天 2 次、3 天 4 次。請照獸醫安排逐次選擇日期與時間，不會自動推算用藥間隔。':'For example, 2 doses over 1 day or 4 over 3 days. Enter each date and time as arranged by your vet. The app does not calculate dose intervals.',
 '% 起':'from {%0}','下次 %（今天）':'Next {%0} (today)',
 '還有 # 天':'in {0} day{s0}',
 '每年，此次 # 次，至 @':'Every year, {0} occurrence{s0}, through {@0}',
 '這段期間尚無支出，存入另列於收支摘要。':'No expenses in this period. Deposits are listed separately in the fund summary.',
 '正在檢查及準備公開程式檔… 不會刪除或上傳毛孩資料。':'Checking and preparing public app files… Pet data will not be deleted or uploaded.',
 '其他活動紀錄已補登':'Past activity logged.',
 '上限切換正負號 ＋／−':'Upper limit: switch positive / negative + / −',
 '下限切換正負號 ＋／−':'Lower limit: switch positive / negative + / −',
 '例如：ml、次':'For example: mL, times','例如：每日喝水量':'For example: daily water intake',
 '儲存追蹤項目':'Save tracked item','記錄什麼':'What would you like to track?',
 '最多六位小數；需要負數可按正負號按鈕。這些界線不代表醫療建議。':'Up to six decimal places. Use the sign button for negative values. These limits are not medical advice.',
 '正在開啟行事曆':'Opening the calendar','若沒有出現行程預覽':'If no event preview appears',
 '請點下方按鈕繼續':'use the button below to continue','可在下方讀取每日明細':'View daily details below',
 '散步 # 次':'{0} walk{s0}','玩耍 # 次':'{0} play session{s0}','其他活動 # 次':'{0} other activit{y0}',
 '正在產生圖片…':'Generating image…',
 // ── navigation, headings, common words
 '今天':'Today','昨天':'Yesterday','上個月':'Last month','下個月':'Next month','本月支出':'Spent this month','全部':'All','其他':'Other','查看':'View','開啟':'Open','編輯':'Edit','分享':'Share','切換':'Switch','取消':'Cancel','搜尋':'Search','檢查':'Check','重複':'Repeat','提醒':'Reminder','照片':'Photos','日記':'Journal','活動':'Activity','照護':'Care','用藥':'Medications','疫苗':'Vaccines','體重':'Weight','生日':'Birthday','年齡':'Age','品種':'Breed','性別':'Sex','名稱':'Name','備註':'Notes','金額':'Amount','分類':'Category','類型':'Type','日期':'Date','時間':'Time','時段':'Time of day','項目':'Item','數據':'Data','比例':'Share','次數':'Count','涵蓋':'Covers','月份':'Month','毛孩':'Pet','到':'to','從':'From','當天':'That day','待完成':'To do','使用中':'In use','未填':'Not filled in','尚無資料':'No data yet','尚未填寫':'Not filled in yet','尚未填寫日期':'No date yet','已記錄':'Recorded','未分類':'Uncategorized','正常':'Normal','多':'More','少':'Less','不確定':'Not sure','未觀察':'Not observed','未填／未確定':'Not recorded / not sure','？':'?',
 '一':'Mon','二':'Tue','三':'Wed','四':'Thu','五':'Fri','六':'Sat','日':'Sun','天':'days','週':'weeks','個月':'months','年':'years',
 '生活日記':'Journal','回憶日記':'Memory journal','回憶時間軸':'Memory timeline','回憶月曆':'Memory calendar','回憶檢視':'Memory views','回憶相簿':'Memory album','照片回憶':'Photo memories','📷 照片回憶':'📷 Memory','健康紀錄':'Health records','健康檔案':'Health profile','醫療時間軸':'Medical timeline','寵物基金':'Care fund','基金流水帳':'Fund ledger','基金支出':'Fund expenses','基金期間摘要':'Fund summary for a period','例行照護':'Routine care','日常觀察':'Daily observations','日常觀察趨勢':'Observation trends','今日觀察':'Today’s observations','觀察歷史':'Observation history','活動紀錄':'Activity log','活動歷史':'Activity history','活動統計':'Activity stats','活動期間統計':'Activity stats for a period','飼糧｜補給':'Food log','疫苗紀錄':'Vaccination records','用藥紀錄明細':'Medication log details','用藥與提醒':'Medications and reminders','用藥打卡':'Medication check-in','目前用藥':'Current medications','用藥／醫療':'Medications / medical','健康／回診':'Health / follow-ups','即將回診':'Upcoming vet visits','本週回顧':'This week in review','今天的摘要':'Today’s summary','今日待辦進度':'Today’s to-do progress','快速記錄':'Quick log','個人化與備忘':'Personal details and notes','毛孩備忘錄':'Pet notes','毛孩檔案':'Pet profile','管理毛孩':'Manage pets','寵物群組':'Pet groups','自訂追蹤歷史':'Custom tracker history','追蹤項目':'Tracked items','紀念日':'Special dates','收編日':'Gotcha day','我們相伴':'Together since','走失協尋海報':'Lost pet poster','緊急資訊卡':'Emergency info card','緊急與走失':'Emergency and lost pet','看診準備包':'Vet visit prep','照護交接卡':'Pet sitter card','毛孩照護交接卡':'Pet sitter card','健康評估表':'Health check sheet','六類日常觀察評估表':'Six-category observation sheet','疫苗與回診總覽':'Vaccines and follow-ups','預防類例行照護':'Preventive routine care','毛孩文件':'Pet documents','帳號與資料安全':'Account and data safety','登入與帳號':'Sign-in and account','資料備份與匯出':'Backup and export','離線與安裝':'Offline use and install','顯示與偏好':'Display and preferences','方案說明':'Plans','會員方案｜規劃中':'Membership plans | in planning','手機提醒':'Phone reminders','提醒限制':'Reminder limits','提醒時間':'Reminder time','提示時間':'Alert time','提前多久':'How early','準時':'On time','準時提醒':'At the time','重要：':'Important:','部分介面':'Partially translated','部分界面':'Partially translated','一部のみ翻訳':'Partially translated','原文':'Original',
 // ── observations
 '食慾':'Appetite','喝水':'Drinking','便便':'Poop','嘔吐':'Vomiting','黃金｜泉水':'Poop & pee','體重／身材':'Weight / body condition','食慾變差':'Eating less','比平常多':'More than usual','比平常少':'Less than usual','剩一些':'Left some','沒吃':'Didn’t eat','喝水變多':'Drinking more','沒有喝':'Didn’t drink','偏軟':'Soft','偏硬':'Hard','水狀':'Watery','拉肚子':'Diarrhea','便秘':'Constipated','偏黑':'Dark','偏紅／可見血色':'Reddish / visible blood','沒有排便':'No poop','沒有排尿':'No pee','深黃色':'Dark yellow','紅':'Red','橘':'Orange','綠':'Green','藍':'Blue','深灰':'Dark gray','沒有嘔吐':'No vomiting','吐毛球／毛髮':'Hairball / hair','吐黃水':'Yellow bile','白色泡沫':'White foam','未消化飼料':'Undigested food','可見異物':'Foreign object visible','有活力':'Energetic','比較疲倦':'More tired than usual','精神差':'Lethargic','咳嗽':'Coughing','皮膚癢':'Itchy skin','走路怪怪的':'Walking oddly','膽小會躲起來':'Shy, may hide','怕生，請勿追趕':'Shy with strangers — please don’t chase','請勿餵食':'Please don’t feed','排泄地點':'Where','尿墊':'Pee pad','戶外':'Outdoors','糞便外觀':'Poop appearance','尿液外觀':'Urine appearance','嘔吐外觀':'What came up','吃下的份量 g':'Amount eaten (g)','實際吃下的份量 g':'Amount actually eaten (g)','喝水量 mL':'Water intake (mL)','觀察到的喝水量 mL':'Water intake observed (mL)','已填數量（mL）':'Amount entered (mL)','這次觀察到的次數':'Times observed','次數、外觀、備註':'Count, appearance, notes','份量、備註':'Amount, notes','觀察項目':'Observation item','觀察類型':'Observation type','填報狀態':'Entry status','明確填報筆數':'Records with a clear answer','有變化的填報筆數':'Records with a change','統計方式':'How it’s counted','記錄涵蓋':'Records cover','按日摘要':'Daily summary','按小時':'By hour','按日期':'By date','依日期整理':'Sort by date','依日期重新整理':'Re-sort by date','全部觀察':'All observations','觀察歷史瀏覽方式':'How to browse history','常用觀察範本':'Saved observation templates','帶入上次狀態':'Use last status','需要「未觀察／不確定」或單項詳細欄位：':'Need “not observed / not sure” or details for one item:','儲存觀察':'Save observation','儲存（尚未選擇）':'Save (nothing selected yet)','管理日常觀察卡片':'Manage observation cards','今日尚未記錄':'Nothing logged today','今日待辦':'Today’s to-dos',
 '食慾狀態（請選一項）':'Appetite (pick one)','喝水狀態（請選一項）':'Drinking (pick one)','便便狀態（請選一項）':'Poop (pick one)','尿尿狀態（請選一項）':'Pee (pick one)','嘔吐狀態（請選一項）':'Vomiting (pick one)','精神狀態（請選一項）':'Energy (pick one)',
 '記錄食慾':'Log appetite','記錄喝水':'Log drinking','記錄便便':'Log poop','記錄尿尿':'Log pee','記錄嘔吐':'Log vomiting','記錄精神':'Log energy',
 '食慾往上移':'Move Appetite up','食慾往下移':'Move Appetite down','喝水往上移':'Move Drinking up','喝水往下移':'Move Drinking down','便便往上移':'Move Poop up','便便往下移':'Move Poop down','尿尿往上移':'Move Pee up','尿尿往下移':'Move Pee down','嘔吐往上移':'Move Vomiting up','嘔吐往下移':'Move Vomiting down','精神往上移':'Move Energy up','精神往下移':'Move Energy down',
 '嘔吐｜異常':'Vomiting | unusual','便便、尿尿與排泄狀態':'Poop, pee and bathroom habits','嘔吐（毛球、黃水…）與精神':'Vomiting (hairballs, bile…) and energy','喝水、乾糧、罐頭、零食':'Water, dry food, wet food, treats',
 '依飼主填報整理，不是診斷或健康分數；未填報、未觀察與不確定不代表正常。有變化紀錄僅列出未吃完／沒吃、飲水或排尿改變／沒有、便便形態改變／沒有、嘔吐及疲倦，請連同備註向獸醫說明。':'Based on what you logged — not a diagnosis or health score. Missing, not observed or unsure entries don’t mean normal. “Changed” only counts didn’t finish / didn’t eat, changes in (or no) drinking or peeing, changes in (or no) poop, vomiting and tiredness. Share these with your vet along with your notes.',
 '依事件原日期整理；問號表示沒有明確資料，未填數量不補成零。':'Grouped by the date it happened. A question mark means no clear data; missing amounts aren’t counted as zero.',
 '每一項點一個狀態，可一次記好幾項，最後按一次儲存。沒點的項目不會記錄。':'Tap one status per item — you can log several at once, then tap Save once. Items you skip aren’t logged.',
 '依事件原日期彙整；狀態以筆數統計，次數與份量僅加總已填數值，不推估全天總量。未填報、未觀察、不確定均不視為正常。':'Grouped by the date it happened. Statuses are counted per record; counts and amounts only add up what you entered and don’t estimate a full day. Missing, not observed and unsure entries aren’t treated as normal.',
 '有變化僅依飼主選取的狀態分類，不是診斷。數量或次數可能只涵蓋部分填報。':'“Changed” is based only on the status you picked — it isn’t a diagnosis. Counts and amounts may cover only some entries.',
 '這個條件沒有觀察紀錄；未填報不會補成正常。':'No observations match. Missing entries aren’t filled in as normal.',
 '外觀分類只是描述，不代表診斷。':'Appearance categories are descriptions, not a diagnosis.',
 '尚未保存範本。可到下方「觀察歷史」，從既有紀錄直接加入。':'No templates yet. Add one from an existing record in “Observation history” below.',
 '範本只儲存在目前裝置、帳號與毛孩。點「再記一次」會使用現在時間建立新紀錄，成功後可撤回，不會修改舊紀錄。':'Templates are saved only for this device, account and pet. “Log again” creates a new record with the current time — you can undo it, and older records stay as they are.',
 '只調整這台裝置、這個帳號與這隻毛孩的卡片顯示；隱藏不刪除資料，歷史／評估表／提醒仍涵蓋六類。':'Only changes which cards show for this device, account and pet. Hiding a card doesn’t delete data — history, check sheets and reminders still cover all six categories.',
 '已保存卡片顯示與順序，歷史紀錄保留':'Card order and visibility saved. Your history is unchanged.',
 '儲存顯示與順序':'Save order and visibility','顯示已撤回紀錄':'Show withdrawn records','例如便便、皮膚、傷口的樣子，看診時給獸醫參考。照片只存在這台裝置，也會出現在相簿。':'For example poop, skin or a wound — handy to show your vet. Photos stay on this device and also appear in your album.','選擇觀察照片':'Choose observation photos',
 // ── home & pets
 '建立毛孩檔案':'Create a pet profile','新增毛孩':'Add a pet','切換毛孩':'Switch pet','毛孩名字':'Pet’s name','毛孩大頭照':'Pet photo','更換毛孩照片':'Change pet photo','編輯毛孩檔案':'Edit pet profile','編輯毛孩資料':'Edit pet details','毛孩檔案已更新':'Pet profile updated','刪除毛孩':'Delete pet','刪除這隻毛孩…':'Delete this pet…','永久刪除這隻毛孩':'Permanently delete this pet','其他毛孩不受影響。':'Your other pets aren’t affected.','這個動作無法復原。':'This can’t be undone.','公':'Male','母':'Female','未結紮':'Not spayed / neutered','結紮':'Spayed / neutered','有晶片':'Microchipped','有戴項圈':'Wears a collar','晶片號碼':'Microchip number','種類':'Species','🐈 貓咪':'🐈 Cat','🐕 狗狗':'🐕 Dog','識別色':'Profile color','選擇識別色':'Choose a profile color','選擇顏色 ›':'Choose color ›','套用顏色':'Apply color','套用名稱':'Apply name','色碼（# 加六位英數字）':'Color code (# plus six characters)','生日未知':'Birthday unknown','估計幾歲':'Estimated age','估計精度':'How precise','只確定大約幾歲':'Only the rough age','可估計到月份':'To the month','這是哪一天估計的':'Date of the estimate','不知道生日？填約略年齡':'Don’t know the birthday? Enter an approximate age','不會推算或建立假的生日；有精確生日時優先使用生日。':'We won’t guess or make up a birthday. An exact birthday is always used first.','奔向彩虹的日子':'Rainbow Bridge date','清除彩虹日期':'Clear Rainbow Bridge date','已清除日期，請儲存修改':'Date cleared — tap Save changes','特徵':'Markings','品牌':'Brand','過敏／不能吃的東西':'Allergies / foods to avoid','過敏／注意（你填的）':'Allergies / notes (from you)','照護備註（餵食、習性、注意事項）':'Care notes (feeding, habits, things to watch)','餵食與日常習性':'Feeding and daily habits','常去的動物醫院':'Usual vet clinic','獸醫診所':'Vet clinic','診所名稱':'Clinic name','診所電話':'Clinic phone','醫院電話':'Clinic phone','緊急聯絡人':'Emergency contact','聯絡人稱呼':'Contact name','聯絡人電話':'Contact phone','聯絡電話':'Phone','親人':'Friendly','飼主':'Owner','編輯緊急資訊':'Edit emergency info','🆘 緊急資訊':'🆘 Emergency info','緊急／走失':'Emergency / lost','還沒填晶片號碼、常去的醫院或緊急聯絡人；補齊後，走失或急診時更快派上用場。':'Add a microchip number, your usual vet clinic and an emergency contact so they’re handy if your pet goes missing or needs urgent care.','會顯示在「緊急資訊卡」與「走失協尋海報」。電話只保存你填的內容。':'Shown on the emergency info card and the lost pet poster. Phone numbers are saved exactly as you enter them.','給保母、寄宿或緊急時使用。資料來自毛孩檔案，可在「編輯毛孩資料 › 緊急資訊」修改。':'For sitters, boarding or emergencies. Details come from the pet profile — edit them in Edit pet details › Emergency info.','產生緊急資訊卡圖片':'Create emergency card image','產生走失協尋海報':'Create lost pet poster','產生海報':'Create poster','走失日期':'Date lost','最後出現地點':'Last seen near','酬謝說明':'Reward details','關鍵字':'Keywords','下載 PNG':'Download PNG','圖片只在這台裝置產生，不會上傳。卡上的電話與晶片號碼是你填的內容，分享前請確認對象。':'The image is made on this device and never uploaded. Phone and microchip numbers come from what you entered — check who you’re sharing with first.','只更新這隻毛孩的基本資料，原有日記、健康及基金紀錄都會保留。':'Only this pet’s basic details change. Journal, health and fund records are kept.','點照片更換大頭照；請先儲存其他修改。':'Tap the photo to change it. Save any other changes first.','選好照片後可拖曳、縮放調整位置，確認後才會更換大頭照。':'After picking a photo you can drag and zoom to fit. The photo changes only when you confirm.','從手機照片選取':'Choose from Photos','現拍毛孩照片':'Take a photo','📷 現拍照片':'📷 Take a photo','📷 相簿':'📷 Album','🖼️ 從照片選取':'🖼️ Choose from Photos','請選擇一張照片':'Choose a photo','免費測試版最多先建立兩隻；訂閱規劃中、不收費。':'The free preview supports up to two pets. Subscriptions are being planned; nothing is charged.','把牠的模樣，好好收藏。':'Keep every look, every moment.','照片只有你看得到。':'Only you can see your photos.','每一天的小事，都是重要的回憶。':'The little things each day become the memories that matter.','每天都有值得留下的一個瞬間。':'Every day has a moment worth keeping.','今天也很美好':'Today was a good day too','今天很開心':'Happy','今天要不要一起出去走走？':'Want to go for a walk today?','來一起玩一下吧！':'Let’s play for a bit!','還沒有照片。':'No photos yet.','相伴':'Together',
 '還沒填：大頭照、生日或約略年齡、品種、性別、結紮、過敏／不能吃的東西。都可以略過，之後想到再回來補；不會再跳出提醒。':'Not filled in yet: photo, birthday or approximate age, breed, sex, spayed/neutered, allergies. You can skip any of these and add them later — we won’t remind you again.',
 '還沒填：大頭照、結紮。都可以略過，之後想到再回來補；不會再跳出提醒。':'Not filled in yet: photo, spayed/neutered. You can skip these and add them later — we won’t remind you again.',
 '設定後，年齡與相伴天數留在那一天，首頁會顯示在彩虹橋畔悠遊的天數，並切換成「紀念模式」：首頁改為回憶，不再顯示今日提醒與快速記錄，也不開始新的計時。所有紀錄都保留；用藥與例行照護請另外結束，iPhone 行事曆中的提醒需自行刪除。清除日期即恢復一般模式。':'Once set, age and days together stop on that date, Home shows days since they crossed the Rainbow Bridge, and the app switches to memorial mode: Home shows memories instead of today’s reminders and quick log, and no new timers start. All records are kept. End medications and routine care separately, and delete any iPhone Calendar reminders yourself. Clear the date to go back to normal mode.',
 // ── special dates
 '收編日提醒設定':'Gotcha day reminder','生日提醒設定':'Birthday reminder','編輯收編日名稱':'Rename Gotcha day','日期名稱':'Date name','顯示倒數':'Show countdown','隱藏倒數':'Hide countdown','倒數已隱藏':'Countdown hidden','啟用此紀念日 App 內提醒':'Turn on in-app reminders for this date','儲存此紀念日提醒':'Save this reminder','此紀念日設定已保存；紀念日只提供 App 內提示與行事曆':'Saved. Special dates use in-app reminders and your calendar only.','生日與收編紀念日分開設定，只保存在本裝置。日期請在毛孩資料修改。':'Birthday and Gotcha day reminders are set separately and saved on this device only. Change the dates in the pet profile.','只加入下一次；完成後再加入新日期':'Adds the next one only. Add the following date after it passes.','只加入下一次紀念日，不自動跨年續訂；改時間或停用時需自行刪除已匯入的舊行程。若提醒時間已過，不會補響。本機偏好會納入新版完整 ZIP，還原前可選擇是否套用；不會自動新增系統行事曆。':'Adds only the next occurrence — it doesn’t renew each year. If you change the time or turn it off, delete the old calendar event yourself. Missed alerts don’t fire later. These device preferences are included in the full ZIP backup and you can choose whether to apply them when restoring; nothing is added to your calendar automatically.','紀念日不使用背景通知（一年一次，建議加入行事曆）；這裡的開關只啟用 App 內提示。行事曆匯入與實際提示聲仍須在 iPhone 確認，並非時鐘鬧鐘。':'Special dates don’t use background notifications (they’re once a year — adding them to your calendar is best). This switch only turns on in-app reminders. Confirm the calendar import and alert sound on your iPhone; this isn’t an alarm.',
 // ── journal
 '新增生活日記':'New journal entry','編輯生活日記':'Edit journal entry','保存日記':'Save entry','日記已儲存':'Entry saved','日記已更新':'Entry updated','今天的心情':'Today’s mood','當天心情':'Mood that day','今天發生的故事':'What happened today','今天和毛孩做了什麼？':'What did you two do today?','留下今天的故事':'Save today’s story','記錄今天的故事':'Write today’s story','寫第一篇日記':'Write your first entry','寫日記並加入第一張照片':'Write an entry and add your first photo','從今天的第一個小故事開始，也可以補登過去的日子。':'Start with a small story from today, or add entries for past days.','還沒有日記。':'No journal entries yet.','刪除這篇日記…':'Delete this entry…','再按一次確認刪除日記（照片保留）':'Tap again to delete the entry (photos are kept)','刪除日記不會刪除照片；附在這篇的照片會留在相簿。':'Deleting an entry doesn’t delete its photos — they stay in your album.','原照片不會被改動；移出日記的照片仍保留在相簿。':'Original photos aren’t changed. Photos removed from an entry stay in your album.','加入照片':'Add photos','再加入一張照片':'Add another photo','日記與照片':'Journal and photos','😴 疲累':'😴 Tired','🥰 開心':'🥰 Happy','🌿 平靜':'🌿 Calm','🎾 活潑':'🎾 Playful','心情／睡眠（用日記記錄）':'Mood / sleep (log in journal)','美容／護理（用日記記錄）':'Grooming / care (log in journal)','以生活日記保存，不建立醫療或固定排程。':'Saved as a journal entry — no medical record or schedule is created.','紀錄與安排放在一起，隨時回頭找。':'Records and plans in one place, easy to look back on.','搜尋紀錄':'Search records','搜尋所有紀錄':'Search all records','日記、備註、食物、診所…':'Journal, notes, food, clinic…','搜尋目前已載入的私人紀錄；不搜尋照片影像內容。先選毛孩，結果僅屬於該毛孩。':'Searches the private records loaded on this device — not what’s in photos. Pick a pet first; results are only for that pet.','全部紀錄':'All records','全部類型':'All types','紀錄類型':'Record type','紀錄或計畫':'Records or plans','依目前排程的計畫':'Planned, based on the current schedule','事件日期':'Event date','事件時間':'Event time','事件類型':'Event type','月曆':'Calendar','查看這一天':'View this day','沒有其他紀錄':'No other records','還沒有紀錄':'No records yet','還沒有文件。':'No documents yet.','已記錄：實際填報。計畫：回診安排或依目前用藥排程產生，未打卡不代表已完成。':'Recorded: what you actually logged. Planned: follow-ups or doses from the current schedule — a plan without a check-in doesn’t mean it’s done.','數字包含紀錄與計畫；用藥計畫依目前排程顯示，未打卡不等於沒給藥。':'Numbers include records and plans. Medication plans follow the current schedule; no check-in doesn’t mean a dose was missed.','載入更多':'Load more',
 // ── health
 '新增健康紀錄':'New health record','編輯健康紀錄':'Edit health record','保存健康紀錄':'Save health record','健康紀錄已保存':'Health record saved','還沒有健康紀錄。':'No health records yet.','新增第一筆健康紀錄':'Add your first health record','就醫':'Vet visit','就醫、疫苗、檢查和體重都能記在這裡，之後會排成時間軸並帶入看診準備包。':'Log vet visits, vaccines, tests and weight here. They’ll form a timeline and feed into your vet visit prep.','把就醫、體重、疫苗和醫囑整理在一起。':'Vet visits, weight, vaccines and vet instructions — all in one place.','實際看診情況、檢查項目、獸醫說明……':'What happened at the visit, tests done, what the vet said…','體重 kg':'Weight (kg)','體重紀錄需要填寫體重':'A weight record needs a weight','體重變化':'Weight change','記第一筆體重':'Record the first weight','健康檢查':'Checkup','健檢報告':'Checkup report','看診／疫苗／檢查紀錄':'Vet visit / vaccine / test record','醫療':'Medical','下次回診日期':'Next vet visit date','下次回診與診所':'Next visit and clinic','沒有已排定的回診時間':'No vet visits scheduled','健康基本資料與照護備註':'Basic health info and care notes','尚未記錄疫苗':'No vaccines recorded','狂犬病疫苗':'Rabies vaccine','綜合疫苗':'Combo vaccine','疫苗與回診':'Vaccines and follow-ups','疫苗證明':'Vaccine certificate','晶片登記':'Microchip registration','保險':'Insurance','保險單':'Insurance policy','其他文件':'Other document','整理你已記下的疫苗紀錄、預防類例行照護與回診時間。PawDays 不提供施打時程建議，請依獸醫師安排。':'A summary of the vaccines, preventive care and follow-ups you’ve logged. PawDays doesn’t suggest vaccine schedules — follow your vet’s plan.',
 '新增用藥':'Add medication','編輯用藥':'Edit medication','藥物名稱':'Medication name','照藥袋上的名稱':'Name on the label','獸醫指示':'Vet instructions','請依正式處方填寫':'Enter exactly as prescribed','每次份量':'Dose each time','多久吃一次':'How often','每天幾點吃（最多 # 個時間）':'Times each day (up to {0})','開始日期':'Start date','結束日期':'End date','結束日期（可留白＝長期使用）':'End date (leave blank for ongoing)','結束日期、暫停、備註':'End date, pause, notes','尚未建立用藥。':'No medications yet.','吃藥提醒':'Medication reminder','用藥提醒':'Medication reminders','僅儲存用藥':'Save medication only','用藥已保存；未新增行事曆提醒':'Medication saved. No calendar reminder added.','依獸醫處方新增後，可每天打卡並加入 iPhone 行事曆提醒。':'Add a medication from your vet’s prescription, then check off doses each day and add iPhone Calendar reminders.','提醒由 iPhone 行事曆發出；打卡按鈕只用來保存紀錄，PawDays 不提供任何藥物／劑量建議。':'Reminders come from iPhone Calendar. The check-in button only saves a record — PawDays never gives medication or dosage advice.','誤按時，再點一次可改回待吃藥。':'Tapped by mistake? Tap again to mark it not given.','用藥或照護誤按時，再點綠色按鈕可改回待完成。':'Tapped a medication or care item by mistake? Tap the green button again to undo.','誤按時再點綠色按鈕，可改回待完成。':'Tapped by mistake? Tap the green button again to undo.','暫停這個提醒':'Pause this reminder','療程已結束（保留紀錄）':'Treatment finished (records kept)','依獸醫指示自行填寫，不提供用藥或疫苗療程建議。':'Fill this in from your vet’s instructions. We don’t give medication or vaccine advice.','「僅儲存」只保存紀錄，不設定手機通知。選擇行事曆後會直接開啟行程預覽，仍須在系統確認加入；修改或停用用藥後，請同步處理行事曆舊行程。PawDays 不提供劑量建議，請依獸醫處方。':'“Save only” keeps the record without phone notifications. Choosing the calendar opens an event preview — you still need to confirm it. If you change or stop a medication, update the old calendar events too. PawDays doesn’t give dosage advice; follow your vet’s prescription.','請填寫藥物名稱（# 字內）與獸醫指示（# 字內）':'Enter a medication name (up to {0} characters) and vet instructions (up to {1})',
 '新增例行照護':'Add routine care','編輯例行照護':'Edit routine care','刪除這個例行照護':'Delete this routine care','例行照護已更新':'Routine care updated','照護項目（可更換）':'Care item (you can change it)','照護頻率可自行調整；醫療項目請依獸醫建議。':'Adjust the frequency to suit you. For medical items, follow your vet’s advice.','頻率由你依獸醫建議設定；PawDays 不提供醫療或用藥建議。':'You set the frequency based on your vet’s advice. PawDays doesn’t give medical or medication advice.','設定頻率，完成後自動算下次日期。':'Set a frequency and the next date is calculated when you mark it done.','下次日期':'Next date','下次日期怎麼算':'How the next date is calculated','從完成那天往後算（晚做就順延）':'Count from the day it’s done (later if you’re late)','固定日期（例如每月 # 號）':'Fixed date (e.g. day {0} of each month)','多久一個週期':'How long each cycle is','每個週期完成幾次':'Times per cycle','每天':'Every day','每週固定幾天':'Certain days each week','每隔幾天':'Every few days','每幾天、共幾次（可跨天安排）':'Every few days, a set number of times','間隔數字':'Interval','間隔單位':'Unit','自訂天數':'Custom days','只有一次':'Just once','另外幾個月':'Other months','第一次（下次）日期':'First (next) date','完成日期':'Date done','補記完成日期與備註':'Add the date done and notes','預覽接下來的日期':'Preview upcoming dates','填好有效的日期與頻率後，這裡會列出安排。':'Enter a valid date and frequency to see the schedule here.','刪除只移除排程；已完成的紀錄保留在醫療時間軸。':'Deleting removes only the schedule. Completed records stay in the medical timeline.','復原這次完成':'Undo this completion','記錄完成':'Done','已完成 ✅':'Done ✅','驅蟲、心絲蟲、疫苗、洗澡、梳毛、剪指甲…':'Deworming, heartworm, vaccines, baths, brushing, nail trims…','洗澡、剪指甲、刷牙、梳毛':'Baths, nail trims, tooth brushing, brushing','體內驅蟲':'Deworming','體外驅蟲':'Flea & tick prevention','體外驅蟲（跳蚤／壁蝨）':'Flea & tick prevention','心絲蟲預防':'Heartworm prevention','洗澡':'Bath','剪指甲':'Nail trim','刷牙':'Tooth brushing','刷牙／口腔清潔':'Tooth brushing / dental care','梳毛':'Brushing','美容':'Grooming','梳理｜美容':'Grooming and care','美容／護理':'Grooming / care','用藥／驅蟲備忘':'Medication / parasite prevention notes','寄宿保母':'Boarding / sitter',
 '看診準備包內容':'Vet visit prep text','照護交接卡內容':'Pet sitter card text','健康評估表內容':'Health check sheet text','這次的狀況':'What’s going on this time','想問獸醫的問題':'Questions for the vet','最近健康紀錄':'Recent health records','先檢查並修改內容，再分享給照顧者；卡片不會自動更新。':'Review and edit before sharing with your sitter. The card won’t update itself later.','這些會自動帶入「看診準備包」和「照護交接卡」。':'These are added automatically to Vet visit prep and the Pet sitter card.','準備列印／文件':'Print / save as document','下載可列印文件':'Download printable document','開啟列印預覽':'Open print preview','只含目前預覽的文字，沒有上傳到公開網址。列印時可使用瀏覽器的分享／列印功能。':'Contains only the text in this preview — nothing is uploaded. Use your browser’s Share or Print to print it.','複製文字':'Copy text','分享（LINE 等）':'Share (Messages, LINE…)','分享哪些資訊':'What to share','選擇分享內容':'Choose what to share',
 // ── activity
 '散步':'Walk','玩耍':'Play','其他活動':'Other activity','全部活動':'All activities','活動類型':'Activity type','開始計時':'Start timer','暫停計時':'Pause timer','完成散步':'Finish walk','完成玩耍':'Finish play','取消本次計時':'Cancel this timer','取消這次活動':'Cancel this activity','恢復這次活動':'Resume this activity','補登一次活動':'Log a past activity','補登一筆活動':'Log a past activity','補記活動':'Log past activity','保存活動':'Save activity','散步紀錄已補登':'Walk logged','玩耍紀錄已補登':'Play session logged','散步（補登）':'Walk (logged later)','玩耍（補登）':'Play (logged later)','多久（分鐘）':'How long (min)','快速選擇分鐘':'Quick minutes','開始時間':'Start time','還沒有活動紀錄。':'No activities yet.','散步、玩耍，陪牠動一動。':'Walks and play — keep them moving.','用上方計時開始散步或遊戲，或補記一筆已完成的活動。':'Start a walk or play session with the timer above, or log one you’ve already done.','補登一筆（忘了計時也沒關係）':'Log one later (forgot the timer? no problem)','計時會暫存在這台裝置；回到 App 可核對後恢復。清除網站資料會移除暫存。':'The timer is saved on this device — come back to the app to check and resume it. Clearing website data removes it.','依活動開始的本機日期歸屬；跨午夜也列在開始那天。沒有紀錄不代表沒有活動。':'Activities count toward the day they started, even past midnight. No record doesn’t mean no activity.','只統計次數，不代表健康狀態。用藥打卡只計入標記為「已給藥」的次數。':'Counts only — not a measure of health. Medication check-ins count only doses marked “given.”','例如：公園繞一圈、逗貓棒':'e.g. lap around the park, wand toy','最近 # 天活動時間':'Activity time, last {0} days','活動：# 筆':'Activities: {0}',
 // ── fund
 '存入':'Deposit','支出':'Expense','花費':'Spending','收支':'Income & spending','交易類型':'Transaction type','存入基金':'Add to fund','記一筆花費':'Log an expense','記錄支出':'Log expense','保存基金紀錄':'Save fund record','編輯基金紀錄':'Edit fund record','請輸入金額':'Enter an amount','支出分類':'Expense category','管理支出分類':'Manage expense categories','新增分類':'Add category','新增分類名稱':'New category name','儲蓄目標':'Savings goal','調整儲蓄目標':'Adjust savings goal','儲蓄目標已更新':'Savings goal updated','更新目標':'Update goal','目前記帳餘額':'Current balance','期間存入（不算消費）':'Added in period (not spending)','期間支出':'Spent in period','期間淨變動':'Net change in period','期初帳面餘額':'Opening balance','期末帳面餘額':'Closing balance','期間統計':'Period stats','查看期間收支摘要':'View period summary','圓餅圖':'Pie chart','長條圖':'Bar chart','圖表樣式':'Chart style','本月支出分類圓餅圖':'This month’s spending by category','上月沒有支出紀錄':'No expenses last month','把未來的醫療與照護費用慢慢準備起來。':'Set money aside, bit by bit, for future vet and care costs.','基金是手動帳本，不會代你保管資金或連結銀行帳戶。':'The fund is a manual ledger — it doesn’t hold money or connect to a bank.','存入不算支出；未分類保留在合計內。比例經四捨五入。':'Deposits aren’t spending. Uncategorized amounts are included in totals. Percentages are rounded.','尚未新增自訂分類，仍可直接使用原有的七種分類。':'No custom categories yet — the seven built-in categories are always available.','自訂分類只在這台裝置保存，依帳號和毛孩隔離。重新命名或停用不會更改歷史紀錄；雲端跨裝置分類設定尚未同步。':'Custom categories are saved on this device only, separately for each account and pet. Renaming or turning one off doesn’t change past records. Categories don’t sync between devices yet.','分類名稱請填 #–# 個字，不能包含換行或控制字元':'Category names must be {0}–{1} characters with no line breaks or control characters','例如：每月存入':'e.g. monthly deposit','例如：回診、飼料':'e.g. follow-up visit, food','用品':'Supplies','飼料零食':'Food & treats','其他食物':'Other food','保健品':'Supplements','保健品名稱（可略過），例如 益生菌':'Supplement name (optional), e.g. probiotics','保健品名稱（可略過）':'Supplement name (optional)','食物分類／種類':'Food category / type','食物名稱':'Food name','其他食物名稱':'Other food name','例如 乾糧、罐頭、鮮食':'e.g. dry, wet, fresh','例如 皇家、希爾思':'e.g. Royal Canin, Hill’s','新台幣記帳，不涉及轉帳或資金保管':'Tracked in New Taiwan dollars — no transfers or money held',
 // ── backup, account, offline
 '備份全部資料（含照片）':'Back up everything (with photos)','完整備份已準備好':'Full backup ready','備份已準備好，請點選儲存按鈕':'Backup ready — tap Save','還原本機備份':'Restore a local backup','從備份檔還原（只限空白本機）':'Restore from backup (empty device only)','從 iPhone「檔案」選取 ZIP':'Choose the ZIP in the iPhone Files app','檢查已下載的 ZIP 備份':'Check a downloaded ZIP backup','檢查已下載 ZIP（不改動資料）':'Check a downloaded ZIP (no changes made)','只檢查，不還原資料':'Check only — nothing is restored','本機空間檢查（不改動資料）':'Storage check (no changes made)','匯出 CSV':'Export CSV','匯出 JSON':'Export JSON','匯出文字紀錄 JSON':'Export text records (JSON)','匯出本機文字紀錄 JSON':'Export local text records (JSON)','匯出目前毛孩 CSV（可選類別）':'Export this pet as CSV (choose categories)','已匯出文字紀錄 JSON（不含照片）':'Text records exported as JSON (no photos)','刪除這台裝置上的全部資料':'Delete all data on this device','本機試用':'Trying on this device','你正在本機試用。登入雲端前請先匯出備份，本機紀錄不會自動轉移到雲端。':'You’re trying PawDays on this device. Export a backup before signing in — local records don’t move to the cloud automatically.','請確認檔案確實出現在「檔案」或下載項目，備份才算完成。':'Your backup is done only once the file shows up in Files or your downloads.','建議先到「帳號與資料安全」按「備份全部資料」下載 ZIP。':'We recommend going to Account and data safety and tapping “Back up everything” to download a ZIP first.','iPhone 可用內建「檔案」App 查看 ZIP。需要還原時，直接在 PawDays 選取 ZIP，不必先解壓縮。':'On iPhone you can find the ZIP in the Files app. To restore, choose the ZIP in PawDays — no need to unzip it.','備份含私人日記與照片，請勿公開分享；目前只支援還原到沒有任何紀錄的本機試用模式，雲端帳號暫不支援匯入。':'Backups include private journal entries and photos — don’t share them publicly. Restoring currently works only on a device with no records in trial mode; cloud accounts can’t import yet.','此功能只在手機本機讀取 ZIP，檢查紀錄、照片、大小與完整性；不會上傳、還原或覆寫目前任何資料。請選擇 PawDays 原始 ZIP，不要選解壓縮後的資料夾。':'This reads the ZIP on your phone only, checking records, photos, size and integrity. Nothing is uploaded, restored or overwritten. Choose the original PawDays ZIP, not an unzipped folder.','僅本機設定，不含登入憑證、未確認操作、活動計時或資料刪除同意。App 內提醒不會自動加入系統行事曆。':'Device settings only — no sign-in credentials, pending actions, activity timers or deletion consent. In-app reminders aren’t added to your calendar automatically.','此瀏覽器目前僅供查看與匯出。請更新瀏覽器，再新增或修改追蹤。':'This browser can only view and export for now. Update it to add or change trackers.','HTTPS 安全來源':'Secure HTTPS connection','離線準備結果':'Offline readiness','iPhone 離線準備結果':'iPhone offline readiness','檢查並準備離線使用':'Check and prepare for offline use','再次檢查與準備':'Check and prepare again','雲端紀錄不會在離線時自動同步':'Cloud records don’t sync while offline','請用原本 HTTPS 測試網址開啟':'Open it from the original HTTPS preview link','這只檢查此瀏覽器的公開程式檔，不會上傳任何本機資料，也不會把雲端帳號資料離線同步。請保留原始 ZIP 備份。':'This checks only the app files in this browser. No local data is uploaded and cloud data isn’t synced offline. Keep your original ZIP backup.','離線準備尚未完全成功。請依下列原因檢查；此狀態不表示毛孩紀錄已遺失。':'Offline setup isn’t complete yet. Check the reasons below — this doesn’t mean any pet records are lost.','首次連線開啟後，公開 App 畫面會儲存在手機快取；部分裝置可在斷網時開啟本機試用，但瀏覽器可能清除快取，無法保證永遠離線可用。':'After the first online visit, the app’s screens are cached on your phone. Some devices can open the local trial offline, but browsers may clear the cache, so offline use isn’t guaranteed.','在 iPhone 加入主畫面':'Add to iPhone Home Screen','如何在 iPhone 加入主畫面':'How to add PawDays to your iPhone Home Screen','用 Safari 開啟 PawDays 網址':'Open the PawDays link in Safari','點 Safari 的分享按鈕':'Tap Safari’s Share button','選「加入主畫面」，確認以 Web App 開啟，再點「新增」':'Choose “Add to Home Screen,” make sure “Open as Web App” is on, then tap “Add”','加入主畫面可以像 App 一樣開啟，但仍依賴瀏覽器及網路服務，沒有保證離線運作。':'Adding it to your Home Screen lets it open like an app, but it still relies on the browser and internet and isn’t guaranteed to work offline.','這是 PawDays 測試版 Web App，還不是 App Store 的原生 App。':'This is the PawDays preview web app — not yet a native App Store app.','。目前測試網址也不能保證長期不變；正式 App 上架時會另行提供安裝方式。':'. The preview link may change; install instructions will be provided when the app launches.','Safari、Brave 與主畫面 Web App 的本機資料可能彼此隔離，換瀏覽器或安裝捷徑不代表資料會搬過去。請先在原本有毛孩資料的頁面做完整備份並確認已存入 iPhone「檔案」。':'Safari, Brave and the Home Screen web app may keep separate local data, so switching browsers or adding a shortcut doesn’t move your data. First make a full backup from the page that has your pet’s records and confirm it’s saved in the iPhone Files app.','目前已有本機資料。為防止覆寫，請在全新的空白本機試用環境操作。請先下載備份，勿清除原始資料。':'This device already has local data. To avoid overwriting it, restore into a fresh, empty trial instead. Download a backup first and don’t clear your original data.','雲端登入暫時無法使用，可以先用本機試用。':'Cloud sign-in is temporarily unavailable. You can use the on-device trial in the meantime.','Google 登入準備中，目前尚不能按下登入。':'Google sign-in isn’t available yet, so you can’t sign in with Google.','這是測試版：健康紀錄屬飼主自行輸入，不能取代獸醫診療。用藥與回診可加入行事曆，請在 iPhone 確認行程及提醒。':'This is a preview: health records are entered by you and don’t replace veterinary care. You can add medications and follow-ups to your calendar — check the events and alerts on your iPhone.','檔案在此裝置產生，連結 # 分鐘後失效；請先在 iPhone 確認可開啟並保留提醒。若行事曆使用 iCloud 等同步，加入的內容會依你的行事曆設定同步。之後修改或停用這項安排，仍須自行刪除舊行程再重新加入，避免重複或過期提醒。':'The file is created on this device and the link expires in {0} minutes. Check that it opens on your iPhone and keep the alert. If your calendar syncs (e.g. with iCloud), the event syncs according to your calendar settings. If you later change or stop this schedule, delete the old event and add it again to avoid duplicate or outdated alerts.','只匯入下一次；已過時間不會補響，實際聲音須於 iPhone 確認':'Imports the next one only. Missed times don’t alert later; check the sound on your iPhone.',
 // ── plans / misc
 '規劃：進階統計、多寵管理、回憶匯出':'Planned: advanced stats, multi-pet tools, memory export','核心健康、日記、基金與散步記錄':'Core health, journal, fund and walk logging','目前只展示產品商業模式，沒有付款按鈕、購買驗證或付費功能解鎖。':'This only shows the planned business model — there’s no payment button, purchase check or paid feature unlock.','直接記錄':'Log directly','貓狗常用推薦，點選後進入記錄表單；不會自動建立紀錄或醫療排程。':'Common picks for cats and dogs. Tapping one opens the form — nothing is created automatically.','新增紀錄 · 常用推薦':'New record · common picks','新增紀錄':'New record','新增照護':'Add care item','新增群組':'New group','儲存群組':'Save group','群組名稱':'Group name','把幾隻毛孩放在一起，一次幫每隻各記一筆。群組只是分類：刪除群組不會刪除任何紀錄。':'Group pets together to log one record for each at once. Groups are just labels — deleting a group never deletes records.','新增文件':'Add document','保存文件':'Save document','文件名稱':'Document name','文件日期':'Document date','文件類型':'Document type','文件只存在這台裝置；完整備份 ZIP 會一起帶走。PawDays 不判讀文件內容。':'Documents stay on this device and are included in the full ZIP backup. PawDays doesn’t read what’s in them.','先存一份疫苗證明，看診或寄宿時就能直接拿出來。':'Save a vaccine certificate so it’s ready for vet visits and boarding.','疫苗證明、晶片登記、保險單、健檢報告等，PDF 或照片都可以。每份 # MB 以內，每隻最多 # 份。':'Vaccine certificates, microchip registration, insurance policies, checkup reports and more — PDFs or photos. Up to {0} MB each, {1} per pet.','選擇 PDF 或照片（# MB 以內）':'Choose a PDF or photo (up to {0} MB)','例如：保單號碼末四碼、到期日':'e.g. last four digits of the policy number, expiry date','新增追蹤項目':'Add tracker','自訂追蹤 · 數值、勾選、時間、文字':'Custom tracker · number, checkbox, time, text','自訂項目':'Custom item','還沒有自訂追蹤項目。':'No custom trackers yet.','返回自訂追蹤':'Back to custom trackers','查看追蹤歷史':'View tracker history','這段日期沒有符合條件的追蹤紀錄。':'No tracker records in this date range.','只存在本機，完整 ZIP 會包含項目與歷史。你可以記錄數值、勾選、時間或文字；上下限由你自行設定，不代表醫療正常值。':'Saved on this device only; the full ZIP includes items and history. Log a number, checkbox, time or text. You set the limits — they aren’t medical reference ranges.','管理卡片':'Manage cards','儲存修改':'Save changes','取消編輯':'Cancel editing','只儲存':'Save only','儲存並設定提醒':'Save and set a reminder','儲存並加入行事曆':'Save and add to calendar','加入 iPhone 行事曆':'Add to iPhone Calendar','加入下一次行事曆提醒':'Add the next one to Calendar','提醒時間（加入 iPhone 行事曆時使用）':'Reminder time (for iPhone Calendar)','更新摘要':'Update summary','更新篩選':'Update filters','更新統計':'Update stats','更新趨勢':'Update trends','摘要日期':'Summary date','指定日期範圍':'Date range','全部時段':'All times','全部項目（含已停用）':'All items (including inactive)','查看每日明細':'View daily details','查看統計、缺漏日期與備註重點／分享文字':'View stats, missing dates and notes / share text','紀錄內容':'Details','紀錄日期':'Date','紀錄已更新':'Record updated','編輯紀錄':'Edit record','保留方式':'How to keep records','保留全部紀錄（預設，不自動處理）':'Keep all records (default, nothing automatic)','儲存：保留全部紀錄':'Save: keep all records','完成紀錄保留設定':'Completed-record retention','完成紀錄保留設定（目前關閉）':'Completed-record retention (currently off)','自動處理：關閉':'Automatic handling: off','封存較早的完成紀錄（待啟用）':'Archive older completed records (not yet available)','刪除較早的完成紀錄（待啟用）':'Delete older completed records (not yet available)','封存／刪除\u5c1a未開通。此處只儲存待啟用設定，不會移動或刪除任何紀錄。功能開通前，仍需重新確認才可啟用。':'Archiving and deleting aren’t available yet. This only saves your setting for later — no records are moved or deleted, and you’ll need to confirm again before it’s turned on.','請選擇':'Select','包含介面語言：English':'Includes display language: English','超過 # 天':'Over {0} days','例如：好朋友動物醫院':'e.g. Happy Paws Animal Hospital','例如：麻糬':'e.g. Mochi','例如：家裡的貓':'e.g. our cats','例如：收編日、相遇日':'e.g. Gotcha day, the day we met','例如：必有重謝':'e.g. reward offered','例如：台北市大安區○○公園附近':'e.g. near Central Park','例如：紅色項圈、右耳有缺口、怕生請勿追趕':'e.g. red collar, notch in right ear, shy — please don’t chase','例如：早晚各半碗乾糧、怕打雷、散步不能放繩':'e.g. half a bowl of dry food morning and night, scared of thunder, keep leashed on walks','例如：狂犬病疫苗 #':'e.g. rabies vaccine {0}','請自行輸入，例如：米克斯':'Type it in, e.g. mixed breed','照處方填寫，例如：# 顆、# ml':'As prescribed, e.g. {0} tablet, {1} mL','例如每 # 天 # 次、每 # 天 # 次。每次分開勾選，全部完成後才排下期；時間由你安排。':'e.g. {1} times every {0} days, or {3} times every {2} days. Check off each one; the next cycle is scheduled after all are done. You choose the times.',
 '操作失敗：':'Something went wrong: ','請至少點選一個項目的狀態':'Tap a status for at least one item','目前沒有自訂追蹤資料可匯出':'There’s no custom tracker data to export','✓ 記錄完成':'✓ Logged','使用預設設定':'Using default settings','卡片順序與顯示、今日記錄 App 內提醒':'card order and visibility, in-app daily reminders','卡片順序與顯示、今日記錄 App 內提醒、紀念日顯示／App 內提醒':'card order and visibility, in-app daily reminders, special date display / in-app reminders','卡片順序與顯示、體重圖表界線、今日記錄 App 內提醒、紀念日顯示／App 內提醒':'card order and visibility, weight chart limits, in-app daily reminders, special date display / in-app reminders',

 '套用後請按「儲存修改」，才會保存到毛孩資料。':'After applying, tap “Save changes” to update the pet profile.','今天沒有排定待辦。':'Nothing scheduled for today.','目前狀態':'Current status','這些項目還沒有上次紀錄可帶入。':'There’s no previous entry to copy for these items yet.','依目前排程預定':'planned from the current schedule','新增':'Add','過敏／不能吃':'Allergies / foods to avoid','主要狀況':'Main concern','從什麼時候開始':'Since when','沒有記錄':'Not logged','下載完整備份 ZIP':'Download full backup ZIP','食物名稱（可略過），例如 鮮食':'Food name (optional), e.g. fresh food','勾選要保留的段落，確認下方預覽再分享。':'Check the sections to keep, review the preview below, then share.','依記錄當時的日期與時區；未填不算 #。不同輸入方式或單位分開統計，已撤回的紀錄不計入。':'Uses the date and time zone when each entry was logged. Blank entries don’t count as {0}. Different input types or units are counted separately, and withdrawn records aren’t included.','補上「這次的狀況」後分享，或直接拿手機給獸醫看。日常觀察只列統計（預設最近 # 天）。':'Fill in “What’s going on this time,” then share it — or just hand your phone to the vet. Daily observations show totals only (last {0} days by default).',
 'App 的行事曆元件還沒準備好。請保持連線，完全關閉 PawDays 後重新開啟，再試一次。':'The calendar feature isn’t ready yet. Stay online, fully close PawDays, reopen it and try again.',
 '照片只存在這支手機的瀏覽器裡，清除網站資料會一起不見；做「完整備份（ZIP）」就能連照片一起存下來。':'These photos are stored in this browser. A full ZIP backup includes them. Clearing site data removes them from the browser.',


 '備用聯絡人':'Backup contact','請依獸醫指示照護；本卡不會自動提醒或同步更新。':'Follow your vet’s instructions. This card won’t send reminders or update itself.','# 天有紀錄':'logged on {0} day{s0}','近 # 天有吃 #/# 天':'given on {1}/{2} days in the last {0} days','出現哪些狀況要馬上回來？':'What signs mean we should come back right away?','藥要吃到什麼時候？吃完要再檢查嗎？':'How long should the medication continue? Is a recheck needed after?','需要回診嗎？什麼時候？':'Do we need a follow-up visit? When?','飲食或活動需要調整嗎？':'Should diet or activity change?','依活動開始的本機日期歸屬；未記錄不表示沒有活動。':'Counted by the local date each activity started. No record doesn’t mean no activity.','尚無體重紀錄。':'No weights recorded yet.','此摘要由飼主自行紀錄，請與獸醫確認。':'This summary was recorded by the owner — please confirm details with the vet.','（顯示最近 # 筆，共 # 筆；可用上方日期篩選）':'(Showing the latest {0} of {1}. Use the date filter above.)','已記錄份量合計：未知（有填份量 # / # 筆明確觀察）':'Total amount logged: unknown (amount filled in for {0} of {1} clear observations)','已記錄次數合計：未知（有填次數 # / # 筆明確觀察）':'Total count logged: unknown (count filled in for {0} of {1} clear observations)','已記錄份量合計':'Total amount logged','已記錄次數合計':'Total count logged','狀態分布':'Status breakdown','食物／品牌分布':'Food / brand breakdown','無':'None','未知':'Unknown',
 'PawDays｜毛孩日子 V# 開發版':'PawDays V{0} preview',
 // ── tokenized dynamic copy
 '貓咪':'Cat','狗狗':'Dog','男孩':'boy','女孩':'girl','已結紮':'spayed/neutered','性別未填':'sex not set','米克斯':'mixed breed','至少要有兩隻毛孩才能建立群組。':'You need at least two pets to make a group.','（尚未填寫：可在「編輯毛孩檔案 → 照護備註」填寫，之後會自動帶入）':'(Not filled in yet: add it under Edit pet profile → Care notes and it will be filled in automatically.)','# 項待完成':'{0} to do','# 項':'{0} item{s0}','# 筆':'{0} record{s0}','# 篇':'{0} entr{y0}','# 張':'{0} photo{s0}','# 次':'{0} time{s0}','# 分':'{0} min','# 分鐘':'{0} min','# 天':'{0} day{s0}','# 天前':'{0} day{s0} ago','# 週前':'{0} week{s0} ago','# 歲 # 個月':'{0} yr {1} mo','# 歲':'{0} yr','# 筆支出':'{0} expense{s0}','# 筆（# 天）':'{0} record{s0} ({1} day{s1})','#/# 天':'{0}/{1} days','# / # 次':'{0} / {1} times','# / # 天有明確數據 · 沒有明確紀錄可加總（未知，不當作 #）':'Clear data on {0} of {1} days · nothing clear to add up (unknown, not counted as {2})','# 項待完成 · # 項已到時間':'{0} to do · {1} due now','#-# 月曆':'{M1} {0}','#–# 位數字':'{0}–{1} digits','#:# · 依目前排程 · 待記錄':'{0}:{1} · scheduled · not logged yet','#:# · 已給藥紀錄':'{0}:{1} · dose logged','#:# · 用藥':'{0}:{1} · medication','#:# · 用藥 · 已到時間':'{0}:{1} · medication · due now','% #:#':'{%0} {0}:{1}','% · 今天 · 已到時間':'{%0} · today · due now','% · Scheduled: #:# · Given':'{%0} · Scheduled: {0}:{1} · Given','@ · # 項':'{@0} · {0} item{s0}','@ · 活動紀錄':'{@0} · Activity','@ · 生活日記':'{@0} · Journal','@ · 還有 # 天':'{@0} · in {0} day{s0}','@ 今天，# 項紀錄或安排':'{@0}, today · {0} record{s0} or plan{s0}','@，# 項紀錄或安排':'{@0} · {0} record{s0} or plan{s0}','@ ～ @（按事件原日期）':'{@0} – {@1} (by event date)','@。之後依實際完成日期計算。':'{@0}. After that, it’s based on the date it’s actually done.','@：未填／未確定':'{@0}: not recorded / not sure','$ · @ ～ @':'{$0} · {@0} – {@1}','$ · @ ～ @（最近 # 天）':'{$0} · {@0} – {@1} (last {0} days)','@ ～ @':'{@0} – {@1}',
 '上次 #/#':'Last: {md0}','上次 #/# · NT$#':'Last: {md0} · NT${2}','上次 #/# · # 分':'Last: {md0} · {2} min','下次 %（還有 # 天）· 每 # 個月 · 上次 %':'Next {%0} (in {0} day{s0}) · every {1} month{s1} · last {%1}','下次 %（今天）· 每 # 個月':'Next {%0} (today) · every {0} month{s0}','下一次紀念日：@。先儲存時間與提前天數，再加入行事曆。':'Next date: {@0}. Save the time and how many days ahead first, then add it to your calendar.','下次日期會從完成日期起算（每 # 個月）。這裡補記目前這一期；早於上一筆完成的歷史請至健康紀錄新增。完成會記錄到醫療時間軸。':'The next date counts from the day it’s done (every {0} month{s0}). Log the current cycle here; add anything older than the last completion in Health records. Completions appear in the medical timeline.','今天已有填報 # / # 項':'{0} of {1} logged today','今日待辦 # / #':'Today’s to-dos {0} / {1}','已完成 #，共 # 項':'{0} of {1} done','最近 # 天':'Last {0} days','近 # 天':'Last {0} days','最近 # 天・散步 # 次':'Last {0} days · {1} walk{s1}','最近 # 天・散步 # 次・玩耍 # 次':'Last {0} days · {1} walk{s1} · {2} play session{s2}','最近 # 天日常觀察（#/#–#/#）':'Daily observations, last {0} days ({md1}–{md3})','最近一次就醫：@':'Last vet visit: {@0}','相伴第 # 天':'Day {0} together','符合條件 # 筆':'{0} match{es0}','符合條件 # 筆 · @':'{0} match{es0} · {@0}','找到 # 筆，顯示 # 筆':'Found {0}, showing {1}','共 # 筆，顯示 # 筆；餘額和統計包含全部紀錄。':'{0} total, showing {1}. Balance and stats include every record.','共 # 筆；依紀錄日期與目前毛孩計算，包含目前載入的資料。目前以新台幣記帳。':'{0} total, by record date for this pet, including loaded data. Amounts are in New Taiwan dollars.','明確 # 筆':'{0} clear','未確定 # 筆':'{0} not sure','未觀察／不確定 # 筆':'{0} not observed / not sure','有變化紀錄 # 筆':'{0} with changes','第 # 個時間':'Time {0}','提前 # 分鐘':'{0} min early','提前 # 天':'{0} day{s0} early','準時＋提前 # 分鐘':'On time + {0} min early','成員（#～# 隻）':'Members ({0}–{1} pets)','附照片（可略過，最多 # 張）':'Photos (optional, up to {0})','備份全部資料（含照片，單次最多 # MB）':'Back up everything (with photos, up to {0} MB per backup)','毛孩紀錄與 # 張照片已打包完成（# MB）。請點下方按鈕，將檔案存到手機。':'Your pet records and {0} photo{s0} are packed ({1} MB). Tap the button below to save the file to your phone.','本機偏好：# 個自訂分類、# 個觀察範本':'Device preferences: {0} custom categor{ies0}, {1} observation template{s1}','查看已吃藥 # 次':'View {0} dose{s0} given','查看已完成 # 項':'View {0} completed','查看已完成照護 # 項':'View {0} completed care item{s0}','健康與照護紀錄：# 筆':'Health and care records: {0}','日記：# 筆':'Journal entries: {0}','基金收支：# 筆':'Fund records: {0}','用藥：# 筆':'Medications: {0}','支出 NT$#':'Spent NT${0}','未分類 NT$#':'Uncategorized NT${0}','儲蓄目標 NT$#':'Savings goal NT${0}','已記錄支出 NT$#':'Expense logged: NT${0}','# 次 · # 分':'{0} time{s0} · {1} min','# 次 · # 分鐘':'{0} time{s0} · {1} min','# 次 · # 分 · # 天有活動紀錄':'{0} time{s0} · {1} min · active on {2} day{s2}','#/#/# 下午#:#':'{date012}, {pm3}','#/#/# 上午#:#':'{date012}, {am3}','每天 #:# · % 起（長期）':'Every day at {0}:{1} · from {%0} (ongoing)','Next visit +# 個月':'Next visit +{0} month{s0}','Next visit +# 年':'Next visit +{0} year{s0}','Next visit +# 週':'Next visit +{0} week{s0}','已排程：«»，下次 %':'Scheduled: {«0}, next {%0}','«» 已完成，下次 %':'{«0} done, next {%0}','«» 已記錄完成。':'{«0} marked done.','«»：取消這次完成':'{«0}: undo this completion','«»：記錄今天完成':'{«0}: mark done today','補記：«»':'Log past: {«0}','再按一次確認刪除«»':'Tap again to delete {«0}','編輯«»或更換照護項目':'Edit {«0} or change the care item','新增文件：$':'Add document: {$0}','$ 的文件':'{$0}’s documents','$｜健康評估表':'{$0} | Health check sheet','更換 $ 的大頭照':'Change {$0}’s photo','會刪除«»以及下列所有紀錄與這台裝置上的照片：':'This deletes {«0} and all the records below, plus their photos on this device:','請輸入毛孩名字«»確認':'Type your pet’s name, {«0}, to confirm','Type “刪除全部資料” to confirm':'Type “delete all data” to confirm','毛孩：$ · 僅保存於這台裝置，依帳號與毛孩分開，不會套用至其他裝置。':'Pet: {$0} · saved on this device only, separately for each account and pet. Not applied to other devices.','$ 有未結束的玩耍：#:#:#（包含離開 App 的時間）':'{$0} has an unfinished play session: {0}:{1}:{2} (includes time away from the app)','$ 有未結束的散步：#:#:#（包含離開 App 的時間）':'{$0} has an unfinished walk: {0}:{1}:{2} (includes time away from the app)','自訂追蹤 · $':'Custom trackers · {$0}','日常觀察統計 @ ～ @':'Daily observation stats {@0} – {@1}','喝水，@ 至 @；可在下方讀取每日明細':'Drinking, {@0} to {@1}. Daily details are below.','@ 至 @':'{@0} to {@1}','已記錄：«» · #:# 已吃藥':'Logged: {«0} · {0}:{1} given','已還原：«» · #:#，待吃藥':'Undone: {«0} · {0}:{1}, not given yet','收編日 · @':'Gotcha day · {@0}','生日 · @':'Birthday · {@0}','其他 · 例行照護｜«»':'Other · Routine care | {«0}',
 '過敏／不能吃：':'Allergies / foods to avoid: ','年齡：# 歲 # 個月（生日 @）':'Age: {0} yr {1} mo (born {@0})','【最近 # 天日常觀察（#/#–#/#）】':'— Daily observations, last {0} days ({md1}–{md3}) —','【日常觀察統計 @ ～ @】':'— Daily observation stats {@0} – {@1} —',
 '主要狀況：':'Main concern: ','從什麼時候開始：':'Since when: ','沒有記錄：':'Not logged: ','（沒有記錄不代表正常；逐筆時間見 App「健康 → 觀察歷史」）':'(No record doesn’t mean normal. See each entry’s time in the app under Health → Observation history.)','（請補充診所名稱與電話）':'(Add the clinic name and phone)','毛孩：':'Pet: ',
 '基金幣別':'Fund currency','新台幣（NT$）':'New Taiwan dollar (NT$)','美元（NT$）':'US dollar (US$)','每隻毛孩的基金使用一種幣別，可隨時更改。':'Each pet’s fund uses one currency. You can change it any time.',
 '每隻毛孩的基金使用一種幣別，金額不會自動換算。記下第一筆基金紀錄後就不能更改。':'Each pet’s fund uses one currency, and amounts are never converted. It can’t be changed after the first fund record.',
 '基金幣別：新台幣（NT$）。':'Fund currency: New Taiwan dollar (NT$).','基金幣別：美元（NT$）。':'Fund currency: US dollar (US$).',
 '基金幣別：新台幣（NT$）。已有基金紀錄，幣別不能更改，舊金額不會被改標成其他幣別。':'Fund currency: New Taiwan dollar (NT$). This fund already has records, so the currency is locked and past amounts are never relabeled.',
 '基金幣別：美元（NT$）。已有基金紀錄，幣別不能更改，舊金額不會被改標成其他幣別。':'Fund currency: US dollar (US$). This fund already has records, so the currency is locked and past amounts are never relabeled.',
 '已有基金紀錄，幣別不能更改；舊金額不會被改標成其他幣別':'This fund already has records, so the currency can’t be changed. Past amounts are never relabeled.',
 '這個帳號目前不能更改基金幣別':'The fund currency can’t be changed on this account right now.',
 '儲蓄目標與基金幣別已更新':'Savings goal and fund currency updated',
 '美元記帳，不涉及轉帳或資金保管':'Kept in US dollars. No transfers or money is held.',
 '共 # 筆；依紀錄日期與目前毛孩計算，包含目前載入的資料。目前以美元記帳。':'{0} total, by record date for this pet, including loaded data. Amounts are in US dollars.',
 '群組裡的毛孩使用不同的基金幣別（新台幣與美元），共同支出無法分攤。請到各自毛孩的基金頁分別記錄。':'Pets in this group use different fund currencies (NT$ and US$), so a shared expense can’t be split. Log it on each pet’s fund page instead.',
 '群組裡的毛孩使用不同的基金幣別，共同支出無法分攤；請到各自毛孩的基金頁分別記錄':'Pets in this group use different fund currencies, so a shared expense can’t be split. Log it on each pet’s fund page instead.',
 '已存入 NT$#':'Added NT${0}','金額 NT$':'Amount (NT$)','醫療預備金目標 NT$':'Medical fund goal (NT$)','總金額 NT$':'Total (NT$)','每月預算 NT$':'Monthly budget (NT$)','金額加 NT$#':'Add NT${0}','金額減 NT$#':'Subtract NT${0}',
 '再記':'Log again','存範本':'Save as template','儲存新名稱':'Save new name','舊紀錄不會被改寫。改名後的舊分類會保留，方便查看歷史。':'Old records aren’t rewritten. The old category name is kept so your history stays easy to read.',
 '撤回會移除這一筆紀錄並更新今日摘要、月曆與看診包。請先確認內容。':'Withdrawing removes this record and updates today’s summary, the calendar and the vet visit pack. Check it first.','確認撤回這一筆':'Withdraw this record',
 '修改不改寫原記錄者':'editing doesn’t change who logged it','飼主備註':'Owner notes','飼主備註重點':'Owner note highlights','本日已填紀錄小計':'Today’s logged subtotal',
 '僅合計已填數值；不同項目、食物、單位分開，不推估全天總量。':'Only amounts you filled in are added up. Items, foods and units are kept separate, and no full-day total is estimated.',
 '帶入上次內容（保留本次時間）':'Use last entry (keep this time)','查看更多（目前 # / # 筆）':'Show more ({0} of {1})','復原這次 # 項':'Undo these {0} item{s0}','已復原這次 # 項觀察':'Undid {0} observation{s0}',
 '# / # 天有明確數據 · 已填合計 # 筆':'Clear data on {0} of {1} days · {2} logged','吃完':'Finished it','和平常差不多':'About the same as usual','成形':'Well formed','有嘔吐':'Vomited','棕色':'Brown','淡黃色':'Pale yellow','吐毛球':'Hairball','毛髮':'hair','貓砂盆':'Litter box','尿尿':'Pee','精神':'Energy','乾糧':'Dry food','罐頭':'Wet food','零食':'Treats',
 '每 # 個月':'every {0} month{s0}','每 # 週':'every {0} week{s0}','每 # 天':'every {0} day{s0}',
 };
 // Long-tail messages live in features/english-native-strings.js (synced just above this block); entries here win.
 if(typeof PAWDAYS_EN_STRINGS==='object')for(const k of Object.keys(PAWDAYS_EN_STRINGS))if(!Object.hasOwn(D,k))D[k]=PAWDAYS_EN_STRINGS[k];
 /* Regex rules for copy whose structure the token keys can't express. Each returns English or null. */
 const groupNames=v=>v.replace(/、/g,', ').replace(/（已刪除的毛孩）/g,'(deleted pet)');
 const RULES=[
  // Group activities: pet and group names are shown exactly as typed.
  [/^將為 (\d+) 隻各記一筆[：:](.+)$/s,m=>'One entry for each of '+m[1]+' pets: '+groupNames(m[2])],
  [/^計時中，結束時將為 (\d+) 隻各記一筆[：:](.+)$/s,m=>'Timer running. Finishing saves one entry for each of '+m[1]+' pets: '+groupNames(m[2])],
  [/^共同(散步|玩耍|其他活動|日記|支出|觀察)[：:](.+)$/s,m=>({散步:'Group walk',玩耍:'Group play',其他活動:'Group activity',日記:'Group journal',支出:'Shared expense',觀察:'Group observation'})[m[1]]+': '+m[2]],
  [/^「(.+)」一起記錄$/s,m=>'Log together: '+m[1]],
  [/^👥 (.+)（(\d+) 隻）$/su,m=>'👥 '+m[1]+' ('+m[2]+' pets)'],
  [/^已為 (.+) 各記一筆(散步|玩耍|其他活動)（([\d:]+)）$/s,m=>({散步:'Walk',玩耍:'Play',其他活動:'Activity'})[m[2]]+' saved for '+groupNames(m[1])+' ('+m[3]+')'],
  [/^未能儲存[：:]\s*(.+)$/s,m=>'Could not save: '+tx(m[1])],
  [/^Safari 無法啟用[：:]\s*(.+)$/s,m=>'Safari could not be enabled: '+tx(m[1])],
  [/^下次 (.+?)（今天）\s*·\s*(.+)$/,m=>'Next '+polish(m[1])+' (today) · '+tx(m[2])],
  [/^下次 (.+)$/s,m=>'Next '+tx(m[1])],
  [/^([\d、-]+)。遇到不存在的日期，以當月最後一天安排；下一期回到原日期。$/,m=>polish(m[1]) + '. If a date does not exist, the last day of that month is used. The next occurrence returns to the original date.'],
  [/^固定日期：下次仍依原排程（(.+)）。這裡補記目前這一期；早於上一筆完成的歷史請至健康紀錄新增。完成會記錄到醫療時間軸。$/,m=>'Fixed dates: the next occurrence stays on the original schedule ('+tx(m[1])+'). This logs the current occurrence. Add older history in Health records. Completion appears on the medical timeline.'],
  [/^(.+?) (\d+) 筆$/,m=>{const t=tx(m[1]);return CJK.test(t)?null:t+' ('+m[2]+')'}],
  [/^(.+?) (\d+) 天$/,m=>{const t=tx(m[1]);return CJK.test(t)?null:t+' ('+m[2]+' day'+(m[2]==='1'?'':'s')+')'}],
  [/^和平常不同的天數：(.+)$/,m=>'Days different from usual: '+m[1].split(/[、，,]\s*/).map(x=>tx(x)).join(', ')],
  [/^(.+?) 已記錄[。.]$/,m=>{const t=mixed(m[1]);return CJK.test(t)?null:t+' logged.'}],
  [/^(.+?) 已完成$/,m=>{const t=tx(m[1]);return CJK.test(t)?null:t+' done'}],
  [/^已再記一筆(.+?)；可從日常觀察復原$/,m=>'Logged another '+tx(m[1]).toLowerCase()+' entry. You can undo it from Daily observations.'],
  [/^已記錄 (\d+) 項[:：] ?(.+)$/,m=>'Logged '+m[1]+' item'+(m[1]==='1'?'':'s')+': '+mixed(m[2])],
  [/^儲存 (\d+) 項[:：] ?(.+)$/,m=>'Save '+m[1]+' item'+(m[1]==='1'?'':'s')+': '+mixed(m[2])],
  [/^已帶入上次[:：] ?(.+?)[.。] ?時間仍是這次[,，] ?請核對後儲存[.。]$/,m=>'Filled in from last time: '+mixed(m[1])+'. The time stays as this entry’s — check it, then save.'],
  [/^編輯(.+?)觀察$/,m=>{const t=tx(m[1]);return CJK.test(t)?null:'Edit '+t.toLowerCase()+' observation'}],
  [/^上次 (\d+(?:\.\d+)?) kg[（(](\d+) g[）)] · (\d{1,2})\/(\d{1,2})$/,m=>'Last: '+m[1]+' kg ('+Number(m[2]).toLocaleString('en-US')+' g) · '+md(m[3],m[4])],
  [/^([^·|]+?) 起至 ([^·|]+)$/,m=>{const a=polish(frags(tx(m[1]))),b=polish(frags(tx(m[2])));return CJK.test(a+b)?null:'from '+a+' to '+b}],
  [/^上次 ([^·|]+)$/,m=>{const t=polish(frags(tx(m[1])));return CJK.test(t)?null:'last '+t}],
  [/^週([日一二三四五六]) (\d{1,2})\/(\d{1,2})(.*)$/,m=>{const rest=m[4]?mixed(m[4]):'';return CJK.test(rest)?null:WD[m[1]]+', '+md(m[2],m[3])+rest}],
  [/^([A-Za-z][A-Za-z /&’'()-]*): (.+)$/,m=>{const t=mixed(m[2]);return t===m[2]?null:m[1]+': '+t}],
  [/^群組「(.+?)」共同支出 ((?:NT|US)?\$[\d,.]+)(?:・([\s\S]*))?$/,m=>'Group “'+m[1]+'” shared expense '+m[2]+(m[3]?' · '+m[3]:'')],
  [/^例行照護｜([^｜\n]+)(?:｜([\s\S]*))?$/,m=>'Routine care | '+tx(m[1])+(m[2]?' | '+m[2]:'')],
  [/^(.+?) (\d{1,2}):(\d{2}) 取消已吃藥$/,m=>'Undo '+m[1]+' at '+t12(m[2],m[3])],
  [/^(.+?) (\d{1,2}):(\d{2}) 記錄已吃藥$/,m=>'Mark '+m[1]+' at '+t12(m[2],m[3])+' as given'],
  [/^已記錄：(.+?) · (\d{1,2}):(\d{2}) 已吃藥$/,m=>'Logged: '+m[1]+' · '+t12(m[2],m[3])+' given'],
  [/^已還原：(.+?) · (\d{1,2}):(\d{2})，待吃藥$/,m=>'Undone: '+m[1]+' · '+t12(m[2],m[3])+', not given yet'],
  [/^(.+?)：取消這次完成$/,m=>tx(m[1])+': undo this completion'],
  [/^(.+?)：記錄今天完成$/,m=>tx(m[1])+': mark done today'],
  [/^(.+?) 已完成，下次 (.+)$/,m=>tx(m[1])+' done — next '+tx(m[2])],
  [/^(.+?) 已記錄完成。$/,m=>tx(m[1])+' marked done.'],
  [/^已排程：(.+?)，下次 (.+)$/,m=>'Scheduled: '+tx(m[1])+' — next '+tx(m[2])],
  [/^補記：(.+)$/,m=>'Log past: '+tx(m[1])],
  [/^(.+?)。沒有記錄不代表正常。$/,m=>tx(m[1])+'. No record doesn’t mean normal.'],
  [/^(.+?)（(可略過|可留空|選填|可留白)）$/,m=>tx(m[1])+' (optional)'],
  [/^操作失敗：(.+)$/s,m=>'Something went wrong: '+tx(m[1])],
  [/^(.+?)｜每天 (\d{1,2}):(\d{2}) · (.+?) 起（長期）｜(.*)$/,m=>m[1]+' | Every day at '+m[2]+':'+m[3]+' · from '+tx(m[4])+' (ongoing) | '+m[5]],
  [/^毛孩：(.+?)（(.+)）$/,m=>'Pet: '+m[1]+' ('+m[2].split('・').map(t=>({'貓':'cat','狗':'dog','公':'male','母':'female','性別未填':'sex not given','已結紮':'spayed/neutered','未結紮':'not spayed/neutered'})[t]||tx(t)).join(' · ')+')'],
  [/^(.*?) · (\d+) 歲 (\d+) 個月 · (男孩|女孩)$/,m=>(({'貓咪':'Cat','狗狗':'Dog'})[m[1]]||m[1])+' · '+m[2]+' yr '+m[3]+' mo · '+(m[4]==='男孩'?'boy':'girl')],
  [/^(貓咪|狗狗) · 性別未填$/,m=>(m[1]==='貓咪'?'Cat':'Dog')+' · sex not given'],
  [/^編輯(.+?)或更換照護項目$/,m=>'Edit '+tx(m[1])+' or change the care item'],
  [/^選擇 (#[0-9a-fA-F]{3,8})$/,m=>'Choose '+m[1]],
  [/^(\d{4})\/(\d{1,2})\/(\d{1,2}) (上午|下午)(\d{1,2}):(\d{2})(?::\d{2})?$/,m=>isoDate(m[1],m[2],m[3])+', '+t12((+m[5]%12)+(m[4]==='下午'?12:0),m[6])],
  [/^(\d{4})\/(\d{1,2})\/(\d{1,2})$/,m=>isoDate(m[1],m[2],m[3])],
  [/^• (.+?)：(\d+) 筆；有填報 (\d+)\/(\d+) 天，明確觀察 (\d+)\/(\d+) 天；未填報日期：(.*)$/,m=>'• '+tx(m[1])+': '+m[2]+' record'+(m[2]==='1'?'':'s')+'; logged on '+m[3]+'/'+m[4]+' days, clear on '+m[5]+'/'+m[6]+' days; missing: '+m[7].split('、').map(tx).join(', ')],
  [/^(.+?)：$/,m=>{const t=tx(m[1]);return t===m[1]?null:t+':'}],
  [/^(.+?)：(.+)$/,m=>{const a=tx(m[1]);return a===m[1]?null:a+': '+tx(m[2])}],
 ];
 const SPLITS=[[/^[^\p{L}\p{N}\uE000-\uEFFF　-〿㐀-鿿＀-￯]*/u,/[^\p{L}\p{N}\uE000-\uEFFF　-〿㐀-鿿＀-￯]*$/u],[/^[^\p{L}\p{N}\uE000-\uEFFF　-〿㐀-鿿＀-￯]*/u,/[^、-。㐀-鿿」】）]*$/u],[/^[^㐀-鿿「【（]*/u,/[^\p{L}\p{N}\uE000-\uEFFF　-〿㐀-鿿＀-￯]*$/u],[/^[^㐀-鿿「【（]*/u,/[^、-。㐀-鿿」】）]*$/u]];
 const punct=x=>x.replace(/[（）：，、；｜～＋－。「」『』！？・／]/g,c=>PUNCT[c]).replace(/ {2,}/g,' ');
 const SEP=/( · |・|｜| \| |；|，|、|：|。)/;
 const PUNCT={'（':' (','）':')','：':': ','，':', ','、':', ','；':'; ','｜':' | ','～':' – ','＋':'+','－':'−','。':'. ','「':'“','」':'”','『':'“','』':'”','！':'!','？':'?','…':'…','・':' · ','／':' / '};
 const cache=new Map();
 let names=[];
 function petNames(){try{return (meta?.state?.pets||[]).map(p=>String(p.name||'')).filter(n=>n.length>0).sort((a,b)=>b.length-a.length)}catch{return []}}
 function tokenize(s,q=true){
  const nums=[],dates=[],wds=[],pets=[],quotes=[];let k=s;
  if(q)k=k.replace(/「([^」]*)」/g,(_,q)=>{quotes.push(q);return '«»'});
  k=k.replace(/[\uE800-\uEFFF]/g,n=>{pets.push(n);return '$'});
  if(names.length){const re=new RegExp(names.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|'),'g');k=k.replace(re,n=>{pets.push(n);return '$'})}
  k=k.replace(/(\d{4})-(\d{2})-(\d{2})/g,(_,y,m,d)=>{dates.push([y,m,d]);return '@'});
  k=k.replace(/(\d{1,2})\/(\d{1,2})（([日一二三四五六])）/g,(_,m,d,w)=>{wds.push([m,d,w]);return '%'});
  k=k.replace(/\d+(?:[.,]\d+)*/g,n=>{nums.push(n);return '#'});
  return {k,nums,dates,wds,pets,quotes};
 }
 function fill(v,tk){
  const n=tk.nums;
  return v.replace(/\{date(\d)(\d)(\d)\}/g,(_,a,b,c)=>isoDate(n[+a],n[+b],n[+c]))
   .replace(/\{(s|y|es|ies|M|md|@|%|\$|«|am|pm)?(\d+)\}/g,(all,f,a)=>{
   const i=+a;
   if(!f)return n[i]??'';
   if(f==='s')return n[i]==='1'?'':'s';
   if(f==='y'||f==='ies')return n[i]==='1'?'y':'ies';
   if(f==='es')return n[i]==='1'?'':'es';
   if(f==='M')return MONTH[+n[i]-1]||n[i];
   if(f==='md')return md(n[i],n[i+1]);
   if(f==='@'){const d=tk.dates[i];return d?isoDate(d[0],d[1],d[2]):''}
   if(f==='%'){const d=tk.wds[i];return d?WD[d[2]]+', '+md(d[0],d[1]):''}
   if(f==='$')return tk.pets[i]??'';
   if(f==='«'){const q=tk.quotes[i]??'';return '“'+(CJK.test(q)?tx(q):q)+'”'}
   if(f==='pm'||f==='am'){const h=+n[i]%12+(f==='pm'?12:0);return t12(h,n[i+1])}
   return all;
  });
 }
 function lookup(s){
  if(Object.hasOwn(D,s))return D[s];
  for(const q of [true,false]){const tk=tokenize(s,q);if(tk.k!==s&&Object.hasOwn(D,tk.k))return fill(D[tk.k],tk)}
  for(const [re,fn] of RULES){const m=s.match(re);if(m){const r=fn(m);if(r!=null)return r}}
  return null;
 }
 function polish(s){
  let r=s.replace(/(\d{1,2})\/(\d{1,2})（([日一二三四五六])）/g,(_,m,d,w)=>WD[w]+', '+md(m,d));
  r=r.replace(/[（）：，、；｜～＋－。「」『』！？・／]/g,c=>PUNCT[c]);
  r=r.replace(/(\d{4})-(\d{2})-(\d{2})/g,(_,y,m,d)=>isoDate(y,m,d));
  r=r.replace(/(?<![\d:])(\d{1,2}):(\d{2})(?![\d:])(?!\s?[AP]M)/g,(_,h,m)=>+h<24?t12(h,m):h+':'+m);
  r=r.replace(/((?:Sun|Mon|Tue|Wed|Thu|Fri|Sat), [A-Z][a-z]{2} \d{1,2}) (\d{1,2}:\d{2} [AP]M)/g,'$1 at $2');
  r=r.replace(/NT\$(\d{4,})(?![\d,])/g,(_,n)=>'NT$'+Number(n).toLocaleString('en-US'));
  return r.replace(/ {2,}/g,' ').replace(/\( /g,'(').replace(/ \)/g,')').replace(/ ([,.;:])/g,'$1').replace(/\. $/,'.').replace(/\s+$/,m=>m.includes('\n')?m:'');
 }
 // Fragments that GPT's English text sometimes still carries around Chinese words.
 const FRAGS=[[/\((\d+) 筆已填\)/g,'($1 logged)'],[/[（(]有填份量 (\d+) \/ (\d+) 筆明確觀察[）)]/g,(_,a,b)=>'(amount given for '+a+' of '+b+' clear observation'+(b==='1'?'':'s')+')'],
  [/[（(]有填次數 (\d+) \/ (\d+) 筆明確觀察[）)]/g,(_,a,b)=>'(count given for '+a+' of '+b+' clear observation'+(b==='1'?'':'s')+')'],[/共 (\d+) 次/g,(_,n)=>n+' time'+(n==='1'?'':'s')+' in all'],
  [/已填 (\d+(?:\.\d+)?) ?(g|mL|ml)\b/g,'$1 $2 logged'],[/近 (\d+) 天有吃 (\d+)\/(\d+) 次/g,(_,d,a,b)=>'given '+a+' of '+b+' dose'+(b==='1'?'':'s')+' in the last '+d+' days'],
  [/(\d{1,2})\/(\d{1,2}) \(([日一二三四五六])\)/g,(_,m,d,w)=>WD[w]+', '+md(m,d)],[/(\d{1,2})\/(\d{1,2}) \((Sun|Mon|Tue|Wed|Thu|Fri|Sat)\)/g,(_,m,d,w)=>w+', '+md(m,d)],
  [/((?:Sun|Mon|Tue|Wed|Thu|Fri|Sat), [A-Z][a-z]{2} \d{1,2}) 起至 ((?:Sun|Mon|Tue|Wed|Thu|Fri|Sat), [A-Z][a-z]{2} \d{1,2})/g,'from $1 to $2'],[/((?:Sun|Mon|Tue|Wed|Thu|Fri|Sat), [A-Z][a-z]{2} \d{1,2}) 起(?!至)/g,'from $1']];
 function frags(s){for(const [re,f] of FRAGS)s=s.replace(re,f);return s}
 // Mixed English/Chinese runs: translate each Chinese piece between separators on its own.
 let mixDepth=0;
 function mixed(s){
  s=frags(s);if(!CJK.test(s)||mixDepth>2)return s;
  mixDepth++;try{return s.split(/(\s*[,;()·|]\s*|: |\s+\/\s+|[.。](?=\s|$))/).map(p=>{if(!p||!CJK.test(p))return p;let t=core(p.trim());if(CJK.test(t))t=p.split(/(\s+)/).map(q=>CJK.test(q)?core(q):q).join('');return CJK.test(t)?p:p.replace(p.trim(),polish(t))}).join('');}finally{mixDepth--}
 }
 const SEP1=/( · |｜| \| )/;
 function segments(s){const a=seg1(s,SEP1);if(a&&a.full)return a;const b=seg1(s,SEP);if(b&&b.full)return b;return a||b}
 function seg1(s,SEP){const parts=s.split(SEP);if(parts.length<2)return null;let changed=false,full=true;const out=parts.map(p=>{if(!p||SEP.test(p)||!CJK.test(p))return p;const t=core(p);if(t!==p)changed=true;if(CJK.test(t))full=false;return t});return changed?{text:out.join(''),full}:null}
 function core(s){
  // 1) whole string
  let r=lookup(s);if(r!=null)return r;
  // 1a) known fragments (dates in ASCII brackets, 'X 起至 Y', logged counts)
  {const f=frags(s);if(f!==s)return CJK.test(f)?core(f):f}
  // 2) heading lines 【X】
  let m=s.match(/^【(.+)】$/);if(m){const inner=core(m[1]);return '— '+inner.replace(/^— | —$/g,'')+' —'}
  // 2a) every segment translates
  {const seg=segments(s);if(seg&&seg.full)return seg.text}
  // 2b) only dates / punctuation need converting
  if(/[日一二三四五六]）/.test(s)){const p=polish(s);if(!CJK.test(p))return p}
  // 3) strip a non-CJK prefix (emoji, symbols, pet or item name) and suffix; try narrow and wide splits
  for(const [pre,suf] of SPLITS){let a=s.match(pre)[0];a=a.replace(/[\d.,]+\s*$/,'');const b=s.slice(a.length).match(suf)[0];const mid=s.slice(a.length,s.length-b.length);if(!mid||(!a&&!b)||!CJK.test(mid))continue;const inner=core(mid);if(inner!==mid){let p2=punct(a);if(/^[’']s/.test(inner))p2=p2.replace(/\s+$/,'');return p2+inner+punct(b)}}
  // 4) "A（B）"
  m=s.match(/^(.+?)（(.+)）$/);if(m){const a=core(m[1]),b=core(m[2]);if(a!==m[1]||b!==m[2])return a+' ('+b+')'}
  // 5) mixed English + Chinese (English prefix already present)
  if(mixDepth<2&&/[A-Za-z]{3}/.test(s)){const t=mixed(s);if(!CJK.test(t))return t}
  // 6) segments (partial)
  const seg=segments(s);if(seg)return seg.text;
  return s;
 }
 function tx(s){
  if(typeof s!=='string'||!NEED.test(s))return s;
  if(cache.has(s))return cache.get(s);
  // US-dollar amounts reuse the NT$ patterns, then show as US$ so the two currencies are never confused.
  if(!s.includes('NT$')&&/US\$|(?<![A-Za-z])\$\d/.test(s)){const o=tx(s.replace(/US\$|(?<![A-Za-z])\$(?=\d)/g,'NT$')).replace(/NT\$/g,'US$');cache.set(s,o);return o}
  let out;
  if(s.includes('\n'))out=s.split('\n').map(l=>tx(l)).join('\n');
  else{const lead=s.match(/^\s*/)[0],trail=s.match(/\s*$/)[0],body=s.trim();const r=core(body);if(r!==body)out=lead+polish(r)+trail;else{const p=polish(body);out=CJK.test(p)?s:lead+p+trail}}
  if(cache.size>4000)cache.clear();cache.set(s,out);return out;
 }
 // What the owner typed is never translated. Before a string is translated, every piece of it that came from the
 // owner becomes one opaque character, and goes back unchanged afterwards. Pieces are recognised in three ways:
 //  1. ownText(v) marks a value where it is shown, which also settles words the app uses itself (a pet called 散步);
 //  2. anything saved in the records or in this device's PawDays storage, unless the app's own copy contains it;
 //  3. English copy that uiCopy() already built around the owner's words.
 const MARK=/[\uFDD0\uFDD1]/,unmark=v=>v.replace(/[\uFDD0\uFDD1]/g,'');
 const OWN=/\uFDD0([^\uFDD1]*)\uFDD1|[\uE000-\uEFFF]/g,SLOT0=0xE000,PET0=0xE800,SLOTS=0x800;
 let own=new Map(),ownKey='',uiText='',ownStore=new Map();const ambiguous=new Map();
 function ownable(v){let a=ambiguous.get(v);if(a===undefined){uiText||=Object.keys(D).join('\n');a=!uiText.includes(v);if(ambiguous.size>20000)ambiguous.clear();ambiguous.set(v,a)}return a}
 // Notes with the app's own layout (例行照護｜…, and 分類：… / 品牌：… in the fund and observation tables): only the owner's
 // part of a line is kept. In any other record the whole line is the owner's, whatever signs it contains.
 const LAYOUT=/^(?:例行照護|美容／護理|心情／睡眠|🏅 里程碑|🫁 呼吸次數|⏱️ 事件計時|🌸 生理週期(?:開始|結束))｜/u;
 function collect(v,out,depth=0,tags=true){
  if(typeof v==='string'){if(!CJK.test(v)||v.length>20000)return;
   for(const line of v.split('\n')){const y=line.trim();if(!CJK.test(y))continue;const tag=tags&&y.match(/^([㐀-鿿]{2,6})：(.+)$/);if(tag&&!ownable(tag[1])){if(CJK.test(tag[2]))out.add(tag[2].trim());continue}
    const parts=y.split('｜').map(x=>x.trim());if(!LAYOUT.test(y))out.add(y);for(const x of parts)if(CJK.test(x))out.add(x)}}
  else if(v&&typeof v==='object'&&depth<9)for(const x of Object.values(v))collect(x,out,depth+1,tags);
 }
 // Ready-built English may also carry one of the app's own Chinese labels; only copy with the owner's words in it is final.
 let typed=new Set();const byOwner=new Map();
 function fromOwner(v){let a=byOwner.get(v);if(a===undefined){a=MARK.test(v)||[...typed].some(x=>v.includes(x));if(!a)a=(v.match(/[㐀-鿿]+/g)||[]).some(x=>ownable(x));byOwner.set(v,a)}return a}
 function refreshOwn(){
  const found=new Set();
  try{for(const [k,v] of Object.entries(meta.state||{}))collect(v,found,0,!/^(?:diary_entries|health_records)$/.test(k));collect(meta.user?.user_metadata?.display_name,found)}catch{}
  try{const next=new Map();for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!/^pawdays/i.test(k)||k===STORE_KEY)continue;const raw=localStorage.getItem(k),old=ownStore.get(k);let words=old?.raw===raw?old.words:null;
   if(!words){words=new Set();if(CJK.test(raw)||raw.includes('\\u')){let v=raw;try{v=JSON.parse(raw)}catch{}collect(v,words)}}next.set(k,{raw,words});for(const w of words)found.add(w)}ownStore=next}catch{}
  if(typed.size!==found.size||[...found].some(v=>!typed.has(v))){typed=found;byOwner.clear()}
  const list=[...found].filter(ownable).sort((a,b)=>b.length-a.length),key=list.join('\u0000');if(key===ownKey)return;
  ownKey=key;own=new Map();for(const v of list){const c=v[0];if(!own.has(c))own.set(c,[]);own.get(c).push(v)}
 }
 function protect(s){
  const slots=[],pets=[];const slot=v=>{const pet=names.includes(v),a=pet?pets:slots;if(a.length>=SLOTS)return v;a.push(v);return String.fromCharCode((pet?PET0:SLOT0)+a.length-1)};
  let t=unmark(s.replace(OWN,(all,v)=>v===undefined?slot(all):v?slot(v):''));
  if(CJK.test(t)){for(const v of authoredCopy)if(t.includes(v)&&fromOwner(v))t=t.split(v).join(slot(v));
   let out='',i=0;while(i<t.length){const hit=own.get(t[i])?.find(v=>t.startsWith(v,i));if(hit){out+=slot(hit);i+=hit.length}else out+=t[i++]}t=out}
  return {t,back:r=>slots.length||pets.length?r.replace(/[\uE000-\uEFFF]/g,c=>{const n=c.charCodeAt(0);return (n>=PET0?pets[n-PET0]:slots[n-SLOT0])??c}):r};
 }
 // A mixed sentence may need a second pass (one step turns the date into English, the next one the words around it).
 // Passes run while the owner's words are still placeholders; `left` keeps results that still hold interface Chinese.
 const left=new Set();
 function translate(s){if(typeof s!=='string'||!s)return s;const {t,back}=protect(s);let r=tx(t);for(let i=0;i<2&&CJK.test(r);i++){const n=tx(r);if(n===r)break;r=n}const v=back(r);if(CJK.test(r)){if(left.size>4000)left.clear();left.add(v)}else left.delete(v);return v}
 const original=new Map();// node -> original text / attribute map
 const done=new WeakMap();// node -> what this layer wrote there, so its own output is not translated again
 function settled(node,key,v){return done.get(node)?.[key]===v}
 // Other code sometimes adds words around text this layer already wrote; that part is finished, whatever it contains.
 // A text node may also be cut in two (an emoji moved into its own span): what is left of finished text stays finished.
 function rework(node,key,v){const was=done.get(node)?.[key]??(key==='#text'?done.get(node.parentElement)?.['#text']:undefined);if(was&&was!==v&&CJK.test(was)&&!left.has(was)&&CJK.test(v)&&!MARK.test(v)&&was.endsWith(v))return v;return translate(was&&CJK.test(was)&&!left.has(was)&&v.includes(was)&&!MARK.test(v)?v.replace(was,()=>'\uFDD0'+was+'\uFDD1'):v)}
 function settle(node,key,v){let m=done.get(node);if(!m)done.set(node,m={});m[key]=v}
 function active(){try{return currentLocale()==='en'}catch{return false}}
 function remember(node,key,value){let m=original.get(node);if(!m){m={};original.set(node,m)}if(!(key in m))m[key]=value}
 function doText(n){const el=n.parentElement;const v=n.nodeValue;if(!v||!el||settled(n,'#text',v))return;if(el.closest('textarea')&&!el.closest('#care-handoff-text'))return;const plain=unmark(v);if(el.closest('script,style,[contenteditable],[data-no-translate],[data-sr-preview-text],.sr-file-content,.locale-choices span')){if(plain!==v)n.nodeValue=plain;return}if(!NEED.test(v)&&!MARK.test(v))return;const t=rework(n,'#text',v);settle(n,'#text',t);settle(el,'#text',t);if(t!==v){remember(n,'#text',plain);n.nodeValue=t;if(el.id==='care-handoff-text'&&el.value===v)el.value=t}}
 const ATTRS=['aria-label','placeholder','title','alt'];
 function doAttrs(el){if(el.closest&&el.closest('[data-no-translate],.locale-choices'))return;for(const a of ATTRS){const v=el.getAttribute?.(a);if(v&&(NEED.test(v)||MARK.test(v))&&!settled(el,a,v)){const t=rework(el,a,v);settle(el,a,t);if(t!==v){remember(el,a,unmark(v));el.setAttribute(a,t)}}}}
 function walk(root){
  if(root.nodeType===3){doText(root);return}
  if(root.nodeType!==1&&root.nodeType!==9&&root.nodeType!==11)return;
  if(root.nodeType===1)doAttrs(root);
  const w=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT);let n;
  while((n=w.nextNode())){if(n.nodeType===3)doText(n);else doAttrs(n)}
 }
 function restore(){for(const [node,m] of original){for(const [k,v] of Object.entries(m)){if(k==='#text'){if(node.isConnected&&CJK.test(v))node.nodeValue=v}else if(node.isConnected)node.setAttribute(k,v)}}original.clear();cache.clear()}
 // Notes the app filled in while in English (e.g. "Happiness Moment") read in Chinese again in zh mode.
 // Exact matches only (optionally after an emoji); typed text and form fields are never touched.
 let ZH=null;
 function zhMap(){if(ZH)return ZH;ZH=new Map();try{for(const [z,e] of DEFAULT_NOTES)ZH.set(e,z)}catch{}return ZH}
 // English mode: notes saved with the older '… Moment' wording read as today's one-word default.
 let LEG=null;function legacyMap(){if(LEG)return LEG;LEG=new Map();try{const first=new Map();for(const [z,e] of DEFAULT_NOTES)if(!first.has(z))first.set(z,e);for(const [z,e] of DEFAULT_NOTES)if(first.get(z)!==e)LEG.set(e,first.get(z))}catch{}return LEG}
 function zhText(n,map0){const el=n.parentElement;if(!el||el.closest('script,style,textarea,[contenteditable],[data-no-translate]'))return;const v=n.nodeValue;if(!v||!/[A-Za-z]/.test(v)||v.length>40)return;const t=v.trim(),map=map0||zhMap();
  let r=map.get(t);if(r==null){const m=t.match(/^([^A-Za-z\s]+\s)(.+)$/u);if(m&&map.has(m[2]))r=m[1]+map.get(m[2])}if(r!=null)n.nodeValue=v.replace(t,r)}
 function zhWalk(root,map){if(!root)return;if(root.nodeType===3){zhText(root,map);return}if(root.nodeType!==1&&root.nodeType!==9&&root.nodeType!==11)return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))zhText(n,map)}
 function zhDefaults(records){if(!zhMap().size)return;if(!records){zhWalk(document.documentElement);return}for(const r of records){if(r.type==='childList')for(const n of r.addedNodes)zhWalk(n);else if(r.type==='characterData')zhText(r.target)}}
 let lastActive=false,busy=false;
 function sweep(records){
  if(busy)return;busy=true;
  try{
   const on=active();
   if(!on){if(lastActive)restore();lastActive=false;zhDefaults(records);return}
   if(!lastActive){names=petNames();cache.clear();lastActive=true;refreshOwn();walk(document.documentElement);zhWalk(document.documentElement,legacyMap());return}
   const nn=petNames();if(nn.join('\u0000')!==names.join('\u0000')){names=nn;cache.clear()}
   if((records||[]).some(r=>r.type==='childList'&&[...r.addedNodes].some(n=>n.nodeType===1)))refreshOwn();
   for(const r of records||[]){
    if(r.type==='childList')for(const n of r.addedNodes){walk(n);zhWalk(n,legacyMap())}
    else if(r.type==='characterData')doText(r.target);
    else if(r.type==='attributes')doAttrs(r.target);
   }
   for(const a of [...original.keys()])if(!a.isConnected&&a!==document)original.delete(a);
  }finally{busy=false}
 }
 function wrapDialogs(){
  for(const k of ['alert','confirm','prompt']){const f=window[k];if(typeof f!=='function'||f.__en)continue;const g=function(msg,...rest){return f.call(this,active()?translate(String(msg??'')):msg,...rest)};g.__en=true;window[k]=g}
  const C=window.CanvasRenderingContext2D?.prototype;
  if(C&&!C.__en){for(const k of ['fillText','strokeText','measureText']){const f=C[k];if(typeof f!=='function')continue;C[k]=function(text,...rest){return f.call(this,active()&&typeof text==='string'?translate(text):text,...rest)}}C.__en=true}
  const nav=window.navigator;
  if(nav?.share&&!nav.share.__en){const f=nav.share.bind(nav);const g=d=>{const editor=document.querySelector('#care-handoff-text');const authoredDraft=editor&&typeof d?.text==='string'&&d.text===editor.value;return f(active()&&d&&!authoredDraft?{...d,...(d.title?{title:translate(d.title)}:{}),...(d.text?{text:translate(d.text)}:{})}:d)};g.__en=true;try{nav.share=g}catch{}}
 }
 function install(){
  if(typeof document==='undefined'||typeof MutationObserver==='undefined')return;
  // GPT's locale note says most content is still Chinese; with this layer it no longer is.
  try{const en=LOCALES.en.strings;en['locale.note']='The whole app is shown in English. Names, notes and anything you type stay exactly as you wrote them.';en['locale.saved']='Display language updated.';en['locale.partial']='';}catch{}
  wrapDialogs();
  const mo=new MutationObserver(rs=>sweep(rs));
  mo.observe(document.documentElement,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTRS});
  sweep(null);
  window.addEventListener('storage',()=>sweep([]));
 }
 return {install,translate,refresh:()=>{lastActive=false;sweep(null)}};
})();
if(typeof document!=='undefined')PawDaysEnglishNative.install();
