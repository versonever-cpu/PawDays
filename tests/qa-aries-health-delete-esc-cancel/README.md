# QA: health delete Esc cancel (temperature)

Isolated QA, baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, fake guest data, no product-code change.

Temperature record: baseline health kinds are visit/weight/vaccine/test/other (no temperature kind), so kind=`test`, note `體溫 38.5°C QA Esc取消不刪除`. Distinct from PR73 weight Esc and health delete-confirm-cancel (5s/tap-elsewhere).

Armed two-tap delete confirm in healthEdit sheet (`recordDelete`/`health_records`, force-asserted, screenshotted) cancelled by Esc; record kept, localStorage byte-identical, survives reload. Chromium 390/320 PASS. WebKit/cloud/real device NOT_RUN.

Run: `python3 tests/qa-aries-health-delete-esc-cancel/test_health_delete_esc_cancel.py` (Playwright + sandboxed Chromium, baseline files at repo root).
