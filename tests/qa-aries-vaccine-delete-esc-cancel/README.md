# QA 55 疫苗刪除 Esc 取消

狂犬病疫苗（health_records kind=vaccine）刪除兩段 arm 後 Esc 取消兩次（arm→Esc→re-arm→Esc），與 PR98 單次 Esc 綜合疫苗區隔。紀錄保留、localStorage byte-identical、reload 後不變。Baseline develop `14da2fd`，Chromium 390/320 PASS；WebKit／雲端／真機 NOT_RUN。假資料 guest，不改產品碼。
