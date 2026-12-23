# QA: observation delete-confirm Esc cancel (appetite)

Isolated QA, tests only, no product code change.
Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #116 (stool observation Esc/backdrop) and
PR #74 / PR #111 (cancel button): single appetite observation
(kind=appetite, status=finished, food_type=乾糧, amount=80g,
fake data, guest), open withdraw confirmation
(`form[data-form=observationDelete]`, 確認撤回這一筆／取消),
press Esc twice (re-open between), record retained each time
(`deleted_at` null), localStorage byte-identical, unchanged
after same-storage reload.

Chromium 390/320 PASS. WebKit / cloud / real device NOT_RUN.
Run: `python3 test_observation_delete_esc_cancel.py`
(with repo root index.html/style.css/app.js two levels up).
Evidence: `evidence/results.txt`, screenshots 390/320.
