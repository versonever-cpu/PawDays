# 完整回歸續跑紀錄（2026-11-18）

本輪依既有佇列續跑，不重建30輪或把測試計為新功能。只用本機合成資料，未啟動Actions、未改main/正式資料或Claude接手中的基金來源。

## 固定候選完整清單

固定app SHA256 c769a4a4f89eb6fd057e109aedb6b1932461e7f89ac15f56dda35ebcdd0a33c8（continuation-full-final-20261117）。保持來源不可變，resume僅沿用相同命令與有完整exit0日誌的項目；失敗重跑、重啟中斷不算通過，舊attempt保留。

| 清單 | 結果 |
|---|---|
| Chromium156項 | 150通過、6失敗；讀取原summary.json，不冒稱本輪全數重跑 |
| WebKit92項 | 本輪續跑至結束，86通過、6失敗 |

兩引擎剩餘失敗檔案相同：test_preferences_and_fund.py、test_guest_pet_groups.py、test_fund_categories.py、test_fund_native_keyboard.py、test_video_mobile_numeric.py、test_record_delete.py。Claude ROUND24已依站長指示接手，本輪未覆寫相關來源或測試。這是舊固定候選的未通過結果，不推論Claude更新版仍全部失敗；更新版須另外驗證。

完整命令、原始失敗及逐項exitcode保存在/workspace/work/continuation-final-{chromium,webkit}-results-20261117/。WebKit續跑總log：/workspace/work/continuation-webkit-resume-0010.log。

## 目前整合版補驗

目前程式來源02072ef，文件HEAD db7d384，app SHA1488b95e6e37b82ee6c8ba903efee4ab90604ad30c7f13adad5873154e2ead0c。

- 照護test_care_routines.py在WebKit獨立重跑exit0；原候選重試亦通過。初次即時toast斷言失敗保留，未改期限/斷言，不宣稱已改產品修好。
- voice_studio_cases完整Chromium/WebKit各exit0：真WAV、IndexedDB原子保存、草稿、失敗重試/下載/播放URL清理、320/390/430px與200%、44px與英文。使用合成媒體，沒有真iPhone/實體麥克風證據。
- 用品ROUND21兩引擎各127檢查通過；C-R21-F01～16僅映射既有R17一次，詳CODEX_R17_SUPPLIES_RECHECK_20261118.md。
- check_pet_profile_keys_pglite.mjs補跑exit0，補足CI package.json中較原local runner多出的第21支資料庫測試。僅隔離PGlite，不能當正式雙帳號RLS已驗證。
- 全站英文/20主題walker另行執行中，未完成前不列通過。

最新補驗日誌在/workspace/work/resume-2355-evidence/。各版本分開列證據，不把定向通過或不同SHA的結果改寫為最新全套全綠。30輪及真機/雲端驗收仍未完成。
