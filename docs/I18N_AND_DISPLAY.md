# 六語核心文案、數字鍵盤與外觀覆核

來源為 PR #10（`f7cba64`），以最新 develop `d9d7b9a` 為基礎逐段整合，保留 Claude 的封存備份、預設關閉的 v29 保留方案與尚未接入 App 的 v30 內容。沒有直接覆蓋 app.js、沒有正式 SQL／RLS 或 main 修改。PR #9 的保留 180 天方向已在 develop；修正「儲存關閉」仍帶回 90 天的遺漏。

## 翻譯範圍與查核

六語各 66 個相同鍵：分頁、品牌列、語言／外觀頁、快速體重、輸入錯誤與數字鍵盤。預設 zh-TW；缺鍵回退繁中。其餘健康、回憶、觀察、基金內文與分享文件仍未全站翻譯，語言選單明示「部分介面」。切換只改介面，不翻譯毛孩名字或已存紀錄。

| 語言 | 用語覆核與改良 |
| --- | --- |
| 繁體中文 zh-TW | 沿用既有產品詞；移除「寫進語言檔的核心字」等開發用語，精度說明改為 0.01 kg／10 g 的可操作單位 |
| 简体中文 zh-CN | 使用设备／账号／千克／保存；記帳分頁明確為养宠账本，避免投資基金語意 |
| 粵語 yue-Hant | 保留繁體口語寫法（嘅、喺、唔、記低、揀）；修正「仲喺校對中」為「仲校對緊」，避免逐字套普通話句法 |
| English en | 改用直接操作句，刪除 finest weight／This precision can be saved 等不自然說法；Care fund 表明用途 |
| 日本語 ja | 外観／ライト／ダーク與官方介面對照；「保存できる細さ」改為「0.01 kg（10 g）単位」，確認句不使用逐字翻譯 |
| 한국어 ko | 使用 화면 모드／라이트／다크／체중；修正變數後 kg는／kg와 的助詞問題，改以括號及完整句表達 |

`yue` 在 IANA 登記為 Cantonese，`Hant` 為繁體字。選用 yue-Hant 明確指出語種與字形；zh-HK 本身只標示中文及香港地域，不能單靠此標籤判定一定是哪種口語。技術標籤說明保留在文件，不塞進使用者選單。

校對依各語言語境及以下原始資料，不是母語者簽核。程式的五語 `needs-native-review` 狀態保留，不把語法／排版測試通過寫成「全站母語驗收完成」。

- [IANA 語言標籤登記](https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry)：yue 與 Hant。
- [Apple 繁中深色模式](https://support.apple.com/zh-tw/108350)、[簡中深色模式](https://support.apple.com/zh-cn/108350)：外觀、淺／深色用語。
- [Apple 日文外観設定](https://support.apple.com/ja-jp/guide/mac-help/mchlp1225/mac)、[韓文 화면 모드](https://support.apple.com/ko-kr/guide/mac-help/mchl52e1c2d2/mac)：外觀模式及介面動詞。
- [Google 日文體重記錄說明](https://support.google.com/googlehealth/answer/14236402?hl=ja-JP)、[Apple 韓文測量單位／체중](https://support.apple.com/ko-kr/guide/iphone/iph5f0e22170/ios)：記錄及單位語境。
- [Microsoft 全球化文案指引](https://learn.microsoft.com/en-us/style-guide/global-communications/)：區分翻譯與在地化、使用當地語境。
- [記低粵語詞條](https://en.wiktionary.org/wiki/記低)：口語動詞查核。詞條只支持該詞用法，不代表整套粵語已獲認證。

## 體重與鍵盤

仍使用既有 numeric(6,2)，以 0.01 kg／10 g 為儲存單位，不改 SQL。kg 與 g 切換採字串移動小數點，不會把 4.2499 kg 四捨五入成可保存的 4250 g；4.2500000001 kg 也會拒絕，不靠浮點容差蒙混過關。4250 g 精確存為 4.25 kg；4255 g 拒絕，原輸入保留。

- 鍵盤支持游標插入、範圍取代、退格、清除及完成輸入。每鍵至少 56px，頂部顯示正在編輯的欄位與數值。
- 只對可見且未停用的數字欄啟用；自動圖界線、保留關閉或隱藏欄位不顯示無作用鍵盤。
- 轉成文字輸入仍保留原 min／max／step 的驗證；快速體重與保留設定維持各自的完整驗證及繁中／當前語言錯誤。
- 儲存中停用鍵盤；輸入完成可收起並回到儲存鍵，重新點欄位可再開啟。驗證碼維持系統鍵盤。
- 日期與單位並排、單位符號置前，精簡體重表單，使手機上能看到完整大鍵盤。保留測量日期、精度與異常輸入確認。

## 外觀與操作

保留柔和深色、全黑、暖夜與五主題色；全黑僅深色生效，不會把淺色畫面強制變黑。完成鮮淺綠、提醒暖黃；待辦框與到時線使用獨立色變數。偽資料實測 20 組明暗／底色／主題的吃藥與梳毛完成→綠鍵→還原，含首頁前三項、收合及 320／430px。

## 驗證入口

- `tests/test_locale_numpad_theme.py`：六語 66 鍵與插值參數一致、覆核狀態、帳號隔離、食品小數與整數次數鍵盤、主題文字對比。
- `tests/test_frontend_handoff.py`：單位不取整、細小非零精度拒絕、游標取代／退格／清除／完成、180 天關閉再開、數值限制、隱藏欄位、20 組狀態往返及六語×三手機寬度。
- 既有體重、保留、封存 ZIP、防漏、待辦與照護原子交易測試維持。

完整本機／CI 結果與限制見 `docs/V262_HANDOFF_REVIEW.md`；未要求持有人進行 iPhone 驗收。
