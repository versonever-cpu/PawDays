# 共用數字欄位的完成鍵提示相容修正

只修本端共用enhanceNumericInputs，不改Claude ROUND24的r24FcKeyboard、基金來源或CONTINUATION。

兩引擎原生DOM重現：Chromium設定input.enterKeyHint='done'會得到enterkeyhint HTML屬性；目前WebKit的JS值雖為done，HTML屬性仍為null。setAttribute在兩者都可得到done。這是瀏覽器反射差異，原始結果保存在/workspace/work/resume-2355-evidence/keypad-reflection.jsonl。

共用轉換現在保留既有JS屬性done，只有HTML提示缺失時再補enterkeyhint='done'，不改inputmode、step、數值或資料。沒有加入自訂鍵盤、沒有調整Claude的基金目標。

正常體重、飲食、次數表單新增屬性與JS值檢查；Enter仍只離焦、不新增紀錄。原本食物80.25g保存、語系切換/原文保存、主題/對比與44px檢查全保留。tests/test_locale_numpad_theme.py在Chromium及WebKit完整exit0；日誌為native-hint-{chromium,webkit}-final.log。

受測app SHA256 72239f7b3f7f18118c127316dd890a6ef862e1af0d91d7013da07f3a484cd26c，提交c922aa7。DOM提示驗證不是實體iPhone軟鍵盤已驗證；真機仍待。Claude R24相同property-only寫法的A3失敗已交接具體原因與setAttribute方案，不冒稱此共用修正已關閉其獨立問題。
